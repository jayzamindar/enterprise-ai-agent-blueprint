# Tier-2 Module: Amazon AgentCore & Enterprise Fleet Governance (`agentcore_and_policy.md`)

> **Loaded on Demand For:** Phases `2–7`, `9`, `11`, and `12` (`Task 3.13`, `4.12`, `5.12`, `11.6` — keeps `GEMINI.md <= 240` and `Enterprise_Blueprint.md <= 260` lines).

## 1. Externalized Cedar Policy-as-Code at MCP Gateway (`Task 4.12`)
1. **Decoupled Policy Evaluation (`policies/*.cedar`):** Authorization for every MCP tool invocation, A2A delegation, and high-risk action **MUST** be externalized into declarative `policies/*.cedar` files rather than hardcoded inside LLM prompts or agent Python branches.
2. **Deterministic Gateway Enforcement (`cedarpy` + Fail-Closed Fallback):**
   - Before any MCP tool executes (`tools/call`), the MCP Gateway evaluates `(principal, action, resource, context)` against `policies/*.cedar` using `cedarpy` (or a pure-Python deterministic fail-closed evaluator when `cedarpy` is unavailable in minimal runtimes).
   - Enforce **`default-deny`** and **`forbid-wins`** semantics: any matching `forbid` rule overrides all `permit` rules and raises `HTTP 403` / JSON-RPC `-32603` (`POLICY_FORBIDDEN`), recording the policy ID and `policy_version_hash` in `decision_ledger`.
3. **High-Risk & `policy_version_hash` Binding:**
   - Explicitly forbid `Risk >= 3` or state-mutating (`write` / `delete` / `terminate`) actions unless the authenticated principal's claims (`api_principals.role`, `tenant_id`), `hitl_checkpoints` approval state, and active `policy_version_hash` all match the request context.

## 2. Progressive Tool Disclosure (Anti-Context Bloat) (`Task 5.12`)
1. **MCP Gateway Tool-Discovery Router:** Never dump the full catalog of MCP tool JSON schemas into the LLM system prompt when the tool registry exceeds `3` tools.
2. **Hybrid Tool Indexing (`SQLite FTS5` + Cosine Similarity):**
   - Index registered MCP tool names, descriptions, and capability tags in `SQLite FTS5` + normalized embedding vectors (within the `{{MAX_MEMORY_MB}}MB` RAM ceiling).
   - On each reasoning turn, retrieve and inject only the **top `K = 2..3`** relevant tool schemas (respecting the caller's `agent_registry.yaml` allowlist and Cedar `permit` scope) into `responseSchema` / tool definitions—cutting prompt token bloat and tool-selection hallucinations.

## 3. Stateful Multi-Turn & Bidirectional Tool-Output Guardrails (`Task 3.13`)
1. **Bidirectional Payload Inspection:** Guardrails apply not only to ingress user/telemetry inputs, but **bidirectionally** to both:
   - **Multi-turn sliding-window history** (detecting gradual multi-turn jailbreak drift across conversation turns), and
   - **MCP / RAG / Databricks tool return payloads** before tool outputs re-enter the LLM reasoning loop.
2. **Mandatory Tool-Output Sanitization Pipeline:**
   - Apply Unicode `NFKC` normalization and case-insensitive (`re.IGNORECASE`) indirect prompt-injection scanning on every tool return payload (quarantining payloads containing instruction-override patterns, hidden system delimiters, or unauthorized tool-call directives).
   - Wrap sanitized tool outputs in `<untrusted_telemetry_data>` delimiters before passing them back to the model.
   - Run PII / secret exfiltration redaction (e.g., AWS keys, JWTs, `X-Principal-Key`, SSNs, emails) on tool outputs before model context injection and JSONL audit logging.

## 4. Governed Agent & MCP Registry with Kill-Switch Quarantine (`Task 5.12`)
1. **Declarative Fleet Registry (`config/agent_registry.yaml`):** Maintain a version-controlled `config/agent_registry.yaml` (optionally mirrored in SQLite WAL or Databricks Unity Catalog) declaring every registered agent and MCP server:
   - `agent_id`, `tenant_scope`, `allowed_action_types` (`ActionType` Enum allowlist), `allowed_mcp_tools`, `allowed_a2a_targets`, `max_risk_tier` (`1–5`), and `status: ACTIVE | QUARANTINED`.
2. **Fail-Closed Runtime Kill-Switch:**
   - Check `agent_registry.yaml` (reloaded deterministically with zero stale cache, `<= 5s` TTL or mtime check) on every ingress and egress call (`MCP`, `A2A`, and CLI/API dispatch).
   - If `status == QUARANTINED` or an agent attempts an undeclared tool, A2A peer, or risk tier above `max_risk_tier`, fail closed immediately (`HTTP 403` / `AGENT_QUARANTINED`) **without redeploying code**.

## 5. Correlated Cross-Tier OpenTelemetry & CI Eval Regression Gate (`Task 11.6`)
1. **End-to-End W3C Trace & Session Propagation:**
   - Propagate W3C `traceparent` headers and a correlation `session_id` across every boundary: Tier-1 Orchestrator / A2A (`/.well-known/agent.json`, `/v1/a2a/tasks`) -> MCP Gateway (`Cedar` check + tool router) -> Tier-2 MCP / Databricks SQL calls -> `decision_ledger`.
   - Emit structured span attributes (`session_id`, `agent_id`, `tenant_id`, `policy_version_hash`, `cedar_decision`, `selected_tools_count`) via `src/{{PACKAGE_NAME}}/observability.py`.
2. **Zero-Tolerance CI Eval Regression Gate (`evals/golden_cases.json`):**
   - CI (`tests/` + `ScriptedAnswerLLM`) **MUST** fail the build if `pass_rate < 1.0` or `trajectory_accuracy < 1.0` across `evals/golden_cases.json` (including Cedar `forbid-wins` denials, tool-output indirect prompt-injection quarantines, and `QUARANTINED` agent kill-switch rejections).

## 6. `POLICY_MODE=ENFORCE | LOG_ONLY` Shadow Mode & Offline Trace Replay (`Task 11.7`)
1. **Shadow Mode Safety Guard:** Support `POLICY_MODE=ENFORCE | LOG_ONLY` (default `ENFORCE`) for non-production Cedar policy rollouts, logging would-be `POLICY_FORBIDDEN` decisions with `policy_version_hash` to `decision_ledger`. **Fail-Closed Production Rule:** If `ENVIRONMENT=production` and `POLICY_MODE=LOG_ONLY`, fail closed at startup (`RuntimeError` in `check-env`) so Cedar enforcement is never silently disabled in production.
2. **Offline `decision_ledger` Trace-Replay CLI:** Provide an offline CLI (`{{PROJECT_ID}} replay-policy --policy-file <path>`) opening `decision_ledger` strictly read-only (`mode=ro`) to evaluate historical decisions against candidate `policies/*.cedar` rules without mutating production ledger rows.

## 7. Two-Stage HITL Lifecycle (`24h` Review Queue + `<= 300s` Execution Token) (`Task 4.10`)
1. **Review-Queue Wait Window (`24h` TTL):** `PENDING_APPROVAL` rows in `hitl_checkpoints` may remain queued for human triage up to `HITL_QUEUE_TTL_SEC=86400` (`24h`) before transitioning automatically to `EXPIRED_VOIDED` (never auto-approved).
2. **Execution / Resume Token Window (`<= 300s` TTL):** Upon human approval via `POST /v1/plans/{plan_id}/resume`, the issued single-use `approval_token` and re-sealed `execution_payload` / `plan_signature` continue to enforce the strict `<= 300s` anti-replay TTL (`current_time >= expires_at`) per [`security_and_hitl.md`](security_and_hitl.md).
3. **`REJECTED_WITH_FEEDBACK` Revision Loop:** Reviewers may reject with structured feedback (`REJECTED_WITH_FEEDBACK`), invalidating any prior `approval_token_hash`, appending a `decision_ledger` row, and routing to a specialist revision loop capped at `MAX_HITL_REVISIONS=3` before escalating to `ESCALATED_MANUAL_REVIEW`.

## 8. Pre-LLM Financial & PII Masking / Tokenization (`Task 3.14` & `Task 6.8`)
1. **Pre-LLM Tokenization (`pii_token_vault`):** Mask sensitive financial/PII identifiers (e.g., bank accounts → `BANK_ACCT_****4821`, SSNs, tax IDs) *before* LLM prompt assembly, storing reversible mappings only in a tenant-scoped, TTL-bounded (`<= 3600s`) SQLite WAL `pii_token_vault` (never logged in plaintext to JSONL or `decision_ledger`).
2. **Authorized `ops-gateway` Re-Hydration:** Re-hydrate tokenized identifiers *exclusively* inside `ops-gateway` immediately prior to downstream tool execution **after** `GuardrailEngine` validation and Cedar `ALLOW`.

## 9. Pre-Generation Reranker Threshold & `RAG_INSUFFICIENT_EVIDENCE` (`Task 3.14`)
1. **Pre-LLM Evidence Gate:** Require retrieved chunks to carry structured `[doc_id:section:chunk_hash]` provenance and meet `RERANKER_MIN_SCORE` (default `0.65`). If retrieved context is empty or scores below threshold, fail closed *before* LLM generation with `quarantined=True`, `quarantine_reason="RAG_INSUFFICIENT_EVIDENCE"`, escalating instead of guessing.
2. **Sequential Pairing with Post-Generation `UNGROUNDED_CITATION`:** Responses passing the pre-LLM gate must still pass post-generation `CitationSpan` verification (`UNGROUNDED_CITATION`) per [`rag_and_memory.md`](rag_and_memory.md).
