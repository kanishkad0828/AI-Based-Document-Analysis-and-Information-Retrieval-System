
import sqlite3

from pathlib import Path

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


# Database file location

DB_PATH = Path(__file__).resolve().parent / "users.db"


# Establish database connection

def get_connection():

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# Initialize the database

def init_db():

    connection = get_connection()

    try:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                name TEXT NOT NULL,

                email TEXT UNIQUE NOT NULL,

                password_hash TEXT NOT NULL,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )
        """)

        connection.commit()

    finally:

        connection.close()


# Register a new user

def create_user(name, email, password):

    name = name.strip()

    email = email.strip().lower()

    if not name or not email or len(password) < 8:

        return False

    password_hash = generate_password_hash(password)

    connection = get_connection()

    try:

        connection.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (name, email, password_hash)
        )

        connection.commit()

        return True

    except sqlite3.IntegrityError:

        return False

    finally:

        connection.close()


# Find a registered user by email

def get_user_by_email(email):

    connection = get_connection()

    try:

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email.strip().lower(),)
        ).fetchone()

        return user

    finally:

        connection.close()


# Verify login credentials

def authenticate_user(email, password):

    user = get_user_by_email(email)

    if user and check_password_hash(
        user["password_hash"],
        password
    ):

        return {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        }

    return None


# Retrieve user profile

def get_user_by_id(user_id):

    connection = get_connection()

    try:

        user = connection.execute(
            """
            SELECT id, name, email, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        return user

    finally:

        connection.close()
