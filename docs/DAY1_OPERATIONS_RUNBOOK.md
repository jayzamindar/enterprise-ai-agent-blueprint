# Day-1 SRE & Security Operations Runbook (`{{PROJECT_ID}}`)

> **Scope:** Day-1 production incident response, secret rotation, ledger chain verification, and offline policy replay for **{{PROJECT_TITLE}}** (`{{PROJECT_ID}}`, `src/{{PACKAGE_NAME}}/`).

---

## 1. Emergency Agent / MCP Kill-Switch (`config/agent_registry.yaml`)

When an agent or MCP tool exhibits anomalous behavior, policy drift, or suspected prompt injection, quarantine it immediately without redeploying:

1. **Quarantine the Agent or Server:** Set `status: QUARANTINED` for the target entry in `config/agent_registry.yaml` (never delete the entry—preserve audit history).
2. **Verify Fail-Closed Ingress/Egress:** Both `read-gateway` and `ops-gateway` check `config/agent_registry.yaml` on every turn; `QUARANTINED` entries are rejected fail-closed before Cedar evaluation or tool dispatch.
3. **Inspect Active Traces:** Correlate `session_id` and W3C `traceparent` spans in OpenTelemetry and `audit_logs/audit-YYYY-MM-DD.jsonl`.
4. **Restore After Remediation:** After root-cause remediation and passing `pytest -q`, restore `status: ACTIVE` and record the incident in `Blueprint_Debug_Log.md`.

---

## 2. Dual-Secret HMAC Rotation (`PLAN_SIGNING_SECRET_PREVIOUS`)

Rotate `PLAN_SIGNING_SECRET` without breaking in-flight `<= 300s` HITL checkpoints or signed remediation plans:

1. **Stage Dual Keys:** Generate a new `>= 32`-character cryptographically random `PLAN_SIGNING_SECRET` and move the outgoing key to `PLAN_SIGNING_SECRET_PREVIOUS` in your secret store (AWS Secrets Manager / Azure Key Vault / GCP Secret Manager / K8s Secret).
2. **Preflight Validation:** Run `{{PROJECT_ID}} check-env` to confirm `PLAN_SIGNING_SECRET != PLAN_SIGNING_SECRET_PREVIOUS`, both meet entropy/length floors, and `PLAN_SIGNING_ROTATION_MAX_AGE_HOURS=24` is respected.
3. **Rolling Cutover:** Restart/roll the container; new plans sign with `PLAN_SIGNING_SECRET` (`hmac_key_id` = new epoch), while verification accepts `PLAN_SIGNING_SECRET_PREVIOUS` during the `>= 300s` overlap window.
4. **Retire Previous Key:** After `>= 300s` (and `<= 24h`), unset `PLAN_SIGNING_SECRET_PREVIOUS` and re-verify `{{PROJECT_ID}} check-env`.

---

## 3. Append-Only Ledger Chain Verification (`verify_ledger_chain()`)

Verify cryptographic continuity of `data/{{DB_PREFIX}}_ledger.db` (`decision_ledger`) after upgrades, failovers, or security audits:

```bash
# 1. Flush SQLite WAL safely before offline inspection or backup
sqlite3 data/{{DB_PREFIX}}_ledger.db "PRAGMA wal_checkpoint(TRUNCATE);"

# 2. Verify append-only hash chain (genesis prev_entry_hash = '0'*64, hmac_key_id epochs)
python -c "from {{PACKAGE_NAME}}.ledger.store import verify_ledger_chain; print(verify_ledger_chain('data/{{DB_PREFIX}}_ledger.db'))"
```

- **Expected Output:** `OK` / `True` with zero broken `prev_entry_hash` links or `BEFORE UPDATE` / `BEFORE DELETE` trigger tampering.
- **On Mismatch:** Immediately quarantine affected agents in `config/agent_registry.yaml`, preserve `data/{{DB_PREFIX}}_ledger.db*` and `audit_logs/`, and escalate to Security/SRE.

---

## 4. Offline Policy Replay & Shadow Cutover (`replay-policy` & `SHADOW_MODE`)

Validate candidate `policies/*.cedar` changes against historical `decision_ledger` traces (`mode=ro`) before enabling `POLICY_MODE=ENFORCE`:

```bash
# 1. Replay historical decision_ledger traces against candidate Cedar policies (read-only)
{{PROJECT_ID}} replay-policy --ledger data/{{DB_PREFIX}}_ledger.db --policy-dir policies/

# 2. Validate Gate 5 Shadow Mode (logs decisions, confidence, & cost; blocks all external writes -> SHADOW_AUDIT_ONLY)
SHADOW_MODE=true POLICY_MODE=ENFORCE python scripts/verify_skeleton.py
```

- **Production Guardrail:** `POLICY_MODE=LOG_ONLY` is strictly forbidden in `ENVIRONMENT=production`; always promote via `SHADOW_MODE=true` -> `SHADOW_MODE=false` + `POLICY_MODE=ENFORCE`.

---

## 5. Database Backup, Point-in-Time Restore (PITR) & Multi-Region Failover

Execute and verify backups and disaster recovery procedures without breaking `decision_ledger` cryptographic continuity:

1. **SQLite WAL Snapshot Backup:** Flush the write-ahead log (`sqlite3 data/{{DB_PREFIX}}_ledger.db "PRAGMA wal_checkpoint(TRUNCATE);"`) or use SQLite's online `.backup` API before copying `data/{{DB_PREFIX}}_ledger.db` to encrypted, versioned object storage (KMS/AES-256). Never copy `.db` files mid-write without a WAL checkpoint.
2. **Managed Postgres PITR:** Enable continuous WAL archiving with automated base snapshots so Point-in-Time Recovery (PITR) can restore to an exact timestamp or LSN prior to incident onset.
3. **Multi-Region Failover:** Promote the standby read-replica in the secondary region (managed Postgres) or restore the latest verified snapshot plus `audit_logs/` replay (single-writer SQLite), run `{{PROJECT_ID}} check-env`, and confirm `/v1/health` + `/v1/ready` HTTP `200` before shifting DNS/ingress.
4. **Mandatory Post-Restore Validation:** Run `verify_ledger_chain()` (Section 3) and `{{PROJECT_ID}} replay-policy` (Section 4) on the restored database to confirm zero broken `prev_entry_hash` links or trigger tampering before re-enabling `ops-gateway` writes.
