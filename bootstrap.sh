#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="${1:?Usage: ./bootstrap.sh <project-id> [deploy-target] [orchestrator] [--primary-model <model>] [--port <port>] [--retrofit] [--brief-file <path>] [--idea <description>]}"
shift
DEPLOY_TARGET="standard-cloud"
ORCHESTRATOR="orchestrated"
PRIMARY_MODEL="gemini-3.8-flash-high"
PORT="8080"
RETROFIT_FLAG=""
BRIEF_FILE=""
IDEA=""

POSITIONAL_IDX=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --retrofit)
      RETROFIT_FLAG="--retrofit"
      shift
      ;;
    --brief-file)
      BRIEF_FILE="${2:?Error: --brief-file requires a file path}"
      shift 2
      ;;
    --idea)
      IDEA="${2:?Error: --idea requires a description string}"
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
  "--force"
  "--scaffold-dirs"
  "--domain-brief"
  "--git-init"
)
if [[ "${RETROFIT_FLAG}" == "--retrofit" ]]; then
  ARGS+=("--retrofit")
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

echo "[+] Upgrading pip and installing baseline quality/dev tools..."
.venv/bin/python -m pip install --upgrade pip --quiet
if [[ -f "pyproject.toml" ]]; then
  .venv/bin/python -m pip install -e ".[dev]" --quiet
else
  .venv/bin/python -m pip install ruff mypy pytest pytest-asyncio pytest-cov pytest-timeout pre-commit --quiet
fi

if [[ -d ".git" && -f ".pre-commit-config.yaml" && -x ".venv/bin/pre-commit" ]]; then
  echo "[+] Installing local pre-commit hooks (.pre-commit-config.yaml)..."
  if ! .venv/bin/pre-commit install; then
    echo "[!] WARNING: pre-commit install failed. Writing fallback .git/hooks/pre-commit script..." >&2
    mkdir -p .git/hooks
    cat <<'EOF' > .git/hooks/pre-commit
#!/usr/bin/env sh
set -e
if [ -d "src" ]; then
  .venv/bin/python -m ruff check src/ tests/
  .venv/bin/python -m mypy src/
fi
EOF
    chmod +x .git/hooks/pre-commit
  fi
fi

if [[ "${RETROFIT_FLAG}" != "--retrofit" ]]; then
  rm -f \
    init_project.py \
    QUICKSTART_INSTRUCTIONS.md \
    INTERVIEW.md \
    README_TEMPLATE.md \
    CHEATSHEET_TEMPLATE.md \
    bootstrap.ps1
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
