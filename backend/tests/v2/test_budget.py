from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import threading
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import select

from app.errors import AppError
from app.models.v2_entities import AiOperation, BudgetAccount, LiveGrant, Ticket
from app.repositories.v2_budget import BudgetRepository
from app.services.ai.claude import ProviderReply
from app.services.v2.budget import BudgetGuard, INPUT_BOUND, OUTPUT_BOUND, RATE_CARD, cost_micro
from app.v2_main import create_app

BASE='/api/v2/tickets'


@pytest.fixture
def paid(v2app,v2client,users,clock):
    with v2app.state.sessions() as session:
        guard=BudgetGuard(BudgetRepository(session),v2app.state.settings,lambda:clock[0])
        grant=guard.create_grant(owner_approved=True,approval_reference='synthetic offline test only',request_limit=3,
            cost_limit_micro_usd=1000000,expires_at=clock[0]+100,bounds_verified=True,rates_verified=True)
    v2app.state.settings=replace(v2app.state.settings,ai_mode='claude',live_approved=True,live_grant_id=grant)
    calls=[]
    class Fake:
        def request(self,title,description):
            calls.append(1)
            return ProviderReply({'category':'BILLING','priority':'LOW','summary':'Synthetic result'},100,50)
    v2app.state.provider_factory=lambda source:Fake()
    t=v2client.post(BASE,headers=users['alice']['headers'],json={'title':'Synthetic charge','description':'Description'}).json()
    # Paid-behavior fixtures start assigned; the v2.1 authorization tests cover
    # denial/claim/reassignment through actual endpoints separately.
    with v2app.state.sessions() as session:
        session.get(Ticket,int(t['id'])).assignee_id=users['staff']['id'];session.commit()
    def send(key=None,version=None):
        return v2client.post(BASE+'/'+t['id']+'/classify',headers={**users['staff']['headers'],'Idempotency-Key':key or str(uuid4())},
            json={'expected_version':t['version'] if version is None else version})
    return t,calls,send,grant


def test_paid_result_accounting_idempotency_and_delete_history(v2client,v2app,users,paid):
    t,calls,send,grant=paid;key=str(uuid4());r=send(key)
    assert r.status_code==200 and r.json()['classification_source']=='CLAUDE'
    assert send(key).json()==r.json() and len(calls)==1
    with v2app.state.sessions() as session:
        account=session.scalar(select(BudgetAccount));op=session.scalar(select(AiOperation))
        assert account.spent_micro_usd==175 and account.reserved_micro_usd==0
        assert op.state=='SETTLED' and op.persisted_ticket_version==2
        assert session.get(LiveGrant,grant).requests_consumed==1
    path=BASE+'/'+t['id']
    assert v2client.delete(path+'?expected_version=2',headers=users['admin']['headers']).status_code==204
    with v2app.state.sessions() as session:assert session.scalar(select(AiOperation)).ticket_id is None
    assert send(key).status_code==404 and len(calls)==1


def test_idempotency_changed_ticket_no_dispatch(v2client,users,paid):
    t,calls,send,_=paid;key=str(uuid4());assert send(key).status_code==200
    assert v2client.patch(BASE+'/'+t['id'],headers=users['staff']['headers'],json={'expected_version':2,'status':'RESOLVED'}).status_code==200
    assert send(key).status_code==409 and len(calls)==1


@pytest.mark.parametrize('invalid',['missing','expired','revoked','bounds','rates','model','runtime'])
def test_unapproved_modes_deny_before_provider(v2app,clock,paid,invalid):
    _,calls,send,grant=paid
    if invalid=='missing':v2app.state.settings=replace(v2app.state.settings,live_grant_id=str(uuid4()))
    elif invalid=='model':v2app.state.settings=replace(v2app.state.settings,claude_model='claude-sonnet-forbidden')
    elif invalid=='runtime':v2app.state.settings=replace(v2app.state.settings,live_approved=False)
    else:
        with v2app.state.sessions() as session:
            g=session.get(LiveGrant,grant)
            if invalid=='expired':g.expires_at=clock[0]-1
            if invalid=='revoked':g.revoked_at=clock[0]
            if invalid=='bounds':g.bounds_verified=False
            if invalid=='rates':g.rates_verified=False
            session.commit()
    assert send().status_code in (409,503) and not calls
    with v2app.state.sessions() as session:assert session.scalar(select(AiOperation)) is None


def test_uncertain_billing_persists_after_restart(v2app,paid,clock,users):
    _,calls,send,_=paid
    class Timeout:
        def request(self,title,description):calls.append(1);raise TimeoutError
    v2app.state.provider_factory=lambda source:Timeout()
    key=str(uuid4());assert send(key).status_code==504
    assert send(key).status_code==409 and len(calls)==1
    settings=v2app.state.settings
    with TestClient(create_app(settings,clock=lambda:clock[0],key_loader=lambda p: (_ for _ in ()).throw(AssertionError('No key lookup')))) as restarted:
        assert restarted.get('/api/v2/auth/me',headers=users['staff']['headers']).status_code==200
        with restarted.app.state.sessions() as session:
            assert session.scalar(select(BudgetAccount)).reserved_micro_usd==502560
            assert session.scalar(select(AiOperation)).state=='UNSETTLED'


def test_invalid_output_still_charged(v2app,paid):
    _,calls,send,_=paid
    class Invalid:
        def request(self,title,description):calls.append(1);return ProviderReply(None,100,50,AppError(502,'AI_INVALID','Invalid output.'))
    v2app.state.provider_factory=lambda source:Invalid()
    assert send().status_code==502
    with v2app.state.sessions() as session:
        assert session.scalar(select(BudgetAccount)).spent_micro_usd==175
        assert session.scalar(select(Ticket)).classification_source is None


def test_cost_debt_recorded_and_stops_new_admission(v2app,paid):
    _,calls,send,_=paid
    class OverBound:
        def request(self,title,description):calls.append(1);return ProviderReply({'category':'BILLING','priority':'LOW','summary':'S'},10000000,10000000)
    v2app.state.provider_factory=lambda source:OverBound()
    assert send().status_code==502
    with v2app.state.sessions() as session:
        account=session.scalar(select(BudgetAccount));assert account.spent_micro_usd==30000000 and account.disabled
        assert account.reserved_micro_usd==0
    assert send().status_code==409 and len(calls)==1


def test_concurrent_request_budget_atomic(v2app,paid):
    _,calls,send,_=paid
    with v2app.state.sessions() as session:
        account=session.scalar(select(BudgetAccount));account.usable_micro_usd=502560;session.commit()
    entered,release=threading.Event(),threading.Event()
    class Waiting:
        def request(self,title,description):
            calls.append(1);entered.set();assert release.wait(10)
            return ProviderReply({'category':'BILLING','priority':'LOW','summary':'Synthetic'},100,50)
    v2app.state.provider_factory=lambda source:Waiting()
    with ThreadPoolExecutor(max_workers=2) as pool:
        first=pool.submit(send)
        assert entered.wait(10)
        second=send();release.set();assert first.result().status_code==200
    assert second.status_code==409 and len(calls)==1


def test_revoked_between_reserve_and_dispatch_cancels_safely(v2app,paid,clock,monkeypatch):
    _,calls,send,grant=paid;original=BudgetGuard.dispatched
    def revoke(self,reservation,authorize):
        with v2app.state.sessions() as session:
            session.get(LiveGrant,grant).revoked_at=clock[0];session.commit()
        return original(self,reservation,authorize)
    monkeypatch.setattr(BudgetGuard,'dispatched',revoke)
    assert send().status_code==409 and not calls
    with v2app.state.sessions() as session:
        assert session.scalar(select(BudgetAccount)).reserved_micro_usd==0
        assert session.scalar(select(AiOperation)).state=='CANCELLED'


@pytest.mark.parametrize('primary,legacy,expected',[
    ('synthetic-primary','',200),('', 'synthetic-legacy',200),
    ('synthetic-primary','synthetic-conflict',503),('', '',503),
])
def test_r4_resolver_is_after_budget_gates_and_safe_on_missing_conflict(v2app,paid,monkeypatch,primary,legacy,expected):
    import httpx2
    from app.services.ai.claude import ClaudeClassifier
    from app.v2_config import provider_key
    _,_,send,_=paid
    monkeypatch.setenv('ANTHROPIC_API_KEY',primary);monkeypatch.setenv('CLAUDE_API_KEY',legacy)
    sent=[];resolved=[]
    def transport(request):
        import json
        sent.append(1)
        return httpx2.Response(200,json={'id':'msg_synthetic','type':'message','role':'assistant','model':'claude-haiku-5-5',
            'content':[{'type':'text','text':json.dumps({'category':'BILLING','priority':'LOW','summary':'Synthetic'})}],
            'stop_reason':'end_turn','stop_sequence':None,'usage':{'input_tokens':100,'output_tokens':50}})
    def key():resolved.append(1);return provider_key('CLAUDE')
    v2app.state.provider_factory=lambda source:ClaudeClassifier(v2app.state.settings,key,httpx2.MockTransport(transport))
    approved=v2app.state.settings
    v2app.state.settings=replace(approved,live_approved=False)
    assert send().status_code==503 and not resolved and not sent
    v2app.state.settings=approved
    response=send();assert response.status_code==expected and resolved==[1]
    assert len(sent)==(1 if expected==200 else 0)
    if expected!=200:
        assert all(value not in response.text for value in [primary,legacy] if value)
        with v2app.state.sessions() as session:
            assert session.scalar(select(BudgetAccount)).reserved_micro_usd==502560
            assert session.scalar(select(AiOperation)).state=='UNSETTLED'


def test_cache_unverified_usage_holds_reservation_and_cannot_resend(v2app,paid):
    _,calls,send,_=paid
    class Cached:
        def request(self,title,description):
            calls.append(1);return ProviderReply(None,error=AppError(502,'USAGE_UNVERIFIED','Unverified usage.'))
    v2app.state.provider_factory=lambda source:Cached()
    key=str(uuid4());assert send(key).status_code==502
    assert send(key).status_code==409 and len(calls)==1
    with v2app.state.sessions() as session:
        assert session.scalar(select(BudgetAccount)).reserved_micro_usd==502560
        op=session.scalar(select(AiOperation));assert op.state=='UNSETTLED' and op.actual_micro_usd is None
        assert session.scalar(select(Ticket)).classification_source is None


def test_documented_context_cost_and_global_budget_unchanged(v2app,paid):
    assert INPUT_BOUND==1000000 and OUTPUT_BOUND==1024
    assert cost_micro(1000000,1024)==502560
    assert cost_micro(1,0)==1  # Ceil fractional microUSD; never round down.
    with v2app.state.sessions() as session:
        account=session.scalar(select(BudgetAccount))
        assert account.cap_micro_usd==5000000 and account.usable_micro_usd==4000000


@pytest.mark.parametrize('grant_cap,status',[(50000,409),(502559,409),(502560,200)])
def test_context_reservation_admission_boundary(v2app,paid,grant_cap,status):
    _,calls,send,grant=paid
    with v2app.state.sessions() as session:
        session.get(LiveGrant,grant).cost_limit_micro_usd=grant_cap;session.commit()
    response=send()
    assert response.status_code==status and len(calls)==(1 if status==200 else 0)
    with v2app.state.sessions() as session:
        g=session.get(LiveGrant,grant);op=session.scalar(select(AiOperation))
        assert g.requests_consumed==(1 if status==200 else 0)
        if status==200:
            assert op.reserved_micro_usd==502560 and op.rate_card_version==RATE_CARD
        else:
            assert response.json()['code']=='BUDGET_EXHAUSTED' and op is None


@pytest.mark.parametrize('incoming,outgoing,status',[(1000000,1024,200),(1000001,1024,502),(1000000,1025,502)])
def test_proposed_single_grant_bound_settlement(v2app,paid,incoming,outgoing,status):
    _,calls,send,grant=paid
    with v2app.state.sessions() as session:
        g=session.get(LiveGrant,grant)
        g.request_limit=1;g.cost_limit_micro_usd=550000;g.reservation_micro_usd=550000;session.commit()
    class AtBound:
        def request(self,title,description):
            with v2app.state.sessions() as session:
                assert session.scalar(select(BudgetAccount)).reserved_micro_usd==550000
            calls.append(1)
            return ProviderReply({'category':'BILLING','priority':'LOW','summary':'Synthetic'},incoming,outgoing)
    v2app.state.provider_factory=lambda source:AtBound()
    key=str(uuid4());response=send(key)
    assert response.status_code==status
    assert send(key).status_code==(200 if status==200 else 409)  # Replay cannot send.
    assert send().status_code==409 and len(calls)==1
    with v2app.state.sessions() as session:
        account=session.scalar(select(BudgetAccount));op=session.scalar(select(AiOperation))
        assert account.reserved_micro_usd==0
        assert account.spent_micro_usd==cost_micro(incoming,outgoing)
        assert account.disabled==(status!=200)  # Reject a token-bound breach even below $0.55.
        assert op.reserved_micro_usd==550000 and op.state=='SETTLED'
        assert op.input_tokens==incoming and op.output_tokens==outgoing
        assert session.get(LiveGrant,grant).requests_consumed==1
