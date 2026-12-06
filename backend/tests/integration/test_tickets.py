import pytest
from sqlalchemy import select, text, update
from sqlalchemy.exc import IntegrityError

from app.database import initialize
from app.errors import AppError
from app.models.entities import Category, Ticket


def test_create_defaults(client, app):
    class Never:
        def classify(self, *args):
            raise AssertionError("Create must not invoke AI")
    app.state.classifier = Never()
    response = client.post("/tickets", json={"title": " Demo ", "description": " Synthetic "})
    assert response.status_code == 201
    ticket = response.json()
    assert (ticket['title'], ticket['description'], ticket['status'], ticket['priority']) == ('Demo', 'Synthetic', 'OPEN', 'MEDIUM')
    assert all(ticket[key] is None for key in ['category','summary','classification_source','classified_at'])
    assert ticket['created_at'].endswith('Z')
    assert client.get(f"/tickets/{ticket['id']}").json() == ticket


def test_input_validation(client):
    bad = [{}, {'title':' ', 'description':'ok'}, {'title':'x'*121,'description':'ok'}, {'title':'ok','description':'x'*2001}, {'title':None,'description':'ok'}, {'title':1,'description':'ok'}, {'title':'ok','description':'ok','summary':'no'}]
    for body in bad:
        r = client.post('/tickets', json=body)
        assert r.status_code == 422
        assert r.json()['error']['code'] == 'VALIDATION_ERROR'
    assert client.get('/tickets').json() == []


def test_nul_text_rejected_before_database(client, create):
    original=create()
    for field in ['title','description']:
        body={'title':'Demo','description':'Synthetic',field:'\x00Synthetic'}
        assert client.post('/tickets',json=body).status_code==422
        assert client.patch(f"/tickets/{original['id']}",json={field:'\x00Synthetic'}).status_code==422
    assert client.get(f"/tickets/{original['id']}").json()==original


def test_nul_ai_summary_preserves_classification(client, create, app):
    ticket=create();path=f"/tickets/{ticket['id']}"
    before=client.post(path+'/classify').json()
    class Invalid:
        source='MOCK'
        def classify(self,*args):return {'category':'OTHER','priority':'LOW','summary':'\x00Synthetic'}
    app.state.classifier=Invalid()
    assert client.post(path+'/classify').status_code==502
    assert client.get(path).json()==before


def test_filters_order(client, create, app):
    a,b,c = create(),create(),create()
    client.patch(f"/tickets/{a['id']}",json={'status':'IN_PROGRESS','priority':'HIGH'})
    client.patch(f"/tickets/{b['id']}",json={'priority':'HIGH'})
    with app.state.sessions() as s:
        stamp = s.get(Ticket,a['id']).created_at
        s.execute(update(Ticket).values(created_at=stamp)); s.commit()
    assert [t['id'] for t in client.get('/tickets').json()] == [c['id'],b['id'],a['id']]
    assert len(client.get('/tickets?priority=HIGH').json()) == 2
    assert len(client.get('/tickets?status=IN_PROGRESS').json()) == 1
    assert client.get('/tickets?status=IN_PROGRESS&priority=HIGH').json()[0]['id'] == a['id']
    assert client.get('/tickets?status=RESOLVED').json() == []
    assert client.get('/tickets?status=BAD').status_code == 422
    assert client.get('/tickets?priority=BAD').status_code == 422


def test_detail_not_found(client):
    for method,path in [('get','/tickets/999'),('patch','/tickets/999'),('delete','/tickets/999'),('post','/tickets/999/classify')]:
        kwargs = {'json':{'status':'RESOLVED'}} if method=='patch' else {}
        assert getattr(client,method)(path,**kwargs).status_code == 404
    assert client.get('/tickets/abc').status_code == 422
    assert client.get('/tickets/0').status_code == 422


def test_sqlite_identifier_bounds(client):
    for id,status in [(9223372036854775808,422),(9223372036854775807,404)]:
        path=f'/tickets/{id}'
        for method,url,kwargs in [('get',path,{}),('patch',path,{'json':{'status':'OPEN'}}),('delete',path,{}),('post',path+'/classify',{})]:
            assert getattr(client,method)(url,**kwargs).status_code==status


def test_patch_rules(client, create):
    ticket=create(); path=f"/tickets/{ticket['id']}"
    changed=client.patch(path,json={'status':'RESOLVED','priority':'LOW','category':'ACCOUNT'}).json()
    assert changed['title']==ticket['title'] and changed['category']=='ACCOUNT'
    assert client.patch(path,json={'status':'OPEN'}).json()['category']=='ACCOUNT'
    assert client.patch(path,json={'category':None}).json()['category'] is None
    for body in [{},{'status':None},{'title':None},{'description':' '},{'summary':'x'},{'id':2},{'category':'NO'},{'priority':'NO'},{'status':'NO'}]:
        assert client.patch(path,json=body).status_code==422


def test_delete_empty(client, create):
    ticket=create(); path=f"/tickets/{ticket['id']}"
    response=client.delete(path)
    assert response.status_code==204 and response.content==b''
    assert client.get(path).status_code==404
    assert client.get('/tickets').json()==[]


def test_stats(client, create):
    stats=client.get('/dashboard/stats').json()
    assert stats=={'total':0,'by_status':{'OPEN':0,'IN_PROGRESS':0,'RESOLVED':0},'by_priority':{'LOW':0,'MEDIUM':0,'HIGH':0}}
    a=create();create()
    client.patch(f"/tickets/{a['id']}",json={'status':'RESOLVED','priority':'HIGH'})
    stats=client.get('/dashboard/stats').json()
    assert stats['total']==2 and stats['by_status']['OPEN']==1 and stats['by_status']['RESOLVED']==1
    assert stats['by_priority']=={'LOW':0,'MEDIUM':1,'HIGH':1}


def test_classification_persistence(client, create):
    ticket=create();path=f"/tickets/{ticket['id']}"
    r=client.post(path+'/classify');assert r.status_code==200
    result=r.json()
    assert result['category']=='BILLING' and result['classification_source']=='MOCK' and result['classified_at']
    assert result['status']==ticket['status'] and result['summary']
    assert client.get(path).json()==result


@pytest.mark.parametrize('status',[502,503,504])
def test_classification_error_unchanged(client, create, app, status):
    ticket=create();path=f"/tickets/{ticket['id']}"
    before=client.post(path+'/classify').json()
    class Failure:
        source='GEMINI'
        def classify(self,*args):
            raise AppError(status,'AI_ERROR','Safe AI error.')
    app.state.classifier=Failure()
    r=client.post(path+'/classify');assert r.status_code==status
    assert client.get(path).json()==before


def test_fk_seed_and_rollback(client, app, create):
    create()
    initialize(app.state.engine); initialize(app.state.engine)
    with app.state.sessions() as s:
        assert s.execute(text('PRAGMA foreign_keys')).scalar()==1
        assert len(s.scalars(select(Category)).all())==4
        with pytest.raises(IntegrityError):
            s.execute(update(Ticket).values(category_id=999))
        s.rollback()
        assert s.scalar(select(Ticket)).category_id is None


def test_cors_and_safe_internal_error(client, app):
    assert client.options('/tickets',headers={'Origin':'http://127.0.0.1:5173','Access-Control-Request-Method':'POST'}).headers['access-control-allow-origin']=='http://127.0.0.1:5173'
    assert 'access-control-allow-origin' not in client.get('/tickets',headers={'Origin':'https://untrusted.example'}).headers
    original=app.state.sessions
    def fail(): raise RuntimeError('PRIVATE_PROVIDER_RESPONSE')
    app.state.sessions=fail
    r=client.get('/tickets')
    assert r.status_code==500 and 'PRIVATE' not in r.text
    app.state.sessions=original
