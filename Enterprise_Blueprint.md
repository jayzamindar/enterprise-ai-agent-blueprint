# Master Production Elevation Blueprint & Engineering Plan (`Enterprise_Blueprint.md`)

> **Living Roadmap:** Unified **Master Production Elevation Blueprint** and **Active Build Backlog** for `{{PROJECT_ID}}` (replaces `PLAN.md`). Deep specifications live in [`GEMINI.md`](GEMINI.md), [`governance/modules/`](governance/modules/README.md), and [`governance/domains/finops_reference.md`](governance/domains/finops_reference.md).

**Project:** {{PROJECT_TITLE}} (`{{PROJECT_ID}}`) | **Runtime:** Python 3.13+ (Pydantic v2, FastAPI, SQLite WAL, Click CLI) | **Target:** Tier-1 Enterprise Production

---

## 1. Architectural Tenets & Definition of Done (DoD)
1. **AI Governance & Contracts:** `{{ORCHESTRATION_POLICY}}` Enforce `pydantic` v2 (`extra="forbid", frozen=True`), OpenAPI 3.0 `ALLOWED_GEMINI_FIELDS` sanitization, and strict 10MB streaming body limits (HTTP 413) within `{{MAX_MEMORY_MB}}MB` RAM.
2. **Active Domain Pack & Zero Hallucination:** Enforce the active domain `ActionType` Enum allowlist and deterministic execution overwriting in [`governance/domains/finops_reference.md`](governance/domains/finops_reference.md) (replaced in Phase `-1`). Zero-hallucination code and docs (`docs/*.md`, `README.md`).
3. **Calibrated Safety & HITL Quarantine:** Score actions 1–5; quarantine invalid Enums (`INVALID_ACTION_ENUM_TYPE`) and Risk `>= 3` actions missing rollback (`MISSING_MANDATORY_ROLLBACK`). Persist Tier 3+ pauses in `hitl_checkpoints` (`security_and_hitl.md`).
4. **3-Tier Resilience & Watchdogs:** Primary Gemini (`thinkingBudget`, `maxOutputTokens={{MAX_OUTPUT_TOKENS}}`) → Secondary OpenRouter (`<think>` strip) → Tertiary Deterministic Heuristics, with `{{MAX_MEMORY_MB}}MB` RAM watchdog and `CatalogNotFoundError` fail-safe.
5. **Crypto & Auth Integrity:** Canonical JSON HMAC-SHA256 signing (`<=300s` TTL, `idempotency_key`), `hmac.compare_digest()` auth, and fail-closed production secrets (`security_and_hitl.md`).
6. **Container Portability & Memory:** Non-root UID `10001:10001`, `< {{MAX_MEMORY_MB}}MB` RAM, `< 75MB` image, and POSIX `RLIMIT_DATA` + physical RSS checks (`mcp_and_concurrency.md`, `packaging_and_release.md`).
7. **Observability & SQLite WAL:** OpenTelemetry Four Golden Signals + SQLite WAL MVCC read-bypass with per-op `FileLock` on writes (`mcp_and_concurrency.md`, `evals_and_observability.md`).
8. **Phase-Batched Execution, `CR-GUARD`, Budget Watchdog & 5-Part Handoff:** Emit 4-Line Pre-Flight Echo before Python edits; enforce the **Prompt Execution Integrity & Anti-Skip Receipt Gate** (echo a numbered checklist of all requested items before editing, output a **1-to-1 Instruction-to-Diff & Line-Number Receipt Table** with verbatim command output, and **HALT** rather than silently skipping any blocked requirement); maintain `< 60`-line `PROJECT_MAP.md`; keep static system prefixes unchanged for prompt-caching and use targeted reads + diff-only edits; run quiet `ruff`/`mypy`/`pytest --cov >= 90%`; enforce `CR-GUARD` (`CR-GATE-1..4`), Additive-Only Invariant (`⚠️ GOVERNANCE REMOVAL / CONFLICT GATE`), **Build-Time Phase Budget Watchdog** (`> 25%` overrun or 2x failed edit -> HALT & 5-Part Handoff, `evals_and_observability.md` Sec 6), and **7-Stage Ordered All-Files Propagation & Anti-Laziness Guardrail** (`GEMINI.md`). At every phase end, update `AUDIT_REMEDIATION_LOG.md` Sec 3, `PROJECT_MAP.md`, `BUILD_PROMPT.md`, commit cleanly, and emit the 5-Part Handoff Prompt (`Recommended Model Tier:`). Support `"What is the first step?"`, `"Review the business brief"`, and `"Where did we leave off?"` / `"Resume"`.
9. **Anti-Test-Cheating, `Forensics.md` & 3-Strike Breaker:** Zero test tampering or self-mocking; paste verbatim `git diff --stat` + verification output. `AUDIT ONLY` writes solely to `Forensics.md` under the **Zero-Hallucination & Evidence-Backed Audit Guardrail** (`file:line` + verbatim terminal receipts). Halt and log to `Blueprint_Debug_Log.md` after 3 consecutive identical failures.
10. **UTF-8 I/O & Cost Circuit Breakers:** Explicit `encoding="utf-8"` everywhere; `800`-line/`46KB` bounded reads; `MAX_SESSION_TOKEN_BUDGET=500_000` and `DAILY_API_COST_LIMIT_USD=10.00` circuit breakers.
11. **Golden Path Delivery Gates (`Gate 0A`, `Gate 0B`, `Gate 5`):** Lock stakeholder edge cases in `evals/golden_cases.json` + `tests/test_golden_evals.py` before Phase 1 scaling (**Gate 0A**); validate IAM/auth, network/gateway reachability, observability, and fail-closed Pydantic contracts via `scripts/verify_skeleton.py` before scaling multi-agent logic (**Gate 0B**); and run asynchronously with `SHADOW_MODE=true` (`shadow_mode: bool = False` in `src/{{PACKAGE_NAME}}/config.py`) alongside `POLICY_MODE` to log AI decisions, latency, and cost without mutating external systems prior to live cutover (**Gate 5**).
12. **Simultaneous Atomic Doc, Diagram & Motion Studio Sync Guardrail:** Every phase build, feature update, or retrofit **MUST** update code, all affected `.md` files (`README.md`, `PROJECT_MAP.md`, `AUDIT_REMEDIATION_LOG.md`, `BUILD_PROMPT.md`), all Mermaid diagrams/flows in `README.md`, and `#view1-domain-config` in `project_motion_architecture_demo/architecture_motion_studio.html` simultaneously in the same phase/commit (never deferred).

---

## 2. Phase-by-Phase Production Checklist

### Phase 0: [UNIVERSAL CORE] Requirements, Architecture & Navigation Hub
- [ ] **0.0 Phase -1: Hard-Gated Interactive Architect PLAN Mode & Domain Bootstrapper:** Triggered automatically on business brief upload or `"Review the business brief"` (enforce Blank-Brief Guardrail if placeholders remain; support `"What is the first step?"`; optionally seed from `docs/DISCOVERY_WORKSHOP_TEMPLATE.md`). Output all 5 artifacts per `GEMINI.md` Phase `-1` (`A/B/C` checkboxes in versioned `docs/Business_Brief_Questions.md` + `CR-000`, optional `Phase -1.5` `AUDIT BRIEF`, model/pricing confirmation, tech-stack trade-offs, `AUDIT_REMEDIATION_LOG.md` Sec 3 budget table enforcing the `> 25%` Phase Budget Watchdog, and domain preview) and **HALT** for `"APPROVED"` (include a copy-pasteable `"APPROVED — Execute Phase 0"` snippet). Once `"APPROVED"`, swap `[DOMAIN REFERENCE: CLOUD FINOPS]` in `governance/domains/finops_reference.md` (or select `accounting_close_reference.md`) and Phases `2`/`4` with zero residual AWS references unless building a cloud tool.
- [ ] **0.1 Forensic Baseline Audit:** Author `Blueprint_Repo_Baseline_AuditReport.md` (10 dimensions, letter grades, debt backlog).
- [ ] **0.2 Product Requirements Document (`docs/PRD.md`):** Personas, FS-1–FS-8, edge cases, KPIs.
- [ ] **0.3 Technical Requirements Document (`docs/TRD.md`):** JSON-RPC 2.0, schemas, HMAC specs, 10MB cap, `{{MAX_OUTPUT_TOKENS}}` cap, NFRs.
- [ ] **0.4 Harmonize User Requirements (`docs/URD.md`):** Multi-model fallback, dual MCP transports, persona workflows.
- [ ] **0.5 Harmonize System Architecture (`docs/ARCHITECTURE.md`):** Numbered C4 diagrams, sequence flows, SQLite MVCC boundaries, plus offline Motion Studio deliverables (`docs/architecture_motion_studio.html` redirect -> `project_motion_architecture_demo/architecture_motion_studio.html`), enforcing the **Simultaneous Atomic Doc, Diagram & Motion Studio Sync Guardrail** (`#view1-domain-config` + `README.md` Mermaid flows updated in-phase, never deferred).
- [ ] **0.6 Master Production Backlog:** Maintain `Enterprise_Blueprint.md` as living roadmap.
- [ ] **0.7 Navigation Hub & Cheatsheet:** Generate `README.md` from `README_TEMPLATE.md` (preserving `## 0.`–`## 6.`, all 5 Mermaid diagrams `1a,1c,1d,1e,1f` sequentially numbered `0., 1., 2...` matched to `docs/ARCHITECTURE.md`, `1b` table, Section `1f` N-Tier HITL semantic color harmony `GREEN=#1b5e20`/`YELLOW=#b26a00`/`RED=#c62828`/`QUARANTINE=#4a0007`, and `pyproject.toml`/`src/`-verified tool inventory—zero ghost dependencies), pass the `README.md` integrity gate, and scaffold `CHEATSHEET.md` (45s hook, module table, trade-offs, 15 Q&As).
- [ ] **0.8 Architectural Delta & Loophole Registry:** Maintain `Blueprint_Debug_Log.md`.
- [ ] **0.9 Project Map & `BUILD_PROMPT.md`:** Maintain `< 60`-line `PROJECT_MAP.md` and incremental `BUILD_PROMPT.md` (`Phase -1`–`12`).
- [ ] **0.10 Gate 0A (Edge-Case & Golden Dataset Sign-Off):** Lock stakeholder edge cases into `evals/golden_cases.json` + `tests/test_golden_evals.py` before Phase 1 scaling.

### Phase 1: [UNIVERSAL CORE] Foundation, Packaging & Environment Security
- [ ] **1.1 PEP 517/621 Packaging (`pyproject.toml`):** Declare dependencies (`>=` minimum floors), `pyyaml>=6.0.2`, `types-PyYAML>=6.0.12`, `pytest-timeout` (`timeout=15`, `timeout_method="thread"`), `asyncio_mode="auto"`, `asyncio_default_fixture_loop_scope="function"`, `datetime.now(timezone.utc)`, and `{{PROJECT_ID}}` console script. Run `uv lock` + `uv lock --check` on import changes.
- [ ] **1.2 Environment Template & Firewalls:** Create `.env.example` (`GEMINI_*`, `OPENROUTER_API_KEY`, `MCP_API_KEY`, `PLAN_SIGNING_SECRET`, `PLAN_SIGNING_SECRET_PREVIOUS`, `{{ENV_PREFIX}}_WEBHOOK_SECRET`, `SEMANTIC_CACHE_*`, `FILELOCK_TIMEOUT_SEC`, etc.), document `cp`/`Copy-Item` `.env` setup, and enforce `.dockerignore`/`.claudeignore`/`.cursorignore` + `{{PROJECT_ID}} check-env` per `governance/modules/packaging_and_release.md` Sec 4.
- [ ] **1.3 Git Security Hygiene:** Configure `.gitignore` (`.env`, `.venv`, `*.db*`, `*.sqlite*`, `Forensics.md`); verify via `git check-ignore -v .env`.
- [ ] **1.4 Remove Stray Scaffolding:** Purge obsolete foreign configs (`.continue/`, etc.).
- [ ] **1.5 Master Agent Handbook:** Verify `GEMINI.md`, `governance/modules/*.md`, and `governance/domains/*.md` configuration.
- [ ] **1.6 Editable Install & Lockfile:** Verify `pip install -e ".[dev]"` and commit `uv.lock` / `requirements.lock`.

### Phase 2: [DOMAIN PACK: `finops_reference.md`] Modular Core Architecture & Contract Isolation
- [ ] **2.1 Package Decomposition (`src/{{PACKAGE_NAME}}/`):** Author `config.py` (`pydantic-settings`), `models/` (`ActionType` Enum, telemetry, remediation plans with `issued_at`/`expires_at`/`plan_id`, audit), `guardrails/` (`risk_scorer.py`, `quarantine.py`, deterministic execution & rollback per active domain pack, plus `databricks.md` if enabled), `heuristics/` (`engine.py` + domain rules), `reasoner/` (`client.py`, `openrouter.py`, `prompt_compiler.py`), `ledger/` (`store.py`), `mcp/` (`server_stdio.py`, `server_sse.py`), and `cli.py`.
- [ ] **2.2 Backward Compatibility Shims:** Preserve compatibility aliases across callers.
- [ ] **2.3 Baseline Test Suite Validation:** Verify initial module imports and contract unit tests pass.
- [ ] **2.4 Gate 0B (Walking Skeleton & Plumbing Validation):** Validate IAM/auth, network/gateway reachability, observability, and fail-closed Pydantic contracts end-to-end via `scripts/verify_skeleton.py` before scaling multi-agent logic.

### Phase 3: [UNIVERSAL CORE] Gemini 3.8 Flash High Reasoner, Skills, RAG & Semantic Cache
*(Detailed specs in `governance/modules/evals_and_observability.md`, `rag_and_memory.md`, & `security_and_hitl.md`.)*
- [ ] **3.1 Dynamic Thinking Budget, Cost Circuit Breaker & Total Exception Cascade:** `GEMINI_MODEL_NAME`, `thinkingBudget`, `maxOutputTokens={{MAX_OUTPUT_TOKENS}}`, `500k`/`$10` circuit breakers, exhaustive exception cascade.
- [ ] **3.2 Context Optimization & RAM Watchdog:** `< 4,000` tokens/50-resource batch, `800`-line/`46KB` reads, `{{MEMORY_WATCH_MB}}MB` RAM drop.
- [ ] **3.3 Secondary & Tertiary Fallback:** `OpenRouterFallbackClient` → Deterministic Heuristics.
- [ ] **3.4 Structured Output (`responseSchema`):** `clean_gemini_schema()` with `ALLOWED_GEMINI_FIELDS`, `$defs` inline, `anyOf` collapse.
- [ ] **3.5 Exponential Backoff & Jitter:** 3 attempts (`1.0s`–`8.0s` full jitter) on HTTP 429/503.
- [ ] **3.6 Anti-Prompt Injection:** Case-insensitive regex sanitization + `<untrusted_telemetry_data>` wrapping.
- [ ] **3.7 Strip `<think>` Blocks:** Remove `<think>...</think>` and code fences in `openrouter.py`.
- [ ] **3.8 Reasoner Unit Verification:** `tests/test_reasoner.py`.
- [ ] **3.9 Hierarchical PromptOps:** Sync `modular_prompt.md` with `prompts/modules/`.
- [ ] **3.10 Portable Agent Skills (`skills/`):** `skills/<skill_name>/SKILL.md` + frozen `SkillManifest`, `Path.resolve().is_relative_to()`, symlink & `exec()`/`eval()` ban.
- [ ] **3.11 Hybrid Retrieval (RRF) & Citation Grounding:** `SQLite FTS5` operator sanitization + vector RRF (`k=60`), NFKC ingestion offsets, `list[CitationSpan]`, `len >= 3` (`UNGROUNDED_CITATION`).
- [ ] **3.12 Tenant-Scoped Semantic Cache:** `(tenant_id, embedding_model_id, policy_version_hash)`, finite/non-zero cosine `>= 0.96`, `1000`/`5000` caps, `Risk >= 3` bypass, fresh HMAC re-sealing.
- [ ] **3.13 Bidirectional Tool-Output Guardrails (`agentcore_and_policy.md`):** Multi-turn sliding-window inspection + NFKC/regex indirect prompt-injection scan, PII redaction, and `<untrusted_telemetry_data>` wrapping on MCP/RAG/Databricks tool return payloads.
- [ ] **3.14 Pre-LLM PII Tokenization & `RAG_INSUFFICIENT_EVIDENCE` Gate (`agentcore_and_policy.md`):** Mask financial/PII (`BANK_ACCT_****4821` via `pii_token_vault`) pre-LLM, require `[doc_id:section:chunk_hash]` + `RERANKER_MIN_SCORE` (`RAG_INSUFFICIENT_EVIDENCE` fail-closed escalation) ahead of `UNGROUNDED_CITATION`.

### Phase 4: [DOMAIN PACK: `finops_reference.md`] Deterministic Heuristics, Guardrails & HITL
*(Active domain rules in `governance/domains/finops_reference.md`; security/HITL/RLIMIT in `security_and_hitl.md` & `mcp_and_concurrency.md`.)*
- [ ] **4.1 Core Heuristic Rule Sets:** NFKC normalization + active domain safety floors (`finops_reference.md` Sec 3).
- [ ] **4.2 Automated Rollback Synthesis:** Deterministic `rollback` payload for every proposed action.
- [ ] **4.3 Pricing/Reference Catalog & `CatalogNotFoundError`:** Deterministic lookup; raise `CatalogNotFoundError` → Tertiary on missing/corrupt catalog.
- [ ] **4.4 Extended Domain Heuristics:** Extended domain-pack rules (`ebs_rules.py`, `eip_rules.py` or active domain).
- [ ] **4.5 Strict Action Enum & Least-Privilege Execution:** Validate `ActionType` Enum + scoped ARNs/templates (no `*` wildcards).
- [ ] **4.6 Unconditional Execution Overwriting:** `GuardrailEngine` overwrites `execution_payload` deterministically.
- [ ] **4.7 Quarantine Pattern:** Quarantine invalid Enum (`INVALID_ACTION_ENUM_TYPE`) and Risk `>= 3` missing rollback (`MISSING_MANDATORY_ROLLBACK`).
- [ ] **4.8 Canonical JSON HMAC, Anti-Replay & Idempotency:** Canonical `plan_digest`/`plan_signature`, `hmac.compare_digest()`, `current_time >= expires_at` (`<=300s`), `idempotency_key`, fail-closed prod secrets.
- [ ] **4.9 Dry-Run Simulation Mode:** `--dry-run` across CLI and MCP tools.
- [ ] **4.10 Stateful HITL Checkpointing:** `hitl_checkpoints` HMAC seal, SoD (`reviewer_id != requester_id`), principal binding, atomic `BEGIN IMMEDIATE` CAS (`rowcount == 1`) under `FileLock` + `asyncio.to_thread()`.
- [ ] **4.11 POSIX Isolated Worker Memory Ceiling:** `resource.RLIMIT_DATA` (with `getrlimit` clamping) + physical RSS checks instead of `RLIMIT_AS`.
- [ ] **4.12 Externalized Cedar Policy-as-Code (`agentcore_and_policy.md`):** Evaluate `policies/*.cedar` (`cedarpy` + pure-Python fail-closed fallback) with `default-deny` & `forbid-wins` before every MCP tool execution, binding `Risk >= 3` to principal claims & `policy_version_hash`.
- [ ] **4.13 Strict `Decimal` Sandbox & Saga Compensating Rollback (`saga_and_resilience.md`):** Enforce `Decimal` (`strict=True`, zero `float`, fixed-scale `.quantize(...)` JSON serialization banning `Decimal.normalize()`) across financial/threshold models + pure-Python verification sandbox (`SUM(debits) == SUM(credits)`), paired LIFO Saga compensators (`SAGA_STEP_EXEC`/`SAGA_COMPENSATE`/`SAGA_DEAD_LETTER`), & `24h` HITL queue (`EXPIRED_VOIDED`/`REJECTED_WITH_FEEDBACK` max 3 revisions).

### Phase 5: [UNIVERSAL CORE] Dual-Transport MCP, Optional A2A & Multi-Principal Tenancy
*(Detailed specs in `governance/modules/mcp_and_concurrency.md` & `tenancy_and_ledger.md`.)*
- [ ] **5.1 Standard I/O MCP (`stdio`):** Line-delimited JSON-RPC 2.0, `stderr` logging, UTF-8 byte buffering, 10MB `-32600` cap, `BrokenPipeError`/`EOFError` handling.
- [ ] **5.2 Authenticated SSE & Graceful Drainage:** `/v1/sse`, `/v1/messages`, `/v1/health` + root aliases, dual-layer 10MB HTTP 413 guard, `asyncio.to_thread()` writes, `SIGTERM`/`SIGINT` bounded `SSE_DRAIN_TIMEOUT_SEC` (`15s`) + `PRAGMA wal_checkpoint(TRUNCATE);`.
- [ ] **5.3 Constant-Time Auth:** `hmac.compare_digest()`, fail-closed HTTP 401 in production.
- [ ] **5.4 Access-Log Redaction:** `SensitiveQueryParamFilter` masking `?apiKey=***`.
- [ ] **5.5 Core MCP Tools & Version Negotiation:** `initialize` `protocolVersion: "2024-11-05"` + domain tools.
- [ ] **5.6 MCP Prompts Support:** `prompts/list` & `prompts/get` runbooks.
- [ ] **5.7 MCP Resources Support:** `resources/list` & `resources/read` (`{{MCP_URI_PREFIX}}://...`, tenant-isolated).
- [ ] **5.8 Transport Unit Verification:** `tests/test_mcp.py`.
- [ ] **5.9 Optional A2A Interoperability:** `/.well-known/agent.json` & `/v1/a2a/tasks` with HMAC, 10MB cap, SSRF blocking, `delegation_depth`, & `visited_agents`.
- [ ] **5.10 Authenticated HITL Resume Endpoint:** `POST /v1/plans/{plan_id}/resume` (`security_and_hitl.md`).
- [ ] **5.11 DB-Backed Multi-Principal Tenancy (`ADV-007`):** `api_principals` (`X-Principal-Key`, `expires_at_ms`, zero-stale-cache, tenant-scoped `{{MCP_URI_PREFIX}}://` URIs) per `tenancy_and_ledger.md`.
- [ ] **5.12 Progressive Tool Disclosure & Agent Kill-Switch Registry (`agentcore_and_policy.md`):** FTS5 + cosine MCP tool-discovery router injecting top `K = 2..3` schemas/turn, plus `config/agent_registry.yaml` (`ACTIVE` | `QUARANTINED` kill-switch) checked fail-closed on ingress/egress.
- [ ] **5.13 Split `read-gateway` / `ops-gateway`, JIT Creds & `A2ATaskEnvelope` (`gateway_topology_and_memory.md`):** Separate `read-gateway` (`mode=ro`) from `ops-gateway`, broker JIT credentials only after Cedar `ALLOW`, enforce `A2ATaskEnvelope` (`hop_count <= 5`, `parent_trace_id`, `attenuated_scopes`), & per-`(tenant_id, session_id)` token-bucket rate limits.

### Phase 6: [UNIVERSAL CORE] Enterprise Observability, Memory & Persistent Ledger
- [ ] **6.1 In-Memory Audit Metrics:** Thread-safe batch/savings/audit counters.
- [ ] **6.2 JSONL Export & Retention:** Daily `audit-YYYY-MM-DD.jsonl` rotation (`50MB`/file, `30d`, `500MB` cap).
- [ ] **6.3 SQLite WAL Ledger & Migrations:** `PRAGMA journal_mode=WAL;`, `busy_timeout=5000`, `PRAGMA user_version` migrations, per-op `FileLock` + `asyncio.to_thread()` writes, lock-free MVCC reads, `PASSIVE`/`TRUNCATE` checkpoints.
- [ ] **6.4 OpenTelemetry Instrumentation:** `src/{{PACKAGE_NAME}}/observability.py` with explicit `.shutdown()` teardown.
- [ ] **6.5 Cross-Session `MemoryService`:** `tenant_id` partitioning, write-time PII/injection scrubbing, `<untrusted_telemetry_data>` recall wrapping, `top_k <= 5` (`< 1,500` tokens), `TTL=90d`.
- [ ] **6.6 FTS5, HITL & Semantic Cache Migrations:** Provision `FTS5`, `hitl_checkpoints`, and `semantic_cache` (`5000` global cap + TTL pruning) under `PRAGMA user_version`.
- [ ] **6.7 Append-Only `decision_ledger` (`ADV-008`):** `BEFORE UPDATE`/`DELETE` abort triggers, `"0"*64` genesis, `hmac_key_id` key-epoch `verify_ledger_chain()`, `FileLock` + `BEGIN IMMEDIATE` per `tenancy_and_ledger.md`.
- [ ] **6.8 `(tenant_id, user_id, agent_id)` Memory & `pii_token_vault` (`gateway_topology_and_memory.md`):** Partition `MemoryService` by 3-tuple with Cedar gating, provision TTL-bounded (`<= 3600s`) `pii_token_vault`, and persist `saga_transactions` / `saga_dead_letters`.

### Phase 7: [UNIVERSAL CORE] Verification Suite, Golden Evals & Enterprise CI/CD
- [ ] **7.1 Comprehensive Pytest Suite:** `>= 90%` coverage including FTS5 sanitization, RRF NFKC offsets, HITL atomic CAS + SoD, semantic cache isolation, and `>= 10` parallel-writer `decision_ledger` test.
- [ ] **7.2 Multi-Version GitHub Actions CI:** Python `3.13` blocking + `3.14` `continue-on-error: true`, `uv lock --check`, `ruff`, `mypy`, `pytest` (incl. `test_deploy_manifests.py`), `pip-audit`, PEP 639 license check, scoped secret-scan, 40-char SHA-pinned Node 24 actions, OIDC `permissions:`, SBOM/`cosign` (`packaging_and_release.md`), and green `gh run list`.
- [ ] **7.3 Code Coverage Gate:** `pytest --cov=src/{{PACKAGE_NAME}} --cov-fail-under=90`.
- [ ] **7.4 Multi-Stage Non-Root Docker:** `< 75MB` image, `FROM ...@sha256:`, CIS `10001:10001`, `read_only: true`, `cap_drop: ["ALL"]`, `no-new-privileges:true`, `--tmpfs ...uid=10001,gid=10001`.
- [ ] **7.5 Container Build & Smoke Probe:** Build `{{PROJECT_ID}}:latest` and verify live `/health` HTTP 200.
- [ ] **7.6 Manual Testing Guide (`docs/MANUAL_TESTING_GUIDE.md`):** PowerShell + Bash commands, concrete JSON payloads, CI-safe `local-demo-key`/`local-demo-secret` (32-char marked synthetic for prod probes).
- [ ] **7.7 Deterministic Golden Evaluation Gate (`evals/golden_cases.json`):** `EVAL-001`–`EVAL-030` via `ScriptedAnswerLLM` trajectory assertions + parallel model-grid scorecard export (`pass_rate`, `trajectory_accuracy`, `p95_latency_ms`, `token_cost_usd`); fail CI if `pass_rate < 1.0` or `trajectory_accuracy < 1.0`.

### Phase 8: [DEPLOYMENT PROFILE] Turnkey {{DEPLOY_TARGET_LABEL}} Production Deployment
*(Detailed rules in `governance/modules/packaging_and_release.md` Sections 1–6.)*
- [ ] **8.1 Multi-Cloud, K8s & Release Pipeline:** Author `deploy/{{PROJECT_ID}}-deploy.sh` (`--rollback --tag <v*>`), `docker-compose.prod.yml` (`mem_limit: {{MAX_MEMORY_MB}}m`, `uid=10001,gid=10001`, `stop_grace_period`), `deploy/aws-ecs-task-definition.json`, `deploy/azure-container-app.yaml`, `deploy/gcp-cloud-run.yaml`, `deploy/k8s-deployment.yaml` (`Recreate`, `runAsUser: 10001`), and `.github/workflows/release-container.yml` (`deploy`/`rollback`, `rollback_tag`, `target_cloud`, `/v1/health` probe, `sbom.spdx.json` + `cosign` OIDC).
- [ ] **8.2 Serverless Container Blueprint** & **8.3 Ephemeral Ledger Architecture Guide**.
- [ ] **8.4 Turnkey Deployment Verification:** `tests/test_deploy_manifests.py` validating all 4 Packaging Guardrails + `packaging_and_release.md` Sec 1–6, Docker Compose persistence + `/v1/health` probe, and deploy/rollback script simulation.

### Phase 9: [HARDENING] 22 Enterprise Security & Zero-Hallucination Controls
*(Specs in `governance/modules/security_and_hitl.md`, `evals_and_observability.md`, & active domain pack.)*
- [ ] **9.1** SSE Auth, 10MB Chunk Counter & `asyncio.to_thread()` | **9.2** Canonical JSON HMAC Signing | **9.3** Domain Memory/Commitment Floors | **9.4** Domain Threshold Guardrails | **9.5** Quarantine Missing Rollback / Invalid Enum | **9.6** `responseSchema` Dereference & Token Cap | **9.7** Distributed Ledger Durability | **9.8** Deterministic Execution Overwriting | **9.9** Catalog Lookup & `CatalogNotFoundError` | **9.10** `hmac.compare_digest()` & Fail-Closed Auth | **9.11** `tests/test_phase9_hardening.py` | **9.12** OpenAPI 3.0 `anyOf` Collapse | **9.13** HMAC Seal on `execution_payload` | **9.14** Query API Key Logging Advisory | **9.15** Pre-Commit Hygiene | **9.16** Live Gemini Protobuf Schema Check | **9.17** Strict ARNs / Scoped Actions | **9.18** Anti-Replay TTL (`current_time >= expires_at`), NFKC & Canonical JSON | **9.19** `ALLOWED_GEMINI_FIELDS` Sanitizer | **9.20** Strip `<think>` Blocks | **9.21** `SensitiveQueryParamFilter` (`?apiKey=***`) | **9.22** 100% Security Regression Pass.

### Phase 10: [DEPLOYMENT PROFILE] {{DEPLOY_TARGET_LABEL}} Release Docs & SRE Sign-Off
- [ ] **10.1 Production Deployment Guide (`docs/{{CLOUD_DEPLOYMENT_GUIDE}}` & `docs/DAY1_OPERATIONS_RUNBOOK.md`):** IAM, 3-tier secrets (`check-env`, `PLAN_SIGNING_SECRET_PREVIOUS`), SBOM/`cosign`, OIDC, & 3-part GitHub UI browser deploy / `v1.0.0 -> v1.0.1` upgrade / 1-click rollback runbook (`packaging_and_release.md` Sec 4–7), plus Day-1 SRE kill-switch (`agent_registry.yaml` `QUARANTINED`), `verify_ledger_chain()`, and `replay-policy` ops runbook.
- [ ] **10.2 SRE Production Readiness Review (`Blueprint_Production_Readiness_Report.md`):** 8 pillars, 100/100 PASS.
- [ ] **10.3 Test Suite Integrity Validation:** 100% pass in `< 15s`, plus final audit of the **Simultaneous Atomic Doc, Diagram & Motion Studio Sync Guardrail** (`README.md` Mermaid diagrams, `.md` ledgers, and `project_motion_architecture_demo/architecture_motion_studio.html` `#view1-domain-config` in sync).

### Phase 11: [UNIVERSAL CORE] Post-Deployment Monitoring & Observability
- [ ] **11.1** Author `docs/MONITORING_AND_OBSERVABILITY.md` | **11.2** Infra/Container Health (`{{MAX_MEMORY_MB}}MB`/`{{MEMORY_WATCH_MB}}MB`, `*.db-wal > 50MB`, `audit_logs/ > 500MB`/30d) | **11.3** API/MCP & `/v1/plans/{plan_id}/resume` Telemetry (`p99`, `<0.1%` errors, HTTP 413/401, SSE) | **11.4** AI Governance Telemetry (tokens, `responseSchema`, 429/503, `>2%` cascade, quarantine, RRF `UNGROUNDED_CITATION`, HITL SoD `403`, semantic cache) | **11.5** Security & Alert Routing (HMAC failures, prompt injection, CloudWatch/OTLP/Slack/PagerDuty) | **11.6** Correlated Cross-Tier `session_id` & W3C `traceparent` OTel Tracing (`Orchestrator`/`A2A` -> `MCP`/`Databricks` -> `decision_ledger`) | **11.7** `POLICY_MODE=ENFORCE | LOG_ONLY` (forbidden in prod) & offline `mode=ro` `decision_ledger` trace-replay CLI (`agentcore_and_policy.md` Sec 6) | **11.8 Gate 5 (Shadow Mode Cutover):** Run asynchronously with `SHADOW_MODE=true` (`shadow_mode: bool = False` in `src/{{PACKAGE_NAME}}/config.py`) alongside `POLICY_MODE` to log AI decisions, latency, and cost without mutating external systems prior to live cutover.

### Phase 12: [UNIVERSAL CORE] Cross-Model Adversarial Audit & Release Tagging
- [ ] **12.1** Export schemas/prompts/guardrails/docs | **12.2** Multi-Model Red-Team Review + LLM-as-a-Judge 1–5 Rubric | **12.3** Finding-to-Regression Test Loop (`tests/`) | **12.4** Final Release Sign-Off & `README.md` integrity gate | **12.5** Full Cross-Doc Sync (`README.md`, `CHEATSHEET.md`, `PROJECT_MAP.md`, `AUDIT_REMEDIATION_LOG.md` Sec 3 Final FinOps Totals, `Blueprint_Production_Readiness_Report.md`, `docs/*.md`, `modular_prompt.md`, `BUILD_PROMPT.md`) & tag `v1.0.0`.

---

## 3. Verification Commands Quick Reference
```bash
pip install -e ".[dev]"
python scripts/verify_skeleton.py && ruff check src/ tests/ && ruff format --check src/ tests/ && mypy src/ && pytest -q --tb=short --cov=src/{{PACKAGE_NAME}} --cov-report=term:skip-covered --cov-fail-under=90
{{PROJECT_ID}} check-env && {{PROJECT_ID}} audit --dry-run
{{PROJECT_ID}} run-mcp --transport stdio
{{PROJECT_ID}} run-mcp --transport sse --host 127.0.0.1 --port 8080  # (optional Click alias: serve)
```

```powershell
# Optional: Launch offline Architecture Motion Studio (View 1 + View 2 Tab D)
Start-Process project_motion_architecture_demo/architecture_motion_studio.html
```
