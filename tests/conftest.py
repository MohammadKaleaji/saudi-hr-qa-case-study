"""Shared test fixtures: a real server on localhost, Playwright browser, and a results recorder."""
import json
import os
import re
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest
import requests

ROOT = Path(__file__).resolve().parent.parent
FIXED_TODAY = "2026-11-25"
PASSWORD = "Passw0rd!"

_results = []


# ------------------------------------------------------------------- server
class Server:
    def __init__(self, base):
        self.base = base

    def url(self, path):
        return self.base + path

    def api(self, username=None):
        """requests.Session logged in through the JSON API (anonymous if no username)."""
        session = requests.Session()
        session.base = self.base
        if username:
            r = session.post(self.url("/api/login"), json={"username": username, "password": PASSWORD})
            assert r.status_code == 200, r.text
        return session

    def web(self, username=None):
        """requests.Session logged in through the HTML login form."""
        session = requests.Session()
        if username:
            r = session.post(
                self.url("/login"),
                data={"username": username, "password": PASSWORD},
                allow_redirects=False,
            )
            assert r.status_code == 302, r.text
        return session


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    db_file = tmp_path_factory.mktemp("db") / "hr_test.db"
    port = _free_port()
    env = {**os.environ, "HR_DB": str(db_file), "HR_PORT": str(port), "HR_FAKE_TODAY": FIXED_TODAY}
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "run.py")], cwd=ROOT, env=env,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    base = f"http://127.0.0.1:{port}"
    deadline = time.time() + 20
    while time.time() < deadline:
        try:
            if requests.get(base + "/health", timeout=1).status_code == 200:
                break
        except requests.RequestException:
            time.sleep(0.2)
    else:
        proc.kill()
        raise RuntimeError("server did not start")
    yield Server(base)
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()


# ------------------------------------------------------------------ browser
@pytest.fixture(scope="session")
def browser_instance():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        yield browser
        browser.close()


@pytest.fixture
def page(browser_instance, server):
    context = browser_instance.new_context(viewport={"width": 1280, "height": 800}, locale="en-US")
    page = context.new_page()
    page.set_default_timeout(8000)
    page.server = server
    yield page
    context.close()


def ui_login(page, username):
    page.goto(page.server.url("/login"))
    page.fill("#username", username)
    page.fill("#password", PASSWORD)
    page.click("#login-button")
    page.wait_for_url(re.compile(r"/employees"))


# ---------------------------------------------------------- results recorder
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        doc = (item.function.__doc__ or "").strip().splitlines()
        title = doc[0] if doc else ""
        message = ""
        if report.failed and call.excinfo is not None:
            message = call.excinfo.exconly()[:700]
        _results.append(
            {
                "nodeid": item.nodeid,
                "title": title,
                "outcome": report.outcome,
                "duration_s": round(report.duration, 3),
                "message": message,
            }
        )
        if report.failed and os.environ.get("CAPTURE_EVIDENCE") and "page" in item.funcargs:
            out = ROOT / "docs" / "evidence" / (re.sub(r"[^A-Za-z0-9]+", "_", item.nodeid)[-90:] + ".png")
            try:
                item.funcargs["page"].screenshot(path=str(out))
            except Exception:
                pass


def pytest_sessionfinish(session, exitstatus):
    target = os.environ.get("RESULTS_FILE")
    if not target:
        return
    counts = {}
    for r in _results:
        counts[r["outcome"]] = counts.get(r["outcome"], 0) + 1
    try:
        version = subprocess.run(
            ["git", "describe", "--tags", "--always", "--dirty"], cwd=ROOT, capture_output=True, text=True
        ).stdout.strip()
    except Exception:
        version = "unknown"
    payload = {
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "app_version": version,
        "fixed_today": FIXED_TODAY,
        "total": len(_results),
        "counts": counts,
        "results": _results,
    }
    path = ROOT / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
