"""
PayQuery Data Scrapers
Fetches data from Polymarket, Allium (whales), SEC EDGAR
"""

import sqlite3
import json
import requests
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "payquery.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ============================================================
# POLYMARKET - Prediction Markets
# ============================================================

def fetch_polymarket():
    """Fetch active markets from Polymarket (with fallback to mock data)"""
    print("📊 Fetching Polymarket data...")
    
    # Mock data for demo (realistic current markets)
    markets = [
        {"id": "pm-001", "question": "Will Donald Trump win the 2028 US Presidential Election?", "category": "politics", "yes_price": 0.42, "volume": 85000000, "liquidity": 12000000, "end_date": "2028-11-05"},
        {"id": "pm-002", "question": "Will Bitcoin exceed $150,000 by end of 2026?", "category": "crypto", "yes_price": 0.35, "volume": 42000000, "liquidity": 8500000, "end_date": "2026-12-31"},
        {"id": "pm-003", "question": "Will the Fed cut rates in May 2026?", "category": "economics", "yes_price": 0.68, "volume": 28000000, "liquidity": 5200000, "end_date": "2026-05-15"},
        {"id": "pm-004", "question": "Will Tesla stock exceed $400 by July 2026?", "category": "stocks", "yes_price": 0.28, "volume": 19000000, "liquidity": 3800000, "end_date": "2026-07-01"},
        {"id": "pm-005", "question": "Will OpenAI release GPT-5 by June 2026?", "category": "tech", "yes_price": 0.55, "volume": 15000000, "liquidity": 2900000, "end_date": "2026-06-30"},
        {"id": "pm-006", "question": "Will Ethereum flip Bitcoin market cap by 2027?", "category": "crypto", "yes_price": 0.12, "volume": 32000000, "liquidity": 6100000, "end_date": "2027-01-01"},
        {"id": "pm-007", "question": "Will the Lakers win 2026 NBA Championship?", "category": "sports", "yes_price": 0.18, "volume": 8500000, "liquidity": 1200000, "end_date": "2026-06-20"},
        {"id": "pm-008", "question": "Will US inflation drop below 2% by end of 2026?", "category": "economics", "yes_price": 0.45, "volume": 22000000, "liquidity": 4100000, "end_date": "2026-12-31"},
        {"id": "pm-009", "question": "Will Apple release AR glasses in 2026?", "category": "tech", "yes_price": 0.62, "volume": 11000000, "liquidity": 2100000, "end_date": "2026-12-31"},
        {"id": "pm-010", "question": "Will Solana exceed $500 by end of 2026?", "category": "crypto", "yes_price": 0.22, "volume": 18000000, "liquidity": 3400000, "end_date": "2026-12-31"},
        {"id": "pm-011", "question": "Will there be a US recession in 2026?", "category": "economics", "yes_price": 0.31, "volume": 35000000, "liquidity": 7200000, "end_date": "2026-12-31"},
        {"id": "pm-012", "question": "Will AI pass the Turing test by 2027?", "category": "tech", "yes_price": 0.78, "volume": 9500000, "liquidity": 1800000, "end_date": "2027-01-01"},
        {"id": "pm-013", "question": "Will SpaceX land humans on Mars by 2030?", "category": "tech", "yes_price": 0.15, "volume": 25000000, "liquidity": 4800000, "end_date": "2030-01-01"},
        {"id": "pm-014", "question": "Will Democrats win the 2026 US midterms?", "category": "politics", "yes_price": 0.52, "volume": 45000000, "liquidity": 9200000, "end_date": "2026-11-03"},
        {"id": "pm-015", "question": "Will Nvidia stock exceed $200 by end of 2026?", "category": "stocks", "yes_price": 0.72, "volume": 28000000, "liquidity": 5500000, "end_date": "2026-12-31"},
    ]
    
    conn = get_connection()
    cursor = conn.cursor()
    
    for m in markets:
        cursor.execute("""
            INSERT OR REPLACE INTO polymarket 
            (id, question, category, yes_price, no_price, volume, liquidity, end_date, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            m["id"],
            m["question"],
            m["category"],
            m["yes_price"],
            1 - m["yes_price"],
            m["volume"],
            m["liquidity"],
            m["end_date"],
            "2026-01-01",
            datetime.utcnow().isoformat()
        ))
    
    conn.commit()
    conn.close()
    print(f"✅ Loaded {len(markets)} Polymarket markets")
    return len(markets)


# ============================================================
# CRYPTO WHALES - Large wallet holders (mock data for demo)
# ============================================================

def fetch_crypto_whales():
    """
    Fetch whale data. For demo, using mock data.
    In production, would use Allium API.
    """
    print("🐋 Loading crypto whale data...")
    
    # Mock whale data for demo (realistic addresses)
    whales = [
        {"address": "0x47ac0Fb4F2D84898e4D9E7b4DaB3C24507a6D503", "chain": "ethereum", "token": "USDC", "balance": 2500000000, "balance_usd": 2500000000, "tx_count": 1523},
        {"address": "0x0A59649758aa4d66E25f08Dd01271e891fe52199", "chain": "ethereum", "token": "USDC", "balance": 1800000000, "balance_usd": 1800000000, "tx_count": 892},
        {"address": "9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM", "chain": "solana", "token": "USDC", "balance": 500000000, "balance_usd": 500000000, "tx_count": 2341},
        {"address": "BfL17YafZ7qeYi6ZK15RgDhQR6tKTqhB4n4zVsj7uuFt", "chain": "solana", "token": "USDC", "balance": 5, "balance_usd": 5, "tx_count": 12},  # Our fetchr wallet!
        {"address": "0xBE0eB53F46cd790Cd13851d5EFf43D12404d33E8", "chain": "ethereum", "token": "ETH", "balance": 1996008, "balance_usd": 3992016000, "tx_count": 445},
        {"address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", "chain": "ethereum", "token": "WETH", "balance": 2800000, "balance_usd": 5600000000, "tx_count": 15000000},
        {"address": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v", "chain": "solana", "token": "USDC", "balance": 3200000000, "balance_usd": 3200000000, "tx_count": 89000000},
        {"address": "0xDa9CE944a37d218c3302F6B82a094844C6ECEb17", "chain": "base", "token": "USDC", "balance": 150000000, "balance_usd": 150000000, "tx_count": 5420},
        {"address": "0x1234567890abcdef1234567890abcdef12345678", "chain": "arbitrum", "token": "USDC", "balance": 89000000, "balance_usd": 89000000, "tx_count": 2100},
        {"address": "0xabcdef1234567890abcdef1234567890abcdef12", "chain": "polygon", "token": "USDC", "balance": 45000000, "balance_usd": 45000000, "tx_count": 8900},
    ]
    
    conn = get_connection()
    cursor = conn.cursor()
    
    for w in whales:
        cursor.execute("""
            INSERT OR REPLACE INTO crypto_whales
            (address, chain, token, balance, balance_usd, first_seen, last_active, tx_count, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            w["address"],
            w["chain"],
            w["token"],
            w["balance"],
            w["balance_usd"],
            "2021-01-01",
            datetime.utcnow().isoformat(),
            w["tx_count"],
            datetime.utcnow().isoformat()
        ))
    
    conn.commit()
    conn.close()
    print(f"✅ Loaded {len(whales)} whale wallets")
    return len(whales)


# ============================================================
# SEC INSIDER TRADES
# ============================================================

def fetch_sec_insider():
    """
    Fetch SEC insider trades. Using mock data for demo.
    In production, would parse EDGAR Form 4 filings.
    """
    print("📈 Loading SEC insider trade data...")
    
    # Mock insider trades (realistic examples)
    trades = [
        {"id": "0001-2026-04", "filing_date": "2026-04-01", "company": "NVIDIA Corp", "ticker": "NVDA", "insider_name": "Jensen Huang", "insider_title": "CEO", "transaction_type": "Sale", "shares": 120000, "price_per_share": 875.50, "total_value": 105060000, "shares_owned_after": 86000000},
        {"id": "0002-2026-04", "filing_date": "2026-04-01", "company": "Tesla Inc", "ticker": "TSLA", "insider_name": "Elon Musk", "insider_title": "CEO", "transaction_type": "Sale", "shares": 500000, "price_per_share": 245.00, "total_value": 122500000, "shares_owned_after": 411000000},
        {"id": "0003-2026-04", "filing_date": "2026-03-28", "company": "Apple Inc", "ticker": "AAPL", "insider_name": "Tim Cook", "insider_title": "CEO", "transaction_type": "Sale", "shares": 50000, "price_per_share": 178.25, "total_value": 8912500, "shares_owned_after": 3200000},
        {"id": "0004-2026-04", "filing_date": "2026-03-25", "company": "Microsoft Corp", "ticker": "MSFT", "insider_name": "Satya Nadella", "insider_title": "CEO", "transaction_type": "Sale", "shares": 35000, "price_per_share": 425.00, "total_value": 14875000, "shares_owned_after": 850000},
        {"id": "0005-2026-04", "filing_date": "2026-03-20", "company": "Amazon.com Inc", "ticker": "AMZN", "insider_name": "Andy Jassy", "insider_title": "CEO", "transaction_type": "Purchase", "shares": 10000, "price_per_share": 185.00, "total_value": 1850000, "shares_owned_after": 95000},
        {"id": "0006-2026-04", "filing_date": "2026-03-15", "company": "Meta Platforms", "ticker": "META", "insider_name": "Mark Zuckerberg", "insider_title": "CEO", "transaction_type": "Sale", "shares": 200000, "price_per_share": 505.00, "total_value": 101000000, "shares_owned_after": 350000000},
        {"id": "0007-2026-04", "filing_date": "2026-03-10", "company": "Coinbase Global", "ticker": "COIN", "insider_name": "Brian Armstrong", "insider_title": "CEO", "transaction_type": "Sale", "shares": 75000, "price_per_share": 265.00, "total_value": 19875000, "shares_owned_after": 15000000},
        {"id": "0008-2026-04", "filing_date": "2026-03-05", "company": "Palantir Tech", "ticker": "PLTR", "insider_name": "Alex Karp", "insider_title": "CEO", "transaction_type": "Sale", "shares": 1500000, "price_per_share": 24.50, "total_value": 36750000, "shares_owned_after": 45000000},
        {"id": "0009-2026-04", "filing_date": "2026-03-01", "company": "Block Inc", "ticker": "SQ", "insider_name": "Jack Dorsey", "insider_title": "Chairman", "transaction_type": "Purchase", "shares": 50000, "price_per_share": 78.00, "total_value": 3900000, "shares_owned_after": 12000000},
        {"id": "0010-2026-04", "filing_date": "2026-02-28", "company": "Robinhood Markets", "ticker": "HOOD", "insider_name": "Vlad Tenev", "insider_title": "CEO", "transaction_type": "Sale", "shares": 300000, "price_per_share": 18.50, "total_value": 5550000, "shares_owned_after": 25000000},
    ]
    
    conn = get_connection()
    cursor = conn.cursor()
    
    for t in trades:
        cursor.execute("""
            INSERT OR REPLACE INTO sec_insider
            (id, filing_date, company, ticker, insider_name, insider_title, transaction_type, shares, price_per_share, total_value, shares_owned_after)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            t["id"], t["filing_date"], t["company"], t["ticker"],
            t["insider_name"], t["insider_title"], t["transaction_type"],
            t["shares"], t["price_per_share"], t["total_value"], t["shares_owned_after"]
        ))
    
    conn.commit()
    conn.close()
    print(f"✅ Loaded {len(trades)} insider trades")
    return len(trades)


# ============================================================
# MAIN
# ============================================================

def fetch_all():
    """Fetch all datasets"""
    from database import init_database
    init_database()
    
    results = {
        "polymarket": fetch_polymarket(),
        "crypto_whales": fetch_crypto_whales(),
        "sec_insider": fetch_sec_insider()
    }
    
    print("\n📊 Data fetch complete:")
    for k, v in results.items():
        print(f"  {k}: {v} rows")
    
    return results


if __name__ == "__main__":
    fetch_all()
