# CLAUDE.md — Universal Agent Entrypoint Pointer

> **Model-Agnostic Governance Rule:** Whether you are Claude, Qwen, DeepSeek, GPT, Cline, or any other autonomous coding agent, you **MUST** load and strictly enforce [`GEMINI.md`](GEMINI.md) and [`Enterprise_Blueprint.md`](Enterprise_Blueprint.md) as the single source of truth for this repository.

## Mandatory Startup & Execution Protocol

1. **Phase -1: Hard-Gated Interactive Architect PLAN Mode & Domain Bootstrapper (Mandatory First Action):**
   - Inspect `GEMINI.md` and `Enterprise_Blueprint.md`. If they still contain `[DOMAIN REFERENCE: FINOPS]` or `[DOMAIN REFERENCE: CLOUD FINOPS]` defaults and the user provides or uploads a `URD.md`, `PRD.md`, `docs/BUSINESS_BRIEF.md`, or initial business prompt—even if requirements appear clear—you are **strictly forbidden** from modifying `GEMINI.md`, `Enterprise_Blueprint.md`, or creating `src/` code until you output all 5 items below and receive `"APPROVED"`:
     a. **Requirement Gap Analysis & 3–5 Clarifying Questions:** Cover scale, latency SLA, PII/compliance, offline fallback needs, and budget.
     b. **Active Coding Model Selection & Pricing Confirmation:** Ask which AI coding model(s) are building the project (e.g., Gemini 3.8 Flash / Hydrogen, Claude 3.7/4 Sonnet, Qwen 2.5 Coder 32B, DeepSeek R1/V3, GPT-4o) and confirm per-1M input/output token rates labeled `[User-Confirmed Rate]` or `[Estimated Planning Rate]` (never fabricating unverified prices).
     c. **Tech Stack & Trade-Off Matrix with Devil's Advocate Pushback:** Compare 2–3 concrete options (e.g., `PostgreSQL + pgvector` vs. `Pinecone` vs. `FAISS/Chroma`; `MCP dual-transport + LangGraph` vs. `Direct Typed SDK`; `SQLite WAL` vs. `Managed Postgres`) and explicitly push back if a requested tool is over-engineered, violates the `{{MAX_MEMORY_MB}}MB` RAM ceiling, or adds unnecessary cost/latency.
     d. **Upfront Build Token & Cost Budget Table:** Generate a phase-by-phase estimation table (`Phase -1` through `Phase 12`) in `AUDIT_REMEDIATION_LOG.md` under **Section 3: Build Token & Cost FinOps Ledger** (`| Phase | Active Model | Est. Input Tokens | Est. Output Tokens | Actual/Measured Tokens | Rate ($/1M In / Out) | Est. Cost (USD) | Actual Cost (USD) | Source (Measured vs. Est.) |`).
     e. **Proposed Domain Contract Preview & HALT:** Show the exact proposed `ActionType` Literal Enum, deterministic rules, and `{{MCP_URI_PREFIX}}://` URI prefix, then **HALT** and ask the user to reply `"APPROVED"` before rewriting `[PROJECT_CONFIGURATION]` and `[DOMAIN REFERENCE]` sections.

2. **Targeted Context Reads (`PROJECT_MAP.md`):**
   - Read `PROJECT_MAP.md` first, then read only the active phase in `Enterprise_Blueprint.md`, the relevant section of `docs/TRD.md`, and the 2–4 target files for the current turn.

3. **Non-Negotiable Engineering, Anti-Amnesia & Security Standards (`GEMINI.md`):**
   - **Pre-Flight Invariant Echo:** Before writing/modifying Python code, emit a 4-line Pre-Flight Check: `(1) Active Phase/Task IDs, (2) Pydantic v2 extra='forbid', frozen=True, (3) explicit encoding='utf-8' I/O, (4) zero self-mocking / >=90% coverage`.
   - **No Silent Assumptions & Import-Verified Inventory:** Never silently invent magic numbers for unspecified fields/thresholds—flag assumptions and ask. Every library in `README.md`/`CHEATSHEET.md` must be verified against `pyproject.toml` and `src/` imports.
   - Canonical JSON HMAC-SHA256 signing (`sort_keys=True, separators=(',', ':')`), timing-safe `hmac.compare_digest()`, 10MB streaming body ceiling, and SQLite WAL MVCC read-bypass with per-operation `FileLock` on writes.
   - Zero test tampering, zero self-mocking of internal guardrails, and verbatim `git diff --stat` (or `git status --short`) + `ruff`/`mypy`/`pytest` terminal output before marking any task `[x]`.

4. **Visual & Study Documentation Standards:**
   - Generate `README.md` from `README_TEMPLATE.md` and keep all Mermaid diagrams in `README.md` and `docs/ARCHITECTURE.md` sequentially numbered (`0., 1., 2., 3...`).
   - Generate `README.md` Section `1f. Architecture & Agent Execution Graph Walkthrough (Color-Coded N-Tier HITL Governance)` by inspecting the actual `src/` risk tiers (`models/`, `guardrails/risk_scorer.py`, `guardrails/quarantine.py`), `ActionType` Enum, and orchestration graph so the tier count (`N` = 3, 4, or 5 tiers) and Mermaid `classDef` color legend always match the real code, and enforce semantic color harmony so Traffic-Light tier labels (`GREEN` / `YELLOW` / `RED` / `QUARANTINE`) map 1:1 to matching hex fills (`#1b5e20`, `#b26a00`, `#c62828`, `#4a0007`).
   - Maintain `CHEATSHEET.md` with a 45-second screen-share opening hook, quick-recall module & terminology table, architectural trade-off defenses, and 12 Principal AI Architect & Security interview Q&As grounded in the codebase.
   - Author `docs/MANUAL_TESTING_GUIDE.md` grounded in shipped `src/` schemas, CLI flags, HTTP endpoints, and `samples/` fixtures, with copy-pasteable Windows PowerShell & POSIX Bash commands, concrete sample JSON payloads, and CI-safe placeholder secrets (`local-demo-key`, `local-demo-secret`).

5. **Mandatory Phase Token Logging & 5-Part Fresh-Session Handoff Prompt:**
   - At the end of every phase (or when approaching context limits), update **Section 3 of `AUDIT_REMEDIATION_LOG.md`** with that phase's token consumption (exact IDE/API dashboard numbers or deterministic `chars // 4` file-I/O measurements labeled `[Est. chars//4]`) and the **Cumulative Total** row, then emit the exact **5-Part Handoff Prompt** defined in `GEMINI.md` Section 8 inside a copy-pasteable code block so the next AI session (regardless of model family) can resume cleanly.
