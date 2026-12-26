# Project Map — Universal Enterprise AI Agent Blueprint

> Compact repository index (`< 60` lines) | Python 3.13+ | True 2-Tier Hub-and-Spoke Architecture (`v1.9.3`).

## Tier-1 Kernel, Entrypoints & Ledgers
- `GEMINI.md` (`<=240` lines) - Tier-1 Constitutional Kernel, Phase `-1` gate, All-Files Propagation Guardrail, & Tier-2 Routing Table.
- `Enterprise_Blueprint.md` (`<=260` lines) - 12-phase engineering roadmap, DoD, and active checklist.
- `CLAUDE.md`, `.cursorrules` (`<=60` lines) & `.cursor/rules/*.mdc` - Thin entrypoints & glob-scoped Cursor rules (`00-core`, `10-security`, `20-rag`, `30-deploy`).
- `Blueprint_Debug_Log.md` & `AUDIT_REMEDIATION_LOG.md` - `137/137` loophole registry (`67 GEM-LH + 70 EBP-LH`), `CR-XXX`, & FinOps ledger.
- `README.md`, `README_TEMPLATE.md`, `CHEATSHEET_TEMPLATE.md`, `QUICKSTART_INSTRUCTIONS.md`, `INTERVIEW.md`, `BUILD_PROMPT.md` - Docs & Phase `-1..12` replay ledger.
- `modular_prompt.md` - 7-section PromptOps registry (`Refine Prompt:`, Autopilot, `AUDIT ONLY`, `CR-GUARD`, Runtime, Red-Team, `Enhance Template:`).
- `init_project.py`, `bootstrap.ps1`, `bootstrap.sh`, `.pre-commit-config.yaml`, `pyproject.toml`, `evals/golden_cases.json`, `tests/test_init_project.py`, `.github/workflows/ci.yml`.
- `project_motion_architecture_demo/architecture_motion_studio.html` & `README.md` - Offline HTML5/SVG Motion Studio (View 1 + View 2 Tab D Golden Path & Shadow/FinOps Simulator).
- `docs/Business_Brief_Questions.md`, `docs/DISCOVERY_WORKSHOP_TEMPLATE.md`, `docs/DAY1_OPERATIONS_RUNBOOK.md` & `Forensics.md` - Phase `-1` Q&A (`CR-000`), FDE discovery, Day-1 ops, & `AUDIT ONLY` report.

## Tier-2 Modules (`governance/modules/`) & Domain Pack (`governance/domains/`)
- `governance/modules/README.md` - Tier-2 module & domain pack index.
- `governance/modules/security_and_hitl.md` - Canonical HMAC, `<=300s` replay, `idempotency_key`, 10MB cap, `<untrusted_telemetry_data>`, NFKC, & `hitl_checkpoints` CAS/SoD (`/resume`).
- `governance/modules/rag_and_memory.md` - Context compaction, `SQLite FTS5` + RRF (`k=60`, `UNGROUNDED_CITATION`), `MemoryService` (`tenant_id`), & `semantic_cache` (`Risk >= 3` bypass).
- `governance/modules/mcp_and_concurrency.md` - MCP (`stdio`/`SSE`, `SSE_DRAIN_TIMEOUT_SEC`), A2A (SSRF/cycle defense), SQLite WAL MVCC/`FileLock`, & POSIX `RLIMIT_DATA`.
- `governance/modules/evals_and_observability.md` - 3-tier cascade + cost/RAM breakers, `ALLOWED_GEMINI_FIELDS`, `skills/`, `ScriptedAnswerLLM` evals, Four Golden Signals, & Phase Budget Watchdog.
- `governance/modules/packaging_and_release.md` - SHA-pinned CI/CD, `@sha256:`, `uid=10001,gid=10001`, `k8s-deployment.yaml`, `release-container.yml`, `test_deploy_manifests.py`, `rollback_tag`, `check-env`, `cosign`, & `PLAN_SIGNING_SECRET_PREVIOUS`.
- `governance/modules/tenancy_and_ledger.md` - `api_principals` (`X-Principal-Key`) tenancy & append-only `decision_ledger` (`BEFORE UPDATE`/`DELETE` triggers, `hmac_key_id`).
- `governance/modules/databricks.md` - Optional Unity Catalog allowlisting, parameterized SQL, OAuth M2M/`DATABRICKS_TOKEN`, & row/token caps.
- `governance/modules/agentcore_and_policy.md` - `policies/*.cedar` (`POLICY_MODE`, trace-replay CLI), Progressive Tool Disclosure (`K=2..3`), bidirectional guardrails, `24h` HITL/`<=300s` token, `pii_token_vault`, `RAG_INSUFFICIENT_EVIDENCE`, & `agent_registry.yaml` kill-switch.
- `governance/modules/saga_and_resilience.md` - LIFO Saga compensating rollback + append-only `decision_ledger`, per-`(tenant_id, session_id)` rate limits/step caps, & `Decimal`-only math + verification sandbox.
- `governance/modules/gateway_topology_and_memory.md` - Split `read-gateway`/`ops-gateway`, JIT credential brokering, `A2ATaskEnvelope` (`hop_count <= 5`, `attenuated_scopes`), & `(tenant_id, user_id, agent_id)` `MemoryService`.
- `governance/domains/finops_reference.md` & `governance/domains/accounting_close_reference.md` - Swappable `[DOMAIN REFERENCE]` packs (`finops` & `accounting-close` CloseGuard AI).

## Scaffold Target Layout (`src/{{PACKAGE_NAME}}/`) & Skills (`skills/`)
- `config.py`, `models/`, `guardrails/`, `heuristics/`, `reasoner/`, `ledger/`, `mcp/`, `observability.py`, `cli.py`, `skills/<skill_name>/SKILL.md`.
- `tests/`: `test_schemas.py`, `test_heuristics.py`, `test_reasoner.py`, `test_mcp.py`, `test_ledger.py`, `test_phase9_hardening.py`, `test_deploy_manifests.py`, `test_shadow_and_skeleton.py`.
- `scripts/verify_skeleton.py` - Gate 0B walking-skeleton plumbing validator (`SHADOW_MODE` / `Gate 5` in `config.py`).

## Governance Triggers & Parity
- `Refine Prompt:` | `"What is the first step?"` | `AUDIT BRIEF` (`Phase -1.5`) | `Where did we leave off?` | `Execute Phase <N>` | `AUDIT ONLY` (`Zero-Hallucination`) | `CR-GUARD` | `Enhance Template:` (`7-Stage`) | `All-Files Propagation` | `⚠️ GOVERNANCE REMOVAL / CONFLICT GATE` | `Recommended Model Tier:` | `Gate 0A/0B/5 (SHADOW_MODE)` | `Git Worktree` | `python init_project.py --check-template`
