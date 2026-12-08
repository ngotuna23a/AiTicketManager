from dataclasses import dataclass
import hashlib
import json
from uuid import uuid4

from app.errors import AppError
from app.models.v2_entities import AiOperation, LiveGrant
from app.repositories.v2_auth import now, write_transaction

MODEL = 'claude-haiku-5-5'
RATE_CARD = 'claude-2026-12-08-ctx1m'
# Whole documented context, including injected format instructions. Applies only
# to one uncached Messages request with verified global workspace billing;
# see docs/CLAUDE_BUDGET_BOUND_RESOLUTION.md for preflight assumptions.
INPUT_BOUND = 1_000_000
OUTPUT_BOUND = 1024


def cost_micro(input_tokens, output_tokens):
    # Conservative published upper tier: $0.50/$2.50 per million; integer ceil.
    return (input_tokens + 5*output_tokens + 1)//2


def request_hash(ticket, version, source):
    data = {'id':ticket.id,'title':ticket.title,'description':ticket.description,'version':version,'provider':source,'model':MODEL}
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


@dataclass(frozen=True)
class Reservation:
    id: str
    amount: int


class BudgetGuard:
    def __init__(self, repo, settings, clock):
        self.repo, self.settings, self.clock = repo, settings, clock

    def replay(self, actor, key, fingerprint, current):
        op = self.repo.existing(actor.user_id,key)
        if not op:
            return None
        if op.request_hash != fingerprint or op.persisted_ticket_version != current.version:
            raise AppError(409,'IDEMPOTENCY_CONFLICT','This classification key is already used or the ticket changed.')
        if op.state not in ('SETTLED','UNSETTLED'):
            raise AppError(409,'CLASSIFICATION_PENDING','Classification already dispatched; it will not be resent.')
        return current

    def reserve(self, actor, key, fingerprint, ticket, provider):
        if not self.settings.live_approved:
            raise AppError(503,'LIVE_APPROVAL_REQUIRED','Live classification is disabled pending separate Owner approval.')
        if provider != 'CLAUDE' or self.settings.claude_model != MODEL:
            raise AppError(503,'PROVIDER_NOT_APPROVED','This provider/model is not approved for v2 Live use.')
        epoch = int(self.clock())
        with write_transaction(self.repo.session):
            if self.repo.existing(actor.user_id,key):
                raise AppError(409,'IDEMPOTENCY_CONFLICT','Classification key already used; reload before retrying.')
            grant = self.repo.grant(self.settings.live_grant_id)
            if (not grant or grant.revoked_at is not None or grant.expires_at <= epoch or grant.provider != provider
                    or grant.model != MODEL or not grant.bounds_verified or not grant.rates_verified):
                raise AppError(409,'LIVE_GRANT_REQUIRED','A valid Owner grant with verified pricing and bounds is required.')
            account = self.repo.account(grant.budget_id)
            amount = max(50000, cost_micro(INPUT_BOUND,OUTPUT_BOUND),grant.reservation_micro_usd)
            if (account.disabled or grant.requests_consumed >= grant.request_limit
                    or account.spent_micro_usd + account.reserved_micro_usd + amount > account.usable_micro_usd
                    or self.repo.grant_used(grant.id) + amount > grant.cost_limit_micro_usd):
                raise AppError(409,'BUDGET_EXHAUSTED','Owner request or cost budget is exhausted.')
            account.reserved_micro_usd += amount
            grant.requests_consumed += 1
            op = AiOperation(id=str(uuid4()), grant_id=grant.id,ticket_id=int(ticket.id),requested_by=actor.user_id,
                idempotency_key=key,request_hash=fingerprint,ticket_version=ticket.version,provider=provider,model=MODEL,
                state='RESERVED',reserved_micro_usd=amount,actual_micro_usd=None,input_tokens=None,output_tokens=None,
                rate_card_version=RATE_CARD,persisted_ticket_version=None,created_at=now(),settled_at=None)
            self.repo.add(op)
            reservation = Reservation(op.id,amount)
        return reservation

    def cancel_before_dispatch(self, reservation):
        with write_transaction(self.repo.session):
            op = self.repo.operation(reservation.id)
            if op.state != 'RESERVED':
                raise AppError(409,'ALREADY_DISPATCHED','Uncertain billing cannot be released automatically.')
            grant = self.repo.grant(op.grant_id)
            self.repo.account(grant.budget_id).reserved_micro_usd -= op.reserved_micro_usd
            op.state = 'CANCELLED'

    def dispatched(self, reservation, authorize):
        with write_transaction(self.repo.session):
            op = self.repo.operation(reservation.id)
            if op.state != 'RESERVED':
                raise AppError(409,'ALREADY_DISPATCHED','Classification will not be resent.')
            grant = self.repo.grant(op.grant_id)
            if grant.revoked_at is not None or grant.expires_at <= int(self.clock()) or self.repo.account(grant.budget_id).disabled:
                raise AppError(409,'GRANT_REVOKED','Owner grant expired or was revoked before dispatch.')
            authorize()
            # Crash after this commit is uncertain billing, never automatically resent.
            op.state = 'DISPATCHED'

    def unknown(self, reservation):
        with write_transaction(self.repo.session):
            op = self.repo.operation(reservation.id)
            if op.state in ('RESERVED','DISPATCHED'):
                op.state = 'UNSETTLED'

    def settle(self, reservation, input_tokens, output_tokens):
        if any(type(n) is not int or not 0 <= n <= 1000000000 for n in (input_tokens,output_tokens)):
            self.unknown(reservation)
            return False
        actual = cost_micro(input_tokens,output_tokens)
        with write_transaction(self.repo.session):
            op = self.repo.operation(reservation.id)
            if op.state != 'DISPATCHED':
                raise AppError(409,'OPERATION_STATE','Operation cannot be settled twice.')
            grant = self.repo.grant(op.grant_id)
            account = self.repo.account(grant.budget_id)
            account.reserved_micro_usd -= op.reserved_micro_usd
            account.spent_micro_usd += actual
            op.actual_micro_usd, op.input_tokens, op.output_tokens = actual,input_tokens,output_tokens
            op.state, op.settled_at = 'SETTLED', now()
            if (actual > op.reserved_micro_usd or input_tokens > INPUT_BOUND or output_tokens > OUTPUT_BOUND
                    or account.spent_micro_usd + account.reserved_micro_usd > account.usable_micro_usd):
                account.disabled = True
        return input_tokens <= INPUT_BOUND and output_tokens <= OUTPUT_BOUND and actual <= reservation.amount

    def create_grant(self, *, owner_approved, approval_reference, request_limit, cost_limit_micro_usd,
                     expires_at, bounds_verified, rates_verified, reservation_micro_usd=50000):
        """Local Owner operation only. No controller/public endpoint invokes this."""
        epoch = int(self.clock())
        if (not owner_approved or not approval_reference.strip() or len(approval_reference)>200
                or not 1 <= request_limit <= 100 or not 1 <= cost_limit_micro_usd <= 4000000
                or not epoch < expires_at <= epoch+86400 or not bounds_verified or not rates_verified
                or not 50000 <= reservation_micro_usd <= cost_limit_micro_usd):
            raise ValueError('A bounded explicit Owner approval and verified bounds/rates are required.')
        with write_transaction(self.repo.session):
            account = self.repo.first_account()
            grant = LiveGrant(id=str(uuid4()),budget_id=account.id,provider='CLAUDE',model=MODEL,
                approval_reference=approval_reference,expires_at=expires_at,revoked_at=None,request_limit=request_limit,
                requests_consumed=0,cost_limit_micro_usd=cost_limit_micro_usd,reservation_micro_usd=reservation_micro_usd,
                bounds_verified=bounds_verified,rates_verified=rates_verified)
            self.repo.add(grant)
            result = grant.id
        return result
