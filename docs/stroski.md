# Upravljanje stroškov

## 1. Namen in funkcionalnosti
Dodajanje, urejanje, brisanje, določanje/spreminjanje plačnika, kategorizacija (`hrana`, `pijača`, `prevoz`, `nastanitev`, `aktivnosti`, `ostalo`), filtriranje (`event_id`, `category`, `payer`, `q`) in izračun skupnih stroškov dogodka (po plačnikih in kategorijah).

## 2. Struktura kode in podatkovna tabela
- `expenses/repository.py`: validacija, CRUD, filtriranje in povzetki nad skupno tabelo `expenses` (`schema.sql`, `db.py`).
- `expenses/routes.py`: Blueprint `expenses_bp` (HTML + REST API), registriran v `app.py`.
- `templates/expenses.html`: spletni vmesnik na osnovi `base.html` in `style.css`.
- `tests/test_expenses.py`: avtomatizirani testi z ločeno testno bazo.

## 3. Končne točke
- HTML: `GET/POST /expenses`, `POST /expenses/<id>/edit`, `POST /expenses/<id>/payer`, `POST /expenses/<id>/delete`.
- REST API: `GET/POST /api/expenses`, `GET/PUT/PATCH/DELETE /api/expenses/<id>`, `PATCH /api/expenses/<id>/payer`, `GET /api/events/<event_id>/expenses/summary`.

## 4. Uporaba in testi
Zaženite `python3 app.py` (ali `docker compose up --build`) in odprite http://localhost:5000/expenses.
Testi preverjajo CRUD, validacije, spremembo plačnika, filtriranje, natančne decimalne izračune povzetka in HTML vmesnik:
```bash
python3 -m unittest discover -s tests -v
```
