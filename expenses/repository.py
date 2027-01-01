from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from db import get_db

CATEGORIES = ("hrana", "pijača", "prevoz", "nastanitev", "aktivnosti", "ostalo")

def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def _parse_amount(val):
    if val is None or isinstance(val, bool):
        raise ValueError("Znesek mora biti pozitivno število.")
    try:
        dec = Decimal(str(val).strip())
    except (InvalidOperation, ValueError):
        raise ValueError("Znesek mora biti veljavno število.")
    if not dec.is_finite() or dec <= 0:
        raise ValueError("Znesek mora biti večji od 0.")
    return float(dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def _parse_text(val, name):
    text = "" if isinstance(val, bool) else str(val or "").strip()
    if not text: raise ValueError(f"Polje '{name}' je obvezno.")
    return text

def _parse_category(val):
    cat = str(val or "").strip().lower() or "ostalo"
    if cat not in CATEGORIES: raise ValueError(f"Neveljavna kategorija. Dovoljene: {', '.join(CATEGORIES)}.")
    return cat

def _parse_date(val):
    text = str(val or "").strip()
    if not text: return date.today().isoformat()
    try: date.fromisoformat(text)
    except ValueError: raise ValueError("Datum mora biti v obliki YYYY-MM-DD.")
    return text

def _to_dict(row):
    return dict(row) | {"amount": round(float(row["amount"]), 2)}

def _extract_fields(data, cur=None, partial=False):
    pick = lambda k, fn: cur[k] if cur and partial and k not in data else fn(data.get(k))
    desc = cur["description"] if cur and partial and "description" not in data else str(data.get("description") or "").strip()
    exp_date = cur["expense_date"] if cur and "expense_date" not in data else _parse_date(data.get("expense_date"))
    return (
        pick("event_id", lambda v: _parse_text(v, "event_id")), pick("title", lambda v: _parse_text(v, "title")),
        pick("amount", _parse_amount), pick("payer", lambda v: _parse_text(v, "payer")),
        pick("category", _parse_category), desc, exp_date,
    )

def create_expense(data):
    now, db = _now(), get_db()
    cur = db.execute(
        "INSERT INTO expenses (event_id, title, amount, payer, category, description, expense_date, created_at, updated_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (*_extract_fields(data), now, now),
    )
    db.commit()
    return get_expense(cur.lastrowid)

def get_expense(expense_id):
    row = get_db().execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    return _to_dict(row) if row else None

def list_expenses(event_id="", category="", payer="", q=""):
    clauses, params = [], []
    if event_id and event_id.strip(): clauses.append("event_id = ?"); params.append(event_id.strip())
    if category and category.strip(): clauses.append("category = ?"); params.append(_parse_category(category))
    if payer and payer.strip(): clauses.append("LOWER(payer) = LOWER(?)"); params.append(payer.strip())
    if q and q.strip():
        like = f"%{q.strip()}%"
        clauses.append("(title LIKE ? OR description LIKE ?)"); params.extend([like, like])
    sql = "SELECT * FROM expenses" + (" WHERE " + " AND ".join(clauses) if clauses else "")
    return [_to_dict(r) for r in get_db().execute(sql + " ORDER BY expense_date DESC, id DESC", params).fetchall()]

def update_expense(expense_id, data, partial=False):
    cur = get_expense(expense_id)
    if not cur: return None
    db = get_db()
    db.execute(
        "UPDATE expenses SET event_id=?, title=?, amount=?, payer=?, category=?, description=?, expense_date=?, updated_at=? WHERE id=?",
        (*_extract_fields(data, cur, partial), _now(), expense_id),
    )
    db.commit()
    return get_expense(expense_id)

def update_payer(expense_id, payer):
    return update_expense(expense_id, {"payer": _parse_text(payer, "payer")}, partial=True)

def delete_expense(expense_id):
    db = get_db()
    cur = db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    db.commit()
    return cur.rowcount > 0

def get_event_summary(event_id=""):
    items = list_expenses(event_id=event_id) if event_id else list_expenses()
    total, by_cat, by_payer = Decimal("0.00"), {}, {}
    for item in items:
        amt = Decimal(str(item["amount"])).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        total += amt
        by_cat[item["category"]] = by_cat.get(item["category"], Decimal("0.00")) + amt
        by_payer[item["payer"]] = by_payer.get(item["payer"], Decimal("0.00")) + amt
    return {
        "event_id": event_id or None, "expense_count": len(items), "total_amount": float(total),
        "by_category": {k: float(v) for k, v in sorted(by_cat.items())},
        "by_payer": {k: float(v) for k, v in sorted(by_payer.items())},
    }
