"""Kept in its own file so a lock-out cannot disturb other tests (each file gets its own server)."""
import requests


def test_repeated_wrong_passwords_are_slowed_or_blocked(server):
    """TC-SEC-07 | OWASP | After many wrong passwords in a row, the login is blocked or slowed (HTTP 429)"""
    codes = [
        requests.post(server.url("/api/login"), json={"username": "hr", "password": f"wrong-{i}"}).status_code
        for i in range(15)
    ]
    assert 429 in codes
