# Upravljanje uporabnikov

## Namen in funkcionalnosti

Modul `users/` omogoča:

- registracijo, prijavo in odjavo,
- urejanje imena in e-pošte,
- spremembo gesla,
- zaščito strani, ki zahtevajo prijavo.

## Struktura kode

| Datoteka | Namen |
| --- | --- |
| `users/routes.py` | Poti, seja, zaščita CSRF in `login_required` |
| `users/repository.py` | Branje in spreminjanje uporabnikov v bazi |
| `users/validation.py` | Preverjanje vnesenih podatkov |
| `templates/users/` | Strani za registracijo, prijavo in profil |
| `tests/test_users.py` | Avtomatizirani testi |

## Podatkovna tabela

Modul uporablja tabelo `users` iz skupne datoteke `schema.sql`.

| Polje | Opis |
| --- | --- |
| `id` | Primarni ključ |
| `name` | Ime |
| `email` | E-pošta, enolična |
| `password_hash` | Zgoščena vrednost gesla |
| `created_at` | Čas registracije |

## Končne točke

Končne točke vračajo strani HTML in sprejemajo podatke iz obrazcev.

| Metoda | Pot | Opis |
| --- | --- | --- |
| GET, POST | `/register` | Registracija |
| GET, POST | `/login` | Prijava |
| POST | `/logout` | Odjava |
| GET, POST | `/profile` | Ogled in urejanje profila |
| POST | `/profile/password` | Sprememba gesla |

## Pravila in varnost

- Ime ima od 2 do 50 znakov, geslo od 8 do 128 znakov.
- E-pošta mora biti veljavna in enolična.
- Geslo je shranjeno samo kot zgoščena vrednost.
- Vsi obrazci modula so zaščiteni z žetonom CSRF.
- V produkciji je treba nastaviti `SECRET_KEY`.

## Navodila za uporabo

1. V meniju izberi **Registracija** in vnesi podatke.
2. Prijavi se z e-pošto in geslom.
3. S klikom na svoje ime odpri profil in ga uredi.
4. Odjavi se z gumbom **Odjava**.

### Uporaba v drugih modulih

```python
from flask import g
from users import login_required

@events_bp.route("/events")
@login_required
def events():
    user_id = g.user["id"]
```

V predlogah je prijavljeni uporabnik na voljo kot `current_user`.

## Testi

Devet testov preverja registracijo, prijavo, odjavo, urejanje profila,
spremembo gesla, neveljavne podatke in zaščito CSRF. Vsak test uporablja
svojo začasno bazo.

```bash
python -m unittest discover -s tests -v
```
