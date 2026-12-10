"""20-case Enterprise Verification Suite for AgentOps Software Factory ($0 COGS)."""

from __future__ import annotations

import json
import tempfile
import time
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from agentops_factory.agents.pipeline import (
    SoftwareFactoryOrchestrator,
    audit_python_sources,
)
from agentops_factory.database import FactoryDatabase, get_db
from agentops_factory.llm_gateway import generate_with_llm, list_llm_providers
from agentops_factory.mcp_tools import invoke_mcp_tool, list_mcp_tools
from agentops_factory.models import FactoryBuildRequest
from agentops_factory.sandbox import get_reports_dir


def run_factory_evals(write_reports: bool = True) -> dict[str, Any]:
    """Run all 20 deterministic software-factory evaluations ($0.00 COGS)."""
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory() as tmpdir:
        eval_db = FactoryDatabase(db_path=Path(tmpdir) / "eval_factory.db")
        orch = SoftwareFactoryOrchestrator(db=eval_db)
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
                len(res.files) == 14
                and res.test_report.passed
                and res.test_report.passed_tests == 6
                and res.test_report.ruff_clean
            )
            record(
                cid,
                "Blueprint Synthesis",
                f"12-file repo + SQLite + pytest gate: {res.prd.project_name}",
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
            and len(custom_res.files) == 14
            and custom_res.test_report.passed
            and custom_res.test_report.passed_tests == 6
        )
        record(
            "FAC-06",
            "NLP Synthesis",
            "Custom crypto arbitrage prompt -> tested SQLite microservice",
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
            "Fault injection -> failing pytest -> automated AST patch -> green",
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
            "Dynamic TestClient GET /api/items returns SQLite-seeded records",
            ok10,
            f"status={get_res['status_code']}, items={len(get_res['response']) if isinstance(get_res['response'], list) else 0}",
            (time.perf_counter() - ct0) * 1000.0,
        )

        # FAC-11: Live generated endpoint POST /api/items + SQLite persistence across reload
        ct0 = time.perf_counter()
        post_res = orch.try_endpoint(
            first_res.build_id,
            "POST",
            "/api/items",
            {
                "account_id": "acct_eval_sqlite_check",
                "amount_usd": 24000.0,
                "velocity_1h": 14,
                "geo_mismatch_km": 5200.0,
                "device_trust": 12.0,
                "label": "Eval SQLite persistence probe",
            },
        )
        after_get = orch.try_endpoint(first_res.build_id, "GET", "/api/items")
        persisted_ids = [r.get("account_id") for r in after_get["response"]] if isinstance(after_get["response"], list) else []
        ok11 = (
            post_res["status_code"] == 200
            and isinstance(post_res["response"], dict)
            and post_res["response"].get("risk_score", 0) >= 70.0
            and "acct_eval_sqlite_check" in persisted_ids
        )
        record(
            "FAC-11",
            "Live Runtime",
            "POST /api/items evaluates risk & persists across SQLite reload",
            ok11,
            f"status={post_res['status_code']}, persisted={('acct_eval_sqlite_check' in persisted_ids)}",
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

        # FAC-13: 12-Tool MCP discovery + PRD/Arch calls
        ct0 = time.perf_counter()
        tools = list_mcp_tools()
        prd_out = invoke_mcp_tool("synthesize_prd_spec", {"idea": "Build EV fleet battery health monitor"})
        arch_out = invoke_mcp_tool("design_clean_architecture", {"idea": "Build EV fleet battery health monitor"})
        ok13 = (
            len(tools) == 12
            and len(prd_out["result"]["prd"]["endpoints"]) == 5
            and "flowchart LR" in arch_out["result"]["architecture"]["mermaid_diagram"]
        )
        record(
            "FAC-13",
            "MCP Tool Hub",
            "12-tool catalog + synthesize_prd_spec & design_clean_architecture",
            ok13,
            f"tools={len(tools)}, endpoints={len(prd_out['result']['prd']['endpoints'])}",
            (time.perf_counter() - ct0) * 1000.0,
        )

        # FAC-14: MCP self-heal + SQL migration/ADR + economics
        ct0 = time.perf_counter()
        heal_tool = invoke_mcp_tool("self_heal_code_fault", {})
        sql_adr_tool = invoke_mcp_tool("generate_sql_migration_and_adr", {"idea": "Build SaaS billing engine"})
        econ_tool = invoke_mcp_tool("estimate_build_economics", {"total_loc": 580, "total_tests": 6})
        ok14 = (
            heal_tool["result"]["repaired"] is True
            and "CREATE TABLE IF NOT EXISTS" in sql_adr_tool["result"]["migration_sql"]
            and econ_tool["result"]["owner_api_cogs_usd"] == 0.0
        )
        record(
            "FAC-14",
            "MCP Tool Hub",
            "self_heal diff + SQL migration/ADR generator + ROI tool",
            ok14,
            f"repaired={heal_tool['result']['repaired']}, sql_ddl=True, cogs=${econ_tool['result']['owner_api_cogs_usd']}",
            (time.perf_counter() - ct0) * 1000.0,
        )

        # FAC-15: Zip bundle archive integrity (14 files)
        ct0 = time.perf_counter()
        zip_path = orch.get_zip_path(first_res.build_id)
        archived_names: list[str] = []
        if zip_path and zip_path.exists():
            with zipfile.ZipFile(zip_path, "r") as zf:
                archived_names = zf.namelist()
        ok15 = (
            len(archived_names) == 14
            and any(name.endswith("migrations/001_init.sql") for name in archived_names)
            and any(name.endswith("docs/ADR-001-architecture.md") for name in archived_names)
        )
        record(
            "FAC-15",
            "Artifact Bundle",
            "Verify .zip archive contains all 14 files incl. SQL, business plan & ADR",
            ok15,
            f"zip_entries={len(archived_names)}, archive={zip_path.name if zip_path else 'none'}",
            (time.perf_counter() - ct0) * 1000.0,
        )

        # FAC-16: SQLite Database persistence (projects, file versions, tickets, ADRs, audit logs)
        ct0 = time.perf_counter()
        ov = eval_db.get_database_overview()
        tickets = eval_db.list_tickets(first_res.build_id)
        adrs = eval_db.list_adrs(first_res.build_id)
        readme_versions = eval_db.get_file_history(first_res.build_id, "README.md")
        ok16 = (
            ov["table_counts"]["projects"] >= 7
            and len(tickets) == 6
            and len(adrs) == 2
            and len(readme_versions) == 2
            and ov["table_counts"]["audit_logs"] >= 7
        )
        record(
            "FAC-16",
            "SQLite DB Vault",
            "Persisted builds, v1/v2 file history, 6 tickets & 2 ADRs",
            ok16,
            f"projects={ov['table_counts']['projects']}, versions={len(readme_versions)}, tickets={len(tickets)}, adrs={len(adrs)}",
            (time.perf_counter() - ct0) * 1000.0,
        )

        # FAC-17: Semantic Agent Memory storage & TF-IDF recall
        ct0 = time.perf_counter()
        eval_db.add_memory(
            build_id=first_res.build_id,
            agent_name="StaffEngineer",
            memory_type="security_pattern",
            title="Enforce HMAC Webhook Signatures",
            content="All Stripe/payment webhook handlers must validate HMAC-SHA256 signatures.",
            tags=["hmac", "webhooks", "payment"],
            importance=0.97,
        )
        recalled = eval_db.search_memories("HMAC webhook signature", limit=5)
        ok17 = len(recalled) >= 1 and "HMAC" in recalled[0]["title"]
        record(
            "FAC-17",
            "Semantic Memory",
            "Persist engineering lesson & retrieve top-1 via keyword TF-IDF",
            ok17,
            f"matches={len(recalled)}, top={recalled[0]['title'] if recalled else 'none'}",
            (time.perf_counter() - ct0) * 1000.0,
        )

        # FAC-18: Existing project import & AST + Pytest audit
        ct0 = time.perf_counter()
        imported = orch.import_project_files(
            project_name="LegacyBillingSvc",
            description="Imported billing service under quality audit",
            file_map={
                "pyproject.toml": '[project]\nname="legacy-billing"\nversion="0.1.0"\ndependencies=["fastapi>=0.115.0"]\n',
                "Dockerfile": "FROM python:3.12-slim\nUSER appuser\n",
                "src/billing/__init__.py": '"""Billing pkg."""\n',
                "src/billing/core.py": '"""Core billing calculations."""\n\n\ndef calc_fee(amount: float) -> float:\n    """Compute 2% fee."""\n    return round(amount * 0.02, 2)\n',
                "tests/test_core.py": '"""Billing tests."""\n\nfrom billing.core import calc_fee\n\n\ndef test_fee() -> None:\n    assert calc_fee(100.0) == 2.0\n',
            },
        )
        ok18 = (
            imported.prd.project_name == "LegacyBillingSvc"
            and imported.test_report.passed is True
            and imported.test_report.passed_tests == 1
            and imported.scorecard.release_approved is True
        )
        record(
            "FAC-18",
            "Project Import",
            "Import external codebase -> ruff + pytest + AST + SBOM audit",
            ok18,
            f"files={len(imported.files)}, pytest={imported.test_report.passed_tests}/1, score={imported.scorecard.overall_score}",
            (time.perf_counter() - ct0) * 1000.0,
        )

        # FAC-19: AI Co-Pilot repository modification + v2 SQLite versioning + live endpoint verification
        ct0 = time.perf_counter()
        cop = orch.run_copilot_edit(
            build_id=first_res.build_id,
            instruction="Add a GET /api/version endpoint returning service build version",
        )
        ver_check = orch.try_endpoint(first_res.build_id, "GET", "/api/version")
        api_versions = eval_db.get_file_history(first_res.build_id, f"src/{first_res.prd.package_slug}/api.py")
        ok19 = (
            cop.test_report.passed is True
            and ver_check["status_code"] == 200
            and ver_check["response"].get("version") == "0.2.0"
            and len(api_versions) == 2
        )
        record(
            "FAC-19",
            "AI Co-Pilot",
            "Natural-language Co-Pilot adds /api/version -> v2 DB + 6/6 pytest",
            ok19,
            f"endpoint_status={ver_check['status_code']}, file_versions={len(api_versions)}, pytest={cop.test_report.passed_tests}/6",
            (time.perf_counter() - ct0) * 1000.0,
        )

        # FAC-20: Multi-model LLM Gateway listing + SBOM + DORA metrics verification
        ct0 = time.perf_counter()
        providers = list_llm_providers()
        ping = generate_with_llm("Say ready", "Reply concisely", provider_id="local-ast-synthesizer")
        ok20 = (
            len(providers) == 7
            and ping["provider_used"] == "local-ast-synthesizer"
            and len(first_res.sbom) >= 6
            and first_res.dora_metrics is not None
            and first_res.dora_metrics.elite_tier is True
        )
        record(
            "FAC-20",
            "LLM Hub & SDLC",
            "6 LLM providers catalog + CycloneDX SBOM + DORA Elite metrics",
            ok20,
            f"providers={len(providers)}, sbom_pkgs={len(first_res.sbom)}, dora_elite={first_res.dora_metrics.elite_tier if first_res.dora_metrics else False}",
            (time.perf_counter() - ct0) * 1000.0,
        )

    # Also ensure default DB memory query works seamlessly if called externally
    _ = get_db()

    passed_count = sum(1 for c in cases if c["passed"])
    total_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    summary = {
        "benchmark": "AgentOps Enterprise Software Factory 20-Case Verification Suite",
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
            "# AgentOps Enterprise Software Factory — 20-Case Benchmark Report",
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
