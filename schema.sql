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
-- UPRAVLJANJE GLASOVANJ (Iva)
-- ========================================

CREATE TABLE IF NOT EXISTS polls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id TEXT NOT NULL,
    question TEXT NOT NULL,
    creator_id INTEGER NOT NULL,
    is_closed INTEGER NOT NULL DEFAULT 0
        CHECK (is_closed IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (event_id) REFERENCES events(id),
    FOREIGN KEY (creator_id) REFERENCES users(id)
);


CREATE TABLE IF NOT EXISTS poll_options (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    poll_id INTEGER NOT NULL,
    option_text TEXT NOT NULL,

    FOREIGN KEY (poll_id) REFERENCES polls(id)
);


CREATE TABLE IF NOT EXISTS votes (
    poll_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    option_id INTEGER NOT NULL,
    voted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (poll_id, user_id),

    FOREIGN KEY (poll_id) REFERENCES polls(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (option_id) REFERENCES poll_options(id)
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

CREATE INDEX IF NOT EXISTS idx_polls_event_id
ON polls (event_id);

CREATE INDEX IF NOT EXISTS idx_poll_options_poll_id
ON poll_options (poll_id);

CREATE INDEX IF NOT EXISTS idx_votes_option_id
ON votes (option_id);