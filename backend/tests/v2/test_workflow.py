from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import func, select

from app.models.v2_entities import Ticket, TicketMessage, User, AiOperation, BudgetAccount
from app.repositories.v2_budget import BudgetRepository
from app.services.v2.budget import BudgetGuard
from app.repositories.v2_auth import now
from app.security.auth import HASHER
from app.services.ai.claude import ProviderReply
from app.v2_main import create_app

BASE = '/api/v2/tickets'


@pytest.fixture
def workflow(v2client, v2app, users, password):
    with v2app.state.sessions() as session:
        other = User(email_normalized='other-staff@synthetic.invalid', display_name='Other staff',
            password_hash=HASHER.hash(password), role='STAFF', is_active=True, version=1, created_at=now(), updated_at=now())
        session.add(other);session.commit();uid=other.id
    login=v2client.post('/api/v2/auth/login',json={'email':'other-staff@synthetic.invalid','password':password}).json()
    users['other']={'id':uid,'headers':{'Authorization':'Bearer '+login['access_token']}}
    def create():
        response=v2client.post(BASE,headers=users['alice']['headers'],json={'title':'Synthetic support request','description':'Conversation and assignment fixture'})
        assert response.status_code==201
        ticket=response.json();assert ticket['assignee_id'] is None and ticket['version']==1
        return ticket
    return create


def assign(client, user, ticket, target):
    return client.put(BASE+'/'+ticket['id']+'/assignment',headers=user['headers'],json={'expected_version':ticket['version'],'assignee_id':str(target) if target is not None else None})


def send(client, user, ticket, body='Synthetic plain text'):
    return client.post(BASE+'/'+ticket['id']+'/messages',headers=user['headers'],json={'expected_version':ticket['version'],'body':body})


def test_unassigned_read_dashboard_and_claim_before_work(v2client,v2app,users,workflow):
    t=workflow();path=BASE+'/'+t['id']
    assert v2client.get(path,headers=users['other']['headers']).status_code==200
    assert v2client.get('/api/v2/dashboard/stats',headers=users['staff']['headers']).status_code==200
    assert v2client.patch(path,headers=users['staff']['headers'],json={'expected_version':1,'priority':'HIGH'}).status_code==403
    assert send(v2client,users['staff'],t).status_code==403
    calls=[]
    def forbidden(source):calls.append(source);raise AssertionError('No provider admission')
    v2app.state.provider_factory=forbidden
    response=v2client.post(path+'/classify',headers={**users['staff']['headers'],'Idempotency-Key':str(uuid4())},json={'expected_version':1})
    assert response.status_code==403 and not calls
    claimed=assign(v2client,users['staff'],t,users['staff']['id']).json()
    assert claimed['version']==2 and claimed['assignee_name']=='Staff'
    assert v2client.patch(path,headers=users['staff']['headers'],json={'expected_version':2,'priority':'HIGH'}).status_code==200


@pytest.mark.parametrize('target',['alice','bob','admin','inactive','missing'])
def test_only_active_staff_targets(v2client,v2app,users,workflow,target):
    t=workflow()
    if target=='inactive':
        with v2app.state.sessions() as session:
            session.get(User,users['other']['id']).is_active=False;session.commit()
        target_id=users['other']['id']
    else:target_id=9223372036854775807 if target=='missing' else users[target]['id']
    assert assign(v2client,users['admin'],t,target_id).status_code==422
    assert v2client.get(BASE+'/'+t['id'],headers=users['admin']['headers']).json()['version']==1


def test_customer_idor_and_no_directory_or_assignment(v2client,users,workflow):
    t=workflow();path=BASE+'/'+t['id']
    for who,code in [('alice',403),('bob',404)]:
        assert assign(v2client,users[who],t,users['staff']['id']).status_code==code
    assert send(v2client,users['bob'],t).status_code==404
    assert v2client.get(path+'/messages',headers=users['bob']['headers']).status_code==404
    for who in ['alice','staff']:
        assert v2client.get('/api/v2/staff/assignees',headers=users[who]['headers']).status_code==403
    options=v2client.get('/api/v2/staff/assignees',headers=users['admin']['headers']).json()
    assert {x['id'] for x in options}=={str(users['staff']['id']),str(users['other']['id'])}
    assert all(set(x)=={'id','display_name'} for x in options)
    assert v2client.get(path+'/messages').status_code==401


def test_claim_cannot_steal_clear_or_spoof_and_admin_can_reassign(v2client,users,workflow):
    t=workflow()
    assert assign(v2client,users['staff'],t,users['other']['id']).status_code==403
    assert assign(v2client,users['staff'],t,None).status_code==403
    claimed=assign(v2client,users['staff'],t,users['staff']['id']).json()
    assert assign(v2client,users['other'],t,users['other']['id']).status_code==409
    assert assign(v2client,users['other'],claimed,users['other']['id']).status_code==409
    changed=assign(v2client,users['admin'],claimed,users['other']['id']).json()
    assert changed['assignee_id']==str(users['other']['id']) and changed['version']==3
    assert send(v2client,users['staff'],changed).status_code==403
    cleared=assign(v2client,users['admin'],changed,None).json()
    assert cleared['assignee_id'] is None and cleared['assignee_name'] is None


def test_concurrent_claim_exactly_one_success(v2client,users,workflow):
    t=workflow()
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(assign,v2client,users[who],t,users[who]['id']) for who in ['staff','other']]
        responses=[f.result() for f in futures]
    assert sorted(r.status_code for r in responses)==[200,409]
    current=v2client.get(BASE+'/'+t['id'],headers=users['admin']['headers']).json()
    assert current['version']==2 and current['assignee_id'] in [str(users[x]['id']) for x in ['staff','other']]


def test_filters_scope_counts_pagination_and_invalid_assignment(v2client,users,workflow):
    a,b,c=workflow(),workflow(),workflow()
    assign(v2client,users['admin'],a,users['staff']['id']);assign(v2client,users['admin'],b,users['other']['id'])
    for value,total,ids in [('all',3,{a['id'],b['id'],c['id']}),('mine',1,{a['id']}),('unassigned',1,{c['id']})]:
        data=v2client.get(BASE+'?assignment='+value,headers=users['staff']['headers']).json()
        assert data['total']==total and {t['id'] for t in data['items']}==ids
    first=v2client.get(BASE+'?assignment=all&page_size=1',headers=users['staff']['headers']).json()
    assert first['total']==3 and len(first['items'])==1
    assert v2client.get(BASE+'?assignment=mine',headers=users['alice']['headers']).status_code==403
    assert v2client.get(BASE+'?assignment=invalid',headers=users['admin']['headers']).status_code==422


def test_thread_plain_text_author_order_cursor_and_delete_cascade(v2client,v2app,users,workflow):
    t=workflow();path=BASE+'/'+t['id'];body='<script>alert(1)</script>\n<img onerror=alert(2)> & plain'
    result=send(v2client,users['alice'],t,body);assert result.status_code==201
    data=result.json();assert data['message']['body']==body and data['message']['sender']['id']==str(users['alice']['id'])
    t=assign(v2client,users['staff'],data['ticket'],users['staff']['id']).json()
    t=send(v2client,users['staff'],t,'Staff reply').json()['ticket']
    t=send(v2client,users['admin'],t,'Admin reply').json()['ticket']
    first=v2client.get(path+'/messages?limit=2',headers=users['alice']['headers']).json()
    assert len(first['items'])==2 and first['next_cursor']==first['items'][-1]['id']
    second=v2client.get(path+'/messages?after_id='+first['next_cursor'],headers=users['other']['headers']).json()
    assert len(second['items'])==1 and second['next_cursor'] is None
    assert first['items'][0]['created_at'].endswith('Z') and first['items'][0]['body']==body
    mid=first['items'][0]['id']
    assert v2client.patch(path+'/messages/'+mid,headers=users['admin']['headers'],json={'body':'Changed'}).status_code==404
    assert v2client.delete(path+'/messages/'+mid,headers=users['admin']['headers']).status_code==404
    assert v2client.delete(path+'?expected_version='+str(t['version']),headers=users['admin']['headers']).status_code==204
    with v2app.state.sessions() as session:assert session.scalar(select(func.count()).select_from(TicketMessage))==0


@pytest.mark.parametrize('body',['','   ','x'*4001,'bad\x00text',None,123])
def test_message_validation(v2client,users,workflow,body):
    t=workflow();assert send(v2client,users['alice'],t,body).status_code==422


@pytest.mark.parametrize('extra',[{'sender_id':'1'},{'ticket_id':'1'},{'created_at':'2026-01-01'},{'id':'1'}])
def test_message_author_spoofing_rejected(v2client,users,workflow,extra):
    t=workflow()
    assert v2client.post(BASE+'/'+t['id']+'/messages',headers=users['alice']['headers'],json={'expected_version':1,'body':'Safe',**extra}).status_code==422


@pytest.mark.parametrize('who',['alice','staff','admin'])
def test_resolved_messages_deny_then_reopen(v2client,users,workflow,who):
    t=workflow();t=assign(v2client,users['staff'],t,users['staff']['id']).json();path=BASE+'/'+t['id']
    t=v2client.patch(path,headers=users['staff']['headers'],json={'expected_version':t['version'],'status':'RESOLVED'}).json()
    assert send(v2client,users[who],t).status_code==409
    reopened=v2client.patch(path,headers=users['staff']['headers'],json={'expected_version':t['version'],'status':'IN_PROGRESS'}).json()
    assert send(v2client,users[who],reopened).status_code==201


def test_stale_message_and_version_exhaustion_are_atomic(v2client,v2app,users,workflow):
    t=workflow();assert send(v2client,users['alice'],t,'x'*4000).status_code==201
    assert send(v2client,users['alice'],t).status_code==409
    with v2app.state.sessions() as session:
        session.get(Ticket,int(t['id'])).version=9007199254740991;session.commit()
    t['version']=9007199254740991;assert send(v2client,users['alice'],t).status_code==409
    with v2app.state.sessions() as session:assert session.scalar(select(func.count()).select_from(TicketMessage))==1


@pytest.mark.parametrize('query',['limit=0','limit=101','after_id=0','after_id=01','after_id=9223372036854775808'])
def test_invalid_message_cursor(v2client,users,workflow,query):
    t=workflow();assert v2client.get(BASE+'/'+t['id']+'/messages?'+query,headers=users['alice']['headers']).status_code==422


@pytest.mark.parametrize('assignment',[{'assignee_id':1},{'assignee_id':'01'},{'assignee_id':'9223372036854775808'},{'assignee_id':'1','expected_version':'1'},{'assignee_id':'1','owner_id':'2'}])
def test_assignment_input_strict(v2client,users,workflow,assignment):
    t=workflow();assert v2client.put(BASE+'/'+t['id']+'/assignment',headers=users['admin']['headers'],json={'expected_version':1,**assignment}).status_code==422


def test_classify_rechecks_reassignment_before_persistence(v2client,v2app,users,workflow):
    t=workflow();t=assign(v2client,users['staff'],t,users['staff']['id']).json();calls=[]
    class Race:
        def request(self,title,description):
            calls.append(1)
            with v2app.state.sessions() as session:
                row=session.get(Ticket,int(t['id']));row.assignee_id=users['other']['id'];row.version+=1;session.commit()
            return ProviderReply({'category':'BILLING','priority':'HIGH','summary':'Synthetic'})
    v2app.state.provider_factory=lambda source:Race()
    r=v2client.post(BASE+'/'+t['id']+'/classify',headers={**users['staff']['headers'],'Idempotency-Key':str(uuid4())},json={'expected_version':t['version']})
    assert r.status_code==403 and len(calls)==1
    saved=v2client.get(BASE+'/'+t['id'],headers=users['admin']['headers']).json()
    assert saved['summary'] is None and saved['assignee_id']==str(users['other']['id'])


def test_conversation_and_assignment_survive_restart(v2client,v2app,v2settings,users,workflow):
    t=workflow();t=assign(v2client,users['admin'],t,users['staff']['id']).json();sent=send(v2client,users['alice'],t).json()
    with TestClient(create_app(v2settings,key_loader=lambda p: (_ for _ in ()).throw(AssertionError('No key')))) as restarted:
        saved=restarted.get(BASE+'/'+t['id'],headers=users['alice']['headers']).json()
        messages=restarted.get(BASE+'/'+t['id']+'/messages',headers=users['alice']['headers']).json()
        assert saved==sent['ticket'] and messages['items']==[sent['message']]


def test_reply_vs_resolve_same_version_has_one_atomic_winner(v2client,v2app,users,workflow):
    t=workflow();t=assign(v2client,users['staff'],t,users['staff']['id']).json()
    def resolve():
        return v2client.patch(BASE+'/'+t['id'],headers=users['staff']['headers'],json={'expected_version':t['version'],'status':'RESOLVED'})
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(send,v2client,users['alice'],t),pool.submit(resolve)]
        reply,result=[f.result() for f in futures]
    assert (reply.status_code,result.status_code) in [(201,409),(409,200)]
    with v2app.state.sessions() as session:
        saved=session.get(Ticket,int(t['id']));count=session.scalar(select(func.count()).select_from(TicketMessage))
        assert saved.version==t['version']+1
        assert count==(1 if reply.status_code==201 else 0)
        assert saved.status==('OPEN' if reply.status_code==201 else 'RESOLVED')


@pytest.mark.parametrize('timing',['before_dispatch','after_provider'])
def test_paid_assignment_recheck_preserves_ledger_without_stale_write(v2client,v2app,users,workflow,clock,monkeypatch,timing):
    t=workflow();t=assign(v2client,users['staff'],t,users['staff']['id']).json();calls=[]
    with v2app.state.sessions() as session:
        grant=BudgetGuard(BudgetRepository(session),v2app.state.settings,lambda:clock[0]).create_grant(
            owner_approved=True,approval_reference='Synthetic offline race fixture only',request_limit=1,
            cost_limit_micro_usd=550000,reservation_micro_usd=550000,expires_at=clock[0]+100,bounds_verified=True,rates_verified=True)
    v2app.state.settings=replace(v2app.state.settings,ai_mode='claude',live_approved=True,live_grant_id=grant)
    def reassign():
        with v2app.state.sessions() as session:
            row=session.get(Ticket,int(t['id']));row.assignee_id=users['other']['id'];row.version+=1;session.commit()
    if timing=='before_dispatch':
        original=BudgetGuard.dispatched
        def race(self,reservation,authorize):
            reassign();return original(self,reservation,authorize)
        monkeypatch.setattr(BudgetGuard,'dispatched',race)
    class Fake:
        def request(self,title,description):
            calls.append(1);reassign()
            return ProviderReply({'category':'BILLING','priority':'HIGH','summary':'Synthetic'},100,50)
    v2app.state.provider_factory=lambda source:Fake()
    response=v2client.post(BASE+'/'+t['id']+'/classify',headers={**users['staff']['headers'],'Idempotency-Key':str(uuid4())},json={'expected_version':t['version']})
    assert response.status_code==403 and len(calls)==(0 if timing=='before_dispatch' else 1)
    with v2app.state.sessions() as session:
        account=session.scalar(select(BudgetAccount));op=session.scalar(select(AiOperation))
        assert account.reserved_micro_usd==0 and account.spent_micro_usd==(0 if timing=='before_dispatch' else 175)
        assert op.state==('CANCELLED' if timing=='before_dispatch' else 'SETTLED')
        assert session.get(Ticket,int(t['id'])).summary is None
