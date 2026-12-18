# Forward Deployed Engineer (FDE) Discovery Workshop Template (`docs/DISCOVERY_WORKSHOP_TEMPLATE.md`)

> **Project:** {{PROJECT_TITLE}} (`{{PROJECT_ID}}`) | **Standard:** Enterprise AI Agent Blueprint `v1.9.0`  
> **Purpose:** Run a structured 45-minute stakeholder discovery workshop *before* Phase `-1` (`docs/BUSINESS_BRIEF.md`) so business KPIs, deterministic boundaries, and HITL governance are locked upfront.

---

## 1. Amazon-Style Working Backwards Summary (Press Release & FAQ)
- **Customer / End-User:** `<Who benefits daily? e.g., Corporate Controller, Claims Adjuster, SRE On-Call>`
- **Core Problem Statement:** `<Quantified bottleneck, manual toil, error rate, or compliance exposure>`
- **Target North-Star KPI:** `<Baseline metric -> Target metric, e.g., 10 business days -> 3 business days, >= 99.9% audit accuracy>`
- **Why AI + Deterministic Guardrails (and Not AI Alone):** `<Explain how LLM reasoning handles unstructured ambiguity while pure-Python sandboxes, Cedar policies, and HITL checkpoints guarantee zero hallucinated mutations>`
- **Day-1 Non-Goals (Out of Scope):** `<Explicitly list what the v1.0 release will NOT automate>`

---

## 2. Stakeholder & Pain-Point Matrix

| Stakeholder / Persona | Current Manual Pain Point | Frequency / Volume | Risk if Automated Blindly | Required Guardrail / Sign-Off |
|---|---|---|---|---|
| **Primary Operator** (`<Role>`) | `<e.g., Manual CSV/PDF reconciliation>` | `<Daily / Monthly>` | `<Silent math or enum error>` | `ActionType` Enum + `Decimal` Sandbox |
| **Approver / Controller** (`<Role>`) | `<e.g., Late-stage exception review>` | `<Per Risk >= 3 event>` | `<Self-approval or replay>` | `hitl_checkpoints` (`24h` queue / `<= 300s` token, SoD) |
| **Security / Compliance** (`<Role>`) | `<e.g., PII leakage / ungrounded claims>` | `<Continuous>` | `<Data exfiltration / audit gap>` | `pii_token_vault`, Cedar `forbid-wins`, `decision_ledger` |

---

## 3. As-Is vs. To-Be Workflow (Mermaid)

```mermaid
flowchart LR
    subgraph AsIs["As-Is Manual Process"]
        A0["0. Unstructured Docs & Spreadsheets"] --> A1["1. Manual Triage & Copy-Paste"]
        A1 --> A2["2. Ad-Hoc Email Approvals"]
        A2 --> A3["3. Delayed System Posting & Audit Gaps"]
    end
    subgraph ToBe["To-Be Governed Agentic Process ({{PROJECT_ID}})"]
        B0["0. Pre-LLM PII Tokenization & read-gateway"] --> B1["1. RAG Evidence Gate (RAG_INSUFFICIENT_EVIDENCE)"]
        B1 --> B2["2. Pure-Python Decimal Sandbox & Risk Score"]
        B2 -->|"Risk 1-2"| B3["3a. Cedar ALLOW -> ops-gateway + Saga"]
        B2 -->|"Risk 3-4"| B4["3b. HITL Queue (24h TTL) -> Controller SoD"]
        B4 -->|"APPROVED (<=300s token)"| B3
        B3 --> B5["4. Append-Only decision_ledger"]
    end
```

---

## 4. Rules vs. AI vs. HITL Decision Table

| Decision / Task | Deterministic Rules (Python / Cedar) | AI Reasoning (LLM + RAG) | Human-in-the-Loop (HITL) | Rationale |
|---|---|---|---|---|
| **Math, Balances & Thresholds** | `100%` (`Decimal`, `SUM(debits)==SUM(credits)`) | Never | Escalate on mismatch | Zero floating-point or LLM math hallucination |
| **Unstructured Memo / Policy Triage** | Pre/post RAG citation gates | `100%` (inside `<untrusted_telemetry_data>`) | Escalate on `RAG_INSUFFICIENT_EVIDENCE` | AI excels at unstructured text; gates block guessing |
| **Low-Risk Reversible Action (`Risk 1–2`)** | `ActionType` + Cedar `ALLOW` + Saga | Proposes `ActionType` | Optional audit | Fast throughput with LIFO rollback safety net |
| **High-Risk / Material Action (`Risk 3–4`)** | `hitl_checkpoints` CAS + SoD (`reviewer != requester`) | Drafts proposal & evidence | **Mandatory** (`24h` queue, `<= 300s` exec token) | Segregation of duties & cryptographic accountability |
| **Invalid Enum / Missing Rollback / Injection** | Fail-closed `QUARANTINE` | Blocked | Tier-5 Security Alert | Zero-trust fail-closed defense |
