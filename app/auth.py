from functools import wraps

from flask import jsonify, redirect, request, session, url_for

from .db import get_db


def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def _wants_json():
    return request.path.startswith("/api/")


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if current_user() is None:
            if _wants_json():
                return jsonify(error="Login required"), 401
            return redirect(url_for("web.login"))
        return view(*args, **kwargs)

    return wrapper


def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            if current_user()["role"] not in roles:
                if _wants_json():
                    return jsonify(error="Forbidden"), 403
                return "Forbidden", 403
            return view(*args, **kwargs)

        return wrapper

    return decorator
