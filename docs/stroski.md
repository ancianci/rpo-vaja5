# Upravljanje stroškov (PlanTogether)

Modul za upravljanje stroškov omogoča celovite **CRUD operacije** nad stroški skupinskih dogodkov, določanje in spreminjanje plačnika, kategorizacijo in filtriranje stroškov ter izračun skupnih stroškov posameznega dogodka.

## Struktura datotek

| Datoteka | Namen |
| --- | --- |
| `app.py` | Vstopna točka Flask aplikacije (`create_app()`) z registracijo Blueprinta |
| `expenses/db.py` | Povezava na SQLite bazo (`instance/plantogether.db`) in inicializacija sheme |
| `expenses/repository.py` | Validacija podatkov, CRUD operacije, filtriranje in izračun povzetkov |
| `expenses/routes.py` | Flask Blueprint z REST API potmi in pogledom `/expenses` |
| `templates/expenses.html` | Spletni vmesnik (HTML/CSS/JS) za upravljanje stroškov |
| `tests/test_expenses.py` | Avtomatski testi (`unittest`) vseh funkcionalnosti |

## Podatkovni model (SQLite tabela `expenses`)

| Polje | Tip | Opis |
| --- | --- | --- |
| `id` | `INTEGER` | Primarni ključ (samodejno naraščajoč) |
| `event_id` | `TEXT` | Identifikator dogodka (obvezno, npr. `piknik-2026`) |
| `title` | `TEXT` | Naziv stroška (obvezno) |
| `amount` | `REAL` | Znesek v EUR, večji od `0` (zaokrožen na 2 decimalki) |
| `payer` | `TEXT` | Ime plačnika (obvezno) |
| `category` | `TEXT` | Kategorija (`hrana`, `pijača`, `prevoz`, `nastanitev`, `aktivnosti`, `ostalo`) |
| `description` | `TEXT` | Dodaten opis stroška (neobvezno) |
| `expense_date` | `TEXT` | Datum stroška v obliki `YYYY-MM-DD` (privzeto današnji datum) |
| `created_at` | `TEXT` | Čas ustvarjanja (UTC ISO 8601) |
| `updated_at` | `TEXT` | Čas zadnje spremembe (UTC ISO 8601) |

## REST API končne točke

| Metoda | Pot | Opis |
| --- | --- | --- |
| `GET` | `/expenses` (ali `/`) | Spletni vmesnik za upravljanje stroškov |
| `GET` | `/api/expenses/categories` | Seznam dovoljenih kategorij stroškov |
| `GET` | `/api/expenses/events` | Seznam dogodkov z zabeleženimi stroški |
| `GET` | `/api/expenses` | Seznam stroškov s podporo filtriranju (`event_id`, `category`, `payer`, `min_amount`, `max_amount`, `q`) |
| `POST` | `/api/expenses` | Dodajanje novega stroška |
| `GET` | `/api/expenses/<id>` | Pridobitev posameznega stroška |
| `PUT` | `/api/expenses/<id>` | Celotno urejanje stroška |
| `PATCH` | `/api/expenses/<id>` | Delno urejanje stroška |
| `PATCH` | `/api/expenses/<id>/payer` | Določanje ali sprememba plačnika |
| `DELETE` | `/api/expenses/<id>` | Brisanje stroška |
| `GET` | `/api/events/<event_id>/expenses/summary` | Izračun skupnih stroškov dogodka (skupaj, po kategorijah, po plačnikih) |
| `GET` | `/api/expenses/summary` | Skupni povzetek (ali povzetek za `?event_id=...`) |

### Primeri uporabe (`curl`)

**1. Dodajanje stroška:**

```bash
curl -X POST http://localhost:5000/api/expenses \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": "piknik-2026",
    "title": "Hrana za žar",
    "amount": 45.50,
    "payer": "Andrej",
    "category": "hrana",
    "description": "Meso in zelenjava"
  }'
```

**2. Urejanje stroška (delno ali celotno):**

```bash
curl -X PATCH http://localhost:5000/api/expenses/1 \
  -H "Content-Type: application/json" \
  -d '{"amount": 52.00, "title": "Hrana in oglje"}'
```

**3. Določanje / sprememba plačnika:**

```bash
curl -X PATCH http://localhost:5000/api/expenses/1/payer \
  -H "Content-Type: application/json" \
  -d '{"payer": "Ana"}'
```

**4. Filtriranje stroškov (po dogodku, kategoriji, plačniku, iskalnem nizu):**

```bash
curl "http://localhost:5000/api/expenses?event_id=piknik-2026&category=hrana&payer=Ana"
```

**5. Izračun skupnih stroškov dogodka:**

```bash
curl http://localhost:5000/api/events/piknik-2026/expenses/summary
```

Primer odgovora:

```json
{
  "by_category": {
    "hrana": 52.0,
    "prevoz": 24.7
  },
  "by_payer": {
    "Ana": 52.0,
    "Andrej": 24.7
  },
  "event_id": "piknik-2026",
  "expense_count": 2,
  "total_amount": 76.7
}
```

**6. Brisanje stroška:**

```bash
curl -X DELETE http://localhost:5000/api/expenses/1
```

## Lokalni zagon in testiranje

Zagon aplikacije:

```bash
python3 app.py
```

Aplikacija je nato dostopna na http://localhost:5000 (oz. http://localhost:5000/expenses).

Zagon avtomatskih testov:

```bash
python3 -m unittest discover -s tests -v
```
