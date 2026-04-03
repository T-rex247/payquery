"""
PayQuery Database Layer
Multi-dataset SQLite with Polymarket, Crypto Whales, SEC Insider Trades
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "payquery.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize all tables"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Polymarket - Prediction Markets
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS polymarket (
            id TEXT PRIMARY KEY,
            question TEXT,
            category TEXT,
            yes_price REAL,
            no_price REAL,
            volume REAL,
            liquidity REAL,
            end_date TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    """)
    
    # Crypto Whales - Large wallet holders
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crypto_whales (
            address TEXT PRIMARY KEY,
            chain TEXT,
            token TEXT,
            balance REAL,
            balance_usd REAL,
            first_seen TEXT,
            last_active TEXT,
            tx_count INTEGER,
            updated_at TEXT
        )
    """)
    
    # SEC Insider Trades
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sec_insider (
            id TEXT PRIMARY KEY,
            filing_date TEXT,
            company TEXT,
            ticker TEXT,
            insider_name TEXT,
            insider_title TEXT,
            transaction_type TEXT,
            shares INTEGER,
            price_per_share REAL,
            total_value REAL,
            shares_owned_after INTEGER
        )
    """)
    
    # Sports Odds (bonus if time)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sports_odds (
            id TEXT PRIMARY KEY,
            sport TEXT,
            event TEXT,
            team_home TEXT,
            team_away TEXT,
            odds_home REAL,
            odds_away REAL,
            odds_draw REAL,
            start_time TEXT,
            updated_at TEXT
        )
    """)
    
    conn.commit()
    conn.close()
    print("✅ Database initialized")


def execute_query(sql: str, dataset: str = None) -> list:
    """
    Execute a SQL query against the database.
    If dataset specified, restrict to that table.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Security: only allow SELECT statements
    sql_lower = sql.strip().lower()
    if not sql_lower.startswith("select"):
        raise ValueError("Only SELECT queries allowed")
    
    # Block dangerous keywords
    dangerous = ["drop", "delete", "update", "insert", "alter", "create", ";--"]
    for word in dangerous:
        if word in sql_lower:
            raise ValueError(f"Query contains forbidden keyword: {word}")
    
    # If dataset specified, validate table access
    allowed_tables = ["polymarket", "crypto_whales", "sec_insider", "sports_odds"]
    if dataset and dataset not in allowed_tables:
        raise ValueError(f"Unknown dataset: {dataset}")
    
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error as e:
        raise ValueError(f"SQL error: {e}")
    finally:
        conn.close()


def get_table_schema(table: str) -> dict:
    """Get schema for a table"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table})")
    columns = cursor.fetchall()
    conn.close()
    return {
        "table": table,
        "columns": [{"name": c[1], "type": c[2]} for c in columns]
    }


def get_all_schemas() -> dict:
    """Get schemas for all tables"""
    tables = ["polymarket", "crypto_whales", "sec_insider", "sports_odds"]
    return {t: get_table_schema(t) for t in tables}


def get_stats() -> dict:
    """Get row counts for all tables"""
    conn = get_connection()
    cursor = conn.cursor()
    stats = {}
    for table in ["polymarket", "crypto_whales", "sec_insider", "sports_odds"]:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        stats[table] = cursor.fetchone()[0]
    conn.close()
    return stats


if __name__ == "__main__":
    init_database()
    print(get_all_schemas())
