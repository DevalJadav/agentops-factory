"""15-case zero-key verification benchmark for AgentOps Software Factory."""

from __future__ import annotations

import json
import time
import zipfile
from datetime import UTC, datetime
from typing import Any

from agentops_factory.agents.pipeline import (
    SoftwareFactoryOrchestrator,
    audit_python_sources,
)
from agentops_factory.mcp_tools import invoke_mcp_tool, list_mcp_tools
from agentops_factory.models import FactoryBuildRequest
from agentops_factory.sandbox import get_reports_dir


def run_factory_evals(write_reports: bool = True) -> dict[str, Any]:
    """Run all 15 deterministic software-factory evaluations ($0.00 COGS)."""
    t0 = time.perf_counter()
    orch = SoftwareFactoryOrchestrator()
    cases: list[dict[str, Any]] = []

    def record(case_id: str, category: str, name: str, passed: bool, detail: str, ms: float) -> None:
        cases.append({
            "case_id": case_id,
            "category": category,
            "name": name,
            "passed": passed,
            "detail": detail,
            "duration_ms": round(ms, 2),
        })

    blueprint_ids = [
        ("FAC-01", "fintech-fraud-ledger"),
        ("FAC-02", "healthcare-fhir-triage"),
        ("FAC-03", "supply-chain-pricing"),
        ("FAC-04", "ai-prompt-firewall"),
        ("FAC-05", "fleet-telemetry-dispatch"),
    ]
    built_by_id: dict[str, Any] = {}
    for cid, bp_id in blueprint_ids:
        ct0 = time.perf_counter()
        res = orch.run_build(FactoryBuildRequest(idea=f"Generate production {bp_id} app", blueprint_id=bp_id))
        built_by_id[bp_id] = res
        ok = (
            len(res.files) == 9
            and res.test_report.passed
            and res.test_report.passed_tests == 6
            and res.test_report.ruff_clean
        )
        record(
            cid,
            "Blueprint Synthesis",
            f"Full 6-agent build & pytest gate: {res.prd.project_name}",
            ok,
            f"files={len(res.files)}, loc={res.total_loc}, pytest={res.test_report.passed_tests}/{res.test_report.total_tests}, ruff={res.test_report.ruff_clean}",
            (time.perf_counter() - ct0) * 1000.0,
        )

    # FAC-06: Dynamic custom prompt NLP synthesis
    ct0 = time.perf_counter()
    custom_res = orch.run_build(
        FactoryBuildRequest(
            idea="Build NovaArbitrage: cross-exchange crypto arbitrage spread and liquidity slippage execution scorer"
        )
    )
    ok6 = (
        custom_res.prd.project_name == "NovaArbitrage"
        and custom_res.test_report.passed
        and custom_res.test_report.passed_tests == 6
    )
    record(
        "FAC-06",
        "NLP Synthesis",
        "Custom crypto arbitrage prompt -> tested microservice",
        ok6,
        f"project={custom_res.prd.project_name}, pkg={custom_res.prd.package_slug}, pytest={custom_res.test_report.passed_tests}/6",
        (time.perf_counter() - ct0) * 1000.0,
    )

    # FAC-07: Autonomous self-healing demo
    ct0 = time.perf_counter()
    healed_res = orch.run_build(
        FactoryBuildRequest(
            idea="Build self-healing payment fraud risk ledger",
            blueprint_id="fintech-fraud-ledger",
            inject_fault_demo=True,
        )
    )
    ok7 = (
        healed_res.test_report.self_healed
        and healed_res.test_report.passed
        and len(healed_res.test_report.healing_events) == 1
        and "-raw_score" in healed_res.test_report.healing_events[0].diff_preview
    )
    record(
        "FAC-07",
        "Self-Healing Loop",
        "Fault injection -> failing pytest -> automated AST/polarity patch -> green",
        ok7,
        f"self_healed={healed_res.test_report.self_healed}, events={len(healed_res.test_report.healing_events)}, final_pass={healed_res.test_report.passed}",
        (time.perf_counter() - ct0) * 1000.0,
    )

    # FAC-08: AST Security gate blocks unsafe eval()
    ct0 = time.perf_counter()
    bad_card = audit_python_sources(
        py_sources={"src/bad/engine.py": 'def run(x: str) -> object:\n    """Unsafe."""\n    return eval(x)\n'},
        dockerfile_text="FROM python:3.12-slim\nUSER appuser\n",
        test_passed=True,
        ruff_clean=True,
    )
    ok8 = (
        not bad_card.release_approved
        and any(f.rule_id == "SEC-AST-01" and f.status == "FAIL" for f in bad_card.findings)
    )
    record(
        "FAC-08",
        "SecOps AST Gate",
        "Detects & blocks dangerous eval() primitive via Python AST",
        ok8,
        f"score={bad_card.overall_score}, approved={bad_card.release_approved}",
        (time.perf_counter() - ct0) * 1000.0,
    )

    # FAC-09: Clean scorecard A+ verification
    ct0 = time.perf_counter()
    first_res = built_by_id["fintech-fraud-ledger"]
    ok9 = (
        first_res.scorecard.release_approved
        and first_res.scorecard.overall_score >= 95
        and first_res.scorecard.grade == "A+"
    )
    record(
        "FAC-09",
        "SecOps AST Gate",
        "Approves clean repo with >= 95 score and A+ grade",
        ok9,
        f"score={first_res.scorecard.overall_score}, grade={first_res.scorecard.grade}, type_cov={first_res.scorecard.type_coverage_pct}%",
        (time.perf_counter() - ct0) * 1000.0,
    )

    # FAC-10: Live generated endpoint GET /api/items
    ct0 = time.perf_counter()
    get_res = orch.try_endpoint(first_res.build_id, "GET", "/api/items")
    ok10 = get_res["status_code"] == 200 and isinstance(get_res["response"], list) and len(get_res["response"]) >= 2
    record(
        "FAC-10",
        "Live Runtime",
        "Dynamic TestClient GET /api/items returns seeded domain records",
        ok10,
        f"status={get_res['status_code']}, items={len(get_res['response']) if isinstance(get_res['response'], list) else 0}",
        (time.perf_counter() - ct0) * 1000.0,
    )

    # FAC-11: Live generated endpoint POST /api/items
    ct0 = time.perf_counter()
    post_res = orch.try_endpoint(
        first_res.build_id,
        "POST",
        "/api/items",
        {
            "account_id": "acct_eval_high",
            "amount_usd": 24000.0,
            "velocity_1h": 14,
            "geo_mismatch_km": 5200.0,
            "device_trust": 12.0,
            "label": "Eval high-risk probe",
        },
    )
    ok11 = (
        post_res["status_code"] == 200
        and isinstance(post_res["response"], dict)
        and post_res["response"].get("risk_score", 0) >= 70.0
    )
    record(
        "FAC-11",
        "Live Runtime",
        "Dynamic TestClient POST /api/items evaluates & persists high-risk score",
        ok11,
        f"status={post_res['status_code']}, score={post_res['response'].get('risk_score')}",
        (time.perf_counter() - ct0) * 1000.0,
    )

    # FAC-12: Simulation & live file edit re-test cycle
    ct0 = time.perf_counter()
    sim_res = orch.try_endpoint(
        first_res.build_id,
        "POST",
        "/api/simulate",
        {"intensity_multiplier": 1.6, "threshold": 60.0},
    )
    readme_target = next(f for f in first_res.files if f.path == "README.md")
    edited = orch.edit_file_and_retest(
        first_res.build_id,
        "README.md",
        readme_target.content + "\n<!-- Verified Live Edit -->\n",
    )
    ok12 = (
        sim_res["status_code"] == 200
        and edited.test_report.passed
        and "Verified Live Edit" in next(f for f in edited.files if f.path == "README.md").content
    )
    record(
        "FAC-12",
        "Live Edit & Sim",
        "Policy simulation endpoint + live file edit & sandbox re-test",
        ok12,
        f"sim_status={sim_res['status_code']}, post_edit_pytest={edited.test_report.passed_tests}/{edited.test_report.total_tests}",
        (time.perf_counter() - ct0) * 1000.0,
    )

    # FAC-13: MCP Tool discovery + PRD/Arch calls
    ct0 = time.perf_counter()
    tools = list_mcp_tools()
    prd_out = invoke_mcp_tool("synthesize_prd_spec", {"idea": "Build EV fleet battery health monitor"})
    arch_out = invoke_mcp_tool("design_clean_architecture", {"idea": "Build EV fleet battery health monitor"})
    ok13 = (
        len(tools) == 8
        and len(prd_out["result"]["prd"]["endpoints"]) == 5
        and "flowchart LR" in arch_out["result"]["architecture"]["mermaid_diagram"]
    )
    record(
        "FAC-13",
        "MCP Tool Hub",
        "8-tool catalog + synthesize_prd_spec & design_clean_architecture",
        ok13,
        f"tools={len(tools)}, endpoints={len(prd_out['result']['prd']['endpoints'])}",
        (time.perf_counter() - ct0) * 1000.0,
    )

    # FAC-14: MCP self-heal + economics tools
    ct0 = time.perf_counter()
    heal_tool = invoke_mcp_tool("self_heal_code_fault", {})
    econ_tool = invoke_mcp_tool("estimate_build_economics", {"total_loc": 500, "total_tests": 6})
    ok14 = (
        heal_tool["result"]["repaired"] is True
        and econ_tool["result"]["owner_api_cogs_usd"] == 0.0
        and econ_tool["result"]["estimated_payroll_value_usd"] > 0
    )
    record(
        "FAC-14",
        "MCP Tool Hub",
        "self_heal_code_fault diff + zero-COGS build economics ROI tool",
        ok14,
        f"repaired={heal_tool['result']['repaired']}, cogs=${econ_tool['result']['owner_api_cogs_usd']}",
        (time.perf_counter() - ct0) * 1000.0,
    )

    # FAC-15: Zip bundle archive integrity
    ct0 = time.perf_counter()
    zip_path = orch.get_zip_path(first_res.build_id)
    archived_names: list[str] = []
    if zip_path and zip_path.exists():
        with zipfile.ZipFile(zip_path, "r") as zf:
            archived_names = zf.namelist()
    ok15 = len(archived_names) == 9 and any(name.endswith("Dockerfile") for name in archived_names)
    record(
        "FAC-15",
        "Artifact Bundle",
        "Verify exported .zip archive contains all 9 clean project files",
        ok15,
        f"zip_entries={len(archived_names)}, archive={zip_path.name if zip_path else 'none'}",
        (time.perf_counter() - ct0) * 1000.0,
    )

    passed_count = sum(1 for c in cases if c["passed"])
    total_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    summary = {
        "benchmark": "AgentOps Software Factory 15-Case Verification Suite",
        "generated_at": datetime.now(UTC).isoformat(),
        "total_cases": len(cases),
        "passed_cases": passed_count,
        "pass_rate_pct": round((passed_count / len(cases)) * 100.0, 1),
        "total_api_cost_usd": 0.0,
        "total_duration_ms": total_ms,
        "cases": cases,
    }

    if write_reports:
        reports_dir = get_reports_dir()
        json_path = reports_dir / "eval_results.json"
        md_path = reports_dir / "factory_benchmark.md"
        json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

        md_lines = [
            "# AgentOps Software Factory — 15-Case Benchmark Report",
            "",
            f"- **Pass Rate:** {passed_count}/{len(cases)} ({summary['pass_rate_pct']}%)",
            f"- **Mandatory Owner API Cost:** ${summary['total_api_cost_usd']:.2f}",
            f"- **Total Execution Time:** {total_ms} ms",
            "",
            "| Case | Category | Test Name | Status | Detail |",
            "|---|---|---|---|---|",
        ]
        for c in cases:
            st = "PASS" if c["passed"] else "FAIL"
            md_lines.append(f"| `{c['case_id']}` | {c['category']} | {c['name']} | **{st}** | {c['detail']} |")
        md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    return summary
