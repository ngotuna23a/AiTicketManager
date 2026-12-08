"""Railway-only composition/startup; no changes to the support domain services."""
import json
import os
from pathlib import Path
import re
import secrets
import sys

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, select

from app.models.v2_entities import User
from app.schemas.v2 import Register
from app.services.v2.bootstrap import bootstrap_database
from app.v2_config import V2Settings
from app.v2_database import build_database, initialize
from app.v2_main import create_app

SECRET_FILE = '.demo-secrets.json'
DATABASE_FILE = 'support-demo.db'


def prepare(data: Path, origin: str):
    """Initialize only a dedicated NEW demo DB; persist JWT/demo credentials privately."""
    if data.is_symlink() or not data.is_dir():
        raise ValueError('Persistent demo volume is required.')
    # Fail configuration before creating private files/database.
    V2Settings(frontend_origin=origin, jwt_secret='x'*48, cookie_secure=True).validate()
    if not origin.startswith('https://'):
        raise ValueError('Deployment requires one exact HTTPS origin.')
    database = data / DATABASE_FILE
    private = data / SECRET_FILE
    if database.is_symlink() or private.is_symlink():
        raise ValueError('Demo storage must not contain symlinks.')
    if not private.exists():
        if database.exists() or any(Path(str(database)+s).exists() for s in ('-wal','-shm','-journal')):
            raise ValueError('Existing database has no deployment identity; refusing bootstrap.')
        identity = secrets.token_hex(5)
        values = {'jwt_secret':secrets.token_urlsafe(48), 'admin':{
            'email':f'admin-{identity}@synthetic.invalid','display_name':'Synthetic Admin','password':secrets.token_urlsafe(24)},
            'staff':{'email':f'staff-{identity}@synthetic.invalid','display_name':'Synthetic Staff','password':secrets.token_urlsafe(24)}}
        descriptor = os.open(private, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(descriptor, 'w', encoding='utf-8') as stream:
            json.dump(values, stream)
    os.chmod(private, 0o600)
    values = json.loads(private.read_text(encoding='utf-8'))
    if set(values) != {'jwt_secret','admin','staff'} or not isinstance(values['jwt_secret'], str) or len(values['jwt_secret']) < 48:
        raise ValueError('Invalid private deployment identity; refusing overwrite.')
    admin, staff = (Register(**values[key]) for key in ('admin','staff'))
    if not database.exists():
        bootstrap_database(database, admin, staff)
    settings = V2Settings(database_url='sqlite:///'+database.as_posix(), frontend_origin=origin,
        jwt_secret=values['jwt_secret'], cookie_secure=True, ai_mode='mock', live_approved=False, live_grant_id='')
    settings.validate()
    engine, sessions, path = build_database(settings.database_url)
    try:
        initialize(engine, path)
        with sessions() as session:
            if session.scalar(select(func.count()).select_from(User)) < 2:
                raise ValueError('Incomplete demo bootstrap; refusing automatic account repair.')
    finally:
        engine.dispose()
    return settings


def web_app(settings, frontend: Path):
    if settings.ai_mode != 'mock' or settings.live_approved or settings.live_grant_id:
        raise ValueError('Hosted Portfolio demo requires Mock mode with Live disabled.')
    if not (frontend/'index.html').is_file() or not (frontend/'assets').is_dir():
        raise ValueError('React production build is required.')

    def forbidden_key(_):
        raise RuntimeError('Provider credentials are disabled for this deployment.')

    app = create_app(settings, key_loader=forbidden_key)
    app.mount('/assets', StaticFiles(directory=frontend/'assets'), name='frontend-assets')

    @app.get('/{path:path}', include_in_schema=False)
    def spa(path: str):
        # Never return HTML for unknown API/private paths or arbitrary files.
        if path not in ('','login','register','admin','admin/accounts','staff/dashboard') and not re.fullmatch(
                r'(?:customer|staff)/tickets(?:/(?:new|[1-9][0-9]{0,18}))?', path):
            from fastapi import HTTPException
            raise HTTPException(status_code=404)
        return FileResponse(frontend/'index.html')

    return app


def main():
    data = Path(os.getenv('RAILWAY_VOLUME_MOUNT_PATH', ''))
    if str(data) != '/data':
        raise ValueError('Mount a dedicated Railway Volume at /data.')
    if sys.argv[1:] == ['credentials']:
        # Operator-only SSH action; never called by HTTP, logs or startup.
        values = json.loads((data/SECRET_FILE).read_text(encoding='utf-8'))
        print(json.dumps({key:values[key] for key in ('admin','staff')}))
        return
    if sys.argv[1:]:
        raise ValueError('Unsupported deployment command.')
    os.umask(0o077)
    origin = os.getenv('FRONTEND_ORIGIN', '')
    settings = prepare(data, origin)
    frontend = Path(__file__).resolve().parents[2]/'frontend/dist'
    port = int(os.getenv('PORT', '8080'))
    if not 1 <= port <= 65535:
        raise ValueError('Invalid service port.')
    import uvicorn
    # One process/one SQLite volume. No request bodies, tokens or credentials logged.
    uvicorn.run(web_app(settings, frontend), host='0.0.0.0', port=port, workers=1,
        access_log=False, proxy_headers=True, forwarded_allow_ips='*')


if __name__ == '__main__':
    try:
        main()
    except Exception:
        print('Deployment startup failed safely. Verify volume/origin/private bootstrap state.', file=sys.stderr)
        raise SystemExit(1) from None
