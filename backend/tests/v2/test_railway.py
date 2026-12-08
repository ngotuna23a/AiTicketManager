import json
import os

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import select

from app.models.v2_entities import User
from app.railway_runtime import DATABASE_FILE, SECRET_FILE, prepare, web_app
from app.v2_database import build_database

ORIGIN = 'https://synthetic-demo.up.railway.app'


@pytest.fixture
def deployment(tmp_path):
    data = tmp_path/'volume'; data.mkdir()
    frontend = tmp_path/'frontend'; frontend.mkdir(); (frontend/'assets').mkdir()
    (frontend/'index.html').write_text('<html><body>synthetic production build</body></html>', encoding='utf-8')
    (frontend/'assets/app.js').write_text('console.log("synthetic");', encoding='utf-8')
    return data, frontend


def test_bootstrap_private_persistent_and_no_secret_response(deployment):
    data, frontend = deployment
    settings = prepare(data, ORIGIN)
    private = json.loads((data/SECRET_FILE).read_text(encoding='utf-8'))
    assert settings.cookie_secure and settings.ai_mode == 'mock' and not settings.live_approved
    assert settings.jwt_secret == prepare(data, ORIGIN).jwt_secret
    if os.name != 'nt':
        assert (data/SECRET_FILE).stat().st_mode & 0o777 == 0o600
    engine, sessions, _ = build_database(settings.database_url)
    with sessions() as session:
        users = session.scalars(select(User).order_by(User.id)).all()
        assert [u.role for u in users] == ['ADMIN','STAFF']
        assert all(u.password_hash.startswith('$argon2id$') and u.password_hash != private[key]['password'] for u,key in zip(users,['admin','staff']))
    engine.dispose()
    with TestClient(web_app(settings, frontend), base_url=ORIGIN, headers={'Origin':ORIGIN}) as client:
        for route in ['/','/login','/customer/tickets/1','/staff/tickets/1','/admin/accounts']:
            result = client.get(route)
            assert result.status_code == 200 and 'synthetic production build' in result.text
            assert private['jwt_secret'] not in result.text
        assert client.get('/assets/app.js').status_code == 200
        for path in ['/api/v2/not-real', '/.env','/'+SECRET_FILE,'/'+DATABASE_FILE,'/unknown','/assets/../'+SECRET_FILE]:
            assert client.get(path).status_code == 404
        assert client.get('/api/v2/admin/users').status_code == 401
        assert client.get('/openapi.json').json()['x-ai-mode'] == 'MOCK'


def test_https_cookie_and_restart_persistence(deployment):
    data, frontend = deployment
    settings = prepare(data, ORIGIN)
    credentials = json.loads((data/SECRET_FILE).read_text(encoding='utf-8'))['staff']
    with TestClient(web_app(settings, frontend), base_url=ORIGIN, headers={'Origin':ORIGIN}) as client:
        response = client.post('/api/v2/auth/login', json={'email':credentials['email'],'password':credentials['password']})
        assert response.status_code == 200
        cookie = ';'.join(response.headers.get_list('set-cookie')).lower()
        assert 'secure' in cookie and 'httponly' in cookie and 'samesite=lax' in cookie
        token = response.json()['access_token']
        raw, csrf = client.cookies.get('refresh_token'), client.cookies.get('csrf_token')
    restarted = prepare(data, ORIGIN)
    with TestClient(web_app(restarted, frontend), base_url=ORIGIN, headers={'Origin':ORIGIN}) as client:
        assert client.get('/api/v2/auth/me', headers={'Authorization':'Bearer '+token}).status_code == 200
        response = client.post('/api/v2/auth/refresh',headers={'Cookie':f'refresh_token={raw}; csrf_token={csrf}','X-CSRF-Token':csrf})
        assert response.status_code == 200 and response.json()['user']['role'] == 'STAFF'


@pytest.mark.parametrize('origin', ['http://localhost:5173','https://synthetic.invalid/path','https://user@synthetic.invalid'])
def test_origin_rejected_before_creating_files(deployment, origin):
    data, _ = deployment
    with pytest.raises(ValueError):prepare(data, origin)
    assert list(data.iterdir()) == []


def test_existing_unknown_database_never_bootstrapped(deployment):
    data, _ = deployment; database = data/DATABASE_FILE; database.write_bytes(b'synthetic existing data')
    with pytest.raises(ValueError):prepare(data, ORIGIN)
    assert database.read_bytes() == b'synthetic existing data' and not (data/SECRET_FILE).exists()


def test_corrupt_private_state_never_replaced(deployment):
    data, _ = deployment; private = data/SECRET_FILE; private.write_text('{}', encoding='utf-8')
    with pytest.raises(ValueError):prepare(data, ORIGIN)
    assert private.read_text(encoding='utf-8') == '{}' and not (data/DATABASE_FILE).exists()


def test_refuse_missing_volume_or_assets(deployment):
    data, frontend = deployment
    with pytest.raises(ValueError):prepare(data/'missing', ORIGIN)
    settings = prepare(data, ORIGIN)
    with pytest.raises(ValueError):web_app(settings, frontend/'missing')
