
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime

from ..extensions import db
from ..models import Expense


expenses_bp = Blueprint("expenses", __name__)


EXPENSE_CATEGORIES = [
    "Food & Dining",
    "Groceries",
    "Transportation",
    "Fuel",
    "Shopping",
    "Rent",
    "Electricity & Bills",
    "Internet & Mobile",
    "Healthcare",
    "Education",
    "Entertainment",
    "Travel",
    "Personal Care",
    "Subscriptions",
    "Home & Maintenance",
    "Insurance",
    "Other Expenses"
]

INCOME_CATEGORIES = [
    "Salary",
    "Freelancing",
    "Business Income",
    "Investment Returns",
    "Interest",
    "Rental Income",
    "Gift",
    "Other Income"
]


@expenses_bp.route("/add-expense", methods=["GET", "POST"])
@login_required
def add_expense():

    if request.method == "POST":

        description = request.form.get("description", "").strip()
        category = request.form.get("category", "")
        transaction_type = request.form.get("transaction_type", "")

        if transaction_type not in ["income", "expense"]:
            flash("Invalid transaction type.")
            return redirect(url_for("expenses.add_expense"))

        if transaction_type == "expense":
            allowed_categories = EXPENSE_CATEGORIES
        else:
            allowed_categories = INCOME_CATEGORIES

        if category not in allowed_categories:
            flash("Invalid category for this transaction type.")
            return redirect(url_for("expenses.add_expense"))

        if not description:
            flash("Description is required.")
            return redirect(url_for("expenses.add_expense"))

        try:
            amount = float(request.form.get("amount", ""))
        except ValueError:
            flash("Please enter a valid amount.")
            return redirect(url_for("expenses.add_expense"))

        if not 0 < amount < float("inf"):
            flash("Amount must be greater than zero.")
            return redirect(url_for("expenses.add_expense"))

        try:
            date = datetime.strptime(
                request.form.get("date", ""), "%Y-%m-%d"
            )
        except ValueError:
            flash("Please enter a valid date.")
            return redirect(url_for("expenses.add_expense"))

        new_expense = Expense(
            description=description,
            amount=amount,
            category=category,
            transaction_type=transaction_type,
            date=date,
            user_id=current_user.id
        )

        db.session.add(new_expense)
        db.session.commit()

        flash("Transaction added successfully!")

        return redirect(url_for("dashboard.dashboard"))

    return render_template("add_expense.html")


@expenses_bp.route("/edit-expense/<int:expense_id>", methods=["GET", "POST"])
@login_required
def edit_expense(expense_id):

    expense = Expense.query.filter_by(
        id=expense_id,
        user_id=current_user.id
    ).first_or_404()

    if request.method == "POST":

        description = request.form.get("description", "").strip()
        category = request.form.get("category", "")
        transaction_type = request.form.get("transaction_type", "")

        if transaction_type not in ["income", "expense"]:
            flash("Invalid transaction type.")
            return redirect(url_for(
                "expenses.edit_expense", expense_id=expense.id
            ))

        if transaction_type == "expense":
            allowed_categories = EXPENSE_CATEGORIES
        else:
            allowed_categories = INCOME_CATEGORIES

        if category not in allowed_categories:
            flash("Invalid category for this transaction type.")
            return redirect(url_for(
                "expenses.edit_expense", expense_id=expense.id
            ))

        if not description:
            flash("Description is required.")
            return redirect(url_for(
                "expenses.edit_expense", expense_id=expense.id
            ))

        try:
            amount = float(request.form.get("amount", ""))
        except ValueError:
            flash("Please enter a valid amount.")
            return redirect(url_for(
                "expenses.edit_expense", expense_id=expense.id
            ))

        if not 0 < amount < float("inf"):
            flash("Amount must be greater than zero.")
            return redirect(url_for(
                "expenses.edit_expense", expense_id=expense.id
            ))

        try:
            date = datetime.strptime(
                request.form.get("date", ""), "%Y-%m-%d"
            )
        except ValueError:
            flash("Please enter a valid date.")
            return redirect(url_for(
                "expenses.edit_expense", expense_id=expense.id
            ))

        expense.description = description
        expense.amount = amount
        expense.category = category
        expense.transaction_type = transaction_type
        expense.date = date

        db.session.commit()

        flash("Transaction updated successfully!")

        return redirect(url_for("dashboard.dashboard"))

    return render_template("edit_expense.html", expense=expense)


@expenses_bp.route("/delete-expense/<int:expense_id>", methods=["POST"])
@login_required
def delete_expense(expense_id):

    expense = Expense.query.filter_by(
        id=expense_id,
        user_id=current_user.id
    ).first_or_404()

    db.session.delete(expense)
    db.session.commit()

    flash("Transaction deleted successfully!")

    return redirect(url_for("dashboard.dashboard"))
