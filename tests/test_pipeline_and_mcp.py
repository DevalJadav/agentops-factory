"""Unit & integration tests for the 12-file enterprise pipeline, SQLite vault, Co-Pilot, Import & MCP tools."""

from __future__ import annotations

import zipfile
from pathlib import Path

from agentops_factory.agents.pipeline import SoftwareFactoryOrchestrator, audit_python_sources
from agentops_factory.blueprints import list_blueprints
from agentops_factory.database import FactoryDatabase
from agentops_factory.mcp_tools import invoke_mcp_tool, list_mcp_tools
from agentops_factory.models import FactoryBuildRequest


def test_all_industry_blueprints_build_12_files_and_pass_pytest(tmp_path: Path) -> None:
    db = FactoryDatabase(db_path=tmp_path / "test_factory.db")
    orch = SoftwareFactoryOrchestrator(db=db)
    bps = list_blueprints()
    assert len(bps) == 5
    for bp in bps:
        res = orch.run_build(
            FactoryBuildRequest(idea=bp.default_idea, blueprint_id=bp.blueprint_id)
        )
        assert len(res.files) == 12
        paths = {f.path for f in res.files}
        assert "migrations/001_init.sql" in paths
        assert "docs/ADR-001-architecture.md" in paths
        assert "docker-compose.yml" in paths
        assert res.test_report.passed is True
        assert res.test_report.passed_tests == 6
        assert res.test_report.ruff_clean is True
        assert res.scorecard.release_approved is True
        assert res.scorecard.overall_score >= 95
        assert len(res.sprint_tickets) == 6
        assert len(res.adr_records) == 2
        assert len(res.sbom) >= 6


def test_custom_idea_synthesizes_tested_microservice(tmp_path: Path) -> None:
    db = FactoryDatabase(db_path=tmp_path / "custom.db")
    orch = SoftwareFactoryOrchestrator(db=db)
    res = orch.run_build(
        FactoryBuildRequest(
            idea="Build AlphaPulse: real-time crypto arbitrage spread and orderbook slippage alert platform"
        )
    )
    assert res.prd.project_name == "AlphaPulse"
    assert len(res.files) == 12
    assert res.test_report.passed is True
    assert res.test_report.passed_tests == 6
    assert "flowchart LR" in res.architecture.mermaid_diagram


def test_fault_injection_triggers_real_self_healing_and_logs_memory(tmp_path: Path) -> None:
    db = FactoryDatabase(db_path=tmp_path / "heal.db")
    orch = SoftwareFactoryOrchestrator(db=db)
    res = orch.run_build(
        FactoryBuildRequest(
            idea="Build self-healing fleet battery monitor",
            blueprint_id="fleet-telemetry-dispatch",
            inject_fault_demo=True,
        )
    )
    assert res.test_report.self_healed is True
    assert res.test_report.passed is True
    assert len(res.test_report.healing_events) == 1
    assert "-raw_score" in res.test_report.healing_events[0].diff_preview
    mems = db.search_memories("AeroDispatch", limit=5)
    assert len(mems) >= 1


def test_ast_reviewer_blocks_eval_and_hardcoded_secret() -> None:
    bad = audit_python_sources(
        py_sources={
            "src/x/bad.py": (
                'KEY = "sk-1234567890abcdef123456"\n'
                "def danger(cmd: str) -> object:\n"
                "    return eval(cmd)\n"
            )
        },
        dockerfile_text="FROM python:3.12\n",
        test_passed=True,
        ruff_clean=True,
    )
    assert bad.release_approved is False
    failed_rules = {f.rule_id for f in bad.findings if f.status == "FAIL"}
    assert "SEC-AST-01" in failed_rules
    assert "SEC-KEY-02" in failed_rules


def test_copilot_import_and_mcp_hub(tmp_path: Path) -> None:
    db = FactoryDatabase(db_path=tmp_path / "copilot.db")
    orch = SoftwareFactoryOrchestrator(db=db)
    res = orch.run_build(
        FactoryBuildRequest(idea="Build SentinelPay payment fraud engine", blueprint_id="fintech-fraud-ledger")
    )
    cop = orch.run_copilot_edit(res.build_id, "Add GET /api/version endpoint")
    assert cop.test_report.passed is True
    ver = orch.try_endpoint(res.build_id, "GET", "/api/version")
    assert ver["status_code"] == 200
    assert ver["response"]["version"] == "0.2.0"

    zp = orch.get_zip_path(res.build_id)
    assert zp is not None and zp.exists()
    with zipfile.ZipFile(zp, "r") as zf:
        names = zf.namelist()
    assert len(names) == 12

    tools = list_mcp_tools()
    assert len(tools) == 12
    sql_tool = invoke_mcp_tool("generate_sql_migration_and_adr", {"idea": "Build EV telemetry service"})
    assert "CREATE TABLE IF NOT EXISTS" in sql_tool["result"]["migration_sql"]
