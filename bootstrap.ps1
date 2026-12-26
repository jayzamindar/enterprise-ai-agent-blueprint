param(
    [Parameter(Mandatory = $true)]
    [string]$ProjectId,
    [string]$DeployTarget = "standard-cloud",
    [string]$Orchestrator = "orchestrated",
    [string]$PrimaryModel = "gemini-3.8-flash-high",
    [int]$Port = 8080,
    [string]$BriefFile = "",
    [string]$Idea = "",
    [string]$DomainPack = "finops",
    [switch]$Retrofit,
    [switch]$KeepBootstrap
)

$ErrorActionPreference = "Stop"
Write-Host "=== Bootstrapping Enterprise AI Project: $ProjectId ===" -ForegroundColor Cyan

$initArgs = @(
    "init_project.py",
    "--project-id", $ProjectId,
    "--target-dir", ".",
    "--deploy-target", $DeployTarget,
    "--orchestrator", $Orchestrator,
    "--primary-model", $PrimaryModel,
    "--port", $Port,
    "--domain-pack", $DomainPack,
    "--force",
    "--scaffold-dirs",
    "--domain-brief",
    "--git-init"
)
if ($Retrofit) { $initArgs += "--retrofit" }
if ($KeepBootstrap) { $initArgs += "--keep-bootstrap" }
if (-not [string]::IsNullOrWhiteSpace($BriefFile)) { $initArgs += @("--brief-file", $BriefFile) }
if (-not [string]::IsNullOrWhiteSpace($Idea)) {
    $env:INIT_PROJECT_IDEA = ($Idea -replace "[\r\n]+", " ").Trim()
} else {
    Remove-Item Env:INIT_PROJECT_IDEA -ErrorAction SilentlyContinue
}

python @initArgs
if ($LASTEXITCODE -ne 0) { throw "init_project.py failed with exit code $LASTEXITCODE" }

if ((Test-Path ".env.example") -and (-not (Test-Path ".env"))) {
    Write-Host "[+] Creating local .env from .env.example (ignored by git; place real API keys here)..." -ForegroundColor Green
    Copy-Item -Path ".env.example" -Destination ".env"
}

if (-not (Test-Path ".venv")) {
    Write-Host "[+] Creating Python virtual environment (.venv)..." -ForegroundColor Green
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "python -m venv .venv failed with exit code $LASTEXITCODE" }
}

$venvPython = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    throw "Virtual environment Python not found at $venvPython"
}
Write-Host "[+] Upgrading pip and installing baseline quality/dev tools..." -ForegroundColor Green
& $venvPython -m pip install --upgrade pip --quiet
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed with exit code $LASTEXITCODE" }
if (Test-Path "pyproject.toml") {
    & $venvPython -m pip install -e ".[dev]" --quiet
    if ($LASTEXITCODE -ne 0) { throw "pip install -e .[dev] failed with exit code $LASTEXITCODE" }
} else {
    & $venvPython -m pip install ruff mypy pytest pytest-asyncio pytest-cov pytest-timeout pre-commit --quiet
    if ($LASTEXITCODE -ne 0) { throw "pip install baseline dev tools failed with exit code $LASTEXITCODE" }
}

$preCommitExe = ".\.venv\Scripts\pre-commit.exe"
if ((Test-Path ".git") -and (Test-Path ".pre-commit-config.yaml") -and (Test-Path $preCommitExe)) {
    Write-Host "[+] Installing local pre-commit hooks (.pre-commit-config.yaml)..." -ForegroundColor Green
    try {
        & $preCommitExe install
        if ($LASTEXITCODE -ne 0) {
            throw "pre-commit.exe exited with code $LASTEXITCODE"
        }
    } catch {
        Write-Warning "pre-commit.exe install blocked or failed ($($_.Exception.Message)). Writing fallback .git/hooks/pre-commit script..."
        New-Item -ItemType Directory -Path ".git/hooks" -Force | Out-Null
        $hookPath = Join-Path (Get-Location) ".git/hooks/pre-commit"
        $hookContent = @(
            "#!/usr/bin/env sh"
            "set -e"
            "PY_BIN=`"`""
            "if [ -x `".venv/Scripts/python.exe`" ]; then"
            "  PY_BIN=`".venv/Scripts/python.exe`""
            "elif [ -x `".venv/bin/python`" ]; then"
            "  PY_BIN=`".venv/bin/python`""
            "else"
            "  echo `"[pre-commit] WARNING: .venv python not found; skipping checks.`" >&2"
            "  exit 0"
            "fi"
            "HAS_PY=`$(find src tests -name '*.py' 2>/dev/null | head -n 1 || true)"
            "if [ -z `"`$HAS_PY`" ]; then"
            "  exit 0"
            "fi"
            "if `"`$PY_BIN`" -m ruff --version >/dev/null 2>&1; then"
            "  RUFF_TARGETS=`"`""
            "  [ -d `"src`" ] && RUFF_TARGETS=`"src/`""
            "  [ -d `"tests`" ] && RUFF_TARGETS=`"`$RUFF_TARGETS tests/`""
            "  if [ -n `"`$RUFF_TARGETS`" ]; then"
            "    `"`$PY_BIN`" -m ruff check `$RUFF_TARGETS"
            "    `"`$PY_BIN`" -m ruff format --check `$RUFF_TARGETS"
            "  fi"
            "else"
            "  echo `"[pre-commit] WARNING: ruff not installed in .venv; skipping ruff check.`" >&2"
            "fi"
            "if [ -n `"`$(find src -name '*.py' 2>/dev/null | head -n 1 || true)`" ]; then"
            "  if `"`$PY_BIN`" -m mypy --version >/dev/null 2>&1; then"
            "    `"`$PY_BIN`" -m mypy src/"
            "  else"
            "    echo `"[pre-commit] WARNING: mypy not installed in .venv; skipping mypy check.`" >&2"
            "  fi"
            "fi"
        ) -join "`n"
        [System.IO.File]::WriteAllText($hookPath, "$hookContent`n", (New-Object System.Text.UTF8Encoding($false)))
    }
}

if (-not $Retrofit -and -not $KeepBootstrap) {
    $cleanupFiles = @(
        "init_project.py",
        "QUICKSTART_INSTRUCTIONS.md",
        "INTERVIEW.md",
        "README_TEMPLATE.md",
        "CHEATSHEET_TEMPLATE.md",
        "bootstrap.sh",
        "tests/test_init_project.py"
    )
    foreach ($file in $cleanupFiles) {
        if (Test-Path $file) {
            Remove-Item -Path $file -Force
        }
    }
    $ciWorkflowPath = ".github/workflows/ci.yml"
    if (Test-Path $ciWorkflowPath) {
        $childCiContent = @(
            "name: Child Project CI"
            ""
            "on:"
            "  push:"
            "    branches: [main]"
            "  pull_request:"
            "    branches: [main]"
            ""
            "permissions:"
            "  contents: read"
            ""
            "jobs:"
            "  ci:"
            "    name: `${{ matrix.os }} / Python 3.13"
            "    runs-on: `${{ matrix.os }}"
            "    strategy:"
            "      fail-fast: false"
            "      matrix:"
            "        os: [ubuntu-latest, windows-latest]"
            "    steps:"
            "      - name: Checkout repository"
            "        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1"
            ""
            "      - name: Set up Python 3.13"
            "        uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0"
            "        with:"
            "          python-version: `"3.13`""
            ""
            "      - name: Install project and dev tooling"
            "        shell: bash"
            "        run: |"
            "          python -m pip install --upgrade pip"
            "          python -m pip install -e `".[dev]`""
            ""
            "      - name: Lint and typecheck"
            "        shell: bash"
            "        run: |"
            "          python -m ruff check src/ tests/"
            "          python -m ruff format --check src/ tests/"
            "          python -m mypy src/"
            ""
            "      - name: Verify Gate 0B walking skeleton"
            "        shell: bash"
            "        run: python scripts/verify_skeleton.py"
            ""
            "      - name: Run test suite"
            "        shell: bash"
            "        run: python -m pytest -q --tb=short"
        ) -join "`n"
        [System.IO.File]::WriteAllText((Join-Path (Get-Location) $ciWorkflowPath), "$childCiContent`n", (New-Object System.Text.UTF8Encoding($false)))
    }
    if ($PSCommandPath -and (Test-Path $PSCommandPath)) {
        Remove-Item -Path $PSCommandPath -Force
    }
    if ((Test-Path ".git") -and (Get-Command git -ErrorAction SilentlyContinue)) {
        git add -A
        if ($LASTEXITCODE -ne 0) { throw "git add -A failed with exit code $LASTEXITCODE" }
    }
    Write-Host "[+] Cleaned up template bootstrap files. Workspace is ready for Phase -1!" -ForegroundColor Green
}

Write-Host "[+] Bootstrap complete! Opening VS Code..." -ForegroundColor Cyan
if (Get-Command code -ErrorAction SilentlyContinue) {
    code .
}
