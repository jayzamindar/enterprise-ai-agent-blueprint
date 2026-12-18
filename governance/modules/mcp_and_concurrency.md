# Tier-2 Module: Dual-Transport MCP, Optional A2A, SQLite WAL Concurrency & POSIX Memory (`mcp_and_concurrency.md`)

> **Loaded on Demand For:** Phases `4.11`, `5.1`–`5.11`, `6.3`, `6.6`, `9.1`, `11.2`–`11.3` (keeps `GEMINI.md <= 240` and `Enterprise_Blueprint.md <= 260` lines).

## 1. Standard I/O MCP Transport (`stdio`)
1. **Line-Delimited JSON-RPC 2.0:** Read strictly from `sys.stdin` and write responses strictly to `sys.stdout`. Redirect all operational logging, diagnostics, and debugging outputs to `sys.stderr`; polluting `sys.stdout` with non-JSON text is strictly forbidden.
2. **UTF-8 Multibyte Boundary & 10MB Cap:** Accumulate raw bytes to newline (`\n`) boundaries before decoding to prevent UTF-8 multibyte codepoint splitting (`UnicodeDecodeError`). Enforce the 10MB (`10,485,760` bytes) payload ceiling on accumulated raw bytes; reject oversized frames with JSON-RPC error code `-32600`.
3. **BrokenPipe & EOF Defense:** Catch `BrokenPipeError` and `EOFError` gracefully on `sys.stdout`/`sys.stdin`, terminating cleanly without polluting `sys.stderr` with unhandled exception traces.

## 2. Authenticated Server-Sent Events Transport (`SSE`) & API Versioning
1. **Versioned Routes & Protocol Negotiation:** Expose `/v1/sse`, `/v1/messages`, `/v1/health`, and `/v1/ready` alongside root backward-compatibility aliases (`/sse`, `/messages`, `/health`, `/ready`). During MCP `initialize`, negotiate `protocolVersion` (e.g., `"2024-11-05"`), rejecting incompatible protocol major versions with JSON-RPC error code `-32602`.
2. **Resources & Prompts Namespace:** All MCP resource URIs **MUST** use `{{MCP_URI_PREFIX}}://...` (e.g., `{{MCP_URI_PREFIX}}://audit/ledger`, `{{MCP_URI_PREFIX}}://policies/risk-matrix`, `{{MCP_URI_PREFIX}}://runbooks/waste-audit`). Enforce tenant-scoped URI filtering per [`tenancy_and_ledger.md`](tenancy_and_ledger.md).
3. **Graceful Shutdown & Bounded Drainage:** Register async `SIGTERM` and `SIGINT` handlers that stop accepting new requests, drain active `/sse` streams with a bounded `SSE_DRAIN_TIMEOUT_SEC` (`15s`, strictly `<= stop_grace_period - 10s`) cancelling stalled streams on timeout, and unconditionally execute `PRAGMA wal_checkpoint(TRUNCATE);` before process exit.

## 3. Optional Agent2Agent (A2A) Interoperability Standard
1. **Architectural Boundary:** **MCP connects agents to tools and data (`{{MCP_URI_PREFIX}}://...`); A2A connects agents to peer agents.**
2. **Perimeter & SSRF/Cycle Defense:** When multi-agent mesh delegation is enabled, expose read-only `/.well-known/agent.json` (`AgentCard`) and authenticated `/v1/a2a/tasks` enforcing `hmac.compare_digest()` auth, canonical JSON HMAC-SHA256 payload sealing, `<= 300s` anti-replay TTL, and 10MB streaming body ceiling. Enforce outbound SSRF URL validation (blocking RFC 1918 private IPs, loopback `127.0.0.0/8`, link-local `169.254.169.254` metadata endpoints, and non-HTTPS schemes in `ENVIRONMENT=production`) plus `delegation_depth` (unified and bounded via `A2ATaskEnvelope.hop_count` `0 <= hop_count <= 5` in [`gateway_topology_and_memory.md`](gateway_topology_and_memory.md)) and `visited_agents` cycle detection.

## 4. SQLite WAL MVCC Concurrency, Async Offloading & Schema Migrations
1. **MVCC Read-Bypass & Per-Op `FileLock`:** Configure SQLite in WAL mode (`PRAGMA journal_mode=WAL;`). Cross-platform `filelock.FileLock(..., timeout=FILELOCK_TIMEOUT_SEC)` (default `10.0s`) **MUST** wrap **WRITE mutations only** (`INSERT`, `UPDATE`, `DELETE`, `PRAGMA wal_checkpoint`), dynamically instantiated per operation inside each write method (never shared across worker threads). All **READ queries** (`SELECT`) **MUST** bypass `filelock` completely and rely on SQLite native MVCC. Windows-only locks (`msvcrt`) are strictly forbidden.
2. **Async Thread Offloading:** Offload synchronous `filelock.FileLock` write mutations and blocking SQLite disk I/O inside async FastAPI routes via `asyncio.to_thread()` (or `anyio.to_thread.run_sync()`) so `/sse` streams never block.
3. **Busy Timeout, WAL Checkpoints & Teardown:** Set `PRAGMA busy_timeout = 5000;` on all connections and close deterministically inside `try...finally` blocks. Run periodic `PRAGMA wal_checkpoint(PASSIVE);` and enforce `PRAGMA wal_checkpoint(TRUNCATE);` on shutdown or whenever `*.db-wal` exceeds `50MB`.
4. **Idempotent Schema Versioning:** Track `PRAGMA user_version` on startup and execute schema mutations strictly via idempotent version-incrementing migrations inside a write transaction. Unversioned `CREATE TABLE IF NOT EXISTS` mutations bypassing version checks are strictly forbidden.

## 5. POSIX Isolated Worker Memory Ceiling (`RLIMIT_DATA` + Physical RSS)
For POSIX child-process document/artifact workers, mandate `resource.RLIMIT_DATA` (with `getrlimit` hard-limit clamping) plus explicit physical RSS checks (`psutil` / `/proc/self/statm`) instead of `RLIMIT_AS`, so 64-bit Linux virtual `mmap` allocations never trigger false `MemoryError` hangs in CI or containers within `{{MAX_MEMORY_MB}}MB`.
