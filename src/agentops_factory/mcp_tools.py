"""FastMCP-compatible 12-tool Enterprise Software Factory hub."""

from __future__ import annotations

import difflib
from typing import Any

from agentops_factory.agents.pipeline import (
    ArchitectAgent,
    CoderAgent,
    PlannerAgent,
    audit_python_sources,
    generate_sbom_from_workspace,
    get_orchestrator,
)
from agentops_factory.database import get_db
from agentops_factory.models import FactoryBuildRequest
from agentops_factory.sandbox import get_workspaces_dir, run_sandbox_checks


def synthesize_prd_spec(idea: str, project_name: str = "") -> dict[str, Any]:
    """Generate a structured Product Requirements & OpenAPI Contract spec from a software idea."""
    req = FactoryBuildRequest(idea=idea, project_name=project_name or None)
    _, prd, trace, llm_meta, recalled = PlannerAgent().plan(req, get_db())
    return {
        "stage": trace.model_dump(),
        "llm_meta": llm_meta,
        "recalled_memories": recalled,
        "prd": prd.model_dump(),
    }


def design_clean_architecture(idea: str) -> dict[str, Any]:
    """Produce 12-file Clean Architecture + SQLite tree, Mermaid topology, and STRIDE threat model."""
    req = FactoryBuildRequest(idea=idea)
    _, prd, _, _, _ = PlannerAgent().plan(req, get_db())
    arch, trace = ArchitectAgent().design(prd)
    return {"project_name": prd.project_name, "stage": trace.model_dump(), "architecture": arch.model_dump()}


def generate_code_module(idea: str, inject_fault: bool = False) -> dict[str, Any]:
    """Run the full Software Factory pipeline for an idea and return build summary + files."""
    orch = get_orchestrator()
    res = orch.run_build(FactoryBuildRequest(idea=idea, inject_fault_demo=inject_fault))
    return {
        "build_id": res.build_id,
        "project_name": res.prd.project_name,
        "files_count": len(res.files),
        "total_loc": res.total_loc,
        "pytest_passed": res.test_report.passed,
        "self_healed": res.test_report.self_healed,
        "score": res.scorecard.overall_score,
        "grade": res.scorecard.grade,
        "zip_download_url": res.zip_download_url,
    }


def run_sandbox_pytest(build_id: str) -> dict[str, Any]:
    """Execute real subprocess ruff + pytest inside an existing build workspace."""
    orch = get_orchestrator()
    ws = orch.get_workspace(build_id)
    if not ws or not ws.exists():
        return {"error": f"Workspace for build_id={build_id} not found"}
    return run_sandbox_checks(ws)


def self_heal_code_fault(code_snippet: str, error_trace: str) -> dict[str, Any]:
    """Repair inverted-polarity or common assertion faults and produce a unified diff."""
    fixed = code_snippet
    fix_notes: list[str] = []
    if "-raw_score" in fixed:
        fixed = fixed.replace(
            "score = round(max(0.0, min(100.0, -raw_score)), 2)  # FAULT_DEMO: inverted sign",
            "score = round(max(0.0, min(100.0, raw_score)), 2)",
        ).replace("-raw_score", "raw_score")
        fix_notes.append("Removed erroneous sign negation (`-raw_score` -> `raw_score`)")
    elif "eval(" in fixed:
        fixed = fixed.replace("eval(", "ast.literal_eval(")
        fix_notes.append("Replaced unsafe `eval(` with `ast.literal_eval(`")

    diff = "\n".join(
        difflib.unified_diff(
            code_snippet.splitlines(),
            fixed.splitlines(),
            fromfile="a/module.py",
            tofile="b/module.py",
            lineterm="",
        )
    )
    return {
        "repaired": fixed != code_snippet,
        "fixes_applied": fix_notes,
        "error_trace_excerpt": error_trace[:240],
        "patched_code": fixed,
        "diff_preview": diff,
    }


def audit_repo_readiness(build_id: str) -> dict[str, Any]:
    """Run AST security, type-coverage, and Dockerfile checks against a build workspace."""
    orch = get_orchestrator()
    build = orch.get_build(build_id)
    ws = orch.get_workspace(build_id)
    if not build or not ws:
        return {"error": f"Unknown build_id={build_id}"}
    py_sources = {
        str(p.relative_to(ws)): p.read_text(encoding="utf-8")
        for p in sorted(ws.rglob("*.py"))
        if "__pycache__" not in str(p)
    }
    dkr = (ws / "Dockerfile").read_text(encoding="utf-8") if (ws / "Dockerfile").exists() else ""
    card = audit_python_sources(
        py_sources=py_sources,
        dockerfile_text=dkr,
        test_passed=build.test_report.passed,
        ruff_clean=build.test_report.ruff_clean,
    )
    return card.model_dump()


def package_repo_bundle(build_id: str) -> dict[str, Any]:
    """Locate verified .zip bundle metadata for an existing software build."""
    orch = get_orchestrator()
    build = orch.get_build(build_id)
    zp = orch.get_zip_path(build_id)
    if not build or not zp or not zp.exists():
        return {"error": f"Zip archive for build_id={build_id} not found"}
    return {
        "build_id": build_id,
        "zip_file": zp.name,
        "size_bytes": zp.stat().st_size,
        "files_included": [f.path for f in build.files],
        "download_url": build.zip_download_url,
    }


def estimate_build_economics(total_loc: int, total_tests: int) -> dict[str, Any]:
    """Calculate zero-COGS engineering hours saved and commercial SaaS unit economics."""
    eng_hours = round(max(6.5, total_loc / 52.0 + total_tests * 0.4), 1)
    eng_usd = round(eng_hours * 115.0, 2)
    cloud_llm_equiv_usd = round((total_loc * 18 / 1000.0) * 0.015, 4)
    return {
        "total_loc": total_loc,
        "total_tests": total_tests,
        "estimated_eng_hours_saved": eng_hours,
        "estimated_payroll_value_usd": eng_usd,
        "owner_api_cogs_usd": 0.0,
        "frontier_llm_cost_avoided_usd": cloud_llm_equiv_usd,
    }


def query_agent_memory(query: str = "security") -> dict[str, Any]:
    """Perform semantic TF-IDF keyword recall across persisted SQLite agent engineering memories."""
    memories = get_db().search_memories(query=query, limit=6)
    return {"query": query, "matches": len(memories), "memories": memories}


def store_agent_memory(
    title: str,
    content: str,
    memory_type: str = "architecture_pattern",
) -> dict[str, Any]:
    """Persist a new long-term engineering memory pattern inside SQLite."""
    item = get_db().add_memory(
        build_id="mcp_hub",
        agent_name="MCPMemoryTool",
        memory_type=memory_type,
        title=title,
        content=content,
        tags=[memory_type, "mcp"],
        importance=0.9,
    )
    return {"stored": True, "memory": item}


def generate_sql_migration_and_adr(idea: str) -> dict[str, Any]:
    """Synthesize SQLite DDL migration (`001_init.sql`) and Architecture Decision Record (`ADR-001`) for an idea."""
    req = FactoryBuildRequest(idea=idea, llm_provider="local-ast-synthesizer")
    bp, prd, _, _, _ = PlannerAgent().plan(req, get_db())
    arch, _ = ArchitectAgent().design(prd)
    tmp_ws = get_workspaces_dir() / f"_preview_{bp.package_slug}"
    tmp_ws.mkdir(parents=True, exist_ok=True)
    files, _ = CoderAgent().generate(bp, prd, arch, tmp_ws, inject_fault_demo=False)
    sql_f = next(f for f in files if f.path == "migrations/001_init.sql")
    adr_f = next(f for f in files if f.path == "docs/ADR-001-architecture.md")
    return {
        "project_name": prd.project_name,
        "migration_sql": sql_f.content,
        "adr_markdown": adr_f.content,
    }


def generate_sbom_and_dora_metrics(build_id: str = "latest") -> dict[str, Any]:
    """Generate CycloneDX-style SBOM inventory and DORA elite metrics for an existing workspace."""
    orch = get_orchestrator()
    build = orch.get_build(build_id)
    ws = orch.get_workspace(build_id)
    if not build or not ws:
        return {"error": f"Unknown build_id={build_id}"}
    sbom = [c.model_dump() for c in generate_sbom_from_workspace(ws)]
    dora = build.dora_metrics.model_dump() if build.dora_metrics else {}
    return {
        "build_id": build_id,
        "project_name": build.prd.project_name,
        "sbom_count": len(sbom),
        "sbom": sbom,
        "dora_metrics": dora,
    }


TOOL_REGISTRY: dict[str, dict[str, Any]] = {
    "synthesize_prd_spec": {
        "name": "synthesize_prd_spec",
        "category": "Planning",
        "description": "Synthesize a structured Product Requirements & OpenAPI contract from any natural-language idea.",
        "default_args": {"idea": "Build a real-time clinical FHIR vitals triage service", "project_name": ""},
        "fn": synthesize_prd_spec,
    },
    "design_clean_architecture": {
        "name": "design_clean_architecture",
        "category": "Architecture",
        "description": "Design 12-file Clean Architecture + SQLite tree, Mermaid topology, and STRIDE threat model.",
        "default_args": {"idea": "Build a multi-tenant AI prompt firewall and quota gateway"},
        "fn": design_clean_architecture,
    },
    "generate_code_module": {
        "name": "generate_code_module",
        "category": "Synthesis",
        "description": "Trigger full enterprise build generation + sandbox verification with optional self-healing fault demo.",
        "default_args": {"idea": "Build a dynamic crypto arbitrage slippage scorer", "inject_fault": True},
        "fn": generate_code_module,
    },
    "run_sandbox_pytest": {
        "name": "run_sandbox_pytest",
        "category": "Verification",
        "description": "Execute real subprocess ruff + pytest inside an existing build workspace.",
        "default_args": {"build_id": "latest"},
        "fn": run_sandbox_pytest,
    },
    "self_heal_code_fault": {
        "name": "self_heal_code_fault",
        "category": "Repair",
        "description": "Diagnose failing code snippets and apply AST/polarity self-healing patches with unified diffs.",
        "default_args": {
            "code_snippet": "score = round(max(0.0, min(100.0, -raw_score)), 2)  # FAULT_DEMO: inverted sign",
            "error_trace": "AssertionError: assert 0.0 >= 70.0",
        },
        "fn": self_heal_code_fault,
    },
    "audit_repo_readiness": {
        "name": "audit_repo_readiness",
        "category": "SecOps Gate",
        "description": "Score AST security hygiene, type coverage, docstrings, and non-root Docker hardening.",
        "default_args": {"build_id": "latest"},
        "fn": audit_repo_readiness,
    },
    "package_repo_bundle": {
        "name": "package_repo_bundle",
        "category": "Deployment",
        "description": "Inspect packaged downloadable .zip repository artifact and file manifest.",
        "default_args": {"build_id": "latest"},
        "fn": package_repo_bundle,
    },
    "estimate_build_economics": {
        "name": "estimate_build_economics",
        "category": "FinOps ROI",
        "description": "Calculate engineering hours saved and zero-COGS SaaS unit economics.",
        "default_args": {"total_loc": 580, "total_tests": 6},
        "fn": estimate_build_economics,
    },
    "query_agent_memory": {
        "name": "query_agent_memory",
        "category": "SQLite Memory",
        "description": "Search persisted engineering patterns and self-healing lessons stored in SQLite.",
        "default_args": {"query": "security sqlite docker"},
        "fn": query_agent_memory,
    },
    "store_agent_memory": {
        "name": "store_agent_memory",
        "category": "SQLite Memory",
        "description": "Store a new reusable engineering insight into long-term SQLite agent memory.",
        "default_args": {
            "title": "Enforce Idempotency Keys on Financial POST APIs",
            "content": "Require client Idempotency-Key headers when persisting double-entry ledger entries.",
            "memory_type": "architecture_pattern",
        },
        "fn": store_agent_memory,
    },
    "generate_sql_migration_and_adr": {
        "name": "generate_sql_migration_and_adr",
        "category": "Enterprise SDLC",
        "description": "Synthesize SQLite DDL migration (`001_init.sql`) and Architecture Decision Record (`ADR-001`).",
        "default_args": {"idea": "Build a B2B SaaS customer churn prediction API"},
        "fn": generate_sql_migration_and_adr,
    },
    "generate_sbom_and_dora_metrics": {
        "name": "generate_sbom_and_dora_metrics",
        "category": "Supply Chain",
        "description": "Produce CycloneDX SBOM component inventory and DORA Elite engineering metrics.",
        "default_args": {"build_id": "latest"},
        "fn": generate_sbom_and_dora_metrics,
    },
}


def list_mcp_tools() -> list[dict[str, Any]]:
    return [
        {
            "name": spec["name"],
            "category": spec["category"],
            "description": spec["description"],
            "default_args": spec["default_args"],
        }
        for spec in TOOL_REGISTRY.values()
    ]


def invoke_mcp_tool(tool_name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
    spec = TOOL_REGISTRY.get(tool_name)
    if not spec:
        raise KeyError(f"Unknown MCP tool: {tool_name}")
    args = dict(spec["default_args"])
    if arguments:
        args.update(arguments)

    if args.get("build_id") == "latest":
        builds = get_orchestrator().list_builds()
        if not builds:
            raise ValueError("No builds exist yet to resolve build_id='latest'")
        args["build_id"] = builds[0].build_id

    output = spec["fn"](**args)
    return {"tool_name": tool_name, "arguments": args, "result": output}
