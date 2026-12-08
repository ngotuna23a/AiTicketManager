from uuid import uuid4

import pytest

from app.models.v2_entities import Ticket, User
from app.services.ai.claude import ProviderReply

BASE='/api/v2/tickets'


def create(client,user,title='Synthetic invoice question',description='Duplicate charge, not urgent.'):
    r=client.post(BASE,headers=user['headers'],json={'title':title,'description':description})
    assert r.status_code==201
    # Existing workflow regressions now require an explicitly assigned STAFF
    # fixture. New v2.1 tests create unassigned tickets via the real API instead.
    with client.app.state.sessions() as session:
        from sqlalchemy import select
        staff=session.scalar(select(User).where(User.role=='STAFF',User.is_active.is_(True)))
        session.get(Ticket,int(r.json()['id'])).assignee_id=staff.id;session.commit()
    return client.get(BASE+'/'+r.json()['id'],headers=user['headers']).json()


def classify(client,user,ticket,key=None):
    return client.post(BASE+'/'+ticket['id']+'/classify',headers={**user['headers'],'Idempotency-Key':key or str(uuid4())},json={'expected_version':ticket['version']})


def test_customer_ownership_collection_and_detail(v2client,users):
    alice=create(v2client,users['alice']);bob=create(v2client,users['bob'],'Other customer ticket')
    for role in ['alice','bob','staff','admin']:
        r=v2client.get(BASE,headers=users[role]['headers']);assert r.status_code==200
        assert r.json()['total']==(1 if role in ['alice','bob'] else 2)
        assert r.json()['items'][0]['owner_id']==str(users[role]['id']) if role in ['alice','bob'] else True
    assert v2client.get(BASE+'/'+bob['id'],headers=users['alice']['headers']).status_code==404
    assert v2client.get(BASE+'/'+alice['id'],headers=users['alice']['headers']).status_code==200
    assert v2client.get(BASE).status_code==401


@pytest.mark.parametrize('role,own',[('alice',True),('bob',False)])
def test_customer_mutations_denied_without_idor(v2client,users,role,own):
    ticket=create(v2client,users['alice']);path=BASE+'/'+ticket['id'];header=users[role]['headers'];code=403 if own else 404
    assert v2client.patch(path,headers=header,json={'expected_version':1,'priority':'HIGH'}).status_code==code
    assert v2client.delete(path+'?expected_version=1',headers=header).status_code==code
    assert classify(v2client,users[role],ticket).status_code==code
    assert v2client.get(path,headers=users['alice']['headers']).json()==ticket


@pytest.mark.parametrize('extra',[{'owner_id':'1'},{'priority':'HIGH'},{'status':'RESOLVED'},{'assignee_id':'1'},{'classification_source':'CLAUDE'}])
def test_create_rejects_mass_assignment(v2client,users,extra):
    assert v2client.post(BASE,headers=users['alice']['headers'],json={'title':'T','description':'Description',**extra}).status_code==422


def test_staff_admin_rbac_and_stale_versions(v2client,users):
    ticket=create(v2client,users['alice']);path=BASE+'/'+ticket['id']
    for user in ['staff','admin']:assert v2client.post(BASE,headers=users[user]['headers'],json={'title':'T','description':'D'}).status_code==403
    updated=v2client.patch(path,headers=users['staff']['headers'],json={'expected_version':1,'status':'IN_PROGRESS','priority':'HIGH','category':'TECHNICAL'})
    assert updated.status_code==200 and updated.json()['version']==2
    assert v2client.patch(path,headers=users['staff']['headers'],json={'expected_version':2,'title':'Unauthorized'}).status_code==403
    assert v2client.patch(path,headers=users['admin']['headers'],json={'expected_version':1,'title':'Stale'}).status_code==409
    assert v2client.delete(path+'?expected_version=2',headers=users['staff']['headers']).status_code==403
    assert v2client.delete(path+'?expected_version=1',headers=users['admin']['headers']).status_code==409
    assert v2client.delete(path+'?expected_version=2',headers=users['admin']['headers']).status_code==204
    assert v2client.get(path,headers=users['admin']['headers']).status_code==404


def test_classify_manual_review_and_text_invalidation(v2client,users):
    ticket=create(v2client,users['alice']);r=classify(v2client,users['staff'],ticket)
    assert r.status_code==200
    data=r.json();assert data['category']=='BILLING' and data['priority']=='MEDIUM'
    assert data['classification_source']=='MOCK' and data['classified_at'] and data['status']=='OPEN' and data['version']==2
    path=BASE+'/'+ticket['id']
    edit=v2client.patch(path,headers=users['staff']['headers'],json={'expected_version':2,'priority':'LOW','category':'OTHER'}).json()
    assert edit['classification_source']=='MOCK' and edit['summary']==data['summary']
    changed=v2client.patch(path,headers=users['admin']['headers'],json={'expected_version':3,'description':'New synthetic description'}).json()
    assert changed['summary'] is None and changed['classified_at'] is None and changed['classification_source'] is None
    assert changed['priority']=='LOW' and changed['category']=='OTHER'


@pytest.mark.parametrize('old,new',[(a,b) for a in ['OPEN','IN_PROGRESS','RESOLVED'] for b in ['OPEN','IN_PROGRESS','RESOLVED']])
def test_all_nine_status_pairs(v2client,users,old,new):
    t=create(v2client,users['alice']);path=BASE+'/'+t['id']
    first=v2client.patch(path,headers=users['staff']['headers'],json={'expected_version':1,'status':old}).json()
    r=v2client.patch(path,headers=users['staff']['headers'],json={'expected_version':first['version'],'status':new})
    assert r.status_code==200 and r.json()['status']==new


@pytest.mark.parametrize('id',['0','01','-1','1.0','9223372036854775808','99999999999999999999','abc'])
def test_invalid_ids_fail_safely(v2client,users,id):
    assert v2client.get(BASE+'/'+id,headers=users['staff']['headers']).status_code==422


def test_signed64_ids_nonreuse_and_pagination(v2client,v2app,users):
    a=create(v2client,users['alice'],'literal%_needle');b=create(v2client,users['alice'],'second')
    with v2app.state.sessions() as session:
        original=session.get(Ticket,int(b['id']))
        fields={c.name:getattr(original,c.name) for c in Ticket.__table__.columns if c.name!='id'}
        # Explicit INSERT (not UPDATE of a rowid) advances SQLite's insert high-water mark.
        session.add(Ticket(id=9223372036854775806,**fields));session.delete(original);session.commit()
    data=v2client.get(BASE+'/9223372036854775806',headers=users['alice']['headers']).json()
    assert data['id']=='9223372036854775806'
    assert v2client.delete(BASE+'/'+data['id']+'?expected_version=1',headers=users['admin']['headers']).status_code==204
    newer=create(v2client,users['alice'],'new highest');assert int(newer['id'])>9223372036854775806
    query=v2client.get(BASE+'?search=%25_&page_size=1',headers=users['alice']['headers']).json()
    assert query['total']==1 and query['items'][0]['id']==a['id']
    assert v2client.get(BASE+'?search=%27%20OR%201%3D1%20--',headers=users['alice']['headers']).json()['total']==0
    assert v2client.get(BASE+'?page_size=0',headers=users['alice']['headers']).status_code==422
    assert v2client.get(BASE+'?owner_id='+str(users['bob']['id']),headers=users['alice']['headers']).status_code==422


def test_dashboard_auth_and_counts(v2client,users):
    assert v2client.get('/api/v2/dashboard/stats',headers=users['alice']['headers']).status_code==403
    empty=v2client.get('/api/v2/dashboard/stats',headers=users['staff']['headers']).json();assert empty['resolution_rate']==0
    t=create(v2client,users['alice'])
    v2client.patch(BASE+'/'+t['id'],headers=users['staff']['headers'],json={'expected_version':1,'status':'RESOLVED','priority':'HIGH'})
    stats=v2client.get('/api/v2/dashboard/stats',headers=users['admin']['headers']).json()
    assert stats['total']==1 and stats['resolved']==1 and stats['high_priority']==1 and stats['resolution_rate']==100


@pytest.mark.parametrize('race',['edit','delete','deactivate','demote'])
def test_classify_rechecks_after_provider(v2client,v2app,users,race):
    ticket=create(v2client,users['alice'])
    class RacingMock:
        def request(self,title,description):
            with v2app.state.sessions() as session:
                if race=='edit':session.get(Ticket,int(ticket['id'])).version+=1
                elif race=='delete':session.delete(session.get(Ticket,int(ticket['id'])))
                elif race=='deactivate':session.get(User,users['staff']['id']).is_active=False
                else:session.get(User,users['staff']['id']).role='CUSTOMER'
                session.commit()
            return ProviderReply({'category':'BILLING','priority':'LOW','summary':'Synthetic result'})
    v2app.state.provider_factory=lambda source:RacingMock()
    response=classify(v2client,users['staff'],ticket)
    assert response.status_code=={'edit':409,'delete':404,'deactivate':401,'demote':404}[race]


def test_model_disabled_never_reads_key(v2client,v2app,users):
    from dataclasses import replace
    v2app.state.settings=replace(v2app.state.settings,ai_mode='claude')
    ticket=create(v2client,users['alice'])
    response=classify(v2client,users['staff'],ticket)
    assert response.status_code==503 and response.json()['code']=='LIVE_APPROVAL_REQUIRED'
