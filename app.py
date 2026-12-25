from flask import Flask, render_template, request, redirect, url_for,send_file,session
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from db import get_db_connection
from datetime import datetime
import os
from pdf_report import generate_pdf

app = Flask(__name__)
app.secret_key = "expense_tracker_secret_key"
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function
@app.route("/", methods=["GET", "POST"])
@login_required
def home():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        description = request.form["description"]
        amount = float(request.form["amount"])
        category = request.form["category"]

        cursor.execute(
            "INSERT INTO transactions (description, amount, category,user_id) VALUES (%s,%s, %s, %s)",
            (description, amount, category,session["user_id"])
        )
        connection.commit()
        cursor.close()
        connection.close()
        return redirect(url_for("home"))

    cursor.execute("SELECT * FROM transactions WHERE user_id = %s ORDER BY id DESC",(session["user_id"],))
    transactions = cursor.fetchall()

    income = sum(float(t["amount"]) for t in transactions if t["category"] == "Income")
    expense = sum(float(t["amount"]) for t in transactions if t["category"] == "Expense")
    balance = income - expense

    cursor.close()
    connection.close()

    return render_template("index.html", transactions=transactions,
                           income=income, expense=expense, balance=balance)


@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete_transaction(id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM transactions WHERE id = %s AND user_id = %s",
        (id, session["user_id"])
    )

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("home"))


@app.route("/monthly-report")
@login_required
def monthly_report():
    month = request.args.get("month") or datetime.now().strftime("%Y-%m")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM transactions
        WHERE DATE_FORMAT(created_at, '%Y-%m') = %s AND user_id = %s
        ORDER BY created_at DESC
    """, (month,session["user_id"]))

    transactions = cursor.fetchall()

    income = sum(float(t["amount"]) for t in transactions if t["category"] == "Income")
    expense = sum(float(t["amount"]) for t in transactions if t["category"] == "Expense")
    balance = income - expense

    cursor.close()
    connection.close()

    return render_template("monthly_report.html",
                           transactions=transactions,
                           income=income,
                           expense=expense,
                           balance=balance,
                           month=month)

@app.route("/analytics")
@login_required
def analytics():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM transactions WHERE user_id = %s",(session["user_id"],))
    transactions = cursor.fetchall()

    income = sum(float(t["amount"]) for t in transactions if t["category"] == "Income")
    expense = sum(float(t["amount"]) for t in transactions if t["category"] == "Expense")

    cursor.close()
    connection.close()

    return render_template("analytics.html", income=income, expense=expense)

@app.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_transaction(id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        description = request.form["description"]
        amount = float(request.form["amount"])
        category = request.form["category"]

        cursor.execute("""
            UPDATE transactions
            SET description=%s, amount=%s, category=%s
            WHERE id=%s AND user_id=%s
        """, (description, amount, category, id, session["user_id"]))

        connection.commit()
        cursor.close()
        connection.close()
        return redirect(url_for("home"))

    cursor.execute(
        "SELECT * FROM transactions WHERE id=%s AND user_id=%s",
        (id, session["user_id"])
    )

    transaction = cursor.fetchone()

    cursor.close()
    connection.close()

    if not transaction:
        return "Transaction not found!"

    return render_template("edit.html", transaction=transaction)
@app.route("/download-pdf")
@login_required
def download_pdf():
    month = request.args.get("month") or datetime.now().strftime("%Y-%m")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM transactions
        WHERE DATE_FORMAT(created_at, '%Y-%m') = %s AND user_id = %s
        ORDER BY created_at DESC
    """, (month,session["user_id"]))

    transactions = cursor.fetchall()

    cursor.close()
    connection.close()

    pdf_file = generate_pdf(transactions, month)

    return send_file(
        pdf_file,
        as_attachment=True,
        download_name=f"expense_report_{month}.pdf",
        mimetype="application/pdf"
    )
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        password_hash = generate_password_hash(password)

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            cursor.close()
            connection.close()
            return "Email already registered!"

        cursor.execute("""
            INSERT INTO users (name, email, password_hash)
            VALUES (%s, %s, %s)
        """, (name, email, password_hash))

        connection.commit()

        cursor.close()
        connection.close()

        return "Registration Successful!"

    return render_template("register.html")
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect(url_for("home"))

        return "Invalid Email or Password!"

    return render_template("login.html")
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))
if __name__ == "__main__":
    app.run(debug=True,
     use_reloader=False)
