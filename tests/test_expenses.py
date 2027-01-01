import os
import tempfile
import unittest

from app import create_app


class ExpensesApiTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.app = create_app({
            "TESTING": True,
            "DATABASE": self.db_path,
            "SECRET_KEY": "test-key",
        })
        self.client = self.app.test_client()

    def tearDown(self):
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def _create_sample(self, **overrides):
        payload = {
            "event_id": "piknik-2026",
            "title": "Hrana za žar",
            "amount": 42.50,
            "payer": "Andrej",
            "category": "hrana",
            "description": "Meso in zelenjava",
            "expense_date": "2026-06-15",
        }
        payload.update(overrides)
        return self.client.post("/api/expenses", json=payload)

    def test_health_and_ui_pages(self):
        res_health = self.client.get("/health")
        self.assertEqual(res_health.status_code, 200)
        self.assertEqual(res_health.get_json()["status"], "ok")

        for path in ("/", "/expenses"):
            res = self.client.get(path)
            self.assertEqual(res.status_code, 200)
            html = res.get_data(as_text=True)
            self.assertIn("PlanTogether", html)
            self.assertIn("/expenses", html)

    def test_create_and_get_expense(self):
        res = self._create_sample(amount="19.995")
        self.assertEqual(res.status_code, 201)
        created = res.get_json()
        self.assertIsInstance(created["id"], int)
        self.assertEqual(created["event_id"], "piknik-2026")
        self.assertEqual(created["title"], "Hrana za žar")
        self.assertEqual(created["amount"], 20.0)
        self.assertEqual(created["payer"], "Andrej")
        self.assertEqual(created["category"], "hrana")

        get_res = self.client.get(f"/api/expenses/{created['id']}")
        self.assertEqual(get_res.status_code, 200)
        self.assertEqual(get_res.get_json()["title"], "Hrana za žar")

    def test_create_defaults_and_validation(self):
        # Default category and expense_date
        res = self.client.post(
            "/api/expenses",
            json={
                "event_id": "izlet-1",
                "title": "Vstopnice",
                "amount": 15,
                "payer": "Ana",
            },
        )
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertEqual(data["category"], "ostalo")
        self.assertRegex(data["expense_date"], r"^\d{4}-\d{2}-\d{2}$")

        # Invalid amount (<= 0)
        bad_amount = self._create_sample(amount=0)
        self.assertEqual(bad_amount.status_code, 400)

        bad_negative = self._create_sample(amount=-10)
        self.assertEqual(bad_negative.status_code, 400)

        # Missing payer
        bad_payer = self._create_sample(payer="   ")
        self.assertEqual(bad_payer.status_code, 400)

        # Invalid category
        bad_cat = self._create_sample(category="neobstojeca")
        self.assertEqual(bad_cat.status_code, 400)

        # Invalid date
        bad_date = self._create_sample(expense_date="15.06.2026")
        self.assertEqual(bad_date.status_code, 400)

    def test_update_expense_put_and_patch(self):
        created = self._create_sample().get_json()
        expense_id = created["id"]

        # Full update via PUT
        put_res = self.client.put(
            f"/api/expenses/{expense_id}",
            json={
                "event_id": "piknik-2026",
                "title": "Hrana in oglje",
                "amount": 55.25,
                "payer": "Iva",
                "category": "hrana",
                "description": "Posodobljen znesek",
                "expense_date": "2026-06-16",
            },
        )
        self.assertEqual(put_res.status_code, 200)
        updated = put_res.get_json()
        self.assertEqual(updated["title"], "Hrana in oglje")
        self.assertEqual(updated["amount"], 55.25)
        self.assertEqual(updated["payer"], "Iva")

        # Partial update via PATCH
        patch_res = self.client.patch(
            f"/api/expenses/{expense_id}",
            json={"category": "ostalo", "amount": 60.0},
        )
        self.assertEqual(patch_res.status_code, 200)
        patched = patch_res.get_json()
        self.assertEqual(patched["category"], "ostalo")
        self.assertEqual(patched["amount"], 60.0)
        self.assertEqual(patched["title"], "Hrana in oglje")

        # Non-existent ID
        missing = self.client.patch("/api/expenses/9999", json={"title": "Test"})
        self.assertEqual(missing.status_code, 404)

    def test_assign_payer_endpoint(self):
        created = self._create_sample(payer="Andrej").get_json()
        expense_id = created["id"]

        res = self.client.patch(
            f"/api/expenses/{expense_id}/payer",
            json={"payer": "Ajda"},
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["payer"], "Ajda")

        bad = self.client.patch(
            f"/api/expenses/{expense_id}/payer",
            json={"payer": ""},
        )
        self.assertEqual(bad.status_code, 400)

        missing = self.client.patch(
            "/api/expenses/9999/payer",
            json={"payer": "Ana"},
        )
        self.assertEqual(missing.status_code, 404)

    def test_delete_expense(self):
        created = self._create_sample().get_json()
        expense_id = created["id"]

        del_res = self.client.delete(f"/api/expenses/{expense_id}")
        self.assertEqual(del_res.status_code, 200)
        self.assertTrue(del_res.get_json()["deleted"])

        self.assertEqual(self.client.get(f"/api/expenses/{expense_id}").status_code, 404)
        self.assertEqual(
            self.client.delete(f"/api/expenses/{expense_id}").status_code, 404
        )

    def test_categories_and_filtering(self):
        cat_res = self.client.get("/api/expenses/categories")
        self.assertEqual(cat_res.status_code, 200)
        self.assertIn("hrana", cat_res.get_json()["categories"])
        self.assertIn("prevoz", cat_res.get_json()["categories"])

        self._create_sample(
            event_id="piknik-2026",
            title="Pijača",
            amount=25.00,
            payer="Ana",
            category="pijača",
            description="Sokovi in voda",
        )
        self._create_sample(
            event_id="piknik-2026",
            title="Gorivo",
            amount=40.00,
            payer="Andrej",
            category="prevoz",
            description="Vožnja do jezera",
        )
        self._create_sample(
            event_id="smucanje-2026",
            title="Apartma",
            amount=180.00,
            payer="Iva",
            category="nastanitev",
            description="2 nočitvi",
        )

        # Filter by event
        res_ev = self.client.get("/api/expenses?event_id=piknik-2026")
        self.assertEqual(res_ev.status_code, 200)
        self.assertEqual(res_ev.get_json()["count"], 2)
        self.assertEqual(res_ev.get_json()["filtered_total"], 65.0)

        # Filter by category
        res_cat = self.client.get("/api/expenses?category=prevoz")
        self.assertEqual(res_cat.get_json()["count"], 1)
        self.assertEqual(res_cat.get_json()["expenses"][0]["title"], "Gorivo")

        # Filter by payer (case-insensitive)
        res_payer = self.client.get("/api/expenses?payer=ana")
        self.assertEqual(res_payer.get_json()["count"], 1)
        self.assertEqual(res_payer.get_json()["expenses"][0]["title"], "Pijača")

        # Filter by amount range and text query
        res_range = self.client.get("/api/expenses?min_amount=30&max_amount=100")
        self.assertEqual(res_range.get_json()["count"], 1)

        res_q = self.client.get("/api/expenses?q=jezera")
        self.assertEqual(res_q.get_json()["count"], 1)
        self.assertEqual(res_q.get_json()["expenses"][0]["title"], "Gorivo")

        # Combined filters
        res_combined = self.client.get(
            "/api/expenses?event_id=piknik-2026&category=pijača&payer=Ana"
        )
        self.assertEqual(res_combined.get_json()["count"], 1)

        # Invalid filter category
        self.assertEqual(
            self.client.get("/api/expenses?category=invalid").status_code, 400
        )

    def test_event_summary_calculations(self):
        # Test decimal precision (0.10 + 0.20 == 0.30, not 0.30000000000000004)
        self._create_sample(
            event_id="piknik-2026",
            title="Prigrizki",
            amount=10.10,
            payer="Andrej",
            category="hrana",
        )
        self._create_sample(
            event_id="piknik-2026",
            title="Kruh",
            amount=5.20,
            payer="Ana",
            category="hrana",
        )
        self._create_sample(
            event_id="piknik-2026",
            title="Gorivo",
            amount=24.70,
            payer="Andrej",
            category="prevoz",
        )
        # Another event that must not be included
        self._create_sample(
            event_id="drug-dogodek",
            title="Hotel",
            amount=100.00,
            payer="Iva",
            category="nastanitev",
        )

        res = self.client.get("/api/events/piknik-2026/expenses/summary")
        self.assertEqual(res.status_code, 200)
        summary = res.get_json()
        self.assertEqual(summary["event_id"], "piknik-2026")
        self.assertEqual(summary["expense_count"], 3)
        self.assertEqual(summary["total_amount"], 40.0)
        self.assertEqual(summary["by_category"], {"hrana": 15.3, "prevoz": 24.7})
        self.assertEqual(summary["by_payer"], {"Ana": 5.2, "Andrej": 34.8})

        # Empty event summary
        empty_res = self.client.get("/api/events/neobstojec/expenses/summary")
        self.assertEqual(empty_res.status_code, 200)
        self.assertEqual(empty_res.get_json()["total_amount"], 0.0)
        self.assertEqual(empty_res.get_json()["expense_count"], 0)

        # Overall summary & events list
        overall_res = self.client.get("/api/expenses/summary")
        self.assertEqual(overall_res.status_code, 200)
        overall = overall_res.get_json()
        self.assertEqual(overall["total_amount"], 140.0)
        self.assertEqual(overall["expense_count"], 4)
        self.assertEqual(overall["events"], ["drug-dogodek", "piknik-2026"])


if __name__ == "__main__":
    unittest.main()
