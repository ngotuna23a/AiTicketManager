from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import func, select

from app.models.v2_entities import AuthSession, Ticket, TicketMessage, User
from app.repositories.v2_auth import write_transaction
from app.security.auth import HASHER
from app.v2_main import create_app

BASE = '/api/v2/admin/users'


def patch(client, users, label='staff', version=1, **changes):
    return client.patch(f"{BASE}/{users[label]['id']}", headers=users['admin']['headers'],
        json={'expected_version':version, **changes})


@pytest.mark.parametrize('actor', ['anonymous', 'alice', 'staff'])
@pytest.mark.parametrize('method', ['get', 'post', 'patch'])
def test_admin_only(v2client, users, password, actor, method):
    headers = {} if actor == 'anonymous' else users[actor]['headers']
    payload = {'email':'new@synthetic.invalid','display_name':'New','password':password} if method == 'post' else {'expected_version':1,'role':'ADMIN'}
    path = BASE + (f"/{users['bob']['id']}" if method == 'patch' else '')
    kwargs = {'headers':headers, **({'json':payload} if method != 'get' else {})}
    response = getattr(v2client, method)(path, **kwargs)
    assert response.status_code == (401 if actor == 'anonymous' else 403)
    assert password not in response.text


def test_list_search_filters_pagination_and_sensitive_exclusion(v2client, users):
    headers = users['admin']['headers']
    result = v2client.get(BASE, headers=headers).json()
    assert result['total'] == 4 and len(result['items']) == 4
    for row in result['items']:
        assert set(row) == {'id','email','display_name','role','is_active','version','created_at','updated_at'}
        assert isinstance(row['id'], str)
    assert v2client.get(BASE+'?search=ALICE&role=CUSTOMER&active=true', headers=headers).json()['total'] == 1
    assert v2client.get(BASE+'?search=%25', headers=headers).json()['total'] == 0
    assert v2client.get(BASE+'?search=%5F', headers=headers).json()['total'] == 0
    assert v2client.get(BASE+'?active=false', headers=headers).json()['total'] == 0
    page = v2client.get(BASE+'?page_size=1&page=2', headers=headers).json()
    assert page['total'] == 4 and page['items'][0]['id'] == str(users['bob']['id'])
    assert v2client.get(BASE+'?page=99', headers=headers).json()['items'] == []


@pytest.mark.parametrize('query', ['page=0','page_size=101','active=yes','role=OWNER','search='+'x'*201,'search=%00','owner_id=1'])
def test_invalid_filters(v2client, users, query):
    assert v2client.get(BASE+'?'+query, headers=users['admin']['headers']).status_code == 422


def test_self_change_requires_new_login_and_never_restores_sessions(v2client, users, password):
    assert patch(v2client, users, label='bob', role='ADMIN').status_code == 200
    changed = patch(v2client, users, label='admin', role='STAFF')
    assert changed.status_code == 200
    assert v2client.get(BASE, headers=users['admin']['headers']).status_code == 401
    login = v2client.post('/api/v2/auth/login',json={'email':users['admin']['email'],'password':password})
    assert login.status_code == 200 and login.json()['user']['role'] == 'STAFF'
    assert v2client.get(BASE,headers={'Authorization':'Bearer '+login.json()['access_token']}).status_code == 403


def test_account_change_revocation_rolls_back_together(v2client, v2app, users, monkeypatch):
    from app.errors import AppError
    from app.repositories.v2_auth import AuthRepository
    original = AuthRepository.update_account
    def fail_after_update(self, *args):
        assert original(self, *args)
        raise AppError(503,'SYNTHETIC_FAILURE','Synthetic transaction failure.')
    monkeypatch.setattr(AuthRepository, 'update_account', fail_after_update)
    assert patch(v2client, users, is_active=False).status_code == 503
    with v2app.state.sessions() as db:
        user = db.get(User, users['staff']['id'])
        assert user.version == 1 and user.is_active
        assert all(row.revoked_at is None for row in db.scalars(select(AuthSession).where(AuthSession.user_id == user.id)))
    assert v2client.get('/api/v2/auth/me',headers=users['staff']['headers']).status_code == 200


def test_parallel_same_account_version_only_one_change(v2client, v2app, users):
    barrier = Barrier(2)
    def update(changes):
        with TestClient(v2app) as client:
            barrier.wait(timeout=10)
            return patch(client, users, **changes).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        a = pool.submit(update, {'role':'CUSTOMER'})
        b = pool.submit(update, {'is_active':False})
        assert sorted([a.result(),b.result()]) == [200,409]
    with v2app.state.sessions() as db:
        assert db.get(User,users['staff']['id']).version == 2


def test_create_staff_argon_duplicate_and_no_session(v2client, v2app, users, password):
    data = {'email':' NEW@Synthetic.Invalid ','display_name':' New Staff ','password':password}
    with v2app.state.sessions() as db:
        before = db.scalar(select(func.count()).select_from(AuthSession))
    response = v2client.post(BASE, json=data, headers=users['admin']['headers'])
    assert response.status_code == 201
    row = response.json()
    assert row['role'] == 'STAFF' and row['is_active'] and row['version'] == 1
    assert row['display_name'] == 'New Staff' and row['email'] == 'new@synthetic.invalid'
    assert password not in response.text and 'hash' not in response.text and 'token' not in response.text
    with v2app.state.sessions() as db:
        user = db.get(User, int(row['id']))
        assert user.password_hash.startswith('$argon2id$') and HASHER.verify(password, user.password_hash)
        assert db.scalar(select(func.count()).select_from(AuthSession)) == before
    assert v2client.post(BASE, json=data, headers=users['admin']['headers']).status_code == 409
    assert v2client.post('/api/v2/auth/login', json={'email':row['email'],'password':password}).status_code == 200


@pytest.mark.parametrize('extra', [{'role':'ADMIN'},{'is_active':False},{'password_hash':'x'},{'id':'1'},{'password':'short'}])
def test_create_strict_dto(v2client, users, password, extra):
    response = v2client.post(BASE, headers=users['admin']['headers'],
        json={'email':'new@synthetic.invalid','display_name':'New','password':password,**extra})
    assert response.status_code == 422 and password not in response.text


@pytest.mark.parametrize('data', [{},{'role':None},{'is_active':None},{'is_active':'false'},{'role':'OWNER'},
    {'password':'never accepted'},{'expected_version':True,'role':'STAFF'},{'expected_version':0,'role':'STAFF'},
    {'version':1,'role':'STAFF'}])
def test_patch_strict_dto(v2client, users, data):
    response = v2client.patch(f"{BASE}/{users['staff']['id']}", headers=users['admin']['headers'],
        json={'expected_version':1,**data})
    assert response.status_code == 422


@pytest.mark.parametrize('id', ['01','0','-1','9007199254740993.0','9223372036854775808','abc'])
def test_noncanonical_account_ids(v2client, users, id):
    assert v2client.patch(BASE+'/'+id, headers=users['admin']['headers'],json={'expected_version':1,'is_active':False}).status_code == 422


def test_missing_stale_noop_and_version_ceiling(v2client, v2app, users):
    assert v2client.patch(BASE+'/9223372036854775807',headers=users['admin']['headers'],json={'expected_version':1,'role':'STAFF'}).status_code == 404
    noop = patch(v2client, users, role='STAFF',is_active=True)
    assert noop.status_code == 200 and noop.json()['version'] == 1
    assert v2client.get('/api/v2/auth/me', headers=users['staff']['headers']).status_code == 200
    assert patch(v2client, users, version=2, is_active=False).status_code == 409
    with v2app.state.sessions() as db, write_transaction(db):
        db.get(User, users['staff']['id']).version = 9007199254740991
    assert patch(v2client, users, version=9007199254740991, is_active=False).status_code == 409


@pytest.mark.parametrize('changes', [{'role':'CUSTOMER'},{'role':'STAFF'},{'is_active':False},{'role':'CUSTOMER','is_active':False}])
def test_last_active_admin(v2client, v2app, users, changes):
    response = patch(v2client, users, label='admin', **changes)
    assert response.status_code == 409 and response.json()['code'] == 'LAST_ACTIVE_ADMIN'
    with v2app.state.sessions() as db:
        assert db.get(User, users['admin']['id']).version == 1
    assert v2client.get('/api/v2/auth/me', headers=users['admin']['headers']).status_code == 200


@pytest.mark.parametrize('changes', [{'role':'CUSTOMER'},{'is_active':False}])
def test_all_sessions_revoked_access_refresh_and_reactivate(v2client, v2app, users, password, changes):
    logins = [v2client.post('/api/v2/auth/login',json={'email':users['staff']['email'],'password':password}) for _ in range(2)]
    raw = v2client.cookies.get('refresh_token'); csrf = v2client.cookies.get('csrf_token')
    response = patch(v2client, users, **changes)
    assert response.status_code == 200 and response.json()['version'] == 2
    for headers in [users['staff']['headers'], *[{'Authorization':'Bearer '+r.json()['access_token']} for r in logins]]:
        assert v2client.get('/api/v2/auth/me', headers=headers).status_code == 401
    assert v2client.post('/api/v2/auth/refresh',headers={'Cookie':f'refresh_token={raw}; csrf_token={csrf}','X-CSRF-Token':csrf}).status_code == 401
    with v2app.state.sessions() as db:
        assert all(s.revoked_at is not None for s in db.scalars(select(AuthSession).where(AuthSession.user_id == users['staff']['id'])))
    if 'is_active' in changes:
        assert v2client.post('/api/v2/auth/login',json={'email':users['staff']['email'],'password':password}).status_code == 401
        assert patch(v2client, users, version=2, is_active=True).status_code == 200
        assert v2client.post('/api/v2/auth/refresh',headers={'Cookie':f'refresh_token={raw}; csrf_token={csrf}','X-CSRF-Token':csrf}).status_code == 401
    assert v2client.post('/api/v2/auth/login',json={'email':users['staff']['email'],'password':password}).status_code == 200
    assert patch(v2client, users, version=1, role='ADMIN').status_code == 409


@pytest.mark.parametrize('change', ['role','is_active'])
def test_parallel_last_admin_invariant(v2client, v2app, users, password, change):
    promoted = patch(v2client, users, label='bob',role='ADMIN').json()
    login = v2client.post('/api/v2/auth/login',json={'email':users['bob']['email'],'password':password})
    barrier = Barrier(2)
    def demote(label, version, headers):
        with TestClient(v2app, headers={'Origin':v2app.state.settings.frontend_origin}) as client:
            barrier.wait(timeout=10)
            return client.patch(f"{BASE}/{users[label]['id']}", headers=headers,
                json={'expected_version':version,change:'CUSTOMER' if change == 'role' else False}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        a = pool.submit(demote,'admin',1,users['admin']['headers'])
        b = pool.submit(demote,'bob',promoted['version'],{'Authorization':'Bearer '+login.json()['access_token']})
        assert sorted([a.result(),b.result()]) == [200,409]
    with v2app.state.sessions() as db:
        assert db.scalar(select(func.count()).select_from(User).where(User.role=='ADMIN',User.is_active.is_(True))) == 1


@pytest.mark.parametrize('changes', [{'role':'CUSTOMER'},{'is_active':False}])
def test_assignment_history_and_restart(v2client, v2app, v2settings, users, password, changes):
    ticket = v2client.post('/api/v2/tickets',headers=users['alice']['headers'],json={'title':'Synthetic account workflow','description':'Synthetic support request.'}).json()
    ticket = v2client.put(f"/api/v2/tickets/{ticket['id']}/assignment",headers=users['admin']['headers'],json={'expected_version':ticket['version'],'assignee_id':str(users['staff']['id'])}).json()
    posted = v2client.post(f"/api/v2/tickets/{ticket['id']}/messages",headers=users['staff']['headers'],json={'expected_version':ticket['version'],'body':'Synthetic reply'}).json()
    assert patch(v2client, users, **changes).status_code == 200
    for path in [f"/api/v2/tickets/{ticket['id']}", '/api/v2/auth/me']:
        assert v2client.get(path,headers=users['staff']['headers']).status_code == 401
    if 'role' in changes:
        login = v2client.post('/api/v2/auth/login',json={'email':users['staff']['email'],'password':password})
        headers = {'Authorization':'Bearer '+login.json()['access_token'], 'Idempotency-Key':'synthetic-denied-account'}
        for path in ['', '/classify', '/messages']:
            method = v2client.patch if path == '' else v2client.post
            data = {'expected_version':posted['ticket']['version'], **({'status':'IN_PROGRESS'} if not path else {'body':'Forbidden'} if path == '/messages' else {})}
            assert method(f"/api/v2/tickets/{ticket['id']}"+path,headers=headers,json=data).status_code in (403,404)
    options = v2client.get('/api/v2/staff/assignees',headers=users['admin']['headers']).json()
    assert str(users['staff']['id']) not in [row['id'] for row in options]
    denied = v2client.put(f"/api/v2/tickets/{ticket['id']}/assignment",headers=users['admin']['headers'],json={'expected_version':posted['ticket']['version'],'assignee_id':str(users['staff']['id'])})
    assert denied.status_code == 422
    with v2app.state.sessions() as db:
        assert db.get(Ticket, int(ticket['id'])).assignee_id == users['staff']['id']
        assert db.scalar(select(func.count()).select_from(TicketMessage)) == 1
    with TestClient(create_app(v2settings), headers={'Origin':v2settings.frontend_origin}) as restarted:
        detail = restarted.get(f"/api/v2/tickets/{ticket['id']}",headers=users['admin']['headers'])
        assert detail.status_code == 200 and detail.json()['assignee_id'] == str(users['staff']['id'])
        assert restarted.put(f"/api/v2/tickets/{ticket['id']}/assignment",headers=users['admin']['headers'],json={'expected_version':posted['ticket']['version'],'assignee_id':None}).status_code == 200
