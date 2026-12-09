import sqlite3
import random

DB_NAME = "lending.db"

FIRST_NAMES = [
    "Ali", "Ahmed", "Usman", "Hassan", "Zain", "Hamza", "Bilal", "Saad", "Umar", "Tariq",
    "Ayesha", "Fatima", "Zainab", "Sana", "Hira", "Noor", "Sara", "Kiran", "Amna", "Mahnoor"
]

LAST_NAMES = [
    "Khan", "Malik", "Raza", "Butt", "Chaudhry", "Sheikh", "Qureshi", "Siddiqui", "Javed", "Mirza"
]

BANKS = ["HBL", "UBL", "MCB", "Meezan Bank", "Allied Bank", "Bank Alfalah"]


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS borrowers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            fake_id_number TEXT UNIQUE NOT NULL,
            bank_name TEXT NOT NULL,
            account_number TEXT NOT NULL,
            loan_amount REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS repayments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            borrower_id INTEGER NOT NULL,
            amount_paid REAL NOT NULL,
            payment_date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (borrower_id) REFERENCES borrowers (id)
        )
    """)

    # Clear existing sample data so script can be re-run cleanly
    cursor.execute("DELETE FROM repayments")
    cursor.execute("DELETE FROM borrowers")
    cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('borrowers', 'repayments')")

    for i in range(1, 21):
        full_name = f"{FIRST_NAMES[i - 1]} {random.choice(LAST_NAMES)}"
        fake_id = f"FAKE-{random.randint(10000, 99999)}-{random.randint(1000000, 9999999)}-{i % 10}"
        bank_name = random.choice(BANKS)
        account_number = f"PK{random.randint(10, 99)}FAKE{random.randint(100000000000, 999999999999)}"
        loan_amount = round(random.uniform(10000, 150000), 2)

        cursor.execute(
            """
            INSERT INTO borrowers (full_name, fake_id_number, bank_name, account_number, loan_amount)
            VALUES (?, ?, ?, ?, ?)
            """,
            (full_name, fake_id, bank_name, account_number, loan_amount)
        )
        borrower_id = cursor.lastrowid

        # Generate 2 to 4 fake repayments per borrower
        num_repayments = random.randint(2, 4)
        for r in range(1, num_repayments + 1):
            amount_paid = round(loan_amount / 5, 2)
            payment_date = f"2026-{random.randint(1, 11):02d}-{random.randint(1, 28):02d}"
            status = random.choice(["Paid", "Paid", "Pending"])
            cursor.execute(
                """
                INSERT INTO repayments (borrower_id, amount_paid, payment_date, status)
                VALUES (?, ?, ?, ?)
                """,
                (borrower_id, amount_paid, payment_date, status)
            )

    conn.commit()
    conn.close()
    print("Database initialized with 20 generated fake borrowers and repayment records.")


if __name__ == "__main__":
    init_db()
