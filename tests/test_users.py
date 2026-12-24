import os
import tempfile
import unittest

from app import create_app
from users.db import get_db


class UsersTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test",
            "DATABASE": os.path.join(self.folder.name, "test.db"),
        })
        self.client = self.app.test_client()

    def post(self, url, **data):
        self.client.get("/login")
        with self.client.session_transaction() as session:
            data["csrf_token"] = session["csrf_token"]
        return self.client.post(url, data=data, follow_redirects=True)

    def register(self, name="Ana", email="ana@example.com", password="geslo1234"):
        return self.post("/register", name=name, email=email, password=password)

    def login(self, email="ana@example.com", password="geslo1234"):
        return self.post("/login", email=email, password=password)

    def test_registration_stores_hashed_password(self):
        self.assertEqual(self.register().status_code, 200)
        with self.app.app_context():
            user = get_db().execute("SELECT * FROM users").fetchone()
        self.assertEqual(user["email"], "ana@example.com")
        self.assertNotIn("geslo1234", user["password_hash"])

    def test_registration_rejects_duplicate_email(self):
        self.register()
        response = self.register(email="ANA@example.com")
        self.assertEqual(response.status_code, 400)
        self.assertIn("že obstaja", response.text)

    def test_registration_rejects_invalid_data(self):
        invalid = [{"name": " "}, {"email": "ana"}, {"password": "kratko"}]
        for data in invalid:
            with self.subTest(data=data):
                self.assertEqual(self.register(**data).status_code, 400)

    def test_login_and_logout(self):
        self.register()
        self.assertIn("Prijava je uspela.", self.login().text)
        self.assertEqual(self.client.get("/profile").status_code, 200)
        self.assertIn("Odjava je uspela.", self.post("/logout").text)
        self.assertEqual(self.client.get("/profile").status_code, 302)

    def test_login_rejects_wrong_credentials(self):
        self.register()
        self.assertEqual(self.login(password="napacno123").status_code, 401)
        self.assertEqual(self.login(email="ni@example.com").status_code, 401)

    def test_profile_update(self):
        self.register()
        self.login()
        response = self.post("/profile", name="Ana Novak", email="nova@example.com")
        self.assertIn("Ana Novak", response.text)
        self.assertIn("nova@example.com", response.text)

    def test_profile_rejects_email_of_another_user(self):
        self.register()
        self.register(name="Bor", email="bor@example.com")
        self.login()
        response = self.post("/profile", name="Ana", email="bor@example.com")
        self.assertEqual(response.status_code, 400)

    def test_password_change(self):
        self.register()
        self.login()
        url = "/profile/password"
        wrong = self.post(url, current_password="napacno", new_password="novogeslo1")
        self.assertEqual(wrong.status_code, 400)
        self.post(url, current_password="geslo1234", new_password="novogeslo1")
        self.post("/logout")
        self.assertEqual(self.login().status_code, 401)
        self.assertEqual(self.login(password="novogeslo1").status_code, 200)

    def test_form_without_csrf_token_is_rejected(self):
        response = self.client.post("/login", data={"email": "a", "password": "b"})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()