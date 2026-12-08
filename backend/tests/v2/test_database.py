import hashlib
from pathlib import Path
import sqlite3

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import inspect, text

from app.schemas.v2 import Register
from app.services.v2.bootstrap import bootstrap_database
from app.v2_main import create_app


def test_initial_migration_schema_subset_restart_and_persistence(v2app,v2client,v2settings,password):
    v2client.post('/api/v2/auth/register',json={'email':'persistent@synthetic.invalid','display_name':'Persistent','password':password})
    tables=inspect(v2app.state.engine).get_table_names()
    assert not any('message' in t or 'assignment' in t for t in tables)
    with v2app.state.engine.connect() as con:
        assert con.scalar(text('SELECT version_num FROM alembic_version'))=='v2_0001'
        assert not con.execute(text('PRAGMA foreign_key_check')).all()
    with TestClient(create_app(v2settings),headers={'Origin':v2settings.frontend_origin}) as restarted:
        assert restarted.post('/api/v2/auth/login',json={'email':'persistent@synthetic.invalid','password':password}).status_code==200


def test_legacy_synthetic_database_refused_without_mutation(new_settings,tmp_path):
    settings=new_settings();path=Path(settings.database_url.removeprefix('sqlite:///'))
    with sqlite3.connect(path) as db:db.execute('CREATE TABLE tickets(id INTEGER PRIMARY KEY,title TEXT)')
    before=hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(ValueError),TestClient(create_app(settings)):
        pass
    assert hashlib.sha256(path.read_bytes()).hexdigest()==before


def test_bootstrap_new_file_and_existing_refusal(tmp_path,password):
    path=tmp_path/'bootstrap.db'
    admin=Register(email='initial-admin@synthetic.invalid',display_name='Synthetic Admin',password=password)
    staff=Register(email='initial-staff@synthetic.invalid',display_name='Synthetic Staff',password=password)
    bootstrap_database(path,admin,staff)
    before=hashlib.sha256(path.read_bytes()).hexdigest()
    with sqlite3.connect(path) as db:
        roles=db.execute('SELECT role,password_hash FROM users ORDER BY id').fetchall()
        assert [r[0] for r in roles]==['ADMIN','STAFF'] and all(r[1].startswith('$argon2id$') for r in roles)
    with pytest.raises(ValueError):bootstrap_database(path,admin,staff)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==before


def test_insecure_cookie_configuration_rejected(new_settings):
    settings=new_settings(frontend_origin='https://public.example.invalid',cookie_secure=False)
    with pytest.raises(ValueError),TestClient(create_app(settings)):
        pass
