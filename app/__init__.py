import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv

db = SQLAlchemy()
login_manager = LoginManager()

# Send users to the login page if they try to access a protected page.
login_manager.login_view = "main.login"

csrf = CSRFProtect()


def create_app():
    load_dotenv()

    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///securevuln.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


    # Limit how long a session can remain valid.
    app.config["PERMANENT_SESSION_LIFETIME"] = 1800

    # We're using HTTP for local development.
    # This must be True when the application is deployed with HTTPS.
    app.config["SESSION_COOKIE_SECURE"] = False

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from app.routes import main
    app.register_blueprint(main)



    @app.after_request
    def add_security_headers(response):
        # Stop browsers from guessing the content type.
        response.headers["X-Content-Type-Options"] = "nosniff"

        # Prevent our pages from being displayed inside other sites' frames.
        response.headers["X-Frame-Options"] = "DENY"

        # Avoid sharing full URLs when navigating to other websites.
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        return response

    return app

# Flask-Login uses this to find the user stored in the session.
@login_manager.user_loader
def load_user(user_id):
    from app.models import User
    return db.session.get(User, int(user_id))
