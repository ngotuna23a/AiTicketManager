"""Local Owner grant preparation. This command never reads keys or calls providers."""
import argparse
from pathlib import Path
import time

from app.repositories.v2_budget import BudgetRepository
from app.services.v2.budget import BudgetGuard
from app.v2_config import V2Settings
from app.v2_database import build_database, initialize


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database',required=True,type=Path)
    parser.add_argument('--owner-approved',action='store_true',required=True)
    parser.add_argument('--approval-reference',required=True)
    parser.add_argument('--requests',required=True,type=int)
    parser.add_argument('--cost-micro-usd',required=True,type=int)
    parser.add_argument('--expires-in-seconds',required=True,type=int)
    parser.add_argument('--verified-rates-and-bounds',action='store_true',required=True)
    args = parser.parse_args()
    if not args.database.is_file():
        parser.exit(2,'Refused: an initialized v2 database is required.\n')
    engine,sessions,path = build_database('sqlite:///'+args.database.resolve().as_posix())
    try:
        initialize(engine,path)  # Existing current v2 only; never upgrades unknown/legacy schema.
        with sessions() as session:
            guard = BudgetGuard(BudgetRepository(session),V2Settings(),time.time)
            id = guard.create_grant(owner_approved=args.owner_approved,approval_reference=args.approval_reference,
                request_limit=args.requests,cost_limit_micro_usd=args.cost_micro_usd,
                expires_at=int(time.time())+args.expires_in_seconds,
                bounds_verified=args.verified_rates_and_bounds,rates_verified=args.verified_rates_and_bounds)
        print('Created bounded Owner grant ID: '+id+'. No Live call made. A separate runtime approval is still required.')
    except Exception:
        parser.exit(1,'Grant refused. Check explicit approval, limits and v2 database revision.\n')
    finally:
        engine.dispose()


if __name__ == '__main__':
    main()
