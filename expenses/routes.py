import secrets
from flask import Blueprint, abort, flash, g, jsonify, redirect, render_template, request, session, url_for
from users import login_required
from . import repository as repo

expenses_bp = Blueprint("expenses", __name__)

@expenses_bp.before_request
def check_csrf():
    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        expected = session.get("csrf_token", "")
        body = request.get_json(silent=True) if request.is_json else None
        sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token") or (body.get("csrf_token") if isinstance(body, dict) else "") or ""
        if not expected or not secrets.compare_digest(expected.encode(), str(sent).encode()):
            return (jsonify({"error": "Neveljaven CSRF žeton."}), 400) if request.path.startswith("/api/") else abort(400, "Neveljaven obrazec. Osvežite stran in poskusite znova.")

@expenses_bp.errorhandler(ValueError)
def handle_value_error(err):
    return jsonify({"error": str(err)}), 400

def _deny_if_no_access(event_id, api=False):
    if event_id and repo.event_exists(event_id) and not repo.user_can_access_event(g.user["id"], event_id):
        return (jsonify({"error": "Nimate dostopa do stroškov tega dogodka."}), 403) if api else abort(403)
    return None

def _authorized_expense(expense_id, api=False):
    item = repo.get_expense(expense_id)
    if not item: return None, ((jsonify({"error": "Strošek ne obstaja."}), 404) if api else None)
    denied = _deny_if_no_access(item["event_id"], api=api)
    return (None, denied) if denied else (item, None)

def _run_form(action, ok_msg):
    try:
        ok = action()
        flash(ok_msg if ok else "Strošek ne obstaja.", "success" if ok else "error")
    except ValueError as err:
        flash(str(err), "error")
    return redirect(url_for("expenses.expenses_page"))

@expenses_bp.route("/expenses", methods=["GET", "POST"])
@login_required
def expenses_page():
    uid = g.user["id"]
    if request.method == "POST":
        _deny_if_no_access(request.form.get("event_id", "").strip())
        return _run_form(lambda: repo.create_expense(request.form), "Strošek je bil dodan.")
    filters = {k: request.args.get(k, "") for k in ("event_id", "category", "payer_id", "q")}
    _deny_if_no_access(filters["event_id"].strip())
    try: items = repo.list_expenses(uid, **filters)
    except ValueError as err: flash(str(err), "error"); items = []
    edit_id = request.args.get("edit", type=int)
    return render_template(
        "expenses.html", expenses=items, categories=repo.CATEGORIES, filters=filters,
        events=repo.list_accessible_events(uid), participants=repo.list_event_participants(uid, filters["event_id"].strip()),
        summary=repo.get_event_summary(uid, filters["event_id"].strip()), edit_expense=_authorized_expense(edit_id)[0] if edit_id else None,
    )

@expenses_bp.route("/expenses/<int:expense_id>/<action>", methods=["POST"])
@login_required
def expense_form_action(expense_id, action):
    item, _ = _authorized_expense(expense_id)
    if not item: flash("Strošek ne obstaja.", "error"); return redirect(url_for("expenses.expenses_page"))
    if action == "edit":
        _deny_if_no_access(request.form.get("event_id", "").strip())
        return _run_form(lambda: repo.update_expense(expense_id, request.form), "Strošek posodobljen.")
    if action == "payer": return _run_form(lambda: repo.update_payer(expense_id, request.form.get("payer_id")), "Plačnik spremenjen.")
    if action == "delete": return _run_form(lambda: repo.delete_expense(expense_id), "Strošek izbrisan.")
    abort(404)

@expenses_bp.route("/api/expenses", methods=["GET", "POST"])
@login_required
def api_expenses():
    uid = g.user["id"]
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        return _deny_if_no_access(str(data.get("event_id") or "").strip(), api=True) or (jsonify(repo.create_expense(data)), 201)
    denied = _deny_if_no_access(request.args.get("event_id", "").strip(), api=True)
    if denied: return denied
    items = repo.list_expenses(uid, **{k: request.args.get(k, "") for k in ("event_id", "category", "payer_id", "q")})
    return jsonify({"expenses": items, "count": len(items)}), 200

@expenses_bp.route("/api/expenses/<int:expense_id>", methods=["GET", "PUT", "PATCH", "DELETE"])
@login_required
def api_expense_detail(expense_id):
    item, err = _authorized_expense(expense_id, api=True)
    if err: return err
    if request.method == "GET": return jsonify(item), 200
    if request.method == "DELETE":
        repo.delete_expense(expense_id)
        return jsonify({"deleted": True, "id": expense_id}), 200
    data = request.get_json(silent=True) or {}
    if "event_id" in data:
        denied = _deny_if_no_access(str(data.get("event_id") or "").strip(), api=True)
        if denied: return denied
    return jsonify(repo.update_expense(expense_id, data, partial=(request.method == "PATCH"))), 200

@expenses_bp.route("/api/expenses/<int:expense_id>/payer", methods=["PATCH"])
@login_required
def api_expense_payer(expense_id):
    _, err = _authorized_expense(expense_id, api=True)
    return err or (jsonify(repo.update_payer(expense_id, (request.get_json(silent=True) or {}).get("payer_id"))), 200)

@expenses_bp.route("/api/events/<event_id>/expenses/summary", methods=["GET"])
@login_required
def api_event_summary(event_id):
    if not repo.event_exists(event_id): return jsonify({"error": "Izbrani dogodek ne obstaja."}), 404
    return _deny_if_no_access(event_id, api=True) or (jsonify(repo.get_event_summary(g.user["id"], event_id)), 200)
