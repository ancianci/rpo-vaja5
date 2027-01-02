import os, tempfile, unittest
from app import create_app
from db import get_db


class ExpensesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": os.path.join(self.tmp.name, "test.db")})
        self.client = self.app.test_client()
        with self.app.app_context():
            db = get_db()
            db.executemany("INSERT INTO users (id, name, email, password_hash) VALUES (?, ?, ?, ?)", [
                (1, "Andrej", "andrej@test.si", "h"), (2, "Ana", "ana@test.si", "h"), (3, "Iva", "iva@test.si", "h"),
            ])
            db.executemany("INSERT INTO events (id, title, event_date, creator_id) VALUES (?, ?, ?, ?)", [
                ("piknik", "Piknik", "2027-01-05", 1), ("izlet", "Izlet", "2027-01-06", 3),
            ])
            db.executemany("INSERT INTO participants (event_id, user_id, status) VALUES (?, ?, ?)", [
                ("piknik", 1, "accepted"), ("piknik", 2, "accepted"), ("piknik", 3, "pending"), ("izlet", 3, "accepted"),
            ])
            db.commit()

    def _login(self, uid=1):
        with self.client.session_transaction() as s:
            s["user_id"], s["csrf_token"] = uid, "tok-123"
        return {"X-CSRF-Token": "tok-123"}

    def _add(self, headers=None, **kw):
        data = {"event_id": "piknik", "title": "Hrana", "amount": 10.10, "payer_id": 1, "category": "hrana", "expense_date": "2027-01-05"}
        return self.client.post("/api/expenses", json=data | kw, headers=headers or {})

    def test_auth_access_and_csrf_protection(self):
        self.assertEqual(self.client.get("/expenses").status_code, 302)
        self.assertEqual(self.client.get("/api/expenses").status_code, 302)
        h = self._login(1)
        self.assertEqual(self._add().status_code, 400)  # manjka CSRF
        self.assertEqual(self.client.post("/expenses", data={"event_id": "piknik", "title": "X", "amount": "5", "payer_id": "1"}).status_code, 400)
        self.assertEqual(self._add(headers=h, event_id="izlet", payer_id=3).status_code, 403)
        self.assertEqual(self.client.get("/api/events/izlet/expenses/summary").status_code, 403)
        eid = self._add(headers=h).get_json()["id"]
        h3 = self._login(3)  # Iva je le 'pending' na pikniku -> nima dostopa
        self.assertEqual(self.client.get(f"/api/expenses/{eid}").status_code, 403)
        self.assertEqual(self.client.delete(f"/api/expenses/{eid}", headers=h3).status_code, 403)
        self.assertEqual(self.client.get("/api/expenses").get_json()["count"], 0)

    def test_crud_validation_event_and_rounding(self):
        h = self._login(1)
        for bad in ({"amount": 0}, {"amount": 0.001}, {"amount": 0.004}, {"category": "x"}, {"expense_date": "05.01.2027"}, {"event_id": "neobstaja"}, {"payer_id": 3}):
            self.assertEqual(self._add(headers=h, **bad).status_code, 400)
        self.assertEqual(self._add(headers=h, amount="0.005").get_json()["amount"], 0.01)
        created = self._add(headers=h, amount="19.995").get_json()
        self.assertEqual((created["amount"], created["payer_id"], created["payer_name"]), (20.0, 1, "Andrej"))
        eid = created["id"]
        upd = self.client.put(f"/api/expenses/{eid}", json={"event_id": "piknik", "title": "Žar", "amount": 25.5, "payer_id": 2, "category": "hrana"}, headers=h).get_json()
        self.assertEqual((upd["title"], upd["amount"], upd["payer_id"], upd["payer_name"]), ("Žar", 25.5, 2, "Ana"))
        self.assertEqual(self.client.delete(f"/api/expenses/{eid}", headers=h).status_code, 200)
        self.assertEqual(self.client.get(f"/api/expenses/{eid}").status_code, 404)

    def test_payer_filtering_summary_and_html_ui(self):
        h = self._login(1)
        e1 = self._add(headers=h, title="Prigrizki", amount=10.10, payer_id=1, category="hrana").get_json()
        self._add(headers=h, title="Gorivo", amount=5.20, payer_id=2, category="prevoz")
        self.assertEqual(self.client.patch(f"/api/expenses/{e1['id']}/payer", json={"payer_id": 2}, headers=h).get_json()["payer_id"], 2)
        self.assertEqual(self.client.patch(f"/api/expenses/{e1['id']}/payer", json={"payer_id": 3}, headers=h).status_code, 400)
        self.assertEqual(self.client.get("/api/expenses?event_id=piknik&category=prevoz&payer_id=2&q=Gor").get_json()["count"], 1)
        s = self.client.get("/api/events/piknik/expenses/summary").get_json()
        self.assertEqual((s["total_amount"], s["expense_count"], s["by_payer"], s["by_category"]), (15.3, 2, {"2": 15.3}, {"hrana": 10.1, "prevoz": 5.2}))
        res = self.client.post("/expenses", data={"csrf_token": "tok-123", "event_id": "piknik", "title": "Sok", "amount": "7.50", "payer_id": "1", "category": "pijača"}, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn("Sok", res.text)
        self.assertIn('name="csrf_token"', res.text)
