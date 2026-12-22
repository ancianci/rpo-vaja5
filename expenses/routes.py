from decimal import Decimal, ROUND_HALF_UP
from flask import Blueprint, jsonify, render_template, request

from .repository import (
    CATEGORIES,
    ValidationError,
    assign_payer,
    create_expense,
    delete_expense,
    get_event_summary,
    get_expense,
    get_overall_summary,
    list_events,
    list_expenses,
    update_expense,
)

expenses_bp = Blueprint("expenses", __name__)


@expenses_bp.errorhandler(ValidationError)
def handle_validation_error(err: ValidationError):
    return jsonify({"error": str(err)}), 400


@expenses_bp.route("/expenses")
def expenses_page():
    return render_template("expenses.html", categories=CATEGORIES)


@expenses_bp.route("/api/expenses/categories", methods=["GET"])
def api_list_categories():
    return jsonify({"categories": list(CATEGORIES)}), 200


@expenses_bp.route("/api/expenses/events", methods=["GET"])
def api_list_events():
    return jsonify({"events": list_events()}), 200


@expenses_bp.route("/api/expenses", methods=["GET"])
def api_list_expenses():
    items = list_expenses(
        event_id=request.args.get("event_id"),
        category=request.args.get("category"),
        payer=request.args.get("payer"),
        min_amount=request.args.get("min_amount"),
        max_amount=request.args.get("max_amount"),
        query=request.args.get("q"),
    )
    filtered_total = sum(
        (
            Decimal(str(item["amount"])).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            for item in items
        ),
        Decimal("0.00"),
    )
    return (
        jsonify(
            {
                "expenses": items,
                "count": len(items),
                "filtered_total": float(filtered_total),
            }
        ),
        200,
    )


@expenses_bp.route("/api/expenses", methods=["POST"])
def api_create_expense():
    payload = request.get_json(silent=True)
    if payload is None:
        return jsonify({"error": "Manjka veljavno JSON telo zahteve."}), 400
    created = create_expense(payload)
    return jsonify(created), 201


@expenses_bp.route("/api/expenses/<int:expense_id>", methods=["GET"])
def api_get_expense(expense_id: int):
    expense = get_expense(expense_id)
    if expense is None:
        return jsonify({"error": f"Strošek z ID {expense_id} ne obstaja."}), 404
    return jsonify(expense), 200


@expenses_bp.route("/api/expenses/<int:expense_id>", methods=["PUT", "PATCH"])
def api_update_expense(expense_id: int):
    payload = request.get_json(silent=True)
    if payload is None:
        return jsonify({"error": "Manjka veljavno JSON telo zahteve."}), 400
    partial = request.method == "PATCH"
    updated = update_expense(expense_id, payload, partial=partial)
    if updated is None:
        return jsonify({"error": f"Strošek z ID {expense_id} ne obstaja."}), 404
    return jsonify(updated), 200


@expenses_bp.route("/api/expenses/<int:expense_id>/payer", methods=["PATCH"])
def api_assign_payer(expense_id: int):
    payload = request.get_json(silent=True)
    if payload is None or not isinstance(payload, dict):
        return jsonify({"error": "Manjka veljavno JSON telo s poljem 'payer'."}), 400
    updated = assign_payer(expense_id, payload.get("payer"))
    if updated is None:
        return jsonify({"error": f"Strošek z ID {expense_id} ne obstaja."}), 404
    return jsonify(updated), 200


@expenses_bp.route("/api/expenses/<int:expense_id>", methods=["DELETE"])
def api_delete_expense(expense_id: int):
    deleted = delete_expense(expense_id)
    if not deleted:
        return jsonify({"error": f"Strošek z ID {expense_id} ne obstaja."}), 404
    return jsonify({"deleted": True, "id": expense_id}), 200


@expenses_bp.route("/api/events/<event_id>/expenses/summary", methods=["GET"])
def api_event_summary(event_id: str):
    summary = get_event_summary(event_id)
    return jsonify(summary), 200


@expenses_bp.route("/api/expenses/summary", methods=["GET"])
def api_expenses_summary():
    event_id = request.args.get("event_id")
    if event_id and event_id.strip():
        return jsonify(get_event_summary(event_id)), 200
    return jsonify(get_overall_summary()), 200
