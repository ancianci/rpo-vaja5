from flask import Blueprint, render_template

participants_bp = Blueprint("participants", __name__)

@participants_bp.route("/participants")
def index():
    return render_template("participants.html")