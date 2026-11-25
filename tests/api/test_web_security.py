"""Basic web-security checks (OWASP-style). The brief does not mention them, but an HR system holds
salary and identity data, and the Saudi personal data law makes the employer responsible for protecting it."""
import requests

from helpers import new_employee


def test_login_failure_message_is_the_same_for_wrong_user_and_wrong_password(server):
    """TC-SEC-01 | OWASP | The login error does not reveal whether the username exists"""
    wrong_user = requests.post(server.url("/api/login"), json={"username": "nobody", "password": "x"})
    wrong_pass = requests.post(server.url("/api/login"), json={"username": "hr", "password": "x"})
    assert wrong_user.status_code == wrong_pass.status_code == 401
    assert wrong_user.json() == wrong_pass.json()


def test_session_cookie_is_httponly_and_samesite(server):
    """TC-SEC-02 | OWASP | The session cookie is HttpOnly and has a SameSite setting"""
    r = requests.post(server.url("/api/login"), json={"username": "hr", "password": "Passw0rd!"})
    cookie = r.headers.get("Set-Cookie", "")
    assert "HttpOnly" in cookie
    assert "SameSite" in cookie


def test_approval_from_another_website_is_refused(server):
    """TC-SEC-03 | OWASP | A leave approval sent from another website (Origin header) is refused"""
    leave = server.api("employee2").post(
        server.url("/api/leave"), json={"start_date": "2029-01-07", "end_date": "2029-01-08"}
    ).json()
    manager = server.web("manager")
    r = manager.post(
        server.url(f"/leave/{leave['id']}/approve"),
        headers={"Origin": "http://evil.example", "Referer": "http://evil.example/page"},
        allow_redirects=False,
    )
    assert r.status_code in (400, 403)


def test_approval_from_the_same_website_still_works(server):
    """TC-SEC-08 | BUG-023 | The cross-site check does not block a normal approval made from the app itself"""
    leave = server.api("employee2").post(
        server.url("/api/leave"), json={"start_date": "2029-02-04", "end_date": "2029-02-05"}
    ).json()
    r = server.web("manager").post(
        server.url(f"/leave/{leave['id']}/approve"),
        headers={"Origin": server.base, "Referer": server.base + "/leave/approvals"},
        allow_redirects=False,
    )
    assert r.status_code == 302


def test_pages_send_basic_security_headers(server):
    """TC-SEC-04 | OWASP | Pages send X-Content-Type-Options and clickjacking protection"""
    headers = requests.get(server.url("/login")).headers
    assert headers.get("X-Content-Type-Options", "").lower() == "nosniff"
    assert "X-Frame-Options" in headers or "frame-ancestors" in headers.get("Content-Security-Policy", "")


def test_error_pages_do_not_show_a_stack_trace(server):
    """TC-SEC-05 | OWASP | A broken URL returns a plain error without internal details"""
    r = requests.get(server.url("/employees/not-a-number"))
    assert r.status_code == 404
    assert "Traceback" not in r.text and "werkzeug" not in r.text.lower()


def test_search_text_is_not_reflected_unescaped(server):
    """TC-SEC-06 | OWASP | A script typed into the search box is shown as text, not run"""
    html = server.web("hr").get(server.url("/employees"), params={"q": '"><script>alert(1)</script>'}).text
    assert "<script>alert(1)</script>" not in html
