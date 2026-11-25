import os

from flask import Flask

from . import api, db, seed, web


def create_app(database=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("HR_SECRET_KEY", "demo-only-not-a-secret")
    app.config["DATABASE"] = database or os.environ.get("HR_DB", "hr_demo.db")

    app.teardown_appcontext(db.close_db)
    app.register_blueprint(web.bp)
    app.register_blueprint(api.bp)

    with app.app_context():
        db.init_db()
        seed.seed(db.get_db())
    return app
