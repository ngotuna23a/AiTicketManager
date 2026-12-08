"""Real-browser signed-64 ID regression. Explicit isolated mock server + artifacts DB only."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import time
import urllib.request
from uuid import uuid4

import httpx

from ui_smoke import ARTIFACTS, API_URL, Browser, ROOT


def main():
    if not os.getenv('SMOKE_API_URL') or not os.getenv('SMOKE_FRONTEND_URL'):
        raise RuntimeError('Explicit isolated smoke URLs required.')
    path = Path(os.environ['SMOKE_DATABASE']).resolve()
    if not path.is_relative_to(ROOT / 'artifacts') or not path.is_file():
        raise RuntimeError('Use an existing, isolated database in artifacts/.')
    owned, browser, process = set(), None, None
    identifiers = (9007199254740992, 9007199254740993)
    description = 'Synthetic invoice exact ID verification ' + uuid4().hex
    with httpx.Client(base_url=API_URL, timeout=10) as api:
        assert api.get('/openapi.json').json()['x-ai-mode'] == 'MOCK'
        assert api.get('/dashboard/stats').json()['total'] == 0
        with sqlite3.connect(path) as conn:
            assert conn.execute('SELECT count(*) FROM tickets').fetchone()[0] == 0
        try:
            for index, identifier in enumerate(identifiers):
                title = f'Synthetic precision neighbor {index}'
                response = api.post('/tickets', json={'title': title, 'description': description})
                response.raise_for_status()
                original = response.json()['id']
                owned.add(original)
                with sqlite3.connect(path) as conn:
                    changed = conn.execute('UPDATE tickets SET id=? WHERE id=? AND title=? AND description=?',
                                           (identifier, original, title, description))
                    assert changed.rowcount == 1, 'API and SMOKE_DATABASE must identify the same isolated DB.'
                owned.add(identifier)
                exact = api.get(f'/tickets/{identifier}')
                assert exact.status_code == 200 and exact.json()['description'] == description, 'API and database mismatch.'
            assert len(api.get('/tickets').json()) == 2, 'The URL must point at the same isolated DB.'
            process = subprocess.Popen([
                'C:/Program Files/Google/Chrome/Application/chrome.exe', '--headless=new', '--disable-gpu', '--no-first-run',
                '--remote-debugging-port=9227', '--user-data-dir=' + str(ARTIFACTS / 'portfolio-id-profile'), 'about:blank',
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
            for _ in range(100):
                try:
                    with urllib.request.urlopen('http://127.0.0.1:9227/json', timeout=1) as response:
                        pages = json.load(response)
                    break
                except OSError:
                    time.sleep(.1)
            browser = Browser(next(p['webSocketDebuggerUrl'] for p in pages if p['type'] == 'page'))
            browser.navigate('/tickets', "document.querySelectorAll('tbody tr').length===2")
            links = browser.js("Array.from(document.querySelectorAll('tbody a')).map(a=>a.getAttribute('href'))")
            assert all(f'/tickets/{identifier}' in links for identifier in identifiers), links
            browser.navigate('/tickets/9007199254740993', "document.querySelector('h1')?.textContent.includes('neighbor 1')")
            assert browser.js("document.querySelector('.eyebrow').textContent.includes('9007199254740993')")
            browser.click('Classify ticket')
            browser.wait("document.querySelector('.toast')?.textContent.includes('Classification saved.')")
            assert api.get('/tickets/9007199254740993').json()['classification_source'] == 'MOCK'
            assert api.get('/tickets/9007199254740992').json()['classification_source'] is None
            browser.click('Edit')
            browser.fill('[name=title]', 'Synthetic exact large ID edited')
            browser.click('Save changes')
            browser.wait("document.querySelector('h1')?.textContent==='Synthetic exact large ID edited'")
            assert api.get('/tickets/9007199254740992').json()['title'].endswith('neighbor 0')
            browser.dialog_choice = True
            browser.click('Delete')
            browser.wait("location.pathname==='/tickets' && document.querySelectorAll('tbody tr').length===1")
            assert api.get('/tickets/9007199254740993').status_code == 404
            assert api.get('/tickets/9007199254740992').status_code == 200
            browser.navigate('/tickets/9223372036854775808', "document.body.innerText.includes('Page not found')")
            assert not browser.errors, browser.errors
            report = {'status': 'PASS', 'checks': ['distinct exact list links', 'exact detail + classification',
                      'exact edit with unchanged neighbor', 'exact delete with preserved neighbor', 'out-of-range route rejected'],
                      'javascript_exceptions': browser.errors, 'live_api_calls': 0}
            (ARTIFACTS / 'portfolio-id-ui-smoke.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
            print(json.dumps(report))
        finally:
            if browser:
                browser.connection.__exit__(None, None, None)
            if process:
                process.terminate()
                process.wait(timeout=10)
            for identifier in owned:
                current = api.get(f'/tickets/{identifier}')
                if current.status_code == 404:
                    continue
                current.raise_for_status()
                # A concurrent replacement must never be removed by cleanup.
                if current.json()['description'] == description:
                    assert api.delete(f'/tickets/{identifier}').status_code == 204


if __name__ == '__main__':
    main()
