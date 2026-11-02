import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "diet_planner.db"


def migrate_database():
    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("PRAGMA table_info(users)")
        columns = [
            column[1]
            for column in cursor.fetchall()
        ]

        if "phone_number" not in columns:
            cursor.execute(
                "ALTER TABLE users ADD COLUMN phone_number VARCHAR(20)"
            )

            print("Phone number column added successfully.")
        else:
            print("Phone number column already exists.")

        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            ix_users_phone_number
            ON users (phone_number)
        """)

        connection.commit()

        print("Database migration completed successfully.")
        print(f"Database: {DB_PATH}")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrate_database()