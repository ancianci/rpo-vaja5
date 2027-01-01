from flask import Blueprint, render_template, request, redirect, url_for, flash
from db import get_db

participants_bp = Blueprint("participants", __name__)

@participants_bp.route("/participants")
def index():
    db = get_db()
    participants = db.execute(
        """
        SELECT users.name, events.title, participants.status
        FROM participants
        JOIN users ON users.id = participants.user_id
        JOIN events ON events.id = participants.event_id
        """
    ).fetchall()
    events = db.execute("SELECT id, title FROM events").fetchall()
    return render_template("participants.html", participants=participants, events=events)

@participants_bp.route("/participants", methods=["POST"])
def add():
    db = get_db()

    user = db.execute("SELECT id FROM users WHERE email = ?", (request.form["email"],),).fetchone()
    if user is None:
        flash("OBVESTILO: uporabnik s tem e-naslovom ne obstaja.")
        return redirect(url_for("participants.index"))

    existing = db.execute("SELECT 1 FROM participants WHERE event_id = ? AND user_id = ?", (request.form["event_id"], user["id"]),).fetchone()
    if existing is not None:
        flash("OBVESTILO: oseba je že dodana na ta dogodek.")
        return redirect(url_for("participants.index"))
    
    db.execute("INSERT INTO participants (event_id, user_id) VALUES (?, ?)", (request.form["event_id"], user["id"]),)
    db.commit()
    return redirect(url_for("participants.index"))