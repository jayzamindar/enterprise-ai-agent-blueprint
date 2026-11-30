# CLAUDE.md — Universal Agent Entrypoint Pointer

> **Model-Agnostic Governance Rule:** Whether you are Claude, Qwen, DeepSeek, GPT, Cline, or any other autonomous coding agent, you **MUST** load and strictly enforce [`GEMINI.md`](GEMINI.md) and [`Enterprise_Blueprint.md`](Enterprise_Blueprint.md) as the single source of truth for this repository.

## Mandatory Startup & Execution Protocol

1. **Phase -1: Interactive Architect PLAN Mode & Domain Bootstrapper (Mandatory First Action):**
   - Inspect `GEMINI.md` and `Enterprise_Blueprint.md`. If they still contain `[DOMAIN REFERENCE: FINOPS]` or `[DOMAIN REFERENCE: CLOUD FINOPS]` defaults and the user provides or uploads a `URD.md`, `PRD.md`, `docs/BUSINESS_BRIEF.md`, or initial business prompt, **DO NOT write application code or jump ahead**. You **MUST** enter **Architect PLAN Mode** first:
     a. **Requirement Gap Analysis & Clarifying Questions:** Extract business goals, data sensitivity/PII, latency/RAM bounds, and compliance rules; ask 3–5 targeted clarifying questions if critical constraints are ambiguous.
     b. **Industry Best-Practice Tech Stack & Trade-Off Recommendation:** Present a structured trade-off comparison (e.g., PostgreSQL + `pgvector` vs. Pinecone vs. FAISS/Chroma; MCP dual-transport `stdio`/`SSE` + LangGraph vs. direct SDKs; SQLite WAL vs. managed relational persistence) and ask the user to confirm.
     c. **Automatic Domain Adaptation (Upon Approval):** Rewrite `[PROJECT_CONFIGURATION]` and all `[DOMAIN REFERENCE]` sections across `GEMINI.md` and `Enterprise_Blueprint.md` (canonical `ActionType` Enum, deterministic rules, execution payload templates, MCP tools/URIs, and target databases) before proceeding to Phase 0/Phase 1.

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
