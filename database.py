
import sqlite3


# Database Connection
def connect_db():
    connection = sqlite3.connect("queueless.db")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# 1. Users Table
def create_users_table():
    db = connect_db()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)

    db.commit()
    db.close()
    print("Users Table Created Successfully!")


# 2. Services Table
def create_services_table():
    db = connect_db()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS services (
            service_id INTEGER PRIMARY KEY AUTOINCREMENT,
            service_name TEXT UNIQUE NOT NULL,
            description TEXT
        )
    """)

    services = [
        ("Account Opening", "Open a new bank account"),
        ("Cash Deposit", "Deposit money into an account"),
        ("Cash Withdrawal", "Withdraw money from an account"),
        ("Loan Inquiry", "Get information about bank loans")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO services
        (service_name, description)
        VALUES (?, ?)
    """, services)

    db.commit()
    db.close()
    print("Services Table Created Successfully!")


# 3. Tokens Table
def create_tokens_table():
    db = connect_db()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tokens (
            token_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            service_id INTEGER NOT NULL,
            token_number TEXT UNIQUE NOT NULL,
            status TEXT DEFAULT 'Waiting',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (service_id) REFERENCES services(service_id)
        )
    """)

    db.commit()
    db.close()
    print("Tokens Table Created Successfully!")


# 4. Admins Table
def create_admins_table():
    db = connect_db()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    db.commit()
    db.close()
    print("Admins Table Created Successfully!")




# 5. Counters Table
def create_counters_table():

    db = connect_db()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS counters (
            counter_id INTEGER PRIMARY KEY AUTOINCREMENT,
            counter_name TEXT UNIQUE NOT NULL,
            status TEXT DEFAULT 'Active'
        )
    """)

    counters = [
        ("Counter 1", "Active"),
        ("Counter 2", "Active"),
        ("Counter 3", "Active"),
        ("Counter 4", "Active")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO counters
        (counter_name, status)
        VALUES (?, ?)
    """, counters)

    db.commit()
    db.close()

    print("Counters Table Created Successfully!")

    # Run All Database Functions
if __name__ == "__main__":
    create_users_table()
    create_services_table()
    create_tokens_table()
    create_admins_table()
    create_counters_table()