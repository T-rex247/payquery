"""
PayQuery Server
Pay-per-query database API with x402 micropayments

Run: uvicorn server:app --host 0.0.0.0 --port 8502
"""

from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from pydantic import BaseModel
from typing import Optional
import time

from database import execute_query, get_all_schemas, get_stats, init_database
from x402 import generate_402_response, verify_payment, estimate_query_cost

app = FastAPI(
    title="PayQuery",
    description="Pay-per-query database. $0.01 per query. No API key, no account — just x402.",
    version="1.0.0"
)

# CORS for browser access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Track queries for audit
query_log = []


class QueryRequest(BaseModel):
    sql: str
    dataset: Optional[str] = None  # Optional: restrict to specific table


class QueryResponse(BaseModel):
    success: bool
    data: list
    rows: int
    cost_cents: int
    execution_time_ms: float


# ============================================================
# ENDPOINTS
# ============================================================

@app.get("/")
async def root():
    """Serve the UI"""
    index_file = Path(__file__).parent / "static" / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return await api_info()

@app.get("/api")
async def api_info():
    """API info as JSON"""
    stats = get_stats()
    return {
        "name": "PayQuery",
        "tagline": "Pay-per-query database. No API key, no account — just x402.",
        "version": "1.0.0",
        "pricing": {
            "simple_query": "$0.01",
            "complex_query": "$0.05", 
            "heavy_query": "$0.10"
        },
        "datasets": {
            "polymarket": {
                "description": "Prediction market odds and volumes",
                "rows": stats.get("polymarket", 0),
                "example": "SELECT question, yes_price FROM polymarket WHERE category = 'politics' LIMIT 5"
            },
            "crypto_whales": {
                "description": "Large wallet holders across chains",
                "rows": stats.get("crypto_whales", 0),
                "example": "SELECT address, balance_usd FROM crypto_whales WHERE chain = 'ethereum' ORDER BY balance_usd DESC LIMIT 5"
            },
            "sec_insider": {
                "description": "SEC insider trading filings",
                "rows": stats.get("sec_insider", 0),
                "example": "SELECT ticker, insider_name, total_value FROM sec_insider WHERE transaction_type = 'Sale' ORDER BY total_value DESC LIMIT 5"
            }
        },
        "endpoints": {
            "POST /query": "Execute a SQL query (requires x402 payment)",
            "GET /schema": "View table schemas (free)",
            "GET /stats": "View dataset statistics (free)"
        },
        "payment": {
            "method": "x402",
            "currency": "USDC",
            "chain": "base",
            "recipient": "0xDf63BAee21259c7B69ddEf922B6e5254105991a3"
        }
    }


@app.get("/schema")
async def get_schema():
    """Get schemas for all tables (free endpoint)"""
    return get_all_schemas()


@app.get("/stats")
async def get_statistics():
    """Get row counts for all tables (free endpoint)"""
    return get_stats()


@app.post("/query")
async def query(
    request: QueryRequest,
    x_payment: Optional[str] = Header(None, alias="X-Payment")
):
    """
    Execute a SQL query.
    
    Requires x402 payment via X-Payment header.
    Without payment, returns 402 Payment Required.
    """
    sql = request.sql.strip()
    dataset = request.dataset
    
    # Estimate cost
    cost_cents = estimate_query_cost(sql)
    
    # Check for payment
    if not x_payment:
        # Return 402 Payment Required
        payment_info = generate_402_response(sql, dataset or "all")
        return JSONResponse(
            status_code=402,
            content=payment_info
        )
    
    # Verify payment
    if not verify_payment(x_payment, sql):
        return JSONResponse(
            status_code=402,
            content={
                "error": "Invalid payment proof",
                "message": "Payment verification failed. Please submit a valid x402 payment.",
                **generate_402_response(sql, dataset or "all")
            }
        )
    
    # Payment verified — execute query
    start_time = time.time()
    
    try:
        results = execute_query(sql, dataset)
        execution_time = (time.time() - start_time) * 1000
        
        # Log the query
        query_log.append({
            "sql": sql,
            "dataset": dataset,
            "rows": len(results),
            "cost_cents": cost_cents,
            "execution_time_ms": execution_time,
            "timestamp": time.time()
        })
        
        return {
            "success": True,
            "data": results,
            "rows": len(results),
            "cost_cents": cost_cents,
            "execution_time_ms": round(execution_time, 2)
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query execution failed: {e}")


@app.get("/query/log")
async def get_query_log():
    """View recent queries (for demo/debugging)"""
    return {
        "total_queries": len(query_log),
        "total_revenue_cents": sum(q["cost_cents"] for q in query_log),
        "recent": query_log[-20:]  # Last 20 queries
    }


# ============================================================
# DEMO ENDPOINTS (for hackathon presentation)
# ============================================================

@app.get("/demo/polymarket")
async def demo_polymarket():
    """Demo: Top prediction markets by volume"""
    sql = "SELECT question, yes_price, volume FROM polymarket ORDER BY volume DESC LIMIT 10"
    results = execute_query(sql)
    return {
        "demo": True,
        "query": sql,
        "cost": "$0.01 (waived for demo)",
        "data": results
    }


@app.get("/demo/whales")
async def demo_whales():
    """Demo: Largest crypto whale wallets"""
    sql = "SELECT address, chain, token, balance_usd FROM crypto_whales ORDER BY balance_usd DESC LIMIT 10"
    results = execute_query(sql)
    return {
        "demo": True,
        "query": sql,
        "cost": "$0.01 (waived for demo)",
        "data": results
    }


@app.get("/demo/insider")
async def demo_insider():
    """Demo: Recent insider trades"""
    sql = "SELECT ticker, insider_name, transaction_type, total_value FROM sec_insider ORDER BY total_value DESC LIMIT 10"
    results = execute_query(sql)
    return {
        "demo": True,
        "query": sql,
        "cost": "$0.01 (waived for demo)",
        "data": results
    }


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
async def startup():
    """Initialize database on startup"""
    init_database()
    # Load data
    from scraper import fetch_all
    fetch_all()
    print("✅ PayQuery server ready")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8502)
