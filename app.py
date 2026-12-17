
from flask import Flask, render_template, request
import sqlite3
import os

app = Flask(__name__)

# Database connection
def get_db_connection():
    conn = sqlite3.connect("database.db")
    return conn


# Create database and donor table
def create_database():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS donors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            blood_group TEXT NOT NULL,
            city TEXT NOT NULL,
            phone TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Donor registration
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        name = request.form.get("name", "").strip()
        blood_group = request.form.get("blood_group", "").strip()
        city = request.form.get("city", "").strip()
        phone = request.form.get("phone", "").strip()

        valid_groups = [
            "A+", "A-", "B+", "B-",
            "O+", "O-", "AB+", "AB-"
        ]

        if (not name or not city or
                blood_group not in valid_groups or
                not phone.isdigit() or len(phone) != 10):

            return "Invalid details. Please go back and check your form."

        conn = get_db_connection()

        conn.execute("""
            INSERT INTO donors (name, blood_group, city, phone)
            VALUES (?, ?, ?, ?)
        """, (name, blood_group, city, phone))

        conn.commit()
        conn.close()

        return render_template(
            "register.html",
            success="Donor registered successfully!"
        )

    return render_template("register.html")


# Search donors
@app.route("/search", methods=["GET"])
def search():

    blood_group = request.args.get("blood_group", "").strip()
    city = request.args.get("city", "").strip()

    donors = []

    if blood_group and city:

        conn = get_db_connection()

        donors = conn.execute("""
            SELECT * FROM donors
            WHERE blood_group = ? AND LOWER(city) = LOWER(?)
        """, (blood_group, city)).fetchall()

        conn.close()

    return render_template("search.html", donors=donors)


# Run website
create_database()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
