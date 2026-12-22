# PlanTogether

Spletna aplikacija za organizacijo skupinskih dogodkov in deljenje stroškov.

## Upravljanje stroškov

Funkcionalnost za CRUD operacije nad stroški (dodajanje, urejanje, brisanje, določanje plačnika, kategorizacija/filtriranje in izračun skupnih stroškov dogodka) je implementirana v modulu `expenses/` s SQLite bazo, Flask REST API-jem in spletnim vmesnikom.

Podrobna dokumentacija API-ja, podatkovnega modela in primerov uporabe je na voljo v [docs/stroski.md](docs/stroski.md).

### Hiter zagon in testi

```bash
python3 app.py
```

Zagon avtomatskih testov:

```bash
python3 -m unittest discover -s tests -v
```
