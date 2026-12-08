from dataclasses import replace
import secrets
import time

from fastapi.testclient import TestClient
import pytest

from app.models.v2_entities import User
from app.repositories.v2_auth import now, write_transaction
from app.security.auth import HASHER
from app.v2_config import V2Settings
from app.v2_main import create_app


@pytest.fixture
def v2settings(tmp_path):
    return V2Settings(database_url='sqlite:///' + (tmp_path/'v2-test.db').as_posix(),
        jwt_secret=secrets.token_urlsafe(48), cookie_secure=False)


@pytest.fixture
def clock():
    return [int(time.time())]


@pytest.fixture
def v2app(v2settings, clock):
    def forbidden_key(provider):
        raise AssertionError('Offline implementation must not resolve a provider credential.')
    return create_app(v2settings, clock=lambda:clock[0], key_loader=forbidden_key)


@pytest.fixture
def v2client(v2app):
    with TestClient(v2app, raise_server_exceptions=False, headers={'Origin':v2app.state.settings.frontend_origin}) as client:
        yield client


@pytest.fixture
def password():
    return secrets.token_urlsafe(24)


@pytest.fixture
def users(v2app, v2client, password):
    result = {}
    for label, role in [('alice','CUSTOMER'),('bob','CUSTOMER'),('staff','STAFF'),('admin','ADMIN')]:
        email = label+'@synthetic.invalid'
        with v2app.state.sessions() as session, write_transaction(session):
            user = User(email_normalized=email, display_name=label.title(), password_hash=HASHER.hash(password),
                role=role, is_active=True, version=1, created_at=now(), updated_at=now())
            session.add(user); session.flush(); uid=user.id
        response = v2client.post('/api/v2/auth/login',json={'email':email,'password':password})
        assert response.status_code == 200
        result[label]={'id':uid,'email':email,'role':role,'headers':{'Authorization':'Bearer '+response.json()['access_token']}}
    return result


@pytest.fixture
def new_settings(v2settings, tmp_path):
    def make(**kwargs):
        return replace(v2settings, database_url='sqlite:///' + (tmp_path/(secrets.token_hex(5)+'.db')).as_posix(), **kwargs)
    return make
