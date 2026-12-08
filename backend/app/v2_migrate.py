"""Explicit synthetic-only v2.0 -> v2.1 migration; never invoked by startup."""
import argparse
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.v2_database import build_database, REVISION

SYNTHETIC_ROOT = Path(__file__).resolve().parents[2] / 'artifacts/v2_1-synthetic'


def upgrade_synthetic(path: Path):
    path = path.resolve()
    if not path.is_relative_to(SYNTHETIC_ROOT.resolve()) or path.suffix != '.db' or not path.is_file():
        raise ValueError('Only an existing synthetic .db under artifacts/v2_1-synthetic is accepted.')
    engine, _, _ = build_database('sqlite:///' + path.as_posix())
    try:
        with engine.begin() as connection:
            # SQLite legacy transaction mode does not BEGIN for SELECT/DDL.
            # An explicit write transaction keeps all additive DDL/revision
            # changes rollback-safe and excludes concurrent synthetic writers.
            connection.exec_driver_sql('BEGIN IMMEDIATE')
            revision = connection.scalar(text('SELECT version_num FROM alembic_version'))
            if revision != 'v2_0001':
                raise ValueError('Only an explicitly selected v2_0001 synthetic database may be upgraded.')
            if connection.execute(text('PRAGMA foreign_key_check')).all():
                raise ValueError('Synthetic source contains invalid foreign keys; no upgrade performed.')
            config = Config()
            config.set_main_option('script_location', str(Path(__file__).resolve().parents[1] / 'migrations/v2'))
            config.attributes['connection'] = connection
            command.upgrade(config, REVISION)
            if connection.execute(text('PRAGMA foreign_key_check')).all():
                raise ValueError('Synthetic upgrade foreign-key validation failed.')
    finally:
        engine.dispose()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', type=Path, required=True)
    parser.add_argument('--synthetic-only', action='store_true', required=True)
    args = parser.parse_args()
    try:
        upgrade_synthetic(args.database)
    except Exception:
        parser.exit(1, 'Synthetic migration refused or failed. Preserve the fixture and inspect offline.\n')
    print('Synthetic database upgraded to v2_0002. No Owner DB or provider operation.')


if __name__ == '__main__':
    main()
