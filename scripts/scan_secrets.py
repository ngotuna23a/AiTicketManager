"""Offline pattern scan of Git-visible files and optional reachable history. Never print matches."""
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    'google_api_key': re.compile(rb'AIza[0-9A-Za-z_-]{35}'),
    'github_token': re.compile(rb'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})'),
    'aws_access_id': re.compile(rb'(?:AKIA|ASIA)[A-Z0-9]{16}'),
    'private_key': re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
    'provider_token': re.compile(rb'sk-(?:ant-|proj-)?[A-Za-z0-9_-]{32,}'),
}


def git(*args):
    return subprocess.check_output(['git', '-c', f'safe.directory={ROOT.as_posix()}', *args], cwd=ROOT)


def credential_path(path):
    name = Path(path).name.lower()
    return ((name == '.env' or name.startswith('.env.')) and name != '.env.example') or name in (
        'credentials.json', 'id_rsa', 'id_ed25519') or name.endswith(('.pem', '.key', '.p12', '.pfx')) or name.startswith('service-account')


def inspect(data):
    return [name for name, pattern in PATTERNS.items() if pattern.search(data)]


def scan(history=False):
    findings, files, blobs = [], 0, 0
    for raw in git('ls-files', '-z', '--cached', '--others', '--exclude-standard').split(b'\0'):
        if not raw:
            continue
        name = raw.decode('utf-8')
        if credential_path(name):
            findings.append({'scope': 'tree', 'path': name, 'rule': 'credential_path_not_read'})
            continue
        path = ROOT / name
        if path.is_symlink() or not path.is_file():
            continue
        files += 1
        data = path.read_bytes()
        for rule in inspect(data):
            findings.append({'scope': 'tree', 'path': name, 'rule': rule})
    if history:
        seen = set()
        for line in git('rev-list', '--objects', '--all').decode('utf-8').splitlines():
            sha, _, name = line.partition(' ')
            if not name or sha in seen:
                continue
            seen.add(sha)
            if credential_path(name):
                findings.append({'scope': 'history', 'path': name, 'rule': 'credential_path_not_read', 'blob': sha})
                continue
            if git('cat-file', '-t', sha).strip() != b'blob':
                continue
            blobs += 1
            for rule in inspect(git('cat-file', 'blob', sha)):
                findings.append({'scope': 'history', 'path': name, 'rule': rule, 'blob': sha})
    return {'status': 'FAIL' if findings else 'PASS', 'files_checked': files, 'history_blobs_checked': blobs,
            'history_requested': history, 'findings': findings,
            'limitations': 'Known patterns and credential paths only; not proof that all secrets are absent. Ignored runtime files are never read.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--history', action='store_true')
    args = parser.parse_args()
    report = scan(args.history)
    print(json.dumps(report, indent=2))
    return report['status'] != 'PASS'


if __name__ == '__main__':
    raise SystemExit(main())
