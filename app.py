from werkzeug.exceptions import HTTPException
from cryptography.fernet import Fernet
import os
from contextlib import closing
from flask import Flask, render_template, request, redirect, url_for, session
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash
from database import get_db, DB_PATH

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ["SECURENOTES_SECRET_KEY"]
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["MAX_CONTENT_LENGTH"] = 16384

CSRFProtect(app)
cipher = Fernet((DB_PATH.parent / "notes.key").read_bytes())


@app.route("/", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if 1 <= len(username) <= 50 and 12 <= len(password) <= 128:
            with closing(get_db()) as conn:
                user = conn.execute(
                    "SELECT * FROM users WHERE username = ?",
                    (username,)
                ).fetchone()

            if user and check_password_hash(user["password_hash"], password):
                session.clear()
                session["user_id"] = user["id"]
                return redirect(url_for("notes"))

        error = "Invalid username or password."

    return render_template("login.html", error=error)


@app.route("/notes", methods=["GET", "POST"])
def notes():
    if "user_id" not in session:
        return redirect(url_for("login"))

    error = None

    with closing(get_db()) as conn:
        if request.method == "POST":
            content = request.form.get("content", "").strip()

            if not 1 <= len(content) <= 1000:
                error = "Notes must contain 1-1000 characters."
            else:
                encrypted = cipher.encrypt(content.encode())

                conn.execute(
                    "INSERT INTO notes (user_id, content) VALUES (?, ?)",
                    (session["user_id"], encrypted)
                )

                conn.commit()
                return redirect(url_for("notes"))

        rows = conn.execute(
            "SELECT id, content FROM notes WHERE user_id = ?",
            (session["user_id"],)
        ).fetchall()

    private_notes = [
        {
            "id": row["id"],
            "content": cipher.decrypt(row["content"]).decode()
        }
        for row in rows
    ]

    return render_template(
        "notes.html", notes=private_notes, error=error
    )


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/admin")
def admin():
    if "user_id" not in session:
        return redirect(url_for("login"))

    with closing(get_db()) as conn:
        user = conn.execute(
            "SELECT role FROM users WHERE id = ?",
            (session["user_id"],)
        ).fetchone()

        if not user or user["role"] != "admin":
            return "Access denied.", 403

        users = conn.execute(
            "SELECT username, role FROM users"
        ).fetchall()

    return render_template("admin.html", users=users)


@app.route("/notes/<int:note_id>/delete", methods=["POST"])
def delete_note(note_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if not 1 <= note_id <= 2**63 - 1:
        return "Invalid note ID.", 400

    with closing(get_db()) as conn:
        result = conn.execute(
            "DELETE FROM notes WHERE id = ? AND user_id = ?",
            (note_id, session["user_id"])
        )
        conn.commit()

        if result.rowcount == 0:
            return "Note not found.", 404

    return redirect(url_for("notes"))


@app.errorhandler(HTTPException)
def handle_error(error):
    response = error.get_response()
    response.set_data(
        render_template("error.html", code=error.code)
    )
    return response
