# PlanTogether

Spletna aplikacija za organizacijo skupinskih dogodkov in deljenje stroškov.

## Docker okolje

Projekt uporablja Docker za zagotavljanje enotnega razvojnega okolja za vse člane skupine (Python 3.12 + Flask).

### Struktura datotek

| Datoteka | Namen |
| --- | --- |
| `app.py` | Glavna Flask aplikacija |
| `db.py` | Povezava in inicializacija skupne podatkovne baze |
| `schema.sql` | Skupna podatkovna shema |
| `templates/` | Skupne HTML predloge |
| `static/` | Skupno oblikovanje aplikacije |
| `tests/` | Avtomatizirani testi |
| `docs/` | Tehnična dokumentacija |
| `requirements.txt` | Seznam Python odvisnosti projekta |
| `Dockerfile` | Navodila za gradnjo Docker slike |
| `.dockerignore` | Datoteke in mape, izključene pri gradnji slike |
| `docker-compose.yml` | Konfiguracija za hiter zagon storitev v razvojnem okolju |

### Predpogoji

- Nameščen [Docker](https://docs.docker.com/get-docker/) in Docker Compose (vključen v Docker Desktop oziroma paket `docker-compose-plugin` na Linuxu).

### Zagon z Docker Compose (priporočeno)

Prvi zagon oziroma zagon po spremembi `requirements.txt` ali `Dockerfile`:

```bash
docker compose up --build
```

Zagon v ozadju:

```bash
docker compose up -d
```

Ogled dnevnikov (logs):

```bash
docker compose logs -f
```

Ustavitev in odstranitev vsebnika:

```bash
docker compose down
```

### Ročna gradnja in zagon (Docker CLI)

Gradnja slike:

```bash
docker build -t plantogether .
```

Zagon vsebnika:

```bash
docker run --rm -p 5000:5000 plantogether
```

### Preverjanje delovanja

Ko vsebnik teče, odprite v brskalniku ali preverite s `curl`:

- Osnovna stran: http://localhost:5000
- Preverjanje stanja (healthcheck): http://localhost:5000/health

Pričakovan odgovor na `/health`:

```json
{"app":"PlanTogether","status":"ok"}
```

### Razvoj in dodajanje knjižnic

- Pri zagonu z `docker compose up` je lokalna mapa projekta priklopljena v vsebnik (`.:/app`) in vklopljen `FLASK_DEBUG=1`, zato se spremembe v Python kodi uveljavijo samodejno brez ponovne gradnje slike.
- Ob dodajanju novih knjižnic v `requirements.txt` sliko ponovno zgradite z ukazom `docker compose up --build`.
Je aplikacija za organizacijo skupnih dogodkov (izleti, potovanja, druzenja) in deljenje stroskov
lahko:
- ustvarjas dogodke
- dodajas udelezence
- razdeljujes zadolzitve
- belezis skupne stroske
ostale funkcionalnosti:
- prikaz medsebojnih dolgov
- izracun deleza stroskov posameznega udelezenca

# CI/CD

Projekt uporablja **GitHub Actions** (`.github/workflows/ci.yml`), ki se samodejno sproži ob vsakem `push` in `pull_request` na vejo `main`.
Workflow trenutno izvaja:
- pridobivanje kode (`actions/checkout@v4`),
- pripravo okolja Python 3.12 (`actions/setup-python@v5`),
- namestitev odvisnosti iz `requirements.txt`,
- izvajanje avtomatiziranih testov (`unittest`),
- preverjanje gradnje Docker slike (če `Dockerfile` obstaja).

## Skupna aplikacijska infrastruktura

- [Tehnična dokumentacija in navodila za integracijo](docs/infrastruktura.md)
- [Podatkovni model in ER diagram](docs/podatkovni-model.md)
- [Upravljanje stroškov](docs/stroski.md)

## Udeleženci in glasovanje

### Opis
Uporabniki se lahko pridružijo dogodku in skupaj izberejo termin, ki ustreza največ ljudem.

### Funkcionalnosti
- Dodajanje in odstranjevanje udeležencev
- Generiranje kode za pridružitev dogodku
- Potrjevanje udeležbe
- Predlaganje terminov dogodka
- Glasovanje za najprimernejši termin

## Upravljanje uporabnikov

Registracija, prijava, odjava in urejanje profila. Podrobnosti so v [docs/uporabniki.md](docs/uporabniki.md).
