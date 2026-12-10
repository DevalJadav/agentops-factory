"""Autonomous 6-Agent Software Factory pipeline: Planner -> Architect -> Coder -> Tester -> Reviewer -> Deployer."""

from __future__ import annotations

import ast
import difflib
import hashlib
import re
import time
import uuid
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from agentops_factory.blueprints import extract_blueprint_from_idea
from agentops_factory.models import (
    AgentStageTrace,
    ArchitectureSpec,
    BlueprintSpec,
    EndpointSpec,
    FactoryBuildRequest,
    FactoryBuildResult,
    GeneratedFile,
    HealingEvent,
    PRDSpec,
    ReadinessScorecard,
    SecurityFinding,
    TestExecutionReport,
)
from agentops_factory.sandbox import (
    get_reports_dir,
    get_workspaces_dir,
    invoke_generated_endpoint,
    run_sandbox_checks,
)


def _sha256_short(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _make_generated_file(path: str, language: str, description: str, content: str) -> GeneratedFile:
    normalized = content.rstrip() + "\n"
    return GeneratedFile(
        path=path,
        language=language,
        description=description,
        lines_of_code=len(normalized.splitlines()),
        sha256=_sha256_short(normalized),
        content=normalized,
    )


class PlannerAgent:
    """Stage 1: Converts natural-language software idea into a structured PRD & OpenAPI contract."""

    def plan(self, request: FactoryBuildRequest) -> tuple[BlueprintSpec, PRDSpec, AgentStageTrace]:
        t0 = time.perf_counter()
        bp = extract_blueprint_from_idea(
            idea=request.idea,
            blueprint_id=request.blueprint_id,
            project_name=request.project_name,
        )
        slug = bp.entity.slug
        entity_name = bp.entity.name
        endpoints = [
            EndpointSpec(
                method="GET",
                path="/health",
                summary="Kubernetes readiness & service heartbeat endpoint",
                request_model=None,
                response_summary="Service health, version, and active record count",
            ),
            EndpointSpec(
                method="GET",
                path="/api/items",
                summary=f"List evaluated {entity_name} records sorted by risk/priority",
                request_model=None,
                response_summary=f"Array of persisted {entity_name} evaluations with breakdowns",
            ),
            EndpointSpec(
                method="POST",
                path="/api/items",
                summary=f"Ingest, validate, and score a new {entity_name} payload",
                request_model=f"{entity_name}Input",
                response_summary=f"Newly scored {entity_name}Record with recommended action",
            ),
            EndpointSpec(
                method="GET",
                path="/api/analytics",
                summary="Aggregate portfolio KPIs, high-risk escalation rate, and averages",
                request_model=None,
                response_summary="Domain KPI summary object",
            ),
            EndpointSpec(
                method="POST",
                path="/api/simulate",
                summary="Run stress-test simulation across stored records under custom thresholds",
                request_model="SimulationRequest",
                response_summary="Baseline vs simulated escalation counts and impact delta",
            ),
        ]
        prd = PRDSpec(
            project_name=bp.project_name,
            package_slug=bp.package_slug,
            tagline=bp.tagline,
            domain_category=bp.domain_category,
            target_users=bp.target_users,
            user_stories=bp.user_stories,
            entities=[bp.entity],
            endpoints=endpoints,
            business_rules=bp.business_rules,
            slos={
                "p99_latency_ms": "< 15ms",
                "availability": "99.95%",
                "test_gate": "100% pytest + ruff clean",
                "unit_economics": "$0.00 mandatory LLM COGS",
            },
        )
        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        trace = AgentStageTrace(
            stage_id="planner",
            agent_name="PlannerAgent",
            role="Product Requirements & API Contract Architect",
            status="COMPLETED",
            duration_ms=duration_ms,
            summary=(
                f"Synthesized PRD for '{prd.project_name}' ({prd.domain_category}) with "
                f"{len(bp.entity.fields)} typed fields on `{entity_name}` (`/{slug}`) and 5 REST endpoints."
            ),
            artifacts_produced=["PRDSpec", "EntitySchema", "RESTContract"],
        )
        return bp, prd, trace


class ArchitectAgent:
    """Stage 2: Designs Clean Architecture layout, Mermaid topology, and STRIDE threat model."""

    def design(self, prd: PRDSpec) -> tuple[ArchitectureSpec, AgentStageTrace]:
        t0 = time.perf_counter()
        pkg = prd.package_slug
        layout_tree = [
            "pyproject.toml",
            "Dockerfile",
            ".github/workflows/ci.yml",
            "README.md",
            f"src/{pkg}/__init__.py",
            f"src/{pkg}/models.py",
            f"src/{pkg}/engine.py",
            f"src/{pkg}/api.py",
            "tests/test_app.py",
        ]
        mermaid = "\n".join([
            "flowchart LR",
            f'  U["Operator / Client"] -->|"HTTPS JSON"| API["FastAPI Gateway (src/{pkg}/api.py)"]',
            f'  API -->|"Pydantic v2 Validate"| MOD["Schema Models (src/{pkg}/models.py)"]',
            f'  API -->|"Deterministic Eval"| ENG["Domain Engine (src/{pkg}/engine.py)"]',
            '  ENG -->|"Audit & KPIs"| MEM["In-Memory / Ledger Store"]',
            '  CI["Pytest + Ruff Gate (tests/test_app.py)"] -.->|"Verifies"| ENG',
        ])
        arch = ArchitectureSpec(
            layout_tree=layout_tree,
            mermaid_diagram=mermaid,
            tech_stack={
                "runtime": "Python 3.12 + Uvicorn ASGI",
                "api_framework": "FastAPI + Pydantic v2",
                "domain_engine": "Zero-COGS Deterministic Rule & Scoring Kernel",
                "frontend": "Embedded Dark-Mode HTML5 Interactive Console",
                "quality_gate": "pytest + ruff + AST SecOps Reviewer",
                "container": "Docker multi-stage / python:3.12-slim non-root",
            },
            design_patterns=[
                "Clean Architecture separation (Transport API / Pydantic Models / Pure Domain Engine)",
                "Fail-fast input validation with bounded domain invariants",
                "Subprocess CI parity via pytest + ruff inside sandboxed workspace",
            ],
            threat_model=[
                {
                    "stride": "Tampering / Injection",
                    "surface": "POST JSON endpoints",
                    "mitigation": "Strict Pydantic v2 bounds checking; zero eval/exec or raw SQL strings",
                },
                {
                    "stride": "Privilege Escalation",
                    "surface": "Container Runtime",
                    "mitigation": "Dockerfile enforces non-root `appuser` and minimal python:3.12-slim base",
                },
                {
                    "stride": "Denial of Service",
                    "surface": "Simulation & Scoring Loops",
                    "mitigation": "O(N) deterministic scoring with bounded input maxima",
                },
            ],
            data_invariants=[
                f"{prd.entities[0].primary_metric} is strictly clamped in [0.0, 100.0].",
                f"Records exceeding threshold ({prd.entities[0].high_threshold}) deterministically flag ESCALATED / REVIEW.",
                "Every evaluation persists an explainable factor_breakdown map.",
            ],
        )
        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        trace = AgentStageTrace(
            stage_id="architect",
            agent_name="ArchitectAgent",
            role="Systems & Security Blueprint Designer",
            status="COMPLETED",
            duration_ms=duration_ms,
            summary=(
                f"Designed 9-file Clean Architecture repository `{pkg}` with Mermaid topology "
                "and 3 STRIDE threat mitigations."
            ),
            artifacts_produced=["ArchitectureSpec", "MermaidTopology", "STRIDEThreatModel"],
        )
        return arch, trace


def _render_score_function_body(bp: BlueprintSpec, inject_fault_demo: bool) -> list[str]:
    fields = bp.entity.fields
    f1, f2, f3, f4 = fields[1].name, fields[2].name, fields[3].name, fields[4].name
    mode = bp.scoring_mode

    lines = [
        f"def compute_domain_score(item: {bp.entity.name}Input) -> tuple[float, dict[str, float]]:",
        '    """Compute deterministic domain score in [0.0, 100.0] with factor attribution."""',
    ]

    if mode == "clinical_acuity":
        lines.extend([
            f"    f1_pt = round(max(0.0, (item.{f1} - 80.0) * 0.38), 2)",
            f"    f2_pt = round(max(0.0, (97.0 - item.{f2}) * 3.6), 2)",
            f"    f3_pt = round(max(0.0, (item.{f3} - 37.2) * 8.5), 2)",
            f"    f4_pt = round(max(0.0, (110.0 - item.{f4}) * 0.75), 2)",
            "    raw_score = 4.0 + f1_pt + f2_pt + f3_pt + f4_pt",
        ])
    elif mode == "supply_urgency":
        lines.extend([
            f"    days_cover = item.{f1} / max(item.{f2}, 0.1)",
            f"    f1_pt = round(max(0.0, (item.{f3} - days_cover) / max(item.{f3}, 1)) * 68.0, 2)",
            f"    f2_pt = round(min(20.0, item.{f2} * 1.4), 2)",
            f"    f3_pt = round(min(12.0, item.{f3} * 0.6), 2)",
            f"    f4_pt = round(max(0.0, (40.0 - item.{f4}) * 0.7), 2)",
            "    raw_score = f1_pt + f2_pt + f3_pt + f4_pt",
        ])
    elif mode == "security_threat":
        lines.extend([
            f"    f1_pt = round(min(20.0, item.{f1} / 1200.0), 2)",
            f"    f2_pt = round(min(40.0, item.{f2} * 10.0), 2)",
            f"    f3_pt = round(min(25.0, item.{f3} * 10.0), 2)",
            f"    f4_pt = round(max(0.0, (item.{f4} - 60.0) * 0.45), 2)",
            "    raw_score = f1_pt + f2_pt + f3_pt + f4_pt",
        ])
    elif mode == "fleet_risk":
        lines.extend([
            f"    f1_pt = round(max(0.0, (60.0 - item.{f1}) * 0.85), 2)",
            f"    f2_pt = round(min(22.0, item.{f2} * 0.42), 2)",
            f"    f3_pt = round(max(0.0, (item.{f3} - 55.0) * 0.7), 2)",
            f"    f4_pt = round(min(15.0, item.{f4} * 0.8), 2)",
            "    raw_score = f1_pt + f2_pt + f3_pt + f4_pt",
        ])
    elif bp.blueprint_id == "fintech-fraud-ledger":
        lines.extend([
            f"    f1_pt = round(min(25.0, item.{f1} / 800.0), 2)",
            f"    f2_pt = round(min(25.0, item.{f2} * 2.2), 2)",
            f"    f3_pt = round(min(25.0, item.{f3} / 300.0), 2)",
            f"    f4_pt = round(max(0.0, (100.0 - item.{f4}) * 0.28), 2)",
            "    raw_score = f1_pt + f2_pt + f3_pt + f4_pt",
        ])
    elif bp.blueprint_id == "custom-crypto-quant":
        lines.extend([
            f"    f1_pt = round(min(25.0, item.{f1} * 0.45), 2)",
            f"    f2_pt = round(min(20.0, item.{f2} / 6000.0), 2)",
            f"    f3_pt = round(min(30.0, item.{f3} * 1.1), 2)",
            f"    f4_pt = round(min(25.0, item.{f4} * 1.8), 2)",
            "    raw_score = f1_pt + f2_pt + f3_pt + f4_pt",
        ])
    elif bp.blueprint_id == "custom-saas-retention":
        lines.extend([
            f"    f1_pt = round(min(15.0, item.{f1} / 5000.0), 2)",
            f"    f2_pt = round(max(0.0, (45.0 - item.{f2}) * 0.8), 2)",
            f"    f3_pt = round(min(30.0, item.{f3} * 3.2), 2)",
            f"    f4_pt = round(max(0.0, (75.0 - item.{f4}) * 0.65), 2)",
            "    raw_score = f1_pt + f2_pt + f3_pt + f4_pt",
        ])
    else:
        lines.extend([
            f"    f1_pt = round(min(25.0, item.{f1} / 500.0), 2)",
            f"    f2_pt = round(min(25.0, item.{f2} * 1.6), 2)",
            f"    f3_pt = round(min(25.0, item.{f3} / 35.0), 2)",
            f"    f4_pt = round(max(0.0, (100.0 - item.{f4}) * 0.40), 2)",
            "    raw_score = f1_pt + f2_pt + f3_pt + f4_pt",
        ])

    if inject_fault_demo:
        lines.append(
            "    score = round(max(0.0, min(100.0, -raw_score)), 2)  # FAULT_DEMO: inverted sign"
        )
    else:
        lines.append("    score = round(max(0.0, min(100.0, raw_score)), 2)")

    lines.extend([
        "    breakdown = {",
        f'        "{f1}": f1_pt,',
        f'        "{f2}": f2_pt,',
        f'        "{f3}": f3_pt,',
        f'        "{f4}": f4_pt,',
        "    }",
        "    return score, breakdown",
    ])
    return lines


class CoderAgent:
    """Stage 3: Generates a complete 9-file Clean Architecture FastAPI repository on disk."""

    def generate(
        self,
        bp: BlueprintSpec,
        prd: PRDSpec,
        arch: ArchitectureSpec,
        workspace_dir: Path,
        inject_fault_demo: bool = False,
    ) -> tuple[list[GeneratedFile], AgentStageTrace]:
        t0 = time.perf_counter()
        pkg = bp.package_slug
        entity = bp.entity
        metric_name = entity.primary_metric
        threshold = entity.high_threshold
        fields = entity.fields

        # 1. pyproject.toml
        pyproject_txt = f'''[build-system]
requires = ["hatchling>=1.25.0"]
build-backend = "hatchling.build"

[project]
name = "{pkg.replace("_", "-")}"
version = "0.1.0"
description = "{bp.tagline.replace('"', "'")}"
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
  "fastapi>=0.115.0",
  "uvicorn>=0.32.0",
  "pydantic>=2.10.0",
  "httpx>=0.27.0",
  "pytest>=8.3.0",
  "ruff>=0.8.0",
]

[tool.hatch.build.targets.wheel]
packages = ["src/{pkg}"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"]
ignore = ["E501"]
'''

        # 2. Dockerfile
        dockerfile_txt = f'''FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \\
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN adduser --disabled-password --gecos "" appuser

COPY pyproject.toml README.md ./
COPY src ./src
COPY tests ./tests

RUN pip install --no-cache-dir . && chown -R appuser:appuser /app

USER appuser
EXPOSE 8000

CMD ["uvicorn", "{pkg}.api:app", "--host", "0.0.0.0", "--port", "8000"]
'''

        # 3. .github/workflows/ci.yml
        ci_txt = f'''name: {bp.project_name} CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: |
          pip install -e .
          ruff check .
          pytest -v
'''

        # 4. README.md
        rules_md = "\n".join(f"- {r}" for r in bp.business_rules)
        stories_md = "\n".join(f"- {s}" for s in bp.user_stories)
        endpoints_md = "\n".join(
            f"- `{ep.method} {ep.path}` — {ep.summary}" for ep in prd.endpoints
        )
        readme_txt = f'''# {bp.project_name}

> {bp.tagline}

**Domain:** {bp.domain_category}
**Generated by:** AgentOps Software Factory (Planner -> Architect -> Coder -> Tester -> Reviewer -> Deployer)

## User Stories

{stories_md}

## Business Rules

{rules_md}

## REST API Endpoints

{endpoints_md}

## Local Quickstart

```bash
pip install -e .
ruff check .
pytest -v
uvicorn {pkg}.api:app --host 0.0.0.0 --port 8000
```

## Docker Build

```bash
docker build -t {pkg.replace("_", "-")}:latest .
docker run -p 8000:8000 {pkg.replace("_", "-")}:latest
```
'''

        # 5. src/<pkg>/__init__.py
        init_txt = f'''"""{bp.project_name}: {bp.tagline}."""

__all__ = ["__version__"]
__version__ = "0.1.0"
'''

        # 6. src/<pkg>/models.py
        field_lines: list[str] = []
        for f in fields:
            default_repr = repr(f.example)
            desc_clean = f.description.replace('"', "'")
            if f.field_type in {"float", "int"}:
                bounds = []
                if f.min_value is not None:
                    val = int(f.min_value) if f.field_type == "int" else f.min_value
                    bounds.append(f"ge={val}")
                if f.max_value is not None:
                    val = int(f.max_value) if f.field_type == "int" else f.max_value
                    bounds.append(f"le={val}")
                bound_str = ", ".join(bounds)
                if bound_str:
                    field_lines.append(
                        f'    {f.name}: {f.field_type} = Field(default={default_repr}, {bound_str}, description="{desc_clean}")'
                    )
                else:
                    field_lines.append(
                        f'    {f.name}: {f.field_type} = Field(default={default_repr}, description="{desc_clean}")'
                    )
            else:
                field_lines.append(
                    f'    {f.name}: {f.field_type} = Field(default={default_repr}, min_length=1, description="{desc_clean}")'
                )
        fields_block = "\n".join(field_lines)

        record_field_lines: list[str] = []
        for f in fields:
            record_field_lines.append(f"    {f.name}: {f.field_type}")
        record_fields_block = "\n".join(record_field_lines)

        models_txt = f'''"""Pydantic v2 domain contracts for {bp.project_name}."""

from __future__ import annotations

from pydantic import BaseModel, Field


class {entity.name}Input(BaseModel):
    """Validated input schema for creating and evaluating a {entity.name}."""

{fields_block}
    label: str = Field(default="Operator evaluation", description="Context note")


class {entity.name}Record(BaseModel):
    """Persisted and scored {entity.name} record."""

    record_id: str
{record_fields_block}
    label: str
    {metric_name}: float
    status: str
    recommendation: str
    factor_breakdown: dict[str, float]
    evaluated_at: str


class AnalyticsSummary(BaseModel):
    """Aggregated domain portfolio health and KPI summary."""

    project_name: str
    total_records: int
    escalated_count: int
    escalation_rate_pct: float
    avg_{metric_name}: float
    max_{metric_name}: float
    threshold: float


class SimulationRequest(BaseModel):
    """Stress-test simulation parameters."""

    intensity_multiplier: float = Field(default=1.4, ge=0.5, le=3.0)
    threshold: float = Field(default={threshold}, ge=10.0, le=95.0)


class SimulationResponse(BaseModel):
    """What-if simulation baseline vs stress outcome."""

    baseline_escalated: int
    simulated_escalated: int
    delta_escalated: int
    simulated_avg_score: float
    threshold_used: float
    intensity_multiplier: float
    policy_verdict: str
'''

        # 7. src/<pkg>/engine.py
        score_fn_lines = _render_score_function_body(bp, inject_fault_demo=inject_fault_demo)
        score_fn_txt = "\n".join(score_fn_lines)
        f1_name = fields[1].name
        f2_name = fields[2].name
        inverse_fields = {
            "spo2_pct",
            "systolic_bp",
            "units_on_hand",
            "margin_pct",
            "battery_soc_pct",
            "device_trust",
            "days_to_renewal",
            "seat_utilization_pct",
            "reliability_pct",
        }

        plain_field_dicts = [
            {
                "name": f.name,
                "field_type": f.field_type,
                "description": f.description,
                "unit": f.unit,
                "example": f.example,
            }
            for f in fields
        ]

        model_import_names = sorted([
            "AnalyticsSummary",
            f"{entity.name}Input",
            f"{entity.name}Record",
            "SimulationRequest",
            "SimulationResponse",
        ])
        sorted_models_import = ",\n    ".join(model_import_names)

        engine_txt = f'''"""Zero-COGS deterministic domain engine for {bp.project_name}."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from {pkg}.models import (
    {sorted_models_import},
)

PROJECT_NAME = {bp.project_name!r}
TAGLINE = {bp.tagline!r}
PRIMARY_METRIC = {metric_name!r}
METRIC_LABEL = {entity.metric_label!r}
HIGH_THRESHOLD = {threshold}
INVERSE_STRESS_FIELDS = {inverse_fields!r}

SEED_RECORDS: list[dict[str, object]] = {bp.seed_records!r}


{score_fn_txt}


def classify_decision(score: float, threshold: float = HIGH_THRESHOLD) -> tuple[str, str]:
    """Map numeric score to actionable operational status and recommendation."""
    if score >= threshold:
        return (
            "ESCALATE_HIGH",
            f"Score {{score}} >= {{threshold}}: trigger automated quarantine / priority intervention.",
        )
    if score >= threshold * 0.65:
        return (
            "WATCH_MEDIUM",
            f"Score {{score}} approaching limit {{threshold}}: attach telemetry watch flag.",
        )
    return (
        "NOMINAL_ALLOW",
        f"Score {{score}} within safe band (< {{threshold}}): auto-approve flow.",
    )


class DomainStore:
    """Deterministic in-memory repository with pre-seeded industry records."""

    def __init__(self) -> None:
        self._records: list[{entity.name}Record] = []
        for raw in SEED_RECORDS:
            payload = {entity.name}Input(**raw)  # type: ignore[arg-type]
            self.evaluate_and_store(payload)

    def evaluate_and_store(self, payload: {entity.name}Input) -> {entity.name}Record:
        """Evaluate an input payload and persist the scored record."""
        score, breakdown = compute_domain_score(payload)
        status, recommendation = classify_decision(score)
        record = {entity.name}Record(
            record_id=f"rec_{{uuid.uuid4().hex[:8]}}",
            **payload.model_dump(),
            {metric_name}=score,
            status=status,
            recommendation=recommendation,
            factor_breakdown=breakdown,
            evaluated_at=datetime.now(UTC).isoformat(),
        )
        self._records.insert(0, record)
        return record

    def list_records(self) -> list[{entity.name}Record]:
        """Return evaluated records sorted newest-first."""
        return list(self._records)

    def compute_analytics(self) -> AnalyticsSummary:
        """Aggregate domain KPIs across stored records."""
        total = len(self._records)
        if total == 0:
            return AnalyticsSummary(
                project_name=PROJECT_NAME,
                total_records=0,
                escalated_count=0,
                escalation_rate_pct=0.0,
                avg_{metric_name}=0.0,
                max_{metric_name}=0.0,
                threshold=HIGH_THRESHOLD,
            )
        scores = [r.{metric_name} for r in self._records]
        escalated = sum(1 for s in scores if s >= HIGH_THRESHOLD)
        return AnalyticsSummary(
            project_name=PROJECT_NAME,
            total_records=total,
            escalated_count=escalated,
            escalation_rate_pct=round((escalated / total) * 100.0, 1),
            avg_{metric_name}=round(sum(scores) / total, 2),
            max_{metric_name}=round(max(scores), 2),
            threshold=HIGH_THRESHOLD,
        )

    def run_simulation(self, sim: SimulationRequest) -> SimulationResponse:
        """Re-score stored inputs under stress multiplier and candidate policy threshold."""
        baseline_esc = sum(1 for r in self._records if r.{metric_name} >= HIGH_THRESHOLD)
        sim_scores: list[float] = []
        for r in self._records:
            scaled_data = r.model_dump(
                include={{{fields[0].name!r}, {f1_name!r}, {f2_name!r}, {fields[3].name!r}, {fields[4].name!r}, "label"}}
            )
            for key in ({f1_name!r}, {f2_name!r}):
                val = scaled_data[key]
                factor = (1.0 / sim.intensity_multiplier) if key in INVERSE_STRESS_FIELDS else sim.intensity_multiplier
                if isinstance(val, int):
                    scaled_data[key] = max(0, round(val * factor))
                else:
                    scaled_data[key] = round(max(0.0, float(val) * factor), 2)
            for pf in {plain_field_dicts!r}:
                if pf.get("unit") == "%" and pf["name"] in scaled_data:
                    scaled_data[pf["name"]] = min(100.0, float(scaled_data[pf["name"]]))
            candidate = {entity.name}Input.model_construct(**scaled_data)
            s, _ = compute_domain_score(candidate)
            sim_scores.append(s)
        sim_esc = sum(1 for s in sim_scores if s >= sim.threshold)
        avg_sim = round(sum(sim_scores) / max(len(sim_scores), 1), 2)
        verdict = (
            "POLICY_STRESS_ELEVATED"
            if sim_esc > baseline_esc
            else "POLICY_RESILIENT"
        )
        return SimulationResponse(
            baseline_escalated=baseline_esc,
            simulated_escalated=sim_esc,
            delta_escalated=sim_esc - baseline_esc,
            simulated_avg_score=avg_sim,
            threshold_used=sim.threshold,
            intensity_multiplier=sim.intensity_multiplier,
            policy_verdict=verdict,
        )
'''

        # 8. src/<pkg>/api.py — FastAPI backend + embedded live interactive HTML5 dashboard
        field_meta_json = repr(plain_field_dicts)
        sim_presets_json = repr(bp.simulation_presets)
        accent = bp.accent_color
        html_template = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>__PROJECT_NAME__ — Live Microservice</title>
<style>
  :root { --bg:#090d16; --panel:#111827; --border:#1f2937; --text:#f3f4f6; --muted:#9ca3af; --accent:__ACCENT__; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:Inter,system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--text); padding:18px; }
  .hdr { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; border-bottom:1px solid var(--border); padding-bottom:14px; margin-bottom:16px; }
  .badge { background:rgba(99,102,241,0.16); color:#c7d2fe; border:1px solid var(--accent); padding:4px 10px; border-radius:999px; font-size:12px; font-weight:600; }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:12px; margin-bottom:16px; }
  .card { background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:14px; }
  .kpi-val { font-size:24px; font-weight:700; margin-top:4px; }
  .kpi-lbl { font-size:12px; color:var(--muted); text-transform:uppercase; letter-spacing:.04em; }
  .grid { display:grid; grid-template-columns:340px 1fr; gap:16px; }
  @media (max-width:860px) { .grid { grid-template-columns:1fr; } }
  label { display:block; font-size:12px; color:var(--muted); margin-top:10px; margin-bottom:4px; }
  input { width:100%; background:#0b1220; border:1px solid #374151; color:#fff; padding:8px 10px; border-radius:8px; font-size:13px; }
  button { margin-top:12px; width:100%; background:var(--accent); color:#fff; border:none; padding:10px 12px; border-radius:8px; font-weight:600; cursor:pointer; }
  button.sec { background:#1f2937; margin-top:8px; }
  table { width:100%; border-collapse:collapse; font-size:13px; }
  th, td { text-align:left; padding:9px 8px; border-bottom:1px solid var(--border); }
  th { color:var(--muted); font-size:11px; text-transform:uppercase; }
  .pill { padding:3px 8px; border-radius:999px; font-size:11px; font-weight:600; }
  .ESCALATE_HIGH { background:rgba(239,68,68,.18); color:#fca5a5; }
  .WATCH_MEDIUM { background:rgba(245,158,11,.18); color:#fcd34d; }
  .NOMINAL_ALLOW { background:rgba(16,185,129,.18); color:#6ee7b7; }
</style>
</head>
<body>
  <div class="hdr">
    <div>
      <div style="font-size:20px;font-weight:700;">__PROJECT_NAME__</div>
      <div style="font-size:13px;color:var(--muted);">__TAGLINE__</div>
    </div>
    <span class="badge">Live FastAPI Runtime • Threshold __THRESHOLD__</span>
  </div>
  <div class="kpis" id="kpis"></div>
  <div class="grid">
    <div class="card">
      <div style="font-weight:700;margin-bottom:6px;">Ingest &amp; Score New Record</div>
      <form id="createForm"></form>
      <div style="margin-top:14px;border-top:1px solid var(--border);padding-top:12px;">
        <div style="font-weight:700;margin-bottom:6px;">Policy Stress Simulator</div>
        <button type="button" class="sec" onclick="runSim(1.45, __THRESHOLD__)">Run 1.45x Peak Stress Test</button>
        <pre id="simOut" style="font-size:11px;color:#93c5fd;white-space:pre-wrap;margin-top:8px;"></pre>
      </div>
    </div>
    <div class="card" style="overflow-x:auto;">
      <div style="font-weight:700;margin-bottom:10px;">Live Evaluated Records</div>
      <table>
        <thead><tr id="tblHead"></tr></thead>
        <tbody id="tblBody"></tbody>
      </table>
    </div>
  </div>
<script>
let META = null;
async function apiCall(path, method = "GET", payload = null) {
  if (window.__FACTORY_PROXY_URL) {
    const r = await fetch(window.__FACTORY_PROXY_URL, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ method, path, payload })
    });
    const wrapped = await r.json();
    return wrapped.response;
  }
  const opts = { method, headers: { "Content-Type": "application/json" } };
  if (payload !== null) opts.body = JSON.stringify(payload);
  const res = await fetch(path, opts);
  return await res.json();
}
async function boot() {
  META = await apiCall("/api/meta");
  const form = document.getElementById("createForm");
  form.innerHTML = META.fields.map(f => {
    const step = f.field_type === "float" ? "step='any'" : "";
    const typ = f.field_type === "str" ? "text" : "number";
    return `<label>${f.name} (${f.unit || f.field_type})</label><input name="${f.name}" type="${typ}" ${step} value="${f.example}" required/>`;
  }).join("") + `<label>label</label><input name="label" value="Interactive console check"/><button type="submit">Score &amp; Persist Record</button>`;
  form.onsubmit = async (e) => {
    e.preventDefault();
    const fd = new FormData(form);
    const body = { label: fd.get("label") };
    for (const f of META.fields) {
      const v = fd.get(f.name);
      body[f.name] = f.field_type === "int" ? parseInt(v, 10) : (f.field_type === "float" ? parseFloat(v) : String(v));
    }
    await apiCall("/api/items", "POST", body);
    await refresh();
  };
  await refresh();
}
async function refresh() {
  const [items, kpis] = await Promise.all([apiCall("/api/items"), apiCall("/api/analytics")]);
  document.getElementById("kpis").innerHTML = `
    <div class="card"><div class="kpi-lbl">Total Records</div><div class="kpi-val">${kpis.total_records}</div></div>
    <div class="card"><div class="kpi-lbl">Escalated</div><div class="kpi-val" style="color:#f87171">${kpis.escalated_count} (${kpis.escalation_rate_pct}%)</div></div>
    <div class="card"><div class="kpi-lbl">Avg Score</div><div class="kpi-val">${kpis["avg_" + META.primary_metric]}</div></div>
    <div class="card"><div class="kpi-lbl">Peak Score</div><div class="kpi-val">${kpis["max_" + META.primary_metric]}</div></div>
  `;
  const idField = META.fields[0].name;
  document.getElementById("tblHead").innerHTML = `<th>${idField}</th><th>${META.primary_metric}</th><th>Status</th><th>Note</th>`;
  document.getElementById("tblBody").innerHTML = items.map(r => `
    <tr>
      <td><code>${r[idField]}</code></td>
      <td><b>${r[META.primary_metric]}</b></td>
      <td><span class="pill ${r.status}">${r.status}</span></td>
      <td style="color:var(--muted)">${r.label}</td>
    </tr>
  `).join("");
}
async function runSim(mult, thresh) {
  const res = await apiCall("/api/simulate", "POST", { intensity_multiplier: mult, threshold: thresh });
  document.getElementById("simOut").textContent = JSON.stringify(res, null, 2);
}
boot();
</script>
</body>
</html>'''
        rendered_html = (
            html_template
            .replace("__PROJECT_NAME__", bp.project_name)
            .replace("__TAGLINE__", bp.tagline)
            .replace("__THRESHOLD__", str(threshold))
            .replace("__ACCENT__", accent)
        )

        api_txt = f'''"""FastAPI service and interactive web console for {bp.project_name}."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from {pkg}.engine import (
    HIGH_THRESHOLD,
    METRIC_LABEL,
    PRIMARY_METRIC,
    PROJECT_NAME,
    TAGLINE,
    DomainStore,
)
from {pkg}.models import (
    {sorted_models_import},
)

app = FastAPI(title=PROJECT_NAME, description=TAGLINE, version="0.1.0")
STORE = DomainStore()
FIELD_META = {field_meta_json}
SIM_PRESETS = {sim_presets_json}
UI_HTML = {rendered_html!r}


@app.get("/health")
def health() -> dict[str, object]:
    """Service liveness and readiness probe."""
    return {{
        "status": "ok",
        "service": PROJECT_NAME,
        "version": "0.1.0",
        "records": len(STORE.list_records()),
        "primary_metric": PRIMARY_METRIC,
    }}


@app.get("/api/meta")
def get_meta() -> dict[str, object]:
    """Return domain metadata for dynamic client rendering."""
    return {{
        "project_name": PROJECT_NAME,
        "tagline": TAGLINE,
        "primary_metric": PRIMARY_METRIC,
        "metric_label": METRIC_LABEL,
        "threshold": HIGH_THRESHOLD,
        "fields": FIELD_META,
        "simulation_presets": SIM_PRESETS,
    }}


@app.get("/api/items", response_model=list[{entity.name}Record])
def list_items() -> list[{entity.name}Record]:
    """List all scored domain records."""
    return STORE.list_records()


@app.post("/api/items", response_model={entity.name}Record)
def create_item(payload: {entity.name}Input) -> {entity.name}Record:
    """Ingest and score a new domain record."""
    return STORE.evaluate_and_store(payload)


@app.get("/api/analytics", response_model=AnalyticsSummary)
def get_analytics() -> AnalyticsSummary:
    """Compute portfolio analytics across stored records."""
    return STORE.compute_analytics()


@app.post("/api/simulate", response_model=SimulationResponse)
def simulate(req: SimulationRequest) -> SimulationResponse:
    """Run policy stress-test simulation."""
    return STORE.run_simulation(req)


@app.get("/", response_class=HTMLResponse)
def web_dashboard() -> str:
    """Serve live domain UI tailored to {bp.project_name}."""
    return UI_HTML
'''

        # 9. tests/test_app.py
        high_seed = bp.seed_records[0]
        low_seed = bp.seed_records[1]
        test_txt = f'''"""Automated pytest suite verifying {bp.project_name} API & domain invariants."""

from __future__ import annotations

from fastapi.testclient import TestClient

from {pkg}.api import app
from {pkg}.engine import HIGH_THRESHOLD, compute_domain_score
from {pkg}.models import {entity.name}Input

client = TestClient(app)


def test_health_endpoint() -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["records"] >= 2


def test_seeded_records_available() -> None:
    resp = client.get("/api/items")
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) >= 2
    assert "{metric_name}" in items[0]


def test_domain_score_invariants() -> None:
    high_case = {entity.name}Input(**{high_seed!r})
    low_case = {entity.name}Input(**{low_seed!r})
    high_score, high_parts = compute_domain_score(high_case)
    low_score, _ = compute_domain_score(low_case)
    assert high_score >= HIGH_THRESHOLD, f"Expected high risk >= {{HIGH_THRESHOLD}}, got {{high_score}}"
    assert low_score < HIGH_THRESHOLD, f"Expected low risk < {{HIGH_THRESHOLD}}, got {{low_score}}"
    assert len(high_parts) == 4


def test_create_item_endpoint() -> None:
    payload = {high_seed!r}
    resp = client.post("/api/items", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["{metric_name}"] >= HIGH_THRESHOLD
    assert body["status"] == "ESCALATE_HIGH"


def test_analytics_endpoint() -> None:
    resp = client.get("/api/analytics")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_records"] >= 2
    assert 0.0 <= data["escalation_rate_pct"] <= 100.0


def test_simulation_endpoint() -> None:
    resp = client.post("/api/simulate", json={{"intensity_multiplier": 1.45, "threshold": HIGH_THRESHOLD}})
    assert resp.status_code == 200
    sim = resp.json()
    assert sim["simulated_escalated"] >= sim["baseline_escalated"]
'''

        raw_files = [
            ("pyproject.toml", "toml", "Build metadata, ruff & pytest configuration", pyproject_txt),
            ("Dockerfile", "dockerfile", "Non-root python:3.12-slim container manifest", dockerfile_txt),
            (".github/workflows/ci.yml", "yaml", "GitHub Actions CI (ruff + pytest)", ci_txt),
            ("README.md", "markdown", "Architecture docs, business rules & API guide", readme_txt),
            (f"src/{pkg}/__init__.py", "python", "Package initializer", init_txt),
            (f"src/{pkg}/models.py", "python", "Pydantic v2 domain models & validation", models_txt),
            (f"src/{pkg}/engine.py", "python", "Zero-COGS deterministic business & simulation engine", engine_txt),
            (f"src/{pkg}/api.py", "python", "FastAPI REST gateway + live HTML5 UI console", api_txt),
            ("tests/test_app.py", "python", "6 automated FastAPI & invariant pytest specs", test_txt),
        ]

        generated_files: list[GeneratedFile] = []
        for rel_path, lang, desc, content in raw_files:
            full_path = workspace_dir / rel_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            normalized = content.rstrip() + "\n"
            full_path.write_text(normalized, encoding="utf-8")
            generated_files.append(_make_generated_file(rel_path, lang, desc, normalized))

        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        total_loc = sum(f.lines_of_code for f in generated_files)
        trace = AgentStageTrace(
            stage_id="coder",
            agent_name="CoderAgent",
            role="Full-Stack Python & FastAPI Code Synthesizer",
            status="COMPLETED",
            duration_ms=duration_ms,
            summary=(
                f"Generated {len(generated_files)} files ({total_loc} LOC) in workspace `{workspace_dir.name}`"
                + (" with injected fault for repair demo." if inject_fault_demo else ".")
            ),
            artifacts_produced=[f.path for f in generated_files],
        )
        return generated_files, trace


class TesterAgent:
    """Stage 4: Runs real subprocess pytest + ruff and performs autonomous self-healing repair."""

    def verify_and_heal(
        self,
        workspace_dir: Path,
        package_slug: str,
        generated_files: list[GeneratedFile],
    ) -> tuple[TestExecutionReport, list[GeneratedFile], AgentStageTrace]:
        t0 = time.perf_counter()
        healing_events: list[HealingEvent] = []

        first_run = run_sandbox_checks(workspace_dir)
        current_run = first_run
        files_map = {f.path: f for f in generated_files}

        if not first_run["passed"]:
            # Attempt up to 2 self-healing iterations
            engine_rel = f"src/{package_slug}/engine.py"
            engine_disk = workspace_dir / engine_rel
            if engine_disk.exists():
                before_text = engine_disk.read_text(encoding="utf-8")
                patched_text = before_text
                fault_desc = "Assertion failure detected in sandbox pytest run"
                fix_desc = "Restored positive clamping polarity in compute_domain_score"

                if "# FAULT_DEMO:" in before_text or "-raw_score" in before_text:
                    patched_text = before_text.replace(
                        "score = round(max(0.0, min(100.0, -raw_score)), 2)  # FAULT_DEMO: inverted sign",
                        "score = round(max(0.0, min(100.0, raw_score)), 2)",
                    ).replace("-raw_score", "raw_score")
                    fault_desc = "Inverted Score Polarity (-raw_score clamped to 0.0)"
                    fix_desc = "Removed faulty negation `-raw_score` -> `raw_score` in `compute_domain_score`"

                if patched_text != before_text:
                    diff_lines = list(
                        difflib.unified_diff(
                            before_text.splitlines(),
                            patched_text.splitlines(),
                            fromfile=f"a/{engine_rel}",
                            tofile=f"b/{engine_rel}",
                            lineterm="",
                        )
                    )
                    engine_disk.write_text(patched_text, encoding="utf-8")
                    files_map[engine_rel] = _make_generated_file(
                        engine_rel,
                        "python",
                        files_map[engine_rel].description,
                        patched_text,
                    )
                    err_lines = [
                        ln
                        for ln in first_run["pytest_stdout"].splitlines()
                        if "AssertionError" in ln or "FAILED" in ln
                    ]
                    healing_events.append(
                        HealingEvent(
                            iteration=1,
                            fault_type=fault_desc,
                            file_path=engine_rel,
                            error_snippet="\n".join(err_lines[:4]) or first_run["pytest_stdout"][-300:],
                            fix_applied=fix_desc,
                            diff_preview="\n".join(diff_lines),
                        )
                    )
                    current_run = run_sandbox_checks(workspace_dir)

        updated_files = [files_map[f.path] for f in generated_files]
        report = TestExecutionReport(
            passed=current_run["passed"],
            total_tests=current_run["total_tests"],
            passed_tests=current_run["passed_tests"],
            failed_tests=current_run["failed_tests"],
            ruff_clean=current_run["ruff_clean"],
            duration_ms=current_run["duration_ms"],
            pytest_stdout=current_run["pytest_stdout"],
            ruff_stdout=current_run["ruff_stdout"],
            self_healed=len(healing_events) > 0 and current_run["passed"],
            healing_events=healing_events,
        )
        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        heal_note = (
            f" Self-healed {len(healing_events)} fault and verified 100% green!"
            if report.self_healed
            else ""
        )
        trace = AgentStageTrace(
            stage_id="tester",
            agent_name="TesterAgent",
            role="Sandboxed Pytest & Autonomous Self-Healing Engineer",
            status="COMPLETED" if report.passed else "WARNING",
            duration_ms=duration_ms,
            summary=(
                f"Executed subprocess ruff + pytest: {report.passed_tests}/{report.total_tests} passed "
                f"(ruff_clean={report.ruff_clean}).{heal_note}"
            ),
            artifacts_produced=["PytestReport", "RuffReport"]
            + (["SelfHealUnifiedDiff"] if report.self_healed else []),
        )
        return report, updated_files, trace


def audit_python_sources(py_sources: dict[str, str], dockerfile_text: str, test_passed: bool, ruff_clean: bool) -> ReadinessScorecard:
    """Pure AST security, type-coverage, docstring, and container readiness audit."""
    dangerous_calls = {"eval", "exec", "compile", "__import__"}
    findings: list[SecurityFinding] = []

    ast_violations: list[str] = []
    secret_hits: list[str] = []
    total_funcs = 0
    typed_funcs = 0
    documented_nodes = 0
    doc_candidates = 0

    secret_regex = re.compile(r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z\-_]{20,})")

    for path, src in py_sources.items():
        if secret_regex.search(src):
            secret_hits.append(path)
        try:
            tree = ast.parse(src)
        except SyntaxError as exc:
            ast_violations.append(f"{path}: SyntaxError {exc.msg}")
            continue

        doc_candidates += 1
        if ast.get_docstring(tree):
            documented_nodes += 1

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in dangerous_calls:
                    ast_violations.append(f"{path}:{node.lineno} calls dangerous `{node.func.id}()`")
                elif isinstance(node.func, ast.Attribute):
                    if node.func.attr == "system" and isinstance(node.func.value, ast.Name) and node.func.value.id == "os":
                        ast_violations.append(f"{path}:{node.lineno} calls `os.system()`")
                    if node.func.attr in {"Popen", "run"}:
                        for kw in node.keywords:
                            if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                                ast_violations.append(f"{path}:{node.lineno} uses `shell=True`")
            elif isinstance(node, ast.FunctionDef):
                if "tests/" not in path:
                    total_funcs += 1
                    has_ret = node.returns is not None
                    args = [a for a in node.args.args if a.arg not in {"self", "cls"}]
                    all_typed = all(a.annotation is not None for a in args) and has_ret
                    if all_typed:
                        typed_funcs += 1
                    doc_candidates += 1
                    if ast.get_docstring(node):
                        documented_nodes += 1

    # Rule 1: AST Dangerous Call Scan
    if ast_violations:
        findings.append(
            SecurityFinding(
                rule_id="SEC-AST-01",
                severity="CRITICAL",
                category="AST Code Execution Guard",
                status="FAIL",
                detail="; ".join(ast_violations),
            )
        )
    else:
        findings.append(
            SecurityFinding(
                rule_id="SEC-AST-01",
                severity="HIGH",
                category="AST Code Execution Guard",
                status="PASS",
                detail="Zero dynamic eval/exec/os.system/shell=True primitives across all Python modules.",
            )
        )

    # Rule 2: Hardcoded Secrets
    if secret_hits:
        findings.append(
            SecurityFinding(
                rule_id="SEC-KEY-02",
                severity="CRITICAL",
                category="Secrets & Credential Leak Scan",
                status="FAIL",
                detail=f"Potential API secret found in: {', '.join(secret_hits)}",
            )
        )
    else:
        findings.append(
            SecurityFinding(
                rule_id="SEC-KEY-02",
                severity="HIGH",
                category="Secrets & Credential Leak Scan",
                status="PASS",
                detail="Zero hardcoded API tokens or cloud credentials detected.",
            )
        )

    # Rule 3: Type coverage
    type_pct = round((typed_funcs / total_funcs) * 100.0, 1) if total_funcs else 100.0
    findings.append(
        SecurityFinding(
            rule_id="QUA-TYPE-03",
            severity="MEDIUM",
            category="Python 3.12 Type Safety",
            status="PASS" if type_pct >= 85.0 else "WARN",
            detail=f"{type_pct}% of service functions carry complete parameter & return annotations.",
        )
    )

    # Rule 4: Container Hardening
    has_non_root = "USER appuser" in dockerfile_text or "USER " in dockerfile_text
    has_slim = "-slim" in dockerfile_text or "alpine" in dockerfile_text
    findings.append(
        SecurityFinding(
            rule_id="OPS-DKR-04",
            severity="MEDIUM",
            category="Docker Container Hardening",
            status="PASS" if (has_non_root and has_slim) else "WARN",
            detail="Dockerfile uses slim base image and drops root privileges (`USER appuser`)."
            if (has_non_root and has_slim)
            else "Consider slim base image and non-root USER in Dockerfile.",
        )
    )

    # Rule 5: Subprocess CI Gate
    findings.append(
        SecurityFinding(
            rule_id="TST-CI-05",
            severity="HIGH",
            category="Sandboxed Test & Lint Gate",
            status="PASS" if (test_passed and ruff_clean) else "FAIL",
            detail="100% pytest specs pass with 0 ruff lint errors."
            if (test_passed and ruff_clean)
            else f"Test/Lint gate failed (test_passed={test_passed}, ruff_clean={ruff_clean}).",
        )
    )

    security_score = 100
    if ast_violations:
        security_score -= 45
    if secret_hits:
        security_score -= 40
    if not (has_non_root and has_slim):
        security_score -= 5
    security_score = max(0, security_score)

    test_score = 100 if (test_passed and ruff_clean) else (65 if test_passed else 25)
    doc_score = round((documented_nodes / max(doc_candidates, 1)) * 100)
    overall = round(
        0.40 * security_score + 0.35 * test_score + 0.15 * type_pct + 0.10 * doc_score
    )
    overall = max(0, min(100, overall))

    if overall >= 95:
        grade = "A+"
    elif overall >= 88:
        grade = "A"
    elif overall >= 75:
        grade = "B"
    else:
        grade = "C"

    approved = (not ast_violations) and (not secret_hits) and test_passed and overall >= 85
    return ReadinessScorecard(
        overall_score=overall,
        grade=grade,
        security_score=security_score,
        test_score=test_score,
        type_coverage_pct=type_pct,
        doc_score=doc_score,
        findings=findings,
        release_approved=approved,
    )


class ReviewerAgent:
    """Stage 5: Performs AST static analysis, security auditing, and release gating."""

    def review(
        self,
        workspace_dir: Path,
        test_report: TestExecutionReport,
    ) -> tuple[ReadinessScorecard, AgentStageTrace]:
        t0 = time.perf_counter()
        py_sources: dict[str, str] = {}
        for py_file in sorted(workspace_dir.rglob("*.py")):
            rel = str(py_file.relative_to(workspace_dir))
            py_sources[rel] = py_file.read_text(encoding="utf-8")

        docker_path = workspace_dir / "Dockerfile"
        docker_txt = docker_path.read_text(encoding="utf-8") if docker_path.exists() else ""

        scorecard = audit_python_sources(
            py_sources=py_sources,
            dockerfile_text=docker_txt,
            test_passed=test_report.passed,
            ruff_clean=test_report.ruff_clean,
        )
        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        trace = AgentStageTrace(
            stage_id="reviewer",
            agent_name="ReviewerAgent",
            role="AST Security & Production Readiness Gate",
            status="COMPLETED" if scorecard.release_approved else "WARNING",
            duration_ms=duration_ms,
            summary=(
                f"AST audit scored {scorecard.overall_score}/100 ({scorecard.grade}), "
                f"type_coverage={scorecard.type_coverage_pct}%, release_approved={scorecard.release_approved}."
            ),
            artifacts_produced=["ReadinessScorecard", "ASTSecurityReport"],
        )
        return scorecard, trace


class DeployerAgent:
    """Stage 6: Packages verified repository into a downloadable .zip archive and prepares live runtime."""

    def package(
        self,
        build_id: str,
        package_slug: str,
        workspace_dir: Path,
        files: list[GeneratedFile],
    ) -> tuple[Path, AgentStageTrace]:
        t0 = time.perf_counter()
        reports_dir = get_reports_dir()
        zip_path = reports_dir / f"{build_id}_{package_slug}.zip"
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for gf in files:
                disk_file = workspace_dir / gf.path
                if disk_file.exists():
                    zf.write(disk_file, arcname=f"{package_slug}/{gf.path}")

        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        size_kb = round(zip_path.stat().st_size / 1024.0, 1)
        trace = AgentStageTrace(
            stage_id="deployer",
            agent_name="DeployerAgent",
            role="Repository Packager & Live Preview Provisioner",
            status="COMPLETED",
            duration_ms=duration_ms,
            summary=(
                f"Bundled {len(files)}-file repository ({size_kb} KB) to `{zip_path.name}` "
                "and mounted live interactive TestClient preview."
            ),
            artifacts_produced=[zip_path.name, "LivePreviewRoute"],
        )
        return zip_path, trace


class SoftwareFactoryOrchestrator:
    """Coordinates all 6 autonomous agents plus live workspace management."""

    def __init__(self) -> None:
        self.planner = PlannerAgent()
        self.architect = ArchitectAgent()
        self.coder = CoderAgent()
        self.tester = TesterAgent()
        self.reviewer = ReviewerAgent()
        self.deployer = DeployerAgent()
        self._builds: dict[str, FactoryBuildResult] = {}
        self._workspaces: dict[str, Path] = {}
        self._zips: dict[str, Path] = {}
        self._order: list[str] = []

    def run_build(self, request: FactoryBuildRequest) -> FactoryBuildResult:
        total_t0 = time.perf_counter()
        build_id = f"bld_{uuid.uuid4().hex[:8]}"
        workspace_dir = get_workspaces_dir() / build_id
        workspace_dir.mkdir(parents=True, exist_ok=True)

        bp, prd, st_plan = self.planner.plan(request)
        arch, st_arch = self.architect.design(prd)
        files, st_code = self.coder.generate(
            bp=bp,
            prd=prd,
            arch=arch,
            workspace_dir=workspace_dir,
            inject_fault_demo=request.inject_fault_demo,
        )
        test_report, files, st_test = self.tester.verify_and_heal(
            workspace_dir=workspace_dir,
            package_slug=prd.package_slug,
            generated_files=files,
        )
        scorecard, st_review = self.reviewer.review(
            workspace_dir=workspace_dir,
            test_report=test_report,
        )
        zip_path, st_deploy = self.deployer.package(
            build_id=build_id,
            package_slug=prd.package_slug,
            workspace_dir=workspace_dir,
            files=files,
        )

        total_loc = sum(f.lines_of_code for f in files)
        total_duration_ms = round((time.perf_counter() - total_t0) * 1000.0, 2)
        eng_hours_saved = round(max(4.5, total_loc / 55.0), 1)
        cloud_cost_saved = round(eng_hours_saved * 110.0, 2)

        result = FactoryBuildResult(
            build_id=build_id,
            created_at=datetime.now(UTC).isoformat(),
            request=request,
            prd=prd,
            architecture=arch,
            files=files,
            test_report=test_report,
            scorecard=scorecard,
            stages=[st_plan, st_arch, st_code, st_test, st_review, st_deploy],
            zip_download_url=f"/api/builds/{build_id}/download",
            live_preview_url=f"/api/builds/{build_id}/preview",
            total_loc=total_loc,
            total_duration_ms=total_duration_ms,
            estimated_cloud_cost_saved_usd=cloud_cost_saved,
            estimated_eng_hours_saved=eng_hours_saved,
        )
        self._builds[build_id] = result
        self._workspaces[build_id] = workspace_dir
        self._zips[build_id] = zip_path
        self._order.insert(0, build_id)
        return result

    def list_builds(self) -> list[FactoryBuildResult]:
        return [self._builds[bid] for bid in self._order if bid in self._builds]

    def get_build(self, build_id: str) -> FactoryBuildResult | None:
        return self._builds.get(build_id)

    def get_workspace(self, build_id: str) -> Path | None:
        return self._workspaces.get(build_id)

    def get_zip_path(self, build_id: str) -> Path | None:
        return self._zips.get(build_id)

    def edit_file_and_retest(self, build_id: str, rel_path: str, new_content: str) -> FactoryBuildResult:
        existing = self._builds.get(build_id)
        workspace_dir = self._workspaces.get(build_id)
        if not existing or not workspace_dir:
            raise KeyError(f"Unknown build_id: {build_id}")

        # Guard path traversal
        clean_rel = rel_path.lstrip("/").replace("..", "")
        target = (workspace_dir / clean_rel).resolve()
        if workspace_dir.resolve() not in target.parents and target != workspace_dir.resolve():
            raise ValueError("Invalid file path outside build workspace")

        target.parent.mkdir(parents=True, exist_ok=True)
        normalized = new_content.rstrip() + "\n"
        target.write_text(normalized, encoding="utf-8")

        raw_run = run_sandbox_checks(workspace_dir)
        new_test_report = TestExecutionReport(
            passed=raw_run["passed"],
            total_tests=raw_run["total_tests"],
            passed_tests=raw_run["passed_tests"],
            failed_tests=raw_run["failed_tests"],
            ruff_clean=raw_run["ruff_clean"],
            duration_ms=raw_run["duration_ms"],
            pytest_stdout=raw_run["pytest_stdout"],
            ruff_stdout=raw_run["ruff_stdout"],
            self_healed=existing.test_report.self_healed,
            healing_events=existing.test_report.healing_events,
        )
        new_scorecard, _ = self.reviewer.review(workspace_dir, new_test_report)

        updated_files: list[GeneratedFile] = []
        found = False
        for f in existing.files:
            if f.path == clean_rel:
                updated_files.append(_make_generated_file(clean_rel, f.language, f.description, normalized))
                found = True
            else:
                updated_files.append(f)
        if not found:
            lang = "python" if clean_rel.endswith(".py") else "text"
            updated_files.append(_make_generated_file(clean_rel, lang, "Custom edited file", normalized))

        zip_path, _ = self.deployer.package(
            build_id=build_id,
            package_slug=existing.prd.package_slug,
            workspace_dir=workspace_dir,
            files=updated_files,
        )
        self._zips[build_id] = zip_path

        updated = existing.model_copy(
            update={
                "files": updated_files,
                "test_report": new_test_report,
                "scorecard": new_scorecard,
                "total_loc": sum(f.lines_of_code for f in updated_files),
            }
        )
        self._builds[build_id] = updated
        return updated

    def try_endpoint(
        self,
        build_id: str,
        method: str = "GET",
        path: str = "/health",
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        existing = self._builds.get(build_id)
        workspace_dir = self._workspaces.get(build_id)
        if not existing or not workspace_dir:
            raise KeyError(f"Unknown build_id: {build_id}")
        return invoke_generated_endpoint(
            workspace_dir=workspace_dir,
            package_slug=existing.prd.package_slug,
            method=method,
            path=path,
            payload=payload,
        )


_ORCHESTRATOR = SoftwareFactoryOrchestrator()


def get_orchestrator() -> SoftwareFactoryOrchestrator:
    return _ORCHESTRATOR
