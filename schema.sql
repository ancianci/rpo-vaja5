-- Skupna podatkovna baza PlanTogether

-- ========================================
-- UPRAVLJANJE UPORABNIKOV (Nik)
-- ========================================

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- ========================================
-- UPRAVLJANJE STROSKOV (Andrej)
-- ========================================

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id TEXT NOT NULL,
    title TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount > 0),
    payer TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'ostalo',
    description TEXT NOT NULL DEFAULT '',
    expense_date TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- ========================================
-- UPRAVLJANJE DOGODKOV (Ana)
-- ========================================

CREATE TABLE IF NOT EXISTS events (
    id TEXT PRIMARY KEY NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL DEFAULT '',
    event_date TEXT NOT NULL,
    creator_id INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (creator_id) REFERENCES users(id)
);


-- ========================================
-- UPRAVLJANJE UDELEZENCEV (Iva)
-- ========================================

CREATE TABLE IF NOT EXISTS participants (
    event_id TEXT NOT NULL,
    user_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'accepted', 'declined')),
    joined_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (event_id, user_id),

    FOREIGN KEY (event_id) REFERENCES events(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- ========================================
-- INDEKSI ZA HITREJSE POIZVEDBE
-- ========================================

CREATE INDEX IF NOT EXISTS idx_expenses_event_id
ON expenses (event_id);

CREATE INDEX IF NOT EXISTS idx_expenses_category
ON expenses (category);

CREATE INDEX IF NOT EXISTS idx_expenses_payer
ON expenses (payer);

CREATE INDEX IF NOT EXISTS idx_participants_user_id
ON participants (user_id);