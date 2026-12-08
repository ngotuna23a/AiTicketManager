"""First-run setup only; not general account management and never an HTTP route."""
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.engine import URL

from app.models.v2_entities import User
from app.repositories.v2_auth import now, write_transaction
from app.security.auth import HASHER
from app.v2_database import build_database, initialize


def bootstrap_database(path: Path, admin, staff):
    path = path.resolve()
    if path.suffix != '.db' or path.exists() or any(Path(str(path)+s).exists() for s in ('-wal','-shm','-journal')):
        raise ValueError('Choose a NEW .db file with no companion files.')
    if admin.email == staff.email:
        raise ValueError('Initial identities must have distinct email addresses.')
    hashes = [HASHER.hash(record.password.get_secret_value()) for record in (admin,staff)]
    engine,sessions,resolved = build_database(URL.create('sqlite',database=str(path)))
    try:
        initialize(engine,resolved)
        with sessions() as session, write_transaction(session):
            if session.scalar(select(func.count(User.id))) != 0:
                raise ValueError('First-run setup requires no existing accounts.')
            for record,role,encoded in zip((admin,staff),('ADMIN','STAFF'),hashes):
                session.add(User(email_normalized=record.email,display_name=record.display_name,password_hash=encoded,
                    role=role,is_active=True,version=1,created_at=now(),updated_at=now()))
    finally:
        engine.dispose()
