"""
PayQuery x402 Payment Layer
Handles 402 Payment Required responses and payment verification
"""

import json
import hashlib
import time
from typing import Optional
from dataclasses import dataclass


@dataclass
class PaymentRequirement:
    """x402 payment requirement"""
    amount: str  # Amount in smallest unit (e.g., "10000" for $0.01 USDC)
    currency: str  # "USDC"
    chain: str  # "base", "solana", etc.
    recipient: str  # Wallet address to pay
    memo: str  # Query hash or identifier
    expires: int  # Unix timestamp


@dataclass 
class PaymentProof:
    """Proof of payment for x402"""
    tx_hash: str
    payer: str
    amount: str
    timestamp: int
    signature: str


# Pricing tiers (in cents)
PRICING = {
    "simple": 1,    # $0.01 - simple SELECT
    "complex": 5,   # $0.05 - JOINs, aggregations  
    "heavy": 10,    # $0.10 - full table scans
}

# Our receiving wallet (Base USDC)
RECIPIENT_WALLET = "0xDf63BAee21259c7B69ddEf922B6e5254105991a3"
RECIPIENT_CHAIN = "base"


def estimate_query_cost(sql: str) -> int:
    """
    Estimate query cost in cents based on complexity.
    Returns price in cents.
    """
    sql_lower = sql.lower()
    
    # Heavy queries
    if "select *" in sql_lower and "limit" not in sql_lower:
        return PRICING["heavy"]
    
    # Complex queries
    if any(kw in sql_lower for kw in ["join", "group by", "having", "subquery", "union"]):
        return PRICING["complex"]
    
    # Default: simple query
    return PRICING["simple"]


def generate_402_response(sql: str, dataset: str) -> dict:
    """
    Generate a 402 Payment Required response.
    Returns the response body with payment instructions.
    """
    cost_cents = estimate_query_cost(sql)
    cost_usdc = cost_cents * 10000  # USDC has 6 decimals, so $0.01 = 10000 units
    
    # Create a memo from the query hash
    query_hash = hashlib.sha256(f"{sql}:{dataset}:{time.time()}".encode()).hexdigest()[:16]
    
    requirement = PaymentRequirement(
        amount=str(cost_usdc),
        currency="USDC",
        chain=RECIPIENT_CHAIN,
        recipient=RECIPIENT_WALLET,
        memo=query_hash,
        expires=int(time.time()) + 300  # 5 minute expiry
    )
    
    return {
        "x402": {
            "version": "1.0",
            "status": "payment_required",
            "accepts": [{
                "scheme": "exact",
                "network": requirement.chain,
                "maxAmountRequired": requirement.amount,
                "resource": f"query:{dataset}",
                "payTo": requirement.recipient,
                "memo": requirement.memo,
                "validUntil": requirement.expires
            }],
            "description": f"Query cost: ${cost_cents / 100:.2f} USDC",
            "query_preview": sql[:100] + "..." if len(sql) > 100 else sql
        }
    }


def verify_payment(payment_header: str, expected_memo: str) -> bool:
    """
    Verify an x402 payment header.
    
    In production, this would:
    1. Decode the payment proof from the header
    2. Verify the transaction on-chain
    3. Check amount, recipient, and memo match
    
    For demo, we accept valid-looking headers.
    """
    if not payment_header:
        return False
    
    try:
        # Header format: base64 encoded JSON
        import base64
        payment_data = json.loads(base64.b64decode(payment_header))
        
        # Check required fields
        required = ["tx_hash", "payer", "amount", "chain"]
        if not all(k in payment_data for k in required):
            return False
        
        # In production: verify on-chain
        # For demo: accept if it looks valid
        return True
        
    except Exception:
        # For demo mode: accept "demo" or "test" as valid
        if payment_header.lower() in ["demo", "test", "paid"]:
            return True
        return False


def create_payment_header(tx_hash: str, payer: str, amount: str, chain: str) -> str:
    """
    Create an x402 payment header for a completed payment.
    """
    import base64
    
    payment_data = {
        "tx_hash": tx_hash,
        "payer": payer,
        "amount": amount,
        "chain": chain,
        "timestamp": int(time.time())
    }
    
    return base64.b64encode(json.dumps(payment_data).encode()).decode()


# Example usage
if __name__ == "__main__":
    # Test 402 response generation
    sql = "SELECT * FROM polymarket WHERE category = 'politics' LIMIT 10"
    response = generate_402_response(sql, "polymarket")
    print(json.dumps(response, indent=2))
    
    # Test payment header creation
    header = create_payment_header(
        tx_hash="0x1234567890abcdef",
        payer="0xDf63BAee21259c7B69ddEf922B6e5254105991a3",
        amount="10000",
        chain="base"
    )
    print(f"\nPayment header: {header}")
    print(f"Verified: {verify_payment(header, 'test')}")
