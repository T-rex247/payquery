# Patterns

## x402 Flow
1. POST /query without payment → 402 Payment Required
2. 402 body contains accepts[] with payment requirements
3. Client pays, retries with X-Payment header
4. Server verifies payment, executes query

## SQL Security
- Block dangerous keywords: DROP, DELETE, INSERT, UPDATE, ALTER, CREATE
- Only SELECT queries allowed
- Parameterized queries where possible
