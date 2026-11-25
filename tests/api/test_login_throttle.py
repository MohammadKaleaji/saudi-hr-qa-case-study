"""Kept in its own file so a lock-out cannot disturb other tests (each file gets its own server)."""
import requests


def test_repeated_wrong_passwords_are_slowed_or_blocked(server):
    """TC-SEC-07 | OWASP | After many wrong passwords in a row, the login is blocked or slowed (HTTP 429)"""
    codes = [
        requests.post(server.url("/api/login"), json={"username": "hr", "password": f"wrong-{i}"}).status_code
        for i in range(15)
    ]
    assert 429 in codes


def test_blocking_one_account_does_not_block_other_users(server):
    """TC-SEC-09 | BUG-022 | While 'hr' is blocked, another user can still log in"""
    for i in range(8):
        requests.post(server.url("/api/login"), json={"username": "hr", "password": f"wrong-{i}"})
    r = requests.post(server.url("/api/login"), json={"username": "manager", "password": "Passw0rd!"})
    assert r.status_code == 200
