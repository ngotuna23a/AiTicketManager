"""Isolated support metadata; v2.2 account management reuses the existing schema."""
from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class V2Base(DeclarativeBase):
    pass


class User(V2Base):
    __tablename__ = 'users'
    __table_args__ = (CheckConstraint("role IN ('CUSTOMER','STAFF','ADMIN')"),
                     Index('ix_users_role_active', 'role', 'is_active'), {'sqlite_autoincrement': True})
    id: Mapped[int] = mapped_column(primary_key=True)
    email_normalized: Mapped[str] = mapped_column(String(254), unique=True)
    display_name: Mapped[str] = mapped_column(String(80))
    password_hash: Mapped[str] = mapped_column(String(512))
    role: Mapped[str] = mapped_column(String(8))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    version: Mapped[int] = mapped_column(default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class AuthSession(V2Base):
    __tablename__ = 'auth_sessions'
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    expires_at: Mapped[int]
    revoked_at: Mapped[int | None]


class RefreshToken(V2Base):
    __tablename__ = 'refresh_tokens'
    digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    session_id: Mapped[str] = mapped_column(ForeignKey('auth_sessions.id'), index=True)
    expires_at: Mapped[int]
    consumed_at: Mapped[int | None]


class ThrottleBucket(V2Base):
    __tablename__ = 'auth_throttle'
    key_digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    window: Mapped[int] = mapped_column(primary_key=True)
    attempts: Mapped[int] = mapped_column(default=0)
    expires_at: Mapped[int] = mapped_column(index=True)


class Category(V2Base):
    __tablename__ = 'categories'
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(16), unique=True)
    name: Mapped[str] = mapped_column(String(40))


class Ticket(V2Base):
    __tablename__ = 'tickets'
    __table_args__ = (
        CheckConstraint('length(trim(title)) BETWEEN 1 AND 120'),
        CheckConstraint('length(trim(description)) BETWEEN 1 AND 2000'),
        CheckConstraint("status IN ('OPEN','IN_PROGRESS','RESOLVED')"),
        CheckConstraint("priority IN ('LOW','MEDIUM','HIGH')"),
        CheckConstraint("classification_source IS NULL OR classification_source IN ('MOCK','GEMINI','CLAUDE')"),
        CheckConstraint('summary IS NULL OR length(trim(summary)) BETWEEN 1 AND 300'),
        CheckConstraint('(summary IS NULL AND classification_source IS NULL AND classified_at IS NULL) OR '
                        '(summary IS NOT NULL AND classification_source IS NOT NULL AND classified_at IS NOT NULL)'),
        CheckConstraint('version BETWEEN 1 AND 9007199254740991'),
        Index('ix_tickets_owner_created', 'owner_id', 'created_at', 'id'),
        Index('ix_tickets_status_priority', 'status', 'priority', 'created_at', 'id'),
        Index('ix_tickets_assignee_status', 'assignee_id', 'status', 'updated_at', 'id'),
        {'sqlite_autoincrement': True},
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    assignee_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'))
    title: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(16), default='OPEN')
    priority: Mapped[str] = mapped_column(String(6), default='MEDIUM')
    category_id: Mapped[int | None] = mapped_column(ForeignKey('categories.id'))
    summary: Mapped[str | None] = mapped_column(String(300))
    classification_source: Mapped[str | None] = mapped_column(String(6))
    classified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    version: Mapped[int] = mapped_column(default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class TicketMessage(V2Base):
    __tablename__ = 'ticket_messages'
    __table_args__ = (CheckConstraint('length(trim(body)) BETWEEN 1 AND 4000'),
                     Index('ix_messages_ticket_id', 'ticket_id', 'id'), {'sqlite_autoincrement': True})
    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey('tickets.id', ondelete='CASCADE'))
    sender_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    body: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class BudgetAccount(V2Base):
    __tablename__ = 'ai_budget_accounts'
    __table_args__ = (CheckConstraint('cap_micro_usd BETWEEN 0 AND 5000000'),
                     CheckConstraint('usable_micro_usd BETWEEN 0 AND cap_micro_usd'),
                     CheckConstraint('spent_micro_usd >= 0 AND reserved_micro_usd >= 0'))
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    cap_micro_usd: Mapped[int] = mapped_column(default=5000000)
    usable_micro_usd: Mapped[int] = mapped_column(default=4000000)
    spent_micro_usd: Mapped[int] = mapped_column(default=0)
    reserved_micro_usd: Mapped[int] = mapped_column(default=0)
    disabled: Mapped[bool] = mapped_column(default=False)


class LiveGrant(V2Base):
    __tablename__ = 'live_approval_grants'
    __table_args__ = (CheckConstraint("provider IN ('CLAUDE','GEMINI')"),
                     CheckConstraint('request_limit BETWEEN 1 AND 100'),
                     CheckConstraint('cost_limit_micro_usd BETWEEN 1 AND 4000000'),
                     CheckConstraint('reservation_micro_usd BETWEEN 50000 AND 4000000'))
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    budget_id: Mapped[str] = mapped_column(ForeignKey('ai_budget_accounts.id'))
    provider: Mapped[str] = mapped_column(String(6))
    model: Mapped[str] = mapped_column(String(80))
    approval_reference: Mapped[str] = mapped_column(String(200))
    expires_at: Mapped[int]
    revoked_at: Mapped[int | None]
    request_limit: Mapped[int]
    requests_consumed: Mapped[int] = mapped_column(default=0)
    cost_limit_micro_usd: Mapped[int]
    reservation_micro_usd: Mapped[int]
    bounds_verified: Mapped[bool] = mapped_column(default=False)
    rates_verified: Mapped[bool] = mapped_column(default=False)


class AiOperation(V2Base):
    __tablename__ = 'ai_operations'
    __table_args__ = (UniqueConstraint('requested_by', 'idempotency_key'),
                     Index('ix_operations_grant_state', 'grant_id', 'state'),
                     CheckConstraint("state IN ('RESERVED','DISPATCHED','SETTLED','UNSETTLED','CANCELLED')"))
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    grant_id: Mapped[str] = mapped_column(ForeignKey('live_approval_grants.id'))
    ticket_id: Mapped[int | None] = mapped_column(ForeignKey('tickets.id', ondelete='SET NULL'))
    requested_by: Mapped[int] = mapped_column(ForeignKey('users.id'))
    idempotency_key: Mapped[str] = mapped_column(String(128))
    request_hash: Mapped[str] = mapped_column(String(64))
    ticket_version: Mapped[int]
    provider: Mapped[str] = mapped_column(String(6))
    model: Mapped[str] = mapped_column(String(80))
    state: Mapped[str] = mapped_column(String(16))
    reserved_micro_usd: Mapped[int]
    actual_micro_usd: Mapped[int | None]
    input_tokens: Mapped[int | None]
    output_tokens: Mapped[int | None]
    rate_card_version: Mapped[str] = mapped_column(String(32))
    persisted_ticket_version: Mapped[int | None]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    settled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
