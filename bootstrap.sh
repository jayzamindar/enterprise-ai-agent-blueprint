#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="${1:?Usage: ./bootstrap.sh <project-id> [deploy-target] [orchestrator] [--primary-model <model>] [--port <port>] [--domain-pack <finops|accounting-close>] [--retrofit] [--keep-bootstrap] [--brief-file <path>] [--idea <description>]}"
shift
DEPLOY_TARGET="standard-cloud"
ORCHESTRATOR="orchestrated"
PRIMARY_MODEL="gemini-3.8-flash-high"
PORT="8080"
DOMAIN_PACK="finops"
RETROFIT_FLAG=""
KEEP_BOOTSTRAP_FLAG=""
BRIEF_FILE=""
IDEA=""

POSITIONAL_IDX=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --retrofit)
      RETROFIT_FLAG="--retrofit"
      shift
      ;;
    --keep-bootstrap)
      KEEP_BOOTSTRAP_FLAG="--keep-bootstrap"
      shift
      ;;
    --brief-file)
      BRIEF_FILE="${2:?Error: --brief-file requires a file path}"
      shift 2
      ;;
    --idea)
      if [[ $# -lt 2 ]]; then
        echo "Error: --idea requires a description argument" >&2
        exit 1
      fi
      IDEA="${2}"
      shift 2
      ;;
    --primary-model)
      PRIMARY_MODEL="${2:?Error: --primary-model requires a model identifier}"
      shift 2
      ;;
    --port)
      PORT="${2:?Error: --port requires a port number}"
      shift 2
      ;;
    --domain-pack)
      DOMAIN_PACK="${2:?Error: --domain-pack requires 'finops' or 'accounting-close'}"
      shift 2
      ;;
    --*)
      echo "Error: Unknown flag '$1'" >&2
      exit 1
      ;;
    *)
      if [[ $POSITIONAL_IDX -eq 0 ]]; then
        DEPLOY_TARGET="$1"
      elif [[ $POSITIONAL_IDX -eq 1 ]]; then
        ORCHESTRATOR="$1"
      elif [[ $POSITIONAL_IDX -eq 2 && -z "${BRIEF_FILE}" ]]; then
        BRIEF_FILE="$1"
      fi
      POSITIONAL_IDX=$((POSITIONAL_IDX + 1))
      shift
      ;;
  esac
done

echo "=== Bootstrapping Enterprise AI Project: ${PROJECT_ID} ==="

ARGS=(
  "init_project.py"
  "--project-id" "${PROJECT_ID}"
  "--target-dir" "."
  "--deploy-target" "${DEPLOY_TARGET}"
  "--orchestrator" "${ORCHESTRATOR}"
  "--primary-model" "${PRIMARY_MODEL}"
  "--port" "${PORT}"
  "--domain-pack" "${DOMAIN_PACK}"
  "--force"
  "--scaffold-dirs"
  "--domain-brief"
  "--git-init"
)
if [[ "${RETROFIT_FLAG}" == "--retrofit" ]]; then
  ARGS+=("--retrofit")
fi
if [[ "${KEEP_BOOTSTRAP_FLAG}" == "--keep-bootstrap" ]]; then
  ARGS+=("--keep-bootstrap")
fi
if [[ -n "${BRIEF_FILE}" ]]; then
  ARGS+=("--brief-file" "${BRIEF_FILE}")
fi
if [[ -n "${IDEA}" ]]; then
  ARGS+=("--idea" "${IDEA}")
fi

python3 "${ARGS[@]}"

if [[ -f ".env.example" && ! -f ".env" ]]; then
  echo "[+] Creating local .env from .env.example (ignored by git; place real API keys here)..."
  cp .env.example .env
fi

if [[ ! -d ".venv" ]]; then
  echo "[+] Creating Python virtual environment (.venv)..."
  python3 -m venv .venv
fi

VENV_PY=".venv/bin/python"
PRE_COMMIT_BIN=".venv/bin/pre-commit"
if [[ -x ".venv/Scripts/python.exe" ]]; then
  VENV_PY=".venv/Scripts/python.exe"
  PRE_COMMIT_BIN=".venv/Scripts/pre-commit.exe"
fi

echo "[+] Upgrading pip and installing baseline quality/dev tools..."
"${VENV_PY}" -m pip install --upgrade pip --quiet
if [[ -f "pyproject.toml" ]]; then
  "${VENV_PY}" -m pip install -e ".[dev]" --quiet
else
  "${VENV_PY}" -m pip install ruff mypy pytest pytest-asyncio pytest-cov pytest-timeout pre-commit --quiet
fi

if [[ -d ".git" && -f ".pre-commit-config.yaml" && -x "${PRE_COMMIT_BIN}" ]]; then
  echo "[+] Installing local pre-commit hooks (.pre-commit-config.yaml)..."
  if ! "${PRE_COMMIT_BIN}" install; then
    echo "[!] WARNING: pre-commit install failed. Writing fallback .git/hooks/pre-commit script..." >&2
    mkdir -p .git/hooks
    cat <<'EOF' > .git/hooks/pre-commit
#!/usr/bin/env sh
set -e
PY_BIN=""
if [ -x ".venv/Scripts/python.exe" ]; then
  PY_BIN=".venv/Scripts/python.exe"
elif [ -x ".venv/bin/python" ]; then
  PY_BIN=".venv/bin/python"
else
  echo "[pre-commit] WARNING: .venv python not found; skipping checks." >&2
  exit 0
fi
HAS_PY=$(find src tests -name '*.py' 2>/dev/null | head -n 1 || true)
if [ -z "$HAS_PY" ]; then
  exit 0
fi
if "$PY_BIN" -m ruff --version >/dev/null 2>&1; then
  RUFF_TARGETS=""
  [ -d "src" ] && RUFF_TARGETS="src/"
  [ -d "tests" ] && RUFF_TARGETS="$RUFF_TARGETS tests/"
  if [ -n "$RUFF_TARGETS" ]; then
    "$PY_BIN" -m ruff check $RUFF_TARGETS
    "$PY_BIN" -m ruff format --check $RUFF_TARGETS
  fi
else
  echo "[pre-commit] WARNING: ruff not installed in .venv; skipping ruff check." >&2
fi
if [ -n "$(find src -name '*.py' 2>/dev/null | head -n 1 || true)" ]; then
  if "$PY_BIN" -m mypy --version >/dev/null 2>&1; then
    "$PY_BIN" -m mypy src/
  else
    echo "[pre-commit] WARNING: mypy not installed in .venv; skipping mypy check." >&2
  fi
fi
EOF
    chmod +x .git/hooks/pre-commit
  fi
fi

if [[ "${RETROFIT_FLAG}" != "--retrofit" && "${KEEP_BOOTSTRAP_FLAG}" != "--keep-bootstrap" ]]; then
  rm -f \
    init_project.py \
    QUICKSTART_INSTRUCTIONS.md \
    INTERVIEW.md \
    README_TEMPLATE.md \
    CHEATSHEET_TEMPLATE.md \
    bootstrap.ps1 \
    tests/test_init_project.py
  if [[ -f ".github/workflows/ci.yml" ]]; then
    cat <<'EOF' > .github/workflows/ci.yml
name: Child Project CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

jobs:
  ci:
    name: ${{ matrix.os }} / Python 3.13
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest]
    steps:
      - name: Checkout repository
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1

      - name: Set up Python 3.13
        uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
        with:
          python-version: "3.13"

      - name: Install project and dev tooling
        shell: bash
        run: |
          python -m pip install --upgrade pip
          python -m pip install -e ".[dev]"

      - name: Lint and typecheck
        shell: bash
        run: |
          python -m ruff check src/ tests/
          python -m ruff format --check src/ tests/
          python -m mypy src/

      - name: Verify Gate 0B walking skeleton
        shell: bash
        run: python scripts/verify_skeleton.py

      - name: Run test suite
        shell: bash
        run: python -m pytest -q --tb=short
EOF
  fi
  rm -f "$0"
  if [[ -d ".git" ]] && command -v git >/dev/null 2>&1; then
    git add -A
  fi
  echo "[+] Cleaned up template bootstrap files. Workspace is ready for Phase -1!"
fi

echo "[+] Bootstrap complete!"
if command -v code >/dev/null 2>&1; then
  code .
fi
