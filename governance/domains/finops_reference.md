# Pluggable Domain Pack: Cloud Infrastructure & FinOps Reference (`finops_reference.md`)

> **[DOMAIN REFERENCE: CLOUD FINOPS]**  
> **Phase -1 Swappable Pack:** When cloning this blueprint for non-cloud domains (Healthcare, Insurance, Legal, Banking, Data Platforms), Phase `-1` (`"APPROVED"` Gate) replaces this domain pack with the target domain's `ActionType` Literal Enum, deterministic Python execution templates, and safety floors—leaving **zero** residual AWS EC2/S3/RDS/EBS/EIP references in the target repository.

## 1. Canonical `ActionType` Literal Enum & Quarantine Rules
- **Canonical Enum Allowlist:**
  `ActionType = Literal["TERMINATE_INSTANCE", "STOP_INSTANCE", "MODIFY_INSTANCE_TYPE", "MODIFY_S3_LIFECYCLE", "DELETE_EBS_VOLUME", "RELEASE_EIP", "ENABLE_INTELLIGENT_TIERING"]`
- Any LLM-proposed action outside this allowlist **MUST** be rejected fail-closed (`quarantined=True`, `quarantine_reason="INVALID_ACTION_ENUM_TYPE"`).
- Any action with Safety Risk Score `>= 3` lacking explicit, validated automated mitigations and deterministic rollback procedures **MUST** be quarantined (`quarantined=True`, `quarantine_reason="MISSING_MANDATORY_ROLLBACK"`).

## 2. Deterministic Execution Overwriting (Zero-Hallucination Guardrail)
LLMs **MUST NEVER** synthesize executable cloud commands directly. `GuardrailEngine` unconditionally overwrites:
- `execution_payload["iam_policy"]`
- `execution_payload["aws_cli"]`
- `execution_payload["rollback"]`

using deterministic Python functions mapped strictly to `ActionType`:
- IAM policies **MUST** validate standard AWS ARNs (`arn:aws:ec2:*:*:instance/{res_id}`, `arn:aws:ec2:*:*:volume/{res_id}`, `arn:aws:rds:*:*:db:{res_id}`, `arn:aws:s3:::{res_id}`).
- Wildcard permissions (`"Action": "*"`, `"Resource": "*"`) are **strictly forbidden**.
- Unknown resource types, unallowlisted actions, or invalid identifiers **MUST** raise an immediate `ValueError` and trigger fail-closed quarantine.

## 3. Deterministic FinOps Heuristics, Safety Floors & Pricing Catalog
In multi-round evaluation or deliberation loops, stakeholder votes and state maps **MUST** be reset upon round increment. Heuristic engines enforce:
- **EC2 Memory Floor:** Abort downsizing if `memory_utilization_avg_pct > 65.0%` (prevents OOM crashes); flag underutilization when average CPU `< 10%`.
- **Commitment Awareness:** Zero out projected savings if resources are covered by `reserved` or `savings_plan` commitments.
- **S3 Object Size Threshold:** Transition cold standard storage (`> 50%` infrequent access) to `INTELLIGENT_TIERING` only when average object size `>= 128 KB` (avoids per-object monitoring fee traps).
- **Extended FinOps Rules:** Flag unattached EBS volumes (`>= 30` days, requiring snapshot creation prior to deletion) and idle Elastic IPs (`>= 7` days unassociated).
- **Pricing Catalog & `CatalogNotFoundError`:** Look up On-Demand hourly rates in `config/instance_mappings.json` and compute monthly savings via `(curr_rate - tgt_rate) * 730.0`. If `config/instance_mappings.json` is missing, unreadable, or fails schema validation, raise `CatalogNotFoundError` and route immediately to the Tertiary Deterministic Heuristics engine—forbidding silent `$0.0` defaults.

## 4. Reference Package & MCP Resource Mapping (Phases 2, 4, 5, 9)
- **Domain Modules (`src/{{PACKAGE_NAME}}/`):** `models/telemetry.py` (EC2, RDS, S3, EBS, EIP), `guardrails/iam_policy.py`, `heuristics/{ec2,rds,s3,ebs,eip}_rules.py`, `prompts/modules/{ec2,rds,s3,ebs_eip,guardrails_iam,mcp_runbooks}`.
- **Reference MCP Tools & Resources:** `analyze_infrastructure_waste`, `generate_remediation_plan`, `get_finops_audit_summary`, and `{{MCP_URI_PREFIX}}://config/instance-mappings`.
