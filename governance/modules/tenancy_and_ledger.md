# Tier-2 Module: Multi-Principal Tenancy & Append-Only Decision Ledger (`tenancy_and_ledger.md`)

> **Loaded on Demand For:** Phases `5.3`, `5.10`, `5.11`, `6.3`, `6.7`, `9.2`, and `9.10` (`v1.9.1` — keeps [`GEMINI.md`](../../GEMINI.md) `<= 240` and [`Enterprise_Blueprint.md`](../../Enterprise_Blueprint.md) `<= 260` lines).

## 1. DB-Backed Multi-Principal Tenancy (`ADV-007`: `api_principals` & `X-Principal-Key`)
1. **Per-Principal Identity Table (`api_principals`):** Provision an `api_principals` SQLite WAL table via `PRAGMA user_version` migration with columns `(principal_id TEXT PRIMARY KEY, key_hash TEXT NOT NULL, tenant_id TEXT NOT NULL CHECK(length(trim(tenant_id)) > 0), role TEXT NOT NULL, is_active INTEGER NOT NULL DEFAULT 1, expires_at_ms INTEGER, created_at_ms INTEGER NOT NULL)`.
   - **Non-Empty `tenant_id` Guard (`FOR-175-09` / `v1.7.6`):** Both DB constraints and runtime auth middleware **MUST** reject empty or whitespace-only `tenant_id` values (`not tenant_id or not tenant_id.strip()`) fail-closed (`HTTP 401`/`403`).
2. **Constant-Time `X-Principal-Key` Authentication, Zero-Stale-Cache & Tenant Binding:**
   - Authenticate callers via `X-Principal-Key` (hashing the presented secret with SHA-256 and comparing against `key_hash` using `hmac.compare_digest()`).
   - Reject revoked (`is_active == 0`), expired (`expires_at_ms IS NOT NULL AND current_time_ms >= expires_at_ms`), or unknown keys fail-closed (`HTTP 401`), and bind `caller_principal` (`principal_id`) and `tenant_id` directly from the verified DB row—never trusting client-supplied `tenant_id`, `requester_id`, or `reviewer_id` headers/body fields on mismatch (`HTTP 403`).
   - **Zero-Stale-Cache Rule (`FOR-174-08` / `v1.7.5`):** Never hold unbounded in-memory caches of `api_principals` lookups—use live SQLite WAL MVCC queries (or `<= 5s` TTL) so `is_active = 0` revocation and `expires_at_ms` rotation take effect immediately.
   - **Tenant-Scoped MCP URI Isolation (`FOR-174-08` / `v1.7.5`):** `resources/read` handlers on `{{MCP_URI_PREFIX}}://` **MUST** reject `..` / NFKC-mismatched URIs and filter strictly by the authenticated `api_principals.tenant_id` (`WHERE tenant_id = ?`), returning `HTTP 403` / JSON-RPC `-32602` on cross-tenant URI mismatch.
   - Shared `MCP_API_KEY` may remain as an optional service/root fallback only when `ALLOW_SHARED_MCP_KEY_FALLBACK=true` (default `false` in multi-tenant production); when `REQUIRE_AUTH=true`, `{{PROJECT_ID}} check-env` verifies at least one active `api_principals` row or explicit bootstrap principal is configured.

## 2. Append-Only Hash-Chained Ledger & Key-Epoch Verification (`ADV-008` / `FOR-171-01`)
1. **Immutable `decision_ledger` Schema & SQLite Abort Triggers:**
   - Every `decision_ledger` row stores `(seq INTEGER PRIMARY KEY AUTOINCREMENT, plan_id TEXT NOT NULL, tenant_id TEXT NOT NULL, canonical_payload TEXT NOT NULL, prev_entry_hash TEXT NOT NULL, entry_hash TEXT NOT NULL, entry_hmac TEXT NOT NULL, hmac_key_id TEXT NOT NULL, created_at_ms INTEGER NOT NULL)`.
   - Enforce database-level immutability with SQLite triggers:
     - `CREATE TRIGGER trg_decision_ledger_no_update BEFORE UPDATE ON decision_ledger BEGIN SELECT RAISE(ABORT, 'decision_ledger is append-only'); END;`
     - `CREATE TRIGGER trg_decision_ledger_no_delete BEFORE DELETE ON decision_ledger BEGIN SELECT RAISE(ABORT, 'decision_ledger is append-only'); END;`
2. **Key-Epoch Separation (`entry_hash` vs. `entry_hmac`):**
   - Compute unkeyed `entry_hash = sha256(prev_entry_hash + ":" + canonical_payload)` so chain continuity across `seq = 1..N` remains 100% verifiable across arbitrary future `PLAN_SIGNING_SECRET` rotations.
   - **Genesis `prev_entry_hash` Sentinel (`FOR-175-09` / `v1.7.6`):** For the genesis row (`seq = 1`, when `SELECT entry_hash FROM decision_ledger ORDER BY seq DESC LIMIT 1` returns `None`), `prev_entry_hash` **MUST** be the 64-character zero sentinel `"0" * 64` (`"0000000000000000000000000000000000000000000000000000000000000000"`). `verify_ledger_chain()` must assert `rows[0].prev_entry_hash == "0" * 64`.
   - Compute keyed `entry_hmac = hmac_sha256(PLAN_SIGNING_SECRET, entry_hash)` and store a non-secret 8-char `hmac_key_id = sha256(PLAN_SIGNING_SECRET)[:8]`.
   - `verify_ledger_chain()` always verifies `entry_hash` continuity across **all** rows (`1..N`), and verifies `entry_hmac` against active `[PLAN_SIGNING_SECRET, PLAN_SIGNING_SECRET_PREVIOUS]` for every row whose `hmac_key_id` matches an active/previous key—preventing false `LEDGER_INTEGRITY_VIOLATION` rollback loops after `PLAN_SIGNING_SECRET_PREVIOUS` is retired.
3. **Atomic Hash-Chain Append (`FileLock` + `BEGIN IMMEDIATE`) (`FOR-174-04` / `v1.7.5`):**
   - Reading the tail `prev_entry_hash` (`SELECT entry_hash FROM decision_ledger ORDER BY seq DESC LIMIT 1`) and executing `INSERT INTO decision_ledger` **MUST** run atomically inside a single `FileLock`-guarded `BEGIN IMMEDIATE` SQLite transaction (`PRAGMA busy_timeout = 5000;`, offloaded via `asyncio.to_thread()`). Phase `6.7` / `7.1` must include a `>= 10` parallel-writer concurrency test verifying zero hash-chain forks.
