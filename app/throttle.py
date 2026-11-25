"""A small in-memory limit on failed logins (one process only: fine for a demo, not for production)."""
import time
from collections import defaultdict, deque

MAX_FAILURES_PER_USER = 5      # per IP address and username
MAX_FAILURES_PER_IP = 30       # per IP address, across all usernames
WINDOW_SECONDS = 300           # failures older than this are forgotten

_failures = defaultdict(deque)


def _recent(key, now):
    q = _failures[key]
    while q and now - q[0] > WINDOW_SECONDS:
        q.popleft()
    return q


def _keys(ip, username):
    return ("user", ip, (username or "").strip().lower()), ("ip", ip)


def retry_after(ip, username):
    """Seconds to wait if the login is blocked, otherwise 0."""
    now = time.monotonic()
    user_key, ip_key = _keys(ip, username)
    waits = []
    for key, limit in ((user_key, MAX_FAILURES_PER_USER), (ip_key, MAX_FAILURES_PER_IP)):
        q = _recent(key, now)
        if len(q) >= limit:
            waits.append(int(WINDOW_SECONDS - (now - q[0])) + 1)
    return max(waits) if waits else 0


def record_failure(ip, username):
    now = time.monotonic()
    for key in _keys(ip, username):
        _recent(key, now).append(now)


def clear(ip, username):
    _failures.pop(_keys(ip, username)[0], None)
