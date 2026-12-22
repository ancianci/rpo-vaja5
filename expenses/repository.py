from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Optional

from .db import get_db

CATEGORIES = (
    "hrana",
    "pijača",
    "prevoz",
    "nastanitev",
    "aktivnosti",
    "ostalo",
)


class ValidationError(ValueError):
    """Raised when incoming expense data fails validation."""


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_amount(value: Any) -> float:
    if value is None or isinstance(value, bool):
        raise ValidationError("Polje 'amount' je obvezno in mora biti pozitivno število.")
    try:
        dec = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValidationError("Polje 'amount' mora biti veljavno število.")
    if not dec.is_finite() or dec <= 0:
        raise ValidationError("Polje 'amount' mora biti večje od 0.")
    return float(dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _parse_non_empty(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"Polje '{field}' je obvezno in ne sme biti prazno.")
    return value.strip()


def _parse_event_id(value: Any) -> str:
    if value is None or isinstance(value, bool):
        raise ValidationError("Polje 'event_id' je obvezno.")
    text = str(value).strip()
    if not text:
        raise ValidationError("Polje 'event_id' ne sme biti prazno.")
    return text


def _parse_category(value: Any) -> str:
    if value is None or (isinstance(value, str) and not value.strip()):
        return "ostalo"
    if not isinstance(value, str):
        raise ValidationError("Polje 'category' mora biti besedilo.")
    normalized = value.strip().lower()
    if normalized not in CATEGORIES:
        allowed = ", ".join(CATEGORIES)
        raise ValidationError(
            f"Neveljavna kategorija '{value}'. Dovoljene kategorije so: {allowed}."
        )
    return normalized


def _parse_date(value: Any) -> str:
    if value is None or (isinstance(value, str) and not value.strip()):
        return date.today().isoformat()
    if not isinstance(value, str):
        raise ValidationError("Polje 'expense_date' mora biti datum v obliki YYYY-MM-DD.")
    text = value.strip()
    try:
        date.fromisoformat(text)
    except ValueError:
        raise ValidationError("Polje 'expense_date' mora biti v obliki YYYY-MM-DD.")
    return text


def _row_to_dict(row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "event_id": row["event_id"],
        "title": row["title"],
        "amount": round(float(row["amount"]), 2),
        "payer": row["payer"],
        "category": row["category"],
        "description": row["description"],
        "expense_date": row["expense_date"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def create_expense(data: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValidationError("Telo zahteve mora biti JSON objekt.")

    event_id = _parse_event_id(data.get("event_id"))
    title = _parse_non_empty(data.get("title"), "title")
    amount = _parse_amount(data.get("amount"))
    payer = _parse_non_empty(data.get("payer"), "payer")
    category = _parse_category(data.get("category"))
    description = str(data.get("description") or "").strip()
    expense_date = _parse_date(data.get("expense_date"))
    now = _now_iso()

    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO expenses (
            event_id, title, amount, payer, category, description,
            expense_date, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event_id,
            title,
            amount,
            payer,
            category,
            description,
            expense_date,
            now,
            now,
        ),
    )
    db.commit()
    return get_expense(cursor.lastrowid)


def get_expense(expense_id: int) -> Optional[dict[str, Any]]:
    db = get_db()
    row = db.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    return _row_to_dict(row) if row else None


def list_expenses(
    *,
    event_id: Optional[str] = None,
    category: Optional[str] = None,
    payer: Optional[str] = None,
    min_amount: Optional[str] = None,
    max_amount: Optional[str] = None,
    query: Optional[str] = None,
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []

    if event_id is not None and event_id.strip():
        clauses.append("event_id = ?")
        params.append(event_id.strip())

    if category is not None and category.strip():
        normalized = _parse_category(category)
        clauses.append("category = ?")
        params.append(normalized)

    if payer is not None and payer.strip():
        clauses.append("LOWER(payer) = LOWER(?)")
        params.append(payer.strip())

    if min_amount is not None and str(min_amount).strip():
        try:
            min_val = float(Decimal(str(min_amount).strip()))
        except (InvalidOperation, ValueError):
            raise ValidationError("Parameter 'min_amount' mora biti število.")
        clauses.append("amount >= ?")
        params.append(min_val)

    if max_amount is not None and str(max_amount).strip():
        try:
            max_val = float(Decimal(str(max_amount).strip()))
        except (InvalidOperation, ValueError):
            raise ValidationError("Parameter 'max_amount' mora biti število.")
        clauses.append("amount <= ?")
        params.append(max_val)

    if query is not None and query.strip():
        like = f"%{query.strip()}%"
        clauses.append("(title LIKE ? OR description LIKE ?)")
        params.extend([like, like])

    sql = "SELECT * FROM expenses"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY expense_date DESC, id DESC"

    db = get_db()
    rows = db.execute(sql, params).fetchall()
    return [_row_to_dict(row) for row in rows]


def update_expense(
    expense_id: int, data: dict[str, Any], *, partial: bool = False
) -> Optional[dict[str, Any]]:
    if not isinstance(data, dict):
        raise ValidationError("Telo zahteve mora biti JSON objekt.")

    existing = get_expense(expense_id)
    if existing is None:
        return None

    if partial:
        event_id = (
            _parse_event_id(data["event_id"])
            if "event_id" in data
            else existing["event_id"]
        )
        title = (
            _parse_non_empty(data["title"], "title")
            if "title" in data
            else existing["title"]
        )
        amount = (
            _parse_amount(data["amount"])
            if "amount" in data
            else existing["amount"]
        )
        payer = (
            _parse_non_empty(data["payer"], "payer")
            if "payer" in data
            else existing["payer"]
        )
        category = (
            _parse_category(data["category"])
            if "category" in data
            else existing["category"]
        )
        description = (
            str(data["description"] or "").strip()
            if "description" in data
            else existing["description"]
        )
        expense_date = (
            _parse_date(data["expense_date"])
            if "expense_date" in data
            else existing["expense_date"]
        )
    else:
        event_id = _parse_event_id(data.get("event_id"))
        title = _parse_non_empty(data.get("title"), "title")
        amount = _parse_amount(data.get("amount"))
        payer = _parse_non_empty(data.get("payer"), "payer")
        category = _parse_category(data.get("category"))
        description = str(data.get("description") or "").strip()
        expense_date = _parse_date(data.get("expense_date", existing["expense_date"]))

    now = _now_iso()
    db = get_db()
    db.execute(
        """
        UPDATE expenses
        SET event_id = ?, title = ?, amount = ?, payer = ?, category = ?,
            description = ?, expense_date = ?, updated_at = ?
        WHERE id = ?
        """,
        (
            event_id,
            title,
            amount,
            payer,
            category,
            description,
            expense_date,
            now,
            expense_id,
        ),
    )
    db.commit()
    return get_expense(expense_id)


def assign_payer(expense_id: int, payer: Any) -> Optional[dict[str, Any]]:
    parsed_payer = _parse_non_empty(payer, "payer")
    return update_expense(expense_id, {"payer": parsed_payer}, partial=True)


def delete_expense(expense_id: int) -> bool:
    db = get_db()
    cursor = db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    db.commit()
    return cursor.rowcount > 0


def _summarize_items(
    expenses: list[dict[str, Any]], event_id: Optional[str]
) -> dict[str, Any]:
    total = Decimal("0.00")
    by_category: dict[str, Decimal] = {}
    by_payer: dict[str, Decimal] = {}

    for item in expenses:
        amt = Decimal(str(item["amount"])).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        total += amt
        cat = item["category"]
        by_category[cat] = by_category.get(cat, Decimal("0.00")) + amt
        payer = item["payer"]
        by_payer[payer] = by_payer.get(payer, Decimal("0.00")) + amt

    return {
        "event_id": event_id,
        "expense_count": len(expenses),
        "total_amount": float(total),
        "by_category": {k: float(v) for k, v in sorted(by_category.items())},
        "by_payer": {k: float(v) for k, v in sorted(by_payer.items())},
    }


def get_event_summary(event_id: str) -> dict[str, Any]:
    parsed_event_id = _parse_event_id(event_id)
    expenses = list_expenses(event_id=parsed_event_id)
    return _summarize_items(expenses, event_id=parsed_event_id)


def get_overall_summary() -> dict[str, Any]:
    expenses = list_expenses()
    summary = _summarize_items(expenses, event_id=None)
    summary["events"] = list_events()
    return summary


def list_events() -> list[str]:
    db = get_db()
    rows = db.execute(
        "SELECT DISTINCT event_id FROM expenses ORDER BY event_id ASC"
    ).fetchall()
    return [row["event_id"] for row in rows]
