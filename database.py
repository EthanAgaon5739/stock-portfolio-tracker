import sqlite3
from datetime import datetime

DB_NAME = "portfolio.db"

def get_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_db():
    """Create all tables if they don't already exist"""
    conn = get_connection()
    cursor = conn.cursor()

    # --- Stocks Table ---
    # Stores each unique stock the user is tracking
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stocks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker      TEXT NOT NULL UNIQUE,
            company     TEXT,
            added_on    TEXT DEFAULT (datetime('now'))
        )
    """)

    # --- Transactions Table ---
    # Records every buy or sell the user makes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker      TEXT NOT NULL,
            type        TEXT NOT NULL CHECK(type IN ('BUY', 'SELL')),
            shares      REAL NOT NULL,
            price       REAL NOT NULL,
            date        TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (ticker) REFERENCES stocks(ticker)
        )
    """)

    # --- Portfolio Table ---
    # Tracks current holdings (shares owned per stock)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS portfolio (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker          TEXT NOT NULL UNIQUE,
            shares_owned    REAL NOT NULL DEFAULT 0,
            avg_buy_price   REAL NOT NULL DEFAULT 0,
            FOREIGN KEY (ticker) REFERENCES stocks(ticker)
        )
    """)

    # --- Price History Table ---
    # Stores historical price snapshots for charting
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker      TEXT NOT NULL,
            price       REAL NOT NULL,
            recorded_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (ticker) REFERENCES stocks(ticker)
        )
    """)

    #--- Alerts Table ---
    # Stores user-defined price alerts for each stock
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker          TEXT NOT NULL,
            alert_type      TEXT NOT NULL CHECK(alert_type IN ('ABOVE', 'BELOW')),
            target_price    REAL NOT NULL,
            triggered       INTEGER DEFAULT 0,  -- 0 = active, 1 = triggered
            created_at      TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (ticker) REFERENCES stocks(ticker)
        )
    """)

    conn.commit()
    conn.close()
    print("Database initialized succesfully.")


# ─────────────────────────────────────────────
# STOCK FUNCTIONS
# ─────────────────────────────────────────────

def add_stock(ticker: str, company: str = ""):
    """Add a new stock to the stocks table."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT OR IGNORE INTO stocks(ticker, company) VALUES (?, ?)",
            (ticker.upper(),company)
        )
        conn.commit()
    finally:
        conn.close()


def get_all_stocks():
    """Return all stocks being tracked."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM stocks")
    rows = cursor.fetchall()
    conn.close()
    return rows


# ─────────────────────────────────────────────
#  TRANSACTION FUNCTIONS
# ─────────────────────────────────────────────

def add_transaction(ticker: str, transaction_type: str, shares: float, price: float):
    """Log a BUY or SELL transaction and update protfolio holdings."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO transactions (ticker, type, shares, price)
            VALUES (?, ?, ?, ?)
        """, (ticker.upper(), transaction_type.upper(), shares, price))

        cursor.execute("SELECT shares_owned, avg_buy_price FROM portfolio WHERE ticker = ?", (ticker.upper(),))
        row = cursor.fetchone()

        if transaction_type.upper() == "BUY":
            if row:
                new_shares = row["shares_owned"] + shares
                new_avg = ((row["avg_buy_price"] * row["shares_owned"]) + (price * shares)) / new_shares

                cursor.execute("""
                    UPDATE portfolio SET shares_owned = ?, avg_buy_price = ? WHERE ticker = ? """,(new_shares, new_avg, ticker.upper()))
            else:
                cursor.execute("""
                    INSERT INTO portfolio (ticker, shares_owned, avg_buy_price) VALUES (?, ?, ?)""", (ticker.upper(), shares, price))
        elif transaction_type.upper() == "SELL":
            if row:
                new_shares = row["shares_owned"] - shares
                if new_shares < 0:
                    raise ValueError(f"Cannot sell more shares than owned. You own {row['shares_owned']} shares.")
                cursor.execute("""UPDATE portfolio SET shares_owned = ? WHERE ticker = ?""", (new_shares, ticker.upper()))
        
        conn.commit()
    finally:
        conn.close()
        
def get_portfolio():
    """Return all current holdings."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM portfolio WHERE shares_owned > 0")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_transactions(ticker: str = None):
    """Return all transactions, optionally filtered by ticker."""
    conn = get_connection()
    cursor = conn.cursor()
    if ticker:
        cursor.execute("SELECT * FROM transactions WHERE ticker = ? ORDER BY date DESC", (ticker.upper(),))
    else:
        cursor.execute("SELECT * FROM transactions ORDER BY date DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


# ─────────────────────────────────────────────
#  PORTFOLIO FUNCTIONS
# ─────────────────────────────────────────────

def save_price(ticker: str, price: float):
    """Save a price snapshot for a stock."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""INSERT INTO price_history (ticker, price) VALUES (?, ?)""", (ticker.upper(), price))
    conn.commit()
    conn.close()

def get_price_history(ticker: str): 
    """Return full price history for a given stock."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""SELECT * FROM price_history WHERE tiker = ?, ORDER BY date ASC""", (ticker.upper(),))
    rows = cursor.fetchall()
    conn.close()
    return rows


# ─────────────────────────────────────────────
#  ALERT FUNCTIONS
# ─────────────────────────────────────────────

def add_alert(ticker: str, alert_type: str, target_price: float):
    """Create a new price alert."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""INSERT INTO alerts (ticker, alert_type, target_price) VALUES (?, ?, ?)""", (ticker.upper(), alert_type.upper(), target_price))
    conn.commit()
    conn.close()

def get_active_alerts():
    """Return all alerts that have not yet been triggered."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alerts WHERE triggered = 0")
    rows = cursor.fetchall()
    conn.close()
    return rows

def trigger_alert(alert_id: int):
    """Mark an alert as triggered."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE alerts SET triggered = 1 WHERE id = ?", (alert_id,))
    conn.commit()
    conn.close()

def get_all_alerts():
    """Return all alerts including triggered ones."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alerts ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
 
if __name__ == "__main__":
    initialize_db()
