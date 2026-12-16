from getpass import getpass
from werkzeug.security import generate_password_hash
from database import get_db, init_db

init_db()
conn = get_db()

for username, role in [("student", "user"), ("admin", "admin")]:
    password = getpass(f"Create password for {username}: ")

    if not 12 <= len(password) <= 128:
        conn.close()
        raise SystemExit("Password must be 12-128 characters.")

    password_hash = generate_password_hash(password)

    conn.execute(
        """
        INSERT INTO users (username, password_hash, role)
        VALUES (?, ?, ?)
        ON CONFLICT(username) DO NOTHING
    """,
        (username, password_hash, role)
    )

conn.commit()
conn.close()

print("Test accounts are ready.")
