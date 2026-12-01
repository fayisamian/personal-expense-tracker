
from app.models import User, Expense
from app.extensions import db
from werkzeug.security import generate_password_hash


def test_add_expense(client, app):
    # Create a test user
    with app.app_context():
        user = User(
            username="expenseuser",
            email="expense@example.com",
            password=generate_password_hash("testpassword123")
        )
        db.session.add(user)
        db.session.commit()

    # Log in
    client.post(
        "/login",
        data={
            "email": "expense@example.com",
            "password": "testpassword123"
        }
    )

    # Add an expense
    response = client.post(
        "/add-expense",
        data={
            "description": "Grocery shopping",
            "amount": "500",
            "category": "Food & Dining",
            "transaction_type": "expense",
            "date": "2026-11-30"
        },
        follow_redirects=False
    )

    assert response.status_code == 302
    print("Redirected to:", response.location)

    # Verify the expense was saved
    with app.app_context():
        expense = db.session.execute(
            db.select(Expense).filter_by(
                description="Grocery shopping"
            )
        ).scalar_one_or_none()

        assert expense is not None
        assert expense.amount == 500
        assert expense.category == "Food & Dining"
        assert expense.transaction_type == "expense"


def test_edit_expense(client, app):
    # Create a test user and an expense
    with app.app_context():
        user = User(
            username="edituser",
            email="edit@example.com",
            password=generate_password_hash("testpassword123")
        )
        db.session.add(user)
        db.session.commit()

        expense = Expense(
            description="Old description",
            amount=300,
            category="Food & Dining",
            transaction_type="expense",
            user_id=user.id
        )
        db.session.add(expense)
        db.session.commit()
        expense_id = expense.id

    # Log in
    client.post(
        "/login",
        data={
            "email": "edit@example.com",
            "password": "testpassword123"
        }
    )

    # Update the expense
    response = client.post(
        f"/edit-expense/{expense_id}",
        data={
            "description": "Updated description",
            "amount": "750",
            "category": "Groceries",
            "transaction_type": "expense",
            "date": "2026-11-30"
        },
        follow_redirects=False
    )

    assert response.status_code == 302

    # Verify the updated expense
    with app.app_context():
        updated_expense = db.session.get(Expense, expense_id)

        assert updated_expense.description == "Updated description"
        assert updated_expense.amount == 750
        assert updated_expense.category == "Groceries"



def test_delete_expense(client, app):
    # Create a test user and an expense
    with app.app_context():
        user = User(
            username="deleteuser",
            email="delete@example.com",
            password=generate_password_hash("testpassword123")
        )
        db.session.add(user)
        db.session.commit()

        expense = Expense(
            description="Expense to delete",
            amount=200,
            category="Groceries",
            transaction_type="expense",
            user_id=user.id
        )
        db.session.add(expense)
        db.session.commit()
        expense_id = expense.id

    # Log in
    client.post(
        "/login",
        data={
            "email": "delete@example.com",
            "password": "testpassword123"
        }
    )

    # Delete the expense
    response = client.post(
        f"/delete-expense/{expense_id}",
        follow_redirects=False
    )

    assert response.status_code == 302

    # Verify the expense was deleted
    with app.app_context():
        deleted_expense = db.session.get(Expense, expense_id)
        assert deleted_expense is None



def test_user_cannot_edit_another_users_expense(client, app):
    # Create two users and an expense belonging to User 1
    with app.app_context():
        user1 = User(
            username="userone",
            email="user1@example.com",
            password=generate_password_hash("password123")
        )
        user2 = User(
            username="usertwo",
            email="user2@example.com",
            password=generate_password_hash("password123")
        )

        db.session.add_all([user1, user2])
        db.session.commit()

        expense = Expense(
            description="User 1 expense",
            amount=500,
            category="Groceries",
            transaction_type="expense",
            user_id=user1.id
        )

        db.session.add(expense)
        db.session.commit()
        expense_id = expense.id

    # Log in as User 2
    client.post(
        "/login",
        data={
            "email": "user2@example.com",
            "password": "password123"
        }
    )

    # Try to edit User 1's expense
    response = client.post(
        f"/edit-expense/{expense_id}",
        data={
            "description": "Unauthorized change",
            "amount": "1000",
            "category": "Shopping",
            "transaction_type": "expense",
            "date": "2026-11-30"
        }
    )

    # Access should be denied
    assert response.status_code == 404

    # Verify the original expense remains unchanged
    with app.app_context():
        saved_expense = db.session.get(Expense, expense_id)

        assert saved_expense.description == "User 1 expense"
        assert saved_expense.amount == 500



def test_user_cannot_delete_another_users_expense(client, app):
    # Create two users and an expense belonging to User 1
    with app.app_context():
        user1 = User(
            username="owner",
            email="owner@example.com",
            password=generate_password_hash("password123")
        )
        user2 = User(
            username="otheruser",
            email="other@example.com",
            password=generate_password_hash("password123")
        )

        db.session.add_all([user1, user2])
        db.session.commit()

        expense = Expense(
            description="Owner's expense",
            amount=800,
            category="Groceries",
            transaction_type="expense",
            user_id=user1.id
        )

        db.session.add(expense)
        db.session.commit()
        expense_id = expense.id

    # Log in as User 2
    client.post(
        "/login",
        data={
            "email": "other@example.com",
            "password": "password123"
        }
    )

    # Try to delete User 1's expense
    response = client.post(
        f"/delete-expense/{expense_id}",
        follow_redirects=False
    )

    assert response.status_code == 404

    # Verify the original expense still exists
    with app.app_context():
        saved_expense = db.session.get(Expense, expense_id)

        assert saved_expense is not None
        assert saved_expense.description == "Owner's expense"
        assert saved_expense.amount == 800
