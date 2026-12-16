import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "instance" / "securenotes.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = get_db()

    conn.executescript("""
                       CREATE TABLE IF NOT EXISTS users(
                           id INTEGER PRIMARY KEY,
                           username TEXT UNIQUE NOT NULL,
                           password_hash TEXT NOT NULL,
                           role TEXT NOT NULL CHECK(role IN('user', 'admin'))
                       );

                       CREATE TABLE IF NOT EXISTS notes(
                           id INTEGER PRIMARY KEY,
                           user_id INTEGER NOT NULL,
                           content BLOB NOT NULL,
                           FOREIGN KEY(user_id) REFERENCES users(id)
                       );
                       """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database created successfully.")
