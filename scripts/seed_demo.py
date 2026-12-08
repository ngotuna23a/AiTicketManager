"""Create synthetic demo data in a NEW SQLite file only; never open an existing DB."""
import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))

from app.database import build_database, initialize
from app.repositories.tickets import TicketRepository
from app.schemas.tickets import TicketCreate, TicketPatch
from app.services.ai.classifiers import MockClassifier
from app.services.tickets import TicketService
from evaluate_ai import load_cases


def seed_demo(path: Path):
    # A raw SQLite URL treats '?' as the query separator on Unix too. Reject it
    # before reserving a file, otherwise the engine could open a different DB.
    if '?' in path.resolve().as_posix():
        raise ValueError('SQLite URL query separators are not allowed in the destination.')
    if path.suffix != '.db':
        raise ValueError('Use a .db destination.')
    if any(Path(str(path) + suffix).exists() for suffix in ('-wal', '-shm', '-journal')):
        raise FileExistsError('SQLite companion files already exist.')
    # O_EXCL refuses existing files and symlinks atomically, before SQLAlchemy opens it.
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    engine, sessions = build_database('sqlite:///' + path.resolve().as_posix())
    try:
        initialize(engine)
        with sessions() as session:
            service = TicketService(TicketRepository(session), MockClassifier())
            for index, case in enumerate(load_cases()):
                ticket = service.create(TicketCreate(title='[Demo] ' + case['title'], description=case['description']))
                service.update(ticket.id, TicketPatch(status=('OPEN', 'IN_PROGRESS', 'RESOLVED')[index % 3],
                                                     category=case['category'], priority=case['priority']))
        return len(load_cases())
    finally:
        engine.dispose()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', required=True, type=Path, help='New .db file; parent directory must exist.')
    args = parser.parse_args()
    try:
        count = seed_demo(args.database)
    except FileExistsError:
        parser.exit(2, 'Refused: destination already exists; nothing was changed. Choose a NEW filename.\n')
    except Exception:
        parser.exit(1, 'Seed failed. No existing database was opened. Inspect the newly reserved file locally.\n')
    print(f'Created {count} synthetic Tickets. Labels are manual demo values, not AI evaluation results. No Live calls.')


if __name__ == '__main__':
    main()
