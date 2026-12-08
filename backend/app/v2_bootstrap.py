"""Interactive first-run setup. Passwords never accepted as command-line arguments."""
import argparse
from getpass import getpass
from pathlib import Path

from app.schemas.v2 import Register
from app.services.v2.bootstrap import bootstrap_database


def identity(role):
    email = input(f'Initial {role} email: ')
    name = input(f'Initial {role} display name: ')
    password = getpass(f'Initial {role} password (15-128 characters): ')
    if password != getpass('Confirm password: '):
        raise ValueError('Passwords do not match.')
    return Register(email=email,display_name=name,password=password)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database',required=True,type=Path,help='NEW .db destination; existing files are refused.')
    args = parser.parse_args()
    if args.database.exists():
        parser.exit(2,'Refused: database already exists; no change performed.\n')
    try:
        admin,staff = identity('ADMIN'),identity('STAFF')
        bootstrap_database(args.database,admin,staff)
    except Exception:
        parser.exit(1,'Setup refused or failed. Check input and choose a NEW destination; no existing database was modified.\n')
    print('Created NEW v2 database and initial privileged identities. Credentials not printed. No provider key loaded or Live call.')


if __name__ == '__main__':
    main()
