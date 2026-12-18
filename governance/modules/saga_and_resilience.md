# Tier-2 Module: Saga Rollback, Tenant Rate Limiting & Strict Decimal Sandbox (`saga_and_resilience.md`)

> **Loaded on Demand For:** Phases `2`, `4.13`, `5.13`, `6.7`, `7.1`, `9`, and `11` (keeps `GEMINI.md <= 240` and `Enterprise_Blueprint.md <= 260` lines).

## 1. Saga Compensating Rollback Stack & Append-Only Ledger (`Task 4.13`)
1. **Mandatory Mutating `idempotency_key`:** Every state-mutating MCP tool invocation **MUST** supply a deterministic `idempotency_key` (e.g., `f"{saga_id}:{step_index}:{phase}"`) deduplicated per [`security_and_hitl.md`](security_and_hitl.md) so retries never double-execute forward mutations or compensations.
2. **Paired LIFO Compensator Registry:** Every mutating tool registered in `ops-gateway` **MUST** declare a paired deterministic compensating undo tool. As steps `1..N` execute, push `(step_index, compensator_tool, compensator_args)` onto a persisted SQLite WAL `saga_transactions` stack.
3. **LIFO Rollback Execution & Append-Only `decision_ledger`:** If Step `N` fails, times out, or breaches policy, execute registered compensators strictly in reverse LIFO order (`N-1 .. 1`). Preserve `decision_ledger` immutability ([`tenancy_and_ledger.md`](tenancy_and_ledger.md)) by inserting distinct append-only `SAGA_STEP_EXEC` and `SAGA_COMPENSATE` rows—never `UPDATE` or `DELETE` prior rows.
4. **Compensator Failure & Dead-Letter Quarantine:** If any LIFO compensator fails after bounded exponential-backoff retries, fail closed immediately (`quarantined=True`, `quarantine_reason="SAGA_COMPENSATION_FAILED"`), insert a `SAGA_DEAD_LETTER` row into `decision_ledger` / `saga_dead_letters`, and escalate to Tier-5 HITL alerting.

## 2. Per-Tenant / Per-Session Rate Limiting, Step Caps & Circuit Breakers
1. **Token-Bucket Admission Control:** Enforce per-`(tenant_id, session_id)` token-bucket rate limiting at MCP/API ingress (returning HTTP `429 Too Many Requests` / JSON-RPC `-32029` with `Retry-After` on exhaustion).
2. **Max Loop / Step Caps:** Bound autonomous reasoning and tool-calling loops with strict `MAX_AGENT_STEPS` (default `12`) and `MAX_TOOL_CALLS_PER_TURN` (default `6`) ceilings; exceeding either trips fail-closed escalation (`MAX_STEPS_EXCEEDED`).
3. **Downstream Circuit Breakers & Backoff:** Layer `CLOSED` → `OPEN` → `HALF_OPEN` downstream tool/API circuit breakers plus exponential backoff with full jitter cleanly alongside the existing `MAX_SESSION_TOKEN_BUDGET=500_000`, `DAILY_API_COST_LIMIT_USD=10.00`, and `{{MEMORY_WATCH_MB}}MB` RAM breakers in [`evals_and_observability.md`](evals_and_observability.md).

## 3. Strict `Decimal`-Only Math & Pure-Python Verification Sandbox (`Task 4.13`)
1. **Zero-`float` Financial Contracts:** All financial, accounting, currency, variance, and materiality threshold Pydantic v2 models **MUST** use `decimal.Decimal` (`Annotated[Decimal, Field(strict=True)]` or explicit `Decimal` validation rejecting IEEE-754 `float` inputs).
2. **Canonical JSON HMAC & SQLite `TEXT` Precision:** Serialize `Decimal` values as normalized decimal strings (`str(d.normalize())` or fixed-scale `.quantize(...)`) inside canonical JSON HMAC payloads and store financial amounts in SQLite `TEXT` columns (never `REAL`) so `plan_digest` / `plan_signature` verification never suffers floating-point drift.
3. **Pure-Python Verification Sandbox MCP Tool:** Expose a deterministic, zero-`eval()` / zero-`exec()` verification sandbox MCP tool (e.g., `verify_double_entry_balance`) asserting `SUM(debits) == SUM(credits)` with exact `Decimal("0.00")` tolerance (and materiality/variance checks), returning structured pass/fail receipts before any `ops-gateway` posting.
