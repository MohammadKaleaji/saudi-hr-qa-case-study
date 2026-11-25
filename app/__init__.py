import os
from urllib.parse import urlparse

from flask import Flask, jsonify, request

from . import api, db, seed, web

SAFE_METHODS = ("GET", "HEAD", "OPTIONS")


def create_app(database=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("HR_SECRET_KEY", "demo-only-not-a-secret")
    app.config["DATABASE"] = database or os.environ.get("HR_DB", "hr_demo.db")
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    # Set HR_COOKIE_SECURE=1 when the app is served over HTTPS.
    app.config["SESSION_COOKIE_SECURE"] = os.environ.get("HR_COOKIE_SECURE") == "1"

    app.teardown_appcontext(db.close_db)
    app.register_blueprint(web.bp)
    app.register_blueprint(api.bp)

    @app.before_request
    def refuse_cross_site_writes():
        """Refuse a state-changing request that a browser says came from another website."""
        if request.method in SAFE_METHODS:
            return None
        cross_site = request.headers.get("Sec-Fetch-Site") == "cross-site"
        source = request.headers.get("Origin") or request.headers.get("Referer")
        if cross_site or (source and urlparse(source).netloc != request.host):
            if request.path.startswith("/api/"):
                return jsonify(error="Cross-site request refused"), 403
            return "Cross-site request refused", 403
        return None

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        response.headers.setdefault(
            "Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; form-action 'self'"
        )
        return response

    with app.app_context():
        db.init_db()
        seed.seed(db.get_db())
    return app
