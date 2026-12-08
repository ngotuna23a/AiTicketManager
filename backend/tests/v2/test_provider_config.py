from dataclasses import replace

from fastapi.testclient import TestClient
import pytest

from app.errors import AppError
from app.v2_config import V2Settings, provider_key
from app.v2_main import create_app


@pytest.fixture(autouse=True)
def synthetic_config(monkeypatch):
    # Test launcher clears real process credential values; no dotenv is read.
    for key in ('ANTHROPIC_API_KEY','CLAUDE_API_KEY','GEMINI_API_KEY','ANTHROPIC_AUTH_TOKEN',
                'CLAUDE_MODEL','CLAUDE_MAX_TOKENS','CLAUDE_EFFORT','CLAUDE_TIMEOUT_SECONDS',
                'CLAUDE_MAX_ATTEMPTS','CLAUDE_BUDGET_USD'):
        monkeypatch.delenv(key,raising=False)


@pytest.mark.parametrize('primary,legacy,expected',[
    ('synthetic-primary','', 'synthetic-primary'),('', 'synthetic-legacy','synthetic-legacy'),
    ('synthetic-same','synthetic-same','synthetic-same'),('', '', ''),
])
def test_r4_primary_and_legacy_key_compatibility(monkeypatch,primary,legacy,expected):
    monkeypatch.setenv('ANTHROPIC_API_KEY',primary);monkeypatch.setenv('CLAUDE_API_KEY',legacy)
    assert provider_key('CLAUDE')==expected


@pytest.mark.parametrize('primary,legacy',[('synthetic-primary','synthetic-other'),(' ','synthetic-other'),('\u00e9','synthetic-other')])
def test_r4_conflict_is_generic_and_never_exposes_values(monkeypatch,primary,legacy):
    monkeypatch.setenv('ANTHROPIC_API_KEY',primary);monkeypatch.setenv('CLAUDE_API_KEY',legacy)
    with pytest.raises(AppError) as caught:provider_key('CLAUDE')
    assert caught.value.status==503 and caught.value.code=='PROVIDER_CONFIGURATION_ERROR'
    assert primary not in str(caught.value) if primary.strip() else True
    assert legacy not in str(caught.value)


def test_r4_unknown_provider_cannot_discover_any_key(monkeypatch):
    def forbidden(*args):raise AssertionError('Unsupported provider must not inspect credential variables')
    monkeypatch.setattr('app.v2_config.os.getenv',forbidden)
    with pytest.raises(AppError):provider_key('SONNET')


def test_r4_mock_startup_is_lazy_even_with_conflicting_keys(v2settings,monkeypatch):
    monkeypatch.setenv('ANTHROPIC_API_KEY','synthetic-primary')
    monkeypatch.setenv('CLAUDE_API_KEY','synthetic-other')
    original_getenv=__import__('os').getenv
    def guarded(name,*args):
        if name in ('ANTHROPIC_API_KEY','CLAUDE_API_KEY','GEMINI_API_KEY'):raise AssertionError('Premature key lookup')
        return original_getenv(name,*args)
    monkeypatch.setattr('app.v2_config.os.getenv',guarded)
    with TestClient(create_app(v2settings)) as client:assert client.get('/openapi.json').status_code==200


def test_r4_model_env_is_supported_but_does_not_override_haiku_guard(monkeypatch,v2settings):
    from app.services.ai.claude import ClaudeClassifier
    monkeypatch.setenv('CLAUDE_MODEL','claude-opus-forbidden')
    settings=replace(v2settings,claude_model=V2Settings().claude_model)
    def forbidden():raise AssertionError('Wrong model must not resolve keys')
    with pytest.raises(AppError):ClaudeClassifier(settings,forbidden).request('Synthetic','Description')


def test_r4_legacy_tuning_env_cannot_bypass_fixed_security_constraints(monkeypatch):
    for name,value in {'CLAUDE_MAX_TOKENS':'999999','CLAUDE_EFFORT':'high','CLAUDE_TIMEOUT_SECONDS':'9999',
                       'CLAUDE_MAX_ATTEMPTS':'99','CLAUDE_BUDGET_USD':'999999'}.items():monkeypatch.setenv(name,value)
    settings=V2Settings()
    assert settings.max_output_tokens==1024 and settings.timeout_seconds==30
    assert settings.live_approved is False and settings.live_grant_id==''
    # Effort/retries and persisted request/cost gates are intentionally not env controls.
    assert not any(hasattr(settings,key) for key in ['effort','max_attempts','budget_usd'])
