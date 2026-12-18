# Project Map — Universal Enterprise AI Agent Blueprint

> Compact repository index for targeted reads (< 60 lines).
> Runtime: Python 3.13+ | Architecture: Clean Modular Hexagonal

## Master Governance Documents
- `GEMINI.md` - Master constitution, security invariants, operational rules, and Phase-Batched protocol.
- `Enterprise_Blueprint.md` - 12-phase master engineering plan, Definition of Done, and active checklist.
- `Blueprint_Debug_Log.md` - Incident debugging ledger and forensic loophole registry (`GEM-LH-*`, `EBP-LH-*`).
- `AUDIT_REMEDIATION_LOG.md` - Standardized chronological ledger of feature additions and security remediations.
- `README.md` - Root navigation hub, architecture overview, token matrix, and operational quick-start.
- `README_TEMPLATE.md` - Standardized target project README template with sequential `0., 1., 2...` Mermaid diagrams.
- `CHEATSHEET_TEMPLATE.md` - Parameter-driven executive/interview study guide template (45s hook, trade-offs, 15 Q&As).
- `CLAUDE.md` - Model-agnostic entrypoint pointer for Claude, Qwen, DeepSeek, and Cline agents.
- `.cursorrules` - Model-agnostic governance ruleset for Cursor IDE agents.
- `PROJECT_MAP.md` - Compact repository symbol and component index for targeted agent reads.
- `modular_prompt.md` - 7-section operator prompt registry (Refiner, Autopilot, `AUDIT ONLY`, `CR-GUARD`, Runtime, Red-Team, `Enhance Template:`).
- `governance/modules/README.md`, `packaging_and_release.md`, `tenancy_and_ledger.md`, & `databricks.md` - Tier-2 modular governance (`@sha256:`, `k8s-deployment.yaml`, `ADV-007`/`ADV-008` tenancy/ledger, & optional Databricks).
- `BUILD_PROMPT.md` - Target-project Phase -1..12 replayable prompt ledger (scaffolded Day-0, appended every phase).
- `QUICKSTART_INSTRUCTIONS.md` - 1-command onboarding runbook & Daily Operator Trigger Matrix.
- `INTERVIEW.md` - Live screen-share interview playbook (90s hook, plain-English table, 3 role pivots, 16 Q&As).
- `bootstrap.ps1` & `bootstrap.sh` - Cross-platform 1-command `.venv`, pre-commit, `init_project.py` (`--retrofit`), and VS Code wrappers.
- `.pre-commit-config.yaml` - Local pre-commit hooks (`ruff`, `mypy`, secret-hygiene, UTF-8 checks).
- `evals/golden_cases.json` - 20-case domain-adaptable deterministic evaluation dataset (`EVAL-001`–`EVAL-020`) & `ScriptedAnswerLLM` trajectory evals.
- `docs/Business_Brief_Questions.md` - Versioned Phase -1 stakeholder Q&A handout (`A / B / C` checkboxes, revision history, `CR-000` sign-off).
- `Forensics.md` - On-demand read-only audit report generated only during `AUDIT ONLY` runs.
- `init_project.py` - Zero-dependency bootstrapper (`--retrofit`, `--brief-file`, `--idea`, `--keep-bootstrap`, `--domain-brief`, `--scaffold-dirs`, `--git-init`, `--check-template`).

## Scaffold Target Layout (`src/{{PACKAGE_NAME}}/`)
- `config.py` - Pydantic settings, model identifiers, memory/token thresholds, secrets.
- `models/` - Pydantic v2 data contracts, ActionType Enum, telemetry, plans.
- `guardrails/` - Safety scoring, quarantine patterns, deterministic IAM/rollback synthesis.
- `heuristics/` - Offline deterministic rule engines, pricing catalog lookups.
- `reasoner/` - Gemini client (thinkingBudget, responseSchema), OpenRouter fallback.
- `ledger/` - SQLite WAL persistent audit store with per-op FileLock, `MemoryService`, FTS5 RRF, HITL checkpoints, & tenant semantic cache.
- `mcp/` - Dual-transport MCP server (`stdio` & SSE, `POST /v1/plans/{plan_id}/resume`) + optional A2A (`/.well-known/agent.json`, `/v1/a2a/tasks`).
- `observability.py` - OpenTelemetry spans, metrics, and structured logging.
- `cli.py` - Click console entrypoint commands (`{{PROJECT_ID}}`).

## Portable Agent Skills (`skills/`)
- `skills/<skill_name>/SKILL.md` - Portable capability manifests & typed contracts (path-traversal & symlink guarded).

## Governance Triggers & Parity
- `Refine Prompt:` | `"What is the first step?"` | `AUDIT BRIEF` (`Phase -1.5`) | `Where did we leave off?` | `Execute Phase <N>` | `AUDIT ONLY` | `CR-GUARD` | `Enhance Template:` | `⚠️ GOVERNANCE REMOVAL / CONFLICT GATE` | `Recommended Model Tier:` | `UNGROUNDED_CITATION` | `RLIMIT_DATA` | `uv lock --check` | `release-container.yml` | `test_deploy_manifests.py` (`uid=10001,gid=10001`) | `rollback_tag` | `check-env` | `cosign` | `PLAN_SIGNING_SECRET_PREVIOUS` | `python init_project.py --check-template`

## Test Suite Layout (`tests/`)
- `test_schemas.py` - Contract validation, ActionType enum allowlist tests.
- `test_heuristics.py` - Heuristic rule coverage, catalog fallback verification.
- `test_reasoner.py` - LLM reasoning, responseSchema sanitization, cascade tests.
- `test_mcp.py` - stdio and SSE transport protocols, 10MB limits, auth verification.
- `test_ledger.py` - SQLite WAL concurrency, MVCC read-bypass, migration tests.
- `test_phase9_hardening.py` - Cryptographic HMAC, anti-replay, Unicode normalization.
