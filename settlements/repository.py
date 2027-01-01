from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from db import get_db

from settlements.calculations import (
    calculate_balances,
    calculate_debts
)


# Pridobivanje udelezencev dogodka

def get_event_participants(event_id):

    db = get_db()

    event = db.execute(
        "SELECT id FROM events WHERE id = ?",
        (event_id,)
    ).fetchone()

    if event is None:
        raise ValueError("Dogodek ne obstaja.")

    rows = db.execute("""
        SELECT users.id, users.name
        FROM participants
        JOIN users ON participants.user_id = users.id
        WHERE participants.event_id = ?
        AND participants.status = 'accepted'
        ORDER BY users.id
    """, (event_id,)).fetchall()

    return [dict(row) for row in rows]

# Pretvorba denarnega zneska v cente

def amount_to_cents(amount):

    try:
        value = Decimal(str(amount))
    except (InvalidOperation, ValueError):
        raise ValueError("Neveljaven znesek.")

    if not value.is_finite() or value <= 0:
        raise ValueError("Neveljaven znesek.")

    cents = int(
        (value * 100).to_integral_value(
            rounding=ROUND_HALF_UP
        )
    )

    if cents <= 0:
        raise ValueError("Znesek mora biti vsaj en cent.")

    return cents

# Pridobivanje stroskov dogodka

def get_event_expenses(event_id):

    db = get_db()

    participants = get_event_participants(event_id)

    participant_ids = {
        participant["id"] for participant in participants
    }

    rows = db.execute("""
        SELECT id, payer, amount
        FROM expenses
        WHERE event_id = ?
        ORDER BY id
    """, (event_id,)).fetchall()

    expenses = []

    for row in rows:

        users = db.execute("""
            SELECT id
            FROM users
            WHERE name = ?
        """, (row["payer"],)).fetchall()

        if len(users) != 1:
            raise ValueError(
                "Placnika ni mogoce enolicno identificirati."
            )

        payer_id = users[0]["id"]

        if payer_id not in participant_ids:
            raise ValueError(
                "Placnik ni potrjen udelezenec dogodka."
            )

        expenses.append({
            "id": row["id"],
            "payer_id": payer_id,
            "amount_cents": amount_to_cents(row["amount"])
        })

    return expenses

# Izracun financnega stanja dogodka

def calculate_event_summary(event_id):
    participants = get_event_participants(event_id)

    if not participants:
        raise ValueError("Dogodek nima potrjenih udelezencev.")

    expenses = get_event_expenses(event_id)

    participant_ids = [
        participant["id"]
        for participant in participants
    ]

    expense_inputs = [
        (expense["payer_id"], expense["amount_cents"])
        for expense in expenses
    ]

    balances = calculate_balances(
        participant_ids,
        expense_inputs
    )

    debts = calculate_debts(balances)

    return {
        "event_id": event_id,
        "participants": participants,
        "balances": balances,
        "debts": debts
    }