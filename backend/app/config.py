import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    database_url: str = field(default_factory=lambda: os.getenv("DATABASE_URL", "sqlite:///./tickets.db"))
    frontend_origin: str = field(default_factory=lambda: os.getenv("FRONTEND_ORIGIN", "http://127.0.0.1:5173"))
    ai_mode: str = field(default_factory=lambda: os.getenv("AI_MODE", "mock").lower())
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""), repr=False)
    gemini_model: str = field(default_factory=lambda: os.getenv("GEMINI_MODEL", ""))
    ai_timeout_seconds: str = field(default_factory=lambda: os.getenv("AI_TIMEOUT_SECONDS", "20"))
    ai_max_attempts: str = field(default_factory=lambda: os.getenv("AI_MAX_ATTEMPTS", "1"))
