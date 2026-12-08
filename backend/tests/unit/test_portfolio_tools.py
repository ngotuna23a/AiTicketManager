import json
from pathlib import Path
import sqlite3
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from evaluate_ai import evaluate, load_cases, main
from seed_demo import seed_demo
from app.services.ai.classifiers import MockClassifier


def test_dataset_is_bilingual_balanced_and_evaluation_measured():
    cases = load_cases()
    assert len(cases) == 24
    assert {lang: sum(c['language'] == lang for c in cases) for lang in ('en', 'vi')} == {'en': 12, 'vi': 12}
    result = evaluate(cases, MockClassifier())
    assert result['summary']['valid'] == 24
    assert result['summary']['cases'] == len(result['results']) == 24
    for key, field in [('category_correct', 'category_match'), ('priority_correct', 'priority_match')]:
        assert result['summary'][key] == sum(r[field] for r in result['results'])
    assert result['summary']['joint_correct'] == sum(r['category_match'] and r['priority_match'] for r in result['results'])
    for row in result['results']:
        assert row['category_match'] == (row['predicted']['category'] == row['category'])
        assert row['priority_match'] == (row['predicted']['priority'] == row['priority'])
    for key, total in result['summary'].items():
        assert total == sum(values[key] for values in result['by_language'].values())


@pytest.mark.parametrize('args', [['--provider', 'gemini'], ['--provider', 'gemini', '--allow-live'],
                                 ['--provider', 'gemini', '--limit', '1']])
def test_live_runner_refuses_without_explicit_flags(args, monkeypatch):
    import evaluate_ai
    def forbidden(*args, **kwargs):
        pytest.fail('Live classifier must not be constructed without approval flags')
    monkeypatch.setattr(evaluate_ai, 'GeminiClassifier', forbidden)
    with pytest.raises(SystemExit) as exc:
        main(args)
    assert exc.value.code == 2


def test_evaluation_sanitizes_provider_exception():
    class Failing:
        source = 'GEMINI'

        def classify(self, *_):
            raise RuntimeError('synthetic-sensitive-marker')
    result = evaluate(load_cases()[:1], Failing())
    assert result['summary']['valid'] == 0
    assert 'synthetic-sensitive-marker' not in json.dumps(result)


@pytest.mark.parametrize('perfect', [False, True])
def test_metrics_are_correct_for_known_mixed_and_perfect_predictions(perfect):
    cases = [dict(id=str(i), language='en' if i < 2 else 'vi', title='Synthetic',
                  description='Synthetic only', category='OTHER', priority='LOW') for i in range(4)]
    correct = {'category': 'OTHER', 'priority': 'LOW', 'summary': 'Synthetic result'}
    outputs = [correct] * 4 if perfect else [correct,
        {**correct, 'priority': 'HIGH'}, {**correct, 'category': 'ACCOUNT'}, {**correct, 'category': 'INVALID'}]
    class FixtureClassifier:
        source = 'MOCK'

        def __init__(self):
            self.outputs = iter(outputs)

        def classify(self, *_):
            return next(self.outputs)
    result = evaluate(cases, FixtureClassifier())
    assert result['summary'] == ({'cases': 4, 'valid': 4, 'category_correct': 4,
                                  'priority_correct': 4, 'joint_correct': 4} if perfect else
                                 {'cases': 4, 'valid': 3, 'category_correct': 2,
                                  'priority_correct': 2, 'joint_correct': 1})


def test_provider_defaults_keep_reports_separate_and_explicit_output_works(tmp_path, monkeypatch):
    import evaluate_ai as runner
    dataset = tmp_path / 'evaluation'
    dataset.mkdir()
    (dataset / 'tickets.json').write_text(json.dumps({'cases': load_cases()}), encoding='utf-8')
    monkeypatch.setattr(runner, 'ROOT', tmp_path)
    class FakeGemini:
        source = 'GEMINI'

        def __init__(self, settings):
            assert settings.ai_max_attempts == '1'

        def classify(self, *_):
            return {'category': 'OTHER', 'priority': 'LOW', 'summary': 'Synthetic fake response'}
    monkeypatch.setattr(runner, 'GeminiClassifier', FakeGemini)
    monkeypatch.setenv('GEMINI_API_KEY', 'synthetic-not-a-real-key')
    monkeypatch.setenv('GEMINI_MODEL', 'synthetic-model')
    assert main(['--provider', 'mock']) == 0
    mock_path = tmp_path / 'artifacts/ai-evaluation-mock.json'
    before = mock_path.read_bytes()
    assert main(['--provider', 'gemini', '--allow-live', '--limit', '1']) == 0
    assert mock_path.read_bytes() == before
    gemini_path = tmp_path / 'artifacts/ai-evaluation-gemini.json'
    assert json.loads(gemini_path.read_text(encoding='utf-8'))['provider'] == 'GEMINI'
    assert main(['--output', 'artifacts/explicit-mock.json', '--limit', '1']) == 0
    assert (tmp_path / 'artifacts/explicit-mock.json').exists()


def test_runner_dataset_path_rejects_non_evaluation_input():
    with pytest.raises(SystemExit) as exc:
        main(['--dataset', 'backend/credentials.json'])
    assert exc.value.code == 2


def test_demo_seed_refuses_existing_file_and_preserves_bytes(tmp_path):
    path = tmp_path / 'owner.db'
    path.write_bytes(b'Synthetic owner bytes')
    with pytest.raises(FileExistsError):
        seed_demo(path)
    assert path.read_bytes() == b'Synthetic owner bytes'


def test_demo_seed_creates_new_database_without_ai(tmp_path, monkeypatch):
    monkeypatch.setattr(MockClassifier, 'classify', lambda *_: pytest.fail('Seed must never classify'))
    path = tmp_path / 'demo.db'
    assert seed_demo(path) == 24
    with sqlite3.connect(path) as conn:
        assert conn.execute('SELECT count(*) FROM tickets').fetchone()[0] == 24
        assert conn.execute('SELECT count(*) FROM tickets WHERE classification_source IS NOT NULL').fetchone()[0] == 0
    before = path.read_bytes()
    with pytest.raises(FileExistsError):
        seed_demo(path)
    assert path.read_bytes() == before


def test_demo_seed_refuses_existing_sqlite_companions(tmp_path):
    path = tmp_path / 'owner.db'
    companion = tmp_path / 'owner.db-wal'
    companion.write_bytes(b'Synthetic owner WAL')
    with pytest.raises(FileExistsError):
        seed_demo(path)
    assert not path.exists()
    assert companion.read_bytes() == b'Synthetic owner WAL'


def test_demo_seed_rejects_url_query_before_reserving_file(tmp_path, monkeypatch):
    import seed_demo as module
    from sqlalchemy.engine import make_url
    # On Unix this is a legal filename, but a raw URL opens existing-owner.db.
    assert make_url('sqlite:////tmp/existing-owner.db?unused=.db').database == '/tmp/existing-owner.db'
    monkeypatch.setattr(module.os, 'open', lambda *_: pytest.fail('Must reject before any filesystem write'))
    with pytest.raises(ValueError, match='query'):
        seed_demo(tmp_path / 'existing-owner.db?unused=.db')


def test_id_smoke_db_mismatch_cleans_original_fixture(client, tmp_path, monkeypatch):
    from contextlib import nullcontext
    import portfolio_id_ui_smoke as smoke
    from app.database import build_database, initialize
    folder = tmp_path / 'artifacts'
    folder.mkdir()
    path = folder / 'different.db'
    engine, _ = build_database('sqlite:///' + path.as_posix())
    initialize(engine)
    engine.dispose()
    monkeypatch.setattr(smoke, 'ROOT', tmp_path)
    monkeypatch.setenv('SMOKE_DATABASE', str(path))
    monkeypatch.setenv('SMOKE_API_URL', 'http://synthetic-only.test')
    monkeypatch.setenv('SMOKE_FRONTEND_URL', 'http://synthetic-only.test')
    monkeypatch.setattr(smoke.httpx, 'Client', lambda **_: nullcontext(client))
    monkeypatch.setattr(smoke.subprocess, 'Popen', lambda *_a, **_k: pytest.fail('Must reject before Chrome'))
    with pytest.raises(AssertionError, match='same isolated DB'):
        smoke.main()
    assert client.get('/tickets').json() == []
    with sqlite3.connect(path) as conn:
        assert conn.execute('SELECT count(*) FROM tickets').fetchone()[0] == 0
