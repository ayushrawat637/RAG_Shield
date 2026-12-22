
import sqlite3
from getpass import getpass

from app.config import DATABASE_PATH
from app.services.security import hash_password, verify_password


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_tables():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tenants (
                tenant_id TEXT PRIMARY KEY,
                name TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                tenant_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK (
                    role IN ('admin', 'hr', 'employee')
                ),
                FOREIGN KEY (tenant_id)
                    REFERENCES tenants(tenant_id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                tenant_id TEXT,
                role TEXT,
                action TEXT NOT NULL,
                status TEXT NOT NULL,
                details TEXT,
                timestamp TEXT NOT NULL
            )
        """)

        connection.commit()
        print("Database tables created successfully!")

    finally:
        connection.close()


def create_tenant(tenant_id, name):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT OR IGNORE INTO tenants (tenant_id, name)
            VALUES (?, ?)
        """, (tenant_id, name))

        connection.commit()
        print(f"Tenant {tenant_id} is ready!")

    finally:
        connection.close()


def create_user(username, password, tenant_id, role):
    connection = get_connection()

    try:
        password_hash = hash_password(password)

        connection.execute("""
            INSERT INTO users
            (username, password_hash, tenant_id, role)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(username) DO NOTHING
        """, (username, password_hash, tenant_id, role))

        connection.commit()
        print(f"User {username} is ready!")

    finally:
        connection.close()


def get_user(username):
    connection = get_connection()

    try:
        user = connection.execute("""
            SELECT * FROM users
            WHERE username = ?
        """, (username,)).fetchone()

        return user

    finally:
        connection.close()


def authenticate_user(username, password):
    user = get_user(username)

    if user is None:
        return None

    if not verify_password(password, user["password_hash"]):
        return None

    return user


def update_password(username, new_password):
    if len(new_password) < 12:
        raise ValueError("Password must contain at least 12 characters.")

    connection = get_connection()

    try:
        password_hash = hash_password(new_password)

        cursor = connection.execute("""
            UPDATE users
            SET password_hash = ?
            WHERE username = ?
        """, (password_hash, username))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


if __name__ == "__main__":

    create_tables()

    create_tenant("company_1", "Company 1")
    create_tenant("company_2", "Company 2")

    demo_users = [
        ("admin1", "company_1", "admin"),
        ("hr1", "company_1", "hr"),
        ("employee1", "company_1", "employee"),
        ("admin2", "company_2", "admin"),
        ("hr2", "company_2", "hr"),
        ("employee2", "company_2", "employee"),
    ]

    for username, tenant_id, role in demo_users:

        if get_user(username) is not None:
            print(f"User {username} already exists.")
            continue

        while True:

            password = getpass(f"Enter password for {username}: ")

            if len(password) < 12:
                print("Password must contain at least 12 characters.")
                continue

            confirm_password = getpass("Confirm password: ")

            if password != confirm_password:
                print("Passwords do not match. Try again.")
                continue

            break

        create_user(username, password, tenant_id, role)

    print("Database initialization completed successfully!")
