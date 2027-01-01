from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from . import repository as repo

expenses_bp = Blueprint("expenses", __name__)

def _json_or_404(item):
    return (jsonify(item), 200) if item else (jsonify({"error": "Strošek ne obstaja."}), 404)

def _run_form(action, ok_msg):
    try:
        ok = action()
        flash(ok_msg if ok else "Strošek ne obstaja.", "success" if ok else "error")
    except ValueError as err:
        flash(str(err), "error")
    return redirect(url_for("expenses.expenses_page"))

@expenses_bp.errorhandler(ValueError)
def handle_value_error(err):
    return jsonify({"error": str(err)}), 400

@expenses_bp.route("/expenses", methods=["GET", "POST"])
def expenses_page():
    if request.method == "POST":
        return _run_form(lambda: repo.create_expense(request.form), "Strošek je bil dodan.")
    filters = {k: request.args.get(k, "") for k in ("event_id", "category", "payer", "q")}
    try:
        items = repo.list_expenses(**filters)
    except ValueError as err:
        flash(str(err), "error"); items = []
    edit_id = request.args.get("edit", type=int)
    return render_template(
        "expenses.html", expenses=items, categories=repo.CATEGORIES, filters=filters,
        summary=repo.get_event_summary(filters["event_id"]),
        edit_expense=repo.get_expense(edit_id) if edit_id else None,
    )

@expenses_bp.route("/expenses/<int:expense_id>/edit", methods=["POST"])
def edit_expense_view(expense_id):
    return _run_form(lambda: repo.update_expense(expense_id, request.form), "Strošek posodobljen.")

@expenses_bp.route("/expenses/<int:expense_id>/payer", methods=["POST"])
def payer_expense_view(expense_id):
    return _run_form(lambda: repo.update_payer(expense_id, request.form.get("payer")), "Plačnik spremenjen.")

@expenses_bp.route("/expenses/<int:expense_id>/delete", methods=["POST"])
def delete_expense_view(expense_id):
    return _run_form(lambda: repo.delete_expense(expense_id), "Strošek izbrisan.")

@expenses_bp.route("/api/expenses", methods=["GET", "POST"])
def api_expenses():
    if request.method == "POST":
        return jsonify(repo.create_expense(request.get_json(silent=True) or {})), 201
    items = repo.list_expenses(**{k: request.args.get(k, "") for k in ("event_id", "category", "payer", "q")})
    return jsonify({"expenses": items, "count": len(items)}), 200

@expenses_bp.route("/api/expenses/<int:expense_id>", methods=["GET", "PUT", "PATCH", "DELETE"])
def api_expense_detail(expense_id):
    if request.method == "GET":
        return _json_or_404(repo.get_expense(expense_id))
    if request.method == "DELETE":
        return _json_or_404({"deleted": True, "id": expense_id} if repo.delete_expense(expense_id) else None)
    return _json_or_404(repo.update_expense(expense_id, request.get_json(silent=True) or {}, partial=(request.method == "PATCH")))

@expenses_bp.route("/api/expenses/<int:expense_id>/payer", methods=["PATCH"])
def api_expense_payer(expense_id):
    return _json_or_404(repo.update_payer(expense_id, (request.get_json(silent=True) or {}).get("payer")))

@expenses_bp.route("/api/events/<event_id>/expenses/summary", methods=["GET"])
def api_event_summary(event_id):
    return jsonify(repo.get_event_summary(event_id)), 200
