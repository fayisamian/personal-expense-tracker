
import os
from dotenv import load_dotenv
from flask import Flask, redirect, url_for

from .extensions import db, login_manager


def create_app():

    load_dotenv()

    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static"
    )
    os.makedirs(app.instance_path, exist_ok=True)

    # Application configuration
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")

    database_url = os.environ.get("DATABASE_URL")

    if database_url:
        if database_url.startswith("postgres://"):
            database_url = database_url.replace(
                "postgres://", "postgresql+psycopg://", 1
            )
        elif database_url.startswith("postgresql://"):
            database_url = database_url.replace(
                "postgresql://", "postgresql+psycopg://", 1
            )

        app.config["SQLALCHEMY_DATABASE_URI"] = database_url

    else:
        app.config["SQLALCHEMY_DATABASE_URI"] = (
            "sqlite:///expense_tracker.db"
        )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    login_manager.login_view = "auth.login"

    # Load user from database
    from .models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register Blueprints
    from .auth import auth_bp
    from .dashboard import dashboard_bp
    from .expenses import expenses_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(expenses_bp)

    @app.route("/")
    def home():
        return redirect(url_for("auth.login"))

    # Create database tables
    with app.app_context():
        db.create_all()

    return app


app = create_app()
