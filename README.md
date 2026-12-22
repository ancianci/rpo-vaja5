# PlanTogether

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
- pripravo okolja in kodo (`actions/checkout@v4`),
- testni korak (placeholder, dokler ni kode),
- preverjanje gradnje Docker slike (če `Dockerfile` obstaja).