# Policy: On-Call Incident Severity & Human Approval

## Severity Classification
- P1 (Critical): Customer-facing outage, HTTP 502/503 spike, or database pool exhaustion blocking orders.
- P2 (High): Degraded latency, TLS certificate expiring within 7 days, or replication lag above 10 seconds.
- P3 (Low): Routine warnings, non-urgent disk cleanup, or single-host log noise.

## Governance Rules
- Local AI pipelines are read-only advisors: every remediation step requires human review before execution.
- Save all incident briefs and JSON audit trails with chmod 600 inside a chmod 700 workspace.
