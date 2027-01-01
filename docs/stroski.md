# Upravljanje stroškov (PlanTogether)

## 1. Namen in funkcionalnosti modula

Modul za upravljanje stroškov omogoča celovito beleženje in obdelavo skupinskih stroškov posameznega dogodka:

- dodajanje novih stroškov z validacijo vnosov,
- celotno (`PUT`) in delno (`PATCH`) urejanje obstoječih stroškov,
- brisanje stroškov,
- določanje in hitro spreminjanje plačnika stroška,
- kategorizacijo stroškov (`hrana`, `pijača`, `prevoz`, `nastanitev`, `aktivnosti`, `ostalo`) ter kombinirano filtriranje po dogodku, kategoriji, plačniku, razponu zneskov in iskalnem nizu,
- izračun skupnih stroškov dogodka (skupni znesek z natančnim decimalnim zaokroževanjem ter razčlenitev po kategorijah in plačnikih).

## 2. Struktura programske kode

Modul je vključen v skupno aplikacijsko infrastrukturo kot Flask Blueprint:

| Datoteka | Namen |
| --- | --- |
| `expenses/__init__.py` | Izvoz Blueprinta `expenses_bp` |
| `expenses/repository.py` | Validacija, CRUD operacije, filtriranje in izračun povzetkov prek skupnega `db.py` |
| `expenses/routes.py` | Flask Blueprint z REST API potmi in spletnim pogledom `/expenses` |
| `templates/expenses.html` | Spletni vmesnik, ki razširja skupno predlogo `base.html` in uporablja `static/style.css` |
| `app.py` | Registracija `expenses_bp` v skupni funkciji `create_app()` |
| `tests/test_expenses.py` | Avtomatizirani testi modula stroškov (`unittest`) |

## 3. Podatkovne tabele

Modul uporablja tabelo `expenses`, definirano v skupni datoteki `schema.sql` (skupna baza `instance/plantogether.db` prek `db.py`):

| Polje | Tip | Opis |
| --- | --- | --- |
| `id` | `INTEGER` | Primarni ključ (samodejno naraščajoč) |
| `event_id` | `TEXT` | Identifikator dogodka (obvezno, indeksirano) |
| `title` | `TEXT` | Naziv stroška (obvezno) |
| `amount` | `REAL` | Znesek v EUR, večji od `0` (zaokrožen na 2 decimalki) |
| `payer` | `TEXT` | Ime plačnika (obvezno, indeksirano) |
| `category` | `TEXT` | Kategorija stroška (privzeto `ostalo`, indeksirano) |
| `description` | `TEXT` | Dodaten opis stroška (neobvezno) |
| `expense_date` | `TEXT` | Datum stroška v obliki `YYYY-MM-DD` (privzeto današnji datum) |
| `created_at` | `TEXT` | Čas ustvarjanja (UTC ISO 8601) |
| `updated_at` | `TEXT` | Čas zadnje spremembe (UTC ISO 8601) |

## 4. REST API končne točke

| Metoda | Pot | Opis |
| --- | --- | --- |
| `GET` | `/expenses` | Spletni vmesnik za upravljanje stroškov |
| `GET` | `/api/expenses/categories` | Seznam dovoljenih kategorij stroškov |
| `GET` | `/api/expenses/events` | Seznam dogodkov z zabeleženimi stroški |
| `GET` | `/api/expenses` | Seznam stroškov s filtri (`event_id`, `category`, `payer`, `min_amount`, `max_amount`, `q`) |
| `POST` | `/api/expenses` | Dodajanje novega stroška |
| `GET` | `/api/expenses/<id>` | Pridobitev posameznega stroška |
| `PUT` | `/api/expenses/<id>` | Celotno urejanje stroška |
| `PATCH` | `/api/expenses/<id>` | Delno urejanje stroška |
| `PATCH` | `/api/expenses/<id>/payer` | Določanje ali sprememba plačnika |
| `DELETE` | `/api/expenses/<id>` | Brisanje stroška |
| `GET` | `/api/events/<event_id>/expenses/summary` | Izračun skupnih stroškov dogodka (skupaj, po kategorijah, po plačnikih) |
| `GET` | `/api/expenses/summary` | Skupni povzetek (ali povzetek za `?event_id=...`) |

### Primeri uporabe (`curl`)

Dodajanje stroška:

```bash
curl -X POST http://localhost:5000/api/expenses \
  -H "Content-Type: application/json" \
  -d '{"event_id":"piknik-2026","title":"Hrana za žar","amount":45.50,"payer":"Andrej","category":"hrana"}'
```

Sprememba plačnika:

```bash
curl -X PATCH http://localhost:5000/api/expenses/1/payer \
  -H "Content-Type: application/json" \
  -d '{"payer":"Ana"}'
```

Filtriranje stroškov:

```bash
curl "http://localhost:5000/api/expenses?event_id=piknik-2026&category=hrana&payer=Ana"
```

Izračun skupnih stroškov dogodka:

```bash
curl http://localhost:5000/api/events/piknik-2026/expenses/summary
```

## 5. Navodila za uporabo

- **Lokalno:** zaženite `python3 app.py` in odprite http://localhost:5000/expenses (ali kliknite **Stroški** v zgornji navigaciji).
- **V Dockerju:** zaženite `docker compose up --build -d` in odprite http://localhost:5000/expenses.

## 6. Opis avtomatiziranih testov

Testi modula so v `tests/test_expenses.py` (`ExpensesApiTestCase`) in uporabljajo začasno izolirano testno SQLite bazo (`tempfile`), zato ne vplivajo na razvojno bazo `instance/plantogether.db`.

Pokrita testna področja (8 testnih metod):

- `test_health_and_ui_pages`: preverja `/health`, domačo stran `/`, navigacijsko povezavo do `/expenses` in prikaz strani `/expenses`.
- `test_create_and_get_expense`: dodajanje stroška, zaokroževanje zneska na 2 decimalki in branje po ID.
- `test_create_defaults_and_validation`: privzete vrednosti ter validacija neveljavnih zneskov (`<= 0`), praznega plačnika, neveljavne kategorije in napačnega formata datuma.
- `test_update_expense_put_and_patch`: celotno (`PUT`) in delno (`PATCH`) urejanje ter odziv `404` za neobstoječ ID.
- `test_assign_payer_endpoint`: sprememba plačnika prek `PATCH /api/expenses/<id>/payer` in obravnava napak.
- `test_delete_expense`: brisanje stroška in potrditev, da po brisanju ni več dosegljiv (`404`).
- `test_categories_and_filtering`: pridobitev kategorij ter posamezno in kombinirano filtriranje po dogodku, kategoriji, plačniku, razponu zneskov in iskalnem nizu.
- `test_event_summary_calculations`: natančno decimalno seštevanje skupnih stroškov dogodka, razčlenitev po kategorijah in plačnikih, prazen dogodek ter skupni povzetek.

Zagon vseh testov aplikacije:

```bash
python3 -m unittest discover -s tests -v
```
