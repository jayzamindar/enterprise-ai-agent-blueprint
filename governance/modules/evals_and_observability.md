# Tier-2 Module: LLM Cascade, OpenAPI Sanitization, Skills, Evals & Observability (`evals_and_observability.md`)

> **Loaded on Demand For:** Phases `3.1`–`3.10`, `6.1`–`6.4`, `7.7`, `9.6`, `9.12`, `9.16`, `9.19`–`9.20`, `11.1`–`11.5`, `12.1`–`12.5` (keeps `GEMINI.md <= 240` and `Enterprise_Blueprint.md <= 260` lines).

## 1. 3-Tier LLM Cascade, Cost/RAM Circuit Breakers & `<think>` Stripping
1. **3-Tier Resilience Cascade:**
   - **Primary:** Gemini (model ID from `GEMINI_MODEL_NAME`, default `gemini-3.8-flash-high`) with exponential backoff + full jitter (3 attempts on HTTP 429/503), dynamic `thinkingConfig.thinkingBudget` (default `2048`), and `maxOutputTokens={{MAX_OUTPUT_TOKENS}}`.
   - **Secondary:** OpenRouter/OpenAI-compatible client (e.g., `openrouter/qwen-2.5-coder-32b-instruct`), automatically stripping `<think>...</think>` internal reasoning tags and markdown code fences before JSON decoding.
   - **Tertiary:** Deterministic Heuristics engine executing offline rules (100% offline CI/CD uptime).
2. **Total Exception Cascade Guarantee:** Wrap Primary reasoning in an exhaustive exception handler capturing `httpx.TimeoutException`, `httpx.HTTPStatusError`, `json.JSONDecodeError`, `pydantic.ValidationError`, Protobuf parsing errors, empty/null outputs, and RAM watchdog triggers—logging telemetry and cascading cleanly to Secondary, then Tertiary, with zero unhandled crashes.
3. **RAM Ceiling Watchdog:** If active context graphs and token buffers risk breaching `{{MEMORY_WATCH_MB}}MB` (85–88% of `{{MAX_MEMORY_MB}}MB` RAM), proactively drop the active reasoning round and fall back to Secondary or Tertiary engines.
4. **LLM Session Token & API Cost Circuit Breaker:** Track cumulative prompt/completion tokens and estimated USD spend across turns. If cumulative session tokens exceed `MAX_SESSION_TOKEN_BUDGET` (default `500,000`) or daily spend breaches `DAILY_API_COST_LIMIT_USD` (default `$10.00`), trip the circuit breaker immediately, halt frontier LLM calls, log an alert, and fall back to Tertiary Deterministic Heuristics. Layer per-`(tenant_id, session_id)` token-bucket rate limits, `MAX_AGENT_STEPS`, and downstream tool circuit breakers per [`saga_and_resilience.md`](saga_and_resilience.md) Sec 2.

## 2. OpenAPI 3.0 Strict Schema Sanitization (`ALLOWED_GEMINI_FIELDS`)
When binding Pydantic v2 schemas to Gemini `generationConfig.responseSchema`:
- Dereference and inline all `$defs` and `$ref` pointers.
- Collapse Pydantic v2 `{"anyOf": [{"type": "..."}, {"type": "null"}]}` structures into OpenAPI 3.0 `{"type": "...", "nullable": True}`.
- Strip all unsupported fields (`$schema`, `additionalProperties`, `minimum`, `maximum`) using the strict field allowlist:
  `ALLOWED_GEMINI_FIELDS = {"type", "description", "nullable", "enum", "properties", "items", "required", "title"}`
- **Object Schema Preservations:** For variable metadata mapping dictionaries (e.g., `dict[str, Any]`), re-inject `{'type': 'object'}` after stripping unsupported keys so Google's Protobuf C++ parser deserializes cleanly.
- Exclude `execution_payload` (and untyped `dict[str, Any]` fields) from the LLM `responseSchema`; populate them deterministically in `GuardrailEngine` after inference.

## 3. Centralized Prompt Registry & Portable Agent Skills (`skills/`)
1. **Prompt Registry (`modular_prompt.md` + `prompts/modules/`):** Save and index all modular prompts in `modular_prompt.md` synchronized with `prompts/modules/`. Never scatter undocumented prompts inline inside Python source files.
2. **Portable Agent Skills (`skills/<skill_name>/SKILL.md`):** Pair skill instructions with a frozen Pydantic v2 `SkillManifest` frontmatter contract (`ConfigDict(extra="forbid", frozen=True)`), typed input/output contracts, and deterministic `GuardrailEngine` tool bindings. Skill loaders **MUST** enforce `Path.resolve().is_relative_to(skills_dir.resolve())`, `not path.is_symlink()`, explicit `encoding="utf-8"`, and a strict ban on `exec()`, `eval()`, or dynamic code execution.

## 4. Golden Evals, Trajectory Assertions, Parallel Grids & LLM-as-a-Judge
1. **Deterministic `ScriptedAnswerLLM` Harness (`evals/golden_cases.json`):** Support offline `ScriptedAnswerLLM` mocks, multi-step **trajectory assertions** (`expected_trajectory`, `expected_tool_args`, `forbidden_tools`), **parallel parameter-grid benchmarks** across Primary vs. Secondary vs. Tertiary exporting a comparison scorecard (`DataFrame`/Markdown table & JSON comparing `pass_rate`, `trajectory_accuracy`, `p95_latency_ms`, and `token_cost_usd`), and an **LLM-as-a-Judge 1–5 rubric** (*Tool Selection Accuracy*, *Citation Groundedness*, *Policy Adherence*) in Phase 12 adversarial audits.
2. **Cross-Model Red-Team Loop:** Submit schemas, prompts, guardrails, and docs to secondary frontier models during Phase 12; convert every confirmed finding into an automated regression test in `tests/` before release.

## 5. OpenTelemetry Four Golden Signals & Audit Log Quotas
1. **Resource Teardown:** Explicitly invoke `.shutdown()` on OpenTelemetry `TracerProvider` and `MeterProvider` instances in test fixture teardowns.
2. **Audit Log Rotation & Quota:** Rotate `audit_logs/` JSONL files daily (`audit-YYYY-MM-DD.jsonl`) with a `50MB` per-file ceiling and automated retention pruning (`AUDIT_LOG_MAX_RETENTION_DAYS=30`, `AUDIT_LOG_MAX_SIZE_MB=500`).
3. **Four Golden Signals & AI Governance:**

| Telemetry Pillar | Metric / Probe | Alert Trigger / Budget | Action / Runbook |
|---|---|---|---|
| **Latency** | p50, p95, p99 request duration | p99 `> 3500 ms` (AI), `> 500 ms` (Rules) | Scale compute / inspect backoff |
| **Traffic** | Requests/sec, active SSE streams | Sudden `10x` surge | Rate limit enforcement |
| **Errors** | HTTP 4xx / 5xx error budget | `> 0.1%` error rate over 5 min | Inspect error logs / failover |
| **Saturation** | Memory ceiling (`{{MAX_MEMORY_MB}}MB`) | `> {{MEMORY_WATCH_MB}} MB` (85–88%) | Trigger GC / drop active round |
| **Payload Size** | Incoming request body bytes | Request `> 10 MB` | Reject with HTTP 413 / `-32600` |
| **Ledger Health** | SQLite WAL file size | `*.db-wal > 50 MB` | Run `PRAGMA wal_checkpoint(TRUNCATE)` |
| **Disk Storage** | `audit_logs/` disk usage | `> 500 MB` or file age `> 30 d` | Trigger log rotation & prune |
| **AI Tokens** | `thinkingBudget` vs. output | Output `> {{MAX_OUTPUT_TOKENS}}` tokens | Enforce token ceiling / inspect loop |
| **Cascade Rate** | Primary → Secondary → Tertiary | Fallback `> 2.0%` of requests | Check Gemini API quotas / status |
| **Security** | 401 Auth / HMAC / `UNGROUNDED_CITATION` | `> 5` auth fails/min or `> 0` HMAC fails | Block IP / trigger security incident |

## 6. Build-Time Token Efficiency, Phase Budget Watchdog & Global Model Anti-Drift Guardrails
1. **Phase Token & USD Budget Watchdog:** At every phase boundary (and mid-phase on large tasks), compare cumulative phase tokens and USD spend against the Phase `-1` estimate in `AUDIT_REMEDIATION_LOG.md` Section 3. If any single phase exceeds its estimated token/USD budget by `> 25%` or repeats a failed edit twice on the same target, immediately **HALT**, log the overrun/root cause, compact context, and emit a **5-Part Fresh-Session Handoff Prompt** (`[BUILDER TIER]` or `[DEEP-REASONING TIER]`).
2. **Global Model Prompt-Caching & Diff-Only Discipline:** Keep static system prefixes (`GEMINI.md`, Tier-1 rules, tool schemas) unchanged across turns to maximize Anthropic, OpenAI, and Gemini prompt-cache hits. Use targeted line-range reads (`PROJECT_MAP.md` + active phase lines) and minimal diff/patch edits instead of rewriting entire files, and run quiet verification (`-q --tb=short --cov-report=term:skip-covered`) to prevent stdout log bloat.
3. **Anti-Amnesia & Anti-Drift Checkpoints:** Require the **4-line Pre-Flight Invariant Echo** before every Python code edit and a `git status --short` + `BUILD_PROMPT.md` + `AUDIT_REMEDIATION_LOG.md` Section 3 sync at every phase boundary across all model families (Claude, Gemini, GPT/o-series, DeepSeek, Qwen, Cursor).

---

## 7. Golden Path Delivery Gates (`Gate 0A`, `Gate 0B`, `Gate 5`) & Git Worktree Parallelism
1. **Gate 0A (Edge-Case & Golden Dataset Sign-Off):** Lock stakeholder edge cases, risk tiers, expected trajectories, and forbidden tools into `evals/golden_cases.json` + `tests/test_golden_evals.py` before Phase 1 scaling.
2. **Gate 0B (Walking Skeleton & Plumbing Validation):** Validate IAM/secrets, gateway config, OpenTelemetry spans, and fail-closed Pydantic v2 contracts (`extra="forbid", frozen=True`) end-to-end via `scripts/verify_skeleton.py` (`run_skeleton_checks`).
3. **Gate 5 (Shadow Mode Cutover):** Run asynchronously with `SHADOW_MODE=true` (`shadow_mode: bool = False` in `src/{{PACKAGE_NAME}}/config.py`) alongside `POLICY_MODE` to log AI decisions, confidence scores, latency, and FinOps cost without mutating external systems prior to live cutover. When `settings.shadow_mode` is `True`, `GuardrailEngine` / `ops-gateway` **MUST** log the simulated decision, confidence score, and token cost while short-circuiting all external write/mutation tools (returning `SHADOW_AUDIT_ONLY`).
4. **Git Worktree Parallel Worker Protocol:** Isolate each parallel worker in a dedicated git worktree (`git worktree add ../{{PROJECT_ID}}-<task> -b feat/<task>`), declare explicit `Exclusive Write Files` vs. `Read-Only Reference Files` in parallel 5-Part Handoffs, reserve `PROJECT_MAP.md` and `AUDIT_REMEDIATION_LOG.md` for single-Orchestrator ownership, and require passing `ruff`/`mypy`/`pytest` + an `AUDIT ONLY` diff check before merging and removing the worktree.

