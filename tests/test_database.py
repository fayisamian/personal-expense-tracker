
from app.extensions import db


def test_uses_separate_test_database(app):
    assert app.config["TESTING"] is True
    assert db.engine.dialect.name == "sqlite"
