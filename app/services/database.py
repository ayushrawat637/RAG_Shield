import sqlite3

from app.services.security import hash_password, verify_password

DATABASE_PATH = "data/ragshield.db"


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

if __name__ == "__main__":
    create_tables()

    create_tenant("company_1", "Company 1")
    create_tenant("company_2", "Company 2")

    create_user("admin1", "Admin@123", "company_1", "admin")
    create_user("hr1", "HR@123", "company_1", "hr")
    create_user("employee1", "Emp@123", "company_1", "employee")

    create_user("admin2", "Admin@456", "company_2", "admin")
    create_user("hr2", "HR@456", "company_2", "hr")
    create_user("employee2", "Emp@456", "company_2", "employee")
    user = get_user("admin1")

    print("Username:", user["username"])
    print("Tenant ID:", user["tenant_id"])
    print("Role:", user["role"])

    user = authenticate_user("admin1", "Admin@123")

    if user is not None:
        print("Authentication successful!")
        print("Tenant ID:", user["tenant_id"])
        print("Role:", user["role"])
    else:
        print("Invalid username or password!")

    user = authenticate_user("admin1", "WrongPassword")

    if user is None:
        print("Wrong password rejected!")
    else:
        print("Security test failed!")

    user = authenticate_user("unknown_user", "Admin@123")

    if user is None:
        print("Unknown user rejected!")
    else:
        print("Security test failed!")