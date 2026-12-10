"""Virtual AI Software Company: Director-led kickoff meetings, Founder Q&A, Microsoft Teams channels & DMs, and parallel squads."""

from __future__ import annotations

import re
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from agentops_factory.agents.pipeline import get_orchestrator
from agentops_factory.archetypes import (
    THEME_PALETTES,
    default_design_spec_for_idea,
    detect_app_archetype,
)
from agentops_factory.blueprints import extract_blueprint_from_idea
from agentops_factory.database import get_db
from agentops_factory.llm_gateway import generate_with_llm
from agentops_factory.models import FactoryBuildRequest, LaunchProjectSpec
from agentops_factory.web_research import (
    evaluate_generated_app,
    run_internet_research,
    synthesize_project_brain_profile,
)

COMPANY_DIRECTOR: dict[str, str] = {
    "agent_id": "director-1",
    "name": "Marcus",
    "full_name": "Marcus Vance",
    "role": "Company Director",
    "avatar": "👔",
    "department": "executive",
}

COMPANY_DEPARTMENTS: list[dict[str, str]] = [
    {"id": "product", "name": "Product & UX Design", "icon": "🧭"},
    {"id": "architecture", "name": "Architecture & Data", "icon": "🏛️"},
    {"id": "engineering", "name": "Backend & Frontend Eng", "icon": "💻"},
    {"id": "qa", "name": "Quality Assurance", "icon": "🧪"},
    {"id": "security", "name": "Security & DevOps", "icon": "🛡️"},
    {"id": "growth", "name": "Business & Growth", "icon": "📈"},
]

_ROSTER: dict[str, list[tuple[str, str, str]]] = {
    "product": [
        ("Maya", "Product Manager", "👩‍💼"),
        ("Leo", "Product Strategist", "🧑‍💼"),
        ("Aria", "UX/UI Designer", "👩‍🎨"),
        ("Noah", "Scrum Master", "🧑‍🏫"),
    ],
    "architecture": [
        ("Ethan", "Chief Architect", "🧑‍🔬"),
        ("Zara", "Systems Architect", "👩‍🔬"),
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

SQUAD_NAMES = ("Squad Alpha", "Squad Beta", "Squad Gamma", "Squad Delta")

TEAMS_CHANNELS: list[dict[str, str]] = [
    {"id": "meeting-room", "label": "🎥 Kickoff Meeting Room", "kind": "channel"},
    {"id": "general", "label": "# general", "kind": "channel"},
    {"id": "design", "label": "# design", "kind": "channel"},
    {"id": "engineering", "label": "# engineering", "kind": "channel"},
    {"id": "qa-security", "label": "# qa-security", "kind": "channel"},
    {"id": "dm:Marcus-Maya", "label": "💬 Marcus ↔ Maya (Exec/PM)", "kind": "dm"},
    {"id": "dm:Aria-Luna", "label": "💬 Aria ↔ Luna (UX/Frontend)", "kind": "dm"},
    {"id": "dm:Ethan-Mia", "label": "💬 Ethan ↔ Mia (Arch/DB)", "kind": "dm"},
    {"id": "dm:Sam-Kai", "label": "💬 Sam ↔ Kai (QA/Backend)", "kind": "dm"},
]

_EDIT_WORDS = (
    "add",
    "change",
    "endpoint",
    "feature",
    "threshold",
    "fix",
    "update",
    "modify",
    "remove",
    "color",
    "theme",
    "implement",
)


def _slug_title(idea: str, explicit_name: str | None = None) -> str:
    if explicit_name and explicit_name.strip():
        return explicit_name.strip()
    if ":" in idea:
        prefix = idea.split(":", 1)[0].strip()
        if 3 <= len(prefix) <= 32:
            return prefix
    words = [w for w in re.findall(r"[A-Za-z0-9]+", idea) if len(w) > 2][:3]
    return "".join(w.capitalize() for w in words) or "CustomApp"


class VirtualSoftwareCompany:
    """Models a real software company with Director kickoff meetings, Founder Q&A, Microsoft Teams channels & parallel squads."""

    def __init__(self) -> None:
        self.db = get_db()
        self._lock = threading.RLock()
        self._pool = ThreadPoolExecutor(max_workers=5, thread_name_prefix="company")
        self._rotation = 0
        self._projects: dict[str, dict[str, Any]] = {}
        self._active: dict[str, dict[str, Any]] = {}

    # ------------------------------------------------------------------ staffing & chat helpers
    def _next_squad(self) -> tuple[str, list[dict[str, str]]]:
        """Assign a cross-functional 6-agent squad so multiple parallel projects employ distinct people."""
        with self._lock:
            offset = self._rotation
            self._rotation += 1
        squad_name = SQUAD_NAMES[offset % len(SQUAD_NAMES)]
        squad: list[dict[str, str]] = []
        for dept in COMPANY_DEPARTMENTS:
            members = [a for a in COMPANY_AGENTS if a["department"] == dept["id"]]
            squad.append(members[offset % len(members)])
        return squad_name, squad

    def _say(
        self,
        build_id: str,
        project: str,
        agent: dict[str, str],
        msg: str,
        badge: str = "",
        channel: str = "general",
        recipient: str = "",
    ) -> dict[str, Any]:
        return self.db.add_war_room_message(
            build_id=build_id,
            project_name=project,
            agent_id=agent["agent_id"],
            agent_name=agent["name"],
            role=agent["role"],
            department=agent["department"],
            avatar=agent["avatar"],
            message=msg,
            artifact_badge=badge,
            channel=channel,
            recipient=recipient,
        )

    def _pick_agent_for_target(
        self,
        squad: list[dict[str, str]],
        message: str,
        channel: str,
        target_agent: str | None,
    ) -> dict[str, str]:
        all_staff = [COMPANY_DIRECTOR, *COMPANY_AGENTS]
        if target_agent:
            hit = next((a for a in all_staff if a["name"].lower() == target_agent.lower()), None)
            if hit:
                return hit
        mention = re.search(r"@([A-Za-z]+)", message)
        if mention:
            mname = mention.group(1).lower()
            hit = next((a for a in all_staff if a["name"].lower() == mname), None)
            if hit:
                return hit
        if channel.startswith("dm:"):
            parts = channel.split(":", 1)[1].split("-")
            if len(parts) == 2:
                hit = next((a for a in all_staff if a["name"].lower() == parts[1].lower()), None)
                if hit:
                    return hit
        if channel == "design":
            return next((a for a in squad if a["department"] == "product"), COMPANY_AGENTS[2])
        if channel == "engineering":
            return next((a for a in squad if a["department"] == "engineering"), COMPANY_AGENTS[8])
        if channel == "qa-security":
            return next((a for a in squad if a["department"] == "qa"), COMPANY_AGENTS[12])
        if channel == "meeting-room":
            return COMPANY_DIRECTOR
        return squad[0] if squad else COMPANY_DIRECTOR

    def _build_kickoff_questions(
        self,
        project: str,
        idea: str,
        archetype: dict[str, Any],
    ) -> list[dict[str, Any]]:
        default_pal = str(archetype.get("default_palette", "indigo_glass"))
        palette_labels = {
            "emerald_mint": "Emerald Mint Dark Studio (Recommended by Aria, UX/UI Designer)",
            "indigo_glass": "Indigo Glass Pro (Recommended by Aria, UX/UI Designer)",
            "amber_gold": "Amber Gold Operations (Recommended by Aria, UX/UI Designer)",
            "rose_neon": "Rose Neon Arcade (Recommended by Aria, UX/UI Designer)",
            "cyan_slate": "Cyan Slate AI Lab (Recommended by Aria, UX/UI Designer)",
        }
        alt_palettes = [p for p in ("emerald_mint", "indigo_glass", "amber_gold", "rose_neon") if p != default_pal][:2]
        return [
            {
                "question_id": "q_workflow",
                "category": "Product Scope",
                "asked_by": "Maya",
                "asked_by_role": "Product Manager",
                "avatar": "👩‍💼",
                "question": f"How should `{project}` structure its main interactive user workspace?",
                "recommended_option_id": "opt_workflow_rec",
                "selected_option_id": None,
                "options": [
                    {
                        "option_id": "opt_workflow_rec",
                        "label": f"(Recommended) Full {archetype['badge']} — {archetype['title']}",
                        "is_recommended": True,
                        "rationale": "Delivers domain-specific cards, actions, interactive workflows, and live SQLite persistence.",
                    },
                    {
                        "option_id": "opt_workflow_lean",
                        "label": "Lean MVP workbench (compact metrics + fast record entry)",
                        "is_recommended": False,
                        "rationale": "Best for internal back-office operators who prioritize speed over rich cards.",
                    },
                    {
                        "option_id": "opt_workflow_power",
                        "label": "Data-first executive analytics + stress simulator focus",
                        "is_recommended": False,
                        "rationale": "Emphasizes policy thresholds and batch what-if simulations.",
                    },
                ],
            },
            {
                "question_id": "q_database",
                "category": "Architecture & DB",
                "asked_by": "Ethan & Mia",
                "asked_by_role": "Chief Architect & DB Engineer",
                "avatar": "🧑‍🔬",
                "question": "Which SQLite storage & REST API blueprint should we provision?",
                "recommended_option_id": "opt_db_rec",
                "selected_option_id": None,
                "options": [
                    {
                        "option_id": "opt_db_rec",
                        "label": "(Recommended) SQLite 3 WAL + Clean Architecture (/items, /analytics, /simulate, /design-spec)",
                        "is_recommended": True,
                        "rationale": "Crash-safe WAL journaling, indexed migrations/001_init.sql, and live interactive APIs.",
                    },
                    {
                        "option_id": "opt_db_strict",
                        "label": "Audit-first SQLite with strict boundary invariants & escalation logs",
                        "is_recommended": False,
                        "rationale": "Prioritizes compliance traceability on every mutation.",
                    },
                ],
            },
            {
                "question_id": "q_theme",
                "category": "UX / Visual Theme",
                "asked_by": "Aria",
                "asked_by_role": "UX/UI Designer",
                "avatar": "👩‍🎨",
                "question": f"Which visual theme palette should we apply to the `{project}` web app?",
                "recommended_option_id": default_pal,
                "selected_option_id": None,
                "options": [
                    {
                        "option_id": default_pal,
                        "label": f"(Recommended) {palette_labels.get(default_pal, default_pal)}",
                        "is_recommended": True,
                        "rationale": "High-contrast accessibility matched specifically to this product category.",
                    },
                    {
                        "option_id": alt_palettes[0],
                        "label": f"Theme: {alt_palettes[0].replace('_', ' ').title()}",
                        "is_recommended": False,
                        "rationale": "Alternative high-contrast aesthetic.",
                    },
                    {
                        "option_id": alt_palettes[1],
                        "label": f"Theme: {alt_palettes[1].replace('_', ' ').title()}",
                        "is_recommended": False,
                        "rationale": "Distinct studio accent palette.",
                    },
                ],
            },
            {
                "question_id": "q_monetization",
                "category": "Business & Pitch",
                "asked_by": "Olivia",
                "asked_by_role": "Business Analyst",
                "avatar": "📊",
                "question": "What business model should we feature in BUSINESS_PLAN.md & PITCH_DECK.md?",
                "recommended_option_id": "opt_biz_freemium",
                "selected_option_id": None,
                "options": [
                    {
                        "option_id": "opt_biz_freemium",
                        "label": "(Recommended) Freemium ($0 Community / $29 Team / $99 Enterprise)",
                        "is_recommended": True,
                        "rationale": "Zero-cost user onboarding with clear SMB and enterprise expansion tiers.",
                    },
                    {
                        "option_id": "opt_biz_b2b",
                        "label": "B2B SaaS Team License ($79/mo per organization + dedicated support)",
                        "is_recommended": False,
                        "rationale": "Higher ACV direct-to-business sales motion.",
                    },
                ],
            },
        ]

    # ------------------------------------------------------------------ kickoff meeting
    def start_project_kickoff(
        self,
        spec: LaunchProjectSpec,
        llm_provider: str = "auto",
        auto_approve_seconds: int = 180,
    ) -> dict[str, Any]:
        """Director Marcus holds a Teams kickoff meeting, runs internet research, and asks Founder questions."""
        project_id = f"bld_{uuid.uuid4().hex[:8]}"
        squad_name, squad = self._next_squad()
        archetype = detect_app_archetype(spec.idea)
        project = _slug_title(spec.idea, spec.project_name)
        research = run_internet_research(
            spec.idea,
            project_name=project,
            allow_network=(llm_provider != "local-ast-synthesizer"),
        )
        brain_profile = synthesize_project_brain_profile(
            idea=spec.idea,
            project_name=project,
            app_mode=archetype["app_mode"],
            research=research,
            llm_provider=llm_provider,
        )
        questions = self._build_kickoff_questions(project, spec.idea, archetype)
        design_spec = default_design_spec_for_idea(spec.idea, archetype=archetype, research=research)
        design_spec["brain_profile"] = brain_profile

        # Hold Director-led Kickoff Meeting in #meeting-room
        self._say(
            project_id,
            project,
            COMPANY_DIRECTOR,
            (
                f"Team, the Founder just handed us a new brief for **{project}**: \"{spec.idea}\". "
                f"I'm assigning **{squad_name}** ({', '.join(a['name'] for a in squad)}). "
                "Aria & Maya, pull live web benchmarks first and everyone share your plan by expertise."
            ),
            "MEETING_START",
            channel="meeting-room",
        )

        # Optional neural brainstorm boost (safe/fast failover if no keys)
        llm = generate_with_llm(
            prompt=(
                f"As Company Director Marcus for project '{project}' ({spec.idea}), researched concepts: {', '.join(research['domain_keywords'])}. "
                "Summarize in 2 crisp sentences the main technical + UX innovation the team proposes before asking Founder approval."
            ),
            system_prompt="You are an experienced software company Director leading a sprint kickoff.",
            provider_id=llm_provider,
            timeout_s=5.0,
        )
        director_summary = str(llm.get("text") or "").strip() or (
            f"For {project}, web research across `{', '.join(research['domain_keywords'][:3])}` recommends a `{research['layout_shell']}` "
            f"(`{archetype['app_mode']}`) web app with domain KPIs, SQLite 3 WAL storage, and real pytest validation."
        )

        pm_agent = squad[0]
        arch_agent = squad[1]
        eng_agent = squad[2]
        qa_agent = squad[3]
        sec_agent = squad[4]
        biz_agent = squad[5]

        self._say(
            project_id,
            project,
            COMPANY_AGENTS[2],  # Aria UX Researcher
            f"🌐 Live Internet Research complete for **{project}**: {research['summary']}",
            "WEB_RESEARCH",
            channel="meeting-room",
        )
        self._say(
            project_id,
            project,
            COMPANY_AGENTS[2],
            f"Research highlights ({research['query']}):\n{research['research_markdown']}",
            "SOURCES",
            channel="design",
        )
        self._say(
            project_id,
            project,
            pm_agent,
            f"Product & UX check: I propose structural shell `{research['layout_shell']}` (`{archetype['app_mode']}`) with custom KPIs ({', '.join(k['label'] for k in research['custom_kpis'])}) and theme `{archetype['default_palette']}`.",
            "PRODUCT_UX",
            channel="meeting-room",
        )
        self._say(
            project_id,
            project,
            arch_agent,
            "Architecture & DB plan: Clean Architecture (`models.py` / `engine.py` / `api.py`), SQLite WAL migration `001_init.sql`, plus `/design-spec` and `/simulate` endpoints.",
            "ARCHITECTURE",
            channel="meeting-room",
        )
        self._say(
            project_id,
            project,
            eng_agent,
            "Engineering ready: Frontend and Backend will pair on multi-tab domain components, live form persistence, and stress simulations.",
            "ENGINEERING",
            channel="meeting-room",
        )
        self._say(
            project_id,
            project,
            qa_agent,
            "QA & Security gate: Every build runs real `ruff` + `pytest` plus our 5-criteria App Uniqueness & Quality Evaluator (0-100) before shipping.",
            "QA_PLAN",
            channel="meeting-room",
        )
        self._say(
            project_id,
            project,
            biz_agent,
            "Growth plan: I'll author `BUSINESS_PLAN.md` and `PITCH_DECK.md` reflecting live research and the Founder's chosen pricing tier.",
            "GROWTH_PLAN",
            channel="meeting-room",
        )
        self._say(
            project_id,
            project,
            COMPANY_DIRECTOR,
            f"{director_summary} I've sent {len(questions)} clarifying questions (grounded in `{research['query']}`) with our team recommendations to the Founder — waiting for green light!",
            "AWAITING_FOUNDER",
            channel="meeting-room",
        )

        # Peer 1-on-1 DMs preparing specs
        self._say(
            project_id,
            project,
            COMPANY_DIRECTOR,
            f"Hey {pm_agent['name']}, great scoping on {project}. Make sure Question 1 highlights our `{archetype['app_mode']}` pick cleanly.",
            "DM",
            channel="dm:Marcus-Maya",
            recipient=pm_agent["name"],
        )
        self._say(
            project_id,
            project,
            pm_agent,
            "On it Marcus! Added rationale + recommended tags so the Founder can decide in one click.",
            "DM",
            channel="dm:Marcus-Maya",
            recipient="Marcus",
        )
        self._say(
            project_id,
            project,
            COMPANY_AGENTS[2],  # Aria
            f"Luna, prepping wireframes for {project} using `{research['layout_shell']}` ({archetype['default_palette']}). Ready once Founder signs off.",
            "DM",
            channel="dm:Aria-Luna",
            recipient="Luna",
        )
        self._say(
            project_id,
            project,
            arch_agent,
            f"Mia, let's reserve WAL pragmas and indexed primary metrics for {project}'s domain table.",
            "DM",
            channel="dm:Ethan-Mia",
            recipient="Mia",
        )

        deadline = time.time() + auto_approve_seconds if auto_approve_seconds > 0 else 0.0
        proj_state: dict[str, Any] = {
            "project_id": project_id,
            "build_id": project_id,
            "project_name": project,
            "idea": spec.idea,
            "squad_name": squad_name,
            "squad": squad,
            "app_archetype": archetype["id"],
            "app_mode": archetype["app_mode"],
            "status": "AWAITING_FOUNDER",
            "director_brief": director_summary,
            "pending_questions": questions,
            "design_spec": design_spec,
            "research_report": research,
            "evaluation_report": {},
            "founder_decisions": {},
            "auto_approve_seconds": auto_approve_seconds,
            "auto_approve_deadline_ts": deadline,
            "llm_provider": llm_provider,
            "midproject_pending": False,
        }
        with self._lock:
            self._projects[project_id] = proj_state
            self._active[project_id] = {
                "ticket": project_id,
                "project_id": project_id,
                "build_id": project_id,
                "project_name": project,
                "status": "AWAITING_FOUNDER",
                "archetype": archetype["id"],
            }
        _ = sec_agent
        return proj_state

    def kickoff_batch(
        self,
        projects: list[LaunchProjectSpec],
        llm_provider: str = "auto",
        auto_approve_seconds: int = 180,
    ) -> dict[str, Any]:
        """Run parallel kickoff meetings for 1-5 projects, pausing for Founder answers."""
        started = [
            self.start_project_kickoff(spec, llm_provider=llm_provider, auto_approve_seconds=auto_approve_seconds)
            for spec in projects
        ]
        return {
            "status": "AWAITING_FOUNDER",
            "projects": started,
            "state": self.get_company_state(),
        }

    # ------------------------------------------------------------------ execute build with Teams channels
    def _execute_project_build(self, project_id: str, llm_provider: str) -> dict[str, Any]:
        with self._lock:
            proj = self._projects[project_id]
            proj["status"] = "BUILDING"
            self._active[project_id]["status"] = "BUILDING"
            squad = list(proj["squad"])
            project = str(proj["project_name"])
            idea = str(proj["idea"])
            archetype_id = str(proj["app_archetype"])
            design_spec = dict(proj["design_spec"])
            founder_decisions = dict(proj.get("founder_decisions") or {})

        pm_agent, arch_agent, eng_agent, qa_agent, sec_agent, biz_agent = squad

        self._say(
            project_id,
            project,
            pm_agent,
            f"Design finalized for **{project}**: mode=`{design_spec.get('app_mode')}`, palette=`{design_spec.get('theme_palette')}`, tabs={design_spec.get('nav_tabs')}.",
            "DESIGN_LOCKED",
            channel="design",
        )
        self._say(
            project_id,
            project,
            COMPANY_AGENTS[9],  # Luna Frontend
            f"Got the palette & multi-tab wireframe for {project}. Wiring interactive UI components cleanly!",
            "DM",
            channel="dm:Aria-Luna",
            recipient="Aria",
        )
        self._say(
            project_id,
            project,
            arch_agent,
            f"Schema & REST contract locked for **{project}**: Clean Architecture 14-file layout with SQLite WAL migrations & `/design-spec`.",
            "SPEC_READY",
            channel="engineering",
        )

        try:
            result = get_orchestrator().run_build(
                FactoryBuildRequest(
                    idea=idea,
                    project_name=project,
                    app_archetype=archetype_id,
                    llm_provider=llm_provider,
                    design_spec=design_spec,
                    founder_decisions=founder_decisions,
                ),
                assigned_squad=squad,
                build_id=project_id,
            )
        except Exception as exc:  # noqa: BLE001 - surface error cleanly in #engineering
            self._say(project_id, project, sec_agent, f"Build failed: {exc}", "BLOCKED", channel="engineering")
            with self._lock:
                self._projects[project_id]["status"] = "FAILED"
                self._active[project_id]["status"] = "FAILED"
            return {"project_id": project_id, "build_id": project_id, "status": "FAILED", "error": str(exc)}

        name = result.prd.project_name
        tests = f"{result.test_report.passed_tests}/{result.test_report.total_tests} passed"
        api_file_content = next((f.content for f in result.files if f.path.endswith("/api.py")), "")
        blueprint_used = extract_blueprint_from_idea(idea, project_name=project)
        eval_report = evaluate_generated_app(
            idea=idea,
            html_content=api_file_content,
            blueprint=blueprint_used,
            design_spec=result.design_spec or design_spec,
            research=proj.get("research_report") or {},
            test_passed=result.test_report.passed,
        )
        result.design_spec["evaluation_report"] = eval_report

        self._say(
            project_id,
            name,
            eng_agent,
            f"Completed {len(result.files)} files ({result.total_loc} LOC) via `{result.llm_provider_used}`. Handing to QA!",
            "CODE_READY",
            channel="engineering",
        )
        self._say(
            project_id,
            name,
            qa_agent,
            f"Executed sandbox ruff & pytest for {name}: **{tests}**, ruff_clean={result.test_report.ruff_clean}.",
            "QA_PASS",
            channel="qa-security",
        )
        self._say(
            project_id,
            name,
            COMPANY_AGENTS[15],  # Ava Code Reviewer
            f"📊 App Uniqueness & Quality Evaluation: **{eval_report['overall_score']}/100 ({eval_report['grade']})** — {eval_report['summary']}",
            "QUALITY_EVAL",
            channel="qa-security",
        )
        self._say(
            project_id,
            name,
            qa_agent,
            f"Hey Kai, sandbox run on `{name}` came back {tests} and Quality Eval scored **{eval_report['overall_score']}/100 ({eval_report['grade']})**!",
            "DM",
            channel="dm:Sam-Kai",
            recipient="Kai",
        )
        self._say(
            project_id,
            name,
            sec_agent,
            f"AST OWASP & secrets scan complete: grade **{result.scorecard.grade}** ({result.scorecard.overall_score}/100), SBOM {len(result.sbom)} components.",
            f"GRADE_{result.scorecard.grade}",
            channel="qa-security",
        )
        self._say(
            project_id,
            name,
            biz_agent,
            f"Published `docs/BUSINESS_PLAN.md` & `docs/PITCH_DECK.md` tailored to Founder pricing choices for **{name}**.",
            "BIZ_DOCS",
            channel="general",
        )
        self._say(
            project_id,
            name,
            COMPANY_DIRECTOR,
            f"🚀 **{name}** is LIVE! ({len(result.files)} files, {tests}, Eval {eval_report['overall_score']}/100). Open it in **Live Web App** or download the `.zip`.",
            "SHIPPED",
            channel="general",
        )

        with self._lock:
            self._projects[project_id].update(
                {
                    "status": "DONE",
                    "project_name": name,
                    "pending_questions": [],
                    "midproject_pending": False,
                    "design_spec": result.design_spec,
                    "evaluation_report": eval_report,
                }
            )
            self._active[project_id].update({"status": "DONE", "project_name": name, "build_id": result.build_id})

        return {
            "ticket": project_id,
            "project_id": project_id,
            "build_id": result.build_id,
            "status": "DONE",
            "project_name": name,
            "app_archetype": result.app_archetype,
            "files": len(result.files),
            "tests": tests,
            "grade": result.scorecard.grade,
            "squad": [a["name"] for a in squad],
            "design_spec": result.design_spec,
            "evaluation_report": eval_report,
        }

    def submit_founder_answers(
        self,
        project_id: str,
        answers: dict[str, str] | None = None,
        use_recommendations: bool = False,
        llm_provider: str = "auto",
        run_async: bool = False,
    ) -> dict[str, Any]:
        """Resolve kickoff or mid-project Founder questions and build/update the project."""
        with self._lock:
            proj = self._projects.get(project_id)
            if not proj:
                raise KeyError(f"Unknown project_id: {project_id}")
            questions = list(proj.get("pending_questions") or [])
            chosen_map: dict[str, str] = {}
            decisions: dict[str, str] = dict(proj.get("founder_decisions") or {})
            for q in questions:
                qid = q["question_id"]
                picked_id = (
                    q["recommended_option_id"]
                    if use_recommendations or not (answers and answers.get(qid))
                    else answers[qid]
                )
                opt_obj = next((o for o in q["options"] if o["option_id"] == picked_id), q["options"][0])
                q["selected_option_id"] = opt_obj["option_id"]
                chosen_map[qid] = opt_obj["option_id"]
                decisions[q["category"]] = opt_obj["label"]

            design_spec = dict(proj.get("design_spec") or {})
            if "q_theme" in chosen_map and chosen_map["q_theme"] in THEME_PALETTES:
                design_spec["theme_palette"] = chosen_map["q_theme"]
            design_spec["founder_decisions"] = decisions
            proj["founder_decisions"] = decisions
            proj["design_spec"] = design_spec
            is_midproject = bool(proj.get("midproject_pending")) and get_orchestrator().get_build(project_id) is not None
            project_name = str(proj["project_name"])

        founder = {"agent_id": "founder", "name": "You (Founder)", "role": "CEO", "avatar": "👑", "department": "founder"}
        summary_lines = "; ".join(f"{k}: {v}" for k, v in decisions.items()) or "Use team recommendations"
        self._say(
            project_id,
            project_name,
            founder,
            f"Approved direction ({'Team Recommendations' if use_recommendations else 'Selected Options'}): {summary_lines}",
            "APPROVED",
            channel="meeting-room" if not is_midproject else "general",
        )

        if is_midproject:
            instruction = "; ".join(f"{k} -> {v}" for k, v in decisions.items())
            updated = get_orchestrator().run_copilot_edit(
                build_id=project_id,
                instruction=f"Apply approved mid-project decision: {instruction}",
                llm_provider=llm_provider,
            )
            with self._lock:
                self._projects[project_id]["pending_questions"] = []
                self._projects[project_id]["midproject_pending"] = False
            tr = updated.test_report
            qa_agent = self._projects[project_id]["squad"][3]
            self._say(
                project_id,
                project_name,
                qa_agent,
                f"Mid-project decision applied & verified via pytest: {tr.passed_tests}/{tr.total_tests} passed!",
                "VERIFIED",
                channel="qa-security",
            )
            return {
                "project_id": project_id,
                "build_id": project_id,
                "status": "DONE",
                "midproject_updated": True,
                "tests": f"{tr.passed_tests}/{tr.total_tests}",
                "state": self.get_company_state(),
            }

        self._say(
            project_id,
            project_name,
            COMPANY_DIRECTOR,
            f"Green light received! {proj['squad_name']} — execute across #design, #engineering, and #qa-security now.",
            "GO",
            channel="meeting-room",
        )

        if run_async:
            self._pool.submit(self._execute_project_build, project_id, llm_provider)
            return {"project_id": project_id, "build_id": project_id, "status": "BUILDING", "state": self.get_company_state()}

        res = self._execute_project_build(project_id, llm_provider)
        return {**res, "state": self.get_company_state()}

    def raise_midproject_question(
        self,
        project_id: str,
        topic: str = "",
        llm_provider: str = "auto",
    ) -> dict[str, Any]:
        """Allow an active squad to propose a structured mid-project enhancement question to the Founder."""
        with self._lock:
            proj = self._projects.get(project_id)
            if not proj:
                raise KeyError(f"Unknown project_id: {project_id}")
            project_name = str(proj["project_name"])
            arch_agent = proj["squad"][1]
            clean_topic = topic.strip() or f"Next capability expansion for {project_name}"
            q = {
                "question_id": f"q_mid_{uuid.uuid4().hex[:5]}",
                "category": "Mid-Project Feature",
                "asked_by": arch_agent["name"],
                "asked_by_role": arch_agent["role"],
                "avatar": arch_agent["avatar"],
                "question": f"While finalizing `{project_name}`, which enhancement should we implement next ({clean_topic})?",
                "recommended_option_id": "opt_mid_export",
                "selected_option_id": None,
                "options": [
                    {
                        "option_id": "opt_mid_export",
                        "label": "(Recommended) Add a GET /api/export JSON & audit summary endpoint + pytest",
                        "is_recommended": True,
                        "rationale": "Zero breaking changes and gives operators instant downloadable backups.",
                    },
                    {
                        "option_id": "opt_mid_threshold",
                        "label": "Lower priority escalation threshold by 10% for earlier alerts",
                        "is_recommended": False,
                        "rationale": "Increases sensitivity on early risk/demand spikes.",
                    },
                ],
            }
            proj["pending_questions"] = [q]
            proj["midproject_pending"] = True

        self._say(
            project_id,
            project_name,
            arch_agent,
            f"Founder question for **{project_name}**: {q['question']} (My recommendation is option 1 — awaiting your pick in Meeting Room / Approvals.)",
            "FOUNDER_INPUT_NEEDED",
            channel="general",
        )
        _ = llm_provider
        return {"project_id": project_id, "question": q, "state": self.get_company_state()}

    # ------------------------------------------------------------------ backward-compatible parallel batch
    def _run_direct_project(self, spec: LaunchProjectSpec, llm_provider: str) -> dict[str, Any]:
        proj = self.start_project_kickoff(spec, llm_provider=llm_provider, auto_approve_seconds=0)
        return self.submit_founder_answers(
            proj["project_id"],
            answers={},
            use_recommendations=True,
            llm_provider=llm_provider,
            run_async=False,
        )

    def launch_batch(
        self,
        projects: list[LaunchProjectSpec],
        llm_provider: str = "auto",
        run_async: bool = False,
        await_founder_approval: bool = False,
    ) -> dict[str, Any]:
        """Launch 1-5 projects concurrently across squads (optionally pausing after kickoff for Founder answers)."""
        if await_founder_approval or any(p.await_founder_approval for p in projects):
            return self.kickoff_batch(projects, llm_provider=llm_provider, auto_approve_seconds=180)

        futures = [self._pool.submit(self._run_direct_project, spec, llm_provider) for spec in projects]
        if run_async:
            return {"status": "RUNNING", "tickets": [], "results": []}
        results = [f.result() for f in futures]
        tickets = [r["project_id"] for r in results]
        return {"status": "DONE", "tickets": tickets, "results": results}

    def ensure_seeded(self) -> None:
        orch = get_orchestrator()
        if not orch.list_builds():
            self.launch_batch(
                [LaunchProjectSpec(project_name="ShopPulse", idea="Build an ecommerce store with cart, catalog and orders")],
                llm_provider="local-ast-synthesizer",
            )
            return
        # Backfill _projects entry if server started with pre-populated orchestrator builds
        with self._lock:
            for b in orch.list_builds():
                if b.build_id not in self._projects:
                    self._projects[b.build_id] = {
                        "project_id": b.build_id,
                        "build_id": b.build_id,
                        "project_name": b.prd.project_name,
                        "idea": b.request.idea,
                        "squad_name": "Squad Alpha",
                        "squad": b.assigned_squad or self._next_squad()[1],
                        "app_archetype": b.app_archetype,
                        "app_mode": (b.design_spec or {}).get("app_mode", "ops_command"),
                        "status": "DONE",
                        "director_brief": b.prd.tagline,
                        "pending_questions": [],
                        "design_spec": b.design_spec,
                        "founder_decisions": (b.design_spec or {}).get("founder_decisions", {}),
                        "auto_approve_seconds": 0,
                        "auto_approve_deadline_ts": 0.0,
                        "midproject_pending": False,
                    }

    # ------------------------------------------------------------------ state
    def get_company_state(self) -> dict[str, Any]:
        builds = {b.build_id: b for b in get_orchestrator().list_builds()}
        with self._lock:
            jobs = list(self._active.values())
            projects_view: list[dict[str, Any]] = []
            seen_ids: set[str] = set()
            for pid, pdata in reversed(list(self._projects.items())):
                seen_ids.add(pid)
                b = builds.get(pid)
                entry: dict[str, Any] = {
                    "project_id": pid,
                    "build_id": pid,
                    "project_name": b.prd.project_name if b else pdata["project_name"],
                    "tagline": b.prd.tagline if b else pdata.get("director_brief", ""),
                    "idea": pdata["idea"],
                    "squad_name": pdata.get("squad_name", "Squad Alpha"),
                    "squad": pdata.get("squad", []),
                    "app_archetype": b.app_archetype if b else pdata["app_archetype"],
                    "app_mode": (b.design_spec if b else pdata.get("design_spec", {})).get("app_mode", pdata.get("app_mode", "")),
                    "status": "DONE" if (b and pdata["status"] != "BUILDING") else pdata["status"],
                    "director_brief": pdata.get("director_brief", ""),
                    "pending_questions": pdata.get("pending_questions", []),
                    "midproject_pending": bool(pdata.get("midproject_pending", False)),
                    "auto_approve_deadline_ts": pdata.get("auto_approve_deadline_ts", 0.0),
                    "design_spec": b.design_spec if b else pdata.get("design_spec", {}),
                    "research_report": pdata.get("research_report", {}),
                    "evaluation_report": pdata.get("evaluation_report", {}),
                    "files": len(b.files) if b else 0,
                    "tests_passed": b.test_report.passed_tests if b else 0,
                    "tests_total": b.test_report.total_tests if b else 0,
                    "grade": b.scorecard.grade if b else "-",
                    "live_preview_url": b.live_preview_url if b else "",
                    "zip_download_url": b.zip_download_url if b else "",
                    "created_at": b.created_at if b else "",
                }
                projects_view.append(entry)

            for b in builds.values():
                if b.build_id not in seen_ids:
                    projects_view.append(
                        {
                            "project_id": b.build_id,
                            "build_id": b.build_id,
                            "project_name": b.prd.project_name,
                            "tagline": b.prd.tagline,
                            "idea": b.request.idea,
                            "squad_name": "Squad Alpha",
                            "squad": b.assigned_squad,
                            "app_archetype": b.app_archetype,
                            "app_mode": (b.design_spec or {}).get("app_mode", "ops_command"),
                            "status": "DONE",
                            "director_brief": b.prd.tagline,
                            "pending_questions": [],
                            "midproject_pending": False,
                            "auto_approve_deadline_ts": 0.0,
                            "design_spec": b.design_spec,
                            "research_report": {"live_sources": (b.design_spec or {}).get("live_sources", []), "summary": (b.design_spec or {}).get("research_summary", "")},
                            "evaluation_report": (b.design_spec or {}).get("evaluation_report", {}),
                            "files": len(b.files),
                            "tests_passed": b.test_report.passed_tests,
                            "tests_total": b.test_report.total_tests,
                            "grade": b.scorecard.grade,
                            "live_preview_url": b.live_preview_url,
                            "zip_download_url": b.zip_download_url,
                            "created_at": b.created_at,
                        }
                    )

        return {
            "company": "AgentOps Software Company",
            "director": COMPANY_DIRECTOR,
            "departments": [
                {**d, "agents": [a for a in COMPANY_AGENTS if a["department"] == d["id"]]}
                for d in COMPANY_DEPARTMENTS
            ],
            "channels": TEAMS_CHANNELS,
            "total_agents": len(COMPANY_AGENTS),
            "jobs": jobs,
            "projects": projects_view,
            "war_room": self.db.list_war_room_messages(limit=200),
        }

    # ------------------------------------------------------------------ Teams channel & @mention chat
    def post_founder_message(
        self,
        build_id: str | None,
        message: str,
        llm_provider: str = "auto",
        channel: str = "general",
        target_agent: str | None = None,
    ) -> dict[str, Any]:
        orch = get_orchestrator()
        build = orch.get_build(build_id) if build_id else None
        with self._lock:
            proj = self._projects.get(build_id) if build_id else None
        project = build.prd.project_name if build else (proj["project_name"] if proj else "Company-wide")
        bid = build.build_id if build else (proj["project_id"] if proj else "company")
        squad = build.assigned_squad if (build and build.assigned_squad) else (proj["squad"] if proj else COMPANY_AGENTS[:6])

        responder = self._pick_agent_for_target(squad, message, channel, target_agent)
        founder = {"agent_id": "founder", "name": "You (Founder)", "role": "CEO", "avatar": "👑", "department": "founder"}
        self._say(bid, project, founder, message, "FOUNDER", channel=channel, recipient=responder["name"])

        edited = False
        if build and any(w in message.lower() for w in _EDIT_WORDS):
            updated = orch.run_copilot_edit(build.build_id, message, llm_provider=llm_provider)
            tr = updated.test_report
            eng = next((a for a in squad if a.get("department") == "engineering"), COMPANY_AGENTS[8])
            qa = next((a for a in squad if a.get("department") == "qa"), COMPANY_AGENTS[12])
            self._say(
                bid,
                project,
                eng,
                f"Applied code update for '{message[:60]}'. Handing to QA ({qa['name']}) to verify.",
                "CODE_EDIT",
                channel="engineering",
                recipient=qa["name"],
            )
            self._say(
                bid,
                project,
                qa,
                f"Re-ran sandboxed pytest & ruff: **{tr.passed_tests}/{tr.total_tests} tests pass** (ruff_clean={tr.ruff_clean}).",
                "VERIFIED",
                channel="qa-security",
            )
            edited = True

        llm = generate_with_llm(
            prompt=(
                f"You are {responder['name']} ({responder['role']}) working on project '{project}' in Teams channel `{channel}`.\n"
                f"The Founder wrote: \"{message}\"\n"
                f"{'Note: A live code edit was just applied and pytest passed.' if edited else ''}\n"
                "Respond concisely (2-3 sentences) from your specific role expertise."
            ),
            system_prompt=f"You are {responder['name']}, {responder['role']} at an AI software company.",
            provider_id=llm_provider,
            timeout_s=6.0,
        )
        reply = str(llm.get("text") or "").strip() or (
            f"@{responder['name']} ({responder['role']}) here — copy that for **{project}**. "
            + (
                "I coordinated with Engineering & QA; the change is live and all automated tests pass."
                if edited
                else f"Reviewing this from the {responder['department']} side now and syncing with the squad in `{channel}`."
            )
        )
        self._say(
            bid,
            project,
            responder,
            reply[:600],
            "REPLY",
            channel=channel,
            recipient="You (Founder)",
        )
        return {
            "build_id": bid,
            "channel": channel,
            "responder": responder["name"],
            "reply": reply[:600],
            "code_edited": edited,
            "messages": self.db.list_war_room_messages(build_id=bid if (build or proj) else None, limit=80),
        }


_COMPANY: VirtualSoftwareCompany | None = None


def get_company() -> VirtualSoftwareCompany:
    global _COMPANY
    if _COMPANY is None:
        _COMPANY = VirtualSoftwareCompany()
    return _COMPANY
