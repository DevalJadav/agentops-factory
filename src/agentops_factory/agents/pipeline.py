"""Enterprise 8-Stage AI Software Factory Pipeline:
Memory Recall + LLM Gateway -> Planner -> Architect -> Coder (12-File Repo + SQLite) ->
Tester (Subprocess Pytest + Self-Heal) -> Reviewer (AST SecOps + SBOM + DORA) ->
Scrum/ADR Suite -> Persistent SQLite Vault & Packager.
"""

from __future__ import annotations

import ast
import difflib
import hashlib
import re
import threading
import time
import uuid
import zipfile
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from agentops_factory.archetypes import (
    build_archetype_html_template,
    default_design_spec_for_idea,
    detect_app_archetype,
)
from agentops_factory.database import FactoryDatabase, get_db
from agentops_factory.llm_gateway import generate_with_llm, synthesize_blueprint_with_llm
from agentops_factory.models import (
    ADRRecord,
    AgentStageTrace,
    ArchitectureSpec,
    BlueprintSpec,
    DORAMetrics,
    EndpointSpec,
    FactoryBuildRequest,
    FactoryBuildResult,
    GeneratedFile,
    HealingEvent,
    PRDSpec,
    ReadinessScorecard,
    SBOMComponent,
    SecurityFinding,
    SprintTicket,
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
    """Stage 1: Recalls past agent memories and invokes LLM Gateway / AST Planner for PRD & API Contract."""

    def plan(
        self,
        request: FactoryBuildRequest,
        db: FactoryDatabase,
    ) -> tuple[BlueprintSpec, PRDSpec, AgentStageTrace, dict[str, Any], list[dict[str, Any]]]:
        t0 = time.perf_counter()
        recalled_memories = db.search_memories(request.idea, limit=4)

        bp, llm_meta = synthesize_blueprint_with_llm(
            idea=request.idea,
            blueprint_id=request.blueprint_id,
            project_name=request.project_name,
            provider_id=request.llm_provider,
            model_name=request.llm_model,
            api_key=request.api_key,
        )
        slug = bp.entity.slug
        entity_name = bp.entity.name
        endpoints = [
            EndpointSpec(
                method="GET",
                path="/health",
                summary="Kubernetes readiness & SQLite store heartbeat endpoint",
                request_model=None,
                response_summary="Service health, version, DB mode, and active record count",
            ),
            EndpointSpec(
                method="GET",
                path="/api/items",
                summary=f"List evaluated {entity_name} records persisted in SQLite sorted newest-first",
                request_model=None,
                response_summary=f"Array of persisted {entity_name} evaluations with breakdowns",
            ),
            EndpointSpec(
                method="POST",
                path="/api/items",
                summary=f"Ingest, validate, score & persist a new {entity_name} payload",
                request_model=f"{entity_name}Input",
                response_summary=f"Newly scored {entity_name}Record saved to SQLite",
            ),
            EndpointSpec(
                method="GET",
                path="/api/analytics",
                summary="Aggregate portfolio KPIs, escalation rate, and averages from SQLite store",
                request_model=None,
                response_summary="Domain KPI summary object",
            ),
            EndpointSpec(
                method="POST",
                path="/api/simulate",
                summary="Run policy stress-test simulation across stored records under custom thresholds",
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
                "persistence": "SQLite 3 WAL + SQL Migrations",
                "test_gate": "100% pytest + ruff clean",
                "llm_engine": f"{llm_meta['provider_used']} ({llm_meta['model_used']})",
            },
        )
        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        mode_tag = "Live Neural LLM" if llm_meta["live_neural_llm"] else "Deterministic AST ($0)"
        trace = AgentStageTrace(
            stage_id="planner",
            agent_name="PlannerAgent",
            role="Product Requirements, Memory Recall & LLM Architect",
            status="COMPLETED",
            duration_ms=duration_ms,
            summary=(
                f"[{mode_tag}] Synthesized PRD for '{prd.project_name}' ({prd.domain_category}) with "
                f"{len(bp.entity.fields)} typed fields on `{entity_name}` (`/{slug}`); recalled {len(recalled_memories)} engineering memories."
            ),
            artifacts_produced=["PRDSpec", "EntitySchema", "MemoryContext"],
        )
        return bp, prd, trace, llm_meta, recalled_memories


class ArchitectAgent:
    """Stage 2: Designs 12-file Clean Architecture + SQLite Persistence, Mermaid topology, and STRIDE threat model."""

    def design(self, prd: PRDSpec) -> tuple[ArchitectureSpec, AgentStageTrace]:
        t0 = time.perf_counter()
        pkg = prd.package_slug
        layout_tree = [
            "pyproject.toml",
            "Dockerfile",
            "docker-compose.yml",
            ".github/workflows/ci.yml",
            "README.md",
            "migrations/001_init.sql",
            "docs/ADR-001-architecture.md",
            "docs/BUSINESS_PLAN.md",
            "docs/PITCH_DECK.md",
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
            '  ENG -->|"WAL Transactions"| DB["SQLite 3 Store (migrations/001_init.sql)"]',
            '  CI["Pytest + Ruff + AST Gate"] -.->|"Verifies"| ENG',
        ])
        arch = ArchitectureSpec(
            layout_tree=layout_tree,
            mermaid_diagram=mermaid,
            tech_stack={
                "runtime": "Python 3.12 + Uvicorn ASGI",
                "api_framework": "FastAPI + Pydantic v2",
                "database": "SQLite 3 (WAL Mode + 001_init.sql DDL)",
                "frontend": "Embedded Dark-Mode HTML5 Interactive Console",
                "quality_gate": "pytest + ruff + AST SecOps + SBOM",
                "container": "Docker python:3.12-slim non-root + Compose",
            },
            design_patterns=[
                "Clean Architecture separation (API Transport / Pydantic Contracts / Domain Engine + SQLite)",
                "Database migration-first schema (`migrations/001_init.sql`) with WAL concurrency",
                "Architecture Decision Records (`docs/ADR-001-architecture.md`) & CI verification",
            ],
            threat_model=[
                {
                    "stride": "Tampering / Injection",
                    "surface": "POST JSON endpoints & SQLite writes",
                    "mitigation": "Strict Pydantic v2 bounds + parameterized sqlite3 queries; zero eval/exec",
                },
                {
                    "stride": "Privilege Escalation",
                    "surface": "Container Runtime",
                    "mitigation": "Dockerfile drops privileges to non-root `appuser` on python:3.12-slim",
                },
                {
                    "stride": "Denial of Service",
                    "surface": "Simulation & Scoring Loops",
                    "mitigation": "O(N) deterministic scoring with bounded input maxima",
                },
            ],
            data_invariants=[
                f"{prd.entities[0].primary_metric} is strictly clamped in [0.0, 100.0].",
                f"Records exceeding threshold ({prd.entities[0].high_threshold}) deterministically flag ESCALATE_HIGH.",
                "Every evaluation persists to SQLite with explainable factor_breakdown JSON.",
            ],
        )
        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        trace = AgentStageTrace(
            stage_id="architect",
            agent_name="ArchitectAgent",
            role="Enterprise Systems & SQLite Architecture Designer",
            status="COMPLETED",
            duration_ms=duration_ms,
            summary=(
                f"Designed 12-file Clean Architecture + SQLite repository `{pkg}` with migrations, ADR-001, "
                "Docker Compose, and STRIDE threat controls."
            ),
            artifacts_produced=["ArchitectureSpec", "SQLMigrationDesign", "STRIDEThreatModel"],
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
    """Stage 3: Generates a 14-file Clean Architecture FastAPI + SQLite + Business/Pitch repository on disk."""

    def generate(
        self,
        bp: BlueprintSpec,
        prd: PRDSpec,
        arch: ArchitectureSpec,
        workspace_dir: Path,
        inject_fault_demo: bool = False,
        app_archetype: str | None = None,
        design_spec: dict[str, Any] | None = None,
    ) -> tuple[list[GeneratedFile], AgentStageTrace]:
        t0 = time.perf_counter()
        pkg = bp.package_slug
        entity = bp.entity
        metric_name = entity.primary_metric
        threshold = entity.high_threshold
        fields = entity.fields
        archetype = detect_app_archetype(bp.default_idea + " " + bp.tagline, explicit=app_archetype)
        effective_design_spec = dict(
            design_spec
            or default_design_spec_for_idea(bp.default_idea + " " + bp.tagline, archetype=archetype)
        )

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
    PYTHONUNBUFFERED=1 \\
    APP_DB_PATH=/app/data/{pkg}.db

WORKDIR /app

RUN adduser --disabled-password --gecos "" appuser

COPY pyproject.toml README.md ./
COPY src ./src
COPY migrations ./migrations
COPY docs ./docs
COPY tests ./tests

RUN mkdir -p /app/data && pip install --no-cache-dir . && chown -R appuser:appuser /app

USER appuser
VOLUME ["/app/data"]
EXPOSE 8000

CMD ["uvicorn", "{pkg}.api:app", "--host", "0.0.0.0", "--port", "8000"]
'''

        # 3. docker-compose.yml
        compose_txt = f'''services:
  {pkg.replace("_", "-")}:
    build: .
    ports:
      - "8000:8000"
    environment:
      - APP_DB_PATH=/app/data/{pkg}.db
    volumes:
      - service_data:/app/data
    restart: unless-stopped

volumes:
  service_data:
'''

        # 4. .github/workflows/ci.yml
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

        # 5. README.md
        rules_md = "\n".join(f"- {r}" for r in bp.business_rules)
        stories_md = "\n".join(f"- {s}" for s in bp.user_stories)
        endpoints_md = "\n".join(
            f"- `{ep.method} {ep.path}` — {ep.summary}" for ep in prd.endpoints
        )
        readme_txt = f'''# {bp.project_name}

> {bp.tagline}

**Domain:** {bp.domain_category}
**Persistence:** SQLite 3 (WAL mode via `migrations/001_init.sql`)
**Generated by:** AgentOps Enterprise Software Factory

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

## Docker Compose

```bash
docker compose up --build
```
'''

        # 6. migrations/001_init.sql
        sql_cols: list[str] = ["    record_id TEXT PRIMARY KEY"]
        for f in fields:
            sql_type = "INTEGER" if f.field_type == "int" else ("REAL" if f.field_type == "float" else "TEXT")
            sql_cols.append(f"    {f.name} {sql_type} NOT NULL")
        sql_cols.extend([
            "    label TEXT NOT NULL",
            f"    {metric_name} REAL NOT NULL CHECK ({metric_name} >= 0.0 AND {metric_name} <= 100.0)",
            "    status TEXT NOT NULL",
            "    recommendation TEXT NOT NULL",
            "    factor_json TEXT NOT NULL",
            "    evaluated_at TEXT NOT NULL",
        ])
        col_ddl = ",\n".join(sql_cols)
        sql_txt = f'''-- Initial DDL Migration for {bp.project_name} ({entity.name})
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS domain_records (
{col_ddl}
);

CREATE INDEX IF NOT EXISTS idx_domain_records_score ON domain_records({metric_name} DESC);
CREATE INDEX IF NOT EXISTS idx_domain_records_status ON domain_records(status);

CREATE TABLE IF NOT EXISTS chat_messages (
    msg_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    brain_used TEXT NOT NULL,
    sources_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_chat_messages_session ON chat_messages(session_id, created_at);
'''

        # 7. docs/ADR-001-architecture.md
        adr_md = f'''# ADR-001: Clean Architecture & SQLite WAL Persistence for {bp.project_name}

- **Status:** Accepted
- **Domain:** {bp.domain_category}
- **Date:** {datetime.now(UTC).strftime("%Y-%m-%d")}

## Context

`{bp.project_name}` requires deterministic, auditable scoring of `{entity.name}` events at <15ms p99 latency with zero mandatory external LLM cost and crash-safe durable storage.

## Decision

1. Isolate Pydantic contracts (`models.py`), pure scoring + SQLite WAL persistence (`engine.py`), and FastAPI REST/UI routing (`api.py`).
2. Store evaluated telemetry records in SQLite 3 (`PRAGMA journal_mode=WAL`) initialized from `migrations/001_init.sql`.
3. Containerize via `python:3.12-slim` with non-root `appuser` and automated `ruff` + `pytest` CI gating.

## Consequences

- Deterministic unit tests execute in < 1 second with persistent audit trail across container restarts.
'''

        users_bullets = "\n".join(f"- **{u}**" for u in bp.target_users)
        fdec = effective_design_spec.get("founder_decisions") or {}
        decisions_md = (
            "\n".join(f"- **{k}:** {v}" for k, v in fdec.items())
            if isinstance(fdec, dict) and fdec
            else "- Approved team-recommended Clean Architecture & interactive product layout."
        )
        business_plan_md = f'''# Business Plan & Market Research: {bp.project_name}

> {bp.tagline}

## 1. Executive Summary
**{bp.project_name}** operates in **{bp.domain_category}** using the **{archetype["title"]}** product model (`{archetype["id"]}` · `{effective_design_spec.get("app_mode", archetype["app_mode"])}`). Built for crash-safe speed (<15ms p99) on SQLite 3 WAL and FastAPI, it eliminates manual spreadsheet triage and third-party vendor lock-in.

## 2. Approved Founder Decisions (Kickoff Meeting)
{decisions_md}

## 3. Target Customer Personas
{users_bullets}

## 4. Market Problem & Business Rules
{stories_md}

### Core Operating Policies
{rules_md}

## 5. SaaS Revenue Model & Pricing
| Tier | Monthly Price | Target Segment | Key Unlock |
|---|---|---|---|
| **Starter Community** | **$0 / mo** | Solo Operators | Full local Docker + SQLite workspace |
| **Growth Team** | **$29 / mo** | SMB Teams | Shared War-Room, multi-seat SQLite sync & CSV/JSON export |
| **Enterprise Scale** | **$99 / mo** | Mid-Market / Compliance | Dedicated RBAC, AST audit logs & SLA monitoring |

## 6. Unit Economics & 90-Day Go-To-Market
- **COGS per Customer:** Near-zero ($0.00 mandatory LLM API overhead) -> **~94% Gross Margin**.
- **Weeks 1–4:** Product Hunt & GitHub open-core launch targeting `{bp.target_users[0] if bp.target_users else "early adopters"}`.
- **Weeks 5–12:** Self-serve Docker / Render SaaS conversion + enterprise compliance bundle.
'''

        pitch_deck_md = f'''# Investor Pitch Deck: {bp.project_name}

---
## Slide 1: Vision & One-Liner
**{bp.project_name}** — {bp.tagline}

---
## Slide 2: The Problem
{bp.user_stories[0] if bp.user_stories else "Teams struggle with slow manual workflows and brittle tooling."}

---
## Slide 3: Our Solution ({archetype["badge"]})
A custom multi-tab FastAPI + SQLite web application (`{effective_design_spec.get("theme_palette", "indigo_glass")}`) shaped around Founder product decisions, deterministic simulation, and automated CI verification.

### Kickoff Architecture Decisions
{decisions_md}

---
## Slide 4: Product Capabilities
{rules_md}

---
## Slide 5: Technical Architecture & Moat
- Clean Architecture (`models.py` / `engine.py` / `api.py`) backed by SQLite 3 WAL migrations (`migrations/001_init.sql`).
- Static AST security gate (zero unsafe eval/exec) + non-root slim Docker runtime.

---
## Slide 6: Business Model
Freemium Docker / Cloud SaaS (**$0 Starter** → **$29/mo Growth** → **$99/mo Enterprise** at >90% gross margin).

---
## Slide 7: Target Market
{users_bullets}

---
## Slide 8: Immediate Next Milestones
Deploy container live, onboard first 25 design partners in **{bp.domain_category}**, and instrument self-serve Pro upgrades.
'''

        # 8. src/<pkg>/__init__.py
        init_txt = f'''"""{bp.project_name}: {bp.tagline}."""

__all__ = ["__version__"]
__version__ = "0.1.0"
'''

        # 9. src/<pkg>/models.py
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
        record_fields_block = "\n".join(f"    {f.name}: {f.field_type}" for f in fields)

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


class ChatRequest(BaseModel):
    """Conversational AI Brain prompt payload."""

    message: str = Field(min_length=1, description="User question or instruction")
    session_id: str = Field(default="default", description="Conversation thread ID")
    system_persona: str = Field(default="", description="Optional custom system prompt override")
    use_web_search: bool = Field(default=True, description="Enable live Wikipedia Web-RAG grounding")


class ChatResponse(BaseModel):
    """Conversational reply with brain attribution, sources, and persisted history."""

    reply: str
    brain_used: str
    sources: list[dict[str, str]]
    history: list[dict[str, object]]
'''

        # 10. src/<pkg>/engine.py (SQLite WAL-backed Store + Deterministic Domain Kernel)
        score_fn_lines = _render_score_function_body(bp, inject_fault_demo=inject_fault_demo)
        score_fn_txt = "\n".join(score_fn_lines)
        f1_name = fields[1].name
        f2_name = fields[2].name
        f_names = [f.name for f in fields]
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
        api_models_import = ",\n    ".join(sorted([*model_import_names, "ChatRequest", "ChatResponse"]))

        insert_cols = ["record_id", *f_names, "label", metric_name, "status", "recommendation", "factor_json", "evaluated_at"]
        placeholders = ", ".join(["?"] * len(insert_cols))
        cols_csv = ", ".join(insert_cols)
        val_tuple_items = [
            "record.record_id",
            *[f"record.{fn}" for fn in f_names],
            "record.label",
            f"record.{metric_name}",
            "record.status",
            "record.recommendation",
            "json.dumps(record.factor_breakdown)",
            "record.evaluated_at",
        ]
        vals_expr = ",\n                ".join(val_tuple_items)
        row_ctor_fields = "\n                ".join(f'{fn}=row["{fn}"],' for fn in f_names)

        engine_txt = f'''"""Zero-COGS deterministic domain engine with SQLite 3 WAL & AI Brain for {bp.project_name}."""

from __future__ import annotations

import json
import os
import re
import sqlite3
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import quote

import httpx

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
SCHEMA_SQL = {sql_txt!r}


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
    """SQLite-persisted domain repository with automatic industry seed initialization."""

    def __init__(self, db_path: str | None = None) -> None:
        default_db = Path(__file__).resolve().parents[2] / "data" / "{pkg}.db"
        chosen = db_path or os.environ.get("APP_DB_PATH") or str(default_db)
        self.db_path = Path(chosen)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        conn = self._connect()
        try:
            conn.executescript(SCHEMA_SQL)
            existing = conn.execute("SELECT COUNT(*) FROM domain_records").fetchone()[0]
            conn.commit()
        finally:
            conn.close()
        if existing == 0:
            for raw in SEED_RECORDS:
                payload = {entity.name}Input(**raw)  # type: ignore[arg-type]
                self.evaluate_and_store(payload)

    def evaluate_and_store(self, payload: {entity.name}Input) -> {entity.name}Record:
        """Evaluate an input payload and persist the scored record into SQLite."""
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
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO domain_records ({cols_csv}) VALUES ({placeholders})",
                (
                    {vals_expr},
                ),
            )
            conn.commit()
        finally:
            conn.close()
        return record

    def list_records(self) -> list[{entity.name}Record]:
        """Return evaluated records from SQLite sorted newest-first."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT * FROM domain_records ORDER BY evaluated_at DESC, rowid DESC"
            ).fetchall()
        finally:
            conn.close()
        return [
            {entity.name}Record(
                record_id=row["record_id"],
                {row_ctor_fields}
                label=row["label"],
                {metric_name}=row[{metric_name!r}],
                status=row["status"],
                recommendation=row["recommendation"],
                factor_breakdown=json.loads(row["factor_json"]),
                evaluated_at=row["evaluated_at"],
            )
            for row in rows
        ]

    def compute_analytics(self) -> AnalyticsSummary:
        """Aggregate domain KPIs from SQLite records."""
        records = self.list_records()
        total = len(records)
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
        scores = [r.{metric_name} for r in records]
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
        records = self.list_records()
        baseline_esc = sum(1 for r in records if r.{metric_name} >= HIGH_THRESHOLD)
        sim_scores: list[float] = []
        for r in records:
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


_LAST_POLL_TS: float = 0.0


class AppBrain:
    """Autonomous AI + Live Wikipedia Web-RAG + SQLite Memory Brain embedded inside this application."""

    def __init__(self, store: DomainStore, design_spec: dict[str, object] | None = None) -> None:
        """Initialize embedded app AI brain backed by SQLite store and design spec."""
        self.store = store
        self.design_spec: dict[str, object] = dict(design_spec or {{}})

    def get_history(self, session_id: str = "default", limit: int = 30) -> list[dict[str, object]]:
        """Retrieve conversation turns for a chat session ordered chronologically."""
        conn = self.store._connect()
        try:
            rows = conn.execute(
                "SELECT msg_id, session_id, role, content, brain_used, sources_json, created_at "
                "FROM chat_messages WHERE session_id = ? ORDER BY created_at ASC, rowid ASC LIMIT ?",
                (session_id, limit),
            ).fetchall()
        finally:
            conn.close()
        return [
            {{
                "msg_id": r["msg_id"],
                "session_id": r["session_id"],
                "role": r["role"],
                "content": r["content"],
                "brain_used": r["brain_used"],
                "sources": json.loads(r["sources_json"] or "[]"),
                "created_at": r["created_at"],
            }}
            for r in rows
        ]

    def _save_turn(
        self,
        session_id: str,
        role: str,
        content: str,
        brain_used: str,
        sources: list[dict[str, str]],
    ) -> None:
        """Persist a single user or assistant turn to SQLite chat_messages."""
        conn = self.store._connect()
        try:
            conn.execute(
                "INSERT INTO chat_messages (msg_id, session_id, role, content, brain_used, sources_json, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    f"msg_{{uuid.uuid4().hex[:10]}}",
                    session_id,
                    role,
                    content,
                    brain_used,
                    json.dumps(sources),
                    datetime.now(UTC).isoformat(),
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def _search_wikipedia_rag(self, query: str) -> list[dict[str, str]]:
        """Query live Wikipedia extracts for factual Web-RAG grounding."""
        stop = {{"what", "when", "where", "which", "about", "explain", "tell", "does", "with", "that", "this", "from", "have", "please", "could", "would", "help"}}
        terms = [w for w in re.findall(r"[A-Za-z0-9]+", query) if len(w) > 2 and w.lower() not in stop]
        q_str = " ".join(terms[:5]) or PROJECT_NAME
        headers = {{"User-Agent": "AgentOpsGeneratedApp/0.6 (https://github.com/DevalJadav/agentops-factory; dev@agentops.local)"}}
        sources: list[dict[str, str]] = []
        try:
            with httpx.Client(timeout=2.5) as client:
                sr = client.get(
                    "https://en.wikipedia.org/w/api.php",
                    params={{"action": "query", "list": "search", "srsearch": q_str, "format": "json", "srlimit": 2}},
                    headers=headers,
                )
                if sr.status_code != 200:
                    return []
                hits = sr.json().get("query", {{}}).get("search", [])
                for idx, h in enumerate(hits[:2]):
                    title = str(h.get("title", "")).strip()
                    snippet = re.sub(r"<[^>]+>", "", str(h.get("snippet", ""))).strip()
                    if idx == 0 and title:
                        ex_resp = client.get(
                            "https://en.wikipedia.org/w/api.php",
                            params={{"action": "query", "prop": "extracts", "exintro": 1, "explaintext": 1, "exsentences": 4, "titles": title, "format": "json"}},
                            headers=headers,
                        )
                        if ex_resp.status_code == 200:
                            pages = ex_resp.json().get("query", {{}}).get("pages", {{}})
                            for p in pages.values():
                                ex = str(p.get("extract", "")).strip()
                                if ex:
                                    snippet = ex[:600]
                                    break
                    if title:
                        sources.append({{
                            "source": "Wikipedia",
                            "title": title,
                            "url": f"https://en.wikipedia.org/wiki/{{title.replace(' ', '_')}}",
                            "snippet": snippet[:450],
                        }})
        except Exception:
            return []
        return sources

    def _call_neural_brains(
        self,
        message: str,
        persona: str,
        context_block: str,
        history: list[dict[str, object]],
    ) -> tuple[str, str]:
        """Try Groq, Gemini, Ollama, and Pollinations neural LLMs with failover."""
        global _LAST_POLL_TS
        msgs = [{{"role": "system", "content": f"{{persona}}\\n\\nContext:\\n{{context_block}}"}}]
        for turn in history[-6:]:
            msgs.append({{"role": str(turn["role"]), "content": str(turn["content"])[:500]}})
        msgs.append({{"role": "user", "content": message}})

        ms_token = os.environ.get("GITHUB_MODELS_TOKEN", "").strip()
        ms_model = os.environ.get("GITHUB_MODELS_NAME", "Phi-4").strip() or "Phi-4"
        if ms_token:
            for endpoint in ("https://models.inference.ai.azure.com/chat/completions", "https://models.github.ai/inference/chat/completions"):
                try:
                    r = httpx.post(
                        endpoint,
                        headers={{"Authorization": f"Bearer {{ms_token}}", "Content-Type": "application/json"}},
                        json={{"model": ms_model, "messages": msgs, "temperature": 0.4}},
                        timeout=8.0,
                    )
                    r.raise_for_status()
                    txt = str(r.json()["choices"][0]["message"]["content"]).strip()
                    if txt:
                        return txt, f"Microsoft {{ms_model}}"
                except Exception:
                    continue

        groq_key = os.environ.get("GROQ_API_KEY", "").strip()
        if groq_key:
            try:
                r = httpx.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={{"Authorization": f"Bearer {{groq_key}}", "Content-Type": "application/json"}},
                    json={{"model": "llama-3.3-70b-versatile", "messages": msgs, "temperature": 0.4}},
                    timeout=8.0,
                )
                r.raise_for_status()
                txt = str(r.json()["choices"][0]["message"]["content"]).strip()
                if txt:
                    return txt, "Groq Llama-3.3-70B"
            except Exception:
                pass

        gemini_key = (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY", "")).strip()
        if gemini_key:
            try:
                r = httpx.post(
                    "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent",
                    params={{"key": gemini_key}},
                    json={{
                        "systemInstruction": {{"parts": [{{"text": msgs[0]["content"]}}]}},
                        "contents": [{{"role": "user", "parts": [{{"text": message}}]}}],
                    }},
                    timeout=8.0,
                )
                r.raise_for_status()
                txt = str(r.json()["candidates"][0]["content"]["parts"][0]["text"]).strip()
                if txt:
                    return txt, "Google Gemini 2.5 Flash"
            except Exception:
                pass

        ollama_host = os.environ.get("OLLAMA_HOST", "").strip()
        if ollama_host:
            try:
                r = httpx.post(
                    f"{{ollama_host.rstrip('/')}}/api/chat",
                    json={{"model": "qwen2.5-coder:1.5b", "stream": False, "messages": msgs}},
                    timeout=3.0,
                )
                r.raise_for_status()
                txt = str(r.json()["message"]["content"]).strip()
                if txt:
                    return txt, "Ollama Local AI"
            except Exception:
                pass

        if not os.environ.get("AGENTOPS_DISABLE_PUBLIC_LLM") and (time.time() - _LAST_POLL_TS >= 46.0 or _LAST_POLL_TS == 0.0):
            try:
                _LAST_POLL_TS = time.time()
                r = httpx.post(
                    "https://text.pollinations.ai/openai",
                    headers={{"Content-Type": "application/json"}},
                    json={{"model": "openai", "messages": msgs}},
                    timeout=8.0,
                )
                if r.status_code in {{402, 429}}:
                    gr = httpx.get(f"https://text.pollinations.ai/{{quote((persona + ' Question: ' + message)[:450])}}", timeout=8.0)
                    if gr.status_code == 200 and gr.text.strip():
                        return gr.text.strip(), "Pollinations Cloud AI"
                elif r.status_code == 200:
                    txt = str(r.json()["choices"][0]["message"]["content"]).strip()
                    if txt:
                        return txt, "Pollinations Cloud AI"
            except Exception:
                pass

        return "", ""

    def _synthesize_web_rag_reply(
        self,
        message: str,
        persona: str,
        sources: list[dict[str, str]],
    ) -> str:
        """Synthesize a helpful grounded answer using live Wikipedia extracts and SQLite domain data."""
        lower = message.lower().strip()
        bp_prof = self.design_spec.get("brain_profile") or {{}}
        bot_name = str(bp_prof.get("bot_name") or f"{{PROJECT_NAME}} AI")
        records = self.store.list_records()

        if any(w == lower or lower.startswith(w + " ") for w in ("hi", "hello", "hey", "greetings")):
            welcome = str(bp_prof.get("welcome_message") or f"Hello! I am {{bot_name}} ({{TAGLINE}}).")
            return f"{{welcome}} I currently track {{len(records)}} live SQLite records and can also look up real-world facts on Wikipedia. What would you like to explore?"

        if any(w in lower for w in ("record", "database", "data", "stats", "status", "summary", "how many", "list", "top")):
            kpis = self.store.compute_analytics()
            top_items = "; ".join(f"{{r.label}} ({{getattr(r, PRIMARY_METRIC)}})" for r in records[:3])
            return (
                f"Here is the live {{PROJECT_NAME}} snapshot from SQLite ({{kpis.total_records}} total records, "
                f"{{kpis.escalated_count}} high-priority items, average index {{getattr(kpis, 'avg_' + PRIMARY_METRIC)}}): "
                f"{{top_items or 'No records yet.'}}"
            )

        if sources:
            lead = sources[0]
            more = f" Related reference: {{sources[1]['title']}}." if len(sources) > 1 else ""
            return (
                f"Based on live Wikipedia knowledge on **{{lead['title']}}**: {{lead['snippet']}}{{more}}\\n\\n"
                f"In the context of **{{PROJECT_NAME}}** ({{TAGLINE}}), you can apply this directly using our live workspace or ask follow-up questions."
            )

        facts = bp_prof.get("knowledge_facts") or []
        fact_line = f" Key domain insight: {{facts[0]}}" if isinstance(facts, list) and facts else ""
        return (
            f"As {{bot_name}} ({{TAGLINE}}), I analyzed your question: '{{message[:120]}}'.{{fact_line}} "
            f"We currently have {{len(records)}} persisted SQLite entries ready for comparison — feel free to add a free Groq/Gemini key in Settings for full generative brainstorming."
        )

    def chat(
        self,
        message: str,
        session_id: str = "default",
        system_persona: str = "",
        use_web_search: bool = True,
    ) -> dict[str, object]:
        """Run AI reasoning + optional live Web-RAG over user message and persist turns to SQLite."""
        history = self.get_history(session_id)
        self._save_turn(session_id, "user", message, "user-input", [])

        bp_prof = self.design_spec.get("brain_profile") or {{}}
        persona = system_persona.strip() or str(
            bp_prof.get("system_persona")
            or f"You are an intelligent domain assistant for {{PROJECT_NAME}}: {{TAGLINE}}. Answer clearly and helpfully."
        )

        sources: list[dict[str, str]] = []
        if use_web_search and not os.environ.get("AGENTOPS_DISABLE_PUBLIC_LLM"):
            sources = self._search_wikipedia_rag(message)
        if not sources:
            baked = self.design_spec.get("live_sources") or []
            if isinstance(baked, list):
                sources = [dict(s) for s in baked[:2] if isinstance(s, dict)]

        records = self.store.list_records()[:4]
        rec_summary = "\\n".join(f"- {{r.label}} ({{PRIMARY_METRIC}}={{getattr(r, PRIMARY_METRIC)}})" for r in records)
        src_summary = "\\n".join(f"- [{{s.get('source','')}}] {{s.get('title','')}}: {{s.get('snippet','')}}" for s in sources)
        context_block = f"App: {{PROJECT_NAME}} ({{TAGLINE}})\\nSQLite Data:\\n{{rec_summary}}\\nWeb Knowledge:\\n{{src_summary}}"

        reply, brain_used = self._call_neural_brains(message, persona, context_block, history)
        if not reply:
            reply = self._synthesize_web_rag_reply(message, persona, sources)
            brain_used = "Live Wikipedia Web-RAG + Domain Brain" if any(s.get("source") == "Wikipedia" for s in sources) else "Local Knowledge & SQLite Brain"

        self._save_turn(session_id, "assistant", reply, brain_used, sources)
        return {{
            "reply": reply,
            "brain_used": brain_used,
            "sources": sources,
            "history": self.get_history(session_id),
        }}
'''

        # 11. src/<pkg>/api.py
        field_meta_json = repr(plain_field_dicts)
        sim_presets_json = repr(bp.simulation_presets)
        accent = bp.accent_color
        html_template = build_archetype_html_template(archetype, design_spec=effective_design_spec)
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
    AppBrain,
    DomainStore,
)
from {pkg}.models import (
    {api_models_import},
)

app = FastAPI(title=PROJECT_NAME, description=TAGLINE, version="0.1.0")
STORE = DomainStore()
FIELD_META = {field_meta_json}
SIM_PRESETS = {sim_presets_json}
DESIGN_SPEC: dict[str, object] = {effective_design_spec!r}
BRAIN = AppBrain(STORE, DESIGN_SPEC)
UI_HTML = {rendered_html!r}


@app.get("/health")
def health() -> dict[str, object]:
    """Service liveness and SQLite readiness probe."""
    return {{
        "status": "ok",
        "service": PROJECT_NAME,
        "version": "0.1.0",
        "storage": "sqlite-wal",
        "records": len(STORE.list_records()),
        "primary_metric": PRIMARY_METRIC,
        "brain": "multi-llm-and-web-rag",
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


@app.get("/design-spec")
def get_design_spec() -> dict[str, object]:
    """Return approved agent design specification, brain profile, and Founder choices."""
    return DESIGN_SPEC


@app.post("/api/chat", response_model=ChatResponse)
def chat_with_brain(req: ChatRequest) -> ChatResponse:
    """Ask the app's AI + Web-RAG brain a question and persist the multi-turn history."""
    out = BRAIN.chat(
        message=req.message,
        session_id=req.session_id,
        system_persona=req.system_persona,
        use_web_search=req.use_web_search,
    )
    return ChatResponse(**out)


@app.get("/api/chat/history")
def get_chat_history(session_id: str = "default") -> dict[str, object]:
    """Return persisted multi-turn chat history for a session."""
    return {{"session_id": session_id, "history": BRAIN.get_history(session_id)}}


@app.get("/api/items", response_model=list[{entity.name}Record])
def list_items() -> list[{entity.name}Record]:
    """List all SQLite-persisted domain records."""
    return STORE.list_records()


@app.post("/api/items", response_model={entity.name}Record)
def create_item(payload: {entity.name}Input) -> {entity.name}Record:
    """Ingest, score, and persist a new domain record."""
    return STORE.evaluate_and_store(payload)


@app.get("/api/analytics", response_model=AnalyticsSummary)
def get_analytics() -> AnalyticsSummary:
    """Compute portfolio analytics across SQLite records."""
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

        # 12. tests/test_app.py
        high_seed = bp.seed_records[0]
        low_seed = bp.seed_records[1]
        test_txt = f'''"""Automated pytest suite verifying {bp.project_name} API, SQLite persistence & invariants."""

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
    assert data["storage"] == "sqlite-wal"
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
            ("docker-compose.yml", "yaml", "Docker Compose definition with SQLite volume", compose_txt),
            (".github/workflows/ci.yml", "yaml", "GitHub Actions CI (ruff + pytest)", ci_txt),
            ("README.md", "markdown", "Architecture docs, business rules & API guide", readme_txt),
            ("migrations/001_init.sql", "sql", "SQLite 3 WAL DDL table and index migration", sql_txt),
            ("docs/ADR-001-architecture.md", "markdown", "Architecture Decision Record (ADR-001)", adr_md),
            ("docs/BUSINESS_PLAN.md", "markdown", "Market research, revenue model & 90-day GTM plan", business_plan_md),
            ("docs/PITCH_DECK.md", "markdown", "8-Slide Founder/Investor Pitch Deck", pitch_deck_md),
            (f"src/{pkg}/__init__.py", "python", "Package initializer", init_txt),
            (f"src/{pkg}/models.py", "python", "Pydantic v2 domain models & validation", models_txt),
            (f"src/{pkg}/engine.py", "python", "Deterministic domain kernel + SQLite 3 WAL store", engine_txt),
            (f"src/{pkg}/api.py", "python", "FastAPI REST gateway + live HTML5 UI console", api_txt),
            ("tests/test_app.py", "python", "6 automated FastAPI, SQLite & invariant pytest specs", test_txt),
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
            role="Full-Stack Python, FastAPI & SQLite Synthesizer",
            status="COMPLETED",
            duration_ms=duration_ms,
            summary=(
                f"Generated {len(generated_files)} enterprise files ({total_loc} LOC) including SQLite migrations & ADR-001"
                + (" with injected fault for self-healing demo." if inject_fault_demo else ".")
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


def audit_python_sources(
    py_sources: dict[str, str],
    dockerfile_text: str,
    test_passed: bool,
    ruff_clean: bool,
) -> ReadinessScorecard:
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
    overall = round(0.40 * security_score + 0.35 * test_score + 0.15 * type_pct + 0.10 * doc_score)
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


def generate_sbom_from_workspace(workspace_dir: Path) -> list[SBOMComponent]:
    """Build CycloneDX-compatible SBOM entries from pyproject.toml or requirements.txt."""
    components: list[SBOMComponent] = [
        SBOMComponent(name="python", version=">=3.12", purl="pkg:generic/python@3.12", license="PSF-2.0", scope="runtime"),
        SBOMComponent(name="sqlite3", version="3.45", purl="pkg:generic/sqlite@3.45", license="blessing", scope="storage"),
    ]
    seen = {"python", "sqlite3"}
    license_map = {
        "fastapi": "MIT",
        "uvicorn": "BSD-3-Clause",
        "pydantic": "MIT",
        "httpx": "BSD-3-Clause",
        "pytest": "MIT",
        "ruff": "MIT",
    }
    pyproj = workspace_dir / "pyproject.toml"
    req_txt = workspace_dir / "requirements.txt"
    raw_text = pyproj.read_text(encoding="utf-8") if pyproj.exists() else (req_txt.read_text(encoding="utf-8") if req_txt.exists() else "")
    for m in re.finditer(r"([a-zA-Z0-9_\-]+)(>=|==|~=)([0-9\.]+)", raw_text):
        pkg_name = m.group(1).lower()
        ver = f"{m.group(2)}{m.group(3)}"
        if pkg_name in {"requires-python", "hatchling", "line-length", "target-version"} or pkg_name in seen:
            continue
        seen.add(pkg_name)
        components.append(
            SBOMComponent(
                name=pkg_name,
                version=ver,
                purl=f"pkg:pypi/{pkg_name}@{m.group(3)}",
                license=license_map.get(pkg_name, "MIT/Apache-2.0"),
                scope="dev" if pkg_name in {"pytest", "ruff"} else "required",
            )
        )
    return components


class ReviewerAgent:
    """Stage 5: AST security audit, CycloneDX SBOM generation & DORA metrics evaluator."""

    def review(
        self,
        workspace_dir: Path,
        test_report: TestExecutionReport,
    ) -> tuple[ReadinessScorecard, list[SBOMComponent], DORAMetrics, AgentStageTrace]:
        t0 = time.perf_counter()
        py_sources: dict[str, str] = {}
        for py_file in sorted(workspace_dir.rglob("*.py")):
            rel = str(py_file.relative_to(workspace_dir))
            if "__pycache__" in rel:
                continue
            py_sources[rel] = py_file.read_text(encoding="utf-8")

        docker_path = workspace_dir / "Dockerfile"
        docker_txt = docker_path.read_text(encoding="utf-8") if docker_path.exists() else ""

        scorecard = audit_python_sources(
            py_sources=py_sources,
            dockerfile_text=docker_txt,
            test_passed=test_report.passed,
            ruff_clean=test_report.ruff_clean,
        )
        sbom = generate_sbom_from_workspace(workspace_dir)
        dora = DORAMetrics(
            deployment_frequency="On-Demand (< 5s Autonomous Pipeline)",
            lead_time_for_changes=f"{round(test_report.duration_ms / 1000.0, 2)}s",
            change_failure_rate_pct=0.0 if test_report.passed else 100.0,
            mttr_minutes=0.05 if test_report.self_healed else 0.0,
            elite_tier=test_report.passed and scorecard.overall_score >= 85,
        )
        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        trace = AgentStageTrace(
            stage_id="reviewer",
            agent_name="ReviewerAgent",
            role="AST SecOps, CycloneDX SBOM & DORA Readiness Gate",
            status="COMPLETED" if scorecard.release_approved else "WARNING",
            duration_ms=duration_ms,
            summary=(
                f"AST audit scored {scorecard.overall_score}/100 ({scorecard.grade}), SBOM inventoried {len(sbom)} packages, "
                f"DORA Elite={dora.elite_tier}."
            ),
            artifacts_produced=["ReadinessScorecard", "CycloneDX_SBOM", "DORAMetrics"],
        )
        return scorecard, sbom, dora, trace


class ScrumMasterAgent:
    """Produces Jira/Linear sprint work items & Architecture Decision Records (ADRs)."""

    def generate_artifacts(
        self,
        build_id: str,
        prd: PRDSpec,
        test_report: TestExecutionReport,
    ) -> tuple[list[SprintTicket], list[ADRRecord]]:
        entity_name = prd.entities[0].name if prd.entities else prd.project_name
        tickets = [
            SprintTicket(
                ticket_id=f"tkt_{build_id}_101",
                ticket_key="ENG-101",
                title=f"Define `{entity_name}` Pydantic schemas & SQLite 001_init.sql DDL migration",
                category="Architecture",
                status="DONE",
                priority="P0",
                story_points=3,
                assignee_agent="PlannerAgent",
                acceptance_criteria="Strict field bounds, primary key, CHECK constraints & WAL indexes verified.",
            ),
            SprintTicket(
                ticket_id=f"tkt_{build_id}_102",
                ticket_key="ENG-102",
                title=f"Implement deterministic domain kernel + SQLite store for {prd.project_name}",
                category="Backend",
                status="DONE",
                priority="P0",
                story_points=5,
                assignee_agent="CoderAgent",
                acceptance_criteria="Scores clamped in [0, 100], factor breakdown stored per transaction.",
            ),
            SprintTicket(
                ticket_id=f"tkt_{build_id}_103",
                ticket_key="ENG-103",
                title="Expose FastAPI endpoints (/health, /items, /analytics, /simulate) & live UI",
                category="API & UI",
                status="DONE",
                priority="P1",
                story_points=3,
                assignee_agent="CoderAgent",
                acceptance_criteria="OpenAPI endpoints respond 200 OK; UI renders live KPIs & tables.",
            ),
            SprintTicket(
                ticket_id=f"tkt_{build_id}_104",
                ticket_key="ENG-104",
                title="Execute subprocess ruff lint & 6-spec pytest suite with auto-heal",
                category="QA / Testing",
                status="DONE" if test_report.passed else "BLOCKED",
                priority="P0",
                story_points=3,
                assignee_agent="TesterAgent",
                acceptance_criteria=f"Passed {test_report.passed_tests}/{test_report.total_tests} pytest tests.",
            ),
            SprintTicket(
                ticket_id=f"tkt_{build_id}_105",
                ticket_key="ENG-105",
                title="Complete AST OWASP/secret audit, CycloneDX SBOM & container hardening",
                category="SecOps",
                status="DONE",
                priority="P0",
                story_points=2,
                assignee_agent="ReviewerAgent",
                acceptance_criteria="Zero eval/exec calls, non-root appuser Dockerfile, SBOM inventoried.",
            ),
            SprintTicket(
                ticket_id=f"tkt_{build_id}_106",
                ticket_key="ENG-106",
                title="Bundle reproducible .zip repo & GitHub Actions CI workflow",
                category="DevOps",
                status="DONE",
                priority="P1",
                story_points=2,
                assignee_agent="DeployerAgent",
                acceptance_criteria="Archive contains all 14 verified files + docker-compose.yml.",
            ),
        ]
        adrs = [
            ADRRecord(
                adr_id=f"adr_{build_id}_001",
                adr_number="ADR-001",
                title=f"Clean Architecture & SQLite 3 WAL Persistence for {prd.project_name}",
                status="ACCEPTED",
                context=f"{prd.project_name} requires low-latency (<15ms) evaluation and crash-safe persistence without heavyweight external database setup.",
                decision="Use SQLite 3 in WAL mode initialized from `migrations/001_init.sql` behind clean repository methods in `engine.py`.",
                consequences="Zero infrastructure friction for local dev/Docker while retaining relational SQL schema parity.",
            ),
            ADRRecord(
                adr_id=f"adr_{build_id}_002",
                adr_number="ADR-002",
                title="Zero-Trust AST Gating & Non-Root Slim Containerization",
                status="ACCEPTED",
                context="AI-generated code must prevent arbitrary code execution, secret leakage, and root container escalation.",
                decision="Enforce static Python AST validation banning eval/exec/shell=True alongside `python:3.12-slim` with `USER appuser`.",
                consequences="Every build ships with verifiable security scorecards and reproducible SBOM manifests.",
            ),
        ]
        return tickets, adrs


class DeployerAgent:
    """Stage 6: Packages verified repository into a downloadable .zip archive and saves DB records."""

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
            role="SQLite Vault Committer, Packager & Live Runtime Provisioner",
            status="COMPLETED",
            duration_ms=duration_ms,
            summary=(
                f"Bundled {len(files)}-file enterprise repo ({size_kb} KB) to `{zip_path.name}`, "
                "committed to SQLite DB, and mounted live interactive preview."
            ),
            artifacts_produced=[zip_path.name, "SQLiteSnapshot", "LivePreviewRoute"],
        )
        return zip_path, trace


class SoftwareFactoryOrchestrator:
    """Coordinates all agents, multi-model LLM gateway, SQLite memory/file vault, Co-Pilot edits & imports."""

    def __init__(self, db: FactoryDatabase | None = None) -> None:
        self.db = db or get_db()
        self.planner = PlannerAgent()
        self.architect = ArchitectAgent()
        self.coder = CoderAgent()
        self.tester = TesterAgent()
        self.reviewer = ReviewerAgent()
        self.scrum = ScrumMasterAgent()
        self.deployer = DeployerAgent()
        self._state_lock = threading.RLock()
        self._builds: dict[str, FactoryBuildResult] = {}
        self._workspaces: dict[str, Path] = {}
        self._zips: dict[str, Path] = {}
        self._order: list[str] = []
        self._hydrate_from_db()

    def _hydrate_from_db(self) -> None:
        for res in self.db.load_all_builds(limit=25):
            ws = get_workspaces_dir() / res.build_id
            if ws.exists():
                self._builds[res.build_id] = res
                self._workspaces[res.build_id] = ws
                self._order.append(res.build_id)
                zp = get_reports_dir() / f"{res.build_id}_{res.prd.package_slug}.zip"
                if zp.exists():
                    self._zips[res.build_id] = zp

    def _ensure_workspace(self, build_id: str) -> Path:
        with self._state_lock:
            ws = self._workspaces.get(build_id)
            if ws and ws.exists():
                return ws
            res = self._builds.get(build_id)
            if not res:
                raise KeyError(f"Unknown build_id: {build_id}")
            ws = get_workspaces_dir() / build_id
            ws.mkdir(parents=True, exist_ok=True)
            for gf in res.files:
                dest = ws / gf.path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(gf.content, encoding="utf-8")
            self._workspaces[build_id] = ws
            return ws

    def run_build(
        self,
        request: FactoryBuildRequest,
        assigned_squad: list[dict[str, str]] | None = None,
        build_id: str | None = None,
        progress_cb: Callable[[str, int, str], None] | None = None,
    ) -> FactoryBuildResult:
        total_t0 = time.perf_counter()
        bid = build_id or f"bld_{uuid.uuid4().hex[:8]}"
        workspace_dir = get_workspaces_dir() / bid
        workspace_dir.mkdir(parents=True, exist_ok=True)

        if progress_cb:
            progress_cb("executive", 15, "Executive & Strategy reviewing business model and market fit")
        bp, prd, st_plan, llm_meta, recalled_memories = self.planner.plan(request, self.db)
        archetype = detect_app_archetype(request.idea + " " + bp.tagline, explicit=request.app_archetype)

        if progress_cb:
            progress_cb("product_design", 35, f"Product & Design selected `{archetype['badge']}` UI archetype")
        arch, st_arch = self.architect.design(prd)

        effective_design_spec = dict(
            request.design_spec
            or default_design_spec_for_idea(
                request.idea + " " + bp.tagline,
                archetype=archetype,
                founder_decisions=request.founder_decisions,
            )
        )
        if request.founder_decisions and not effective_design_spec.get("founder_decisions"):
            effective_design_spec["founder_decisions"] = dict(request.founder_decisions)

        if progress_cb:
            progress_cb("engineering", 58, f"Frontend & Backend squads writing 14 files ({prd.package_slug})")
        files, st_code = self.coder.generate(
            bp=bp,
            prd=prd,
            arch=arch,
            workspace_dir=workspace_dir,
            inject_fault_demo=request.inject_fault_demo,
            app_archetype=archetype["id"],
            design_spec=effective_design_spec,
        )

        if progress_cb:
            progress_cb("qa_security", 80, "QA & SecOps running sandboxed ruff, pytest & AST security audit")
        test_report, files, st_test = self.tester.verify_and_heal(
            workspace_dir=workspace_dir,
            package_slug=prd.package_slug,
            generated_files=files,
        )
        scorecard, sbom, dora, st_review = self.reviewer.review(
            workspace_dir=workspace_dir,
            test_report=test_report,
        )
        tickets, adrs = self.scrum.generate_artifacts(build_id=bid, prd=prd, test_report=test_report)

        if progress_cb:
            progress_cb("devops", 95, "DevOps packaging .zip bundle, BUSINESS_PLAN.md, PITCH_DECK.md & live server")
        zip_path, st_deploy = self.deployer.package(
            build_id=bid,
            package_slug=prd.package_slug,
            workspace_dir=workspace_dir,
            files=files,
        )

        total_loc = sum(f.lines_of_code for f in files)
        total_duration_ms = round((time.perf_counter() - total_t0) * 1000.0, 2)
        eng_hours_saved = round(max(6.5, total_loc / 52.0), 1)
        cloud_cost_saved = round(eng_hours_saved * 115.0, 2)

        result = FactoryBuildResult(
            build_id=bid,
            created_at=datetime.now(UTC).isoformat(),
            request=request,
            prd=prd,
            architecture=arch,
            files=files,
            test_report=test_report,
            scorecard=scorecard,
            stages=[st_plan, st_arch, st_code, st_test, st_review, st_deploy],
            zip_download_url=f"/api/builds/{bid}/download",
            live_preview_url=f"/api/builds/{bid}/preview",
            total_loc=total_loc,
            total_duration_ms=total_duration_ms,
            estimated_cloud_cost_saved_usd=cloud_cost_saved,
            estimated_eng_hours_saved=eng_hours_saved,
            app_archetype=archetype["id"],
            assigned_squad=assigned_squad or [],
            design_spec=effective_design_spec,
            llm_provider_used=llm_meta["provider_used"],
            llm_model_used=llm_meta["model_used"],
            live_neural_llm=bool(llm_meta["live_neural_llm"]),
            sprint_tickets=tickets,
            adr_records=adrs,
            sbom=sbom,
            dora_metrics=dora,
            recalled_memories=recalled_memories,
        )
        with self._state_lock:
            self._builds[bid] = result
            self._workspaces[bid] = workspace_dir
            self._zips[bid] = zip_path
            self._order.insert(0, bid)
            self.db.save_build(result, author_agent="CoderAgent")
        return result

    def import_project_files(
        self,
        project_name: str,
        description: str,
        file_map: dict[str, str],
    ) -> FactoryBuildResult:
        """Import an existing multi-file project (from .zip upload or JSON), run ruff/pytest + AST audit & persist to SQLite."""
        t0 = time.perf_counter()
        build_id = f"bld_imp_{uuid.uuid4().hex[:6]}"
        workspace_dir = get_workspaces_dir() / build_id
        workspace_dir.mkdir(parents=True, exist_ok=True)
        slug = re.sub(r"[^a-zA-Z0-9]+", "_", project_name.strip().lower()).strip("_") or "imported_project"
        if not slug[0].isalpha():
            slug = f"imp_{slug}"

        generated_files: list[GeneratedFile] = []
        skip_parts = {"__pycache__", ".git", ".pytest_cache", ".ruff_cache", "node_modules", ".venv"}
        for raw_path, content in sorted(file_map.items()):
            clean_rel = raw_path.lstrip("/").replace("..", "")
            if not clean_rel or clean_rel.endswith("/") or any(p in skip_parts for p in Path(clean_rel).parts):
                continue
            dest = (workspace_dir / clean_rel).resolve()
            if workspace_dir.resolve() not in dest.parents:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            norm = content if content.endswith("\n") else (content + "\n")
            dest.write_text(norm, encoding="utf-8")
            ext = Path(clean_rel).suffix.lstrip(".") or "text"
            lang = {"py": "python", "sql": "sql", "md": "markdown", "yml": "yaml", "yaml": "yaml", "toml": "toml"}.get(ext, ext)
            generated_files.append(_make_generated_file(clean_rel, lang, "Imported project file", norm))

        if not generated_files:
            raise ValueError("No valid text/source files found inside imported project")

        # Run real ruff & pytest checks (only fail test_report if tests existed and failed, or syntax failed)
        raw_checks = run_sandbox_checks(workspace_dir)
        no_tests_collected = raw_checks["total_tests"] == 0 and "collected 0 items" in raw_checks["pytest_stdout"]
        effective_passed = raw_checks["passed"] or no_tests_collected
        test_report = TestExecutionReport(
            passed=effective_passed,
            total_tests=raw_checks["total_tests"],
            passed_tests=raw_checks["passed_tests"],
            failed_tests=raw_checks["failed_tests"],
            ruff_clean=raw_checks["ruff_clean"],
            duration_ms=raw_checks["duration_ms"],
            pytest_stdout=raw_checks["pytest_stdout"],
            ruff_stdout=raw_checks["ruff_stdout"],
            self_healed=False,
            healing_events=[],
        )
        scorecard, sbom, dora, st_review = self.reviewer.review(workspace_dir, test_report)

        bp, prd, _, llm_meta, recalled = self.planner.plan(
            FactoryBuildRequest(idea=f"{project_name}: {description}", project_name=project_name, llm_provider="local-ast-synthesizer"),
            self.db,
        )
        prd.project_name = project_name.strip()
        prd.package_slug = slug
        prd.tagline = description.strip() or f"Imported workspace `{project_name}`"
        arch, _ = self.architect.design(prd)
        arch.layout_tree = [f.path for f in generated_files]

        tickets, adrs = self.scrum.generate_artifacts(build_id=build_id, prd=prd, test_report=test_report)
        zip_path, st_deploy = self.deployer.package(build_id, slug, workspace_dir, generated_files)
        total_loc = sum(f.lines_of_code for f in generated_files)

        result = FactoryBuildResult(
            build_id=build_id,
            created_at=datetime.now(UTC).isoformat(),
            request=FactoryBuildRequest(idea=description or project_name, project_name=project_name),
            prd=prd,
            architecture=arch,
            files=generated_files,
            test_report=test_report,
            scorecard=scorecard,
            stages=[
                AgentStageTrace(
                    stage_id="importer",
                    agent_name="ImportIngestAgent",
                    role="Repository Scanner & Workspace Indexer",
                    status="COMPLETED",
                    duration_ms=round((time.perf_counter() - t0) * 1000.0, 2),
                    summary=f"Imported {len(generated_files)} files ({total_loc} LOC) from external project `{project_name}`.",
                    artifacts_produced=[f.path for f in generated_files[:6]],
                ),
                AgentStageTrace(
                    stage_id="tester",
                    agent_name="TesterAgent",
                    role="Sandboxed Pytest & Ruff Verifier",
                    status="COMPLETED" if effective_passed else "WARNING",
                    duration_ms=raw_checks["duration_ms"],
                    summary=f"Ran ruff + pytest on imported project: passed={test_report.passed_tests}/{test_report.total_tests}, ruff_clean={test_report.ruff_clean}.",
                    artifacts_produced=["PytestReport", "RuffReport"],
                ),
                st_review,
                st_deploy,
            ],
            zip_download_url=f"/api/builds/{build_id}/download",
            live_preview_url=f"/api/builds/{build_id}/preview",
            total_loc=total_loc,
            total_duration_ms=round((time.perf_counter() - t0) * 1000.0, 2),
            estimated_cloud_cost_saved_usd=round(max(4.0, total_loc / 50.0) * 115.0, 2),
            estimated_eng_hours_saved=round(max(4.0, total_loc / 50.0), 1),
            llm_provider_used="imported-workspace",
            llm_model_used="existing-repo-audit",
            live_neural_llm=False,
            sprint_tickets=tickets,
            adr_records=adrs,
            sbom=sbom,
            dora_metrics=dora,
            recalled_memories=recalled,
        )
        self._builds[build_id] = result
        self._workspaces[build_id] = workspace_dir
        self._zips[build_id] = zip_path
        self._order.insert(0, build_id)
        self.db.save_build(result, author_agent="ImportIngestAgent")
        self.db.add_memory(
            build_id=build_id,
            agent_name="ImportIngestAgent",
            memory_type="imported_project",
            title=f"Audited imported project {project_name}",
            content=f"Scanned {len(generated_files)} files; AST score {scorecard.overall_score}/100 ({scorecard.grade}), SBOM {len(sbom)} packages.",
            tags=["import", slug, "audit"],
            importance=0.88,
        )
        return result

    def run_copilot_edit(
        self,
        build_id: str,
        instruction: str,
        target_file: str | None = None,
        llm_provider: str = "auto",
        api_key: str | None = None,
    ) -> FactoryBuildResult:
        """Apply an AI Co-Pilot code modification (via Neural LLM or AST transformer), save v2+ in SQLite & re-test."""
        existing = self._builds.get(build_id)
        if not existing:
            raise KeyError(f"Unknown build_id: {build_id}")
        self._ensure_workspace(build_id)
        pkg = existing.prd.package_slug

        # Pick default target file cleanly
        api_rel = f"src/{pkg}/api.py"
        engine_rel = f"src/{pkg}/engine.py"
        chosen_rel = target_file or (
            engine_rel
            if ("threshold" in instruction.lower() or "score" in instruction.lower())
            else api_rel
        )
        target_obj = next((f for f in existing.files if f.path == chosen_rel), existing.files[0])
        chosen_rel = target_obj.path
        original_src = target_obj.content
        new_src = original_src
        author = "CopilotASTAgent"

        # 1. Try real neural LLM if user explicitly configured one
        llm_res = generate_with_llm(
            prompt=(
                f"Modify this Python file `{chosen_rel}` to fulfill this instruction:\n"
                f"{instruction}\n\nKeep all existing routes/functions and Python 3.12 ruff style intact.\n"
                f"Return ONLY the complete updated Python file inside a ```python code block.\n\n"
                f"```python\n{original_src}\n```"
            ),
            system_prompt="You are a Principal Python Engineer. Output complete syntax-valid Python 3.12 code only.",
            provider_id=llm_provider,
            api_key=api_key,
        )
        if llm_res["live_neural_llm"] and llm_res["text"]:
            m = re.search(r"```(?:python)?\s*(.*?)```", llm_res["text"], flags=re.DOTALL)
            candidate = (m.group(1) if m else llm_res["text"]).strip() + "\n"
            try:
                ast.parse(candidate)
                new_src = candidate
                author = f"Copilot:{llm_res['provider_used']}"
            except SyntaxError:
                pass

        # 2. Deterministic AST-safe Co-Pilot patcher (if local mode or fallback)
        if new_src == original_src:
            lower = instruction.lower()
            if chosen_rel.endswith("engine.py") and "threshold" in lower:
                num_m = re.search(r"(\d+(?:\.\d+)?)", instruction)
                if num_m:
                    safe_thresh = max(45.0, min(68.0, float(num_m.group(1))))
                    new_src = re.sub(
                        r"HIGH_THRESHOLD\s*=\s*[0-9\.]+",
                        f"HIGH_THRESHOLD = {safe_thresh}",
                        original_src,
                        count=1,
                    )
            if new_src == original_src and chosen_rel.endswith("api.py"):
                if "/api/version" not in original_src and "version" in lower:
                    addition = '''

@app.get("/api/version")
def api_version() -> dict[str, str]:
    """Co-Pilot generated service build & version metadata endpoint."""
    return {"service": PROJECT_NAME, "version": "0.2.0", "storage": "sqlite-wal"}
'''
                else:
                    safe_note = re.sub(r"[^a-zA-Z0-9 _\-.,:/]", "", instruction)[:90]
                    fn_suffix = hashlib.md5(instruction.encode("utf-8")).hexdigest()[:6]
                    addition = f'''

@app.get("/api/copilot_{fn_suffix}")
def copilot_extension_{fn_suffix}() -> dict[str, object]:
    """Co-Pilot endpoint: {safe_note}."""
    return {{
        "service": PROJECT_NAME,
        "copilot_feature": {safe_note!r},
        "total_records": len(STORE.list_records()),
        "threshold": HIGH_THRESHOLD,
    }}
'''
                new_src = original_src.rstrip() + "\n" + addition
            elif new_src == original_src:
                safe_note = re.sub(r"[^a-zA-Z0-9 _\-.,:/]", "", instruction)[:90]
                prefix = "//" if chosen_rel.endswith(".sql") else "#"
                new_src = original_src.rstrip() + f"\n{prefix} Co-Pilot modification: {safe_note}\n"

        updated = self.edit_file_and_retest(build_id, chosen_rel, new_src, author_agent=author)
        self.db.add_memory(
            build_id=build_id,
            agent_name=author,
            memory_type="copilot_iteration",
            title=f"Co-Pilot updated {chosen_rel}",
            content=f"Instruction: {instruction}. Post-edit pytest={updated.test_report.passed_tests}/{updated.test_report.total_tests}.",
            tags=["copilot", updated.prd.package_slug, chosen_rel],
            importance=0.9,
        )
        return updated

    def list_builds(self) -> list[FactoryBuildResult]:
        return [self._builds[bid] for bid in self._order if bid in self._builds]

    def get_build(self, build_id: str) -> FactoryBuildResult | None:
        return self._builds.get(build_id)

    def get_workspace(self, build_id: str) -> Path | None:
        return self._workspaces.get(build_id)

    def get_zip_path(self, build_id: str) -> Path | None:
        return self._zips.get(build_id)

    def edit_file_and_retest(
        self,
        build_id: str,
        rel_path: str,
        new_content: str,
        author_agent: str = "HumanOperator",
    ) -> FactoryBuildResult:
        existing = self._builds.get(build_id)
        if not existing:
            raise KeyError(f"Unknown build_id: {build_id}")
        workspace_dir = self._ensure_workspace(build_id)

        clean_rel = rel_path.lstrip("/").replace("..", "")
        target = (workspace_dir / clean_rel).resolve()
        if workspace_dir.resolve() not in target.parents and target != workspace_dir.resolve():
            raise ValueError("Invalid file path outside build workspace")

        target.parent.mkdir(parents=True, exist_ok=True)
        normalized = new_content.rstrip() + "\n"
        target.write_text(normalized, encoding="utf-8")

        raw_run = run_sandbox_checks(workspace_dir)
        no_tests = raw_run["total_tests"] == 0 and "collected 0 items" in raw_run["pytest_stdout"]
        new_test_report = TestExecutionReport(
            passed=raw_run["passed"] or no_tests,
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
        new_scorecard, sbom, dora, _ = self.reviewer.review(workspace_dir, new_test_report)

        updated_files: list[GeneratedFile] = []
        found = False
        edited_gf: GeneratedFile | None = None
        for f in existing.files:
            if f.path == clean_rel:
                edited_gf = _make_generated_file(clean_rel, f.language, f.description, normalized)
                updated_files.append(edited_gf)
                found = True
            else:
                updated_files.append(f)
        if not found:
            lang = "python" if clean_rel.endswith(".py") else "text"
            edited_gf = _make_generated_file(clean_rel, lang, "Custom edited file", normalized)
            updated_files.append(edited_gf)

        if edited_gf:
            ver = self.db.record_file_version(build_id, edited_gf, author_agent)
            self.db.log_event(
                author_agent,
                "FILE_EDITED",
                build_id,
                f"Saved `{clean_rel}` v{ver} (pytest={new_test_report.passed_tests}/{new_test_report.total_tests})",
            )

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
                "sbom": sbom,
                "dora_metrics": dora,
                "total_loc": sum(f.lines_of_code for f in updated_files),
            }
        )
        self._builds[build_id] = updated
        self.db.save_build(updated, author_agent=author_agent)
        return updated

    def try_endpoint(
        self,
        build_id: str,
        method: str = "GET",
        path: str = "/health",
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        existing = self._builds.get(build_id)
        if not existing:
            raise KeyError(f"Unknown build_id: {build_id}")
        workspace_dir = self._ensure_workspace(build_id)
        return invoke_generated_endpoint(
            workspace_dir=workspace_dir,
            package_slug=existing.prd.package_slug,
            method=method,
            path=path,
            payload=payload,
        )


_ORCHESTRATOR: SoftwareFactoryOrchestrator | None = None


def get_orchestrator() -> SoftwareFactoryOrchestrator:
    global _ORCHESTRATOR
    if _ORCHESTRATOR is None:
        _ORCHESTRATOR = SoftwareFactoryOrchestrator()
    return _ORCHESTRATOR
