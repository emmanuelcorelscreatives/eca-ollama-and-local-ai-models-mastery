# Private Local AI Incident Brief
- **Generated (UTC):** 2026-12-19 23:08:26Z
- **Severity:** P1 | **Human Approval Required:** True
- **Matched Runbook:** db-failover-runbook.md
- **Telemetry:** 181 tokens @ 54.1 tok/s (3.88s end-to-end)

## Root Cause
HTTP 502/503 spike, or database pool exhaustion blocking orders

## Recommended Remediation Steps (Human Review)
1. Verify primary health with pg_isready -h 127.0.0.1 -p 5432 and inspect idle-in-transaction sessions.
2. Check PgBouncer pool stats (SHOW POOLS; and SHOW CLIENTS;) before changing limits.
3. If replication lag is under 30 seconds, reload PgBouncer (systemctl reload pgbouncer) after terminating stuck idle transactions.
4. Never trigger an automated primary failover without on-call database lead approval.
