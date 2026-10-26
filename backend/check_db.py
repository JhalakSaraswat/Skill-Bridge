
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "skillbridge.db"
BACKUP_PATH = Path(__file__).resolve().parent / "skillbridge_backup_20261026.db"


def verify_database(path):
    print(f"\nChecking: {path.name}")

    if not path.exists():
        print("ERROR: File not found.")
        return False

    conn = sqlite3.connect(str(path))

    try:
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        print("Integrity:", integrity)

        tables = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

        print("Tables:", len(tables))

        for (table,) in tables:
            count = conn.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]
            print(f"  {table}: {count}")

        foreign_key_errors = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        print("Foreign-key violations:", len(foreign_key_errors))

        if foreign_key_errors:
            for error in foreign_key_errors[:10]:
                print("  ", error)

        return integrity == "ok" and not foreign_key_errors

    finally:
        conn.close()


original_ok = verify_database(DB_PATH)
backup_ok = verify_database(BACKUP_PATH)

print("\n--- RESULT ---")
print("Original database valid:", original_ok)
print("Backup database valid:", backup_ok)

if original_ok and backup_ok:
    print("Both databases passed these checks.")
else:
    print("Review the errors before proceeding.")
