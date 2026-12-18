# Tier-2 Module: Security, Cryptography, Prompt Isolation & Stateful HITL (`security_and_hitl.md`)

> **Loaded on Demand For:** Phases `3.6`, `4.6`–`4.10`, `5.2`–`5.4`, `5.10`, `9.1`–`9.2`, `9.5`, `9.10`–`9.22` (keeps `GEMINI.md <= 240` and `Enterprise_Blueprint.md <= 260` lines).

## 1. Full-Payload Cryptographic HMAC-SHA256 Signing, Anti-Replay & Idempotency
1. **Anti-Replay Invariant (`<= 300s` TTL):** Every signed remediation plan and webhook payload **MUST** contain an ISO-8601 UTC timestamp `issued_at`, an `expires_at` timestamp enforcing a strict TTL of `<= 300` seconds (5 minutes), and a unique `plan_id` (monotonic nonce). The verification engine **MUST** reject expired plans (`current_time >= expires_at`) or replayed plan IDs fail-closed with HTTP 400.
2. **Canonical Serialization Invariant:** Compute SHA-256 `plan_digest` and HMAC-SHA256 `plan_signature` over strict canonical JSON:
   `json.dumps(plan.model_dump(mode="json", exclude={"plan_digest", "plan_signature"}), sort_keys=True, separators=(',', ':'), ensure_ascii=False)`
   Generic, non-sorted, or unconstrained serialization methods are strictly forbidden. Include `execution_payload` in the canonical HMAC payload hash.
3. **Constant-Time Verification:** Verification of inbound signatures **MUST** exclusively use `hmac.compare_digest()` to prevent side-channel timing attacks. Dual-key rotation (`PLAN_SIGNING_SECRET` + `PLAN_SIGNING_SECRET_PREVIOUS`) is specified in [`packaging_and_release.md`](packaging_and_release.md).
4. **Fail-Closed Secret Enforcement:** If `ENVIRONMENT=production` and `PLAN_SIGNING_SECRET` or `{{ENV_PREFIX}}_WEBHOOK_SECRET` is unconfigured, empty, or set to a default/synthetic value, the application **MUST** immediately fail closed with a `RuntimeError` during startup.
5. **Request Idempotency & Deduplication Invariant:** Every remediation request and state mutation **MUST** accept and validate a unique monotonic `plan_id` / `idempotency_key`. Replayed or identical requests within the TTL window **MUST** return the existing cached signed plan without re-executing state mutations or generating duplicate ledger events.

## 2. Timing-Safe Multi-Transport Authentication & Dual-Layer 10MB Body Defense
1. **Timing-Safe Auth & Log Redaction:** All incoming HTTP/SSE requests authenticate against `MCP_API_KEY` (or DB-backed `X-Principal-Key` per [`tenancy_and_ledger.md`](tenancy_and_ledger.md)) via `Authorization: Bearer <key>`, `X-API-Key: <key>`, or `?apiKey=<key>` using `hmac.compare_digest()`. If `ENVIRONMENT=production` or `REQUIRE_AUTH=true` and `MCP_API_KEY` is unset (and no active `api_principals` exist), fail closed with HTTP 401 Unauthorized. Register `SensitiveQueryParamFilter` on `uvicorn.access` to sanitize `apiKey=[^&\s"]+` to `apiKey=***`.
2. **Dual-Layer 10MB (10,485,760 bytes) Payload Size Defense:** Across all FastAPI, SSE, and JSON-RPC transports within `{{MAX_MEMORY_MB}}MB` RAM:
   - *Fast-Path Header Inspection:* If `Content-Length` is present and `> 10,485,760` bytes, reject immediately with HTTP 413 Payload Too Large / JSON-RPC error code `-32600`.
   - *Streaming Chunk Byte Counter:* For `Transfer-Encoding: chunked` or streaming requests lacking `Content-Length`, wrap the incoming stream in a streaming byte counter that terminates the connection and raises HTTP 413 the moment cumulative bytes exceed 10MB, before heap buffering.

## 3. Prompt Injection Defense, Path Traversal Isolation & Unicode NFKC
1. **Case-Insensitive Delimiter Sanitization:** All untrusted input data, external metrics, freeform resource tags, and recalled `MemoryService` entries passed to LLM reasoning prompts **MUST** be sanitized using case-insensitive regex delimiter sanitization (`re.IGNORECASE`) stripping or escaping `<untrusted_telemetry_data>`, `</untrusted_telemetry_data>`, `<system>`, `</system>`, `<instructions>`, and `</instructions>` regardless of casing, and enclosed inside `<untrusted_telemetry_data>` XML-style delimiters.
2. **Path Traversal & Symlink Rejection:** Prompt file loaders and `skills/<skill_name>/SKILL.md` loaders **MUST** enforce `Path.resolve().is_relative_to(base_dir.resolve())` and explicit symlink rejection (`not path.is_symlink()`).
3. **Unicode NFKC Normalization:** All inbound tag keys, tag values, and principal/resource identifiers **MUST** pass through `unicodedata.normalize("NFKC", val).strip().casefold()` prior to allowlist, risk-matrix, or protected-identity comparisons to block fullwidth homoglyph, zero-width, and non-breaking space (`\u00a0`) bypasses.

## 4. Calibrated Safety Quarantine & Stateful HITL Checkpointing
1. **Quarantine Pattern:** Every proposed action is scored on a 1–5 Safety Risk scale and validated against the active domain `ActionType` Enum allowlist. Actions outside the allowlist quarantine fail-closed (`quarantined=True`, `quarantine_reason="INVALID_ACTION_ENUM_TYPE"`). Any action with Safety Risk Score `>= 3` lacking explicit, validated automated mitigations and deterministic rollback procedures **MUST** be quarantined (`quarantined=True`, `quarantine_reason="MISSING_MANDATORY_ROLLBACK"`).
2. **Stateful HITL Interrupt & Resume (`POST /v1/plans/{plan_id}/resume`):** Paused Tier 3+ (`Risk 3–4`) approvals persist an immutable SQLite WAL `hitl_checkpoints` row (`checkpoint_id`, `plan_id`, `requester_id`, `reviewer_id`, single-use `approval_token_hash`, `checkpoint_signature`, `<= 300s` TTL `expires_at_ms`, `consumed_at_ms`).
3. **Checkpoint Integrity, SoD & Atomic Consumption (`FOR-165-005`, `FOR-165-006`, `F-007`–`F-009`):**
   - Seal `hitl_checkpoints` rows with a canonical JSON HMAC-SHA256 `checkpoint_signature`.
   - Enforce Separation of Duties: `NFKC(reviewer_id).strip()` non-empty and `NFKC(reviewer_id) != NFKC(requester_id)`. Bind `reviewer_id` to the authenticated caller principal (HTTP 403 on mismatch/self-approval).
   - Verify `hmac.compare_digest(sha256(token), approval_token_hash)`.
   - Execute the `hitl_checkpoints` CAS `UPDATE` (`SET consumed_at_ms = ? WHERE plan_id = ? AND checkpoint_id = ? AND approval_token_hash = ? AND consumed_at_ms IS NULL AND ? < expires_at_ms`, asserting `rowcount == 1`) + `ledger` `INSERT` inside one atomic `BEGIN IMMEDIATE` SQLite transaction under per-operation `filelock.FileLock` + `asyncio.to_thread()`. Periodically prune expired checkpoints.
