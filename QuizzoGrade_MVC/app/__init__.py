import os
import secrets
from flask import Flask, abort, session, request
from config import Config
from app.repositories.database import init_db, close_db
from app.controllers.auth_controller import auth_bp
from app.controllers.course_controller import course_bp
from app.controllers.question_controller import question_bp
from app.controllers.quiz_controller import quiz_bp
from app.controllers.dashboard_controller import dashboard_bp

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)
    init_db(app.config["DATABASE"])
    app.teardown_appcontext(close_db)

    @app.context_processor
    def inject_csrf_token():
        if "_csrf_token" not in session:
            session["_csrf_token"] = secrets.token_urlsafe(32)
        return {"csrf_token": session["_csrf_token"]}

    @app.before_request
    def protect_state_changing_requests():
        if request.method == "POST":
            submitted = request.form.get("_csrf_token", "")
            expected = session.get("_csrf_token", "")
            if not expected or not secrets.compare_digest(submitted, expected):
                abort(400, description="Invalid or missing CSRF token.")

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(course_bp)
    app.register_blueprint(question_bp)
    app.register_blueprint(quiz_bp)
    return app
