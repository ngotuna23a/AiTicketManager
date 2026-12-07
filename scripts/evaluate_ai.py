"""Offline by default. Gemini requires explicit approval flags and process env, never .env reads."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))

from app.config import Settings
from app.errors import AppError
from app.schemas.tickets import CategoryCode, Priority, TicketCreate
from app.services.ai.classifiers import ClassificationResult, GeminiClassifier, MockClassifier


def load_cases(path=ROOT / 'evaluation/tickets.json'):
    data = json.loads(path.read_text(encoding='utf-8'))
    cases = data['cases']
    if not 20 <= len(cases) <= 30 or len({c['id'] for c in cases}) != len(cases):
        raise ValueError('Expected 20–30 uniquely identified synthetic cases.')
    for case in cases:
        TicketCreate(title=case['title'], description=case['description'])
        CategoryCode(case['category'])
        Priority(case['priority'])
        if case['language'] not in ('en', 'vi'):
            raise ValueError('Unsupported dataset language.')
    return cases


def evaluate(cases, classifier):
    results = []
    for case in cases:
        started = time.perf_counter()
        row = {k: case[k] for k in ('id', 'language', 'category', 'priority')}
        try:
            output = ClassificationResult.model_validate(classifier.classify(case['title'], case['description']))
            row.update(predicted=output.model_dump(mode='json'), category_match=output.category == case['category'],
                       priority_match=output.priority == case['priority'], valid=True)
        except Exception as exc:
            # Do not serialize raw exceptions, provider payloads or credentials.
            row.update(valid=False, category_match=False, priority_match=False,
                       error=exc.code if isinstance(exc, AppError) else 'EVALUATION_ERROR')
        row['latency_ms'] = round((time.perf_counter() - started) * 1000, 2)
        results.append(row)
    def counts(rows):
        return {'cases': len(rows), 'valid': sum(r['valid'] for r in rows),
                'category_correct': sum(r['category_match'] for r in rows),
                'priority_correct': sum(r['priority_match'] for r in rows),
                'joint_correct': sum(r['category_match'] and r['priority_match'] for r in rows)}
    return {'provider': classifier.source, 'summary': counts(results),
            'by_language': {lang: counts([r for r in results if r['language'] == lang]) for lang in ('en', 'vi')},
            'results': results}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--provider', choices=('mock', 'gemini'), default='mock')
    parser.add_argument('--allow-live', action='store_true', help='Use only AFTER explicit Owner approval.')
    parser.add_argument('--limit', type=int)
    parser.add_argument('--dataset', type=Path, help='Synthetic JSON dataset inside evaluation/. Defaults to the frozen baseline.')
    parser.add_argument('--output', help='JSON report inside artifacts/. Defaults to a provider-specific filename.')
    args = parser.parse_args(argv)
    dataset = (ROOT / (args.dataset or 'evaluation/tickets.json')).resolve()
    if not dataset.is_relative_to(ROOT / 'evaluation') or dataset.suffix != '.json':
        parser.error('Dataset must be a synthetic JSON file inside evaluation/.')
    cases = load_cases(dataset)
    if args.limit is not None and not 1 <= args.limit <= len(cases):
        parser.error('limit must be between 1 and the dataset size.')
    if args.provider == 'gemini' and (not args.allow_live or args.limit is None):
        parser.error('Gemini requires Owner approval, --allow-live AND an explicit --limit budget.')
    output = (ROOT / (args.output or f'artifacts/ai-evaluation-{args.provider}.json')).resolve()
    if not output.is_relative_to(ROOT / 'artifacts') or output.suffix != '.json':
        parser.error('Output must be a JSON report inside artifacts/.')
    classifier = MockClassifier()
    model = None
    if args.provider == 'gemini':
        settings = Settings(ai_mode='gemini', ai_max_attempts='1')
        if not settings.gemini_api_key.strip() or not settings.gemini_model.strip():
            parser.error('Configure GEMINI_API_KEY and GEMINI_MODEL in the local process; never send keys in chat.')
        classifier = GeminiClassifier(settings)
        model = settings.gemini_model
    report = evaluate(cases[:args.limit] if args.limit else cases, classifier)
    report.update(dataset_sha256=hashlib.sha256(dataset.read_bytes()).hexdigest(),
                  model=model, max_attempts=1, synthetic_only=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('provider', 'summary', 'by_language')}))
    return 0 if report['summary']['valid'] == report['summary']['cases'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
