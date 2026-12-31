# Avtomatizirani testi skupne podatkovne baze
import sqlite3
import unittest
from pathlib import Path


class TestSchema(unittest.TestCase):

    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)

        self.db.execute("PRAGMA foreign_keys = ON")

        schema = Path(__file__).resolve().parent.parent / "schema.sql"
        self.db.executescript(schema.read_text(encoding="utf-8-sig"))

        self.db.execute("""
            INSERT INTO users (id, name, email, password_hash)
            VALUES (1, 'Ajda', 'ajda@test.si', 'test_hash')
        """)

        self.db.execute("""
            INSERT INTO users (id, name, email, password_hash)
            VALUES (2, 'Ana', 'ana@test.si', 'test_hash')
        """)

        self.db.execute("""
            INSERT INTO events (id, title, event_date, creator_id)
            VALUES ('izlet', 'Izlet', '2027-01-05', 1)
        """)

    def test_tables_exist(self):
        expected = {
            "users", "events", "participants",
            "polls", "poll_options", "votes",
            "expenses", "expense_shares",
            "settlements", "tasks"
        }

        tables = {
            row[0] for row in self.db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

        self.assertTrue(expected.issubset(tables))

    def test_unique_email(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("""
                INSERT INTO users (name, email, password_hash)
                VALUES ('Test', 'ajda@test.si', 'test_hash')
            """)

    def test_invalid_foreign_key(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("""
                INSERT INTO participants (event_id, user_id)
                VALUES ('izlet', 999)
            """)

    def test_duplicate_participant(self):
        self.db.execute("""
            INSERT INTO participants (event_id, user_id)
            VALUES ('izlet', 1)
        """)

        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("""
                INSERT INTO participants (event_id, user_id)
                VALUES ('izlet', 1)
            """)

    def test_invalid_participant_status(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("""
                INSERT INTO participants (event_id, user_id, status)
                VALUES ('izlet', 1, 'invalid')
            """)

    def test_negative_settlement(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("""
                INSERT INTO settlements
                (event_id, debtor_id, creditor_id, amount_cents)
                VALUES ('izlet', 1, 2, -100)
            """)

    def test_self_settlement(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("""
                INSERT INTO settlements
                (event_id, debtor_id, creditor_id, amount_cents)
                VALUES ('izlet', 1, 1, 100)
            """)


if __name__ == "__main__":
    unittest.main()