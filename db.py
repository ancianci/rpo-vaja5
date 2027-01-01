import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    """Vzpostavi povezavo s skupno podatkovno bazo."""

    if "db" not in g:
        db_path = current_app.config["DATABASE"]

        Path(db_path).parent.mkdir(
            parents=True, exist_ok=True
        )

        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def close_db(error=None):
    """Zapre povezavo s podatkovno bazo."""

    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_app(app):
    """Registrira zapiranje povezave v Flask aplikaciji."""

    app.teardown_appcontext(close_db)

def init_db(app):
    """Inicializira skupno podatkovno bazo."""

    with app.app_context():
        db = get_db()

        schema_path = Path(__file__).resolve().parent / "schema.sql"

        db.executescript(
            schema_path.read_text(encoding="utf-8-sig")
        )

        db.commit()