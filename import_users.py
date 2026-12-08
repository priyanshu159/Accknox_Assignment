"""Import users (name, email) from a CSV file into SQLite."""
import csv
import sqlite3
import sys


def import_users(csv_path, db_path="users.db"):
    conn = sqlite3.connect(db_path)
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE)""")
    added = skipped = 0
    # utf-8-sig handles the hidden BOM that Excel adds
    with open(csv_path, newline="", encoding="utf-8-sig") as f, conn:
        reader = csv.DictReader(f)
        if not {"name", "email"} <= set(reader.fieldnames or []):
            raise ValueError("CSV needs 'name' and 'email' columns")
        for row in reader:
            name = (row["name"] or "").strip()
            email = (row["email"] or "").strip().lower()
            if not name or "@" not in email:
                skipped += 1
                continue
            cur = conn.execute(
                "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", (name, email))
            added += cur.rowcount
            skipped += 1 - cur.rowcount
    conn.close()
    return added, skipped


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python import_users.py users.csv")
    try:
        added, skipped = import_users(sys.argv[1])
    except (OSError, ValueError, sqlite3.Error) as err:
        sys.exit(f"Import failed: {err}")
    print(f"Added {added}, skipped {skipped}")
