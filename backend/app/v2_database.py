"""Versioned fresh-v2 initialization; existing unknown/v1 databases are refused."""
import os
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

REVISION = 'v2_0001'


def build_database(url: str):
    parsed = make_url(url)
    if parsed.drivername != 'sqlite' or not parsed.database or parsed.database == ':memory:' or parsed.query or parsed.host:
        raise ValueError('Use an explicit file SQLite database for v2.')
    path = Path(parsed.database).resolve()
    if not path.parent.is_dir():
        raise ValueError('Database parent directory must exist.')
    engine = create_engine(url, hide_parameters=True, connect_args={'check_same_thread': False, 'timeout': 5})

    @event.listens_for(engine, 'connect')
    def foreign_keys(connection, _):
        connection.execute('PRAGMA foreign_keys=ON')

    return engine, sessionmaker(bind=engine, expire_on_commit=False), path


def initialize(engine, path: Path):
    if not path.exists():
        if any(Path(str(path) + s).exists() for s in ('-wal', '-shm', '-journal')):
            raise ValueError('SQLite companion files exist; choose a new database path.')
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        config = Config()
        config.set_main_option('script_location', str(Path(__file__).resolve().parents[1] / 'migrations/v2'))
        with engine.begin() as connection:
            config.attributes['connection'] = connection
            command.upgrade(config, 'head')
        return
    # Never upgrade, reset or infer ownership of an existing file at startup.
    with engine.connect() as connection:
        tables = set(inspect(connection).get_table_names())
        if 'alembic_version' not in tables or 'auth_sessions' not in tables or 'ai_budget_accounts' not in tables:
            raise ValueError('Existing file is not an initialized v2 database; no migration performed.')
        if connection.scalar(text('SELECT version_num FROM alembic_version')) != REVISION:
            raise ValueError('Existing v2 revision requires a separately approved migration.')
