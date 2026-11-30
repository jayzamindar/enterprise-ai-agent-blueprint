# CLAUDE.md — Universal Agent Entrypoint Pointer

> **Model-Agnostic Governance Rule:** Whether you are Claude, Qwen, DeepSeek, GPT, Cline, or any other autonomous coding agent, you **MUST** load and strictly enforce [`GEMINI.md`](GEMINI.md) and [`Enterprise_Blueprint.md`](Enterprise_Blueprint.md) as the single source of truth for this repository.

## Mandatory Startup & Execution Protocol

1. **Phase -1: Automatic Domain Bootstrapper (Check First):**
   - Inspect `GEMINI.md` and `Enterprise_Blueprint.md`. If they still contain `[DOMAIN REFERENCE: FINOPS]` or `[DOMAIN REFERENCE: CLOUD FINOPS]` placeholders and the user provides a Business Brief, initial domain prompts, `docs/BUSINESS_BRIEF.md`, `docs/URD.md`, or `docs/PRD.md`, your **FIRST action—before writing any application code—must be to automatically rewrite all `[DOMAIN REFERENCE]` sections across `GEMINI.md` and `Enterprise_Blueprint.md`** (canonical `ActionType` Enum, deterministic rules, execution payload templates, MCP tools/URIs, and target vector/relational databases) to match the new domain.

2. **Targeted Context Reads (`PROJECT_MAP.md`):**
   - Read `PROJECT_MAP.md` first, then read only the active phase in `Enterprise_Blueprint.md`, the relevant section of `docs/TRD.md`, and the 2–4 target files for the current turn.

3. **Non-Negotiable Engineering & Security Standards (`GEMINI.md`):**
   - Strict Python 3.13+ type hints, Pydantic v2 (`extra="forbid", frozen=True`), and explicit `encoding="utf-8"` on all file I/O.
   - Canonical JSON HMAC-SHA256 signing (`sort_keys=True, separators=(',', ':')`), timing-safe `hmac.compare_digest()`, 10MB streaming body ceiling, and SQLite WAL MVCC read-bypass with per-operation `FileLock` on writes.
   - Zero test tampering, zero self-mocking of internal guardrails, and verbatim `pytest` proof before marking any task `[x]`.

4. **Visual & Study Documentation Standards:**
   - Generate `README.md` from `README_TEMPLATE.md` and keep all Mermaid diagrams in `README.md` and `docs/ARCHITECTURE.md` sequentially numbered (`0., 1., 2., 3...`).
   - Maintain `CHEATSHEET.md` with a 45-second screen-share opening hook, quick-recall module & terminology table, architectural trade-off defenses, and 12 Principal AI Architect & Security interview Q&As grounded in the codebase.

5. **Mandatory 5-Part Fresh-Session Handoff Prompt:**
   - At the end of every phase (or when approaching context limits), emit the exact **5-Part Handoff Prompt** defined in `GEMINI.md` Section 8 inside a copy-pasteable code block so the next AI session (regardless of model family) can resume cleanly.
