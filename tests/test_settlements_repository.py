# Avtomatizirani testi podatkovnega sloja poravnav

import unittest
import tempfile
import sqlite3
from pathlib import Path

from app import create_app
from db import get_db

from settlements.repository import (
    get_event_participants,
    get_event_expenses,
    amount_to_cents,
    calculate_event_summary
)


class TestSettlementsRepository(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.app = create_app({
            "TESTING": True,
            "DATABASE": str(
                Path(self.temp_dir.name) / "test.db"
            ),
            "SECRET_KEY": "test-key"
        })

        context = self.app.app_context()
        context.push()
        self.addCleanup(context.pop)

        self.db = get_db()

        self.db.executemany("""
            INSERT INTO users
            (id, name, email, password_hash)
            VALUES (?, ?, ?, ?)
        """, [
            (1, "Ajda", "ajda@test.si", "test_hash"),
            (2, "Ana", "ana@test.si", "test_hash"),
            (3, "Iva", "iva@test.si", "test_hash")
        ])

        self.db.execute("""
            INSERT INTO events
            (id, title, event_date, creator_id)
            VALUES ('izlet', 'Izlet', '2027-01-05', 1)
        """)

        self.db.executemany("""
            INSERT INTO participants
            (event_id, user_id, status)
            VALUES (?, ?, ?)
        """, [
            ("izlet", 1, "accepted"),
            ("izlet", 2, "accepted"),
            ("izlet", 3, "pending")
        ])

        self.db.commit()

    def add_expense(self, payer_id, amount):

        cursor = self.db.execute("""
            INSERT INTO expenses
            (event_id, title, amount, payer_id, expense_date,
             created_at, updated_at)
            VALUES ('izlet', 'Hrana', ?, ?, '2027-01-05',
                    CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        """, (amount, payer_id))

        self.db.commit()
        return cursor.lastrowid

    def test_get_participants(self):

        result = get_event_participants("izlet")

        self.assertEqual(result, [
            {"id": 1, "name": "Ajda"},
            {"id": 2, "name": "Ana"}
        ])

    def test_missing_event(self):

        with self.assertRaises(ValueError):
            get_event_participants("neobstojec")

    def test_amount_to_cents(self):

        self.assertEqual(amount_to_cents(12.35), 1235)
        self.assertEqual(amount_to_cents(10), 1000)
        self.assertEqual(amount_to_cents(1.005), 101)

    def test_invalid_amount(self):

        with self.assertRaises(ValueError):
            amount_to_cents(-10)

    def test_get_expenses(self):

        expense_id = self.add_expense(1, 12.35)

        result = get_event_expenses("izlet")

        self.assertEqual(result, [{
            "id": expense_id,
            "payer_id": 1,
            "amount_cents": 1235
        }])

    def test_no_expenses(self):

        self.assertEqual(get_event_expenses("izlet"), [])

    def test_unknown_payer(self):

        with self.assertRaises(sqlite3.IntegrityError):
            self.add_expense(999, 10)

    def test_duplicate_payer_names(self):

        self.db.execute("""
            INSERT INTO users (name, email, password_hash)
            VALUES ('Ajda', 'druga@test.si', 'test_hash')
        """)

        expense_id = self.add_expense(1, 10)

        result = get_event_expenses("izlet")

        self.assertEqual(result, [{
            "id": expense_id,
            "payer_id": 1,
            "amount_cents": 1000
        }])

    def test_pending_participant(self):

        self.add_expense(3, 10)

        with self.assertRaises(ValueError):
            get_event_expenses("izlet")


    def test_event_summary(self):
        self.add_expense(1, 60)
        self.add_expense(2, 20)

        result = calculate_event_summary("izlet")

        self.assertEqual(result["balances"][1]["balance_cents"], 2000)
        self.assertEqual(result["balances"][2]["balance_cents"], -2000)

        self.assertEqual(result["debts"], [
            {
                "debtor_id": 2,
                "creditor_id": 1,
                "amount_cents": 2000
            }
        ])

    def test_summary_no_expenses(self):
        result = calculate_event_summary("izlet")

        self.assertEqual(result["debts"], [])
        self.assertEqual(result["balances"][1]["balance_cents"], 0)
        self.assertEqual(result["balances"][2]["balance_cents"], 0)

    def test_summary_missing_event(self):
        with self.assertRaises(ValueError):
            calculate_event_summary("neobstojec")

    def test_summary_no_participants(self):
        self.db.execute(
            "DELETE FROM participants WHERE event_id = ?",
            ("izlet",)
        )
        self.db.commit()

        with self.assertRaises(ValueError):
            calculate_event_summary("izlet")


if __name__ == "__main__":
    unittest.main()