from dataclasses import dataclass
from functools import lru_cache
import hashlib
import hmac
import secrets
from uuid import UUID, uuid4

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from app.errors import AppError
from app.schemas.v2 import Role, identifier

HASHER = PasswordHash((Argon2Hasher(time_cost=2, memory_cost=19456, parallelism=1),))


def unauthenticated():
    return AppError(401, 'UNAUTHENTICATED', 'Authentication required.')


def denied():
    return AppError(403, 'ACCESS_DENIED', 'You are not allowed to perform this action.')


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


@lru_cache(maxsize=1)
def dummy_hash():
    return HASHER.hash(secrets.token_urlsafe(48))


def verify_password(password: str, encoded: str) -> bool:
    try:
        return HASHER.verify(password, encoded)
    except Exception:
        return False


@dataclass(frozen=True)
class Actor:
    user_id: int
    session_id: str
    role: Role


def issue_access(settings, user_id: int, session_id: str, now: int) -> str:
    return jwt.encode({'sub':str(user_id), 'sid':session_id, 'jti':str(uuid4()),
        'iss':settings.jwt_issuer, 'aud':settings.jwt_audience, 'iat':now, 'nbf':now,
        'exp':now + settings.access_seconds, 'type':'access'}, settings.jwt_secret, algorithm='HS256')


def decode_access(settings, token: str, now: int):
    required = {'sub','sid','jti','iss','aud','iat','nbf','exp','type'}
    try:
        if len(token) > 8192:
            raise ValueError
        claims = jwt.decode(token, settings.jwt_secret, algorithms=['HS256'], issuer=settings.jwt_issuer,
            audience=settings.jwt_audience, options={'require':list(required), 'verify_exp':False,
            'verify_iat':False, 'verify_nbf':False})
        if set(claims) != required or claims['type'] != 'access' or type(claims['aud']) is not str:
            raise ValueError
        uid = identifier(claims['sub'])
        for key in ('sid','jti'):
            if str(UUID(claims[key], version=4)) != claims[key]:
                raise ValueError
        if any(type(claims[k]) is not int for k in ('iat','nbf','exp')):
            raise ValueError
        if (claims['nbf'] != claims['iat'] or claims['iat'] > now + 30 or claims['nbf'] > now + 30
                or claims['exp'] <= now or not 0 < claims['exp'] - claims['iat'] <= 900):
            raise ValueError
        return uid, claims['sid']
    except (jwt.PyJWTError, ValueError, TypeError, AttributeError):
        raise unauthenticated() from None


def csrf_token(settings, session_id: str):
    nonce = secrets.token_urlsafe(24)
    mac = hmac.new(settings.jwt_secret.encode(), ('csrf:' + session_id + ':' + nonce).encode(), hashlib.sha256).hexdigest()
    return nonce + '.' + mac


def verify_csrf(settings, session_id: str, value: str):
    try:
        nonce, given = value.split('.')
        expected = hmac.new(settings.jwt_secret.encode(), ('csrf:' + session_id + ':' + nonce).encode(), hashlib.sha256).hexdigest()
        if not 16 <= len(nonce) <= 64 or not hmac.compare_digest(expected, given):
            raise ValueError
    except (ValueError, TypeError, AttributeError):
        raise AppError(403, 'CSRF_ERROR', 'Request origin or CSRF token is invalid.') from None
