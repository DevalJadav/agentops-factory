"""Unit & integration tests for the 6-agent pipeline, sandbox self-healing, AST review & MCP tools."""

from __future__ import annotations

import zipfile

from agentops_factory.agents.pipeline import SoftwareFactoryOrchestrator, audit_python_sources
from agentops_factory.blueprints import list_blueprints
from agentops_factory.mcp_tools import invoke_mcp_tool, list_mcp_tools
from agentops_factory.models import FactoryBuildRequest


def test_all_industry_blueprints_build_and_pass_pytest() -> None:
    orch = SoftwareFactoryOrchestrator()
    bps = list_blueprints()
    assert len(bps) == 5
    for bp in bps:
        res = orch.run_build(
            FactoryBuildRequest(idea=bp.default_idea, blueprint_id=bp.blueprint_id)
        )
        assert len(res.files) == 9
        assert res.test_report.passed is True
        assert res.test_report.passed_tests == 6
        assert res.test_report.ruff_clean is True
        assert res.scorecard.release_approved is True
        assert res.scorecard.overall_score >= 95


def test_custom_idea_synthesizes_tested_microservice() -> None:
    orch = SoftwareFactoryOrchestrator()
    res = orch.run_build(
        FactoryBuildRequest(
            idea="Build AlphaPulse: real-time crypto arbitrage spread and orderbook slippage alert platform"
        )
    )
    assert res.prd.project_name == "AlphaPulse"
    assert res.test_report.passed is True
    assert res.test_report.passed_tests == 6
    assert "flowchart LR" in res.architecture.mermaid_diagram


def test_fault_injection_triggers_real_self_healing_repair() -> None:
    orch = SoftwareFactoryOrchestrator()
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
    ev = res.test_report.healing_events[0]
    assert "-raw_score" in ev.diff_preview
    assert "compute_domain_score" in ev.fix_applied or "negation" in ev.fix_applied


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


def test_zip_package_and_mcp_hub() -> None:
    orch = SoftwareFactoryOrchestrator()
    res = orch.run_build(FactoryBuildRequest(idea="Build SentinelPay payment fraud engine", blueprint_id="fintech-fraud-ledger"))
    zp = orch.get_zip_path(res.build_id)
    assert zp is not None and zp.exists()
    with zipfile.ZipFile(zp, "r") as zf:
        names = zf.namelist()
    assert len(names) == 9
    assert any(n.endswith("tests/test_app.py") for n in names)

    tools = list_mcp_tools()
    assert len(tools) == 8
    econ = invoke_mcp_tool("estimate_build_economics", {"total_loc": 450, "total_tests": 6})
    assert econ["result"]["owner_api_cogs_usd"] == 0.0
    assert econ["result"]["estimated_eng_hours_saved"] > 0
