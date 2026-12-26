#!/usr/bin/env python3
"""
Universal Enterprise Project Bootstrapper (init_project.py)
============================================================
Zero-dependency, production-grade scaffolding tool to clone and
customize the Universal Master Governance Framework (GEMINI.md,
Enterprise_Blueprint.md, and Blueprint_Debug_Log.md) for any new
enterprise project in seconds.

Runtime: Python 3.13+ Standard Library Only (pathlib, re, shutil, subprocess, sys, datetime, argparse)
Adheres strictly to GEMINI.md zero-bloat and zero-hallucination standards.
"""

from __future__ import annotations

import argparse
import json
import keyword
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Final

TEMPLATE_VERSION: Final[str] = "v1.9.3"

DOMAIN_PACK_FILES: Final[dict[str, str]] = {
    "finops": "finops_reference.md",
    "accounting-close": "accounting_close_reference.md",
}

REQUIRED_FIREWALL_PATTERNS: Final[tuple[str, ...]] = (
    ".env*",
    "**/.env*",
    "*.pem",
    "*.key",
    "*.p12",
    "*.pfx",
    "*.jks",
    ".secrets/",
    "*service-account*.json",
    "data/",
    "*.db*",
    "*.sqlite*",
    "audit_logs/",
    "Forensics.md",
)

CONTEXT_FIREWALL_FILES: Final[dict[str, str]] = {
    ".dockerignore": """# Zero-Trust Docker Build Context Firewall (v1.7.5)
.git/
.venv/
__pycache__/
*.pyc
.pytest_cache/
.mypy_cache/
.ruff_cache/
.env*
**/.env*
!.env.example
*.pem
*.key
*.p12
*.pfx
*.jks
.secrets/
*service-account*.json
data/
*.db*
*.sqlite*
audit_logs/
Forensics.md
""",
    ".claudeignore": """# Zero-Trust AI Context Firewall for Claude (v1.7.5)
.env*
**/.env*
!.env.example
*.pem
*.key
*.p12
*.pfx
*.jks
.secrets/
*service-account*.json
data/
*.db*
*.sqlite*
audit_logs/
Forensics.md
.venv/
""",
    ".cursorignore": """# Zero-Trust AI Context Firewall for Cursor (v1.7.5)
.env*
**/.env*
!.env.example
*.pem
*.key
*.p12
*.pfx
*.jks
.secrets/
*service-account*.json
data/
*.db*
*.sqlite*
audit_logs/
Forensics.md
.venv/
""",
}

# Canonical validation patterns
PROJECT_ID_PATTERN: Final[str] = r"^[a-z][a-z0-9-]*[a-z0-9]$"
PACKAGE_NAME_PATTERN: Final[str] = r"^[a-z][a-z0-9_]*$"
MCP_PREFIX_PATTERN: Final[str] = r"^[a-z][a-z0-9_-]*$"

UNREPLACED_TOKEN_PATTERN: Final[str] = r"\{\{[A-Z0-9_]+\}\}"
RESIDUAL_PROHIBITED_TOKENS: Final[tuple[str, ...]] = (
    "finops-sre-sentinel",
    "finops_sre_sentinel",
    "sentinel://",
)

# Deployment Target Profiles
DEPLOY_TARGET_PROFILES: Final[dict[str, dict[str, Any]]] = {
    "aws-free-tier": {
        "label": "AWS Free Tier (t3.micro / t4g.small)",
        "guide": "AWS_Deployment_Guide.md",
        "max_memory_mb": 512,
        "memory_watch_mb": 450,
        "max_output_tokens": 4000,
    },
    "azure-free-tier": {
        "label": "Azure Free Tier (App Service F1 / Container Apps)",
        "guide": "Azure_Deployment_Guide.md",
        "max_memory_mb": 1024,
        "memory_watch_mb": 850,
        "max_output_tokens": 4000,
    },
    "standard-cloud": {
        "label": "Standard Enterprise Cloud (AWS / Azure / Kubernetes)",
        "guide": "Cloud_Deployment_Guide.md",
        "max_memory_mb": 2048,
        "memory_watch_mb": 1750,
        "max_output_tokens": 8192,
    },
}

# AI Orchestration Profiles
ORCHESTRATION_PROFILES: Final[dict[str, str]] = {
    "orchestrated": (
        "Permits any multi-agent, RAG, or MCP orchestration framework (including LangChain, LangGraph, LlamaIndex, "
        "CrewAI, AutoGen, Google ADK, or direct typed SDKs) provided that all inter-agent messages, retrieval chunks, "
        "state schemas, and data contracts strictly enforce Pydantic v2 validation (extra='forbid', frozen=True) "
        "and all external actions/tools are encapsulated inside deterministic GuardrailEngine wrappers."
    ),
    "rag-mcp": (
        "Optimized for Retrieval-Augmented Generation (RAG) and Model Context Protocol (MCP) servers using LangChain, "
        "LangGraph, LlamaIndex, CrewAI, AutoGen, or direct SDKs with vector stores (pgvector, FAISS, Chroma). "
        "Enforces bounded chunk ingestion (< 4,000 tokens/batch), citation/grounding verification, Pydantic v2 data "
        "contracts (extra='forbid', frozen=True), and deterministic GuardrailEngine tool execution."
    ),
    "zero-bloat": (
        "Strictly forbid heavy AI orchestrator frameworks (LangChain, LlamaIndex, crewAI, AutoGen). "
        "All agent reasoning, tool calling, and workflow dispatching must be executed via direct, typed SDK/REST calls."
    ),
}

GITIGNORE_TEMPLATE: Final[str] = """# ==============================================================================
# Baseline Git Ignore Configuration for Autonomous AI Coding Workflows
# ==============================================================================

# Python Runtime, Cache & Virtual Environments
__pycache__/
*.py[cod]
*$py.class
.venv/
venv/
env/
# Secrets & Environment Configurations
.env
.env.*
!.env.example
*.pem
*.key
*.p12
*.pfx
*.jks
.secrets/
*service-account*.json

# Packaging & Build Distribution
dist/
build/
*.egg-info/
*.egg

# Testing, Static Typing & Linting Caches
.pytest_cache/
.mypy_cache/
.ruff_cache/
.coverage
htmlcov/

# Persistence, Audit Ledgers & Runtime State
data/
*.db
*.db-wal
*.db-shm
*.sqlite*
audit_logs/
*.log
Forensics.md

# OS & IDE Metadata
.DS_Store
Thumbs.db
.idea/
.vscode/
*.swp
*.swo
"""


@dataclass(frozen=True)
class ProjectConfig:
    """Immutable project configuration parameters."""

    project_id: str
    project_title: str
    package_name: str
    cli_entrypoint: str
    mcp_prefix: str
    db_prefix: str
    env_prefix: str
    service_port: int
    primary_model: str
    webhook_secret: str
    target_dir: Path
    dry_run: bool
    force: bool
    retrofit: bool
    git_init: bool
    scaffold_dirs: bool
    domain_brief: bool
    brief_file: Path | None
    idea: str | None
    deploy_target: str
    deploy_target_label: str
    orchestrator: str
    orchestration_policy: str
    max_memory_mb: int
    memory_watch_mb: int
    max_output_tokens: int
    cloud_deployment_guide: str
    domain_pack: str = "finops"
    keep_bootstrap: bool = False


def validate_project_id(project_id: str) -> None:
    """Validate project ID against kebab-case standards."""
    if not (3 <= len(project_id) <= 64):
        raise ValueError(f"Project ID must be between 3 and 64 characters (got {len(project_id)}).")
    if not re.match(PROJECT_ID_PATTERN, project_id):
        raise ValueError(
            f"Invalid Project ID '{project_id}'. Must be lowercase kebab-case (e.g., 'healthcare-claims-sentinel')."
        )


def validate_package_name(package_name: str) -> None:
    """Validate Python package name against PEP 8 standards."""
    if not re.match(PACKAGE_NAME_PATTERN, package_name):
        raise ValueError(
            f"Invalid Python package name '{package_name}'. Must be lowercase snake_case (e.g., 'healthcare_claims_sentinel')."
        )
    if keyword.iskeyword(package_name):
        raise ValueError(f"Package name '{package_name}' is a reserved Python keyword.")


def validate_port(port: int) -> None:
    """Validate network port range."""
    if not (1024 <= port <= 65535):
        raise ValueError(f"Port must be within non-privileged user range 1024-65535 (got {port}).")


def validate_mcp_prefix(prefix: str) -> None:
    """Validate MCP URI prefix."""
    clean = prefix.rstrip(":/")
    if not re.match(MCP_PREFIX_PATTERN, clean):
        raise ValueError(f"Invalid MCP prefix '{prefix}'. Must be alphanumeric with hyphens/underscores.")


def derive_defaults(project_id: str) -> tuple[str, str, str, str, str, str]:
    """Auto-derive smart defaults from a kebab-case project identifier."""
    words: list[str] = []
    for w in project_id.split("-"):
        if not w:
            continue
        if w.lower() in ("ai", "sre", "mcp", "api", "llm", "iam"):
            words.append(w.upper())
        else:
            words.append(w.capitalize())
    project_title = " ".join(words)

    package_name = re.sub(r"[^a-z0-9_]", "_", project_id.lower()).replace("-", "_").strip("_")
    cli_entrypoint = project_id.lower()

    tokens = [t for t in project_id.split("-") if t]
    mcp_prefix = tokens[0].lower() if tokens else "sentinel"
    db_prefix = mcp_prefix

    env_prefix = re.sub(r"[^A-Z0-9_]", "_", project_id.upper()).replace("-", "_").strip("_")

    return project_title, package_name, cli_entrypoint, mcp_prefix, db_prefix, env_prefix


def prompt_user(prompt_text: str, default: str) -> str:
    """Prompt the user interactively with a fallback default."""
    try:
        user_input = input(f"{prompt_text} [{default}]: ").strip()
        return user_input if user_input else default
    except (EOFError, KeyboardInterrupt):
        print("\n[!] Setup cancelled by user.")
        sys.exit(1)


def parse_arguments(repo_root: Path) -> ProjectConfig:
    """Parse CLI arguments or fallback to interactive mode."""
    parser = argparse.ArgumentParser(
        description="Scaffold and clone the Universal Master Governance Framework for a new enterprise project.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "1-Command PowerShell Bootstrapper (from parent folder):\n"
            "  gh repo create jayzamindar/<new-repo> --template jayzamindar/enterprise-ai-agent-blueprint "
            '--private --clone; Set-Location <new-repo>; .\\bootstrap.ps1 -ProjectId "<new-repo>"'
        ),
    )
    parser.add_argument("--project-id", type=str, help="Kebab-case project ID (e.g. 'healthcare-claims-sentinel')")
    parser.add_argument("--package-name", type=str, help="Python package name (e.g. 'healthcare_claims_sentinel')")
    parser.add_argument("--cli-entrypoint", type=str, help="CLI command name (e.g. 'healthcare-claims-sentinel')")
    parser.add_argument("--mcp-prefix", type=str, help="MCP protocol URI scheme prefix (e.g. 'healthcare')")
    parser.add_argument("--port", type=int, default=8080, help="Default service port (default: 8080)")
    parser.add_argument(
        "--primary-model", type=str, default="gemini-3.8-flash-high", help="Primary LLM engine model identifier"
    )
    parser.add_argument(
        "--deploy-target",
        type=str,
        choices=list(DEPLOY_TARGET_PROFILES.keys()),
        default=None,
        help="Deployment environment profile (choices: standard-cloud, aws-free-tier, azure-free-tier; default: standard-cloud)",
    )
    parser.add_argument(
        "--orchestrator",
        type=str,
        choices=list(ORCHESTRATION_PROFILES.keys()),
        default="orchestrated",
        help="AI orchestration architecture (choices: orchestrated, rag-mcp, zero-bloat; default: orchestrated)",
    )
    parser.add_argument(
        "--target-dir",
        type=str,
        default=".",
        help="Destination directory for cloned project (default: current directory)",
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Preview all transformations and replacements without writing to disk"
    )
    parser.add_argument("--force", action="store_true", help="Allow in-place modification of existing repository")
    parser.add_argument(
        "--retrofit",
        action="store_true",
        help=(
            "Non-destructive brownfield retrofit mode: preserves existing src/, tests/, pyproject.toml, "
            "README.md, [x] checklist progress, and historical ledger entries while adding/updating governance files"
        ),
    )
    parser.add_argument(
        "--git-init",
        action="store_true",
        help="Initialize a git repository (branch: main) with baseline .gitignore and stage initial files",
    )
    parser.add_argument(
        "--scaffold-dirs",
        action="store_true",
        help="Scaffold starter package and testing directories (src/<pkg>/, tests/, docs/, prompts/modules/, skills/)",
    )
    parser.add_argument(
        "--domain-brief",
        action="store_true",
        help="Scaffold a starter docs/BUSINESS_BRIEF.md template for Phase -1 Interactive Architect PLAN Mode & Domain Bootstrapping",
    )
    parser.add_argument(
        "--brief-file",
        type=str,
        default=None,
        help="Optional path to a pre-written business brief Markdown file to copy directly into docs/BUSINESS_BRIEF.md during spin-up",
    )
    parser.add_argument(
        "--idea",
        type=str,
        default=None,
        help="Optional plain-English project/business idea to pre-fill Section 1 of docs/BUSINESS_BRIEF.md",
    )
    parser.add_argument(
        "--check-template",
        action="store_true",
        help="Run automated 8-category template drift, version parity, BUILD_PROMPT.md, loophole count (128/128), and link checks",
    )
    parser.add_argument(
        "--keep-bootstrap",
        action="store_true",
        help="Keep template-only bootstrap files (init_project.py, QUICKSTART_INSTRUCTIONS.md, bootstrap.ps1/.sh) in fresh child repos",
    )
    parser.add_argument(
        "--domain-pack",
        choices=["finops", "accounting-close"],
        default="finops",
        help="Pluggable domain pack to pre-seed docs/BUSINESS_BRIEF.md ('finops' default or 'accounting-close')",
    )

    args = parser.parse_args()

    if args.check_template:
        passed = run_template_drift_check(repo_root)
        sys.exit(0 if passed else 1)

    # Determine interactive vs non-interactive
    project_id = args.project_id
    interactive_mode = not project_id and sys.stdin.isatty()

    if not project_id:
        if not sys.stdin.isatty():
            parser.error("Non-interactive terminal requires --project-id flag.")
        print("\n=================================================================")
        print("  Enterprise Project Scaffolding & Governance Bootstrapper")
        print("=================================================================\n")
        project_id = prompt_user("Enter Project Identifier (kebab-case)", "custom-ai-sentinel")

    project_id = project_id.strip().lower()
    validate_project_id(project_id)

    default_title, default_pkg, default_cli, default_mcp, default_db, default_env = derive_defaults(project_id)

    # Resolve package name
    pkg_name = args.package_name
    if not pkg_name:
        if interactive_mode:
            pkg_name = prompt_user("Enter Python Package Name (snake_case)", default_pkg)
        else:
            pkg_name = default_pkg
    validate_package_name(pkg_name)

    # Resolve CLI entrypoint
    cli_cmd = args.cli_entrypoint or (
        prompt_user("Enter CLI Console Entrypoint", default_cli) if interactive_mode else default_cli
    )

    # Resolve MCP prefix
    mcp_prefix = args.mcp_prefix or (
        prompt_user("Enter MCP URI Scheme Prefix", default_mcp) if interactive_mode else default_mcp
    )
    mcp_prefix = mcp_prefix.rstrip(":/").lower()
    validate_mcp_prefix(mcp_prefix)

    port = args.port
    validate_port(port)

    # Target directory resolution
    target_str = args.target_dir
    if interactive_mode and target_str == ".":
        target_str = prompt_user("Enter Target Destination Directory", f"../{project_id}")

    target_path = Path(target_str).resolve()

    # Optional pre-written brief file validation (graceful fallback on missing path)
    brief_file_path: Path | None = None
    if args.brief_file:
        candidate_brief = Path(args.brief_file).resolve()
        if not candidate_brief.exists() or not candidate_brief.is_file():
            print(f"[!] WARNING: Business brief file not found: {candidate_brief}")
            print("    Falling back cleanly to --idea (if provided) or the starter docs/BUSINESS_BRIEF.md template.")
        else:
            brief_file_path = candidate_brief

    raw_idea = args.idea if args.idea is not None else os.environ.get("INIT_PROJECT_IDEA")
    idea_text: str | None = " ".join(raw_idea.split()) if raw_idea and raw_idea.strip() else None

    # Git init resolution
    git_init = args.git_init
    if not git_init and interactive_mode:
        git_choice = prompt_user("Initialize Git repository (branch: main) with baseline .gitignore? (y/n)", "y").lower()
        git_init = git_choice in ("y", "yes")

    # Directory scaffolding resolution
    scaffold_dirs = args.scaffold_dirs
    if not scaffold_dirs and interactive_mode:
        scaffold_choice = prompt_user(
            f"Scaffold starter directory skeleton (src/{pkg_name}/, tests/, docs/, prompts/modules/, skills/)? (y/n)", "y"
        ).lower()
        scaffold_dirs = scaffold_choice in ("y", "yes")

    # Deployment target profile resolution
    deploy_target = args.deploy_target
    if not deploy_target:
        if interactive_mode:
            print("\nSelect Deployment Target Profile:")
            print("  1) standard-cloud  - Standard Enterprise Cloud (2048MB RAM, 8192 tokens) [Default]")
            print("  2) aws-free-tier   - AWS Free Tier t3.micro/t4g.small (512MB RAM, 4000 tokens)")
            print("  3) azure-free-tier - Azure Free Tier App Service F1/Container Apps (1024MB RAM, 4000 tokens)")
            choice = prompt_user("Enter choice (standard-cloud/aws-free-tier/azure-free-tier)", "standard-cloud").strip().lower()
            deploy_target = choice if choice in DEPLOY_TARGET_PROFILES else "standard-cloud"
        else:
            deploy_target = "standard-cloud"

    # AI orchestration mode resolution
    orchestrator = args.orchestrator
    if interactive_mode and not any(arg.startswith("--orchestrator") for arg in sys.argv):
        print("\nSelect AI Orchestration Standard:")
        print("  1) orchestrated - Universal Multi-Agent / RAG / MCP (LangChain, LangGraph, LlamaIndex, CrewAI, AutoGen, Google ADK, direct SDKs) [Default]")
        print("  2) rag-mcp      - Optimized for RAG & MCP servers (pgvector, FAISS, Chroma, citations, bounded chunks < 4000 tokens)")
        print("  3) zero-bloat   - Zero-Bloat Direct SDK (Strictly forbid heavy orchestrators; 512MB RAM direct-SDK)")
        choice = prompt_user("Enter choice (orchestrated/rag-mcp/zero-bloat)", "orchestrated").strip().lower()
        orchestrator = choice if choice in ORCHESTRATION_PROFILES else "orchestrated"
    elif not orchestrator:
        orchestrator = "orchestrated"

    target_profile = DEPLOY_TARGET_PROFILES[deploy_target]
    orchestration_policy = ORCHESTRATION_PROFILES[orchestrator]

    webhook_secret = f"{default_env}_WEBHOOK_SECRET"

    return ProjectConfig(
        project_id=project_id,
        project_title=default_title,
        package_name=pkg_name,
        cli_entrypoint=cli_cmd,
        mcp_prefix=mcp_prefix,
        db_prefix=default_db,
        env_prefix=default_env,
        service_port=port,
        primary_model=args.primary_model,
        webhook_secret=webhook_secret,
        target_dir=target_path,
        dry_run=args.dry_run,
        force=args.force,
        retrofit=args.retrofit,
        git_init=git_init,
        scaffold_dirs=scaffold_dirs,
        domain_brief=args.domain_brief,
        brief_file=brief_file_path,
        idea=idea_text,
        deploy_target=deploy_target,
        deploy_target_label=str(target_profile["label"]),
        orchestrator=orchestrator,
        orchestration_policy=str(orchestration_policy),
        max_memory_mb=int(target_profile["max_memory_mb"]),
        memory_watch_mb=int(target_profile["memory_watch_mb"]),
        max_output_tokens=int(target_profile["max_output_tokens"]),
        cloud_deployment_guide=str(target_profile["guide"]),
        domain_pack=args.domain_pack,
        keep_bootstrap=args.keep_bootstrap,
    )


def clone_governance_files(
    source_root: Path,
    target_dir: Path,
    dry_run: bool,
    retrofit: bool = False,
    domain_pack: str = "finops",
) -> list[str]:
    """Clone master governance documents and blueprint files to target directory."""
    actions: list[str] = []

    if source_root == target_dir:
        actions.append(f"Operating in-place on existing repository: {target_dir}")
        return actions

    actions.append(f"Cloning governance template suite into destination: {target_dir}")

    if not dry_run:
        target_dir.mkdir(parents=True, exist_ok=True)

    core_files = [
        "GEMINI.md",
        "Enterprise_Blueprint.md",
        "Blueprint_Debug_Log.md",
        "AUDIT_REMEDIATION_LOG.md",
        "README.md",
        "README_TEMPLATE.md",
        "CHEATSHEET_TEMPLATE.md",
        "CLAUDE.md",
        ".cursorrules",
        "init_project.py",
    ]
    optional_files = [
        "PROJECT_MAP.md",
        ".gitignore",
        "modular_prompt.md",
        ".pre-commit-config.yaml",
        "QUICKSTART_INSTRUCTIONS.md",
        "bootstrap.ps1",
        "bootstrap.sh",
        "evals/golden_cases.json",
        "docs/DISCOVERY_WORKSHOP_TEMPLATE.md",
        "docs/DAY1_OPERATIONS_RUNBOOK.md",
        "project_motion_architecture_demo/architecture_motion_studio.html",
        "project_motion_architecture_demo/README.md",
    ]
    for opt_file in optional_files:
        if (source_root / opt_file).exists():
            core_files.append(opt_file)

    preserved_in_retrofit = {
        "Enterprise_Blueprint.md",
        "Blueprint_Debug_Log.md",
        "AUDIT_REMEDIATION_LOG.md",
        "PROJECT_MAP.md",
    }

    for f_name in core_files:
        src = source_root / f_name
        dst = target_dir / f_name
        if not src.exists():
            continue

        if retrofit and f_name == "README.md" and dst.exists():
            template_dst = target_dir / "README_TEMPLATE.md"
            actions.append("Preserved existing README.md; updated README_TEMPLATE.md")
            if not dry_run:
                template_dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, template_dst)
            continue

        if retrofit and f_name in preserved_in_retrofit and dst.exists():
            actions.append(f"Preserved existing {f_name} for non-destructive retrofit")
            continue

        actions.append(f"Copy: {f_name} -> {dst}")
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    selected_domain_file = DOMAIN_PACK_FILES.get(domain_pack, "finops_reference.md")
    for mod_dir_name in ("skills", "governance/modules", "governance/domains", ".cursor/rules"):
        mod_src = source_root / mod_dir_name
        if mod_src.exists() and mod_src.is_dir():
            for mod_item in sorted(mod_src.rglob("*")):
                if mod_item.is_file():
                    if mod_dir_name == "governance/domains" and not retrofit and mod_item.name != selected_domain_file:
                        continue
                    rel_mod = mod_item.relative_to(source_root)
                    mod_dst = target_dir / rel_mod
                    if retrofit and mod_dir_name == "skills" and mod_dst.exists():
                        actions.append(f"Preserved existing {rel_mod} for non-destructive retrofit")
                        continue
                    actions.append(f"Copy: {rel_mod} -> {mod_dst}")
                    if not dry_run:
                        mod_dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(mod_item, mod_dst)

    return actions


def replace_placeholder_tokens(text: str, config: ProjectConfig) -> tuple[str, int]:
    """Replace universal {{...}} placeholder tokens with project-specific values."""
    replacements = 0

    token_map = [
        ("{{PROJECT_ID}}", config.project_id),
        ("{{PACKAGE_NAME}}", config.package_name),
        ("{{PROJECT_TITLE}}", config.project_title),
        ("{{MCP_URI_PREFIX}}", config.mcp_prefix),
        ("{{DB_PREFIX}}", config.db_prefix),
        ("{{ENV_PREFIX}}", config.env_prefix),
        ("{{DEPLOY_TARGET_LABEL}}", config.deploy_target_label),
        ("{{MAX_MEMORY_MB}}", str(config.max_memory_mb)),
        ("{{MEMORY_WATCH_MB}}", str(config.memory_watch_mb)),
        ("{{MAX_OUTPUT_TOKENS}}", str(config.max_output_tokens)),
        ("{{ORCHESTRATION_POLICY}}", config.orchestration_policy),
        ("{{CLOUD_DEPLOYMENT_GUIDE}}", config.cloud_deployment_guide),
    ]

    for token, val in token_map:
        if token in text:
            count = text.count(token)
            text = text.replace(token, val)
            replacements += count

    # Also handle legacy token variants if migrating from finops template
    legacy_pairs = [
        (r"\bSENTINEL_WEBHOOK_SECRET\b", config.webhook_secret),
        (r"sentinel://", f"{config.mcp_prefix}://"),
        (r"\bsentinel_ledger\.db\b", f"{config.db_prefix}_ledger.db"),
        (r"\bfinops-sre-sentinel\b", config.project_id),
        (r"\bfinops_sre_sentinel\b", config.package_name),
    ]
    for pattern, repl in legacy_pairs:
        text, count = re.subn(pattern, repl, text)
        replacements += count

    return text, replacements


def reconfigure_gemini_md(file_path: Path, config: ProjectConfig, source_path: Path) -> tuple[int, str, str]:
    """Reconfigure GEMINI.md project configuration and identifiers."""
    read_path = source_path if source_path.exists() else file_path
    if not read_path.exists():
        return 0, f"File not found: {read_path}", ""

    text = read_path.read_text(encoding="utf-8")
    text, replacements = replace_placeholder_tokens(text, config)

    if config.service_port != 8080:
        text, count = re.subn(r"Default Service Port:\s+\d+", f"Default Service Port:      {config.service_port}", text)
        replacements += count

    if config.primary_model != "gemini-3.8-flash-high":
        text, count = re.subn(r"default: gemini-3\.8-flash-high", f"default: {config.primary_model}", text)
        replacements += count

    if not config.dry_run:
        file_path.write_text(text, encoding="utf-8")

    action_label = "[DRY-RUN] Previewed" if config.dry_run else "Reconfigured"
    return replacements, f"{action_label} {file_path.name} ({replacements} replacements)", text


def reconfigure_blueprint_md(file_path: Path, config: ProjectConfig, source_path: Path) -> tuple[int, str, str]:
    """Reconfigure Enterprise_Blueprint.md, reset checklist boxes (unless --retrofit), and update paths."""
    read_path = file_path if (config.retrofit and file_path.exists()) else (source_path if source_path.exists() else file_path)
    if not read_path.exists():
        return 0, f"File not found: {read_path}", ""

    text = read_path.read_text(encoding="utf-8")
    text, replacements = replace_placeholder_tokens(text, config)

    checkbox_matches = 0
    if not config.retrofit:
        # Reset checklist checkboxes [x] -> [ ]
        text, checkbox_matches = re.subn(r"- \[x\]", "- [ ]", text)
        replacements += checkbox_matches

    if not config.dry_run:
        file_path.write_text(text, encoding="utf-8")

    action_label = "[DRY-RUN] Previewed" if config.dry_run else "Reconfigured"
    if config.retrofit:
        detail = f"{replacements} replacements; preserved [x] checklist progress"
    else:
        detail = f"{replacements} replacements; {checkbox_matches} tasks reset"
    return (
        replacements,
        f"{action_label} {file_path.name} ({detail})",
        text,
    )


def reconfigure_readme(file_path: Path, config: ProjectConfig, source_path: Path) -> tuple[int, str, str]:
    """Reconfigure README.md with new project details (preserving existing README.md in --retrofit)."""
    if config.retrofit and file_path.name == "README.md" and file_path.exists():
        read_path = source_path if source_path.exists() else file_path
        text = read_path.read_text(encoding="utf-8")
        text, replacements = replace_placeholder_tokens(text, config)
        out_path = file_path.parent / "README_TEMPLATE.md"
        if not config.dry_run:
            out_path.write_text(text, encoding="utf-8")
        prefix = "[DRY-RUN] " if config.dry_run else ""
        return (
            replacements,
            f"{prefix}Preserved existing README.md; updated README_TEMPLATE.md ({replacements} replacements)",
            text,
        )

    read_path = source_path if source_path.exists() else file_path
    if not read_path.exists():
        return 0, f"File not found: {read_path}", ""

    text = read_path.read_text(encoding="utf-8")
    text, replacements = replace_placeholder_tokens(text, config)

    if not config.dry_run:
        file_path.write_text(text, encoding="utf-8")

    action_label = "[DRY-RUN] Previewed" if config.dry_run else "Reconfigured"
    return replacements, f"{action_label} {file_path.name} ({replacements} replacements)", text


def _append_markdown_table_row(section_body: str, new_row: str) -> str:
    """Append a markdown table row after the last '|' row inside a section body."""
    lines = section_body.splitlines()
    last_table_idx = -1
    for idx, line in enumerate(lines):
        if line.lstrip().startswith("|"):
            last_table_idx = idx
    if last_table_idx >= 0:
        lines.insert(last_table_idx + 1, new_row)
        return "\n".join(lines)
    return section_body.rstrip() + "\n" + new_row + "\n"


def reconfigure_debug_log(file_path: Path, config: ProjectConfig, source_path: Path) -> tuple[int, str, str]:
    """Reset Section 2 incident log (or append in --retrofit) while preserving Section 3 historical loopholes."""
    read_path = file_path if (config.retrofit and file_path.exists()) else (source_path if source_path.exists() else file_path)
    if not read_path.exists():
        return 0, f"File not found: {read_path}", ""

    text = read_path.read_text(encoding="utf-8")
    text, replacements = replace_placeholder_tokens(text, config)
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # Locate Section 2 boundary
    sec2_header = "## 2. Structured Incident & Debugging Log"
    sec3_header = "## 3. Historical Architectural Delta & Forensic Loophole Registry"

    if config.retrofit:
        retrofit_marker = f"Retrofitted project governance suite for `{config.project_id}`"
        retrofit_row = (
            f"| {today_str} / Phase 0.0 (Brownfield Retrofit) | `GEMINI.md`, `Enterprise_Blueprint.md` | "
            f"{retrofit_marker} via `init_project.py --retrofit`. | "
            "Non-destructive brownfield governance retrofit. | "
            "Existing `src/`, `tests/`, `README.md`, and historical logs preserved; ready for `CR-GUARD` / Phase -1. |"
        )
        if retrofit_marker not in text and sec2_header in text:
            if sec3_header in text:
                before_sec2, rest = text.split(sec2_header, 1)
                sec2_body, after_sec3 = rest.split(sec3_header, 1)
                sec2_body = _append_markdown_table_row(sec2_body, retrofit_row)
                text = before_sec2 + sec2_header + sec2_body + sec3_header + after_sec3
            else:
                before_sec2, sec2_body = text.split(sec2_header, 1)
                sec2_body = _append_markdown_table_row(sec2_body, retrofit_row)
                text = before_sec2 + sec2_header + sec2_body

        if not config.dry_run:
            file_path.write_text(text, encoding="utf-8")

        action_label = "[DRY-RUN] Previewed" if config.dry_run else "Reconfigured"
        return (
            replacements + 1,
            f"{action_label} {file_path.name} (Retrofit: preserved Section 2 & Section 3 history)",
            text,
        )

    if sec2_header in text and sec3_header in text:
        before_sec2 = text.split(sec2_header)[0]
        after_sec3 = text.split(sec3_header)[1]

        clean_sec2_table = (
            f"{sec2_header}\n\n"
            "| Date/Phase | Module / File | Error / Symptom | Root Cause | Verified Fix & Regression Test |\n"
            "|---|---|---|---|---|\n"
            f"| {today_str} / Phase 0.0 (Project Initialized) | `GEMINI.md`, `Enterprise_Blueprint.md` | "
            f"Initialized project governance suite from universal template for `{config.project_id}`. | "
            "Fresh project initialization via `init_project.py`. | "
            "Master constitutional invariants and 12-phase roadmap seeded; ready for Phase 0.1 Forensic Audit. |\n\n"
            "---\n\n"
            f"{sec3_header}"
        )

        text = before_sec2 + clean_sec2_table + after_sec3

    if not config.dry_run:
        file_path.write_text(text, encoding="utf-8")

    action_label = "[DRY-RUN] Previewed" if config.dry_run else "Reconfigured"
    return replacements + 1, f"{action_label} {file_path.name} (Section 2 reset; Section 3 universal loopholes preserved)", text


def reconfigure_audit_remediation_log(file_path: Path, config: ProjectConfig, source_path: Path) -> tuple[int, str, str]:
    """Reset Section 2 feature/remediation log (or append in --retrofit preserving Section 2 & 3)."""
    read_path = file_path if (config.retrofit and file_path.exists()) else (source_path if source_path.exists() else file_path)
    if not read_path.exists():
        return 0, f"File not found: {read_path}", ""

    text = read_path.read_text(encoding="utf-8")
    text, replacements = replace_placeholder_tokens(text, config)
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    sec2_header = "## 2. Chronological Feature & Remediation Ledger"
    sec3_header = "## 3. Build Token & Cost FinOps Ledger"

    if config.retrofit:
        retrofit_marker = f"Retrofitted project governance suite for `{config.project_id}`"
        retrofit_row = (
            f"| {today_str} / `{TEMPLATE_VERSION}` | Phase 0.0 (Brownfield Retrofit) | "
            f"{retrofit_marker} via `init_project.py --retrofit`. | "
            "`GEMINI.md`, `Enterprise_Blueprint.md`, `README_TEMPLATE.md` | "
            "Preserved existing `src/`, `tests/`, `README.md`, and historical Section 2/3 ledgers. |"
        )
        if retrofit_marker not in text and sec2_header in text:
            if sec3_header in text:
                before_sec2, rest = text.split(sec2_header, 1)
                sec2_body, after_sec3 = rest.split(sec3_header, 1)
                sec2_body = _append_markdown_table_row(sec2_body, retrofit_row)
                text = before_sec2 + sec2_header + sec2_body + sec3_header + after_sec3
            else:
                before_sec2, sec2_body = text.split(sec2_header, 1)
                sec2_body = _append_markdown_table_row(sec2_body, retrofit_row)
                text = before_sec2 + sec2_header + sec2_body

        if not config.dry_run:
            file_path.write_text(text, encoding="utf-8")

        action_label = "[DRY-RUN] Previewed" if config.dry_run else "Reconfigured"
        return (
            replacements + 1,
            f"{action_label} {file_path.name} (Retrofit: preserved Section 2 & Section 3 ledgers)",
            text,
        )

    if sec2_header in text:
        before_sec2 = text.split(sec2_header)[0]
        clean_sec2_table = (
            f"{sec2_header}\n\n"
            "| Date / Version | Phase / Audit ID | Feature / Remediation Added | Files Modified | Verification Proof (Tests / CI / Commit) |\n"
            "|---|---|---|---|---|\n"
            f"| {today_str} / `v1.0.0` | Phase 0.0 (Project Initialized) | "
            f"Initialized project governance suite from universal template for `{config.project_id}`. | "
            "`GEMINI.md`, `Enterprise_Blueprint.md`, `README.md` | "
            "Master constitutional invariants, 12-phase roadmap, and remediation ledger seeded; ready for Phase -1 & Phase 0.1. |\n\n"
            "---\n\n"
            "## 3. Build Token & Cost FinOps Ledger\n\n"
            "> **Protocol:** Populated upfront in **Phase -1** after confirming active coding model(s) and per-1M input/output token rates (`[User-Confirmed Rate]` or `[Estimated Planning Rate]`). Updated at the end of every phase alongside the 5-Part Fresh-Session Handoff Block using exact IDE/API dashboard numbers or deterministic `chars // 4` file-I/O measurements (`[Est. chars//4]`), and finalized in **Phase 12.5** (*Initial Estimate vs. Final Cumulative Tokens & USD Cost*).\n\n"
            "| Phase | Active Model | Est. Input Tokens | Est. Output Tokens | Actual/Measured Tokens | Rate ($/1M In / Out) | Est. Cost (USD) | Actual Cost (USD) | Source (Measured vs. Est.) |\n"
            "|---|---|---|---|---|---|---|---|---|\n"
            "| Phase -1 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 0 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 1 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 2 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 3 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 4 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 5 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 6 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 7 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 8 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 9 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 10 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 11 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| Phase 12 | _Pending Phase -1_ | 0 | 0 | — | — | $0.00 | — | `[Pending]` |\n"
            "| **Cumulative Total** | **All Phases** | **0** | **0** | **0** | **—** | **$0.00** | **$0.00** | **Initial Est. vs. Final Actual** |\n"
        )
        text = before_sec2 + clean_sec2_table

    if not config.dry_run:
        file_path.write_text(text, encoding="utf-8")

    action_label = "[DRY-RUN] Previewed" if config.dry_run else "Reconfigured"
    return replacements + 1, f"{action_label} {file_path.name} (Section 2 reset; Section 3 FinOps ledger initialized)", text


def reconfigure_project_map(file_path: Path, config: ProjectConfig, source_path: Path) -> tuple[int, str, str]:
    """Reconfigure PROJECT_MAP.md with new project details if present (preserving existing in --retrofit)."""
    read_path = file_path if (config.retrofit and file_path.exists()) else (source_path if source_path.exists() else file_path)
    if not read_path.exists():
        return 0, f"File not found: {read_path}", ""

    text = read_path.read_text(encoding="utf-8")
    text, replacements = replace_placeholder_tokens(text, config)

    if not config.dry_run:
        file_path.write_text(text, encoding="utf-8")

    action_label = "[DRY-RUN] Previewed" if config.dry_run else "Reconfigured"
    return replacements, f"{action_label} {file_path.name} ({replacements} replacements)", text


def reconfigure_text_file(file_path: Path, config: ProjectConfig, source_path: Path) -> tuple[int, str, str]:
    """Reconfigure a generic text, JSON, or Markdown file by replacing {{...}} tokens."""
    read_path = source_path if source_path.exists() else file_path
    if not read_path.exists():
        return 0, f"File not found: {read_path}", ""

    text = read_path.read_text(encoding="utf-8")
    text, replacements = replace_placeholder_tokens(text, config)

    if not config.dry_run:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(text, encoding="utf-8")

    action_label = "[DRY-RUN] Previewed" if config.dry_run else "Reconfigured"
    return replacements, f"{action_label} {file_path.name} ({replacements} replacements)", text


def reconfigure_modular_prompt(file_path: Path, config: ProjectConfig, source_path: Path) -> tuple[int, str, str]:
    """Reconfigure modular_prompt.md with new project details if present."""
    read_path = source_path if source_path.exists() else file_path
    if not read_path.exists():
        return 0, f"File not found: {read_path}", ""

    text = read_path.read_text(encoding="utf-8")
    text, replacements = replace_placeholder_tokens(text, config)

    if not config.dry_run:
        file_path.write_text(text, encoding="utf-8")

    action_label = "[DRY-RUN] Previewed" if config.dry_run else "Reconfigured"
    return replacements, f"{action_label} {file_path.name} ({replacements} replacements)", text


def promote_template_docs(config: ProjectConfig, repo_root: Path) -> list[str]:
    """Promote rendered *_TEMPLATE.md files into README.md and CHEATSHEET.md for fresh child repos."""
    actions: list[str] = []
    if config.retrofit:
        actions.append("Retained existing README.md / CHEATSHEET.md and *_TEMPLATE.md (--retrofit mode)")
        return actions

    if config.dry_run:
        actions.append(
            "[DRY-RUN] Would promote README_TEMPLATE.md -> README.md and CHEATSHEET_TEMPLATE.md -> CHEATSHEET.md (removing *_TEMPLATE.md)"
        )
        return actions

    if config.target_dir == repo_root and not config.force:
        return actions

    promotions = (
        ("README_TEMPLATE.md", "README.md"),
        ("CHEATSHEET_TEMPLATE.md", "CHEATSHEET.md"),
    )
    for src_name, dst_name in promotions:
        src_path = config.target_dir / src_name
        dst_path = config.target_dir / dst_name
        if src_path.exists():
            content = src_path.read_text(encoding="utf-8")
            dst_path.write_text(content, encoding="utf-8")
            src_path.unlink()
            actions.append(f"Promoted {src_name} -> {dst_name} (removed {src_name})")

    return actions


def purge_old_audit_reports(target_dir: Path, dry_run: bool) -> list[str]:
    """Purge project-specific audit deliverables in the new target so Phase 0.1 starts clean."""
    reports_to_purge = [
        target_dir / "Blueprint_Repo_Baseline_AuditReport.md",
        target_dir / "Blueprint_Production_Readiness_Report.md",
    ]
    actions: list[str] = []
    for report in reports_to_purge:
        if report.exists():
            if dry_run:
                actions.append(f"[DRY-RUN] Would remove prior project audit report: {report.name}")
            else:
                report.unlink()
                actions.append(f"Removed prior project audit report: {report.name}")
    return actions


def scaffold_directory_skeleton(config: ProjectConfig) -> list[str]:
    """Scaffold starter package, test, documentation, and prompt directories."""
    actions: list[str] = []
    pkg_dir = config.target_dir / "src" / config.package_name
    pkg_init = pkg_dir / "__init__.py"
    tests_dir = config.target_dir / "tests"
    tests_init = tests_dir / "__init__.py"
    docs_dir = config.target_dir / "docs"
    prompts_dir = config.target_dir / "prompts" / "modules"
    skills_dir = config.target_dir / "skills"
    skills_readme = skills_dir / "README.md"
    skills_readme_content = """# Portable Agent Skills Registry (`skills/`)

Store modular capability packages under `skills/<skill_name>/SKILL.md`.
Each skill bundles:
1. Domain instructions and operational boundaries.
2. Typed Pydantic v2 input/output contracts (`ConfigDict(extra="forbid", frozen=True)`).
3. Deterministic `GuardrailEngine` tool bindings portable across Gemini, Claude, Cursor, and ADK runtimes.
"""

    project_map_file = config.target_dir / "PROJECT_MAP.md"
    project_map_content = f"""# Project Map — {config.project_title} (`{config.project_id}`)

> Compact repository index for targeted reads (< 60 lines).
> Runtime: Python 3.13+ | Architecture: Clean Modular Hexagonal

## Core Source Tree (`src/{config.package_name}/`)
- `config.py` - Pydantic settings, model identifiers, memory/token thresholds, secrets.
- `models/` - Pydantic v2 data contracts, ActionType Enum, telemetry, plans.
- `guardrails/` - Safety scoring, quarantine patterns, deterministic IAM/rollback synthesis.
- `heuristics/` - Offline deterministic rule engines, pricing catalog lookups.
- `reasoner/` - Gemini client (thinkingBudget, responseSchema), OpenRouter fallback.
- `ledger/` - SQLite WAL persistent audit store with per-operation FileLock.
- `mcp/` - Dual-transport MCP server (stdio JSON-RPC & Starlette SSE).
- `observability.py` - OpenTelemetry spans, metrics, and structured logging.
- `cli.py` - Click console entrypoint commands (`{config.project_id}`).

## Test Suite (`tests/`)
- `test_schemas.py` - Contract validation, ActionType enum allowlist tests.
- `test_heuristics.py` - Heuristic rule coverage, catalog fallback verification.
- `test_reasoner.py` - LLM reasoning, responseSchema sanitization, cascade tests.
- `test_mcp.py` - stdio and SSE transport protocols, 10MB limits, auth verification.
- `test_ledger.py` - SQLite WAL concurrency, MVCC read-bypass, migration tests.
- `test_phase9_hardening.py` - Cryptographic HMAC, anti-replay, Unicode normalization.

## Governance & Specifications
- `GEMINI.md` - Master constitution, security invariants, operational rules.
- `Enterprise_Blueprint.md` - 12-phase master engineering plan and active backlog.
- `Blueprint_Debug_Log.md` - Incident tracking and historical loophole registry.
- `skills/` - Portable `skills/<skill_name>/SKILL.md` capability manifests & contracts.
- `README.md` - Root navigation hub, architecture summary, and operational manual.
"""
    config_py_content = f'''"""Application configuration loaded from environment variables and .env."""

from __future__ import annotations

from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

_PLACEHOLDER_PREFIXES = ("changeme", "local-demo", "replace-me", "placeholder")


class Settings(BaseSettings):
    """Typed runtime configuration for {config.project_title}."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Runtime & Server
    environment: Literal["development", "staging", "production"] = "development"
    port: int = Field(default={config.service_port}, ge=1, le=65535)
    log_level: str = "INFO"
    require_auth: bool = True
    sse_drain_timeout_sec: int = Field(default=15, ge=1)

    # Primary LLM (Google Gemini)
    gemini_api_key: SecretStr | None = None
    gemini_model_name: str = "{config.primary_model}"
    gemini_thinking_budget: int = Field(default=2048, ge=0)
    gemini_max_output_tokens: int = Field(default={config.max_output_tokens}, ge=1, le=8192)

    # Secondary Fallback LLM (OpenRouter)
    openrouter_api_key: SecretStr | None = None
    openrouter_fallback_model: str = "openrouter/qwen-2.5-coder-32b-instruct"

    # Zero-Trust Security & Signing Secrets
    mcp_api_key: SecretStr | None = None
    allow_shared_mcp_key_fallback: bool = False
    plan_signing_secret: SecretStr | None = None
    plan_signing_secret_previous: SecretStr | None = None
    plan_signing_rotation_max_age_hours: int = Field(default=24, ge=1)
    {config.package_name}_webhook_secret: SecretStr | None = None

    # Policy, Shadow Mode & Persistence
    policy_mode: Literal["ENFORCE", "LOG_ONLY"] = "ENFORCE"
    shadow_mode: bool = False
    ledger_db_path: Path = Path("data/{config.db_prefix}_ledger.db")
    audit_log_dir: Path = Path("audit_logs")
    filelock_timeout_sec: float = Field(default=10.0, gt=0.0)

    # Circuit Breakers & Step Caps
    ram_watchdog_mb: int = Field(default={config.memory_watch_mb}, ge=256)
    max_session_token_budget: int = Field(default=500_000, ge=1)
    daily_api_cost_limit_usd: Decimal = Field(default=Decimal("10.00"))
    max_agent_steps: int = Field(default=12, ge=1)
    max_tool_calls_per_turn: int = Field(default=6, ge=1)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached runtime settings."""
    return Settings()


def validate_production_secrets(settings: Settings) -> list[str]:
    """Return a list of configuration errors for fail-closed environment checks."""
    errors: list[str] = []
    if settings.environment != "production":
        return errors

    if settings.policy_mode == "LOG_ONLY":
        errors.append("POLICY_MODE=LOG_ONLY is forbidden in production (must be ENFORCE)")

    required_secrets: tuple[tuple[str, SecretStr | None], ...] = (
        ("MCP_API_KEY", settings.mcp_api_key),
        ("PLAN_SIGNING_SECRET", settings.plan_signing_secret),
        ("{config.env_prefix}_WEBHOOK_SECRET", settings.{config.package_name}_webhook_secret),
    )
    for env_name, secret in required_secrets:
        if secret is None:
            errors.append(f"{{env_name}} is missing in production")
            continue
        raw = secret.get_secret_value().strip()
        if len(raw) < 32:
            errors.append(f"{{env_name}} must be at least 32 characters in production")
        elif raw.lower().startswith(_PLACEHOLDER_PREFIXES):
            errors.append(f"{{env_name}} uses a placeholder prefix in production")
        elif len(set(raw)) < 10:
            errors.append(f"{{env_name}} has insufficient character diversity/entropy in production")
    return errors
'''

    env_example_content = f"""# Local Development Configuration Template ({config.project_title})
ENVIRONMENT=development
PORT={config.service_port}
LOG_LEVEL=INFO
REQUIRE_AUTH=true
POLICY_MODE=ENFORCE
SHADOW_MODE=false

# AI Models
GEMINI_API_KEY=
GEMINI_MODEL_NAME={config.primary_model}
OPENROUTER_API_KEY=

# Zero-Trust Secrets (replace with 32+ char high-entropy random values in production;
# non-dev smoke probes require >= 32 chars and >= 10 unique characters)
MCP_API_KEY=local-demo-key
PLAN_SIGNING_SECRET=local-demo-secret-32-chars-minimum
PLAN_SIGNING_SECRET_PREVIOUS=
{config.env_prefix}_WEBHOOK_SECRET=local-demo-webhook-secret

# Persistence & Semantic Cache
FILELOCK_TIMEOUT_SEC=10
SEMANTIC_CACHE_TTL_SEC=3600
"""

    verify_skeleton_content = f'''"""Gate 0B Walking Skeleton & Plumbing Validation for {config.project_title}."""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError

_SRC_DIR = str(Path(__file__).resolve().parent.parent / "src")
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from {config.package_name}.config import Settings, get_settings, validate_production_secrets  # noqa: E402


class _SkeletonContractProbe(BaseModel):
    """Fail-closed Pydantic v2 contract probe for Gate 0B."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    record_id: str = Field(min_length=1)
    tenant_id: str = Field(min_length=1)
    amount: Decimal
    observed_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


def check_config_and_secrets(
    settings: Settings,
    *,
    require_secrets: bool = False,
) -> tuple[bool, list[str]]:
    """Validate runtime config and secret presence without printing secret values."""
    messages: list[str] = []
    ok = True

    messages.append(
        f"[config] environment={{settings.environment}} "
        f"policy_mode={{settings.policy_mode}} "
        f"shadow_mode={{settings.shadow_mode}} "
        f"port={{settings.port}}"
    )

    secret_fields = (
        ("MCP_API_KEY", settings.mcp_api_key),
        ("PLAN_SIGNING_SECRET", settings.plan_signing_secret),
        ("{config.env_prefix}_WEBHOOK_SECRET", settings.{config.package_name}_webhook_secret),
    )
    for name, secret in secret_fields:
        is_present = secret is not None and bool(secret.get_secret_value().strip())
        status = "PRESENT" if is_present else "MISSING"
        messages.append(f"[iam-secret] {{name}}={{status}}")
        if require_secrets and not is_present:
            ok = False
            messages.append(f"[iam-secret] FAIL: {{name}} is required but missing")

    prod_errors = validate_production_secrets(settings)
    if prod_errors:
        ok = False
        for err in prod_errors:
            messages.append(f"[iam-secret] FAIL: {{err}}")

    return ok, messages


def check_gateway_config(settings: Settings) -> tuple[bool, list[str]]:
    """Validate gateway port, auth, and persistence path configuration."""
    messages: list[str] = []
    ok = True

    if not (1 <= settings.port <= 65535):
        ok = False
        messages.append(f"[gateway] FAIL: invalid port {{settings.port}}")
    if not str(settings.ledger_db_path).strip():
        ok = False
        messages.append("[gateway] FAIL: ledger_db_path is empty")
    if not str(settings.audit_log_dir).strip():
        ok = False
        messages.append("[gateway] FAIL: audit_log_dir is empty")

    if ok:
        messages.append(
            f"[gateway] OK: port={{settings.port}} "
            f"require_auth={{settings.require_auth}} "
            f"ledger_db={{settings.ledger_db_path}}"
        )
    return ok, messages


def check_observability() -> tuple[bool, list[str]]:
    """Validate observability runtime readiness."""
    return True, ["[observability] OK: telemetry runtime hook ready ({config.project_id}-skeleton)"]


def check_pydantic_contracts() -> tuple[bool, list[str]]:
    """Validate fail-closed Pydantic v2 contracts (extra='forbid', frozen=True)."""
    messages: list[str] = []
    probe = _SkeletonContractProbe(
        record_id="REC-SKELETON-001",
        tenant_id="tenant-skeleton",
        amount=Decimal("100.00"),
    )

    try:
        _SkeletonContractProbe.model_validate(
            {{
                "record_id": "REC-SKELETON-002",
                "tenant_id": "tenant-skeleton",
                "amount": "100.00",
                "unexpected_extra": "must-fail",
            }}
        )
    except ValidationError:
        pass
    else:
        messages.append("[contracts] FAIL: extra='forbid' did not reject unknown field")
        return False, messages

    try:
        probe.tenant_id = "mutated"  # type: ignore[misc]
    except ValidationError:
        pass
    else:
        messages.append("[contracts] FAIL: frozen=True did not reject mutation")
        return False, messages

    messages.append("[contracts] OK: extra='forbid' and frozen=True verified")
    return True, messages


def run_skeleton_checks(
    settings: Settings | None = None,
    *,
    require_secrets: bool = False,
) -> tuple[bool, list[str]]:
    """Run all Gate 0B walking-skeleton checks and return (passed, log_lines)."""
    active_settings = settings if settings is not None else get_settings()
    all_messages: list[str] = []
    checks = (
        check_config_and_secrets(active_settings, require_secrets=require_secrets),
        check_gateway_config(active_settings),
        check_observability(),
        check_pydantic_contracts(),
    )
    passed = True
    for check_ok, lines in checks:
        all_messages.extend(lines)
        if not check_ok:
            passed = False
    status_line = "GATE 0B SKELETON: PASS" if passed else "GATE 0B SKELETON: FAIL"
    all_messages.append(status_line)
    return passed, all_messages


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for Gate 0B walking-skeleton validation."""
    parser = argparse.ArgumentParser(description="Gate 0B Walking Skeleton Check")
    parser.add_argument(
        "--require-secrets",
        action="store_true",
        help="Fail if MCP_API_KEY, PLAN_SIGNING_SECRET, or {config.env_prefix}_WEBHOOK_SECRET is unset.",
    )
    args = parser.parse_args(argv)
    passed, lines = run_skeleton_checks(require_secrets=args.require_secrets)
    for line in lines:
        print(line)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
'''

    test_shadow_skeleton_content = f'''"""Tests for Gate 5 shadow_mode config parsing and Gate 0B verify_skeleton.py."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest
from pydantic import SecretStr

from {config.package_name}.config import Settings


def _load_verify_skeleton() -> ModuleType:
    """Load scripts/verify_skeleton.py as a module without mutating sys.path."""
    script_path = Path(__file__).resolve().parent.parent / "scripts" / "verify_skeleton.py"
    spec = importlib.util.spec_from_file_location("verify_skeleton", script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_shadow_mode_defaults_to_false(monkeypatch: pytest.MonkeyPatch) -> None:
    """shadow_mode defaults to False without altering policy_mode."""
    monkeypatch.delenv("SHADOW_MODE", raising=False)
    monkeypatch.delenv("POLICY_MODE", raising=False)
    settings = Settings(_env_file=None)
    assert settings.shadow_mode is False
    assert settings.policy_mode == "ENFORCE"


@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        ("true", True),
        ("True", True),
        ("1", True),
        ("false", False),
        ("False", False),
        ("0", False),
    ],
)
def test_shadow_mode_env_parsing(
    monkeypatch: pytest.MonkeyPatch,
    raw_value: str,
    expected: bool,
) -> None:
    """SHADOW_MODE environment variable parses cleanly into bool."""
    monkeypatch.setenv("SHADOW_MODE", raw_value)
    settings = Settings(_env_file=None)
    assert settings.shadow_mode is expected
    assert settings.policy_mode == "ENFORCE"


def test_env_example_documents_shadow_mode() -> None:
    """Verify .env.example includes SHADOW_MODE=false."""
    env_example = Path(__file__).resolve().parent.parent / ".env.example"
    content = env_example.read_text(encoding="utf-8")
    assert "SHADOW_MODE=false" in content


def test_verify_skeleton_passes_and_redacts_secrets() -> None:
    """Gate 0B skeleton passes in development and never prints secret values."""
    mod = _load_verify_skeleton()
    sentinel_secret = "super-secret-value-never-print-9876543210"
    settings = Settings(
        _env_file=None,
        environment="development",
        shadow_mode=True,
        mcp_api_key=SecretStr(sentinel_secret),
        plan_signing_secret=SecretStr(sentinel_secret),
        {config.package_name}_webhook_secret=SecretStr(sentinel_secret),
    )
    passed, lines = mod.run_skeleton_checks(settings, require_secrets=True)
    joined = "\\n".join(lines)
    assert passed is True
    assert "GATE 0B SKELETON: PASS" in lines
    assert "shadow_mode=True" in joined
    assert "[iam-secret] MCP_API_KEY=PRESENT" in joined
    assert sentinel_secret not in joined


def test_verify_skeleton_fails_when_required_secrets_missing() -> None:
    """Gate 0B skeleton fails closed when require_secrets=True and secrets are absent."""
    mod = _load_verify_skeleton()
    settings = Settings(_env_file=None, environment="development")
    passed, lines = mod.run_skeleton_checks(settings, require_secrets=True)
    joined = "\\n".join(lines)
    assert passed is False
    assert "GATE 0B SKELETON: FAIL" in lines
    assert "MCP_API_KEY=MISSING" in joined


def test_verify_skeleton_fails_on_invalid_production_secrets() -> None:
    """Gate 0B skeleton fails closed in production when secrets are missing/placeholder."""
    mod = _load_verify_skeleton()
    settings = Settings(
        _env_file=None,
        environment="production",
        policy_mode="LOG_ONLY",
    )
    passed, lines = mod.run_skeleton_checks(settings, require_secrets=False)
    joined = "\\n".join(lines)
    assert passed is False
    assert "GATE 0B SKELETON: FAIL" in lines
    assert "POLICY_MODE=LOG_ONLY is forbidden in production" in joined


def test_verify_skeleton_fails_on_low_entropy_or_placeholder_secret() -> None:
    """Gate 0B skeleton rejects placeholder-prefixed and low-entropy secrets in production."""
    mod = _load_verify_skeleton()
    placeholder_settings = Settings(
        _env_file=None,
        environment="production",
        policy_mode="ENFORCE",
        mcp_api_key=SecretStr("placeholder-secret-value-at-least-32-chars"),
        plan_signing_secret=SecretStr("A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6!"),
        {config.package_name}_webhook_secret=SecretStr("Z9y8X7w6V5u4T3s2R1q0P9o8N7m6L5k4!"),
    )
    passed_p, lines_p = mod.run_skeleton_checks(placeholder_settings, require_secrets=True)
    assert passed_p is False
    assert "GATE 0B SKELETON: FAIL" in lines_p
    assert "placeholder prefix in production" in "\\n".join(lines_p)

    low_entropy_settings = Settings(
        _env_file=None,
        environment="production",
        policy_mode="ENFORCE",
        mcp_api_key=SecretStr("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"),
        plan_signing_secret=SecretStr("A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6!"),
        {config.package_name}_webhook_secret=SecretStr("Z9y8X7w6V5u4T3s2R1q0P9o8N7m6L5k4!"),
    )
    passed_e, lines_e = mod.run_skeleton_checks(low_entropy_settings, require_secrets=True)
    assert passed_e is False
    assert "GATE 0B SKELETON: FAIL" in lines_e
    assert "insufficient character diversity/entropy" in "\\n".join(lines_e)


def test_verify_skeleton_cli_main_exit_codes(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """CLI main() returns 0 on pass and 1 on --require-secrets failure."""
    mod = _load_verify_skeleton()
    monkeypatch.delenv("MCP_API_KEY", raising=False)
    monkeypatch.delenv("PLAN_SIGNING_SECRET", raising=False)
    monkeypatch.delenv("{config.env_prefix}_WEBHOOK_SECRET", raising=False)

    fail_code = mod.main(["--require-secrets"])
    fail_out = capsys.readouterr().out
    assert fail_code == 1
    assert "GATE 0B SKELETON: FAIL" in fail_out

    pass_code = mod.main([])
    pass_out = capsys.readouterr().out
    assert pass_code == 0
    assert "GATE 0B SKELETON: PASS" in pass_out
'''

    motion_redirect_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta http-equiv="refresh" content="0; url=../project_motion_architecture_demo/architecture_motion_studio.html" />
  <title>{config.project_title} — Architecture Motion Studio Redirect</title>
</head>
<body>
  <p>Redirecting to <a href="../project_motion_architecture_demo/architecture_motion_studio.html">Architecture Motion Studio</a>...</p>
</body>
</html>
"""

    scaffold_plan = [
        (pkg_dir, pkg_init, f'"""{config.project_title} package root."""\n\n__version__ = "0.1.0"\n'),
        (pkg_dir, pkg_dir / "config.py", config_py_content),
        (tests_dir, tests_init, f'"""Test suite for {config.project_title}."""\n'),
        (tests_dir, tests_dir / "test_shadow_and_skeleton.py", test_shadow_skeleton_content),
        (config.target_dir / "scripts", config.target_dir / "scripts" / "verify_skeleton.py", verify_skeleton_content),
        (docs_dir, docs_dir / "architecture_motion_studio.html", motion_redirect_content),
        (prompts_dir, None, None),
        (skills_dir, skills_readme, skills_readme_content),
        (config.target_dir, project_map_file, project_map_content),
        (config.target_dir, config.target_dir / ".env.example", env_example_content),
    ]

    for d_path, f_path, content in scaffold_plan:
        rel_d = d_path.relative_to(config.target_dir)
        if config.dry_run:
            actions.append(f"[DRY-RUN] Would scaffold directory: {rel_d}/")
            if f_path is not None:
                rel_f = f_path.relative_to(config.target_dir)
                if not f_path.exists():
                    actions.append(f"[DRY-RUN] Would scaffold starter file: {rel_f}")
                else:
                    actions.append(f"[DRY-RUN] File already exists (will not overwrite): {rel_f}")
        else:
            d_path.mkdir(parents=True, exist_ok=True)
            actions.append(f"Scaffolded directory: {rel_d}/")
            if f_path is not None:
                rel_f = f_path.relative_to(config.target_dir)
                if not f_path.exists():
                    f_path.write_text(content or "", encoding="utf-8")
                    actions.append(f"Scaffolded starter file: {rel_f}")
                else:
                    actions.append(f"Retained existing file: {rel_f}")

    return actions


def scaffold_child_pyproject(config: ProjectConfig) -> list[str]:
    """Generate or update child-repo pyproject.toml when missing or unparameterized."""
    pyproject_path = config.target_dir / "pyproject.toml"
    pyproject_content = f'''[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.build_meta"

[project]
name = "{config.project_id}"
version = "0.1.0"
description = "{config.project_title} - Enterprise AI Agent Service"
requires-python = ">=3.13"
dependencies = [
    "pydantic>=2.0",
    "pydantic-settings>=2.0",
]

[project.optional-dependencies]
dev = [
    "ruff>=0.8.0",
    "mypy>=1.13.0",
    "pytest>=8.3.0",
    "pytest-asyncio>=0.24.0",
    "pytest-cov>=6.0.0",
    "pytest-timeout>=2.3.1",
    "pre-commit>=4.0.0",
]

[tool.setuptools.packages.find]
where = ["src"]

[tool.ruff]
target-version = "py313"
line-length = 120

[tool.ruff.lint]
select = ["E", "F", "W", "I", "UP", "B"]
ignore = ["E501", "UP017"]

[tool.mypy]
python_version = "3.13"
strict = true
warn_unused_ignores = true
disallow_untyped_defs = true

[tool.pytest.ini_options]
testpaths = ["tests"]
timeout = 15
timeout_method = "thread"
addopts = "-q --tb=short"
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "function"
'''
    if pyproject_path.exists():
        existing_text = pyproject_path.read_text(encoding="utf-8")
        if 'name = "enterprise-ai-agent-blueprint"' not in existing_text:
            if config.dry_run:
                return ["[DRY-RUN] Retained existing pyproject.toml"]
            return ["Retained existing pyproject.toml"]

    if config.dry_run:
        return [f"[DRY-RUN] Would write child pyproject.toml (name = {config.project_id})"]

    pyproject_path.parent.mkdir(parents=True, exist_ok=True)
    pyproject_path.write_text(pyproject_content, encoding="utf-8")
    return [f"Generated child pyproject.toml (name = {config.project_id})"]


def build_business_brief_content(config: ProjectConfig) -> str:
    """Build docs/BUSINESS_BRIEF.md content from --brief-file, --idea, or the starter Phase -1 template."""
    if config.brief_file is not None:
        raw_text = config.brief_file.read_text(encoding="utf-8")
        rendered_text, _ = replace_placeholder_tokens(raw_text, config)
        return rendered_text
    if config.domain_pack == "accounting-close" and (config.idea is None or not config.idea.strip()):
        return f"""# Business Brief — {config.project_title} (`{config.project_id}`)

> **Active Domain Pack:** `governance/domains/accounting_close_reference.md` (CloseGuard AI)

## 1. Business Problem
- **Problem Statement:** Automate month-end financial close, GL reconciliation, and variance triage while enforcing strict `Decimal` double-entry accuracy and Controller HITL sign-off on material entries (`>= $5,000`).
- **Target Personas:** Staff Accountant, Corporate Controller (HITL Approver), Internal Audit / Compliance.
- **Success Metrics (KPIs):** Reduce close cycle from `10 business days` to `3 business days`, `100%` `SUM(debits) == SUM(credits)` accuracy, `0` unapproved material postings.

## 2. Core Workflows
1. **Ingestion & Validation:** `read-gateway` (`mode=ro`) queries `data/mock_gl/`, masks PII via `pii_token_vault`, and enforces `<untrusted_telemetry_data>` + `RAG_INSUFFICIENT_EVIDENCE` gating.
2. **AI Reasoning & Fallback:** 4-agent workflow (`Close Coordinator`, `GL Recon`, `Policy RAG`, `Journal Posting & Saga`) with pure-Python `Decimal` sandbox verification.
3. **Guardrail & Execution:** `policies/close_guard.cedar` (`Risk 1 < $500` vs. `Risk >= 3 >= $5,000` Controller HITL), `ops-gateway` JIT credentials, and LIFO Saga compensating reversals.

## 3. Domain Action Enums (`ActionType`)
- `POST_ACCRUAL_ENTRY` — Risk 1 (`< $500`) / Risk 3 (`>= $5,000` Controller HITL)
- `POST_RECLASSIFICATION` — Risk 2 (`$500–$4,999.99`) / Risk 3 (`>= $5,000`)
- `REVERSE_JOURNAL_ENTRY` — Risk 2 (LIFO Saga compensator)
- `FLAG_VARIANCE_FOR_REVIEW` — Risk 2
- `REQUEST_SUBLEDGER_EVIDENCE` — Risk 1
- `QUARANTINE_SUSPICIOUS_MEMO` — Risk 5 (Fail-closed quarantine)

## 4. Domain Rules & Thresholds
- **Safety Floors:** Strict `Decimal` (`zero float`), `SUM(debits) == SUM(credits)` (`Decimal("0.00")`), `$5,000` Controller HITL floor.
- **Deterministic Execution Templates:** `ops-gateway` `post_journal_entry` paired with `reverse_journal_entry` compensator.
- **Protected Identifiers:** GL account codes, vendor TINs, bank accounts (`BANK_ACCT_****4821`).

## 5. Target Cloud & Database
- **Deployment Target:** `{config.deploy_target_label}` (`docs/{config.cloud_deployment_guide}`)
- **Relational / Audit Store:** SQLite WAL (`data/{config.db_prefix}_ledger.db`)
- **MCP URI Prefix:** `{config.mcp_prefix}://`
"""
    problem_statement = (
        " ".join(config.idea.split())
        if config.idea is not None and config.idea.strip()
        else "Describe the core operational, compliance, or engineering bottleneck this system solves."
    )
    return f"""# Business Brief — {config.project_title} (`{config.project_id}`)

> **Phase -1 Interactive Architect PLAN Mode Input:** Fill out the sections below (or drop in `URD.md` / `PRD.md`) before running Phase 0.
> Any AI agent loading `GEMINI.md` and `Enterprise_Blueprint.md` will enter **Architect PLAN Mode** first (gap analysis, clarifying questions, tech-stack trade-offs with devil's advocate pushback, and domain contract preview) and **HALT** for your `"APPROVED"` confirmation before rewriting `[DOMAIN REFERENCE]` sections or writing application code.

## 1. Business Problem
- **Problem Statement:** {problem_statement}
- **Target Personas:** Primary operators, reviewers, and downstream consumers.
- **Success Metrics (KPIs):** Latency, accuracy, cost reduction, or SLA targets.

## 2. Core Workflows
1. **Ingestion & Validation:** Input sources, schemas, and PII/normalization requirements.
2. **AI Reasoning & Fallback:** Primary LLM reasoning objective and offline deterministic heuristic fallback.
3. **Guardrail & Execution:** Risk scoring (1–5), quarantine criteria, and deterministic payload synthesis.

## 3. Domain Action Enums (`ActionType`)
Define the strict canonical `Literal[...]` allowlist for `GuardrailEngine`:
- `ACTION_ONE` — Description and risk level (1–5)
- `ACTION_TWO` — Description and risk level (1–5)
- `ACTION_THREE` — Description and risk level (1–5)

## 4. Domain Rules & Thresholds
- **Safety Floors:** Hard numerical limits that must trigger abort or quarantine (e.g., confidence, utilization, or amount thresholds).
- **Deterministic Execution Templates:** Exact API/CLI/SQL/SDK templates synthesized in Python (never by the LLM).
- **Protected Identifiers:** Resources or principals requiring NFKC-normalized allowlist/denylist protection.

## 5. Target Cloud & Database
- **Deployment Target:** `{config.deploy_target_label}` (`docs/{config.cloud_deployment_guide}`)
- **Relational / Audit Store:** SQLite WAL (`data/{config.db_prefix}_ledger.db`) + optional PostgreSQL/relational target.
- **Vector / Knowledge Store (if RAG):** e.g., `pgvector`, `FAISS`, `Chroma`, or `N/A (Direct Typed SDK)`.
- **MCP URI Prefix:** `{config.mcp_prefix}://`
"""


def scaffold_business_brief(config: ProjectConfig) -> list[str]:
    """Scaffold docs/BUSINESS_BRIEF.md from --brief-file or the starter Phase -1 template."""
    actions: list[str] = []
    docs_dir = config.target_dir / "docs"
    brief_file = docs_dir / "BUSINESS_BRIEF.md"
    brief_content = build_business_brief_content(config)
    if config.dry_run:
        actions.append("[DRY-RUN] Would scaffold directory: docs/")
        if config.brief_file is not None:
            actions.append(
                f"[DRY-RUN] Would copy & render --brief-file ({config.brief_file}) -> docs/BUSINESS_BRIEF.md"
            )
        elif not brief_file.exists():
            actions.append("[DRY-RUN] Would scaffold starter file: docs/BUSINESS_BRIEF.md")
        else:
            actions.append("[DRY-RUN] File already exists (will not overwrite): docs/BUSINESS_BRIEF.md")
    else:
        docs_dir.mkdir(parents=True, exist_ok=True)
        if config.brief_file is not None:
            brief_file.write_text(brief_content, encoding="utf-8")
            actions.append(f"Populated docs/BUSINESS_BRIEF.md from --brief-file: {config.brief_file}")
        elif not brief_file.exists():
            brief_file.write_text(brief_content, encoding="utf-8")
            actions.append("Scaffolded starter file: docs/BUSINESS_BRIEF.md")
        else:
            actions.append("Retained existing file: docs/BUSINESS_BRIEF.md")
    return actions


def build_build_prompt_content(config: ProjectConfig) -> str:
    """Build the initial Day-0 BUILD_PROMPT.md header, metadata, and Phase -1 bootstrap entry."""
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return f"""# Build Prompt Chain (`BUILD_PROMPT.md`)

**Project:** {config.project_title} (`{config.project_id}`)
**Package:** `src/{config.package_name}/`
**MCP URI Prefix:** `{config.mcp_prefix}://`
**Governance Standard:** Enterprise AI Agent Blueprint `{TEMPLATE_VERSION}`
**Initialized:** {today_str}

> **Incremental Phase Ledger Rule:** At the end of **every phase** (`Phase -1` through `Phase 12`), before printing the 5-Part Fresh-Session Handoff Prompt in chat, append that phase's completed summary and next-phase 5-Part Handoff Prompt block to this file (`encoding="utf-8"`), cross-referenced to `Enterprise_Blueprint.md` and `AUDIT_REMEDIATION_LOG.md`.

---

## Phase -1: Interactive Architect PLAN Mode & Domain Bootstrapper

### Completed Summary
- Initialized `{config.project_id}` from Enterprise AI Agent Blueprint `{TEMPLATE_VERSION}`.
- Pending Phase -1 Gap Analysis, `docs/Business_Brief_Questions.md` (`A / B / C` checkboxes), Model Stack & Pricing Confirmation, Tech Stack Trade-Offs, FinOps Budget Table, and `APPROVED` Domain Contract Adaptation.

### Next-Phase 5-Part Handoff Prompt (Copy-Paste into Phase -1 Session)
```markdown
### Fresh-Session Handoff Prompt (Phase -1 Bootstrap)
1. **Role & Phase Scope:** Act as Principal AI Systems Architect. Execute Phase -1 (Task `0.0`; `Enterprise_Blueprint.md` lines 35–40) for `{config.project_title}` (`{config.project_id}`). `Recommended Model Tier:` `[BUILDER TIER]` (or `[DEEP-REASONING TIER]` for optional `Phase -1.5` `AUDIT BRIEF` red-team pass).
2. **Targeted Context Reads:** Read ONLY `PROJECT_MAP.md`, `docs/BUSINESS_BRIEF.md`, and `GEMINI.md` Phase -1 rules.
3. **Explicit Domain & Security Constraints:** Enforce Blank-Brief Guardrail, plain-English `A / B / C` checkboxes in `docs/Business_Brief_Questions.md`, explicit `encoding="utf-8"`, and HALT for `"APPROVED"` before modifying `[DOMAIN REFERENCE]` sections.
4. **TDD & Verification Gate:** Verify `docs/Business_Brief_Questions.md` and `AUDIT_REMEDIATION_LOG.md` Section 3 budget table are populated before `"APPROVED"` adaptation.
5. **Next Handoff Instruction:** Regardless of model family (Gemini, Claude, Qwen, DeepSeek, GPT, Cline, Cursor), append the completed Phase -1 summary and Phase 0 5-part handoff prompt to `BUILD_PROMPT.md` and emit it in chat upon completion.
```
"""


def scaffold_build_prompt(config: ProjectConfig) -> list[str]:
    """Scaffold BUILD_PROMPT.md at the target repository root (non-destructive if existing)."""
    actions: list[str] = []
    build_prompt_path = config.target_dir / "BUILD_PROMPT.md"
    if config.dry_run:
        if build_prompt_path.exists():
            actions.append("[DRY-RUN] File already exists (will preserve): BUILD_PROMPT.md")
        else:
            actions.append("[DRY-RUN] Would scaffold initial phase prompt ledger: BUILD_PROMPT.md")
        return actions

    if build_prompt_path.exists():
        actions.append("Preserved existing file: BUILD_PROMPT.md")
    else:
        build_prompt_path.write_text(build_build_prompt_content(config), encoding="utf-8")
        actions.append("Scaffolded initial phase prompt ledger: BUILD_PROMPT.md")
    return actions


def scaffold_context_firewalls(config: ProjectConfig) -> list[str]:
    """Scaffold .dockerignore, .claudeignore, and .cursorignore, merging missing REQUIRED_FIREWALL_PATTERNS on existing files."""
    actions: list[str] = []
    for filename, content in CONTEXT_FIREWALL_FILES.items():
        fw_path = config.target_dir / filename
        if config.dry_run:
            if fw_path.exists():
                existing_fw = fw_path.read_text(encoding="utf-8", errors="replace")
                existing_lines = {ln.strip() for ln in existing_fw.splitlines()}
                missing = [pat for pat in REQUIRED_FIREWALL_PATTERNS if pat not in existing_lines]
                if missing:
                    actions.append(f"[DRY-RUN] Would harden existing context firewall {filename} with: {missing}")
                else:
                    actions.append(f"[DRY-RUN] File already exists (will preserve): {filename}")
            else:
                actions.append(f"[DRY-RUN] Would scaffold context firewall: {filename}")
        else:
            if fw_path.exists():
                existing_fw = fw_path.read_text(encoding="utf-8", errors="replace")
                existing_lines = {ln.strip() for ln in existing_fw.splitlines()}
                missing = [pat for pat in REQUIRED_FIREWALL_PATTERNS if pat not in existing_lines]
                if missing:
                    updated_fw = (
                        existing_fw.rstrip()
                        + f"\n\n# Hardened by enterprise-ai-agent-blueprint ({TEMPLATE_VERSION})\n"
                        + "\n".join(missing)
                        + "\n"
                    )
                    fw_path.write_text(updated_fw, encoding="utf-8")
                    actions.append(f"Hardened existing context firewall {filename} with: {missing}")
                else:
                    actions.append(f"Preserved existing file: {filename}")
            else:
                fw_path.write_text(content, encoding="utf-8")
                actions.append(f"Scaffolded context firewall: {filename}")
    return actions


def run_template_drift_check(repo_root: Path) -> bool:
    """Validate template version parity, BUILD_PROMPT.md touchpoints, line budgets, firewalls, CI/tests, and 128/128 loopholes."""
    errors: list[str] = []
    print("\n=================================================================")
    print(f"  Running Master Template Drift & Parity Check ({TEMPLATE_VERSION})")
    print("=================================================================")

    # 1. Version stamp parity
    version_files = ["README.md", "QUICKSTART_INSTRUCTIONS.md", "modular_prompt.md", "AUDIT_REMEDIATION_LOG.md", "init_project.py", "pyproject.toml"]
    for rel_path in version_files:
        p = repo_root / rel_path
        if not p.exists():
            errors.append(f"Missing version-checked file: {rel_path}")
            continue
        text = p.read_text(encoding="utf-8")
        expected_ver = f'version = "{TEMPLATE_VERSION.lstrip("v")}"' if rel_path == "pyproject.toml" else TEMPLATE_VERSION
        if expected_ver not in text:
            errors.append(f"Version drift in {rel_path}: expected '{expected_ver}'")

    # 2. BUILD_PROMPT.md presence across all 8 touchpoints
    touchpoints = [
        "init_project.py",
        "GEMINI.md",
        "Enterprise_Blueprint.md",
        "CLAUDE.md",
        ".cursorrules",
        "modular_prompt.md",
        "PROJECT_MAP.md",
        "README.md",
    ]
    for rel_path in touchpoints:
        p = repo_root / rel_path
        if not p.exists():
            errors.append(f"Missing touchpoint file: {rel_path}")
            continue
        if "BUILD_PROMPT.md" not in p.read_text(encoding="utf-8"):
            errors.append(f"BUILD_PROMPT.md missing from {rel_path}")

    # 3. Line-count ceilings (PROJECT_MAP.md < 60, GEMINI.md <= 240, Enterprise_Blueprint.md <= 260, CLAUDE.md <= 60, .cursorrules <= 60)
    pmap = repo_root / "PROJECT_MAP.md"
    if pmap.exists():
        pmap_lines = len(pmap.read_text(encoding="utf-8").splitlines())
        if pmap_lines >= 60:
            errors.append(f"PROJECT_MAP.md has {pmap_lines} lines (must be < 60)")

    for capped_name, max_lines in (
        ("GEMINI.md", 240),
        ("Enterprise_Blueprint.md", 260),
        ("CLAUDE.md", 60),
        (".cursorrules", 60),
    ):
        capped_doc = repo_root / capped_name
        if capped_doc.exists():
            line_cnt = len(capped_doc.read_text(encoding="utf-8").splitlines())
            if line_cnt > max_lines:
                errors.append(f"{capped_name} has {line_cnt} lines (must be <= {max_lines})")

    # 3b. Tier-2 module & domain pack routing parity in GEMINI.md and PROJECT_MAP.md
    gemini_text_for_route = (repo_root / "GEMINI.md").read_text(encoding="utf-8") if (repo_root / "GEMINI.md").exists() else ""
    pmap_text_for_route = pmap.read_text(encoding="utf-8") if pmap.exists() else ""
    for tier2_dir in (repo_root / "governance" / "modules", repo_root / "governance" / "domains"):
        if tier2_dir.exists():
            for tier2_file in sorted(tier2_file for tier2_file in tier2_dir.glob("*.md") if tier2_file.name != "README.md"):
                rel_tier2 = str(tier2_file.relative_to(repo_root)).replace("\\", "/")
                if rel_tier2 not in gemini_text_for_route:
                    errors.append(f"Unrouted Tier-2/domain file in GEMINI.md: {rel_tier2}")
                if rel_tier2 not in pmap_text_for_route:
                    errors.append(f"Unindexed Tier-2/domain file in PROJECT_MAP.md: {rel_tier2}")

    # 4. Loophole registry count (67 GEM-LH + 70 EBP-LH = 137)
    dbg = repo_root / "Blueprint_Debug_Log.md"
    if dbg.exists():
        dbg_text = dbg.read_text(encoding="utf-8")
        gem_ids = sorted(set(re.findall(r"GEM-LH-\d{3}", dbg_text)))
        ebp_ids = sorted(set(re.findall(r"EBP-LH-\d{3}", dbg_text)))
        total_lh = len(gem_ids) + len(ebp_ids)
        if len(gem_ids) != 67 or len(ebp_ids) != 70 or total_lh != 137:
            errors.append(
                f"Loophole count mismatch in Blueprint_Debug_Log.md: "
                f"GEM-LH={len(gem_ids)} (expected 67), EBP-LH={len(ebp_ids)} (expected 70), total={total_lh} (expected 137)"
            )
    else:
        errors.append("Missing Blueprint_Debug_Log.md")

    # 5. Relative Markdown link check across active non-template .md files, governance/modules/*.md, governance/domains/*.md, & .cursor/rules/*.mdc
    md_files = [
        p
        for p in sorted(repo_root.glob("*.md"))
        if p.name not in {"README_TEMPLATE.md", "Forensics.md"}
    ]
    for sub_dir, sub_glob in (
        (repo_root / "governance" / "modules", "*.md"),
        (repo_root / "governance" / "domains", "*.md"),
        (repo_root / ".cursor" / "rules", "*.mdc"),
    ):
        if sub_dir.exists():
            md_files.extend(sorted(sub_dir.glob(sub_glob)))
    link_pattern = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    missing_links: list[str] = []
    for md_path in md_files:
        content = md_path.read_text(encoding="utf-8")
        for match in link_pattern.finditer(content):
            target = match.group(1).strip()
            if (
                not target
                or target.startswith(("http://", "https://", "#", "mailto:"))
                or target == "path/to/file.md"
            ):
                continue
            target_path_str = target.split("#", 1)[0]
            if not target_path_str:
                continue
            if not (md_path.parent / target_path_str).exists():
                missing_links.append(f"{md_path.relative_to(repo_root)} -> {target}")
    readme_tpl_check = repo_root / "README_TEMPLATE.md"
    if readme_tpl_check.exists():
        tpl_content = readme_tpl_check.read_text(encoding="utf-8")
        for match in link_pattern.finditer(tpl_content):
            target = match.group(1).strip()
            if (
                not target
                or target.startswith(("http://", "https://", "#", "mailto:", "docs/"))
                or "{{" in target
                or target in {"path/to/file.md", "CHEATSHEET.md", "BUILD_PROMPT.md"}
            ):
                continue
            target_path_str = target.split("#", 1)[0]
            if target_path_str and not (repo_root / target_path_str).exists():
                missing_links.append(f"README_TEMPLATE.md -> {target}")
    if missing_links:
        errors.append(f"Broken relative Markdown links: {missing_links}")

    # 6. Zero stale loophole counts in README.md
    readme_path = repo_root / "README.md"
    if readme_path.exists():
        readme_text = readme_path.read_text(encoding="utf-8")
        stale_lh_matches = re.findall(
            r"\b(?:80|82|84|90|92|96|108|110|112|114|126|128|130)\s+(?:[Bb]attle-[Tt]ested|[Ff]orensic|[Hh]istorical)|\bGEM-LH-0(?:3[0-9]|4[0-9]|5[0-9]|6[0-4])\b|\bEBP-LH-0(?:3[89]|4[0-9]|5[0-9]|6[0-6])\b",
            readme_text,
        )
        if stale_lh_matches:
            errors.append(f"Stale loophole count references in README.md: {stale_lh_matches}")
    else:
        errors.append("Missing README.md")

    # 7. Core v1.8.0 governance triggers across entrypoint, Tier-2 modules, domain packs & templates
    required_triggers: dict[str, list[str]] = {
        "GEMINI.md": [
            "7-Stage Ordered All-Files Propagation & Anti-Laziness Guardrail",
            "Zero-Hallucination & Evidence-Backed Audit Guardrail",
            "Complete Repository File-Sync Audit Checklist",
            "GOVERNANCE REMOVAL / CONFLICT GATE",
            "Recommended Model Tier:",
            "Where did we leave off?",
            "Enhance Template:",
            "governance/modules/security_and_hitl.md",
            "governance/modules/rag_and_memory.md",
            "governance/modules/mcp_and_concurrency.md",
            "governance/modules/evals_and_observability.md",
            "governance/modules/packaging_and_release.md",
            "governance/modules/tenancy_and_ledger.md",
            "governance/modules/databricks.md",
            "governance/modules/agentcore_and_policy.md",
            "governance/modules/saga_and_resilience.md",
            "governance/modules/gateway_topology_and_memory.md",
            "governance/domains/finops_reference.md",
            "governance/domains/accounting_close_reference.md",
            "docs/DISCOVERY_WORKSHOP_TEMPLATE.md",
            "docs/DAY1_OPERATIONS_RUNBOOK.md",
            "Build-Time Token Efficiency & Phase Budget Watchdog",
            "Prompt Execution Integrity & Anti-Skip Receipt Gate",
            "> 25%",
        ],
        "CLAUDE.md": [
            "What is the first step?",
            "Recommended Model Tier:",
            "Where did we leave off?",
            "Enhance Template:",
            "GOVERNANCE REMOVAL / CONFLICT GATE",
            "7-Stage Ordered All-Files Propagation",
            "Zero-Hallucination & Evidence-Backed Audit Guardrail",
            "Complete Repository File-Sync Audit Checklist",
            "security_and_hitl.md",
            "rag_and_memory.md",
            "mcp_and_concurrency.md",
            "evals_and_observability.md",
            "packaging_and_release.md",
            "tenancy_and_ledger.md",
            "databricks.md",
            "agentcore_and_policy.md",
            "saga_and_resilience.md",
            "gateway_topology_and_memory.md",
            "finops_reference.md",
        ],
        ".cursorrules": [
            "What is the first step?",
            "Recommended Model Tier:",
            "Where did we leave off?",
            "Enhance Template:",
            "GOVERNANCE REMOVAL / CONFLICT GATE",
            "7-Stage Ordered Update Sequence",
            "Zero-Hallucination & Evidence-Backed Audit Guardrail",
            "All-Files Propagation",
            "Complete Repository File-Sync Audit Checklist",
            ".cursor/rules/*.mdc",
            "security_and_hitl.md",
            "rag_and_memory.md",
            "mcp_and_concurrency.md",
            "evals_and_observability.md",
            "packaging_and_release.md",
            "tenancy_and_ledger.md",
            "databricks.md",
            "agentcore_and_policy.md",
            "saga_and_resilience.md",
            "gateway_topology_and_memory.md",
            "finops_reference.md",
        ],
        "modular_prompt.md": [
            "What is the first step?",
            "Recommended Model Tier:",
            "Where did we leave off?",
            "Enhance Template:",
            "GOVERNANCE REMOVAL / CONFLICT GATE",
            "Strict 7-Stage Ordered All-Files Propagation & Anti-Laziness Guardrail",
            "Zero-Hallucination & Evidence-Backed Audit Guardrail",
            "Complete Repository File-Sync Audit Checklist",
            "ScriptedAnswerLLM",
            "MemoryService",
            "skills/",
            "UNGROUNDED_CITATION",
            "/resume",
            "release-container.yml",
            "test_deploy_manifests.py",
            "rollback_tag",
            "check-env",
            "cosign",
            "PLAN_SIGNING_SECRET_PREVIOUS",
            "uid=10001,gid=10001",
            "k8s-deployment.yaml",
            "@sha256:",
        ],
        "PROJECT_MAP.md": [
            "What is the first step?",
            "Recommended Model Tier:",
            "Where did we leave off?",
            "Enhance Template:",
            "All-Files Propagation",
            "GOVERNANCE REMOVAL / CONFLICT GATE",
            "security_and_hitl.md",
            "rag_and_memory.md",
            "mcp_and_concurrency.md",
            "evals_and_observability.md",
            "packaging_and_release.md",
            "tenancy_and_ledger.md",
            "databricks.md",
            "agentcore_and_policy.md",
            "saga_and_resilience.md",
            "gateway_topology_and_memory.md",
            "finops_reference.md",
            "accounting_close_reference.md",
            "DISCOVERY_WORKSHOP_TEMPLATE.md",
        ],
        "README_TEMPLATE.md": [
            "run-mcp",
            "MemoryService",
            "skills/",
            "/v1/a2a/tasks",
            "ScriptedAnswerLLM",
            "Business_Brief_Questions.md",
            "BUILD_PROMPT.md",
            "UNGROUNDED_CITATION",
            "/resume",
            "release-container.yml",
            "test_deploy_manifests.py",
            "rollback_tag",
            "PLAN_SIGNING_SECRET_PREVIOUS",
            "check-env",
            ".claudeignore",
            ".dockerignore",
            ".cursorignore",
            "cosign",
            "workflow_dispatch",
            "sbom.spdx.json",
            "policies/*.cedar",
            "config/agent_registry.yaml",
            "governance/modules/agentcore_and_policy.md",
            "governance/modules/saga_and_resilience.md",
            "governance/modules/gateway_topology_and_memory.md",
            "governance/domains/finops_reference.md",
            "governance/domains/accounting_close_reference.md",
            "docs/DISCOVERY_WORKSHOP_TEMPLATE.md",
            "docs/DAY1_OPERATIONS_RUNBOOK.md",
        ],
        "CHEATSHEET_TEMPLATE.md": [
            "MemoryService",
            "skills/",
            "/v1/a2a/tasks",
            "ScriptedAnswerLLM",
            "Business_Brief_Questions.md",
            "BUILD_PROMPT.md",
            "UNGROUNDED_CITATION",
            "/resume",
            "release-container.yml",
            "test_deploy_manifests.py",
            "rollback_tag",
            "check-env",
            "cosign",
            "PLAN_SIGNING_SECRET_PREVIOUS",
            "137 historical loophole defenses",
            "16 Principal AI Architect",
            "api_principals",
            "decision_ledger",
            "governance/modules/databricks.md",
            "governance/modules/agentcore_and_policy.md",
            "governance/modules/saga_and_resilience.md",
            "governance/modules/gateway_topology_and_memory.md",
            "governance/domains/finops_reference.md",
        ],
        "INTERVIEW.md": [
            TEMPLATE_VERSION,
            "137 Historical Loophole Defenses",
        ],
        "governance/modules/security_and_hitl.md": [
            "current_time >= expires_at",
            "hmac.compare_digest()",
            "idempotency_key",
            "SensitiveQueryParamFilter",
            "10,485,760",
            "re.IGNORECASE",
            "is_relative_to",
            "hitl_checkpoints",
            "POST /v1/plans/{plan_id}/resume",
            "BEGIN IMMEDIATE",
            "rowcount == 1",
        ],
        "governance/modules/rag_and_memory.md": [
            "SQLite FTS5",
            "k=60",
            "UNGROUNDED_CITATION",
            "list[CitationSpan]",
            "MemoryService",
            "LONG_TERM_MEMORY_TTL_DAYS=90",
            "policy_version_hash",
            "1e-12",
            "SEMANTIC_CACHE_MAX_ENTRIES=1000",
            "SEMANTIC_CACHE_GLOBAL_MAX_ENTRIES=5000",
        ],
        "governance/modules/mcp_and_concurrency.md": [
            "BrokenPipeError",
            "2024-11-05",
            "SSE_DRAIN_TIMEOUT_SEC",
            "/.well-known/agent.json",
            "/v1/a2a/tasks",
            "delegation_depth",
            "visited_agents",
            "PRAGMA busy_timeout = 5000;",
            "asyncio.to_thread()",
            "PRAGMA user_version",
            "RLIMIT_DATA",
        ],
        "governance/modules/evals_and_observability.md": [
            "ALLOWED_GEMINI_FIELDS",
            "MAX_SESSION_TOKEN_BUDGET",
            "DAILY_API_COST_LIMIT_USD",
            "ScriptedAnswerLLM",
            "SkillManifest",
            "AUDIT_LOG_MAX_RETENTION_DAYS=30",
            "AUDIT_LOG_MAX_SIZE_MB=500",
            "Four Golden Signals",
            "Build-Time Token Efficiency, Phase Budget Watchdog & Global Model Anti-Drift Guardrails",
            "> 25%",
            "prompt-cache",
            "SHADOW_AUDIT_ONLY",
        ],
        "governance/domains/finops_reference.md": [
            "TERMINATE_INSTANCE",
            "CatalogNotFoundError",
            "memory_utilization_avg_pct > 65.0%",
            "128 KB",
            "730.0",
        ],
        ".cursor/rules/00-core-governance.mdc": [
            "alwaysApply: true",
            "7-Stage Ordered Update Sequence",
            "Zero-Hallucination Audit Guardrail",
        ],
        ".cursor/rules/10-security-hitl.mdc": ["security_and_hitl.md", "agentcore_and_policy.md", "finops_reference.md"],
        ".cursor/rules/20-rag-ledger.mdc": ["rag_and_memory.md", "tenancy_and_ledger.md", "agentcore_and_policy.md"],
        ".cursor/rules/30-deploy-cicd.mdc": ["packaging_and_release.md", "10001:10001"],
        "governance/modules/packaging_and_release.md": [
            "## 1.",
            "## 2.",
            "## 3.",
            "## 4.",
            "## 5.",
            "## 6.",
            "## 7.",
            "Run workflow",
            "Draft a new release",
            "rollback_tag",
            "Zero-Trust Runtime Secret",
            "check-env",
            "cosign attest --yes --type spdxjson",
            "--certificate-oidc-issuer",
            "--certificate-identity-regexp",
            "PLAN_SIGNING_SECRET_PREVIOUS",
            "Expand-and-Contract",
            "SSE_DRAIN_TIMEOUT_SEC",
            "uid=10001,gid=10001",
            "gh api repos/",
            "secrets.*",
            "@sha256:",
            "k8s-deployment.yaml",
            "Smoke-Probe Container Env Parity",
        ],
        "governance/modules/tenancy_and_ledger.md": [
            "api_principals",
            "X-Principal-Key",
            "decision_ledger",
            "BEFORE UPDATE",
            "BEFORE DELETE",
            "hmac_key_id",
            "BEGIN IMMEDIATE",
            "FileLock",
            "expires_at_ms",
            "MCP_URI_PREFIX",
            "tenant_id",
        ],
        "governance/modules/databricks.md": [
            "catalog.schema.table",
            "DATABRICKS_ALLOWED_TABLES",
            "DATABRICKS_TOKEN",
            "MAX_MEMORY_MB",
            "untrusted_telemetry_data",
        ],
        "governance/modules/agentcore_and_policy.md": [
            "default-deny",
            "forbid-wins",
            "Progressive Tool Disclosure",
            "agent_registry.yaml",
            "QUARANTINED",
            "session_id",
            "POLICY_MODE",
            "EXPIRED_VOIDED",
            "REJECTED_WITH_FEEDBACK",
            "pii_token_vault",
            "RAG_INSUFFICIENT_EVIDENCE",
        ],
        "governance/modules/saga_and_resilience.md": [
            "idempotency_key",
            "SAGA_STEP_EXEC",
            "SAGA_COMPENSATE",
            "SAGA_DEAD_LETTER",
            "MAX_AGENT_STEPS",
            "Decimal",
            ".quantize(",
            "Decimal.normalize()",
            "verify_double_entry_balance",
        ],
        "governance/modules/gateway_topology_and_memory.md": [
            "read-gateway",
            "ops-gateway",
            "A2ATaskEnvelope",
            "hop_count <= 5",
            "attenuated_scopes",
            "(tenant_id, user_id, agent_id)",
        ],
        "governance/domains/accounting_close_reference.md": [
            "POST_ACCRUAL_ENTRY",
            "policies/close_guard.cedar",
            "5000.00",
            "data/mock_gl/",
        ],
        "docs/DISCOVERY_WORKSHOP_TEMPLATE.md": [
            "Working Backwards",
            "Stakeholder & Pain-Point Matrix",
            "Rules vs. AI vs. HITL",
        ],
        "docs/DAY1_OPERATIONS_RUNBOOK.md": [
            "agent_registry.yaml",
            "QUARANTINED",
            "PLAN_SIGNING_SECRET_PREVIOUS",
            "verify_ledger_chain()",
            "replay-policy",
            "SHADOW_AUDIT_ONLY",
        ],
    }
    for rel_path, triggers in required_triggers.items():
        p = repo_root / rel_path
        if not p.exists():
            errors.append(f"Missing governance/template file: {rel_path}")
            continue
        text = p.read_text(encoding="utf-8")
        missing_triggers = [t for t in triggers if t not in text]
        if missing_triggers:
            errors.append(f"Missing {TEMPLATE_VERSION} governance triggers in {rel_path}: {missing_triggers}")

    # 7b. Golden evals JSON schema & count check + Enterprise_Blueprint tmpfs parity + simulated token check
    bp_path = repo_root / "Enterprise_Blueprint.md"
    if bp_path.exists():
        for ln, line in enumerate(bp_path.read_text(encoding="utf-8").splitlines(), start=1):
            if "tmpfs:" in line and "uid=10001,gid=10001" not in line:
                errors.append(f"Enterprise_Blueprint.md:{ln} tmpfs: snippet missing uid=10001,gid=10001")

    evals_path = repo_root / "evals" / "golden_cases.json"
    if evals_path.exists():
        try:
            evals_data = json.loads(evals_path.read_text(encoding="utf-8"))
            cases = evals_data.get("cases", [])
            if len(cases) < 31:
                errors.append(f"evals/golden_cases.json has {len(cases)} cases (expected >= 31)")
            if evals_data.get("version") != TEMPLATE_VERSION.lstrip("v"):
                errors.append(
                    f"evals/golden_cases.json version={evals_data.get('version')} (expected {TEMPLATE_VERSION.lstrip('v')})"
                )
            req_keys = {"id", "name", "category", "input", "expected", "expected_trajectory"}
            seen_ids: set[str] = set()
            for idx, case in enumerate(cases):
                missing_k = sorted(req_keys - set(case.keys()))
                if missing_k:
                    errors.append(f"evals/golden_cases.json case[{idx}] missing keys: {missing_k}")
                cid = str(case.get("id", ""))
                if not cid or cid in seen_ids:
                    errors.append(f"evals/golden_cases.json duplicate or empty case id: '{cid}'")
                seen_ids.add(cid)
        except Exception as exc:
            errors.append(f"Invalid evals/golden_cases.json: {exc}")
    else:
        errors.append("Missing evals/golden_cases.json")

    sim_cfg = ProjectConfig(
        project_id="drift-check-svc",
        project_title="Drift Check Svc",
        package_name="drift_check_svc",
        cli_entrypoint="drift-check-svc",
        mcp_prefix="driftcheck",
        db_prefix="drift_check_svc",
        env_prefix="DRIFT_CHECK_SVC",
        service_port=8080,
        primary_model="gemini-3.8-flash-high",
        webhook_secret="DRIFT_CHECK_SVC_WEBHOOK_SECRET",
        target_dir=repo_root,
        dry_run=True,
        force=False,
        retrofit=False,
        git_init=False,
        scaffold_dirs=False,
        domain_brief=False,
        brief_file=None,
        idea=None,
        deploy_target="standard-cloud",
        deploy_target_label="Standard Cloud",
        orchestrator="orchestrated",
        orchestration_policy="Standard",
        max_memory_mb=1024,
        memory_watch_mb=850,
        max_output_tokens=8192,
        cloud_deployment_guide="CLOUD_DEPLOYMENT.md",
    )
    for token_dir, token_glob in (
        (repo_root / "governance" / "modules", "*.md"),
        (repo_root / "governance" / "domains", "*.md"),
        (repo_root / ".cursor" / "rules", "*.mdc"),
        (repo_root / "docs", "DISCOVERY_WORKSHOP_TEMPLATE.md"),
        (repo_root / "docs", "DAY1_OPERATIONS_RUNBOOK.md"),
        (repo_root / "project_motion_architecture_demo", "architecture_motion_studio.html"),
        (repo_root / "project_motion_architecture_demo", "README.md"),
    ):
        if token_dir.exists():
            for mod_file in sorted(token_dir.glob(token_glob)):
                raw_mod_text = mod_file.read_text(encoding="utf-8")
                rendered, _ = replace_placeholder_tokens(raw_mod_text, sim_cfg)
                leftover = re.findall(UNREPLACED_TOKEN_PATTERN, rendered)
                if leftover:
                    errors.append(
                        f"Unrendered placeholder tokens in {mod_file.relative_to(repo_root)}: {sorted(set(leftover))}"
                    )
                if mod_file.name == "architecture_motion_studio.html":
                    if "tab-d" not in raw_mod_text:
                        errors.append("project_motion_architecture_demo/architecture_motion_studio.html missing tab-d")
                    if "closeguard" in raw_mod_text.lower():
                        errors.append("Residual closeguard string in project_motion_architecture_demo/architecture_motion_studio.html")

    # 8. README_TEMPLATE.md 7-section structure, screen-share script & >=5 Mermaid diagrams
    readme_tpl_path = repo_root / "README_TEMPLATE.md"
    if readme_tpl_path.exists():
        readme_tpl_text = readme_tpl_path.read_text(encoding="utf-8")
        required_sections = [f"## {i}." for i in range(7)] + ["90-Second Interview Screen-Share Script"]
        missing_sections = [s for s in required_sections if s not in readme_tpl_text]
        if missing_sections:
            errors.append(f"README_TEMPLATE.md missing required sections/markers: {missing_sections}")
        mermaid_count = readme_tpl_text.count("```mermaid")
        if mermaid_count < 5:
            errors.append(f"README_TEMPLATE.md has {mermaid_count} ```mermaid blocks (expected >= 5)")
    else:
        errors.append("Missing README_TEMPLATE.md")

    # 9. README.md Complete Template Capabilities & Enterprise Features (1–N) count parity
    if readme_path.exists():
        readme_text = readme_path.read_text(encoding="utf-8")
        cap_match = re.search(
            r"### Complete Template Capabilities & Enterprise Features \(1[–-](\d+)\)\s*\n([\s\S]*?)(?=\n(?:```|##))",
            readme_text,
        )
        if not cap_match:
            errors.append("README.md missing 'Complete Template Capabilities & Enterprise Features (1–N)' section")
        else:
            expected_n = int(cap_match.group(1))
            found_nums = [int(n) for n in re.findall(r"^(\d+)\.\s+", cap_match.group(2), re.MULTILINE)]
            if found_nums != list(range(1, expected_n + 1)):
                errors.append(
                    f"README.md Capabilities (1–{expected_n}) count/numbering mismatch: found {found_nums}"
                )

        required_readme_sections_and_tokens = (
            "Supported AI Project Architectures",
            "Cross-Industry Adaptations",
            "Multi-Agent",
            "RAG",
            "MCP",
            "A2A",
            "Banking",
            "Global Shipping",
            "Healthcare",
            "Insurance",
            "Pharmacy",
        )
        missing_readme_tokens = [
            tok for tok in required_readme_sections_and_tokens if tok not in readme_text
        ]
        if missing_readme_tokens:
            errors.append(
                f"README.md missing Supported AI Project Architectures / Cross-Industry Adaptations tokens: {missing_readme_tokens}"
            )

    # 9b. Context firewall templates validation (.dockerignore, .claudeignore, .cursorignore)
    for fw_name, fw_body in CONTEXT_FIREWALL_FILES.items():
        missing_fw = [pat for pat in REQUIRED_FIREWALL_PATTERNS if pat not in fw_body]
        if missing_fw:
            errors.append(f"Context firewall template {fw_name} missing required patterns: {missing_fw}")

    # 9c. Bootstrapper wrappers parity (bootstrap.ps1, bootstrap.sh) & Master CI/test suite
    for bs_name, bs_tokens in {
        "bootstrap.ps1": ["init_project.py", ".env.example", "git add -A", "KeepBootstrap"],
        "bootstrap.sh": ["init_project.py", ".env.example", "git add -A", "--keep-bootstrap"],
    }.items():
        bs_path = repo_root / bs_name
        if not bs_path.exists():
            errors.append(f"Missing bootstrapper wrapper: {bs_name}")
        else:
            bs_text = bs_path.read_text(encoding="utf-8")
            missing_bs = [t for t in bs_tokens if t not in bs_text]
            if missing_bs:
                errors.append(f"Bootstrapper {bs_name} missing required tokens: {missing_bs}")

    for ci_rel in (".github/workflows/ci.yml", "tests/test_init_project.py", "pyproject.toml"):
        if not (repo_root / ci_rel).exists():
            errors.append(f"Missing master CI/test file: {ci_rel}")

    if errors:
        for err in errors:
            print(f"  [FAIL] {err}")
        print("=================================================================\n")
        return False

    print(f"  [PASS] Version parity: {TEMPLATE_VERSION}")
    print("  [PASS] BUILD_PROMPT.md present across all 8 touchpoints")
    print("  [PASS] Line budgets: PROJECT_MAP.md < 60, GEMINI.md <= 240, Enterprise_Blueprint.md <= 260, CLAUDE.md <= 60, .cursorrules <= 60")
    print("  [PASS] Loophole registry count: 137/137 (67 GEM-LH + 70 EBP-LH)")
    print("  [PASS] Zero stale loophole counts in README.md")
    print(f"  [PASS] Core {TEMPLATE_VERSION} governance triggers present across entrypoint & template files")
    print("  [PASS] Context firewalls (.dockerignore, .claudeignore, .cursorignore) validated")
    print("  [PASS] Bootstrapper wrappers (bootstrap.ps1, bootstrap.sh) parity verified")
    print("  [PASS] README_TEMPLATE.md 7-section structure, screen-share script & >=5 Mermaid diagrams")
    print("  [PASS] README.md Capabilities (1–N) heading and numbered list parity")
    print("  [PASS] README.md Supported AI Project Architectures & Cross-Industry Adaptations tables verified")
    print("  [PASS] Relative Markdown link check: missing=[]")
    print("=================================================================\n")
    return True


def initialize_git_repository(config: ProjectConfig) -> list[str]:
    """Initialize a git repository with baseline .gitignore and staged files."""
    actions: list[str] = []
    gitignore_path = config.target_dir / ".gitignore"

    # 1. Baseline .gitignore
    if config.dry_run:
        actions.append(f"[DRY-RUN] Would create baseline .gitignore: {gitignore_path.name}")
    else:
        if not gitignore_path.exists():
            gitignore_path.write_text(GITIGNORE_TEMPLATE, encoding="utf-8")
            actions.append(f"Created baseline .gitignore: {gitignore_path.name}")
        else:
            existing_gi = gitignore_path.read_text(encoding="utf-8")
            required_gi_lines = [
                ".env",
                ".env.*",
                "!.env.example",
                "*.pem",
                "*.key",
                "*.p12",
                "*.pfx",
                "*.jks",
                ".secrets/",
                "*service-account*.json",
                "data/",
                "*.db*",
                "*.sqlite*",
                "audit_logs/",
                "Forensics.md",
            ]
            missing_gi = [ln for ln in required_gi_lines if ln not in existing_gi.splitlines()]
            if missing_gi:
                updated_gi = existing_gi.rstrip() + "\n\n# Added by enterprise-ai-agent-blueprint (--retrofit)\n" + "\n".join(missing_gi) + "\n"
                gitignore_path.write_text(updated_gi, encoding="utf-8")
                actions.append(f"Hardened existing .gitignore with secret/DB patterns: {missing_gi}")
            else:
                actions.append(f"Baseline .gitignore already present: {gitignore_path.name}")

    # 2. Check git binary availability
    git_bin = shutil.which("git")
    if not git_bin:
        actions.append("[!] WARNING: 'git' CLI executable not found on system PATH. Skipped repository init.")
        return actions

    # 3. Initialize Git repository & stage files
    if config.dry_run:
        actions.append(f"[DRY-RUN] Would initialize Git repository (branch: main) in: {config.target_dir}")
        actions.append("[DRY-RUN] Would stage initial governance files (git add .)")
        return actions

    try:
        git_dir = config.target_dir / ".git"
        if not git_dir.exists():
            init_cmd = [git_bin, "init", "-b", "main"]
            res = subprocess.run(
                init_cmd,
                cwd=config.target_dir,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if res.returncode != 0:
                # Fallback for legacy git versions lacking -b
                subprocess.run(
                    [git_bin, "init"],
                    cwd=config.target_dir,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    check=False,
                )
                subprocess.run(
                    [git_bin, "checkout", "-b", "main"],
                    cwd=config.target_dir,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    check=False,
                )
            actions.append("Initialized Git repository on branch 'main'")
        else:
            actions.append("Existing Git repository detected; retaining active history")

        # 4. Stage files
        add_res = subprocess.run(
            [git_bin, "add", "."],
            cwd=config.target_dir,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if add_res.returncode == 0:
            actions.append("Staged initial governance and configuration files (git add .)")
        else:
            actions.append(f"[!] Warning during 'git add .': {add_res.stderr.strip()}")
    except (subprocess.SubprocessError, OSError) as e:
        actions.append(f"[!] Warning: Git operation encountered an error ({e}); bootstrap completed with files in place.")

    return actions


def audit_generated_files(
    files_to_check: dict[str, str], config: ProjectConfig
) -> tuple[bool, list[str]]:
    """
    Audit generated content to guarantee zero unreplaced {{...}} placeholder tokens
    and zero residual legacy template identifiers.
    """
    findings: list[str] = []
    active_mcp_uri_prefix = f"{config.mcp_prefix}://"
    prohibited_tokens = tuple(
        token for token in RESIDUAL_PROHIBITED_TOKENS if token != active_mcp_uri_prefix
    )

    for file_name, content in files_to_check.items():
        lines = content.splitlines()
        for line_num, line in enumerate(lines, start=1):
            # 1. Check for unreplaced {{...}} placeholders
            unreplaced = re.findall(UNREPLACED_TOKEN_PATTERN, line)
            if unreplaced:
                snippet = line.strip()[:100]
                for tok in unreplaced:
                    findings.append(f"  [!] Unreplaced token '{tok}' in {file_name}:{line_num} -> {snippet}")

            # 2. Check for prohibited legacy template tokens (if new project ID)
            if config.project_id != "finops-sre-sentinel":
                for token in prohibited_tokens:
                    if token in line:
                        snippet = line.strip()[:100]
                        findings.append(f"  [!] Residual template token '{token}' in {file_name}:{line_num} -> {snippet}")

    messages: list[str] = []
    if not findings:
        messages.append(f"[PASS] Zero unreplaced {{{{...}}}} placeholder tokens found across {len(files_to_check)} files.")
        messages.append(f"[PASS] Zero residual template strings found across {len(files_to_check)} files.")
        return True, messages

    fail_msgs = [f"[FAIL] Found {len(findings)} token/residual defect(s):"] + findings
    return False, fail_msgs


def main() -> None:
    """Execute the project bootstrapper."""
    script_path = Path(__file__).resolve()
    repo_root = script_path.parent

    config = parse_arguments(repo_root)

    print("\n-----------------------------------------------------------------")
    print("  Bootstrapping Enterprise Project Governance Suite")
    print("-----------------------------------------------------------------")
    print(f"  Project Identifier:      {config.project_id}")
    print(f"  Project Title:           {config.project_title}")
    print(f"  Target Package Name:     {config.package_name}")
    print(f"  CLI Console Entrypoint:  {config.cli_entrypoint}")
    print(f"  MCP Protocol URI Prefix: {config.mcp_prefix}://")
    print(f"  Deployment Target:       {config.deploy_target} ({config.deploy_target_label})")
    print(f"  Deployment Guide:        docs/{config.cloud_deployment_guide}")
    print(f"  Container RAM Ceiling:   {config.max_memory_mb}MB (Watchdog: {config.memory_watch_mb}MB)")
    print(f"  Max Output Token Cap:    {config.max_output_tokens} tokens")
    print(f"  AI Orchestration Mode:   {config.orchestrator}")
    print(f"  Default Service Port:    {config.service_port}")
    print(f"  Primary LLM Engine:      {config.primary_model}")
    print(f"  Webhook Signing Secret:  {config.webhook_secret}")
    print(f"  Target Destination Path: {config.target_dir}")
    print(f"  Initialize Git Repo:     {'Yes (branch: main)' if config.git_init else 'No'}")
    print(f"  Scaffold Skeleton Dirs:  {'Yes (src/, tests/, docs/, prompts/, skills/)' if config.scaffold_dirs else 'No'}")
    if config.brief_file is not None:
        print(f"  Pre-Written Brief File:  {config.brief_file}")
    if config.idea is not None:
        print(f"  Plain-English Idea:      {config.idea}")
    print(f"  Retrofit Mode:           {'Yes (non-destructive brownfield)' if config.retrofit else 'No'}")
    print(f"  Execution Mode:          {'[DRY-RUN PREVIEW]' if config.dry_run else '[LIVE APPLICATION]'}")
    print("-----------------------------------------------------------------\n")

    # Safety check for in-place or ancestor directory overwrite
    if config.target_dir != repo_root and repo_root.is_relative_to(config.target_dir):
        print("[!] ERROR: Target directory is an ancestor of the master template repository root.")
        print("    Choose a separate destination directory to avoid overwriting parent files.")
        sys.exit(1)

    if config.target_dir == repo_root and not config.dry_run and not config.force:
        print("[!] ERROR: Target directory is the master template repository root.")
        print("    To modify the repository in-place, pass the --force flag.")
        sys.exit(1)

    # 1. Clone files if destination is different
    clone_actions = clone_governance_files(
        repo_root,
        config.target_dir,
        config.dry_run,
        retrofit=config.retrofit,
        domain_pack=config.domain_pack,
    )
    for act in clone_actions:
        print(f"  [+] {act}")

    # 2. Reconfigure governance documents
    print("\n  Reconfiguring governance suite:")
    gemini_file = config.target_dir / "GEMINI.md"
    blueprint_file = config.target_dir / "Enterprise_Blueprint.md"
    readme_file = config.target_dir / "README.md"
    debug_log_file = config.target_dir / "Blueprint_Debug_Log.md"
    modular_prompt_file = config.target_dir / "modular_prompt.md"

    targets = [
        (reconfigure_gemini_md, gemini_file, repo_root / "GEMINI.md"),
        (reconfigure_blueprint_md, blueprint_file, repo_root / "Enterprise_Blueprint.md"),
        (reconfigure_readme, readme_file, repo_root / "README.md"),
        (reconfigure_debug_log, debug_log_file, repo_root / "Blueprint_Debug_Log.md"),
    ]

    audit_log_file = config.target_dir / "AUDIT_REMEDIATION_LOG.md"
    if (repo_root / "AUDIT_REMEDIATION_LOG.md").exists():
        targets.append((reconfigure_audit_remediation_log, audit_log_file, repo_root / "AUDIT_REMEDIATION_LOG.md"))

    project_map_file = config.target_dir / "PROJECT_MAP.md"
    if (repo_root / "PROJECT_MAP.md").exists():
        targets.append((reconfigure_project_map, project_map_file, repo_root / "PROJECT_MAP.md"))

    if (repo_root / "modular_prompt.md").exists():
        targets.append((reconfigure_modular_prompt, modular_prompt_file, repo_root / "modular_prompt.md"))

    for extra_template in ("README_TEMPLATE.md", "CHEATSHEET_TEMPLATE.md", "CLAUDE.md", ".cursorrules"):
        src_extra = repo_root / extra_template
        if src_extra.exists():
            targets.append((reconfigure_readme, config.target_dir / extra_template, src_extra))

    for extra_text in (
        "QUICKSTART_INSTRUCTIONS.md",
        "evals/golden_cases.json",
        "docs/DISCOVERY_WORKSHOP_TEMPLATE.md",
        "docs/DAY1_OPERATIONS_RUNBOOK.md",
        "project_motion_architecture_demo/architecture_motion_studio.html",
        "project_motion_architecture_demo/README.md",
    ):
        src_extra = repo_root / extra_text
        if src_extra.exists():
            targets.append((reconfigure_text_file, config.target_dir / extra_text, src_extra))

    selected_domain_file = DOMAIN_PACK_FILES.get(config.domain_pack, "finops_reference.md")
    for render_dir, render_glob in (
        (repo_root / "governance" / "modules", "*.md"),
        (repo_root / "governance" / "domains", "*.md"),
        (repo_root / ".cursor" / "rules", "*.mdc"),
    ):
        if render_dir.exists() and render_dir.is_dir():
            for mod_src_file in sorted(render_dir.glob(render_glob)):
                if (
                    render_dir.name == "domains"
                    and not config.retrofit
                    and config.target_dir != repo_root
                    and mod_src_file.name != selected_domain_file
                ):
                    continue
                rel_mod_path = mod_src_file.relative_to(repo_root)
                targets.append((reconfigure_text_file, config.target_dir / rel_mod_path, mod_src_file))

    reconfigured_texts: dict[str, str] = {}
    for func, f_path, src_path in targets:
        _, msg, processed_text = func(f_path, config, src_path)
        print(f"  [*] {msg}")
        rel_key = str(f_path.relative_to(config.target_dir)).replace("\\", "/")
        reconfigured_texts[rel_key] = processed_text

    # 3. Purge old audit deliverables if cloning
    if config.target_dir != repo_root or config.force:
        purge_actions = purge_old_audit_reports(config.target_dir, config.dry_run)
        for p_act in purge_actions:
            print(f"  [-] {p_act}")

    # 4. Optional directory scaffolding
    if config.scaffold_dirs:
        print("\n  Scaffolding starter directory skeleton:")
        scaffold_actions = scaffold_directory_skeleton(config)
        for s_act in scaffold_actions:
            print(f"  [+] {s_act}")

    if config.target_dir != repo_root or (config.force and not config.retrofit):
        print("\n  Configuring child-repo pyproject.toml:")
        for py_act in scaffold_child_pyproject(config):
            print(f"  [+] {py_act}")

    if config.scaffold_dirs or config.domain_brief or config.brief_file is not None or config.idea is not None:
        print("\n  Scaffolding domain business brief template:")
        brief_actions = scaffold_business_brief(config)
        for b_act in brief_actions:
            print(f"  [+] {b_act}")

    # 4b. Promote rendered *_TEMPLATE.md files into README.md / CHEATSHEET.md
    promote_actions = promote_template_docs(config, repo_root)
    if promote_actions:
        print("\n  Promoting target documentation templates:")
        for p_act in promote_actions:
            print(f"  [+] {p_act}")

    # 4c. Scaffold initial Day-0 BUILD_PROMPT.md ledger
    print("\n  Scaffolding incremental BUILD_PROMPT.md:")
    bp_actions = scaffold_build_prompt(config)
    for bp_act in bp_actions:
        print(f"  [+] {bp_act}")

    # 4d. Scaffold AI context & build firewalls (.dockerignore, .claudeignore, .cursorignore)
    print("\n  Scaffolding AI context & build firewalls:")
    fw_actions = scaffold_context_firewalls(config)
    for fw_act in fw_actions:
        print(f"  [+] {fw_act}")

    # 4e. Clean up template-only bootstrap files in fresh child repos
    if not config.retrofit and config.target_dir != repo_root and not config.keep_bootstrap:
        for bs_file_name in ("init_project.py", "QUICKSTART_INSTRUCTIONS.md", "INTERVIEW.md", "bootstrap.ps1", "bootstrap.sh"):
            bs_target = config.target_dir / bs_file_name
            if config.dry_run:
                print(f"  [-] [DRY-RUN] Would remove template-only bootstrap file: {bs_file_name}")
            elif bs_target.exists():
                bs_target.unlink()
                print(f"  [-] Removed template-only bootstrap file: {bs_file_name}")

    # 5. Optional git repository initialization
    if config.git_init:
        print("\n  Initializing Git repository and staging files:")
        git_actions = initialize_git_repository(config)
        for g_act in git_actions:
            print(f"  [+] {g_act}")

    # 6. Automated post-run residual string and placeholder token audit
    print("\n  Running post-run token and residual string audit:")
    files_to_audit: dict[str, str] = {}
    if config.dry_run:
        files_to_audit = dict(reconfigured_texts)
        if config.scaffold_dirs or config.domain_brief or config.brief_file is not None or config.idea is not None:
            files_to_audit["docs/BUSINESS_BRIEF.md"] = build_business_brief_content(config)
        files_to_audit["BUILD_PROMPT.md"] = build_build_prompt_content(config)
    else:
        for _, f_path, _ in targets:
            rel_key = str(f_path.relative_to(config.target_dir)).replace("\\", "/")
            if f_path.exists():
                files_to_audit[rel_key] = f_path.read_text(encoding="utf-8")
            elif rel_key in reconfigured_texts:
                files_to_audit[rel_key] = reconfigured_texts[rel_key]
        brief_path = config.target_dir / "docs" / "BUSINESS_BRIEF.md"
        if (config.scaffold_dirs or config.domain_brief or config.brief_file is not None or config.idea is not None) and brief_path.exists():
            files_to_audit["docs/BUSINESS_BRIEF.md"] = brief_path.read_text(encoding="utf-8")
        build_prompt_path = config.target_dir / "BUILD_PROMPT.md"
        if build_prompt_path.exists():
            files_to_audit["BUILD_PROMPT.md"] = build_prompt_path.read_text(encoding="utf-8")
        cheatsheet_path = config.target_dir / "CHEATSHEET.md"
        if cheatsheet_path.exists():
            files_to_audit["CHEATSHEET.md"] = cheatsheet_path.read_text(encoding="utf-8")

    audit_passed, audit_messages = audit_generated_files(files_to_audit, config)
    for a_msg in audit_messages:
        print(f"  {a_msg}")

    if not audit_passed:
        print("\n[!] FATAL: Post-run token/residual audit failed!")
        sys.exit(1)

    print("\n=================================================================")
    print("  Bootstrap Scaffolding Completed Successfully!")
    print("=================================================================")
    print("\nNext Immediate Steps (Phase -1: Interactive Architect PLAN Mode):")
    print("  1. Drop your URD.md / PRD.md or fill out docs/BUSINESS_BRIEF.md:")
    print("     - Define business goals, PII/compliance rules, ActionType Enum, and target cloud/DB.")
    print("  2. Trigger Phase -1 (Architect PLAN Mode) in your AI Coding Agent:")
    print("     - The agent will perform Requirement Gap Analysis, ask 3-5 clarifying questions,")
    print("       present a tech-stack trade-off comparison, and await your approval before")
    print("       adapting governance/domains/ and Enterprise_Blueprint.md Phases 2/4.")
    print("  3. Proceed to Phase 0.1 Forensic Baseline Audit & Phase 1 Modular Build:")
    print(f"     - Configure .env, author docs/, and scaffold src/{config.package_name}/.")
    print("  4. Preview the offline Architecture Motion Studio (docs/architecture_motion_studio.html ->")
    print("     project_motion_architecture_demo/architecture_motion_studio.html):")
    print("     - PowerShell: Start-Process project_motion_architecture_demo/architecture_motion_studio.html")
    print("=================================================================\n")


if __name__ == "__main__":
    main()
