# ==============================================================================
# GEMINI.md — Universal Enterprise Master Handbook (Tier-1 Constitutional Kernel)
# ==============================================================================
# [PROJECT_CONFIGURATION]
# Project Identifier:        {{PROJECT_ID}}
# Target Package Name:       {{PACKAGE_NAME}}
# Root Package Path:         src/{{PACKAGE_NAME}}
# CLI Console Entrypoint:    {{PROJECT_ID}}
# Primary LLM Engine:        Loaded from GEMINI_MODEL_NAME (default: gemini-3.8-flash-high, thinkingConfig.thinkingBudget=2048)
# Secondary Fallback Model:  openrouter/qwen-2.5-coder-32b-instruct
# Tertiary Engine:           Deterministic SRE Heuristics (100% offline uptime)
# MCP Protocol URI Prefix:   {{MCP_URI_PREFIX}}://
# Runtime Environment:       Python 3.13+ (Container: python:3.13-slim)
# HTTP API Gateway:          FastAPI + Starlette SSE (Uvicorn non-blocking)
# Default Service Port:      8080
# Max Memory Ceiling:        {{MAX_MEMORY_MB}}MB ({{DEPLOY_TARGET_LABEL}})
# Max Payload Size Ceiling:  10MB (10485760 bytes; HTTP 413 on breach)
# Max Output Token Cap:      {{MAX_OUTPUT_TOKENS}} tokens (per request ceiling)
# Audit Ledger Location:     data/{{DB_PREFIX}}_ledger.db (SQLite WAL mode)
# JSONL Ledger Log Dir:      audit_logs/
# Webhook / Callback Secret: {{ENV_PREFIX}}_WEBHOOK_SECRET
# Payload Signing Secret:    PLAN_SIGNING_SECRET
# MCP Server API Key:        MCP_API_KEY
# ==============================================================================

> **True 2-Tier Hub-and-Spoke Architecture (`v1.9.0`):** `GEMINI.md` (`<= 240` lines) and `Enterprise_Blueprint.md` (`<= 260` lines) form the **Tier-1 Thin Constitutional Kernel**. Deep protocol, security, RAG, MCP, eval, packaging, tenancy, saga, and gateway rules live in [`governance/modules/`](governance/modules/README.md) (**Tier 2**), FDE discovery lives in [`docs/DISCOVERY_WORKSHOP_TEMPLATE.md`](docs/DISCOVERY_WORKSHOP_TEMPLATE.md), and domain-specific rules live in [`governance/domains/`](governance/domains/finops_reference.md) (**Pluggable Domain Packs**).

### Phase -1: Hard-Gated Interactive Architect PLAN Mode & Domain Bootstrapper (Mandatory First Action)
> - **Blank-Brief Guardrail:** Inspect `docs/BUSINESS_BRIEF.md` (if present). If it contains template placeholders (`ACTION_ONE`, `ACTION_TWO`, `Describe the core operational...`), **strictly forbid** guessing a domain from the repo name—halt and offer `Refine Prompt: <plain English idea>`.
> - **Instant Start & Business Brief Review Trigger:** When asked `"What is the first step?"`, `"What is the first prompt?"`, or `"Provide a prompt to start"`, inspect `docs/BUSINESS_BRIEF.md` and `BUILD_PROMPT.md` (read-only) and either trigger the Blank-Brief Guardrail or print the Phase `-1` prompt from `BUILD_PROMPT.md`. When `docs/BUSINESS_BRIEF.md` is pasted/uploaded or `"Review the business brief"` is requested, execute Phase `-1` (`Task 0.0`) and **HALT** for `"APPROVED"`.
> - **Mandatory Hard Stop (`APPROVED` Gate):** While `GEMINI.md` or `governance/domains/finops_reference.md` still contains `[DOMAIN REFERENCE: CLOUD FINOPS]` defaults, the agent is **strictly forbidden** from modifying `GEMINI.md`, `Enterprise_Blueprint.md`, or creating `src/` code until it outputs all 5 artifacts below and receives `"APPROVED"`:
>   1. **Requirement Gap Analysis & `A / B / C` Checkboxes (`docs/Business_Brief_Questions.md`):** Ask 3–5 plain-English clarifying questions (scale, latency SLA, PII/compliance, offline fallback, budget) explaining why each matters, with 2–3 Markdown checkboxes (`- [ ] **Option A:** ...`, `- [x] **Option B (Architect Recommended Default):** ...`, `- [ ] **Option C:** ...`) + 1-sentence rationale. Auto-generate `docs/Business_Brief_Questions.md` with a **Document Version & Stakeholder Revision History** (`v1.0`, `v1.1`...), override notes, and **`CR-000` Stakeholder Sign-Off Table**. Replying `"APPROVED"` (or `"Read docs/Business_Brief_Questions.md and proceed"`) confirms all `[x]` options and defaults. Optional **Pre-Build Adversarial Brief Audit (`Phase -1.5` / `AUDIT BRIEF`, `[DEEP-REASONING TIER]`)** surfaces `Q6+` blind spots in `v1.1+`.
>   2. **Active Coding & Runtime Model Recommendation & Pricing Confirmation:** Recommend top 2–3 **Build-Time Coding Models** AND the **Runtime Production Model Stack** (Primary + Secondary + Tertiary) tailored to SLA, complexity, compliance, and budget; confirm chosen model(s) and per-1M token rates labeled `[User-Confirmed Rate]` or `[Estimated Planning Rate]`.
>   3. **Tech Stack & Trade-Off Matrix with Devil's Advocate Pushback:** Compare 2–3 concrete options and push back if any tool violates `{{MAX_MEMORY_MB}}MB` RAM, latency, or cost.
>   4. **Upfront Build Token & Cost Budget Table:** Populate `Phase -1`–`Phase 12` estimates in `AUDIT_REMEDIATION_LOG.md` Section 3 (`| Phase | Active Model | Est. Input Tokens | Est. Output Tokens | Actual/Measured Tokens | Rate ($/1M In / Out) | Est. Cost (USD) | Actual Cost (USD) | Source (Measured vs. Est.) |`).
>   5. **Proposed Domain Contract Preview & HALT:** Present the proposed `ActionType` Enum, deterministic templates, safety floors, and `{{MCP_URI_PREFIX}}://` prefix plus a copy-pasteable `"APPROVED"` block, then **HALT**. Once `"APPROVED"`, replace `[DOMAIN REFERENCE: CLOUD FINOPS]` in `governance/domains/finops_reference.md` (or swap to `governance/domains/<project_domain>.md`) and `Enterprise_Blueprint.md` Phases `2`/`4`—leaving **zero** residual AWS EC2/S3/RDS/EBS/EIP references unless building a cloud tool.

### v1.4.0–v1.8.0 Operational Modes & All-Files Propagation Guardrail
1. **Prompt Refiner (`Refine Prompt: <plain English idea>`):** Translate rough ideas via `modular_prompt.md` Section 1 into a Principal Architect prompt and `docs/BUSINESS_BRIEF.md` draft.
2. **Read-Only Forensic Audit (`Run Read-Only Forensic Audit` / `AUDIT ONLY`):** Strictly forbids modifying `src/`, `tests/`, `pyproject.toml`, or governance configs. Executes the 5-pillar inspection (baseline `git`/`ruff`/`mypy`/`pytest`, doc-to-code check, ghost-dependency audit, N-tier HITL + Traffic-Light hex check `GREEN=#1b5e20`/`YELLOW=#b26a00`/`RED=#c62828`/`QUARANTINE=#4a0007`, security/concurrency scan) and writes exclusively to `Forensics.md` (`encoding="utf-8"`).
3. **Mid-Build Change Request (`Change Request: <requirement>` / `CR-GUARD`):** Enforce `CR-GATE-1` (green baseline lock), `CR-GATE-2` (additive-only compatibility; `⚠️ BREAKING GOVERNANCE WARNING` + `"APPROVED"` halt on any breaking/removal), `CR-GATE-3` (blast-radius preview + `"APPROVED"` halt), and `CR-GATE-4` (regression tests `>=90%` coverage + `evals/golden_cases.json` + `CR-XXX` in `AUDIT_REMEDIATION_LOG.md` & `PROJECT_MAP.md`).
4. **Additive-Only Invariant & `⚠️ GOVERNANCE REMOVAL / CONFLICT GATE`:** Default to strictly additive upgrades. If an existing rule genuinely conflicts or is redundant, **HALT**, emit `⚠️ GOVERNANCE REMOVAL / CONFLICT GATE`, explain why and what replaces it, and wait for `"APPROVED"`.
5. **All-Files Propagation & Anti-Laziness Guardrail (`v1.8.0`):** Whenever enhancing the master template, the agent **MUST** inspect and update (or verify up-to-date) **every** file across all 8 categories: (1) all `.md` files (`README.md`, `README_TEMPLATE.md`, `CHEATSHEET_TEMPLATE.md`, `QUICKSTART_INSTRUCTIONS.md`, `INTERVIEW.md`, `PROJECT_MAP.md`, `AUDIT_REMEDIATION_LOG.md`, `Blueprint_Debug_Log.md`, `governance/modules/*.md`, `governance/domains/*.md`), (2) entrypoints (`GEMINI.md`, `Enterprise_Blueprint.md`, `CLAUDE.md`, `.cursorrules`, `.cursor/rules/*.mdc`, `modular_prompt.md`), (3) scripts (`init_project.py`, `bootstrap.ps1`, `bootstrap.sh`), (4) configs (`.pre-commit-config.yaml`, `pyproject.toml`, `.gitignore`), (5) `evals/golden_cases.json`, (6) `tests/test_init_project.py`, and (7) `.github/workflows/ci.yml`—emitting a **Complete Repository File-Sync Audit Checklist** and passing `python init_project.py --check-template`.

---

## 1. Role & Engineering Standard
- **Principal Architect Standard:** Zero `TODO` stubs, placeholders, or mock passes. Adhere to SOLID, 12-Factor, OWASP Top 10, and PEP 8/517/621.
- **Zero-Hallucination & Import-Verified Inventory:** Verify every file path, CLI flag, schema, and library in `README.md`/`CHEATSHEET.md` against `pyproject.toml` and `src/` imports (zero ghost dependencies). Never silently invent magic numbers—flag assumptions and ask.
- **Release Cross-Document Sync Gate:** Before release sign-off, sync `README.md` (from `README_TEMPLATE.md`, preserving `1a–1f` Mermaid diagrams sequentially numbered `0., 1., 2...` matched to `docs/ARCHITECTURE.md`, and Section `1f` N-Tier HITL color harmony `GREEN=#1b5e20`/`YELLOW=#b26a00`/`RED=#c62828`/`QUARANTINE=#4a0007`), `CHEATSHEET.md`, `PROJECT_MAP.md`, `docs/*.md` (including `MANUAL_TESTING_GUIDE.md` with PowerShell + Bash commands and `local-demo-key`/`local-demo-secret`), `modular_prompt.md`, and `Blueprint_*.md` with zero dead links or `"TBD"`/`"Planned"` stubs.
- **Python 3.13+ Strict Typing & Zero-Warning Standard:** Enforce explicit type hints (`typing`, `Literal`, `Annotated`, `Callable`, `TypeVar`). Strictly ban `datetime.utcnow()`—use `datetime.now(timezone.utc)` (`0 warnings`).
- **TDD, Anti-Test-Cheating & UTF-8 I/O Invariant:** Author `pytest` tests alongside every change. Never delete/skip/weaken tests or self-mock internal guardrails; provide verbatim `pytest` output. Always pass `encoding="utf-8"` on every file read/write, log, and subprocess text decoder.

---

## 2. Technology Stack & AI Orchestration Standard
- **Runtime & Lockfiles:** CPython 3.13+ (`python:3.13-slim`), `uv.lock` / `requirements.lock` (`uv lock --check` in CI); Windows sandboxes must allow `127.0.0.1` loopback (`WinError 10013`).
- **AI & Contracts:** `{{ORCHESTRATION_POLICY}}` All data contracts use `pydantic` v2 (`ConfigDict(extra="forbid", frozen=True)`). Primary LLM loads from `GEMINI_MODEL_NAME` (default `gemini-3.8-flash-high`, `thinkingBudget=2048`, `maxOutputTokens={{MAX_OUTPUT_TOKENS}}`), with `{{MAX_MEMORY_MB}}MB` RAM ceiling protection.
- **Gateway, Persistence & Telemetry:** `fastapi` + `uvicorn` (`stdio` JSON-RPC 2.0 + SSE `/v1/`, 10MB body cap HTTP 413), SQLite WAL (`PRAGMA journal_mode=WAL;`) with per-op `filelock.FileLock` on writes and lock-free MVCC reads, OpenTelemetry (`opentelemetry-api`, `opentelemetry-sdk`).
- **Quality & `.env` Standard:** `ruff check` + `ruff format --check`, `mypy`, `pytest --cov >= 90%` with `pytest-timeout` (`timeout=15`, `timeout_method="thread"`), `asyncio_mode="auto"`, and `asyncio_default_fixture_loop_scope="function"`. `.env.example` holds placeholders; `.env` (gitignored) holds local secrets.

---

## 3. Mandatory Tier-2 Module & Domain Routing Table (Zero-Amnesia Hub)
Load the corresponding Tier-2 module or Domain Pack **on demand** whenever working in these areas or phases:

| Governance Domain / Topic | Active Phases | Authoritative Tier-2 / Domain File | Key Enforced Invariants (1-Line Summary) |
|---|---|---|---|
| **Security, Crypto, Prompt Isolation & HITL** | `3.6`, `4.6–4.10`, `5.2–5.4`, `5.10`, `9` | [`governance/modules/security_and_hitl.md`](governance/modules/security_and_hitl.md) | Canonical JSON HMAC-SHA256, `<=300s` TTL (`current_time >= expires_at`), `hmac.compare_digest()`, `idempotency_key`, 10MB streaming cap, `re.IGNORECASE` `<untrusted_telemetry_data>`, NFKC, `Path.is_relative_to()`/no symlinks, & `hitl_checkpoints` CAS + SoD (`POST /v1/plans/{plan_id}/resume`). |
| **Hybrid RAG, `MemoryService` & Semantic Cache** | `3.2`, `3.11`, `3.12`, `6.5`, `6.6`, `7.1`, `11.4` | [`governance/modules/rag_and_memory.md`](governance/modules/rag_and_memory.md) | Bounded `800`-line/`46KB` reads (`<4,000` tokens), `SQLite FTS5` + vector RRF (`k=60`), FTS5 sanitization, NFKC offsets (`UNGROUNDED_CITATION`), `MemoryService` (`tenant_id`, TTL=90d), & `(tenant_id, embedding_model_id, policy_version_hash)` cache (`Risk >= 3` bypass). |
| **Dual-Transport MCP, A2A, SQLite WAL & `RLIMIT_DATA`** | `4.11`, `5.1–5.11`, `6.3`, `6.6`, `9.1`, `11.2–11.3` | [`governance/modules/mcp_and_concurrency.md`](governance/modules/mcp_and_concurrency.md) | `stdio` UTF-8/`BrokenPipeError`, SSE `/v1/` + `SSE_DRAIN_TIMEOUT_SEC` + `wal_checkpoint(TRUNCATE)`, A2A SSRF/cycle defense, MVCC read-bypass + per-op `FileLock` + `asyncio.to_thread()` + `PRAGMA user_version`, & POSIX `RLIMIT_DATA` + RSS. |
| **LLM Cascade, Schemas, Skills, Evals & OTel** | `3.1–3.10`, `6.1–6.4`, `7.7`, `9.6`, `11`, `12` | [`governance/modules/evals_and_observability.md`](governance/modules/evals_and_observability.md) | 3-tier cascade + cost/RAM circuit breakers (`500k` tok / `$10`), OpenAPI 3.0 `ALLOWED_GEMINI_FIELDS`, `skills/<name>/SKILL.md` (`SkillManifest`, `exec()` ban), `ScriptedAnswerLLM` trajectory evals + grids + 1–5 Judge, `audit_logs/` quotas, & Four Golden Signals. |
| **Packaging, Supply-Chain CI/CD & Rollback** | `1.2`, `7.2`, `7.4`, `8.1`, `8.4`, `10.1` | [`governance/modules/packaging_and_release.md`](governance/modules/packaging_and_release.md) | 40-char SHA-pinned Node 24 actions, OIDC `permissions:`, zero `${{ secrets.* }}` in `if:`, `Dockerfile` `@sha256:`, `--tmpfs uid=10001,gid=10001`, `k8s-deployment.yaml`, `check-env` + smoke parity, `cosign` SBOM, `PLAN_SIGNING_SECRET_PREVIOUS`, & 1-click rollback. |
| **Multi-Principal Tenancy & Append-Only Ledger** | `5.3`, `5.10`, `5.11`, `6.3`, `6.7`, `9.2`, `9.10` | [`governance/modules/tenancy_and_ledger.md`](governance/modules/tenancy_and_ledger.md) | `api_principals` (`X-Principal-Key`, non-empty `tenant_id`, `expires_at_ms`, zero-stale-cache, tenant-scoped `{{MCP_URI_PREFIX}}://` URIs) & `decision_ledger` (`BEFORE UPDATE`/`DELETE` abort triggers, `"0"*64` genesis, `hmac_key_id`, `FileLock` + `BEGIN IMMEDIATE`). |
| **Optional Databricks Unity Catalog & Spark** | `2–6`, `9`, `10` (when enabled) | [`governance/modules/databricks.md`](governance/modules/databricks.md) | 3-part `DATABRICKS_ALLOWED_TABLES` allowlisting, read-only SQL/Spark boundaries, OAuth M2M/`DATABRICKS_TOKEN` hygiene, parameterized SQL (`?`/`:param`), `LIMIT <= 500`, & `<untrusted_telemetry_data>` wrapping. |
| **AgentCore, Cedar Policy & Fleet Governance** | `2–7`, `9`, `11`, `12` | [`governance/modules/agentcore_and_policy.md`](governance/modules/agentcore_and_policy.md) | `policies/*.cedar` (`default-deny`, `forbid-wins`), `POLICY_MODE=ENFORCE\|LOG_ONLY` + trace-replay CLI, Progressive Tool Disclosure (`K=2..3`), bidirectional tool-output guardrails, `agent_registry.yaml` kill-switch, two-stage HITL (`24h` queue/`<=300s` token), pre-LLM PII tokenization, `RAG_INSUFFICIENT_EVIDENCE`, W3C `traceparent`, & CI eval gate (`pass_rate == 1.0`). |
| **Saga Rollback, Rate Limits & Decimal Sandbox** | `2`, `4.13`, `5.13`, `6.7`, `7.1`, `9`, `11` | [`governance/modules/saga_and_resilience.md`](governance/modules/saga_and_resilience.md) | Mutating `idempotency_key` + LIFO compensating rollback stack (`SAGA_COMPENSATE` / `SAGA_DEAD_LETTER`), per-`(tenant_id, session_id)` token-bucket rate limits & step caps, & `Decimal`-only math + pure-Python verification sandbox (`SUM(debits)==SUM(credits)`). |
| **Split Gateways, JIT Creds, A2A & Memory** | `3`, `5.9`, `5.13`, `6.5`, `6.8`, `9`, `11` | [`governance/modules/gateway_topology_and_memory.md`](governance/modules/gateway_topology_and_memory.md) | Split `read-gateway` (`mode=ro`) vs. `ops-gateway`, zero-secret JIT credential brokering after Cedar `ALLOW`, `A2ATaskEnvelope` (`hop_count <= 5`, `parent_trace_id`, `attenuated_scopes`), & `(tenant_id, user_id, agent_id)` `MemoryService`. |
| **Active Domain Pack (`finops` Reference)** | `2`, `4`, `5`, `9` | [`governance/domains/finops_reference.md`](governance/domains/finops_reference.md) | `[DOMAIN REFERENCE: CLOUD FINOPS]` `ActionType` Enum, deterministic AWS IAM/CLI/rollback templates, EC2 `>65%` memory floor, commitment check, S3 `>=128KB`, & `CatalogNotFoundError`. *(Swapped in Phase `-1`.)* |
| **Accounting Close Pack (`accounting-close`)** | `2`, `4`, `5`, `9` | [`governance/domains/accounting_close_reference.md`](governance/domains/accounting_close_reference.md) | `[DOMAIN REFERENCE: ACCOUNTING CLOSE — CLOSEGUARD AI]` `10d -> 3d` KPIs, 4-agent workflow, `policies/close_guard.cedar` (`<$500` vs. `>=$5,000` Controller HITL), & `data/mock_gl/` planted `$50,000` prompt-injection fixture. |

---

## 4. Document Hierarchy (Source of Truth)
1. `GEMINI.md` (Tier-1 Kernel) & `governance/modules/*.md` (Tier-2 Specs) & `governance/domains/*.md` (Domain Pack)
2. `Enterprise_Blueprint.md` (12-phase engineering backlog)
3. `README.md`, `CHEATSHEET.md`, `Blueprint_Debug_Log.md`, `AUDIT_REMEDIATION_LOG.md`, `Forensics.md`
4. `modular_prompt.md` (PromptOps registry) & `BUILD_PROMPT.md` (incremental Phase `-1`–`12` prompt ledger)
5. `docs/TRD.md` → `docs/PRD.md` → `docs/URD.md` → `docs/ARCHITECTURE.md` → `docs/MONITORING_AND_OBSERVABILITY.md` → `docs/{{CLOUD_DEPLOYMENT_GUIDE}}` → `docs/MANUAL_TESTING_GUIDE.md`

---

## 5. Phase-Batched Execution, Handoff & CI/CD Gate Protocol
- **Phase-Batched Execution & Pre-Flight Echo:** Execute **1 coherent phase or 3–5 coupled tasks/turn**. Before editing Python code, emit the 4-line Pre-Flight Check: `(1) Active Phase/Task IDs, (2) Pydantic v2 extra='forbid', frozen=True, (3) explicit encoding='utf-8' I/O, (4) zero self-mocking / >=90% coverage`.
- **Short-Trigger, Skip & Recovery Triggers:** `Execute Phase <N>` loads `modular_prompt.md` Sec 2 + `PROJECT_MAP.md` + active `Enterprise_Blueprint.md` lines. Skip already-`[x]` phases and emit the next 5-Part Handoff Prompt. On `"Where did we leave off?"` / `"Resume"`, inspect `Enterprise_Blueprint.md`, `AUDIT_REMEDIATION_LOG.md` (Sec 2–3), and `git status --short` / `git log -n 2`. On `Enhance Template:`, follow `modular_prompt.md` Sec 7 + `python init_project.py --check-template`.
- **Targeted Reads & Quiet Verification Gate:** Keep `PROJECT_MAP.md` `< 60` lines; read only active phase lines + 2–4 target files. Run:
  `ruff check src/ tests/ && ruff format --check src/ tests/ && mypy src/ && pytest -q --tb=short --cov=src/{{PACKAGE_NAME}} --cov-report=term:skip-covered --cov-fail-under=90`
  *(During Phases 0–1 before `src/` exists, validate Markdown links, JSON schemas, and configs).*
- **CI/CD Supply-Chain Gate (Phase 7.2+):** Python `3.13` blocking (`3.14` `continue-on-error: true`), `uv lock --check`, PEP 639 permissive-only license check, scoped secret-scan exclusions, 4 Packaging Guardrails, and live green `gh run list --limit 1` / `gh run watch`.
- **Session Circuit Breaker, Incremental `BUILD_PROMPT.md` & 5-Part Handoff:** Cap sessions at 1–2 phases (~60% context). At phase end: (1) update `AUDIT_REMEDIATION_LOG.md` Sec 3 (measured or `[Est. chars//4]` tokens + Cumulative Total), (2) update `PROJECT_MAP.md`, mark `[x]` in `Enterprise_Blueprint.md`, and append the phase summary + next prompt to `BUILD_PROMPT.md` (`encoding="utf-8"`), (3) commit cleanly (`git add . && git commit -m "feat(phase-<X>): <summary>"`), and (4) emit the **5-Part Fresh-Session Handoff Prompt** (`1. Role & Phase Scope + Recommended Model Tier: [BUILDER TIER] / [DEEP-REASONING TIER]`, `2. Targeted Context Reads`, `3. Explicit Domain & Security Constraints`, `4. TDD & Verification Gate`, `5. Next Handoff Instruction`).
- **3-Strike Anti-Looping Circuit Breaker:** If any `ruff`/`mypy`/`pytest`/build command fails 3 consecutive times on the same error, HALT, log RCA in `Blueprint_Debug_Log.md`, and escalate.
