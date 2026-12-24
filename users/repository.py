import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db

from .validation import validate_email, validate_name, validate_password

def create_user(name, email, password):
    name = validate_name(name)
    email = validate_email(email)
    password = validate_password(password)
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

def update_profile(user_id, name, email):
    name = validate_name(name)
    email = validate_email(email)
    db = get_db()
    try:
        db.execute(
            "UPDATE users SET name = ?, email = ? WHERE id = ?", (name, email, user_id)
        )
    except sqlite3.IntegrityError:
        raise ValueError("Uporabnik s tem e-poštnim naslovom že obstaja.")
    db.commit()

def change_password(user_id, current_password, new_password):
    user = get_user(user_id)
    if not check_password_hash(user["password_hash"], current_password):
        raise ValueError("Trenutno geslo ni pravilno.")
    new_password = validate_password(new_password)
    db = get_db()
    db.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (generate_password_hash(new_password), user_id),
    )
    db.commit()