# PayQuery — Pay-Per-Query Database

**Track:** 03 — Pay-Per-Call Services & API Monetization  
**Tagline:** No API key. No account. Just x402.

## What This Is
Valuable datasets behind x402 micropayments. $0.01 per SQL query.

## Datasets
- polymarket — Prediction market odds
- crypto_whales — Large wallet holders
- sec_insider — SEC Form 4 filings

## Stack
- Python 3.11+
- FastAPI
- SQLite
- x402 protocol

## Run
```bash
python3 -m uvicorn server:app --host 0.0.0.0 --port 8502
```

## Key Files
- `server.py` — FastAPI + x402 gating
- `database.py` — SQLite schema + queries
- `x402.py` — Payment verification
- `static/index.html` — UI

## API
- GET / — UI
- GET /stats — Row counts
- GET /schema — Table schemas  
- POST /query — Execute SQL (x402 gated)
- GET /demo/* — Free demo queries

## Wallet
- Chain: Base
- Token: USDC
- Address: 0xDf63BAee21259c7B69ddEf922B6e5254105991a3
