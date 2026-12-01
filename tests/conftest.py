
import os

# Set test environment variables BEFORE importing the Flask app.
# This prevents tests from connecting to your Neon production database.
os.environ["SECRET_KEY"] = "pytest-only-secret-key"
os.environ["DATABASE_URL"] = "sqlite://"

import pytest

from app import create_app
from app.extensions import db


@pytest.fixture()
def app():

    flask_app = create_app()

    flask_app.config.update(
        TESTING=True,
        SECRET_KEY="pytest-only-secret-key",
        SQLALCHEMY_DATABASE_URI="sqlite://"
    )

    with flask_app.app_context():
        db.drop_all()
        db.create_all()

        yield flask_app

        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()
