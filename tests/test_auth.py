
from app.models import User
from app.extensions import db


def test_user_registration(client, app):
    response = client.post(
        "/register",
        data={
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpassword123"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        user = db.session.execute(
            db.select(User).filter_by(email="test@example.com")
        ).scalar_one_or_none()

        assert user is not None
        assert user.username == "testuser"
        assert user.password != "testpassword123"


def test_user_login(client):
    client.post(
        "/register",
        data={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "testpassword123"
        }
    )

    response = client.post(
        "/login",
        data={
            "email": "login@example.com",
            "password": "testpassword123"
        },
        follow_redirects=False
    )

    assert response.status_code == 302
    assert response.location.endswith("/dashboard")

    with client.session_transaction() as session:
        assert "_user_id" in session


def test_login_with_wrong_password(client):
    client.post(
        "/register",
        data={
            "username": "wronguser",
            "email": "wrong@example.com",
            "password": "correctpassword"
        }
    )

    response = client.post(
        "/login",
        data={
            "email": "wrong@example.com",
            "password": "incorrectpassword"
        }
    )

    assert response.status_code == 200
    assert b"Invalid email or password!" in response.data
