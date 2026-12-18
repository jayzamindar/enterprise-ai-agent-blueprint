# Tier-2 Optional Module: Databricks Unity Catalog, SQL Warehouse & Spark Governance (`databricks.md`)

> **Loaded on Demand For:** Projects integrating Databricks SQL Warehouses, Unity Catalog, or Spark compute (Phases `2`–`6`, `9`, and `10`, `v1.9.1` — keeps [`GEMINI.md`](../../GEMINI.md) `<= 240` and [`Enterprise_Blueprint.md`](../../Enterprise_Blueprint.md) `<= 260` lines).

## 1. Unity Catalog `catalog.schema.table` Allowlisting
1. **Strict 3-Part Identifier Validation:** Every table or view accessed by `{{PROJECT_TITLE}}` (`{{PROJECT_ID}}`) **MUST** be validated against an explicit `DATABRICKS_ALLOWED_TABLES` allowlist using canonical 3-part Unity Catalog names (`catalog.schema.table`).
2. **Unicode NFKC & Fail-Closed Quarantine:** Normalize catalog, schema, and table identifiers with `unicodedata.normalize("NFKC", val).strip().casefold()` inside frozen Pydantic v2 contracts (`ConfigDict(extra="forbid", frozen=True)`). Reject wildcards (`*`), cross-catalog traversal, or unallowlisted tables fail-closed (`quarantined=True`, `quarantine_reason="UNALLOWLISTED_UNITY_CATALOG_TABLE"`).

## 2. Read-Only SQL Warehouse / Spark Execution Boundaries
1. **Zero LLM-Synthesized SQL/DDL/DML:** Never execute raw LLM-generated SQL, `DROP`/`ALTER`/`TRUNCATE`/`COPY INTO`/`MERGE`, or dynamic PySpark `eval()`/`exec()`.
2. **Deterministic Query Templates & Read-Only Default:**
   - Default Databricks queries to read-only `SELECT` / `WITH` CTEs executed via pre-registered deterministic Python templates mapped from `ActionType` Enum verbs.
   - Any state-mutating Databricks job trigger, table write, or cluster/warehouse resize **MUST** be scored `Risk >= 3`, routed through `GuardrailEngine` + HITL checkpointing (`POST /v1/plans/{plan_id}/resume`), and backed by a deterministic rollback/compensation plan.

## 3. Zero Hardcoded Credentials & OAuth M2M Secret Hygiene
1. **Environment-Only Secret Injection:** `DATABRICKS_HOST`, `DATABRICKS_HTTP_PATH`, `DATABRICKS_CLIENT_ID`, `DATABRICKS_CLIENT_SECRET` (OAuth M2M service principal, preferred), and `DATABRICKS_TOKEN` (PAT fallback) **MUST** be loaded strictly via `.env` / GitHub Environment Secrets / cloud secret managers—never committed, never hardcoded in `src/` or `tests/`, and never exposed to LLM prompts or `{{MCP_URI_PREFIX}}://` resources.
2. **Startup & Log Scrubbing:** When Databricks integration is enabled, `{{PROJECT_ID}} check-env` must validate non-empty, non-synthetic `DATABRICKS_HOST` (HTTPS only) and auth credentials, and `observability.py` must scrub `dapi...` tokens and OAuth secrets from all logs and OpenTelemetry spans.

## 4. Parameterized SQL Queries (Zero SQL Injection)
1. **Mandatory Bind Parameters:** All dynamic filter values (tenant IDs, date ranges, entity IDs) **MUST** be passed via parameterized bind arguments (`:param` / `?` with `databricks-sql-connector` `cursor.execute(sql, params)` or Spark SQL `params={...}`).
2. **Strict Interpolation Ban:** Using Python f-strings, `+` concatenation, or `%` formatting to inject user/telemetry strings into SQL or Spark queries is **strictly forbidden**.

## 5. Bounded Row/Token Result Caps Within `{{MAX_MEMORY_MB}}MB` RAM
1. **Hard Row, Timeout & Token Ceilings:** Every Databricks query **MUST** enforce `LIMIT <= DATABRICKS_MAX_ROWS` (default `500`), a bounded execution timeout (`DATABRICKS_QUERY_TIMEOUT_SEC <= 30`), and a post-fetch token/byte cap (`< 4,000` tokens) so large result sets cannot breach the `{{MAX_MEMORY_MB}}MB` RAM ceiling (`{{DEPLOY_TARGET_LABEL}}`).
2. **Untrusted Data Wrapping:** Wrap string cell values returned from Databricks tables in `<untrusted_telemetry_data>` tags (with case-insensitive delimiter sanitization) before passing them to any LLM reasoning step.
