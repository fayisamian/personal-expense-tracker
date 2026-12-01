
from flask import Blueprint, render_template
from flask_login import login_required, current_user

from datetime import datetime

from ..extensions import db
from ..models import Expense


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@login_required
def dashboard():

    user_id = current_user.id

    transactions = Expense.query.filter_by(
        user_id=user_id
    ).order_by(Expense.date.desc()).all()

    total_income = db.session.query(
        db.func.sum(Expense.amount)
    ).filter_by(
        user_id=user_id,
        transaction_type="income"
    ).scalar() or 0

    total_expenses = db.session.query(
        db.func.sum(Expense.amount)
    ).filter_by(
        user_id=user_id,
        transaction_type="expense"
    ).scalar() or 0

    balance = total_income - total_expenses

    recent_transactions = transactions[:5]

    # Get the current date
    today = datetime.now()

    # Find the first day of this month
    month_start = datetime(today.year, today.month, 1)

    # Find the first day of next month
    if today.month == 12:
        next_month = datetime(today.year + 1, 1, 1)
    else:
        next_month = datetime(today.year, today.month + 1, 1)

    # Calculate monthly income
    monthly_income = db.session.query(
        db.func.sum(Expense.amount)
    ).filter(
        Expense.user_id == user_id,
        Expense.transaction_type == "income",
        Expense.date >= month_start,
        Expense.date < next_month
    ).scalar() or 0

    # Calculate monthly expenses
    monthly_expenses = db.session.query(
        db.func.sum(Expense.amount)
    ).filter(
        Expense.user_id == user_id,
        Expense.transaction_type == "expense",
        Expense.date >= month_start,
        Expense.date < next_month
    ).scalar() or 0

    # Calculate monthly balance
    monthly_balance = monthly_income - monthly_expenses

    # Calculate expenses by category for this month
    category_totals = db.session.query(
        Expense.category,
        db.func.sum(Expense.amount)
    ).filter(
        Expense.user_id == user_id,
        Expense.transaction_type == "expense",
        Expense.date >= month_start,
        Expense.date < next_month
    ).group_by(
        Expense.category
    ).all()

    category_labels = [row[0] for row in category_totals]
    category_amounts = [float(row[1]) for row in category_totals]

    # Get the last 6 months
    month_keys = []
    month_labels = []

    for i in range(5, -1, -1):
        year = today.year
        month = today.month - i

        while month <= 0:
            month += 12
            year -= 1

        month_keys.append(f"{year}-{month:02d}")

        month_labels.append(
            datetime(year, month, 1).strftime("%b %Y")
        )

    # Get income and expenses grouped by month
    month_expression = db.func.to_char(
        Expense.date,
        db.literal_column("'YYYY-MM'")
    )

    monthly_data = db.session.query(
        month_expression.label("month"),
        Expense.transaction_type,
        db.func.sum(Expense.amount)
    ).filter(
        Expense.user_id == user_id,
        Expense.date >= datetime(
            int(month_keys[0][:4]),
            int(month_keys[0][5:7]),
            1
        ),
        Expense.date < next_month
    ).group_by(
        month_expression,
        Expense.transaction_type
    ).all()

    # Prepare chart data
    income_by_month = {}
    expenses_by_month = {}

    for month, transaction_type, amount in monthly_data:

        if transaction_type == "income":
            income_by_month[month] = float(amount)

        elif transaction_type == "expense":
            expenses_by_month[month] = float(amount)

    monthly_income_values = [
        income_by_month.get(month, 0)
        for month in month_keys
    ]

    monthly_expense_values = [
        expenses_by_month.get(month, 0)
        for month in month_keys
    ]

    return render_template(
        "dashboard.html",
        transactions=transactions,
        total_income=total_income,
        total_expenses=total_expenses,
        balance=balance,
        recent_transactions=recent_transactions,
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        monthly_balance=monthly_balance,
        category_labels=category_labels,
        category_amounts=category_amounts,
        month_labels=month_labels,
        monthly_income_values=monthly_income_values,
        monthly_expense_values=monthly_expense_values
    )
