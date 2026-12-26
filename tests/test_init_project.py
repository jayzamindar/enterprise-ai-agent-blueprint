"""Tests for the zero-dependency master template bootstrapper (init_project.py)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

import init_project

REPO_ROOT = Path(__file__).resolve().parent.parent


def _run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(REPO_ROOT / "init_project.py"), *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def test_check_template_passes() -> None:
    """Master template drift, parity, link, and loophole checks must pass."""
    assert init_project.run_template_drift_check(REPO_ROOT) is True
    res = _run_cli("--check-template")
    assert res.returncode == 0, res.stdout + res.stderr


def test_dry_run_produces_no_files(tmp_path: Path) -> None:
    """--dry-run must preview without creating the target directory."""
    target = tmp_path / "demo-dry-svc"
    res = _run_cli(
        "--project-id",
        "demo-dry-svc",
        "--target-dir",
        str(target),
        "--dry-run",
        "--scaffold-dirs",
        "--domain-brief",
        "--git-init",
    )
    assert res.returncode == 0, res.stdout + res.stderr
    assert not target.exists()


def test_greenfield_bootstrap_renders_tokens_and_firewalls(tmp_path: Path) -> None:
    """Greenfield bootstrap renders all tokens, promotes docs, cleans installers, and creates firewalls."""
    target = tmp_path / "child-svc"
    res = _run_cli(
        "--project-id",
        "child-svc",
        "--target-dir",
        str(target),
        "--scaffold-dirs",
        "--domain-brief",
        "--git-init",
    )
    assert res.returncode == 0, res.stdout + res.stderr

    # Promoted README.md & CHEATSHEET.md; *_TEMPLATE.md and template-only installers removed
    assert (target / "README.md").exists()
    assert (target / "CHEATSHEET.md").exists()
    assert not (target / "README_TEMPLATE.md").exists()
    assert not (target / "CHEATSHEET_TEMPLATE.md").exists()
    for removed in ("init_project.py", "QUICKSTART_INSTRUCTIONS.md", "INTERVIEW.md", "bootstrap.ps1", "bootstrap.sh"):
        assert not (target / removed).exists()

    # BUILD_PROMPT.md & evals/golden_cases.json
    assert (target / "BUILD_PROMPT.md").exists()
    evals_data = json.loads((target / "evals" / "golden_cases.json").read_text(encoding="utf-8"))
    assert len(evals_data["cases"]) >= 21

    # Zero unreplaced {{...}} tokens across root docs, governance/modules/*.md, governance/domains/*.md & .cursor/rules/*.mdc
    for md_file in [
        *(target.glob("*.md")),
        *(target / "governance" / "modules").glob("*.md"),
        *(target / "governance" / "domains").glob("*.md"),
        *(target / ".cursor" / "rules").glob("*.mdc"),
    ]:
        content = md_file.read_text(encoding="utf-8")
        leftover = re.findall(init_project.UNREPLACED_TOKEN_PATTERN, content)
        assert not leftover, f"Unrendered tokens in {md_file.name}: {leftover}"

    # Verify new Tier-2 modules, domain pack, and native Cursor rules exist in child repo
    for expected_rel in (
        "governance/modules/security_and_hitl.md",
        "governance/modules/rag_and_memory.md",
        "governance/modules/mcp_and_concurrency.md",
        "governance/modules/evals_and_observability.md",
        "governance/domains/finops_reference.md",
        ".cursor/rules/00-core-governance.mdc",
        ".cursor/rules/10-security-hitl.mdc",
        ".cursor/rules/20-rag-ledger.mdc",
        ".cursor/rules/30-deploy-cicd.mdc",
    ):
        assert (target / expected_rel).exists(), f"Missing {expected_rel}"
    assert not (target / "governance" / "domains" / "accounting_close_reference.md").exists()

    # Context firewalls & .gitignore include all required patterns
    for fw_name in init_project.CONTEXT_FIREWALL_FILES:
        fw_text = (target / fw_name).read_text(encoding="utf-8")
        for pat in init_project.REQUIRED_FIREWALL_PATTERNS:
            assert pat in fw_text, f"{fw_name} missing {pat}"

    gi_text = (target / ".gitignore").read_text(encoding="utf-8")
    for pat in ("*.p12", "*.pfx", "*.jks", ".secrets/", "*service-account*.json", "*.sqlite*", "Forensics.md"):
        assert pat in gi_text


def test_keep_bootstrap_retains_installer_files(tmp_path: Path) -> None:
    """--keep-bootstrap retains bootstrap scripts in fresh child repos."""
    target = tmp_path / "keep-svc"
    res = _run_cli(
        "--project-id",
        "keep-svc",
        "--target-dir",
        str(target),
        "--keep-bootstrap",
    )
    assert res.returncode == 0, res.stdout + res.stderr
    for retained in ("init_project.py", "QUICKSTART_INSTRUCTIONS.md", "bootstrap.ps1", "bootstrap.sh"):
        assert (target / retained).exists()


def test_retrofit_preserves_existing_and_merges_firewalls(tmp_path: Path) -> None:
    """--retrofit preserves src/, tests/, README.md, [x] progress and hardens .gitignore/firewalls."""
    target = tmp_path / "brownfield-svc"
    (target / "src").mkdir(parents=True)
    (target / "tests").mkdir(parents=True)
    (target / "src" / "existing.py").write_text("VALUE = 1\n", encoding="utf-8")
    (target / "tests" / "test_existing.py").write_text("def test_ok() -> None:\n    assert True\n", encoding="utf-8")
    (target / "README.md").write_text("# Custom Existing README\n", encoding="utf-8")
    (target / "Enterprise_Blueprint.md").write_text("# Existing\n- [x] Done task\n", encoding="utf-8")
    (target / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    (target / ".dockerignore").write_text(".git/\n", encoding="utf-8")

    res = _run_cli(
        "--project-id",
        "brownfield-svc",
        "--target-dir",
        str(target),
        "--retrofit",
        "--force",
        "--git-init",
    )
    assert res.returncode == 0, res.stdout + res.stderr

    assert (target / "src" / "existing.py").read_text(encoding="utf-8") == "VALUE = 1\n"
    assert (target / "tests" / "test_existing.py").exists()
    assert (target / "README.md").read_text(encoding="utf-8") == "# Custom Existing README\n"
    assert "- [x] Done task" in (target / "Enterprise_Blueprint.md").read_text(encoding="utf-8")

    gi_text = (target / ".gitignore").read_text(encoding="utf-8")
    for pat in (".env", "*.p12", "*.pfx", "*.jks", ".secrets/", "*service-account*.json", "*.sqlite*", "Forensics.md"):
        assert pat in gi_text

    dockerignore_text = (target / ".dockerignore").read_text(encoding="utf-8")
    for pat in init_project.REQUIRED_FIREWALL_PATTERNS:
        assert pat in dockerignore_text

    assert (target / "governance" / "domains" / "finops_reference.md").exists()
    assert (target / ".cursor" / "rules" / "00-core-governance.mdc").exists()
    assert "brownfield-svc" in (target / ".cursor" / "rules" / "00-core-governance.mdc").read_text(encoding="utf-8")


def test_tier1_line_budgets_and_routing_parity() -> None:
    """Tier-1 entrypoints stay within line caps and route all Tier-2 modules and domain packs."""
    assert len((REPO_ROOT / "GEMINI.md").read_text(encoding="utf-8").splitlines()) <= 240
    assert len((REPO_ROOT / "Enterprise_Blueprint.md").read_text(encoding="utf-8").splitlines()) <= 260
    assert len((REPO_ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()) <= 60
    assert len((REPO_ROOT / ".cursorrules").read_text(encoding="utf-8").splitlines()) <= 60
    assert len((REPO_ROOT / "PROJECT_MAP.md").read_text(encoding="utf-8").splitlines()) < 60


@pytest.mark.parametrize("bad_id", ["ab", "A-Bad", "bad_id", "-leading", "trailing-", "x" * 65])
def test_validate_project_id_rejects_invalid(bad_id: str) -> None:
    """validate_project_id rejects non-kebab-case or out-of-range IDs."""
    with pytest.raises(ValueError):
        init_project.validate_project_id(bad_id)


@pytest.mark.parametrize("bad_pkg", ["BadPkg", "bad-pkg", "123pkg", "class", "import"])
def test_validate_package_name_rejects_invalid(bad_pkg: str) -> None:
    """validate_package_name rejects invalid PEP 8 names and Python keywords."""
    with pytest.raises(ValueError):
        init_project.validate_package_name(bad_pkg)


@pytest.mark.parametrize("bad_port", [0, 80, 1023, 65536, -1])
def test_validate_port_rejects_out_of_range(bad_port: int) -> None:
    """validate_port rejects privileged or out-of-range ports."""
    with pytest.raises(ValueError):
        init_project.validate_port(bad_port)


@pytest.mark.parametrize("bad_prefix", ["", "1abc", "bad prefix", "bad$prefix"])
def test_validate_mcp_prefix_rejects_invalid(bad_prefix: str) -> None:
    """validate_mcp_prefix rejects empty or non-alphanumeric prefixes."""
    with pytest.raises(ValueError):
        init_project.validate_mcp_prefix(bad_prefix)


def test_v190_modules_domain_pack_discovery_and_evals(tmp_path: Path) -> None:
    """v1.9.1 modules, accounting-close domain pack isolation, discovery workshop, guardrails, and EVAL-024..030 are wired."""
    assert init_project.TEMPLATE_VERSION == "v1.9.3"
    for mod_name, tokens in (
        ("agentcore_and_policy.md", ("default-deny", "forbid-wins", "POLICY_MODE", "EXPIRED_VOIDED", "pii_token_vault", "RAG_INSUFFICIENT_EVIDENCE")),
        ("saga_and_resilience.md", ("idempotency_key", "SAGA_COMPENSATE", "SAGA_DEAD_LETTER", "MAX_AGENT_STEPS", "Decimal", ".quantize(", "Decimal.normalize()", "verify_double_entry_balance")),
        ("gateway_topology_and_memory.md", ("read-gateway", "ops-gateway", "A2ATaskEnvelope", "hop_count <= 5", "attenuated_scopes", "(tenant_id, user_id, agent_id)")),
        ("evals_and_observability.md", ("Build-Time Token Efficiency, Phase Budget Watchdog & Global Model Anti-Drift Guardrails", "> 25%", "prompt-cache")),
    ):
        mod_path = REPO_ROOT / "governance" / "modules" / mod_name
        assert mod_path.exists(), f"Missing {mod_name}"
        mod_text = mod_path.read_text(encoding="utf-8")
        for token in tokens:
            assert token in mod_text, f"{mod_name} missing {token}"

    assert (REPO_ROOT / "governance" / "domains" / "accounting_close_reference.md").exists()
    assert (REPO_ROOT / "docs" / "DISCOVERY_WORKSHOP_TEMPLATE.md").exists()

    evals_data = json.loads((REPO_ROOT / "evals" / "golden_cases.json").read_text(encoding="utf-8"))
    assert evals_data["version"] == "1.9.3"
    case_ids = {c["id"] for c in evals_data["cases"]}
    assert {f"EVAL-{i:03d}" for i in range(22, 32)}.issubset(case_ids)
    assert len(evals_data["cases"]) >= 31

    target = tmp_path / "closeguard-svc"
    res = _run_cli(
        "--project-id",
        "closeguard-svc",
        "--target-dir",
        str(target),
        "--domain-pack",
        "accounting-close",
        "--scaffold-dirs",
        "--domain-brief",
    )
    assert res.returncode == 0, res.stdout + res.stderr
    assert (target / "docs" / "DISCOVERY_WORKSHOP_TEMPLATE.md").exists()
    assert (target / "governance" / "domains" / "accounting_close_reference.md").exists()
    assert not (target / "governance" / "domains" / "finops_reference.md").exists()
    brief_text = (target / "docs" / "BUSINESS_BRIEF.md").read_text(encoding="utf-8")
    assert "POST_ACCRUAL_ENTRY" in brief_text


def test_step3_shadow_mode_skeleton_and_motion_studio(tmp_path: Path) -> None:
    """Step 3 scaffolds shadow_mode, .env.example, verify_skeleton.py, tests/test_shadow_and_skeleton.py, and Motion Studio Tab D."""
    target = tmp_path / "alpha-risk-svc"
    res = _run_cli(
        "--project-id",
        "alpha-risk-svc",
        "--target-dir",
        str(target),
        "--scaffold-dirs",
        "--domain-brief",
    )
    assert res.returncode == 0, res.stdout + res.stderr

    config_py = target / "src" / "alpha_risk_svc" / "config.py"
    assert config_py.exists()
    config_text = config_py.read_text(encoding="utf-8")
    assert "shadow_mode: bool = False" in config_text
    assert "ALPHA_RISK_SVC_WEBHOOK_SECRET" in config_text

    env_example = target / ".env.example"
    assert env_example.exists()
    assert "SHADOW_MODE=false" in env_example.read_text(encoding="utf-8")

    verify_skeleton = target / "scripts" / "verify_skeleton.py"
    assert verify_skeleton.exists()
    skeleton_text = verify_skeleton.read_text(encoding="utf-8")
    assert "from alpha_risk_svc.config import Settings" in skeleton_text
    assert "GATE 0B SKELETON: PASS" in skeleton_text

    shadow_test = target / "tests" / "test_shadow_and_skeleton.py"
    assert shadow_test.exists()
    assert "from alpha_risk_svc.config import Settings" in shadow_test.read_text(encoding="utf-8")

    redirect_stub = target / "docs" / "architecture_motion_studio.html"
    assert redirect_stub.exists()
    assert "../project_motion_architecture_demo/architecture_motion_studio.html" in redirect_stub.read_text(encoding="utf-8")

    studio_html = target / "project_motion_architecture_demo" / "architecture_motion_studio.html"
    assert studio_html.exists()
    studio_text = studio_html.read_text(encoding="utf-8")
    assert "tab-d" in studio_text
    assert "td-shadow-finops-sim" in studio_text
    assert "Alpha Risk Svc" in studio_text
    assert not re.findall(init_project.UNREPLACED_TOKEN_PATTERN, studio_text)
    assert "{{PROJECT_NAME}}" not in studio_text
    assert "closeguard" not in studio_text.lower()
    assert not re.search(r"<(?:script|link)\b[^>]+https?://", studio_text, re.IGNORECASE)

    cfg_match = re.search(
        r'<script id="view1-domain-config" type="application/json">(.*?)</script>',
        studio_text,
        re.DOTALL,
    )
    assert cfg_match is not None, "Rendered child repo missing #view1-domain-config"
    rendered_cfg = json.loads(cfg_match.group(1))
    assert rendered_cfg["projectId"] == "alpha-risk-svc"
    assert rendered_cfg["packageName"] == "alpha_risk_svc"
    assert len(rendered_cfg["nodes"]) == 11
    assert set(rendered_cfg["acts"].keys()) == {"1", "2", "3", "4"}


def test_step2_view1_json_config_and_atomic_sync_guardrail() -> None:
    """View 1 uses domain-neutral #view1-domain-config JSON, View 2 is intact, and atomic sync guardrail is present."""
    studio_html = (REPO_ROOT / "project_motion_architecture_demo" / "architecture_motion_studio.html").read_text(
        encoding="utf-8"
    )
    match = re.search(
        r'<script id="view1-domain-config" type="application/json">(.*?)</script>',
        studio_html,
        re.DOTALL,
    )
    assert match is not None, "Missing #view1-domain-config script block"
    cfg = json.loads(match.group(1))
    assert len(cfg["proofChips"]) >= 5
    assert len(cfg["nodes"]) == 11
    assert set(cfg["acts"].keys()) == {"1", "2", "3", "4"}
    assert "verify_domain_invariants" in cfg["act4CodePayload"]["card_c"]

    for forbidden in ("total_debits", "total_credits", "BANK_ACCT_", "TIN_", "Recon", "Decimal Math"):
        assert forbidden not in studio_html, f"Residual accounting/banking term in Motion Studio: {forbidden}"

    for tab_id in ("tab-a", "tab-b", "tab-c", "tab-d"):
        assert tab_id in studio_html, f"View 2 missing {tab_id}"

    guardrail_phrase = "Simultaneous Atomic Doc, Diagram & Motion Studio Sync Guardrail"
    for doc_rel in (
        "GEMINI.md",
        "Enterprise_Blueprint.md",
        "README_TEMPLATE.md",
        "project_motion_architecture_demo/README.md",
    ):
        doc_text = (REPO_ROOT / doc_rel).read_text(encoding="utf-8")
        assert guardrail_phrase in doc_text, f"{doc_rel} missing {guardrail_phrase}"


def test_fix_step_a_child_pyproject_secrets_env_and_sys_path(tmp_path: Path) -> None:
    """Fix Step A: child pyproject.toml, secret entropy/placeholder, .env.example keys, and verify_skeleton sys.path."""
    # Master template root pyproject.toml must remain untouched and lightweight
    master_pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'name = "enterprise-ai-agent-blueprint"' in master_pyproject

    target = tmp_path / "ledger-guard-svc"
    res = _run_cli(
        "--project-id",
        "ledger-guard-svc",
        "--target-dir",
        str(target),
        "--scaffold-dirs",
        "--domain-brief",
    )
    assert res.returncode == 0, res.stdout + res.stderr

    # 1. Child-repo pyproject.toml
    child_pyproject = target / "pyproject.toml"
    assert child_pyproject.exists()
    py_text = child_pyproject.read_text(encoding="utf-8")
    assert 'name = "ledger-guard-svc"' in py_text
    assert '"pydantic>=2.0"' in py_text
    assert '"pydantic-settings>=2.0"' in py_text
    for dev_pkg in ("ruff>=", "mypy>=", "pytest>=", "pytest-asyncio>=", "pytest-cov>=", "pytest-timeout>=", "pre-commit>="):
        assert dev_pkg in py_text, f"Missing dev dependency {dev_pkg}"
    assert 'asyncio_mode = "auto"' in py_text
    assert 'asyncio_default_fixture_loop_scope = "function"' in py_text

    # 2. Config secret entropy & placeholder prefix
    config_text = (target / "src" / "ledger_guard_svc" / "config.py").read_text(encoding="utf-8")
    assert '"placeholder"' in config_text
    assert "len(set(raw)) < 10" in config_text

    # 3. Generated test_shadow_and_skeleton.py includes placeholder/low-entropy test
    shadow_test_text = (target / "tests" / "test_shadow_and_skeleton.py").read_text(encoding="utf-8")
    assert "def test_verify_skeleton_fails_on_low_entropy_or_placeholder_secret" in shadow_test_text

    # 4. .env.example keys
    env_text = (target / ".env.example").read_text(encoding="utf-8")
    assert "FILELOCK_TIMEOUT_SEC=10" in env_text
    assert "SEMANTIC_CACHE_TTL_SEC=3600" in env_text
    assert "PLAN_SIGNING_SECRET_PREVIOUS=" in env_text
    assert "32" in env_text

    # 5. verify_skeleton.py sys.path safety (works before pip install -e .)
    skeleton_path = target / "scripts" / "verify_skeleton.py"
    skeleton_text = skeleton_path.read_text(encoding="utf-8")
    src_expr_idx = skeleton_text.index('Path(__file__).resolve().parent.parent / "src"')
    insert_idx = skeleton_text.index("sys.path.insert(0,")
    pkg_import_idx = skeleton_text.index("from ledger_guard_svc.config import")
    assert src_expr_idx < insert_idx < pkg_import_idx

    import py_compile

    for py_file in (
        target / "src" / "ledger_guard_svc" / "config.py",
        skeleton_path,
        target / "tests" / "test_shadow_and_skeleton.py",
    ):
        py_compile.compile(str(py_file), doraise=True)

    # 6. Bootstrapper cleanup scripts remove tests/test_init_project.py and replace CI workflow
    ps1_text = (REPO_ROOT / "bootstrap.ps1").read_text(encoding="utf-8")
    sh_text = (REPO_ROOT / "bootstrap.sh").read_text(encoding="utf-8")
    for script_text in (ps1_text, sh_text):
        assert "tests/test_init_project.py" in script_text
        assert ".github/workflows/ci.yml" in script_text
        assert "scripts/verify_skeleton.py" in script_text


def test_fix_step_b_xss_escape_timer_teardown_and_a11y() -> None:
    """Fix Step B (FOR-194-02/04): escapeHtml XSS guard, clean timer teardown, keyboard a11y, and README docs."""
    studio_html = (REPO_ROOT / "project_motion_architecture_demo" / "architecture_motion_studio.html").read_text(
        encoding="utf-8"
    )
    demo_readme = (REPO_ROOT / "project_motion_architecture_demo" / "README.md").read_text(encoding="utf-8")

    # 1. escapeHtml helper wraps all dynamic innerHTML interpolations
    assert "function escapeHtml(str)" in studio_html
    assert 'escapeHtml("{{PROJECT_TITLE}}")' in studio_html
    assert "escapeHtml(chip.label)" in studio_html
    assert "escapeHtml(info.what)" in studio_html
    assert "escapeHtml(info.why)" in studio_html
    assert "escapeHtml(info.invariant)" in studio_html
    assert "escapeHtml(info.reusableContract)" in studio_html

    # 2. Clean timer teardown across View 1, View 2, and Tab D on switchView and tab clicks
    assert "function stopV1Sim(pausedFlag)" in studio_html
    assert "stopV1Sim(true)" in studio_html
    assert "stopV2Sim(true)" in studio_html
    assert "stopTdPlayFn()" in studio_html

    # 3. Keyboard accessibility + :focus-visible + #json-modal focus move/restore
    assert ":focus-visible" in studio_html
    assert 'tabindex="0" role="button"' in studio_html
    assert 'ev.key !== "Enter" && ev.key !== " "' in studio_html
    assert "lastFocusedBeforeModal" in studio_html
    assert "openJsonModal()" in studio_html
    assert "closeJsonModal()" in studio_html
    assert "modalCloseBtn.focus()" in studio_html

    # 4. Offline & placeholder invariants preserved
    assert not re.search(r"<(?:script|link)\b[^>]+https?://", studio_html, re.IGNORECASE)
    assert "{{PROJECT_NAME}}" not in studio_html
    assert "closeguard" not in studio_html.lower()

    # 5. Demo README documents escapeHtml & <\/script> escaping rule
    assert "escapeHtml" in demo_readme
    assert r"<\/script>" in demo_readme


def test_fix_step_c_anti_skip_shadow_day1_and_137_loopholes(tmp_path: Path) -> None:
    """Fix Step C (FOR-194-03b/05b/07b/08): Anti-Skip Receipt Gate, SHADOW_AUDIT_ONLY, CLI parity, Day-1 Runbook, & 137/137 sync."""
    # 1. Anti-Skip Receipt Gate in GEMINI.md & Enterprise_Blueprint.md
    for doc_name in ("GEMINI.md", "Enterprise_Blueprint.md"):
        doc_text = (REPO_ROOT / doc_name).read_text(encoding="utf-8")
        assert "Prompt Execution Integrity & Anti-Skip Receipt Gate" in doc_text
        assert "1-to-1 Instruction-to-Diff & Line-Number Receipt Table" in doc_text

    # 2. SHADOW_MODE non-mutation invariant in evals_and_observability.md
    evals_mod = (REPO_ROOT / "governance" / "modules" / "evals_and_observability.md").read_text(encoding="utf-8")
    assert "SHADOW_AUDIT_ONLY" in evals_mod
    assert "settings.shadow_mode" in evals_mod

    # 3. CLI & verification command parity
    bp_text = (REPO_ROOT / "Enterprise_Blueprint.md").read_text(encoding="utf-8")
    assert "python scripts/verify_skeleton.py && ruff check" in bp_text
    assert "run-mcp --transport sse" in bp_text
    readme_tpl = (REPO_ROOT / "README_TEMPLATE.md").read_text(encoding="utf-8")
    assert "{{PROJECT_ID}} run-mcp --transport sse" in readme_tpl
    qs_text = (REPO_ROOT / "QUICKSTART_INSTRUCTIONS.md").read_text(encoding="utf-8")
    assert "--domain-pack" in qs_text

    # 4. Day-1 SRE & Security Operations Runbook scaffolded & rendered into child repos
    target = tmp_path / "ops-guard-svc"
    res = _run_cli(
        "--project-id",
        "ops-guard-svc",
        "--target-dir",
        str(target),
        "--scaffold-dirs",
        "--domain-brief",
    )
    assert res.returncode == 0, res.stdout + res.stderr
    day1_runbook = target / "docs" / "DAY1_OPERATIONS_RUNBOOK.md"
    assert day1_runbook.exists()
    day1_text = day1_runbook.read_text(encoding="utf-8")
    for token in ("ops-guard-svc", "ops_guard_svc", "QUARANTINED", "PLAN_SIGNING_SECRET_PREVIOUS", "verify_ledger_chain()", "replay-policy"):
        assert token in day1_text
    assert not re.findall(init_project.UNREPLACED_TOKEN_PATTERN, day1_text)

    # 5. 137/137 (67 GEM-LH + 70 EBP-LH) cross-propagation sync
    studio_html = (REPO_ROOT / "project_motion_architecture_demo" / "architecture_motion_studio.html").read_text(encoding="utf-8")
    assert "137/137" in studio_html
    assert "67 GEM-LH + 70 EBP-LH" in studio_html
    assert "130/130" not in studio_html


def test_sentinel_mcp_prefix_exempt_from_residual_audit(tmp_path: Path) -> None:
    """Projects deriving mcp_prefix='sentinel' (e.g. sentinel-claim-guard) must pass residual audit cleanly."""
    target = tmp_path / "sentinel-claim-guard"
    res = _run_cli(
        "--project-id",
        "sentinel-claim-guard",
        "--target-dir",
        str(target),
        "--scaffold-dirs",
    )
    assert res.returncode == 0, res.stdout + res.stderr
    assert "[PASS] Zero residual template strings found" in res.stdout
    assert "Residual template token 'sentinel://'" not in res.stdout + res.stderr

    # Projects with a different mcp_prefix must still catch accidental sentinel:// leaks
    other_cfg = init_project.ProjectConfig(
        project_id="alpha-claim-guard",
        project_title="Alpha Claim Guard",
        package_name="alpha_claim_guard",
        cli_entrypoint="alpha-claim-guard",
        mcp_prefix="alpha",
        db_prefix="alpha",
        env_prefix="ALPHA",
        service_port=8080,
        primary_model="gemini-3.8-flash-high",
        webhook_secret="ALPHA_WEBHOOK_SECRET",
        target_dir=tmp_path / "alpha-claim-guard",
        dry_run=False,
        force=False,
        retrofit=False,
        git_init=False,
        scaffold_dirs=True,
        domain_brief=False,
        brief_file=None,
        idea=None,
        deploy_target="aws-free-tier",
        deploy_target_label="AWS Free Tier (t3.micro / t4g.small)",
        orchestrator="orchestrated",
        orchestration_policy="orchestrated",
        max_memory_mb=512,
        memory_watch_mb=450,
        max_output_tokens=4000,
        cloud_deployment_guide="AWS_Deployment_Guide.md",
    )
    ok, msgs = init_project.audit_generated_files({"GEMINI.md": "MCP Prefix: sentinel://"}, other_cfg)
    assert not ok
    assert any("Residual template token 'sentinel://'" in m for m in msgs)


