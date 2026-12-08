import secrets

import jwt
import pytest
from sqlalchemy import select

from app.models.v2_entities import RefreshToken, User
from app.security.auth import HASHER, digest
from app.v2_main import create_app
from fastapi.testclient import TestClient

PREFIX='/api/v2/auth'


def test_register_normalizes_and_hashes(v2client, v2app, password):
    response=v2client.post(PREFIX+'/register',json={'email':'  NEW@Synthetic.Invalid ','display_name':' New User ','password':password})
    assert response.status_code==201
    data=response.json(); assert data['role']=='CUSTOMER' and data['email']=='new@synthetic.invalid'
    assert 'password' not in response.text and password not in response.text
    with v2app.state.sessions() as session:
        row=session.scalar(select(User)); assert row.password_hash.startswith('$argon2id$')
        assert row.password_hash!=password and HASHER.verify(password,row.password_hash)
    assert v2client.post(PREFIX+'/register',json={'email':'new@synthetic.invalid','display_name':'Duplicate','password':password}).status_code==409


@pytest.mark.parametrize('extra',[{'role':'ADMIN'},{'role':'STAFF'},{'is_active':True},{'id':'1'},{'password_hash':'forged'}])
def test_registration_mass_assignment_denied(v2client,password,extra):
    r=v2client.post(PREFIX+'/register',json={'email':'new@synthetic.invalid','display_name':'User','password':password,**extra})
    assert r.status_code==422 and password not in r.text


@pytest.mark.parametrize('change',[{'password':'short'},{'password':'x'*129},{'password':123456789012345},{'display_name':'   '},{'display_name':'bad\x00name'},{'email':'a@@b.invalid'},{'email':'a..b@host.invalid'}])
def test_registration_validation(v2client,password,change):
    assert v2client.post(PREFIX+'/register',json={'email':'new@synthetic.invalid','display_name':'Name','password':password,**change}).status_code==422


def test_cookie_security_refresh_reload_logout(v2client,v2app,users,password):
    login=v2client.post(PREFIX+'/login',json={'email':users['alice']['email'],'password':password})
    access=login.json()['access_token']; old=v2client.cookies.get('refresh_token'); csrf=v2client.cookies.get('csrf_token')
    cookie=';'.join(login.headers.get_list('set-cookie')).lower()
    assert 'httponly' in cookie and 'samesite=lax' in cookie and 'path=/api/v2/auth' in cookie
    with v2app.state.sessions() as session:
        assert session.get(RefreshToken,digest(old)) is not None
        assert session.get(RefreshToken,old) is None
    rotated=v2client.post(PREFIX+'/refresh',headers={'X-CSRF-Token':csrf})
    assert rotated.status_code==200 and v2client.cookies.get('refresh_token')!=old
    assert v2client.get(PREFIX+'/me',headers={'Authorization':'Bearer '+access}).status_code==200
    new_access=rotated.json()['access_token']
    logout=v2client.post(PREFIX+'/logout',headers={'X-CSRF-Token':v2client.cookies.get('csrf_token')})
    assert logout.status_code==204 and not v2client.cookies.get('refresh_token')
    assert v2client.get(PREFIX+'/me',headers={'Authorization':'Bearer '+new_access}).status_code==401


def test_refresh_replay_revokes_family(v2client,users,password):
    login=v2client.post(PREFIX+'/login',json={'email':users['alice']['email'],'password':password})
    old=v2client.cookies.get('refresh_token'); csrf=v2client.cookies.get('csrf_token')
    first=v2client.post(PREFIX+'/refresh',headers={'X-CSRF-Token':csrf}); assert first.status_code==200
    replay=v2client.post(PREFIX+'/refresh',headers={'Cookie':f'refresh_token={old}; csrf_token={csrf}','X-CSRF-Token':csrf})
    assert replay.status_code==401
    assert v2client.get(PREFIX+'/me',headers={'Authorization':'Bearer '+first.json()['access_token']}).status_code==401


@pytest.mark.parametrize('headers',[{}, {'X-CSRF-Token':'forged'}, {'Origin':'https://evil.invalid','X-CSRF-Token':'forged'}])
def test_csrf_denied_without_consuming_token(v2client,v2app,users,password,headers):
    v2client.post(PREFIX+'/login',json={'email':users['alice']['email'],'password':password})
    raw=v2client.cookies.get('refresh_token')
    assert v2client.post(PREFIX+'/refresh',headers=headers).status_code==403
    with v2app.state.sessions() as session:assert session.get(RefreshToken,digest(raw)).consumed_at is None


def test_wrong_origin_and_generic_credentials(v2client,users,password,v2app):
    assert v2client.post(PREFIX+'/login',headers={'Origin':'null'},json={'email':users['alice']['email'],'password':password}).status_code==403
    wrong=v2client.post(PREFIX+'/login',json={'email':users['alice']['email'],'password':password+'bad'})
    absent=v2client.post(PREFIX+'/login',json={'email':'absent@synthetic.invalid','password':password})
    assert wrong.status_code==absent.status_code==401 and wrong.json()==absent.json()
    with v2app.state.sessions() as session:
        user=session.get(User,users['alice']['id']);user.is_active=False;session.commit()
    inactive=v2client.post(PREFIX+'/login',json={'email':users['alice']['email'],'password':password})
    assert inactive.json()==absent.json()


@pytest.mark.parametrize('kind',['expired','future','wrong-aud','wrong-issuer','bad-sub','numeric-sub','exp-string','extra-role','wrong-signature','unsigned'])
def test_jwt_adversarial(v2client,v2app,users,clock,kind):
    original=users['alice']['headers']['Authorization'].split()[1]
    claims=jwt.decode(original,options={'verify_signature':False})
    if kind=='expired':claims.update(iat=clock[0]-1000,nbf=clock[0]-1000,exp=clock[0]-1)
    if kind=='future':claims.update(iat=clock[0]+100,nbf=clock[0]+100,exp=clock[0]+200)
    if kind=='wrong-aud':claims['aud']='evil'
    if kind=='wrong-issuer':claims['iss']='evil'
    if kind=='bad-sub':claims['sub']='01'
    if kind=='numeric-sub':claims['sub']=1
    if kind=='exp-string':claims['exp']=str(claims['exp'])
    if kind=='extra-role':claims['role']='ADMIN'
    key=v2app.state.settings.jwt_secret if kind!='wrong-signature' else secrets.token_urlsafe(48)
    forged=jwt.encode(claims,'' if kind=='unsigned' else key,algorithm='none' if kind=='unsigned' else 'HS256')
    r=v2client.get(PREFIX+'/me',headers={'Authorization':'Bearer '+forged})
    assert r.status_code==401 and forged not in r.text


def test_expiry_revocation_and_current_db_role(v2client,v2app,users,clock):
    headers=users['alice']['headers'];assert v2client.get(PREFIX+'/me',headers=headers).json()['role']=='CUSTOMER'
    with v2app.state.sessions() as session:
        user=session.get(User,users['alice']['id']);user.role='STAFF';session.commit()
    assert v2client.get(PREFIX+'/me',headers=headers).json()['role']=='STAFF'
    clock[0]+=901
    assert v2client.get(PREFIX+'/me',headers=headers).status_code==401


def test_throttle_persisted_and_resets(v2client,users,password,clock):
    body={'email':'no@synthetic.invalid','password':password}
    assert [v2client.post(PREFIX+'/login',json=body).status_code for _ in range(6)]==[401]*5+[429]
    clock[0]+=901
    assert v2client.post(PREFIX+'/login',json=body).status_code==401


def test_ip_rejection_does_not_allocate_unique_account_buckets(v2client,v2app,password):
    from sqlalchemy import func
    from app.models.v2_entities import ThrottleBucket
    statuses=[v2client.post(PREFIX+'/login',json={'email':f'unknown{i}@synthetic.invalid','password':password}).status_code for i in range(120)]
    assert statuses[:20]==[401]*20 and statuses[20:]==[429]*100
    with v2app.state.sessions() as session:
        assert session.scalar(select(func.count()).select_from(ThrottleBucket))==21


def test_no_legacy_or_future_routes_and_body_limit(v2client):
    for path in ['/tickets','/dashboard/stats']:
        assert v2client.get(path).status_code==404
    assert v2client.get('/api/v2/admin/users').status_code==401
    assert v2client.get('/api/v2/tickets/1/messages').status_code==401
    assert v2client.put('/api/v2/tickets/1/assignment',json={'expected_version':1,'assignee_id':None}).status_code==401
    assert v2client.get(PREFIX+'/me').status_code==401
    assert v2client.post(PREFIX+'/register',content=b'x'*17000,headers={'Content-Type':'application/json'}).status_code==413
    assert v2client.get(PREFIX+'/me').headers['cache-control']=='no-store'


def test_secure_cookie_default(new_settings,password):
    settings=new_settings(cookie_secure=True)
    with TestClient(create_app(settings),headers={'Origin':settings.frontend_origin}) as client:
        client.post(PREFIX+'/register',json={'email':'secure@synthetic.invalid','display_name':'Secure','password':password})
        login=client.post(PREFIX+'/login',json={'email':'secure@synthetic.invalid','password':password})
        assert all('Secure' in h for h in login.headers.get_list('set-cookie'))


def test_empty_secret_fails_before_database_creation(new_settings):
    settings=new_settings(jwt_secret='')
    with pytest.raises(ValueError), TestClient(create_app(settings)):
        pass


def test_json_media_type_and_runtime_contract(v2client,v2app):
    from fastapi import FastAPI
    from openapi_spec_validator import validate
    assert v2client.post(PREFIX+'/register',content='{}').status_code==415
    assert v2client.post(PREFIX+'/login',content='{}',headers={'Content-Type':'text/plain'}).status_code==415
    spec=v2client.get('/openapi.json').json();validate(spec)
    expected={(path,verb,op['operationId']) for path,item in spec['paths'].items() for verb,op in item.items() if verb in {'get','post','put','patch','delete'}}
    # Framework generator expands included routers; canonical serving remains3.0.3.
    runtime=FastAPI.openapi(v2app)
    actual={(path.removeprefix('/api/v2'),method,op['operationId']) for path,item in runtime['paths'].items() for method,op in item.items() if method in {'get','post','put','patch','delete'}}
    assert len(expected)==19 and actual==expected
