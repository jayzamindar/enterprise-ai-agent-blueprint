# {{PROJECT_TITLE}} (`{{PROJECT_ID}}`)

[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=github-actions&logoColor=white)](.github/workflows/ci.yml)
[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Coverage >=90%](https://img.shields.io/badge/Coverage-%E2%89%A590%25-2EA44F)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Release](https://img.shields.io/badge/Release-v1.0.0-blue)](Enterprise_Blueprint.md)

> **{{PROJECT_TITLE}} eliminates unverified AI execution risks by pairing constrained LLM reasoning with deterministic guardrails, cryptographic HMAC-SHA256 plan sealing, and offline heuristic fallbacks inside a {{MAX_MEMORY_MB}}MB container.**

---

## 1. System Architecture & Message Flow

### 1a. Numbered End-to-End Data & MCP Flow (0–8)

```mermaid
flowchart LR
    C["0. Client / MCP Host<br/>(CLI / stdio / SSE)"] -->|"1. Authenticated Request<br/>(<=10MB, HMAC / API Key)"| GW["2. FastAPI / MCP Gateway<br/>(Timing-Safe Auth & Body Cap)"]
    GW -->|"3. Sanitized Input<br/>(&lt;untrusted_telemetry_data&gt;)"| R["4. Primary LLM Reasoner<br/>(Gemini + responseSchema)"]
    R -.->|"4a. Cascade on Error/OOM"| FB["4b. Secondary / Tertiary<br/>(OpenRouter -> Heuristics)"]
    R -->|"5. Proposed Action Plan"| GE["6. GuardrailEngine<br/>(ActionType Enum & Overwrite)"]
    FB -->|"5. Fallback Plan"| GE
    GE -->|"7. Signed Plan (HMAC-SHA256)<br/>+ Quarantine Check"| DB["8. SQLite WAL Ledger<br/>(data/{{DB_PREFIX}}_ledger.db)"]
```

### 1b. Pipeline Task Summary Table (T001–T008)

| Task ID | Pipeline Stage | Primary Component | Security / Reliability Invariant |
| :--- | :--- | :--- | :--- |
| **T001** | Request Ingress & Auth | `src/{{PACKAGE_NAME}}/mcp/` | Timing-safe `hmac.compare_digest()` + `SensitiveQueryParamFilter` |
| **T002** | Streaming Body Guard | `src/{{PACKAGE_NAME}}/mcp/` | Dual-layer 10MB (`10,485,760` bytes) cap before heap buffering |
| **T003** | Input Normalization | `src/{{PACKAGE_NAME}}/models/` | Unicode NFKC normalization + `<untrusted_telemetry_data>` tags |
| **T004** | Primary Reasoning | `src/{{PACKAGE_NAME}}/reasoner/` | OpenAPI 3.0 sanitized `responseSchema`, capped at `{{MAX_OUTPUT_TOKENS}}` tokens |
| **T005** | Resilience Cascade | `src/{{PACKAGE_NAME}}/reasoner/` | Total exception cascade + `{{MEMORY_WATCH_MB}}MB` RAM ceiling watchdog |
| **T006** | Deterministic Guardrails | `src/{{PACKAGE_NAME}}/guardrails/` | Canonical `ActionType` Enum allowlist + deterministic template overwrite |
| **T007** | Cryptographic Sealing | `src/{{PACKAGE_NAME}}/guardrails/` | Canonical JSON HMAC-SHA256 signature + `<=300s` anti-replay TTL |
| **T008** | Audit Persistence | `src/{{PACKAGE_NAME}}/ledger/` | SQLite WAL MVCC read-bypass + per-op `FileLock` on writes + JSONL rotation |

### 1c. T001 Main Orchestration Walkthrough

```mermaid
flowchart TD
    S0["0. Receive Payload via CLI / stdio / SSE"] --> S1{"1. Body <= 10MB &<br/>API Key Valid?"}
    S1 -->|"No"| R1["1a. Reject Fail-Closed (HTTP 401 / 413)"]
    S1 -->|"Yes"| S2["2. Normalize NFKC & Check Idempotency Key"]
    S2 --> S3["3. Invoke Primary Reasoner (or Cascade to Tertiary)"]
    S3 --> S4{"4. Action in Allowlist &<br/>Risk &lt; 3 or Mitigated?"}
    S4 -->|"No"| Q1["4a. Quarantine Plan (quarantined=True)"]
    S4 -->|"Yes"| S5["5. Deterministically Overwrite Execution Payload"]
    Q1 --> S6["6. Seal with HMAC-SHA256 & Persist to SQLite WAL"]
    S5 --> S6
    S6 --> S7["7. Emit OpenTelemetry Span & Return Signed Response"]
```

**Screen-Share Guide (4-Step Walkthrough):**
- **Step 0–1 (Perimeter Defense):** Point to the 10MB streaming byte counter and `hmac.compare_digest()` auth gate that block DoS and timing attacks before any JSON parsing occurs.
- **Step 2–3 (Resilient Reasoning):** Highlight `<untrusted_telemetry_data>` prompt isolation, OpenAPI 3.0 `responseSchema` sanitization, and the 3-tier Gemini → OpenRouter → Deterministic Heuristics cascade.
- **Step 4–5 (Zero-Hallucination Guardrails):** Emphasize that LLM-generated commands are never executed directly; `GuardrailEngine` enforces the `ActionType` Enum and deterministically overwrites execution payloads.
- **Step 6–7 (Tamper-Evident Ledger):** Show the canonical JSON HMAC-SHA256 signature (`<=300s` TTL) written under per-operation `FileLock` while reads bypass locks via SQLite WAL MVCC.

### 1d. Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Received: 0. Request Accepted
    Received --> Validated: 1. Auth & 10MB Cap Passed
    Received --> Rejected: 1a. HTTP 401 / 413 Fail-Closed
    Validated --> Reasoned: 2. Primary / Fallback Plan Generated
    Reasoned --> Quarantined: 3a. Invalid Enum or Unmitigated Risk >= 3
    Reasoned --> Sealed: 3b. Deterministic Overwrite + HMAC-SHA256
    Quarantined --> Persisted: 4. Recorded in SQLite WAL Ledger
    Sealed --> Persisted: 4. Recorded in SQLite WAL Ledger
    Persisted --> [*]: 5. OTel Span Flushed & Response Sent
```

### 1e. End-to-End Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    participant Client as 0. Client / MCP Host
    participant Gateway as 1. FastAPI / MCP Gateway
    participant Reasoner as 2. Multi-Tier Reasoner
    participant Guardrail as 3. GuardrailEngine
    participant Ledger as 4. SQLite WAL Ledger

    Client->>Gateway: 0. Submit request (<=10MB, API Key)
    Gateway->>Gateway: 1. Verify HMAC/API Key & NFKC normalize
    Gateway->>Reasoner: 2. Evaluate wrapped telemetry
    Reasoner-->>Gateway: 3. Return structured proposal (or cascade to Tertiary)
    Gateway->>Guardrail: 4. Validate ActionType Enum & risk score
    Guardrail->>Guardrail: 5. Overwrite payload & sign canonical JSON (HMAC-SHA256)
    Guardrail->>Ledger: 6. Acquire per-op FileLock & append signed plan
    Ledger-->>Client: 7. Return sealed plan + audit receipt
```

### 1f. Architecture & Agent Execution Graph Walkthrough (Color-Coded N-Tier HITL Governance)

<!-- Adaptive N-Tier Governance Instruction: Before finalizing README.md, the AI agent MUST inspect src/{{PACKAGE_NAME}}/ (specifically models/, guardrails/risk_scorer.py, guardrails/quarantine.py, and any multi-agent graph or MCP orchestrator) to dynamically determine the exact number of governance/execution tiers (N = 3, 4, or 5 tiers) required by the domain. Never blindly hardcode a fixed tier count if the domain defines 4 or 5 distinct risk/approval paths. Update the Mermaid flowchart nodes, classDef legend, and Tier-by-Tier Governance Matrix Table below so N and every ActionType/risk threshold match the real shipped code. -->

```mermaid
flowchart TD
    N0["0. Ingress & Perimeter Gate<br/>(Auth, 10MB Cap, NFKC, Idempotency)"] --> N1["1. Multi-Tier Reasoner & Context Graph<br/>(Gemini -> OpenRouter -> Heuristics)"]
    N1 --> N2{"2. GuardrailEngine Risk &<br/>ActionType Enum Classifier"}
    N2 -->|"Tier 1: Risk 1 (Low / Read-Only)"| T1["3. Tier 1: Auto-Approved Execution<br/>(Deterministic Overwrite + HMAC Seal)"]
    N2 -->|"Tier 2: Risk 2 (Bounded / Reversible)"| T2["4. Tier 2: Automated Policy & Math Gate<br/>(Safety Floors + Deterministic Rollback)"]
    N2 -->|"Tier 3+: Risk 3-4 (High Impact / Mitigated)"| T3["5. Tier 3+: Human-in-the-Loop Sign-Off<br/>(HITL Approval Token + <=300s TTL)"]
    N2 -->|"Fail-Closed: Invalid Enum / Risk 5 / Unmitigated"| T4["6. Fail-Closed Quarantine / Hard Reject<br/>(quarantined=True, Zero Execution)"]
    T1 --> N7["7. SQLite WAL Ledger & OTel Audit Trail<br/>(Per-Op FileLock + JSONL Receipt)"]
    T2 --> N7
    T3 --> N7
    T4 --> N7

    classDef ingress fill:#263238,stroke:#90a4ae,stroke-width:2px,color:#ffffff;
    classDef tier1 fill:#1b5e20,stroke:#66bb6a,stroke-width:2px,color:#ffffff;
    classDef tier2 fill:#0d47a1,stroke:#42a5f5,stroke-width:2px,color:#ffffff;
    classDef tier3 fill:#e65100,stroke:#ffa726,stroke-width:2px,color:#ffffff;
    classDef tier4 fill:#b71c1c,stroke:#ef5350,stroke-width:2px,color:#ffffff;

    class N0,N1,N2,N7 ingress;
    class T1 tier1;
    class T2 tier2;
    class T3 tier3;
    class T4 tier4;
```

| Governance Tier | Color Legend | Trigger Condition (`src/{{PACKAGE_NAME}}/`) | Automated vs. Human Gate | Audit Trail & Persistence |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Auto-Approved** | Green (`#1b5e20`) | Valid `ActionType` Enum, Safety Risk Score `1`, read-only or zero-blast-radius intent | **100% Automated** — Deterministic payload overwrite & canonical HMAC-SHA256 seal | Sealed plan + OTel span written to SQLite WAL ledger |
| **Tier 2: Policy & Math Gate** | Blue (`#0d47a1`) | Valid `ActionType` Enum, Safety Risk Score `2`, reversible mutation passing domain safety floors | **Automated Policy Gate** — Verified against heuristic thresholds & deterministic rollback | Signed plan (`<=300s` TTL) + rollback script persisted |
| **Tier 3+: HITL Sign-Off** | Amber (`#e65100`) | Safety Risk Score `3–4` (or domain-specific N-tier escalation) with validated mitigation & rollback | **Human-in-the-Loop (HITL)** — Blocks execution until operator approval & anti-replay nonce check | Pending/approved HITL state + operator identity logged |
| **Fail-Closed Quarantine** | Red (`#b71c1c`) | Unlisted `ActionType` Enum, Risk Score `5`, missing mitigation/rollback, or `CatalogNotFoundError` | **Hard Rejection** — `quarantined=True`, zero command execution, fail-closed response | Quarantine reason code + raw proposal sealed in ledger |

> **Semantic Color-Harmony Guardrail (Traffic-Light Override Rule):**
> Preserve the default 4-tier palette above (`#1b5e20` Green, `#0d47a1` Blue, `#e65100` Amber, `#b71c1c` Red) for numeric/policy tiers. However, whenever a domain's governance tiers explicitly use Traffic-Light color names (`GREEN` / `YELLOW` / `RED` + `QUARANTINE`), the Mermaid `classDef` fills **MUST** match the named color 1:1—never rendering a `YELLOW` label in Blue or a `RED` label in Orange:
> - `classDef tier1Green fill:#1b5e20,stroke:#4caf50,color:#ffffff;`
> - `classDef tier2Yellow fill:#b26a00,stroke:#fbc02d,color:#ffffff;`
> - `classDef tier3Red fill:#c62828,stroke:#ef5350,color:#ffffff;`
> - `classDef quarantine fill:#4a0007,stroke:#d32f2f,color:#ffffff;`

---

## 2. Key Architectural Highlights

<!-- Mandatory Inventory Rule: Explicitly highlight the concrete AI frameworks, orchestration libraries, vector stores, databases, and observability tools actually installed in pyproject.toml and imported in src/. Never list any tool not used in the repository. -->

- **Zero-Hallucination Execution:** LLMs propose structured intent; `GuardrailEngine` validates against the strict `ActionType` Enum and deterministically overwrites all executable payloads.
- **3-Tier Evaluation Uptime:** Seamless fallback from Primary Gemini (`thinkingBudget=2048`, max `{{MAX_OUTPUT_TOKENS}}` output tokens) → Secondary OpenRouter → Tertiary offline Deterministic Heuristics.
- **Cryptographic Tamper-Evidence:** Canonical JSON serialization (`sort_keys=True, separators=(',', ':')`) sealed with `PLAN_SIGNING_SECRET` HMAC-SHA256 and `<=300s` anti-replay TTL.
- **MVCC Concurrency & {{MAX_MEMORY_MB}}MB Footprint:** SQLite WAL mode with `FileLock` on writes only, thread-offloaded async I/O, and streaming 10MB request caps.

---

## 3. Tech Stack & Rationale

<!-- Mandatory Inventory Rule: List every concrete AI framework, orchestration library, vector store, database, and observability tool actually installed in pyproject.toml and imported in src/ (e.g., LangGraph, LangChain, LangSmith, CrewAI, AutoGen, Google ADK, MCP SDK, PostgreSQL + pgvector, Pinecone, Chroma, FAISS, OpenTelemetry), explaining why each was chosen over alternatives. Strictly forbid listing unused tools. -->

| Layer | Technology (Verified in `pyproject.toml` & `src/`) | Architectural Rationale (Why Chosen Over Alternatives) |
| :--- | :--- | :--- |
| **Runtime** | Python 3.13+ (`python:3.13-slim`) | Modern typing, `asyncio` performance, minimal non-root container footprint |
| **Validation** | Pydantic v2 (`extra="forbid", frozen=True`) | Immutable data contracts and strict JSON Schema generation |
| **AI Orchestration** | {{ORCHESTRATION_POLICY}} | Typed multi-tier reasoning with cost and RAM circuit breakers |
| **API & MCP** | FastAPI + Uvicorn + Starlette SSE + `stdio` | Dual-transport MCP (`{{MCP_URI_PREFIX}}://`) with streaming 10MB body guard |
| **Persistence / Vector** | SQLite WAL + `filelock` + JSONL | Zero-infrastructure ACID audit ledger with non-blocking MVCC reads |
| **Observability** | OpenTelemetry API/SDK + JSON logs | Vendor-neutral tracing, metrics, and secret-scrubbed access logs |
| **Quality Gates** | `ruff`, `mypy`, `pytest-cov`, `pytest-timeout` | Enforces $\ge 90\%$ coverage, strict typing, and deadlock prevention |

---

## 4. Project Structure & Specifications Hub

### Core Specifications (`docs/`)
- [User Requirements Document (`docs/URD.md`)](docs/URD.md) — Personas, domain workflows, and use cases.
- [Product Requirements Document (`docs/PRD.md`)](docs/PRD.md) — Functional capabilities, NFRs, and KPIs.
- [Technical Requirements Document (`docs/TRD.md`)](docs/TRD.md) — Data contracts, HMAC formulas, MCP schemas, and limits.
- [System Architecture (`docs/ARCHITECTURE.md`)](docs/ARCHITECTURE.md) — Numbered C4 diagrams, sequence flows, and subsystem boundaries.
- [Deployment Guide (`docs/{{CLOUD_DEPLOYMENT_GUIDE}}`)](docs/{{CLOUD_DEPLOYMENT_GUIDE}}) — Turnkey deployment runbook for {{DEPLOY_TARGET_LABEL}}.
- [Monitoring & Observability (`docs/MONITORING_AND_OBSERVABILITY.md`)](docs/MONITORING_AND_OBSERVABILITY.md) — Four Golden Signals, telemetry, and alerting.
- [Manual Testing & Live Data Guide](docs/MANUAL_TESTING_GUIDE.md) — Copy-pasteable PowerShell/Bash commands, sample JSON payloads, and end-to-end live walkthroughs.

### Governance, Study Guides & Audit Logs
- [Master Engineering Handbook (`GEMINI.md`)](GEMINI.md) — Non-negotiable security invariants and engineering standards.
- [Master Production Blueprint (`Enterprise_Blueprint.md`)](Enterprise_Blueprint.md) — Phase-by-phase build checklist and Definition of Done.
- [Executive Study Cheatsheet (`CHEATSHEET.md`)](CHEATSHEET.md) — 45-second screen-share hook, quick-recall table, trade-offs, and 12 Principal AI Architect Q&As.
- [Compact Repository Index (`PROJECT_MAP.md`)](PROJECT_MAP.md) — Module-to-symbol map for targeted context reads.
- [Prompt Registry (`modular_prompt.md`)](modular_prompt.md) — Centralized versioned prompt catalog.
- [Debug & Loophole Registry (`Blueprint_Debug_Log.md`)](Blueprint_Debug_Log.md) — Historical incident resolutions and edge-case traps.
- [Audit Remediation Log (`AUDIT_REMEDIATION_LOG.md`)](AUDIT_REMEDIATION_LOG.md) — Phase completion and security remediation trail.

---

## 5. Quickstart & Multi-Cloud Installation

```bash
# 1. Create virtual environment and install in editable mode
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

# 2. Configure required secrets (fail-closed in production)
export ENVIRONMENT=development
export PLAN_SIGNING_SECRET="replace-with-32-byte-secret"
export {{ENV_PREFIX}}_WEBHOOK_SECRET="replace-with-webhook-secret"
export MCP_API_KEY="replace-with-mcp-api-key"

# 3. Run CLI or launch MCP server
{{PROJECT_ID}} --help
{{PROJECT_ID}} serve --transport sse --port 8080
```

For production containerization and cloud deployment (`{{DEPLOY_TARGET_LABEL}}`), follow [docs/{{CLOUD_DEPLOYMENT_GUIDE}}](docs/{{CLOUD_DEPLOYMENT_GUIDE}}).

---

## 6. Verification & Quality Gates

Run the consolidated local verification gate before every commit or phase sign-off:

```bash
ruff check src/ tests/ && ruff format --check src/ tests/ && mypy src/ && pytest -q --tb=short --cov=src/{{PACKAGE_NAME}} --cov-report=term:skip-covered --cov-fail-under=90
```
