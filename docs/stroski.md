# Upravljanje stroškov

## 1. Namen in funkcionalnosti
Dodajanje, urejanje, brisanje, določanje/spreminjanje plačnika (`payer_id`), kategorizacija (`hrana`, `pijača`, `prevoz`, `nastanitev`, `aktivnosti`, `ostalo`), filtriranje (`event_id`, `category`, `payer_id`, `q`) in izračun skupnih stroškov dogodka.

## 2. Struktura kode in podatkovna tabela
- `schema.sql`: tabela `expenses` z `event_id` (FK na `events(id)`) in `payer_id` (FK na `users(id)`).
- `expenses/repository.py`: validacija (tudi zaokrožen znesek `> 0`, obstoj dogodka, potrjen udeleženec `accepted`), preverjanje dostopa, CRUD, filtriranje in povzetki prek `db.py`.
- `expenses/routes.py`: Blueprint `expenses_bp` z `@login_required`, preverjanjem dostopa (403) in CSRF zaščito (`csrf_token` / `X-CSRF-Token`).
- `templates/expenses.html`: spletni vmesnik na osnovi `base.html` in `style.css`.
- `tests/test_expenses.py`: avtomatizirani testi z ločeno testno bazo.

## 3. Končne točke
- HTML: `GET/POST /expenses`, `POST /expenses/<id>/edit`, `POST /expenses/<id>/payer`, `POST /expenses/<id>/delete`.
- REST API: `GET/POST /api/expenses`, `GET/PUT/PATCH/DELETE /api/expenses/<id>`, `PATCH /api/expenses/<id>/payer`, `GET /api/events/<event_id>/expenses/summary`.

## 4. Uporaba in testi
Zaženite `python3 app.py` (ali `docker compose up --build`), se prijavite in odprite http://localhost:5000/expenses.
Testi preverjajo prijavo, dostop (403), CSRF (400), obstoj dogodka, potrjenega plačnika, zaokroževanje (`0.001` -> 400), CRUD, filtriranje, povzetek in HTML vmesnik:
```bash
python3 -m unittest discover -s tests -v
```
