# Skupna aplikacijska infrastruktura – PlanTogether

## 1. Namen

Skupna aplikacijska infrastruktura omogoca enoten in
vzporeden razvoj posameznih modulov aplikacije PlanTogether.

Vzpostavljena je skupna Flask aplikacija, podatkovna baza
SQLite, osnovne HTML predloge, CSS in avtomatizirano
testiranje.

## 2. Struktura projekta

| Datoteka | Namen |
|---|---|
| app.py | Glavna Flask aplikacija |
| db.py | Skupna povezava in inicializacija baze |
| schema.sql | Definicije tabel in povezav |
| templates/base.html | Skupna HTML predloga |
| templates/index.html | Zacetna stran aplikacije |
| static/style.css | Skupno oblikovanje |
| tests/test_schema.py | Testi podatkovne sheme |
| tests/test_app.py | Testi Flask aplikacije |
| Dockerfile | Gradnja Docker slike |
| docker-compose.yml | Zagon razvojnega okolja |
| .github/workflows/ci.yml | Avtomatizirano preverjanje |

## 3. Podatkovna baza

Aplikacija uporablja skupno SQLite podatkovno bazo
instance/plantogether.db.

Baza se samodejno inicializira ob zagonu aplikacije
na podlagi datoteke schema.sql.

Podatkovno shemo sestavlja deset tabel:

| Tabela | Namen | Odgovorna oseba |
|---|---|---|
| users | Uporabniki | Nik |
| events | Dogodki | Ana |
| participants | Udelezenci | Iva |
| polls | Glasovanja | Iva |
| poll_options | Moznosti glasovanja | Iva |
| votes | Glasovi | Iva |
| expenses | Stroski | Andrej |
| expense_shares | Delezi stroskov | Ajda |
| settlements | Poravnave | Ajda |
| tasks | Zadolzitve | Tarek |

Modul za statistiko uporablja podatke iz obstoječih tabel.

Predlagana shema je začetna osnova, ki jo morajo člani
pregledati in po potrebi dopolniti.

Uskladiti je treba se povezovanje stroskov z uporabniki
in dogodki, predvsem identifikator placnika.

Sprememba schema.sql sama po sebi ne migrira ze
obstoječih tabel. Spremembe strukture obstoječe baze
je treba obravnavati posebej.

## 4. Dostop do podatkovne baze

Vsi moduli uporabljajo skupno funkcijo get_db():

```python
from db import get_db

db = get_db()
```

Povezava se samodejno zapre po zakljucku zahteve.
Preverjanje tujih kljucev je omogoceno.

Datoteka lokalne baze je izkljucena iz Gita in
gradnje Docker slike.

## 5. Vkljucevanje modulov

Vsak modul uporablja Flask Blueprint.

Blueprint posameznega modula se registrira
v funkciji create_app() v app.py.

Primer za modul uporabnikov, ko bo vkljucen:

```python
from users import users_bp

app.register_blueprint(users_bp)
```

Clani morajo uskladiti svoje funkcije za inicializacijo
baze s skupno datoteko schema.sql in db.py.

Vsak clan ostaja odgovoren za poslovno logiko,
validacijo, API-je in teste svojega modula.

## 6. Uporabniski vmesnik

Vse strani uporabljajo skupno predlogo base.html.

Primer:

```html
{% extends "base.html" %}

{% block content %}
<h1>Naslov modula</h1>
{% endblock %}
```

Skupno oblikovanje je definirano v static/style.css.

Navigacijske povezave posameznih modulov se aktivirajo
ob registraciji njihovih Flask poti.

## 7. Zagon aplikacije

### Lokalni zagon

```bash
pip install -r requirements.txt
python app.py
```

### Zagon v Dockerju

```bash
docker compose up --build -d
```

Aplikacija je dostopna na:

http://localhost:5000

Preverjanje stanja aplikacije:

http://localhost:5000/health

Ustavitev Docker okolja:

```bash
docker compose down
```

Docker okolje je namenjeno lokalnemu razvoju,
ne produkcijski objavi.

## 8. Avtomatizirano testiranje

Lokalni zagon testov:

```bash
python -m unittest discover -s tests -v
```

Zagon testov v Dockerju:

```bash
docker compose exec -T web python -m unittest discover -s tests -v
```

Rezultati preverjanja:

- 7 uspesnih testov podatkovne sheme.
- 4 uspesni testi Flask aplikacije.
- Skupaj 11 uspesnih testov lokalno in v Dockerju.

Vsak član doda teste svojega modula v mapo tests.

## 9. CI/CD

GitHub Actions je nadgrajen z avtomatiziranim
izvajanjem testov.

Postopek vkljucuje:

1. Pripravo okolja Python 3.12.
2. Namestitev projektnih odvisnosti.
3. Izvajanje avtomatiziranih testov.
4. Gradnjo Docker slike.

Izvajanje na GitHubu bo preverjeno ob odprtju
Pull Requesta.

## 10. Nadaljnji razvoj

Vsak clan po zdruzitvi skupne infrastrukture
posodobi svojo razvojno vejo z vejo main.

Posamezni moduli se nato postopoma vkljucujejo
v skupno aplikacijo prek Pull Requestov.