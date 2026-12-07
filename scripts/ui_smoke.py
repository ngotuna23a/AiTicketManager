"""Real headless Chrome smoke, using existing websockets dependency (no live AI).

Run from repository root while isolated mock backend and Vite are running.
Only synthetic Tickets created by this script are modified/deleted.
"""
import base64
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.request

from websockets.sync.client import connect

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
SCREENSHOTS = Path(os.getenv("SMOKE_SCREENSHOTS_DIR", str(ROOT / "docs" / "screenshots")))
FRONTEND_URL = os.getenv("SMOKE_FRONTEND_URL", "http://127.0.0.1:5173").rstrip("/")
API_URL = os.getenv("SMOKE_API_URL", "http://127.0.0.1:8000").rstrip("/")


class Browser:
    def __init__(self, url):
        self.connection = connect(url, max_size=16_000_000)
        self.socket = self.connection.__enter__()
        self.sequence = 0
        self.errors = []
        self.dialog_choice = None
        self.command("Page.enable")
        self.command("Runtime.enable")
        self.command("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False})

    def command(self, method, params=None):
        self.sequence += 1
        id = self.sequence
        self.socket.send(json.dumps({"id": id, "method": method, "params": params or {}}))
        while True:
            result = json.loads(self.socket.recv(timeout=15))
            if result.get("method") == "Page.javascriptDialogOpening" and self.dialog_choice is not None:
                self.sequence += 1
                self.socket.send(json.dumps({"id": self.sequence, "method": "Page.handleJavaScriptDialog", "params": {"accept": self.dialog_choice}}))
                self.dialog_choice = None
            if result.get("method") == "Runtime.exceptionThrown":
                self.errors.append(result["params"]["exceptionDetails"].get("text", "JS exception"))
            if result.get("id") == id:
                if "error" in result:
                    raise RuntimeError(result["error"])
                return result.get("result", {})

    def js(self, expression):
        result = self.command("Runtime.evaluate", {"expression": expression, "returnByValue": True, "awaitPromise": True})
        if "exceptionDetails" in result:
            raise AssertionError(result["exceptionDetails"])
        return result.get("result", {}).get("value")

    def wait(self, expression, seconds=10):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            try:
                if self.js(expression):
                    return
            except RuntimeError as exc:
                # Read-only observation can race a page's execution-context swap.
                if not any(text in str(exc) for text in ('Inspected target navigated or closed', 'Cannot find context', 'Execution context was destroyed')):
                    raise
            time.sleep(.1)
        raise AssertionError(f"UI condition timed out: {expression}")

    def navigate(self, path, expected):
        self.command("Page.navigate", {"url": FRONTEND_URL + path})
        self.wait(expected)

    def click(self, text):
        self.js(f"Array.from(document.querySelectorAll('button,a')).find(e => e.textContent.trim() === {json.dumps(text)}).click()")

    def fill(self, selector, value):
        self.js(f"document.querySelector({json.dumps(selector)}).focus()")
        self.command("Input.dispatchKeyEvent", {"type": "keyDown", "key": "a", "code": "KeyA", "modifiers": 2, "windowsVirtualKeyCode": 65})
        self.command("Input.dispatchKeyEvent", {"type": "keyUp", "key": "a", "code": "KeyA", "modifiers": 2, "windowsVirtualKeyCode": 65})
        self.command("Input.insertText", {"text": value})

    def select(self, selector, value):
        self.js(f"(() => {{ const s = document.querySelector({json.dumps(selector)}); s.value = {json.dumps(value)}; s.dispatchEvent(new Event('change', {{bubbles: true}})); }})()")

    def screenshot(self, name):
        SCREENSHOTS.mkdir(exist_ok=True)
        result = self.command("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": True})
        (SCREENSHOTS / name).write_bytes(base64.b64decode(result["data"]))


def main():
    ARTIFACTS.mkdir(exist_ok=True)
    chrome = Path(os.environ.get("PROGRAMFILES", "C:/Program Files")) / "Google/Chrome/Application/chrome.exe"
    process = subprocess.Popen([
        str(chrome), "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
        "--remote-debugging-port=9223", f"--user-data-dir={ARTIFACTS / 'chrome-smoke-profile'}", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
    browser = None
    try:
        pages = None
        for _ in range(100):
            try:
                with urllib.request.urlopen("http://127.0.0.1:9223/json", timeout=1) as response:
                    pages = json.load(response)
                break
            except OSError:
                time.sleep(.1)
        assert pages, "Headless Chrome unavailable"
        browser = Browser(next(p["webSocketDebuggerUrl"] for p in pages if p["type"] == "page"))
        checks = []
        browser.navigate("/", "document.querySelector('.metric strong')?.textContent === '0'")
        assert browser.js("document.body.innerText.includes('Your workspace is ready')")
        browser.screenshot("dashboard-empty.png")
        checks.append("empty dashboard and counters")
        browser.navigate("/tickets", "document.body.innerText.includes('No tickets match')")
        browser.click("+ Create ticket")
        browser.fill("#title", "Synthetic urgent invoice question")
        browser.fill("#description", "Demo only: invoice payment appears blocked. No customer data.")
        browser.click("Create ticket")
        browser.wait("document.querySelector('h1')?.textContent === 'Synthetic urgent invoice question' && document.body.innerText.includes('Backend mode: Mock/Demo')")
        path = browser.js("window.location.pathname")
        checks.append("create and detail deep link")
        browser.navigate("/tickets?status=OPEN&priority=MEDIUM", "document.querySelectorAll('tbody tr').length === 1")
        assert browser.js("document.querySelector('[name=status]').value === 'OPEN' && document.querySelector('[name=priority]').value === 'MEDIUM'")
        checks.append("combined filters")
        browser.navigate(path, "document.body.innerText.includes('Backend mode: Mock/Demo')")
        browser.click("Classify ticket")
        browser.wait("document.body.innerText.includes('Classification saved.')")
        assert browser.js("document.body.innerText.includes('Billing') && document.body.innerText.includes('High') && document.body.innerText.includes('Last classification: Mock/Demo')")
        browser.screenshot("ticket-classified.png")
        checks.append("mock classify and persisted source")
        browser.command("Network.enable")
        browser.command("Network.emulateNetworkConditions", {"offline": True, "latency": 0, "downloadThroughput": -1, "uploadThroughput": -1})
        browser.click("Classify ticket")
        browser.wait("document.querySelector('[role=alert]')?.textContent.includes('Cannot reach the local API')")
        assert browser.js("document.body.innerText.includes('Last classification: Mock/Demo') && !Array.from(document.querySelectorAll('button')).find(e=>e.textContent==='Classify ticket').disabled")
        browser.screenshot("classification-error.png")
        browser.command("Network.emulateNetworkConditions", {"offline": False, "latency": 0, "downloadThroughput": -1, "uploadThroughput": -1})
        browser.click("Classify ticket")
        browser.wait("document.body.innerText.includes('Classification saved.')")
        checks.append("network error retains record and retry succeeds")
        browser.click("Edit")
        browser.wait("!!document.querySelector('#description')")
        browser.fill("#description", "Synthetic description changed after classification.")
        browser.select(".form-grid label:nth-child(1) select", "IN_PROGRESS")
        browser.click("Save changes")
        browser.wait("document.body.innerText.includes('Ticket updated.')")
        assert browser.js("document.body.innerText.includes('No classification yet.') && document.body.innerText.includes('In progress') && document.body.innerText.includes('Billing') && document.body.innerText.includes('High')")
        checks.append("edit clears stale AI metadata and preserves priority/category")
        browser.navigate("/", "document.querySelector('.metric strong')?.textContent === '1'")
        assert browser.js("Array.from(document.querySelectorAll('.metric strong')).map(e=>e.textContent).join(',') === '1,0,1,0'")
        browser.screenshot("dashboard.png")
        browser.command("Emulation.setDeviceMetricsOverride", {"width": 390, "height": 844, "deviceScaleFactor": 1, "mobile": True})
        assert browser.js("document.documentElement.scrollWidth <= 390")
        browser.screenshot("dashboard-mobile.png")
        checks.append("dashboard actual counts and mobile viewport")
        browser.navigate(path, "document.body.innerText.includes('Backend mode: Mock/Demo')")
        browser.dialog_choice = False
        browser.click("Delete")
        assert browser.js("window.location.pathname") == path
        browser.dialog_choice = True
        browser.click("Delete")
        browser.wait("window.location.pathname === '/tickets' && document.body.innerText.includes('No tickets match')")
        checks.append("delete cancellation and confirmed delete")
        browser.navigate("/tickets/999999", "document.querySelector('[role=alert]')?.textContent.includes('Ticket not found')")
        checks.append("not-found state")
        browser.command("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False})
        browser.command("Page.navigate", {"url": API_URL + "/docs"})
        browser.wait("document.querySelectorAll('.opblock').length === 7", seconds=20)
        browser.screenshot("swagger.png")
        checks.append("Swagger renders canonical contract with seven operations")
        assert not browser.errors, browser.errors
        result = {"status": "PASS", "browser": "Chrome headless", "checks": checks, "javascript_exceptions": browser.errors, "mode": "MOCK", "live_gemini": "NOT VERIFIED"}
        (ARTIFACTS / "ui-smoke.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(result, indent=2))
    finally:
        if browser:
            browser.connection.__exit__(None, None, None)
        process.terminate()
        process.wait(timeout=10)


if __name__ == "__main__":
    main()
