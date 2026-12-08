import hashlib
from pathlib import Path
import sqlite3

import pytest

from app import v2_bootstrap, v2_grant


def test_bootstrap_cli_hidden_input_no_credential_output(tmp_path,password,monkeypatch,capsys):
    path=tmp_path/'first-run.db'
    names=iter(['admin.cli@synthetic.invalid','Synthetic Admin','staff.cli@synthetic.invalid','Synthetic Staff'])
    monkeypatch.setattr('sys.argv',['bootstrap','--database',str(path)])
    monkeypatch.setattr('builtins.input',lambda prompt:next(names))
    monkeypatch.setattr(v2_bootstrap,'getpass',lambda prompt:password)
    v2_bootstrap.main()
    output=capsys.readouterr().out
    assert password not in output and 'Credentials not printed' in output
    with sqlite3.connect(path) as con:assert con.execute('SELECT COUNT(*) FROM users').fetchone()[0]==2


def test_bootstrap_cli_existing_refused_before_prompt(tmp_path,monkeypatch):
    path=tmp_path/'existing.db';path.write_bytes(b'synthetic existing fixture')
    before=hashlib.sha256(path.read_bytes()).hexdigest()
    monkeypatch.setattr('sys.argv',['bootstrap','--database',str(path)])
    def forbidden(prompt):raise AssertionError('Existing file must be refused before prompting')
    monkeypatch.setattr('builtins.input',forbidden)
    with pytest.raises(SystemExit) as error:v2_bootstrap.main()
    assert error.value.code==2 and hashlib.sha256(path.read_bytes()).hexdigest()==before


def test_bootstrap_cli_password_mismatch_leaves_no_db(tmp_path,monkeypatch):
    path=tmp_path/'refused.db';answers=iter(['synthetic valid password','different synthetic password'])
    monkeypatch.setattr('sys.argv',['bootstrap','--database',str(path)])
    monkeypatch.setattr('builtins.input',lambda prompt:'synthetic@fixture.invalid')
    monkeypatch.setattr(v2_bootstrap,'getpass',lambda prompt:next(answers))
    with pytest.raises(SystemExit) as error:v2_bootstrap.main()
    assert error.value.code==1 and not path.exists()


@pytest.mark.parametrize('state',['success','missing','invalid-expiry'])
def test_grant_cli_bounded_new_fixture_only(v2client,v2settings,tmp_path,monkeypatch,capsys,state):
    path=Path(v2settings.database_url.removeprefix('sqlite:///')) if state!='missing' else tmp_path/'missing.db'
    monkeypatch.setattr('sys.argv',['grant','--database',str(path),'--owner-approved','--approval-reference','synthetic-offline-approval',
        '--requests','1','--cost-micro-usd','50000','--expires-in-seconds','600' if state!='invalid-expiry' else '-1','--verified-rates-and-bounds'])
    if state=='success':
        v2_grant.main()
        assert 'No Live call made' in capsys.readouterr().out
        with sqlite3.connect(path) as con:
            row=con.execute('SELECT request_limit,cost_limit_micro_usd,model FROM live_approval_grants').fetchone()
            assert row==(1,50000,'claude-haiku-5-5')
    else:
        with pytest.raises(SystemExit) as error:v2_grant.main()
        assert error.value.code==(2 if state=='missing' else 1)
