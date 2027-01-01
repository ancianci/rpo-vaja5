from flask import Blueprint, render_template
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