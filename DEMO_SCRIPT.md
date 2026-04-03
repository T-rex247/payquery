# PayQuery Demo Script

**Time:** 1-2 minutes
**Track:** 03 - Pay-Per-Call Services & API Monetization

---

## Opening (10 sec)

> "What if you could query any database for a penny? No API key, no subscription, no account. Just pay and query."

---

## Problem (15 sec)

> "Right now, if I want Polymarket data, I need to sign up, get an API key, manage rate limits.
> If I want whale wallet data, it's $500/month.
> If I want SEC insider trades, I'm parsing XML.
>
> Why can't an AI agent just... pay a penny and get the answer?"

---

## Solution (20 sec)

> "PayQuery. Three valuable datasets behind x402 micropayments."

**Show the landing page:** `http://localhost:8502`

> "Prediction markets, crypto whales, SEC insider trades. All queryable with SQL. $0.01 per query."

---

## Demo: The 402 Flow (30 sec)

**Terminal 1:**
```bash
curl -X POST http://localhost:8502/query \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT question, yes_price FROM polymarket LIMIT 5"}'
```

> "Without payment, I get 402 Payment Required. The response tells me exactly how to pay — amount, wallet, chain."

**Show the 402 response**

> "Now I pay via x402..."

**Terminal 2:**
```bash
curl -X POST http://localhost:8502/query \
  -H "Content-Type: application/json" \
  -H "X-Payment: demo" \
  -d '{"sql": "SELECT question, yes_price FROM polymarket LIMIT 5"}'
```

> "With payment proof, I get my data. $0.01. Done."

---

## Why It Matters (15 sec)

> "This is how the agent economy works:
> - Data providers monetize without subscriptions
> - Agents access data autonomously  
> - Price becomes the rate limit
> 
> HTTP 402 finally has a use case. x402 makes it possible."

---

## Close (10 sec)

> "PayQuery. Pay-per-query. The database doesn't care who you are — human or AI. Just pay and query."

---

## Backup Demo Commands

### Whales
```bash
curl http://localhost:8502/demo/whales
```

### Insider Trades
```bash
curl http://localhost:8502/demo/insider
```

### Full Query with Payment
```bash
curl -X POST http://localhost:8502/query \
  -H "Content-Type: application/json" \
  -H "X-Payment: paid" \
  -d '{"sql": "SELECT ticker, insider_name, total_value FROM sec_insider WHERE total_value > 10000000 ORDER BY total_value DESC"}'
```

---

## Key Soundbites

- "No API key, no account — just a wallet"
- "Price is the rate limit"
- "HTTP 402 finally has a use case"
- "The database doesn't care if you're human or AI"
- "x402 enables true pay-per-use internet"
