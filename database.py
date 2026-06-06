import sqlite3
from datetime import datetime

DB_NAME = "vendorbridge.db"


def get_conn():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            email       TEXT    NOT NULL UNIQUE,
            password    TEXT    NOT NULL,
            role        TEXT    NOT NULL CHECK(role IN ('admin','procurement_officer','manager','vendor')),
            created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS vendors (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT,
            email         TEXT,
            phone         TEXT,
            company_name  TEXT    NOT NULL,
            category      TEXT,
            gst_number    TEXT,
            address       TEXT,
            status        TEXT    NOT NULL DEFAULT 'pending'
                              CHECK(status IN ('pending','active','inactive','rejected')),
            reject_reason TEXT,
            user_id       INTEGER NOT NULL REFERENCES users(id),
            created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS rfqs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT    NOT NULL,
            description TEXT,
            quantity    INTEGER,
            deadline    TEXT,
            status      TEXT    NOT NULL DEFAULT 'open'
                            CHECK(status IN ('open','closed','cancelled')),
            created_by  INTEGER NOT NULL REFERENCES users(id),
            created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS rfq_vendors (
            rfq_id    INTEGER NOT NULL REFERENCES rfqs(id),
            vendor_id INTEGER NOT NULL REFERENCES vendors(id),
            PRIMARY KEY (rfq_id, vendor_id)
        );

        CREATE TABLE IF NOT EXISTS quotations (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            rfq_id        INTEGER NOT NULL REFERENCES rfqs(id),
            vendor_id     INTEGER NOT NULL REFERENCES vendors(id),
            unit_price    REAL,
            total_price   REAL,
            delivery_days INTEGER,
            notes         TEXT,
            status        TEXT    NOT NULL DEFAULT 'submitted'
                              CHECK(status IN ('submitted','under_review','approved','rejected','po_generated')),
            submitted_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS approvals (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            quotation_id  INTEGER NOT NULL REFERENCES quotations(id),
            approved_by   INTEGER NOT NULL REFERENCES users(id),
            status        TEXT    NOT NULL DEFAULT 'pending'
                              CHECK(status IN ('pending','approved','rejected')),
            remarks       TEXT,
            actioned_at   TEXT
        );

        CREATE TABLE IF NOT EXISTS purchase_orders (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            po_number     TEXT    NOT NULL UNIQUE,
            quotation_id  INTEGER NOT NULL REFERENCES quotations(id),
            vendor_id     INTEGER NOT NULL REFERENCES vendors(id),
            total_amount  REAL,
            tax_amount    REAL,
            grand_total   REAL,
            status        TEXT    NOT NULL DEFAULT 'issued'
                              CHECK(status IN ('issued','invoiced','acknowledged','in_transit','completed','cancelled')),
            created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS invoices (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT    NOT NULL UNIQUE,
            po_id          INTEGER NOT NULL REFERENCES purchase_orders(id),
            amount         REAL,
            tax            REAL,
            total          REAL,
            status         TEXT    NOT NULL DEFAULT 'unpaid'
                               CHECK(status IN ('unpaid','sent','paid','rejected')),
            created_at     TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS activity_logs (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER REFERENCES users(id),
            action     TEXT    NOT NULL,
            module     TEXT    NOT NULL,
            details    TEXT,
            created_at TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS po_tracking (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            po_id      INTEGER NOT NULL REFERENCES purchase_orders(id),
            status     TEXT    NOT NULL,
            updated_by INTEGER REFERENCES users(id),
            note       TEXT,
            created_at TEXT    NOT NULL DEFAULT (datetime('now'))
        );
    """)

    conn.commit()
    conn.close()


def log_activity(user_id: int, action: str, module: str = "", details: str = ""):
    conn = get_conn()
    try:
        conn.execute(
            """
            INSERT INTO activity_logs (user_id, action, module, details, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, action, module, details, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()
    finally:
        conn.close()