from dataclasses import replace
import hashlib
from pathlib import Path
import sqlite3
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest

from app import v2_migrate
from app.v2_main import create_app
from app.security.auth import issue_access


@pytest.fixture
def old_db(tmp_path,monkeypatch):
    monkeypatch.setattr(v2_migrate,'SYNTHETIC_ROOT',tmp_path)
    path=tmp_path/'old-v2.db'
    with sqlite3.connect(path) as db:
        db.executescript((Path(__file__).parents[1]/'fixtures/v2_0001.sql').read_text(encoding='utf-8'))
        stamp='2026-12-08 10:00:00'
        for uid,role in [(1,'CUSTOMER'),(2,'STAFF')]:
            db.execute('INSERT INTO users VALUES (?,?,?,?,?,?,?,?,?)',(uid,f'old{uid}@synthetic.invalid','Synthetic','synthetic-hash-not-a-login',role,1,1,stamp,stamp))
        db.execute('INSERT INTO auth_sessions VALUES (?,?,?,?)',('synthetic-session',1,2000000000,None))
        db.execute('INSERT INTO refresh_tokens VALUES (?,?,?,?)',('synthetic-digest','synthetic-session',2000000000,None))
        db.execute('INSERT INTO tickets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',(9007199254740993,1,'Old title','Old description','OPEN','MEDIUM',1,'Old summary','MOCK',stamp,5,stamp,stamp))
        budget=db.execute('SELECT id FROM ai_budget_accounts').fetchone()[0]
        db.execute('INSERT INTO live_approval_grants VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',('synthetic-grant',budget,'CLAUDE','claude-haiku-5-5','Offline preservation fixture',2000000000,None,1,1,550000,550000,1,1))
        db.execute('UPDATE ai_budget_accounts SET spent_micro_usd=175,reserved_micro_usd=550000')
        db.execute('INSERT INTO ai_operations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',('synthetic-operation','synthetic-grant',9007199254740993,1,'synthetic-key','synthetic-fingerprint',5,'CLAUDE','claude-haiku-5-5','UNSETTLED',550000,None,None,None,'historical-card',None,stamp,None))
    return path


def test_true_0001_upgrade_preserves_every_existing_table_row_and_sequence(old_db):
    with sqlite3.connect(old_db) as db:
        tables=[r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name!='alembic_version'")]
        columns={name:[c[1] for c in db.execute('PRAGMA table_info('+name+')')] for name in tables}
        before={name:db.execute('SELECT '+','.join(columns[name])+' FROM '+name).fetchall() for name in tables}
        assert 'assignee_id' not in columns['tickets'] and 'ticket_messages' not in tables
    v2_migrate.upgrade_synthetic(old_db)
    with sqlite3.connect(old_db) as db:
        assert db.execute('SELECT version_num FROM alembic_version').fetchone()==('v2_0002',)
        for name in tables:assert db.execute('SELECT '+','.join(columns[name])+' FROM '+name).fetchall()==before[name]
        assert db.execute('SELECT assignee_id FROM tickets').fetchone()==(None,)
        assert db.execute('PRAGMA foreign_key_check').fetchall()==[]
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('UPDATE tickets SET assignee_id=2')
        with pytest.raises(sqlite3.IntegrityError):db.execute('UPDATE tickets SET assignee_id=999')
        db.execute("INSERT INTO ticket_messages(ticket_id,sender_id,body,created_at) VALUES(9007199254740993,1,'Synthetic preserved thread','2026-12-08')")
        assert db.execute('SELECT body FROM ticket_messages').fetchone()==('Synthetic preserved thread',)


def test_startup_refuses_old_revision_without_modifying_it(old_db,v2settings):
    before=hashlib.sha256(old_db.read_bytes()).hexdigest()
    with pytest.raises(ValueError),TestClient(create_app(replace(v2settings,database_url='sqlite:///'+old_db.as_posix()))):pass
    assert hashlib.sha256(old_db.read_bytes()).hexdigest()==before


def test_synthetic_upgrade_refuses_outside_lab_before_open(tmp_path,monkeypatch):
    path=tmp_path/'outside.db';path.write_bytes(b'Synthetic marker - must not open')
    monkeypatch.setattr(v2_migrate,'SYNTHETIC_ROOT',tmp_path/'lab')
    before=path.read_bytes()
    with pytest.raises(ValueError):v2_migrate.upgrade_synthetic(path)
    assert path.read_bytes()==before


def test_upgrade_refuses_already_upgraded_database(old_db):
    v2_migrate.upgrade_synthetic(old_db)
    with pytest.raises(ValueError):v2_migrate.upgrade_synthetic(old_db)


def test_invalid_source_foreign_keys_refused_without_any_ddl(old_db):
    with sqlite3.connect(old_db) as db:db.execute('UPDATE tickets SET owner_id=999')
    before=hashlib.sha256(old_db.read_bytes()).hexdigest()
    with pytest.raises(ValueError):v2_migrate.upgrade_synthetic(old_db)
    assert hashlib.sha256(old_db.read_bytes()).hexdigest()==before
    with sqlite3.connect(old_db) as db:
        assert 'assignee_id' not in [c[1] for c in db.execute('PRAGMA table_info(tickets)')]
        assert db.execute('SELECT version_num FROM alembic_version').fetchone()==('v2_0001',)


def test_failure_after_alembic_ddl_rolls_back_entire_schema_and_rows(old_db,monkeypatch):
    before=hashlib.sha256(old_db.read_bytes()).hexdigest();original=v2_migrate.command.upgrade
    def fail(config,revision):
        original(config,revision)
        raise RuntimeError('Synthetic fault after DDL/revision mutation')
    monkeypatch.setattr(v2_migrate.command,'upgrade',fail)
    with pytest.raises(RuntimeError):v2_migrate.upgrade_synthetic(old_db)
    assert hashlib.sha256(old_db.read_bytes()).hexdigest()==before
    with sqlite3.connect(old_db) as db:
        assert db.execute("SELECT name FROM sqlite_master WHERE name='ticket_messages'").fetchall()==[]
        assert db.execute('SELECT version_num FROM alembic_version').fetchone()==('v2_0001',)


def test_existing_signed_session_and_owner_access_work_after_upgrade(old_db,v2settings,clock):
    sid=str(uuid4());settings=replace(v2settings,database_url='sqlite:///'+old_db.as_posix())
    with sqlite3.connect(old_db) as db:
        db.execute('INSERT INTO auth_sessions VALUES (?,?,?,NULL)',(sid,1,clock[0]+604800))
    token=issue_access(settings,1,sid,clock[0])
    v2_migrate.upgrade_synthetic(old_db)
    with TestClient(create_app(settings,clock=lambda:clock[0],key_loader=lambda p: (_ for _ in ()).throw(AssertionError('No key')))) as client:
        header={'Authorization':'Bearer '+token}
        assert client.get('/api/v2/auth/me',headers=header).status_code==200
        ticket=client.get('/api/v2/tickets/9007199254740993',headers=header).json()
        assert ticket['summary']=='Old summary' and ticket['assignee_id'] is None and ticket['version']==5


def test_synthetic_cli_success_and_safe_refusal(old_db,monkeypatch,capsys):
    monkeypatch.setattr('sys.argv',['v2_migrate','--database',str(old_db),'--synthetic-only'])
    v2_migrate.main();assert 'upgraded to v2_0002' in capsys.readouterr().out
    with pytest.raises(SystemExit) as error:v2_migrate.main()
    assert error.value.code==1 and 'refused or failed' in capsys.readouterr().err


def test_synthetic_cli_requires_explicit_flag(old_db,monkeypatch):
    before=hashlib.sha256(old_db.read_bytes()).hexdigest()
    monkeypatch.setattr('sys.argv',['v2_migrate','--database',str(old_db)])
    with pytest.raises(SystemExit) as error:v2_migrate.main()
    assert error.value.code==2 and hashlib.sha256(old_db.read_bytes()).hexdigest()==before
