# Podatkovni model PlanTogether

ER diagram prikazuje začetno skupno podatkovno shemo
aplikacije in povezave med posameznimi tabelami.

```mermaid
erDiagram

    USERS {
        INTEGER id PK
        TEXT name
        TEXT email UK
        TEXT password_hash
        TEXT created_at
    }

    EVENTS {
        TEXT id PK
        TEXT title
        TEXT description
        TEXT location
        TEXT event_date
        INTEGER creator_id FK
    }

    PARTICIPANTS {
        TEXT event_id PK, FK
        INTEGER user_id PK, FK
        TEXT status
        TEXT joined_at
    }

    EXPENSES {
        INTEGER id PK
        TEXT event_id
        TEXT title
        REAL amount
        TEXT payer
        TEXT category
        TEXT expense_date
    }

    EXPENSE_SHARES {
        INTEGER expense_id PK, FK
        INTEGER user_id PK, FK
        INTEGER amount_cents
    }

    SETTLEMENTS {
        INTEGER id PK
        TEXT event_id FK
        INTEGER debtor_id FK
        INTEGER creditor_id FK
        INTEGER amount_cents
        TEXT paid_at
    }

    POLLS {
        INTEGER id PK
        TEXT event_id FK
        TEXT question
        INTEGER creator_id FK
        INTEGER is_closed
    }

    POLL_OPTIONS {
        INTEGER id PK
        INTEGER poll_id FK
        TEXT option_text
    }

    VOTES {
        INTEGER poll_id PK, FK
        INTEGER user_id PK, FK
        INTEGER option_id FK
    }

    TASKS {
        INTEGER id PK
        TEXT event_id FK
        TEXT title
        TEXT description
        INTEGER assigned_to FK
        INTEGER creator_id FK
        TEXT due_date
        TEXT status
    }

    USERS ||--o{ EVENTS : ustvari
    USERS ||--o{ PARTICIPANTS : sodeluje
    EVENTS ||--o{ PARTICIPANTS : vsebuje

    EXPENSES ||--o{ EXPENSE_SHARES : razdeli
    USERS ||--o{ EXPENSE_SHARES : pripada

    EVENTS ||--o{ SETTLEMENTS : vsebuje
    USERS ||--o{ SETTLEMENTS : dolznik
    USERS ||--o{ SETTLEMENTS : upnik

    EVENTS ||--o{ POLLS : vsebuje
    USERS ||--o{ POLLS : ustvari
    POLLS ||--o{ POLL_OPTIONS : vsebuje
    POLLS ||--o{ VOTES : prejme
    POLL_OPTIONS ||--o{ VOTES : izbrana
    USERS ||--o{ VOTES : odda

    EVENTS ||--o{ TASKS : vsebuje
    USERS ||--o{ TASKS : ustvari
    USERS o|--o{ TASKS : izvaja
```

## Opombe

- PK oznacuje primarni kljuc.
- FK oznacuje tuji kljuc.
- UK oznacuje enolicno vrednost.
- Diagram prikazuje glavne atribute tabel.
- Tabela expenses trenutno uporablja besedilni
  identifikator dogodka in ime placnika brez tujih kljucev.
  Povezavi z dogodki in uporabniki je treba se uskladiti.
- Podatkovni model je zacetni predlog za pregled
  in potrditev vseh clanov skupine.