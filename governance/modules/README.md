# Tier-2 Modular Governance Extensions (`governance/modules/`)

> **Purpose:** Keep Tier-1 [`GEMINI.md`](../../GEMINI.md) (`<= 240` lines) and [`Enterprise_Blueprint.md`](../../Enterprise_Blueprint.md) (`<= 260` lines) lean, high-signal, and token-efficient via a **True 2-Tier Hub-and-Spoke Architecture**.

## How Tier-2 Modular Routing Works
1. **Tier 1 — Thin Constitutional Kernel (`GEMINI.md`, `Enterprise_Blueprint.md`, `CLAUDE.md`, `.cursorrules`):** Holds `[PROJECT_CONFIGURATION]`, `Phase -1` gate, `v1.4.0` operational modes, core role/TDD/UTF-8 standards, the All-Files Propagation & Anti-Laziness Guardrail, 5-Part Handoff Protocol, and the **Mandatory Tier-2 Module & Domain Routing Table**.
2. **Tier 2 — Specialized Governance Modules (`governance/modules/*.md`, Zero Line Limits):** Deep specifications for security/HITL, RAG/memory/cache, MCP/A2A/concurrency, evals/observability, packaging/CI/CD, tenancy/ledger, AgentCore/Cedar policy, and optional Databricks.
3. **Pluggable Domain Packs (`governance/domains/*.md`):** Isolates `[DOMAIN REFERENCE: CLOUD FINOPS]` in [`../domains/finops_reference.md`](../domains/finops_reference.md) so `Phase -1` swaps one domain pack instead of editing core constitutions.
4. **Zero-Amnesia Discovery:** Every module in `governance/modules/` and pack in `governance/domains/` **MUST** be routed in `GEMINI.md` and indexed in [`PROJECT_MAP.md`](../../PROJECT_MAP.md) (`< 60` lines), enforced by `python init_project.py --check-template`.

## Registered Tier-2 Modules (`governance/modules/`)
- [`security_and_hitl.md`](security_and_hitl.md) — Canonical JSON HMAC-SHA256, `<=300s` anti-replay, `idempotency_key`, timing-safe auth, 10MB streaming body cap, `<untrusted_telemetry_data>` `re.IGNORECASE`, path/symlink guards, NFKC, and stateful HITL `hitl_checkpoints` CAS + SoD.
- [`rag_and_memory.md`](rag_and_memory.md) — Context compaction, Hybrid Retrieval (`SQLite FTS5` + RRF `k=60`, `UNGROUNDED_CITATION`), `MemoryService` (`tenant_id`, TTL=90d), and `(tenant_id, embedding_model_id, policy_version_hash)` semantic cache (`Risk >= 3` bypass, RAM caps).
- [`mcp_and_concurrency.md`](mcp_and_concurrency.md) — Dual-transport MCP (`stdio` UTF-8/`BrokenPipeError` + SSE `/v1/`/`SSE_DRAIN_TIMEOUT_SEC`), optional A2A (SSRF/cycle defense), SQLite WAL MVCC + per-op `FileLock` + `asyncio.to_thread()` + `PRAGMA user_version`, and POSIX `RLIMIT_DATA` + RSS.
- [`evals_and_observability.md`](evals_and_observability.md) — OpenAPI 3.0 `ALLOWED_GEMINI_FIELDS`, 3-tier cascade + token/cost/RAM circuit breakers, `ScriptedAnswerLLM` trajectory evals + parallel grids + 1–5 Judge, `skills/<name>/SKILL.md`, `audit_logs/` quotas, and OpenTelemetry Four Golden Signals.
- [`packaging_and_release.md`](packaging_and_release.md) — 40-char SHA-pinned CI/CD, OIDC `permissions:`, `cosign` SBOM attestation, `check-env`, dual-key rotation, `--tmpfs uid=10001,gid=10001`, and `v1.0.0 -> v1.x.y` upgrade/rollback.
- [`tenancy_and_ledger.md`](tenancy_and_ledger.md) — `ADV-007` DB-backed `api_principals` (`X-Principal-Key`) tenancy and `ADV-008` append-only hash-chained `decision_ledger` (`BEFORE UPDATE`/`DELETE` abort triggers + `hmac_key_id` key-epoch verification).
- [`databricks.md`](databricks.md) — Optional Tier-2 Databricks governance: Unity Catalog `catalog.schema.table` allowlisting, read-only SQL warehouse/Spark boundaries, OAuth M2M/`DATABRICKS_TOKEN` hygiene, parameterized SQL, and bounded row/token caps.
- [`agentcore_and_policy.md`](agentcore_and_policy.md) — Amazon AgentCore & enterprise fleet governance: externalized `policies/*.cedar` (`default-deny`, `forbid-wins`), Progressive Tool Disclosure (`K=2..3`), bidirectional tool-output guardrails, `config/agent_registry.yaml` (`ACTIVE` | `QUARANTINED` kill-switch), W3C `traceparent` + `session_id` OTel tracing, and zero-tolerance CI eval gate (`pass_rate == 1.0`).

## Registered Pluggable Domain Packs (`governance/domains/`)
- [`../domains/finops_reference.md`](../domains/finops_reference.md) — `[DOMAIN REFERENCE: CLOUD FINOPS]` `ActionType` Enum, deterministic AWS IAM/CLI/rollback templates, safety floors, and `CatalogNotFoundError`.
