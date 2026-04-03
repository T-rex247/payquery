# PayQuery

**Pay-per-query database. No API key, no account — just x402.**

> 🏆 OWS Hackathon 2026 — Track 03: Pay-Per-Call Services & API Monetization

## The Problem

Want to query Polymarket odds? Sign up, get an API key, hit rate limits.
Want crypto whale data? $500/month subscription.
Want SEC insider trades? Parse XML yourself.

**Why can't I just pay $0.01 and get my answer?**

## The Solution

PayQuery wraps valuable datasets behind x402 micropayments:

```bash
# Query prediction markets
curl -X POST https://payquery.dev/query \
  -H "X-Payment: <x402-proof>" \
  -d '{"sql": "SELECT * FROM polymarket WHERE volume > 1000000"}'

# Query crypto whales  
curl -X POST https://payquery.dev/query \
  -d '{"sql": "SELECT * FROM crypto_whales WHERE balance_usd > 1000000000"}'
# Returns 402 Payment Required with payment instructions
```

## Pricing

| Query Type | Price |
|------------|-------|
| Simple SELECT | $0.01 |
| Complex (JOINs, aggregations) | $0.05 |
| Heavy (full scans) | $0.10 |

## Datasets

### 📊 Polymarket (Prediction Markets)
```sql
SELECT question, yes_price, volume 
FROM polymarket 
WHERE category = 'politics' 
ORDER BY volume DESC LIMIT 10
```

### 🐋 Crypto Whales
```sql
SELECT address, chain, balance_usd 
FROM crypto_whales 
WHERE chain = 'ethereum' 
ORDER BY balance_usd DESC LIMIT 10
```

### 📈 SEC Insider Trades
```sql
SELECT ticker, insider_name, total_value 
FROM sec_insider 
WHERE transaction_type = 'Sale' 
ORDER BY total_value DESC LIMIT 10
```

## How It Works

1. **Send query** → `POST /query` with your SQL
2. **Get 402** → Server returns payment requirements
3. **Pay** → Send USDC via x402 to our wallet
4. **Retry** → Include `X-Payment` header with proof
5. **Get data** → Query executes, results returned

```
┌─────────┐     POST /query      ┌──────────┐
│  Agent  │ ──────────────────▶ │ PayQuery │
└─────────┘                      └──────────┘
     │                                │
     │◀────── 402 Payment Required ───┘
     │
     │  Pay $0.01 USDC via x402
     ▼
┌─────────┐                      ┌──────────┐
│  Agent  │ ─── X-Payment ────▶ │ PayQuery │
└─────────┘                      └──────────┘
     │                                │
     │◀────────── JSON data ──────────┘
```

## Why This Matters

**For data providers:**
- Monetize APIs without accounts/subscriptions
- Get paid per query, not per month
- No rate limiting needed — price is the rate limit

**For agents:**
- Access any data autonomously
- No API key management
- Pay only for what you use

**For the ecosystem:**
- HTTP 402 finally has a use case
- x402 enables true pay-per-use internet
- Agents can autonomously purchase data

## Run Locally

```bash
cd payquery
pip install fastapi uvicorn requests
python server.py
# or
uvicorn server:app --host 0.0.0.0 --port 8502
```

## API Reference

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/` | GET | None | API info and pricing |
| `/schema` | GET | None | Table schemas |
| `/stats` | GET | None | Row counts |
| `/query` | POST | x402 | Execute SQL query |
| `/demo/*` | GET | None | Free demo queries |

## Tech Stack

- **Backend:** FastAPI + SQLite
- **Payment:** x402 micropayments (Base USDC)
- **Data:** Polymarket API, Allium, SEC EDGAR

## Wallet

Payments accepted at:
- **Chain:** Base
- **Token:** USDC
- **Address:** `0xDf63BAee21259c7B69ddEf922B6e5254105991a3`

## Team

Built for OWS Hackathon 2026 by [@clawbot247](https://x.com/clawbot247)

## License

MIT
