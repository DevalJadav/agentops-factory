"""Virtual Software Company: 6 departments / 24 AI agents building many projects in parallel."""

from __future__ import annotations

import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from agentops_factory.agents.pipeline import get_orchestrator
from agentops_factory.archetypes import ARCHETYPE_CATALOG, detect_app_archetype
from agentops_factory.database import get_db
from agentops_factory.llm_gateway import generate_with_llm
from agentops_factory.models import FactoryBuildRequest, LaunchProjectSpec

COMPANY_DEPARTMENTS: list[dict[str, str]] = [
    {"id": "product", "name": "Product & Strategy", "icon": "🧭"},
    {"id": "architecture", "name": "Architecture", "icon": "🏛️"},
    {"id": "engineering", "name": "Engineering", "icon": "💻"},
    {"id": "qa", "name": "Quality Assurance", "icon": "🧪"},
    {"id": "security", "name": "Security & DevOps", "icon": "🛡️"},
    {"id": "growth", "name": "Business & Growth", "icon": "📈"},
]

_ROSTER: dict[str, list[tuple[str, str, str]]] = {
    "product": [
        ("Maya", "Chief Product Officer", "👩‍💼"),
        ("Leo", "Product Manager", "🧑‍💼"),
        ("Aria", "UX Researcher", "👩‍🎨"),
        ("Noah", "Scrum Master", "🧑‍🏫"),
    ],
    "architecture": [
        ("Ethan", "Chief Architect", "🧑‍🔬"),
        ("Zara", "Data Architect", "👩‍🔬"),
        ("Omar", "API Designer", "🧑‍💻"),
        ("Iris", "Cloud Architect", "👩‍🚀"),
    ],
    "engineering": [
        ("Kai", "Backend Engineer", "👨‍💻"),
        ("Luna", "Frontend Engineer", "👩‍💻"),
        ("Ravi", "Full-Stack Engineer", "🧑‍🔧"),
        ("Mia", "Database Engineer", "👩‍🔧"),
    ],
    "qa": [
        ("Sam", "QA Lead", "🕵️"),
        ("Nina", "Test Automation Engineer", "👩‍🏭"),
        ("Theo", "Performance Tester", "🧑‍🏭"),
        ("Ava", "Code Reviewer", "👩‍⚖️"),
    ],
    "security": [
        ("Viktor", "Security Engineer", "🛡️"),
        ("Hana", "DevOps Engineer", "⚙️"),
        ("Jonas", "SRE", "📟"),
        ("Priya", "Compliance Officer", "📜"),
    ],
    "growth": [
        ("Olivia", "Business Analyst", "📊"),
        ("Marco", "Pitch & Fundraising Lead", "🎤"),
        ("Sofia", "Marketing Lead", "📣"),
        ("Arjun", "Customer Success Lead", "🤝"),
    ],
}

COMPANY_AGENTS: list[dict[str, str]] = [
    {
        "agent_id": f"{dept}-{i + 1}",
        "name": name,
        "role": role,
        "avatar": avatar,
        "department": dept,
    }
    for dept, members in _ROSTER.items()
    for i, (name, role, avatar) in enumerate(members)
]

_DEPT_LINES: dict[str, str] = {
    "product": "Scoped user stories & PRD for {p} ({a}).",
    "architecture": "Designed clean-architecture layout, SQLite schema & API contract for {p}.",
    "engineering": "Implemented the 14-file FastAPI + SQLite + interactive UI codebase for {p}.",
    "qa": "Ran ruff + pytest in the sandbox for {p}: {t}.",
    "security": "AST security audit, SBOM & Docker hardening done for {p}: grade {g}.",
    "growth": "Wrote BUSINESS_PLAN.md and PITCH_DECK.md for {p}.",
}

_EDIT_WORDS = ("add", "change", "endpoint", "feature", "threshold", "fix", "update", "modify", "remove")


class VirtualSoftwareCompany:
    """Runs many software projects at once, each staffed by a cross-department squad."""

    def __init__(self) -> None:
        self.db = get_db()
        self._lock = threading.RLock()
        self._pool = ThreadPoolExecutor(max_workers=5, thread_name_prefix="company")
        self._rotation = 0
        self._active: dict[str, dict[str, Any]] = {}

    # ------------------------------------------------------------------ squads
    def _next_squad(self) -> list[dict[str, str]]:
        """Pick one agent per department, rotating so different projects get different people."""
        with self._lock:
            offset = self._rotation
            self._rotation += 1
        squad: list[dict[str, str]] = []
        for dept in COMPANY_DEPARTMENTS:
            members = [a for a in COMPANY_AGENTS if a["department"] == dept["id"]]
            squad.append(members[offset % len(members)])
        return squad

    def _say(self, build_id: str, project: str, agent: dict[str, str], msg: str, badge: str = "") -> None:
        self.db.add_war_room_message(
            build_id=build_id,
            project_name=project,
            agent_id=agent["agent_id"],
            agent_name=agent["name"],
            role=agent["role"],
            department=agent["department"],
            avatar=agent["avatar"],
            message=msg,
            artifact_badge=badge,
        )

    # ------------------------------------------------------------------ builds
    def _run_project(self, spec: LaunchProjectSpec, llm_provider: str, ticket: str) -> dict[str, Any]:
        squad = self._next_squad()
        archetype = detect_app_archetype(spec.idea)["id"]
        project = spec.project_name or spec.idea[:40]
        with self._lock:
            self._active[ticket] = {"ticket": ticket, "project_name": project, "status": "RUNNING", "archetype": archetype}
        self._say(ticket, project, squad[0], f"Kick-off: '{project}'. Squad assembled across 6 departments.", "KICKOFF")
        try:
            result = get_orchestrator().run_build(
                FactoryBuildRequest(
                    idea=spec.idea,
                    project_name=spec.project_name,
                    app_archetype=archetype,
                    llm_provider=llm_provider,
                ),
                assigned_squad=squad,
            )
        except Exception as exc:  # noqa: BLE001 - surface failure in War-Room instead of crashing the pool
            self._say(ticket, project, squad[4], f"Build failed: {exc}", "BLOCKED")
            with self._lock:
                self._active[ticket]["status"] = "FAILED"
            return {"ticket": ticket, "status": "FAILED", "error": str(exc)}

        name = result.prd.project_name
        tests = f"{result.test_report.passed_tests}/{result.test_report.total_tests} passed"
        label = ARCHETYPE_CATALOG.get(result.app_archetype, {}).get("badge", result.app_archetype)
        for agent in squad:
            line = _DEPT_LINES[agent["department"]].format(
                p=name, a=label, t=tests, g=result.scorecard.grade
            )
            self._say(result.build_id, name, agent, line, agent["department"].upper())
        self._say(result.build_id, name, squad[0], "Shipped! Live app, code zip & pitch deck are ready.", "SHIPPED")
        with self._lock:
            self._active[ticket].update({"status": "DONE", "build_id": result.build_id})
        return {
            "ticket": ticket,
            "status": "DONE",
            "build_id": result.build_id,
            "project_name": name,
            "app_archetype": result.app_archetype,
            "files": len(result.files),
            "tests": tests,
            "grade": result.scorecard.grade,
            "squad": [a["name"] for a in squad],
        }

    def launch_batch(
        self,
        projects: list[LaunchProjectSpec],
        llm_provider: str = "pollinations-free",
        run_async: bool = False,
    ) -> dict[str, Any]:
        """Launch several projects simultaneously on the thread pool."""
        tickets = [f"job_{uuid.uuid4().hex[:8]}" for _ in projects]
        futures = [
            self._pool.submit(self._run_project, spec, llm_provider, t)
            for spec, t in zip(projects, tickets, strict=True)
        ]
        if run_async:
            return {"status": "RUNNING", "tickets": tickets, "results": []}
        return {"status": "DONE", "tickets": tickets, "results": [f.result() for f in futures]}

    def ensure_seeded(self) -> None:
        orch = get_orchestrator()
        if not orch.list_builds():
            self.launch_batch(
                [LaunchProjectSpec(project_name="ShopPulse", idea="Build an ecommerce store with cart and orders")],
                llm_provider="local-ast-synthesizer",
            )

    # ------------------------------------------------------------------ state
    def get_company_state(self) -> dict[str, Any]:
        builds = get_orchestrator().list_builds()
        with self._lock:
            jobs = list(self._active.values())
        return {
            "company": "AgentOps Software Company",
            "departments": [
                {**d, "agents": [a for a in COMPANY_AGENTS if a["department"] == d["id"]]}
                for d in COMPANY_DEPARTMENTS
            ],
            "total_agents": len(COMPANY_AGENTS),
            "jobs": jobs,
            "projects": [
                {
                    "build_id": b.build_id,
                    "project_name": b.prd.project_name,
                    "tagline": b.prd.tagline,
                    "app_archetype": b.app_archetype,
                    "files": len(b.files),
                    "tests_passed": b.test_report.passed_tests,
                    "tests_total": b.test_report.total_tests,
                    "grade": b.scorecard.grade,
                    "squad": b.assigned_squad,
                    "live_preview_url": b.live_preview_url,
                    "zip_download_url": b.zip_download_url,
                    "created_at": b.created_at,
                }
                for b in builds
            ],
            "war_room": self.db.list_war_room_messages(limit=60),
        }

    # ------------------------------------------------------------------ founder chat
    def post_founder_message(
        self, build_id: str | None, message: str, llm_provider: str = "pollinations-free"
    ) -> dict[str, Any]:
        orch = get_orchestrator()
        build = orch.get_build(build_id) if build_id else None
        project = build.prd.project_name if build else "Company-wide"
        bid = build.build_id if build else "company"
        founder = {"agent_id": "founder", "name": "You (Founder)", "role": "CEO", "avatar": "👑", "department": "founder"}
        self._say(bid, project, founder, message, "FOUNDER")

        responder = next(
            (a for a in (build.assigned_squad if build else []) if a.get("department") == "product"),
            COMPANY_AGENTS[0],
        )
        edited = False
        if build and any(w in message.lower() for w in _EDIT_WORDS):
            updated = orch.run_copilot_edit(build.build_id, message, llm_provider=llm_provider)
            tr = updated.test_report
            eng = next((a for a in build.assigned_squad if a.get("department") == "engineering"), COMPANY_AGENTS[8])
            self._say(bid, project, eng, f"Change applied & re-tested: {tr.passed_tests}/{tr.total_tests} tests pass.", "CODE_EDIT")
            edited = True

        llm = generate_with_llm(
            prompt=f"Founder says about project '{project}': {message}\nReply in 2 short sentences as the {responder['role']}.",
            system_prompt="You are a helpful team member at a software company. Be concise.",
            provider_id=llm_provider,
        )
        reply = str(llm.get("text") or llm.get("content") or "").strip() or (
            f"Got it! The team is on it for {project}." + (" Code was updated and tests re-run." if edited else "")
        )
        self._say(bid, project, responder, reply[:600], "REPLY")
        return {"build_id": bid, "reply": reply[:600], "code_edited": edited,
                "messages": self.db.list_war_room_messages(build_id=bid if build else None, limit=40)}


_COMPANY: VirtualSoftwareCompany | None = None


def get_company() -> VirtualSoftwareCompany:
    global _COMPANY
    if _COMPANY is None:
        _COMPANY = VirtualSoftwareCompany()
    return _COMPANY
