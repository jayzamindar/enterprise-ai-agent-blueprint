# Tier-2 Module: Packaging Security, Supply-Chain CI/CD & Rollback (`packaging_and_release.md`)

> **Loaded on Demand For:** Phases `7.2`, `7.4`, `8.1`, `8.4`, and `10.1` (keeps `GEMINI.md < 380` and `Enterprise_Blueprint.md < 440` lines).

## 1. GitHub Actions Supply-Chain Pinning & Least-Privilege OIDC (`FOR-169-01`)
1. **Immutable 40-Char Commit SHA Pinning:** Every third-party action in `.github/workflows/ci.yml` and `.github/workflows/release-container.yml` (`actions/checkout`, `actions/setup-python`, `astral-sh/setup-uv`, `docker/login-action`, `docker/setup-buildx-action`, `docker/build-push-action`, `aws-actions/configure-aws-credentials`, `azure/login`, `google-github-actions/auth`) **MUST** be pinned to a full 40-hex commit SHA with a human-readable version comment (e.g., `uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2`). Mutable `@v4` or `@main` tags are strictly forbidden.
2. **Least-Privilege `permissions:` Blocks:** Declare `permissions: contents: read` at the workflow or job level by default. Escalate `packages: write` or `id-token: write` (for cloud OIDC federation) **only** on the specific publish/deploy job that requires it.

## 2. 1-Click Automated Rollback & `sha256:` Digest Verification (`FOR-169-02`)
1. **Strict Semver Tag Validation:** Both `.github/workflows/release-container.yml` (`workflow_dispatch` `rollback_tag` input) and `deploy/{{PROJECT_ID}}-deploy.sh --rollback --tag <v*>` **MUST** validate the tag against `^v[0-9]+\.[0-9]+\.[0-9]+(-[a-zA-Z0-9.]+)?$` before any registry or shell operation.
2. **Immutable `sha256:` Digest Resolution:** Before re-tagging or deploying a rollback target, resolve and verify the target image's immutable `sha256:` manifest digest from the registry (`docker buildx imagetools inspect` / `crane digest` / `az acr` / `aws ecr`) and deploy/re-tag by `@sha256:...` digest.
3. **Mandatory Post-Rollback `/v1/health` Probe:** Every rollback execution must run a live HTTP `200` `/v1/health` smoke probe against the restored container/service and fail closed on non-200 responses.

## 3. Automated Manifest & Workflow Validation (`tests/test_deploy_manifests.py`)
Every project implementing Phase `8.1` must include `tests/test_deploy_manifests.py` asserting:
- CIS non-root `10001:10001`, `read_only: true` / `readOnlyRootFilesystem: true`, `cap_drop: ["ALL"]`, `no-new-privileges`, and `{{MAX_MEMORY_MB}}MB` ceiling across `Dockerfile`, `docker-compose.prod.yml`, and cloud manifests (`aws-ecs-task-definition.json`, `azure-container-app.yaml`, `gcp-cloud-run.yaml`).
- Zero hardcoded secrets in manifests/workflows.
- 40-char SHA-pinned `uses:` actions and explicit `permissions:` blocks in `.github/workflows/*.yml`.
- `rollback_tag` semver regex validation, `sha256:` digest verification, and `/v1/health` smoke probes in `.github/workflows/release-container.yml` and `deploy/{{PROJECT_ID}}-deploy.sh`.
