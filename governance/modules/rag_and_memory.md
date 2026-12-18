# Tier-2 Module: Hybrid RAG Retrieval, Citation Grounding, `MemoryService` & Semantic Cache (`rag_and_memory.md`)

> **Loaded on Demand For:** Phases `3.2`, `3.11`, `3.12`, `6.5`, `6.6`, `7.1`, `11.4` (keeps `GEMINI.md <= 240` and `Enterprise_Blueprint.md <= 260` lines).

## 1. Context Compaction & Telemetry Ingestion Hygiene
1. **Bounded Ingestion:** All tool-assisted file reads and metrics telemetry **MUST** enforce strict upper limits (max `800` lines or `46KB` per tool invocation). Dumping unindexed, raw multi-megabyte log files, large CSVs, or whole database dumps into reasoning prompts is strictly forbidden.
2. **Compacted Context Graphs:** Telemetry batches **MUST** be aggregated, deduplicated, and compacted into structured JSON summaries consuming `< 4,000` tokens per 50-resource batch prior to LLM reasoning ingestion. Raw, unsummarized payloads that dilute reasoning density or approach context limits must be rejected fail-closed.

## 2. Hybrid Retrieval (RRF) & Citation Grounding Invariant
1. **Reciprocal Rank Fusion (`k=60`):** RAG retrieval **MUST** fuse `SQLite FTS5` lexical search and vector similarity via Reciprocal Rank Fusion (`k=60`) with `1-indexed rank >= 1` (`1 / (k + rank)`).
2. **FTS5 Operator Sanitization (`FOR-165-003`, `F-005`):** Sanitize inbound SQLite FTS5 `MATCH` queries by stripping or quoting FTS5 operators (`NEAR`, `OR`, `AND`, `NOT`, `:`, `-`, `*`, unmatched `"`) into safe phrase/token literals so malformed input never raises `sqlite3.OperationalError`.
3. **NFKC Ingestion-Time Offsets & Fail-Closed Quarantine (`FOR-165-004`, `F-006`):**
   - Normalize `canonical_chunk_text` via Unicode `NFKC` at ingestion time **before** computing character offsets.
   - Support `list[CitationSpan]` and validate every RAG claim against an exact `chunk_id` and character span (`0 <= start_offset < end_offset <= len(canonical_chunk_text)` with exact substring match).
   - Reject empty retrieved context, unverified citations, or trivial/whitespace-only spans (`len(span_text.strip()) < 3`) fail-closed (`quarantined=True`, `quarantine_reason="UNGROUNDED_CITATION"`). Pre-generation reranker gating (`[doc_id:section:chunk_hash]` + `RAG_INSUFFICIENT_EVIDENCE`) is enforced sequentially ahead of generation per [`agentcore_and_policy.md`](agentcore_and_policy.md) Sec 9.

## 3. Cross-Session Long-Term Memory Isolation (`MemoryService` Pattern)
1. **Session vs. Long-Term Boundary:** Separate ephemeral `Session` state (short-term SQLite WAL window `< 4,000` tokens) from durable cross-session long-term memory (verified user preferences, recurring entity facts, and past remediation outcomes).
2. **Tenant Partitioning & Sanitization:** Mandate explicit `(tenant_id, user_id, agent_id)` partitioning (`WHERE tenant_id = ? AND user_id = ? AND agent_id = ?` per [`gateway_topology_and_memory.md`](gateway_topology_and_memory.md) Sec 4) on **all** `MemoryService` reads and writes. Enforce Cedar gating, write-time prompt-injection and PII sanitization before persistence (with per-operation `filelock.FileLock` + `asyncio.to_thread()` on writes), Unicode `NFKC` normalization, and `<untrusted_telemetry_data>` wrapping on all recalled memories to block stored prompt-injection poisoning.
3. **Bounded Recall & TTL Decay:** Enforce bounded retrieval (`top_k <= 5`, `< 1,500` tokens) and configurable TTL decay (`LONG_TERM_MEMORY_TTL_DAYS=90`) so long-term recall never bloats active context or leaks sensitive data across tenants.

## 4. Tenant-Scoped Semantic Cache & Token Deduplication (`FOR-165-008`–`010`, `F-010`–`F-012`)
1. **Partition Key & Policy Hash:** Before invoking Primary Gemini, query the SQLite WAL `semantic_cache` table partitioned strictly by `(tenant_id, embedding_model_id, policy_version_hash)` (where `policy_version_hash` covers the active `ActionType` allowlist + prompt hash) and `expires_at_ms > current_time_ms` (`SEMANTIC_CACHE_TTL_SEC=3600`).
2. **Vector Guards & Cosine Similarity:** Require NFKC-normalized SHA-256 `prompt_hash` or cosine similarity `>= 0.96`. Validate that all embedding vectors satisfy `math.isfinite()`, equal vector dimensions, and non-zero L2 norms (`> 1e-12`), rejecting zero-norm, `NaN`, or dimension-mismatched vectors without `ZeroDivisionError`.
3. **Write-Time Sanitization & RAM Caps:** Enforce write-time NFKC + `<untrusted_telemetry_data>` sanitization, cap entries per tenant (`SEMANTIC_CACHE_MAX_ENTRIES=1000`) and globally (`SEMANTIC_CACHE_GLOBAL_MAX_ENTRIES=5000`) with LRU/TTL eviction for `{{MAX_MEMORY_MB}}MB` RAM safety.
4. **High-Risk Bypass & Re-Sealing:** Store `risk_score` on cache entries; strictly bypass cache when pre-screening or when cached `risk_score >= 3` mutations apply. Always pass cache hits through `GuardrailEngine` + fresh canonical HMAC-SHA256 signing.
