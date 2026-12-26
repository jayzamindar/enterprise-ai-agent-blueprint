# {{PROJECT_TITLE}} (`{{PROJECT_ID}}`) — Interactive Architecture Motion Studio

> **Zero-Build, 100% Offline Architecture Visualizer**
> Includes **View 1 (`{{PROJECT_TITLE}}` — 4-Act Guardrail Flight Simulator)** and **View 2 (`Enterprise AI Agent Blueprint v1.9.3` — 2-Tier Blueprint-to-Production Factory)** inside a single zero-scroll `100vh` HTML5/SVG studio (`external_cdn_refs: 0`).

---

## 1. 1-Command Quick Launch (Zero Server, Zero Build, 100% Offline)

- **Windows (PowerShell):**
  ```powershell
  Start-Process project_motion_architecture_demo/architecture_motion_studio.html
  ```
- **macOS:**
  ```bash
  open project_motion_architecture_demo/architecture_motion_studio.html
  ```
- **Linux:**
  ```bash
  xdg-open project_motion_architecture_demo/architecture_motion_studio.html
  ```

> **Tip:** Press **`F11`** in Chrome or Edge for zero-scroll `100vh` full-screen mode (`1920x1080` recommended). GitHub renders `.html` files as raw source code, so always launch [`architecture_motion_studio.html`](./architecture_motion_studio.html) locally.

---

## 2. View 1 & View 2 Overview

| View | Target | What It Demonstrates |
|---|---|---|
| **View 1** | **4-Act Guardrail Flight Simulator (`#view1-domain-config`)** | Driven by `<script id="view1-domain-config" type="application/json">` (proof chips, 11 node titles/subtitles/`NODE_INFO`, PII masking examples, Act 1–4 flows, and `Deterministic Verification Sandbox`). Demonstrates `Act 1` Green Auto-Execution (`Risk 1`), `Act 2` Red Prompt-Injection Block (`QUARANTINE`), `Act 3` Amber Reviewer HITL + LIFO Saga Rollback (`Risk >= 3`), `Act 4` Cyan Pure-Python `Decimal` Sandbox (`0.00` drift), Nodes `1`–`11`, Split MCP Gateways, and canonical JSON HMAC-SHA256 `decision_ledger` receipts. |
| **View 2** | **2-Tier Blueprint-to-Production Factory (`Tabs A–D`)** | 5-Stage Blueprint Assembly Pipeline (`1160x165` SVG + `🔁 Auto-Loop`), **10 Tier-2 Modules & 2 Domain Packs** (`Tab A`), **6 Architectures & 6 Industries** (`Tab B`), **Anti-Laziness & Token Guardrails** (`Tab C`), and **Tab D · Golden Path & Build Lifecycle**. |

> **Simultaneous Atomic Doc, Diagram & Motion Studio Sync Guardrail:** Every phase build, feature addition, or retrofit must update code, all affected `.md` files (`README.md`, `PROJECT_MAP.md`, `AUDIT_REMEDIATION_LOG.md`, `BUILD_PROMPT.md`), all Mermaid diagrams/flows in `README.md`, and `#view1-domain-config` in [`architecture_motion_studio.html`](./architecture_motion_studio.html) simultaneously in the same phase/commit (never deferred), while keeping View 2 (`#view-2` / `tab-a`–`tab-d`) intact.
>
> **XSS & Script-Block Escaping Rule (`#view1-domain-config`):** All dynamic strings from `#view1-domain-config` or `V2_ITEMS` interpolated into `innerHTML` (`brandTitle`, `proofStrip`, `nodeDetailText`, `v2CardPitch`) must pass through `escapeHtml(...)` so literal `<...>` tags (such as `</untrusted_telemetry_data>`) are never stripped or parsed as HTML. Additionally, any literal `</script>` sequence inside the `#view1-domain-config` JSON block must be escaped as `<\/script>` so the HTML parser never prematurely closes the `<script type="application/json">` tag.

---

## 3. View 2 · Tab D: Golden Path & Build Lifecycle

Click **Tab D · Golden Path & Build Lifecycle** inside View 2 of [`architecture_motion_studio.html`](./architecture_motion_studio.html) to walk through:
1. **6-Role Gold-Standard Assembly Line (Git Worktree Isolated):** Interactive SVG + role cards for `1. Memory` (`GEMINI.md` / `PROJECT_MAP.md`), `2. Orchestrator` (`CR-000` / `Enterprise_Blueprint.md`), `3. Worker` (`git worktree add ../{{PROJECT_ID}}-*`), `4. Verifier` (`ruff` / `mypy` / `pytest >=90%`), `5. Evals & Judge` (`evals/golden_cases.json`), and `6. Human Gate` (`AUDIT ONLY` / `SHADOW_MODE`).
2. **Enterprise Delivery Gates Stepper (`Phase -1` → `Gate 5` → `Cutover`):** Fail-closed progression through `Phase -1` (`Business_Brief_Questions.md`), `Gate 0A` (`evals/golden_cases.json`), `Gate 0B` (`scripts/verify_skeleton.py`), `Phase 1..4` (`src/{{PACKAGE_NAME}}/`), `Gate 5` (`SHADOW_MODE=true`), and `Cutover` (`POLICY_MODE=ENFORCE`).
3. **Before vs. After Engineering Comparison Matrix:** Contrasts ad-hoc vibe coding (`QUARANTINE`) against the governed assembly line (`ENFORCE`) across Context & Memory, Scope & Handoff, Parallel Isolation, Verification & Math, and Release & Rollback.
4. **Interactive Shadow-to-Production & FinOps Simulator:** Click **Scenario A — Routine Execution** (`GREEN #1b5e20`, `97%` confidence, `$0.004`, auto-promote), **Scenario B — Edge-Case Ambiguity** (`YELLOW #b26a00`, `81%` confidence, `$0.018`, hold in `SHADOW_MODE` / HITL), or **Scenario C — Prompt Injection / Runaway Loop** (`RED #c62828 / QUARANTINE #4a0007`, `max_session_token_budget` `500,000` breach / forbidden tool call, fail-closed circuit breaker + LIFO Saga rollback) synced with `src/{{PACKAGE_NAME}}/config.py` FinOps defaults.
