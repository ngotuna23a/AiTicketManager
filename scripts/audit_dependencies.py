"""Query OSV for pinned Python packages; no source, secrets or Ticket data sent."""
import argparse
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='artifacts/backend-final-audit-fixed.json')
    args = parser.parse_args()
    packages = []
    for line in (ROOT / 'backend/requirements.lock.txt').read_text(encoding='utf-8-sig').splitlines():
        if '==' in line:
            packages.append(line.split('==', 1))
    for line in (ROOT / 'backend/requirements-dev.txt').read_text(encoding='utf-8').splitlines():
        if '==' in line:
            packages.append(line.split('==', 1))
    query = {'queries': [{'package': {'name': name, 'ecosystem': 'PyPI'}, 'version': version} for name, version in packages]}
    request = urllib.request.Request('https://api.osv.dev/v1/querybatch', data=json.dumps(query).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        results = json.load(response)['results']
    if len(results) != len(packages):
        raise RuntimeError('Incomplete advisory response; do not mark audit PASS.')
    findings = [{'package': name, 'version': version, 'advisories': result['vulns']} for (name, version), result in zip(packages, results) if result.get('vulns')]
    report = {'source': 'https://api.osv.dev/v1/querybatch', 'packages_checked': len(packages), 'packages': dict(packages), 'findings': findings}
    output = ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({'packages_checked': len(packages), 'findings': findings}))
    return bool(findings)


if __name__ == '__main__':
    raise SystemExit(main())
