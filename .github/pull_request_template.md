## What and why
Story: US-<id>

## Review checklist (tick or write "n/a" with a reason)
- [ ] **Correctness**: meets the acceptance criteria; nulls, empty input and late data handled
- [ ] **Idempotency**: safe to re-run; partial failure considered
- [ ] **Contracts**: respects the schema and data contract
- [ ] **Data quality**: validation rules present; bad rows go to quarantine
- [ ] **Security**: no secrets or PII in code or logs; least-privilege grants
- [ ] **Performance**: no collect(), needless UDFs, wide shuffles, small files or over-partitioning
- [ ] **Cost**: cluster size justified; auto-termination set
- [ ] **Observability**: logging, metrics, alerts or audit rows written
- [ ] **Configuration**: no hardcoded catalog, path or host
- [ ] **Tests and docs**: tests added; runbook or data dictionary updated
- [ ] **Rollback**: how do we undo this change?

## Self-review notes
(Write the comments you would leave on your own diff.)