"""CLI entrypoint (`factory`) for building apps and running zero-key evals."""

from __future__ import annotations

import argparse
import sys

from rich.console import Console
from rich.table import Table

from agentops_factory.agents.pipeline import get_orchestrator
from agentops_factory.blueprints import list_blueprints
from agentops_factory.eval_suite import run_factory_evals
from agentops_factory.models import FactoryBuildRequest

console = Console()


def cmd_eval() -> int:
    summary = run_factory_evals(write_reports=True)
    table = Table(title="AgentOps Enterprise Software Factory — 20-Case Verification Suite")
    table.add_column("ID", style="cyan")
    table.add_column("Category")
    table.add_column("Status")
    table.add_column("Detail")
    table.add_column("Time (ms)", justify="right")

    for c in summary["cases"]:
        status = "[green]PASS[/green]" if c["passed"] else "[red]FAIL[/red]"
        table.add_row(c["case_id"], c["category"], status, c["detail"], str(c["duration_ms"]))

    console.print(table)
    console.print(
        f"[bold]Passed:[/bold] {summary['passed_cases']}/{summary['total_cases']} "
        f"({summary['pass_rate_pct']}%) | [bold]API Cost:[/bold] ${summary['total_api_cost_usd']:.2f} | "
        f"[bold]Duration:[/bold] {summary['total_duration_ms']} ms"
    )
    return 0 if summary["passed_cases"] == summary["total_cases"] else 1


def cmd_build(idea: str, blueprint: str | None, inject_fault: bool) -> int:
    orch = get_orchestrator()
    res = orch.run_build(
        FactoryBuildRequest(idea=idea, blueprint_id=blueprint, inject_fault_demo=inject_fault)
    )
    console.print(
        f"[green]Built {res.prd.project_name}[/green] (`{res.build_id}`) | "
        f"{len(res.files)} files ({res.total_loc} LOC) | "
        f"pytest {res.test_report.passed_tests}/{res.test_report.total_tests} | "
        f"Grade {res.scorecard.grade} ({res.scorecard.overall_score}/100) | "
        f"Self-healed: {res.test_report.self_healed}"
    )
    return 0 if res.test_report.passed else 1


def cmd_blueprints() -> int:
    for bp in list_blueprints():
        console.print(f"- [cyan]{bp.blueprint_id}[/cyan]: {bp.name} ({bp.domain_category})")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="factory", description="AgentOps Autonomous Software Factory CLI")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("eval", help="Run the 15-case zero-key verification benchmark")
    sub.add_parser("blueprints", help="List available industry starter blueprints")

    b_parser = sub.add_parser("build", help="Generate and verify a full repository from an idea")
    b_parser.add_argument("idea", help="Natural language description of the software to build")
    b_parser.add_argument("--blueprint", default=None, help="Optional blueprint ID")
    b_parser.add_argument("--inject-fault", action="store_true", help="Demonstrate self-healing bug repair")

    args = parser.parse_args(argv)
    if args.command == "eval":
        return cmd_eval()
    if args.command == "blueprints":
        return cmd_blueprints()
    if args.command == "build":
        return cmd_build(args.idea, args.blueprint, args.inject_fault)

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
