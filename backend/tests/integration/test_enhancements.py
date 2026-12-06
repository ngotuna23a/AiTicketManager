import pytest
from sqlalchemy import update

from app.models.entities import Ticket


def test_literal_search_and_combined_filters(client, create):
    match=create(title='Synthetic 100%_complete',description='Invoice clarification')
    create(title='Synthetic 100Xcomplete',description='Unrelated')
    client.patch(f"/tickets/{match['id']}",json={'category':'BILLING','priority':'HIGH'})
    for q in ['100%_', '  INVOICE  ']:
        r=client.get('/tickets',params={'q':q,'category':'BILLING','status':'OPEN','priority':'HIGH'})
        assert r.status_code==200 and [t['id'] for t in r.json()]==[match['id']]
    assert client.get('/tickets',params={'q':"x' OR 1=1 --"}).json()==[]
    assert client.get('/tickets',params={'category':'ACCOUNT'}).json()==[]
    assert len(client.get('/tickets',params={'q':'   '}).json())==2


def test_pagination_default_compatibility_and_headers(client,create):
    tickets=[create() for _ in range(12)]
    all_records=client.get('/tickets')
    assert len(all_records.json())==12 and 'X-Total-Count' not in all_records.headers
    first=client.get('/tickets?page=1',headers={'Origin':'http://127.0.0.1:5173'})
    assert len(first.json())==10
    assert first.headers['X-Total-Count']=='12' and first.headers['X-Page']=='1' and first.headers['X-Page-Size']=='10'
    assert 'X-Total-Count' in first.headers['access-control-expose-headers']
    second=client.get('/tickets?page=2')
    assert [t['id'] for t in second.json()]==[tickets[1]['id'],tickets[0]['id']]
    custom=client.get('/tickets?page_size=3')
    assert len(custom.json())==3 and custom.headers['X-Page']=='1'
    empty=client.get('/tickets?page=100&page_size=3')
    assert empty.json()==[] and empty.headers['X-Total-Count']=='12'


def test_paged_total_uses_same_filters(client,create):
    tickets=[create(title=f'Synthetic invoice {i}') for i in range(4)]
    create(title='Different title')
    for ticket in tickets[:3]:client.patch(f"/tickets/{ticket['id']}",json={'category':'BILLING','priority':'HIGH'})
    r=client.get('/tickets',params={'q':'invoice','category':'BILLING','priority':'HIGH','status':'OPEN','page_size':2})
    assert len(r.json())==2 and r.headers['X-Total-Count']=='3'
    empty=client.get('/tickets?status=RESOLVED&page=1')
    assert empty.json()==[] and empty.headers['X-Total-Count']=='0'


def test_stable_sort_orders(client,create,app):
    a,b,c=create(),create(),create()
    client.patch(f"/tickets/{a['id']}",json={'priority':'HIGH'})
    client.patch(f"/tickets/{c['id']}",json={'priority':'LOW'})
    with app.state.sessions() as s:
        stamp=s.get(Ticket,a['id']).created_at
        s.execute(update(Ticket).values(created_at=stamp,updated_at=stamp));s.commit()
    expected={'newest':[c['id'],b['id'],a['id']],'oldest':[a['id'],b['id'],c['id']],
              'priority':[a['id'],b['id'],c['id']],'updated':[c['id'],b['id'],a['id']]}
    for sort,ids in expected.items():
        assert [t['id'] for t in client.get('/tickets',params={'sort':sort}).json()]==ids


@pytest.mark.parametrize('query',['page=0','page=1000001','page_size=0','page_size=101','sort=arbitrary','category=NO','q='+('x'*201),'q=%00'])
def test_invalid_browse_parameters(client,query):
    r=client.get('/tickets?'+query)
    assert r.status_code==422 and r.json()['error']['code']=='VALIDATION_ERROR'


@pytest.mark.parametrize('start',['OPEN','IN_PROGRESS','RESOLVED'])
def test_status_transition_policy_preserved(client,create,start):
    ticket=create();path=f"/tickets/{ticket['id']}"
    for target in ['OPEN','IN_PROGRESS','RESOLVED']:
        assert client.patch(path,json={'status':start}).status_code==200
        r=client.patch(path,json={'status':target})
        assert r.status_code==200 and r.json()['status']==target
    assert client.patch(path,json={'status':'CLOSED'}).status_code==422
