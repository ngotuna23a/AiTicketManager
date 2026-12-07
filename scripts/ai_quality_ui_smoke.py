"""Bilingual Mock classification browser smoke. Explicit EMPTY isolated Mock API only."""
import json
import os
import subprocess
import time
import urllib.request
from uuid import uuid4

import httpx

from ui_smoke import API_URL, ARTIFACTS, Browser


def main():
    if not os.getenv('SMOKE_API_URL') or not os.getenv('SMOKE_FRONTEND_URL'):
        raise RuntimeError('Explicit isolated smoke URLs required.')
    cases = [
        ('Password guide', 'Where can I read reset instructions?', 'ACCOUNT', 'LOW'),
        ('Refund inquiry', 'Duplicate charge for my plan. Not urgent.', 'BILLING', 'MEDIUM'),
        ('Server outage', 'All staff cannot work right now.', 'TECHNICAL', 'HIGH'),
        ('Bản sao hóa đơn', 'Xin bản sao để lưu hồ sơ, không cần gấp.', 'BILLING', 'LOW'),
        ('Đăng nhập báo lỗi', 'Chỉ máy phụ gặp lỗi. Vẫn làm việc được trên máy chính.', 'ACCOUNT', 'MEDIUM'),
        ('Ứng dụng sập', 'Nhân viên không làm việc được. Khẩn cấp.', 'TECHNICAL', 'HIGH'),
    ]
    owned, browser, process, checks = [], None, None, []
    marker = ' Synthetic UI fixture ' + uuid4().hex
    with httpx.Client(base_url=API_URL, timeout=10) as api:
        assert api.get('/openapi.json').json()['x-ai-mode'] == 'MOCK'
        assert api.get('/dashboard/stats').json()['total'] == 0
        try:
            process = subprocess.Popen([
                'C:/Program Files/Google/Chrome/Application/chrome.exe', '--headless=new', '--disable-gpu', '--no-first-run',
                '--remote-debugging-port=9229', '--user-data-dir=' + str(ARTIFACTS / 'ai-quality-profile'), 'about:blank',
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
            for _ in range(100):
                try:
                    with urllib.request.urlopen('http://127.0.0.1:9229/json', timeout=1) as response:
                        pages = json.load(response)
                    break
                except OSError:
                    time.sleep(.1)
            browser = Browser(next(p['webSocketDebuggerUrl'] for p in pages if p['type'] == 'page'))
            for title, description, category, priority in cases:
                created = api.post('/tickets', json={'title': title, 'description': description + marker})
                created.raise_for_status()
                identifier = created.json()['id']
                owned.append(identifier)
                ready = ('location.pathname===' + json.dumps(f'/tickets/{identifier}')
                         + ' && document.querySelector("h1")?.textContent===' + json.dumps(title)
                         + " && document.body.innerText.includes('Backend mode: Mock/Demo')")
                browser.navigate(f'/tickets/{identifier}', ready)
                browser.click('Classify ticket')
                browser.wait("document.querySelector('.toast')?.textContent.includes('Classification saved.')")
                saved = api.get(f'/tickets/{identifier}').json()
                assert (saved['category'], saved['priority'], saved['classification_source']) == (category, priority, 'MOCK'), (title, saved['category'], saved['priority'])
                assert saved['status'] == 'OPEN' and saved['classified_at'] and 1 <= len(saved['summary']) <= 300
                browser.js('window.aiQualityBeforeReload=true')
                browser.navigate(f'/tickets/{identifier}', ready + " && !window.aiQualityBeforeReload && document.body.innerText.includes('Last classification: Mock/Demo')")
                assert browser.js('document.body.innerText.includes(' + json.dumps(priority.title()) + ')')
                checks.append(title + ': ' + category + '/' + priority + ' persisted/reloaded in UI')
            assert not browser.errors, browser.errors
            report = {'status': 'PASS', 'checks': checks, 'javascript_exceptions': browser.errors,
                      'mode': 'MOCK', 'live_api_calls': 0, 'frontend_url': os.environ['SMOKE_FRONTEND_URL'], 'api_url': API_URL}
            (ARTIFACTS / 'final-ai-ui-smoke.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
            print(json.dumps({'status': report['status'], 'groups': len(checks), 'javascript_exceptions': browser.errors}))
        finally:
            if browser:
                browser.connection.__exit__(None, None, None)
            if process:
                process.terminate()
                process.wait(timeout=10)
            for identifier in owned:
                current = api.get(f'/tickets/{identifier}')
                if current.status_code == 200 and marker in current.json()['description']:
                    assert api.delete(f'/tickets/{identifier}').status_code == 204


if __name__ == '__main__':
    main()
