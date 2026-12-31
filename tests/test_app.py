# Avtomatizirani testi skupne Flask aplikacije

import unittest
import tempfile
from pathlib import Path

from app import create_app
from db import get_db


class TestApp(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.db_path = Path(self.temp_dir.name) / "test.db"

        self.app = create_app({
            "TESTING": True,
            "DATABASE": str(self.db_path),
            "SECRET_KEY": "test-key"
        })

        self.client = self.app.test_client()

    def test_index(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"PlanTogether", response.data)

    def test_health(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")
        self.assertEqual(response.json["app"], "PlanTogether")

    def test_database_created(self):
        self.assertTrue(self.db_path.exists())

    def test_foreign_keys_enabled(self):
        with self.app.app_context():
            db = get_db()
            result = db.execute("PRAGMA foreign_keys").fetchone()

            self.assertEqual(result[0], 1)


if __name__ == "__main__":
    unittest.main()