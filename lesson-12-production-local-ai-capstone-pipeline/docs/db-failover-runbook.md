# Runbook: PostgreSQL & PgBouncer Pool Saturation

## Symptoms
- Application returns HTTP 502 Bad Gateway on /api/orders or /api/checkout.
- PgBouncer logs "FATAL: no more connections allowed (max_client_conn)".
- Standby replication lag climbs above 15 seconds while active queries pile up.

## Safe Triage Steps
1. Verify primary health with pg_isready -h 127.0.0.1 -p 5432 and inspect idle-in-transaction sessions.
2. Check PgBouncer pool stats (SHOW POOLS; and SHOW CLIENTS;) before changing limits.
3. If replication lag is under 30 seconds, reload PgBouncer (systemctl reload pgbouncer) after terminating stuck idle transactions.
4. Never trigger an automated primary failover without on-call database lead approval.
