from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from db import get_db

CATEGORIES = ("hrana", "pijača", "prevoz", "nastanitev", "aktivnosti", "ostalo")
_ACCESS_JOIN = "JOIN events ev ON ev.id = ex.event_id LEFT JOIN participants me ON me.event_id = ev.id AND me.user_id = ?"

def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def _parse_amount(val):
    if val is None or isinstance(val, bool):
        raise ValueError("Znesek mora biti pozitivno število.")
    try: dec = Decimal(str(val).strip())
    except (InvalidOperation, ValueError): raise ValueError("Znesek mora biti veljavno število.")
    if not dec.is_finite(): raise ValueError("Znesek mora biti veljavno število.")
    rounded = dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if rounded <= 0: raise ValueError("Znesek mora biti večji od 0 tudi po zaokroževanju na 2 decimalki.")
    return float(rounded)

def _parse_text(val, name):
    text = "" if isinstance(val, bool) else str(val or "").strip()
    if not text: raise ValueError(f"Polje '{name}' je obvezno.")
    return text

def _parse_payer_id(val):
    if val is None or isinstance(val, bool): raise ValueError("Polje 'payer_id' je obvezno.")
    try: pid = int(str(val).strip())
    except ValueError: raise ValueError("Polje 'payer_id' mora biti celo število.")
    if pid <= 0: raise ValueError("Polje 'payer_id' mora biti pozitivno število.")
    return pid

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

def event_exists(event_id):
    return get_db().execute("SELECT 1 FROM events WHERE id = ?", (event_id,)).fetchone() is not None

def is_accepted_participant(event_id, user_id):
    return get_db().execute("SELECT 1 FROM participants WHERE event_id = ? AND user_id = ? AND status = 'accepted'", (event_id, user_id)).fetchone() is not None

def user_can_access_event(user_id, event_id):
    return get_db().execute(
        "SELECT 1 FROM events e LEFT JOIN participants p ON p.event_id = e.id AND p.user_id = ? "
        "WHERE e.id = ? AND (e.creator_id = ? OR p.status = 'accepted')", (user_id, event_id, user_id),
    ).fetchone() is not None

def list_accessible_events(user_id):
    rows = get_db().execute(
        "SELECT DISTINCT e.id, e.title FROM events e LEFT JOIN participants p ON p.event_id = e.id AND p.user_id = ? "
        "WHERE e.creator_id = ? OR p.status = 'accepted' ORDER BY e.id ASC", (user_id, user_id),
    ).fetchall()
    return [dict(r) for r in rows]

def list_event_participants(user_id, event_id=""):
    sql = (
        "SELECT DISTINCT p.event_id, u.id AS user_id, u.name FROM participants p JOIN users u ON u.id = p.user_id "
        "JOIN events e ON e.id = p.event_id LEFT JOIN participants me ON me.event_id = e.id AND me.user_id = ? "
        "WHERE p.status = 'accepted' AND (e.creator_id = ? OR me.status = 'accepted')"
    )
    params = [user_id, user_id] + ([event_id] if event_id else [])
    return [dict(r) for r in get_db().execute(sql + (" AND p.event_id = ?" if event_id else "") + " ORDER BY u.name ASC", params).fetchall()]

def _to_dict(row):
    return dict(row) | {"amount": round(float(row["amount"]), 2)}

def _extract_fields(data, cur=None, partial=False):
    pick = lambda k, fn: cur[k] if cur and partial and k not in data else fn(data.get(k))
    event_id, payer_id = pick("event_id", lambda v: _parse_text(v, "event_id")), pick("payer_id", _parse_payer_id)
    if not event_exists(event_id): raise ValueError("Izbrani dogodek ne obstaja.")
    if not is_accepted_participant(event_id, payer_id): raise ValueError("Plačnik mora biti potrjen udeleženec tega dogodka.")
    desc = cur["description"] if cur and partial and "description" not in data else str(data.get("description") or "").strip()
    exp_date = cur["expense_date"] if cur and "expense_date" not in data else _parse_date(data.get("expense_date"))
    return (event_id, pick("title", lambda v: _parse_text(v, "title")), pick("amount", _parse_amount), payer_id, pick("category", _parse_category), desc, exp_date)

def create_expense(data):
    now, db = _now(), get_db()
    cur = db.execute(
        "INSERT INTO expenses (event_id, title, amount, payer_id, category, description, expense_date, created_at, updated_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (*_extract_fields(data), now, now),
    )
    db.commit()
    return get_expense(cur.lastrowid)

def get_expense(expense_id):
    row = get_db().execute("SELECT ex.*, u.name AS payer_name FROM expenses ex JOIN users u ON u.id = ex.payer_id WHERE ex.id = ?", (expense_id,)).fetchone()
    return _to_dict(row) if row else None

def list_expenses(user_id, event_id="", category="", payer_id="", q=""):
    clauses, params = ["(ev.creator_id = ? OR me.status = 'accepted')"], [user_id, user_id]
    if event_id and event_id.strip(): clauses.append("ex.event_id = ?"); params.append(event_id.strip())
    if category and category.strip(): clauses.append("ex.category = ?"); params.append(_parse_category(category))
    if payer_id is not None and str(payer_id).strip(): clauses.append("ex.payer_id = ?"); params.append(_parse_payer_id(payer_id))
    if q and q.strip(): like = f"%{q.strip()}%"; clauses.append("(ex.title LIKE ? OR ex.description LIKE ?)"); params.extend([like, like])
    sql = f"SELECT DISTINCT ex.*, u.name AS payer_name FROM expenses ex JOIN users u ON u.id = ex.payer_id {_ACCESS_JOIN} WHERE {' AND '.join(clauses)} ORDER BY ex.expense_date DESC, ex.id DESC"
    return [_to_dict(r) for r in get_db().execute(sql, params).fetchall()]

def update_expense(expense_id, data, partial=False):
    cur = get_expense(expense_id)
    if not cur: return None
    db = get_db()
    db.execute("UPDATE expenses SET event_id=?, title=?, amount=?, payer_id=?, category=?, description=?, expense_date=?, updated_at=? WHERE id=?", (*_extract_fields(data, cur, partial), _now(), expense_id))
    db.commit()
    return get_expense(expense_id)

def update_payer(expense_id, payer_id):
    return update_expense(expense_id, {"payer_id": _parse_payer_id(payer_id)}, partial=True)

def delete_expense(expense_id):
    db = get_db()
    cur = db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    db.commit()
    return cur.rowcount > 0

def get_event_summary(user_id, event_id=""):
    items = list_expenses(user_id, event_id=event_id)
    total, by_cat, by_payer, payer_names = Decimal("0.00"), {}, {}, {}
    for item in items:
        amt = Decimal(str(item["amount"])).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        total += amt
        by_cat[item["category"]] = by_cat.get(item["category"], Decimal("0.00")) + amt
        pid = str(item["payer_id"])
        by_payer[pid] = by_payer.get(pid, Decimal("0.00")) + amt
        payer_names[pid] = item["payer_name"]
    return {
        "event_id": event_id or None, "expense_count": len(items), "total_amount": float(total),
        "by_category": {k: float(v) for k, v in sorted(by_cat.items())},
        "by_payer": {k: float(v) for k, v in sorted(by_payer.items())}, "payer_names": payer_names,
    }
