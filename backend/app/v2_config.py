"""Process configuration only. Provider credentials are deliberately lazy."""
from dataclasses import dataclass, field
import hmac
import os
from urllib.parse import urlsplit


@dataclass(frozen=True)
class V2Settings:
    database_url: str = field(default_factory=lambda: os.getenv('V2_DATABASE_URL', 'sqlite:///./support-v2.db'))
    frontend_origin: str = field(default_factory=lambda: os.getenv('FRONTEND_ORIGIN', 'http://127.0.0.1:5173'))
    jwt_secret: str = field(default_factory=lambda: os.getenv('V2_JWT_SECRET', ''), repr=False)
    jwt_issuer: str = 'ai-customer-support'
    jwt_audience: str = 'support-browser'
    access_seconds: int = 900
    refresh_seconds: int = 604800
    cookie_secure: bool = field(default_factory=lambda: os.getenv('V2_COOKIE_SECURE', 'true').lower() != 'false')
    ai_mode: str = field(default_factory=lambda: os.getenv('AI_MODE', 'mock').lower())
    live_approved: bool = field(default_factory=lambda: os.getenv('V2_LIVE_APPROVED', 'false') == 'true')
    live_grant_id: str = field(default_factory=lambda: os.getenv('V2_LIVE_GRANT_ID', ''))
    claude_model: str = field(default_factory=lambda: os.getenv('CLAUDE_MODEL', 'claude-haiku-5-5'))
    timeout_seconds: float = 30
    max_output_tokens: int = 1024

    def validate(self):
        origin = urlsplit(self.frontend_origin)
        if (origin.scheme not in ('http', 'https') or not origin.hostname or origin.username
                or origin.password or origin.path or origin.query or origin.fragment):
            raise ValueError('Configure one exact frontend origin without path/credentials.')
        if not self.cookie_secure and (origin.scheme != 'http' or origin.hostname not in ('127.0.0.1', 'localhost', '::1')):
            raise ValueError('Insecure cookies are allowed only for explicit loopback HTTP development.')
        if len(self.jwt_secret.encode()) < 32:
            raise ValueError('V2_JWT_SECRET must be configured separately with at least32 random bytes.')
        if not 1 <= self.access_seconds <= 900 or not 1 <= self.refresh_seconds <= 604800:
            raise ValueError('Invalid session lifetime.')
        if self.ai_mode not in ('mock', 'claude', 'gemini'):
            raise ValueError('Unsupported AI mode.')
        if not 1 <= self.timeout_seconds <= 60 or not 128 <= self.max_output_tokens <= 1024:
            raise ValueError('Invalid bounded provider settings.')


def provider_key(provider: str) -> str:
    """Only call AFTER runtime approval and an atomic persisted grant reservation."""
    from app.errors import AppError

    if provider == 'GEMINI':
        return os.getenv('GEMINI_API_KEY', '')
    if provider != 'CLAUDE':
        raise AppError(503, 'PROVIDER_NOT_APPROVED', 'Provider configuration is unavailable.')
    primary = os.getenv('ANTHROPIC_API_KEY', '')
    legacy = os.getenv('CLAUDE_API_KEY', '')
    if primary and legacy and not hmac.compare_digest(primary.encode(), legacy.encode()):
        raise AppError(503, 'PROVIDER_CONFIGURATION_ERROR', 'Provider configuration is conflicting. Check local settings.')
    return primary or legacy
