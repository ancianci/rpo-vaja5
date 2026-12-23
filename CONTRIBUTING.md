# Sodelovanje pri projektu PlanTogether

## 1. Strategija dela z vejami (branching strategy)

Uporabljamo pristop GitHub Flow: ena stabilna veja (`main`) in kratkotrajne delovne veje.

- Veja `main` mora vedno delovati. Nihče ne izvaja sprememb (commitov) neposredno vanjo; spremembe se vključijo prek zahtevka za združitev (Pull Request).
- Vsako novo vejo ustvarite na podlagi posodobljene veje `main`.
- Ena veja je namenjena eni nalogi. Po združitvi (merge) jo izbrišite.
- Imena novih vej: `tip/kratek-opis` (z malimi črkami in vezaji). 
Tipi: `feature`, `fix`, `docs`, `ci`, `chore`. 
Primer: `feature/expense-split`

Obstoječe veje obdržijo svoja imena, dokler delo v njih ni združeno z glavno vejo:

| Veja | Področje |
|---|---|
| uprUporabnikov | Upravljanje uporabnikov |
| uprDogodkov | Upravljanje dogodkov |
| udelezenciGlasovanje | Udeleženci in glasovanje |
| uprZadolzitev | Upravljanje zadolžitev |
| upravljanjeStroskov | Upravljanje stroškov |
| stroskiPoravnava | Poravnava stroškov |
| ploscaStatistika | Nadzorna plošča in statistika |
| vzpostavitevDockerOkolja | Nastavitev okolja Docker |
| ci-cd | Kontinuirana integracija in dostava (CI/CD) |
| ancianci-updated-readme | Posodobitev datoteke README |

Izjema: `zapisnik` je delovni dnevnik. Vsebuje eno datoteko DOCX, ostaja trajno odprt in se nikoli ne združi z vejo `main` niti se ne izbriše. Datoteko lahko ureja le ena oseba hkrati, saj Git ne more samodejno združiti sprememb v datotekah DOCX. (Predlagam, da se datoteka spremeni v .txt ali .md)

## 2. Pravila za potrjevanje sprememb (commite)

Format: `tip: kratek opis`

Tipi:
- `feat`: nova funkcionalnost
- `fix`: odprava napake
- `docs`: dokumentacija
- `style`: zgolj oblikovanje (formatiranje)
- `refactor`: preoblikovanje kode brez spreminjanja njenega delovanja
- `test`: testi
- `ci`: spremembe v cevovodu (pipeline)
- `chore`: vzdrževanje in nastavitve

Pravila:
- Pišite v slovenščini in v velelniku (npr. »dodat«, ne »dodal«).
- Prva vrstica naj bo krajša od 72 znakov in naj se ne konča s piko.
- En »commit« naj vsebuje eno logično spremembo.
- Nikoli ne vključujte gesel, ključev API ali datotek `.env`.

## 3. Postopek zahteve za prevzem (pull request)

1. Posodobite svojo vejo z glavno vejo in rešite morebitne konflikte.
2. Preverite, ali aplikacija deluje in ali so testi uspešni, kjer obstajajo.
3. Potisnite svojo vejo in odprite PR v glavno vejo.
4. Izpolnite predlogo PR in zahtevajte vsaj enega pregledovalca.
5. PR-ji naj bodo kratki, idealno pod 400 spremenjenimi vrsticami.
6. Na vse komentarje odgovorite tako, da v isto vejo pošljete nove zapise (commit).
7. Po odobritvi avtor združi z "Squash and merge" (združi in združi) z uporabo naslova v formatu commit in izbriše vejo.

## 4. Postopek pregleda kode

- Potrebna je vsaj ena odobritev nekoga drugega kot avtorja.
- Pregledovalci odgovorijo v 2 dneh.
- Pregledovalci preverijo:
 - Ali deluje, kar opisuje PR?
 - Ali je koda berljiva in dosledno poimenovana?
 - Ali so napake in neveljavni vnosi obravnavani?
 - Ali so denarni izračuni pravilni, vključno z zaokroževanjem?
 - Ali obstajajo kakšne skrivnosti ali nepovezane datoteke?
 - Ali je dokumentacija posodobljena?
- Komentirajte kodo, in pojasnite, zakaj.
- Rezultati: Odobritev, Komentiranje ali Zahteva za spremembe.
- Nove spremembe po odobritvi zahtevajo novo odobritev.
