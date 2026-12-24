import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db


def create_user(name, email, password):
    email = email.strip().lower()
    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, generate_password_hash(password)),
        )
    except sqlite3.IntegrityError:
        raise ValueError("Uporabnik s tem e-poštnim naslovom že obstaja.")
    db.commit()
    return cursor.lastrowid

def get_user(user_id):
    return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def authenticate(email, password):
    """Vrne uporabnika, če se e-pošta in geslo ujemata, sicer None."""
    user = get_db().execute(
        "SELECT * FROM users WHERE email = ?", (email.strip().lower(),)
    ).fetchone()
    if user and check_password_hash(user["password_hash"], password):
        return user
    return None