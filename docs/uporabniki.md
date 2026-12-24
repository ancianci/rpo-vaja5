# Upravljanje uporabnikov

Modul `users/` omogoča registracijo, prijavo, odjavo in urejanje profila.

| Metoda | Pot | Opis |
| --- | --- | --- |
| GET, POST | `/register` | Registracija |
| GET, POST | `/login` | Prijava |
| POST | `/logout` | Odjava |
| GET, POST | `/profile` | Ogled in urejanje imena ter e-pošte |
| POST | `/profile/password` | Sprememba gesla |

## Pravila

- Ime ima od 2 do 50 znakov, geslo od 8 do 128 znakov.
- E-pošta mora biti veljavna in enolična.
- Geslo je v bazi shranjeno samo kot hash.
- Vsi obrazci so zaščiteni s CSRF žetonom.

## Uporaba v drugih modulih

`from users import login_required` zaščiti pogled, ki zahteva prijavo.
Prijavljeni uporabnik je v Pythonu `g.user`, v predlogah pa `current_user`.

## Nastavitve

- `SECRET_KEY`: ključ za podpisovanje sej, v produkciji obvezen.
- `DATABASE_PATH`: pot do baze, privzeto `instance/plantogether.db`.

## Testi

`python -m unittest discover -s tests -t . -v`