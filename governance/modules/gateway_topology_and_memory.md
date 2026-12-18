# Tier-2 Module: Split Gateway Topology, Credential Brokering, A2A & Governed Memory (`gateway_topology_and_memory.md`)

> **Loaded on Demand For:** Phases `3`, `5.9`, `5.13`, `6.5`, `6.8`, `9`, and `11` (keeps `GEMINI.md <= 240` and `Enterprise_Blueprint.md <= 260` lines).

## 1. Split `read-gateway` vs. `ops-gateway` MCP Topology (`Task 5.13`)
1. **Read/Write Blast-Radius Separation:** Partition MCP tools across two logically isolated gateway boundaries:
   - **`read-gateway`:** Hosts read-only discovery, RAG retrieval, `MemoryService` recall, and pure-Python verification sandbox tools. Opens SQLite WAL in `mode=ro` (lock-free MVCC reads) and holds **zero** write-capable ERP/DB/cloud credentials.
   - **`ops-gateway`:** Hosts all state-mutating tools (`Risk >= 2`, Saga forward/compensator tools, PII re-hydration). Enforces Cedar `ALLOW`, `hitl_checkpoints` verification, `FileLock` + `BEGIN IMMEDIATE` writes, and `idempotency_key` deduplication.
2. **Deployment Profile Adaptation (`{{MAX_MEMORY_MB}}MB` Golden Path vs. Multi-Container):**
   - On the `{{MAX_MEMORY_MB}}MB` single-container Golden Path, run `read-gateway` and `ops-gateway` as isolated FastAPI/MCP routers or `RLIMIT_DATA`-bounded worker processes sharing `{{MAX_MEMORY_MB}}MB`.
   - In multi-container / Kubernetes profiles, deploy `read-gateway` and `ops-gateway` as separate pods/services with independent network policies and secret mounts.

## 2. Outbound Credential Brokering (Zero-Secret Agents) (`Task 5.13`)
1. **Zero Static Secrets in Agent Context:** LLM agents and prompt runtimes **MUST** hold zero static ERP, database, or Databricks credentials in prompts, tool schemas, or agent environment variables.
2. **JIT Claim-to-Secret Exchange:** Enforce the strict sequence: `Inbound JWT / X-Principal-Key Auth` → `Cedar ALLOW Evaluation` → `ops-gateway` Credential Broker exchanges verified principal claims for a single-use, scope-attenuated JIT credential (`<= 300s` TTL).
3. **Post-Call Scrubbing:** Zero/discard JIT credentials immediately after tool execution; never emit brokered tokens to LLM context, `decision_ledger`, JSONL logs, or OpenTelemetry spans.

## 3. Unified `A2ATaskEnvelope` & Scope Attenuation (`Task 5.9`)
1. **Canonical Delegation Envelope:** Extend [`mcp_and_concurrency.md`](mcp_and_concurrency.md) Section 3 with `A2ATaskEnvelope` (`ConfigDict(extra="forbid", frozen=True)`):
   - `parent_trace_id`: Bound to W3C `traceparent` for cross-agent OTel correlation.
   - `hop_count`: Monotonically incremented integer (`0 <= hop_count <= 5`) unifying and bounding `delegation_depth`; reject `hop_count > 5` fail-closed.
   - `visited_agents`: Ordered tuple of agent IDs for cycle detection (`agent_id in visited_agents` → reject fail-closed).
   - `attenuated_scopes`: Scopes permitted to the downstream peer, strictly constrained by `child_scopes <= parent_scopes` (no privilege escalation across hops).

## 4. Governed Long-Term `MemoryService` (`(tenant_id, user_id, agent_id)`) (`Task 6.8`)
1. **3-Tuple Partitioning:** Refine [`rag_and_memory.md`](rag_and_memory.md) Section 3 additively so all `MemoryService` reads and writes partition strictly by `(tenant_id, user_id, agent_id)` (`WHERE tenant_id = ? AND user_id = ? AND agent_id = ?`), rejecting empty `tenant_id`, `user_id`, or `agent_id`.
2. **Cedar Gating & Bidirectional Sanitization:** Evaluate `policies/*.cedar` before memory read/write; enforce write-time and recall-time PII/injection sanitization, Unicode `NFKC` normalization, `<untrusted_telemetry_data>` recall wrapping, `top_k <= 5` (`< 1,500` tokens), and `LONG_TERM_MEMORY_TTL_DAYS=90` expiration.
