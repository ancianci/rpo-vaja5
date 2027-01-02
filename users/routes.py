import secrets
from functools import wraps

from flask import (
    Blueprint, abort, flash, g, redirect, render_template, request, session, url_for,
)

from . import repository

users_bp = Blueprint("users", __name__)


def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


@users_bp.app_context_processor
def template_globals():
    return {"csrf_token": csrf_token, "current_user": g.get("user")}

@users_bp.before_app_request
def load_user():
    user_id = session.get("user_id")
    g.user = repository.get_user(user_id) if user_id else None

@users_bp.before_request
def check_csrf():
    if request.method == "POST":
        expected = session.get("csrf_token", "")
        sent = request.form.get("csrf_token", "")
        if not expected or not secrets.compare_digest(expected.encode(), sent.encode()):
            abort(400, "Neveljaven obrazec. Osvežite stran in poskusite znova.")

def login_required(view):
    """Neprijavljenega uporabnika preusmeri na prijavo."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Za ogled te strani se prijavite.", "error")
            return redirect(url_for("users.login"))
        return view(*args, **kwargs)

    return wrapped

@users_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            repository.create_user(
                request.form.get("name", ""),
                request.form.get("email", ""),
                request.form.get("password", ""),
            )
        except ValueError as error:
            flash(str(error), "error")
            return render_template("users/register.html"), 400
        flash("Registracija je uspela. Zdaj se prijavite.", "success")
        return redirect(url_for("users.login"))
    return render_template("users/register.html")



@users_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = repository.authenticate(
            request.form.get("email", ""), request.form.get("password", "")
        )
        if user is None:
            flash("Napačna e-pošta ali geslo.", "error")
            return render_template("users/login.html"), 401
        session.clear()
        session["user_id"] = user["id"]
        flash("Prijava je uspela.", "success")
        return redirect(url_for("index"))
    return render_template("users/login.html")

@users_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Odjava je uspela.", "success")
    return redirect(url_for("index"))

@users_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        try:
            repository.update_profile(
                g.user["id"], request.form.get("name", ""), request.form.get("email", "")
            )
        except ValueError as error:
            flash(str(error), "error")
            return render_template("users/profile.html"), 400
        flash("Profil je posodobljen.", "success")
        return redirect(url_for("users.profile"))
    return render_template("users/profile.html")


@users_bp.route("/profile/password", methods=["POST"])
@login_required
def password():
    try:
        repository.change_password(
            g.user["id"],
            request.form.get("current_password", ""),
            request.form.get("new_password", ""),
        )
    except ValueError as error:
        flash(str(error), "error")
        return render_template("users/profile.html"), 400
    flash("Geslo je spremenjeno.", "success")
    return redirect(url_for("users.profile"))