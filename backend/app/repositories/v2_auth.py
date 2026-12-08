from contextlib import contextmanager
from datetime import datetime, timezone

from sqlalchemy import delete, func, or_, select, text, update

from app.models.v2_entities import AuthSession, RefreshToken, ThrottleBucket, User
from app.schemas.v2 import AccountPage, UserRead
from app.security.auth import Actor, digest, unauthenticated


def now():
    return datetime.now(timezone.utc)


@contextmanager
def write_transaction(session):
    session.rollback()
    session.execute(text('BEGIN IMMEDIATE'))
    try:
        yield
        session.commit()
    except Exception:
        session.rollback()
        raise


def user_dto(user):
    return UserRead(id=str(user.id), email=user.email_normalized, display_name=user.display_name,
        role=user.role, is_active=user.is_active, version=user.version,
        created_at=user.created_at.replace(tzinfo=timezone.utc), updated_at=user.updated_at.replace(tzinfo=timezone.utc))


class AuthRepository:
    def __init__(self, session):
        self.session = session

    def user_by_email(self, email):
        return self.session.scalar(select(User).where(User.email_normalized == email).execution_options(populate_existing=True))

    def user(self, id):
        return self.session.get(User, id, populate_existing=True)

    def actor(self, uid, sid, epoch):
        user = self.user(uid)
        session = self.session.get(AuthSession, sid, populate_existing=True)
        if (not user or not user.is_active or not session or session.user_id != uid
                or session.revoked_at is not None or session.expires_at <= epoch):
            raise unauthenticated()
        return Actor(user.id, session.id, user.role)

    def throttle(self, action, email, ip, epoch, account_limit=5, ip_limit=20):
        denied = False
        window = epoch // 900
        with write_transaction(self.session):
            # Bounded retention; no attempted credential or plaintext IP stored.
            expired = select(ThrottleBucket.key_digest, ThrottleBucket.window).where(ThrottleBucket.expires_at < epoch).limit(100)
            for key, bucket_window in self.session.execute(expired).all():
                self.session.execute(delete(ThrottleBucket).where(ThrottleBucket.key_digest == key, ThrottleBucket.window == bucket_window))
            # Consume IP first. Rejected unique emails must not allocate new rows.
            for key, limit in [(digest(action + ':ip:' + ip),ip_limit), (digest(action + ':account:' + email),account_limit)]:
                bucket = self.session.get(ThrottleBucket, (key, window))
                if bucket is None:
                    bucket = ThrottleBucket(key_digest=key, window=window, attempts=0, expires_at=(window+1)*900)
                    self.session.add(bucket)
                bucket.attempts += 1
                denied = denied or bucket.attempts > limit
                if denied:
                    break
        return denied

    def refresh(self, token):
        return self.session.get(RefreshToken, digest(token), populate_existing=True)

    def accounts(self, search, role, active, page, page_size):
        predicates = []
        if search:
            predicates.append(or_(User.email_normalized.icontains(search, autoescape=True),
                                  User.display_name.icontains(search, autoescape=True)))
        if role is not None:
            predicates.append(User.role == role)
        if active is not None:
            predicates.append(User.is_active == active)
        total = self.session.scalar(select(func.count()).select_from(User).where(*predicates))
        rows = self.session.scalars(select(User).where(*predicates).order_by(User.id)
            .offset((page-1)*page_size).limit(page_size))
        return AccountPage(items=[user_dto(user) for user in rows], total=total, page=page, page_size=page_size)

    def active_admin_count(self):
        return self.session.scalar(select(func.count()).select_from(User)
            .where(User.role == 'ADMIN', User.is_active.is_(True)))

    def update_account(self, uid, expected_version, changes, stamp, epoch):
        result = self.session.execute(update(User).where(User.id == uid, User.version == expected_version)
            .values(**changes, version=expected_version+1, updated_at=stamp))
        if result.rowcount != 1:
            return False
        self.session.execute(update(AuthSession).where(AuthSession.user_id == uid, AuthSession.revoked_at.is_(None))
            .values(revoked_at=epoch))
        return True
