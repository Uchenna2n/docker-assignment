from flask import Flask, render_template, request, redirect
import os
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

def get_db_connection():
    conn = psycopg2.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        database=os.environ.get("DB_NAME", "expenses"),
        user=os.environ.get("DB_USER", "postgres"),
        password=os.environ.get("DB_PASSWORD", "postgres")
    )
    return conn

def create_table():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id SERIAL PRIMARY KEY,
            description VARCHAR(200) NOT NULL,
            amount DECIMAL(10, 2) NOT NULL,
            category VARCHAR(100) NOT NULL,
            expense_date DATE NOT NULL
        )
    """)

    conn.commit()
    cur.close()
    conn.close()

@app.route("/")
def index():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("SELECT * FROM expenses ORDER BY id DESC")
    expenses = cur.fetchall()

    cur.execute("SELECT COALESCE(SUM(amount), 0) AS total FROM expenses")
    total = cur.fetchone()["total"]

    cur.close()
    conn.close()

    return render_template(
        "index.html",
        expenses=expenses,
        total=total
    )

@app.route("/add", methods=["POST"])
def add_expense():
    description = request.form["description"]
    amount = request.form["amount"]
    category = request.form["category"]
    expense_date = request.form["expense_date"]

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO expenses
        (description, amount, category, expense_date)
        VALUES (%s, %s, %s, %s)
    """, (description, amount, category, expense_date))

    conn.commit()
    cur.close()
    conn.close()

    return redirect("/")

@app.route("/delete/<int:id>", methods=["POST"])
def delete_expense(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM expenses WHERE id = %s", (id,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect("/")

if __name__ == "__main__":
    create_table()
    app.run(host="0.0.0.0", port=5000, debug=True)
