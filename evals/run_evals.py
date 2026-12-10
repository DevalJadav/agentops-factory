"""Runner script for the 15-case AgentOps Software Factory benchmark."""

from __future__ import annotations

from agentops_factory.eval_suite import run_factory_evals


def main() -> int:
    summary = run_factory_evals(write_reports=True)
    for c in summary["cases"]:
        mark = "PASS" if c["passed"] else "FAIL"
        print(f"[{mark}] {c['case_id']} ({c['category']}): {c['name']} -> {c['detail']}")
    print(
        f"\nFactory Eval Summary: {summary['passed_cases']}/{summary['total_cases']} "
        f"({summary['pass_rate_pct']}%) | Cost: ${summary['total_api_cost_usd']:.2f} | "
        f"Time: {summary['total_duration_ms']} ms"
    )
    return 0 if summary["passed_cases"] == summary["total_cases"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
