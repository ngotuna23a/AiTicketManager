from dataclasses import dataclass
import secrets
import time
from uuid import uuid4

from sqlalchemy.exc import IntegrityError

from app.errors import AppError
from app.models.v2_entities import AuthSession, RefreshToken, User
from app.repositories.v2_auth import now, user_dto, write_transaction
from app.schemas.v2 import Access, identifier
from app.security.auth import HASHER, csrf_token, decode_access, digest, dummy_hash, issue_access, unauthenticated, verify_csrf, verify_password


@dataclass(repr=False)
class AuthBundle:
    access: Access
    refresh: str
    csrf: str
    max_age: int


class AuthService:
    def __init__(self, repo, settings, clock=time.time):
        self.repo, self.settings, self.clock = repo, settings, clock

    def current(self, token):
        uid, sid = decode_access(self.settings, token, int(self.clock()))
        return self.repo.actor(uid, sid, int(self.clock()))

    def recheck(self, actor):
        return self.repo.actor(actor.user_id, actor.session_id, int(self.clock()))

    def require_admin(self, actor):
        current = self.recheck(actor)
        if current.role != 'ADMIN':
            raise AppError(403, 'FORBIDDEN', 'Administrator access required.')
        return current

    def accounts(self, actor, search='', role=None, active=None, page=1, page_size=25):
        self.require_admin(actor)
        return self.repo.accounts(search, role, active, page, page_size)

    def create_staff(self, actor, data):
        self.require_admin(actor)
        encoded = HASHER.hash(data.password.get_secret_value())
        try:
            with write_transaction(self.repo.session):
                self.require_admin(actor)
                stamp = now()
                user = User(email_normalized=data.email, display_name=data.display_name, password_hash=encoded,
                    role='STAFF', is_active=True, version=1, created_at=stamp, updated_at=stamp)
                self.repo.session.add(user)
                self.repo.session.flush()
                output = user_dto(user)
            return output
        except IntegrityError:
            raise AppError(409, 'ACCOUNT_CONFLICT', 'An account with this email already exists.') from None

    def update_account(self, actor, id, data):
        try:
            uid = identifier(id)
        except ValueError:
            raise AppError(422, 'VALIDATION_ERROR', 'Invalid account identifier.') from None
        with write_transaction(self.repo.session):
            self.require_admin(actor)
            user = self.repo.user(uid)
            if not user:
                raise AppError(404, 'NOT_FOUND', 'Account not found.')
            if user.version != data.expected_version:
                raise AppError(409, 'VERSION_CONFLICT', 'Account changed. Reload before saving.')
            changes = {key: getattr(data, key) for key in data.model_fields_set - {'expected_version'}
                       if getattr(data, key) != getattr(user, key)}
            if changes:
                if (user.role == 'ADMIN' and user.is_active and
                        (changes.get('role', user.role) != 'ADMIN' or not changes.get('is_active', user.is_active))
                        and self.repo.active_admin_count() <= 1):
                    raise AppError(409, 'LAST_ACTIVE_ADMIN', 'At least one active administrator is required.')
                if user.version >= 9007199254740991 or not self.repo.update_account(uid, data.expected_version,
                        changes, now(), int(self.clock())):
                    raise AppError(409, 'VERSION_CONFLICT', 'Account changed. Reload before saving.')
            output = user_dto(self.repo.user(uid))
        return output

    def register(self, data, ip):
        if self.repo.throttle('register', data.email, ip, int(self.clock()), account_limit=5, ip_limit=20):
            raise AppError(429, 'RATE_LIMITED', 'Too many attempts. Try again later.')
        encoded = HASHER.hash(data.password.get_secret_value())
        stamp = now()
        try:
            with write_transaction(self.repo.session):
                user = User(email_normalized=data.email, display_name=data.display_name, password_hash=encoded,
                    role='CUSTOMER', is_active=True, version=1, created_at=stamp, updated_at=stamp)
                self.repo.session.add(user)
                self.repo.session.flush()
                output = user_dto(user)
            return output
        except IntegrityError:
            raise AppError(409, 'ACCOUNT_CONFLICT', 'An account with this email already exists.') from None

    def _bundle(self, user, session, epoch):
        token = secrets.token_urlsafe(48)
        self.repo.session.add(RefreshToken(digest=digest(token), session_id=session.id,
            expires_at=session.expires_at, consumed_at=None))
        access = Access(access_token=issue_access(self.settings, user.id, session.id, epoch),
            expires_in=self.settings.access_seconds, user=user_dto(user))
        return AuthBundle(access, token, csrf_token(self.settings, session.id), session.expires_at-epoch)

    def login(self, data, ip):
        epoch = int(self.clock())
        if self.repo.throttle('login', data.email, ip, epoch):
            raise AppError(429, 'RATE_LIMITED', 'Too many attempts. Try again later.')
        user = self.repo.user_by_email(data.email)
        encoded = user.password_hash if user else dummy_hash()
        valid = verify_password(data.password.get_secret_value(), encoded)
        if not valid or not user or not user.is_active:
            raise AppError(401, 'INVALID_CREDENTIALS', 'Email or password is incorrect.')
        uid = user.id
        with write_transaction(self.repo.session):
            user = self.repo.user(uid)
            if not user or not user.is_active or user.password_hash != encoded:
                raise unauthenticated()
            session = AuthSession(id=str(uuid4()), user_id=user.id, expires_at=epoch+self.settings.refresh_seconds, revoked_at=None)
            self.repo.session.add(session)
            self.repo.session.flush()
            bundle = self._bundle(user, session, epoch)
        return bundle

    def refresh(self, raw, csrf):
        epoch = int(self.clock()); output = None; failed = False
        if not raw or not 32 <= len(raw) <= 200:
            raise unauthenticated()
        with write_transaction(self.repo.session):
            token = self.repo.refresh(raw)
            session = self.repo.session.get(AuthSession, token.session_id) if token else None
            if session:
                verify_csrf(self.settings, session.id, csrf)
            if not token or not session or token.expires_at <= epoch or session.expires_at <= epoch or session.revoked_at is not None:
                failed = True
            elif token.consumed_at is not None:
                session.revoked_at = epoch
                failed = True
            else:
                user = self.repo.user(session.user_id)
                if not user or not user.is_active:
                    session.revoked_at = epoch
                    failed = True
                else:
                    token.consumed_at = epoch
                    output = self._bundle(user, session, epoch)
        if failed:
            raise unauthenticated()
        return output

    def logout(self, raw, csrf):
        if not raw or not 32 <= len(raw) <= 200:
            return
        with write_transaction(self.repo.session):
            token = self.repo.refresh(raw)
            if token:
                session = self.repo.session.get(AuthSession, token.session_id)
                if session:
                    verify_csrf(self.settings, session.id, csrf)
                    session.revoked_at = int(self.clock())
