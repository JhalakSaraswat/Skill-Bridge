
import sqlite3

DATABASE_PATH = "skillbridge.db"

connection = sqlite3.connect(DATABASE_PATH)

try:
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(email_verifications)")
    columns = [row[1] for row in cursor.fetchall()]

    if not columns:
        print("ERROR: email_verifications table was not found.")
    elif "purpose" in columns:
        print("The purpose column already exists. No migration needed.")
    else:
        cursor.execute("""
            ALTER TABLE email_verifications
            ADD COLUMN purpose VARCHAR(30)
            NOT NULL DEFAULT 'registration'
        """)
        connection.commit()
        print("Migration successful. The purpose column was added.")

    cursor.execute("PRAGMA table_info(email_verifications)")
    print("Current columns:", [row[1] for row in cursor.fetchall()])

except sqlite3.Error as error:
    connection.rollback()
    print("Database migration failed:", error)

finally:
    connection.close()
