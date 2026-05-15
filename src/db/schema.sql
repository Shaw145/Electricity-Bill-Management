-- ─────────────────────────────────────────────────────────────
-- Electricity Bill Management System — Database Schema
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    UNIQUE NOT NULL,
    password_hash TEXT    NOT NULL,
    role          TEXT    NOT NULL DEFAULT 'customer'   -- 'customer' | 'admin'
);

CREATE TABLE IF NOT EXISTS customers (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    consumer_id         TEXT    UNIQUE NOT NULL,        -- 13 digits
    bill_number         TEXT    NOT NULL,               -- 5 digits (account meter ref)
    title               TEXT,
    customer_name       TEXT    NOT NULL,
    email               TEXT    UNIQUE NOT NULL,
    mobile_country_code TEXT    DEFAULT '+91',
    mobile_number       TEXT    NOT NULL,
    user_id             TEXT    NOT NULL,
    status              TEXT    DEFAULT 'active',
    city                TEXT,
    address             TEXT,
    pincode             TEXT,                           -- 6-digit postal/PIN code
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(username)
);

CREATE TABLE IF NOT EXISTS bills (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_number     TEXT    UNIQUE NOT NULL,            -- 5-digit unique per bill
    consumer_id     TEXT    NOT NULL,
    bill_month      TEXT    NOT NULL,                  -- e.g. "January 2025"
    units_consumed  REAL    DEFAULT 0,
    due_amount      REAL    NOT NULL,
    payable_amount  REAL    NOT NULL,
    due_date        TEXT    NOT NULL,                  -- YYYY-MM-DD
    status          TEXT    DEFAULT 'unpaid',          -- 'unpaid' | 'paid'
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (consumer_id) REFERENCES customers(consumer_id)
);

CREATE TABLE IF NOT EXISTS payments (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id TEXT    UNIQUE NOT NULL,
    consumer_id    TEXT    NOT NULL,
    bill_number    TEXT    NOT NULL,
    payment_mode   TEXT    NOT NULL,                   -- 'Debit Card' | 'Credit Card' | 'UPI'
    card_last4     TEXT,
    upi_id         TEXT,                               -- used when payment_mode = 'UPI'
    pg_charge      REAL    DEFAULT 0,
    total_payable  REAL    NOT NULL,
    paid_at        DATETIME DEFAULT CURRENT_TIMESTAMP,
    receipt_path   TEXT,
    FOREIGN KEY (consumer_id) REFERENCES customers(consumer_id),
    FOREIGN KEY (bill_number) REFERENCES bills(bill_number)
);

CREATE TABLE IF NOT EXISTS complaints (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id        TEXT    UNIQUE NOT NULL,
    consumer_id         TEXT    NOT NULL,
    complaint_type      TEXT    NOT NULL,
    category            TEXT    NOT NULL,
    contact_person      TEXT,
    landmark            TEXT,
    problem_description TEXT,
    mobile_number       TEXT,
    address             TEXT,
    status              TEXT    DEFAULT 'Open',        -- Open|In Progress|Resolved|Closed
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (consumer_id) REFERENCES customers(consumer_id)
);
