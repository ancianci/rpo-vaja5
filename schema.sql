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

CREATE INDEX IF NOT EXISTS idx_expenses_event_id
ON expenses (event_id);

CREATE INDEX IF NOT EXISTS idx_expenses_category
ON expenses (category);

CREATE INDEX IF NOT EXISTS idx_expenses_payer
ON expenses (payer);