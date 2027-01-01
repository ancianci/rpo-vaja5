import os, tempfile, unittest
from app import create_app


class ExpensesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": os.path.join(self.tmp.name, "test.db")})
        self.client = self.app.test_client()

    def _add(self, **kw):
        data = {"event_id": "piknik", "title": "Hrana", "amount": 10.10, "payer": "Andrej", "category": "hrana", "expense_date": "2027-01-05"}
        return self.client.post("/api/expenses", json=data | kw)

    def test_crud_and_validation(self):
        self.assertEqual(self._add(amount=0).status_code, 400)
        self.assertEqual(self._add(category="napacna").status_code, 400)
        self.assertEqual(self._add(expense_date="05.01.2027").status_code, 400)
        created = self._add(amount="19.995").get_json()
        self.assertEqual(created["amount"], 20.0)
        eid = created["id"]
        self.assertEqual(self.client.get(f"/api/expenses/{eid}").status_code, 200)
        upd = self.client.put(f"/api/expenses/{eid}", json={"event_id": "piknik", "title": "Žar", "amount": 25.5, "payer": "Ana", "category": "hrana"}).get_json()
        self.assertEqual((upd["title"], upd["amount"], upd["payer"]), ("Žar", 25.5, "Ana"))
        self.assertEqual(self.client.delete(f"/api/expenses/{eid}").status_code, 200)
        self.assertEqual(self.client.get(f"/api/expenses/{eid}").status_code, 404)

    def test_payer_filtering_and_summary(self):
        e1 = self._add(title="Prigrizki", amount=10.10, payer="Andrej", category="hrana").get_json()
        self._add(title="Gorivo", amount=5.20, payer="Ana", category="prevoz")
        self._add(event_id="izlet", title="Hotel", amount=80.0, payer="Iva", category="nastanitev")
        self.assertEqual(self.client.patch(f"/api/expenses/{e1['id']}/payer", json={"payer": "Iva"}).get_json()["payer"], "Iva")
        self.assertEqual(self.client.get("/api/expenses?event_id=piknik&category=prevoz&payer=ana&q=Gor").get_json()["count"], 1)
        s = self.client.get("/api/events/piknik/expenses/summary").get_json()
        self.assertEqual((s["total_amount"], s["expense_count"]), (15.3, 2))
        self.assertEqual(s["by_payer"], {"Ana": 5.2, "Iva": 10.1})
        self.assertEqual(s["by_category"], {"hrana": 10.1, "prevoz": 5.2})

    def test_html_ui_flow(self):
        res = self.client.post("/expenses", data={"event_id": "piknik", "title": "Sok", "amount": "7.50", "payer": "Ana", "category": "pijača"}, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn("Sok", res.text)
        eid = self.client.get("/api/expenses").get_json()["expenses"][0]["id"]
        self.assertIn("Iva", self.client.post(f"/expenses/{eid}/payer", data={"payer": "Iva"}, follow_redirects=True).text)
        self.assertEqual(self.client.post(f"/expenses/{eid}/delete", follow_redirects=True).status_code, 200)
