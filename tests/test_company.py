"""Tests for v0.4.0 AI Software Company: Director kickoff, Founder Q&A, Teams channels/DMs, failover AI, & custom apps."""

from __future__ import annotations

from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from agentops_factory.api import app
from agentops_factory.archetypes import detect_app_archetype
from agentops_factory.company import COMPANY_AGENTS, COMPANY_DEPARTMENTS
from agentops_factory.database import get_db
from agentops_factory.llm_gateway import generate_with_llm

client = TestClient(app)


def test_roster_has_6_departments_and_24_agents() -> None:
    assert len(COMPANY_DEPARTMENTS) == 6
    assert len(COMPANY_AGENTS) == 24
    assert len({a["agent_id"] for a in COMPANY_AGENTS}) == 24


def test_archetype_detection_varies_by_idea() -> None:
    ids = {
        detect_app_archetype("online store with cart and checkout")["id"],
        detect_app_archetype("crm kanban pipeline for sales deals")["id"],
        detect_app_archetype("quiz game with leaderboard")["id"],
    }
    assert len(ids) == 3


def test_multi_provider_failover_chain() -> None:
    db = get_db()
    db.save_llm_config("groq-cloud", "llama-3.3-70b-versatile", api_key="gsk_test_dummy")
    db.save_llm_config("google-gemini", "gemini-2.5-flash", api_key="AIza_test_dummy")

    calls: list[str] = []

    def fake_post(self: httpx.Client, url: str, **kwargs: object) -> httpx.Response:
        calls.append(url)
        if "groq.com" in url:
            return httpx.Response(429, request=httpx.Request("POST", url), json={"error": "rate_limit"})
        if "googleapis.com" in url:
            return httpx.Response(
                200,
                request=httpx.Request("POST", url),
                json={"candidates": [{"content": {"parts": [{"text": "READY_FROM_GEMINI"}]}}]},
            )
        raise AssertionError(f"Unexpected URL: {url}")

    try:
        with patch.object(httpx.Client, "post", fake_post):
            res = generate_with_llm("Say ready", "Be terse", provider_id="groq-cloud")
        assert res["live_neural_llm"] is True
        assert res["provider_used"] == "google-gemini"
        assert res["text"] == "READY_FROM_GEMINI"
        assert res["failover_chain_tried"][:2] == ["groq-cloud", "google-gemini"]
    finally:
        # Clean test keys so offline tests never hit external hosts
        db.save_llm_config("groq-cloud", "llama-3.3-70b-versatile", api_key="")
        db.save_llm_config("google-gemini", "gemini-2.5-flash", api_key="")
        with db._connect() as conn:
            conn.execute("DELETE FROM llm_configs WHERE provider_id IN ('groq-cloud', 'google-gemini')")
            conn.commit()


def test_director_kickoff_founder_answers_teams_channels_and_custom_apps() -> None:
    kickoff = client.post(
        "/api/company/projects/kickoff",
        json={
            "projects": [
                {"project_name": "SkillSwap", "idea": "Skill trading marketplace with time credits and leaderboard"},
                {"project_name": "MediQueue", "idea": "Clinic appointment booking calendar and patient queue tracker"},
                {"project_name": "LeadNest", "idea": "Agency crm kanban board for deals and clients"},
            ],
            "llm_provider": "local-ast-synthesizer",
            "auto_approve_seconds": 180,
        },
    )
    assert kickoff.status_code == 200
    kdata = kickoff.json()
    assert kdata["status"] == "AWAITING_FOUNDER"
    projs = kdata["projects"]
    assert len(projs) == 3

    # Distinct modes and recommended questions for each project
    modes = {p["app_mode"] for p in projs}
    assert modes == {"marketplace_swap", "booking_planner", "kanban_crm"}
    first = projs[0]
    assert len(first["pending_questions"]) == 4
    for q in first["pending_questions"]:
        assert any(opt["is_recommended"] for opt in q["options"])

    # Check #meeting-room and 1-on-1 DM populated during kickoff
    mr = client.get(f"/api/company/messages?project_id={first['project_id']}&channel=meeting-room")
    assert mr.status_code == 200
    assert len(mr.json()["messages"]) >= 5

    dm = client.get(f"/api/company/messages?project_id={first['project_id']}&channel=dm:Marcus-Maya")
    assert dm.status_code == 200
    assert len(dm.json()["messages"]) >= 2

    # Answer first project explicitly choosing amber_gold theme + build all 3 projects
    ans0 = client.post(
        f"/api/company/projects/{first['project_id']}/answer",
        json={
            "answers": {"q_theme": "amber_gold"},
            "use_recommendations": False,
            "llm_provider": "local-ast-synthesizer",
        },
    )
    assert ans0.status_code == 200
    b0 = ans0.json()
    assert b0["status"] == "DONE"
    assert b0["files"] == 14
    assert b0["design_spec"]["theme_palette"] == "amber_gold"

    # Build the other two using 1-click recommendations
    for p in projs[1:]:
        ans = client.post(
            f"/api/company/projects/{p['project_id']}/answer",
            json={"use_recommendations": True, "llm_provider": "local-ast-synthesizer"},
        )
        assert ans.status_code == 200
        assert ans.json()["status"] == "DONE"

    # Verify each live generated UI has tailored interactive widgets + /design-spec
    prev0 = client.get(f"/api/builds/{projs[0]['project_id']}/preview").text
    prev1 = client.get(f"/api/builds/{projs[1]['project_id']}/preview").text
    prev2 = client.get(f"/api/builds/{projs[2]['project_id']}/preview").text
    assert "Interactive Exchange Catalog" in prev0
    assert "Palette: amber_gold" in prev0
    assert "shell-marketplace" in prev0
    assert "Priority / Flagged" not in prev0
    assert "Catalog Listings" in prev0
    assert "Interactive Daily Time-Slot Schedule" in prev1
    assert "shell-scheduler" in prev1
    assert "4-Stage Interactive Kanban Pipeline" in prev2
    assert "shell-kanban" in prev2
    assert b0["evaluation_report"]["overall_score"] >= 90
    assert b0["evaluation_report"]["passed"] is True

    spec_resp = client.post(
        f"/api/builds/{projs[0]['project_id']}/try-endpoint",
        json={"method": "GET", "path": "/design-spec"},
    )
    assert spec_resp.status_code == 200
    assert spec_resp.json()["response"]["theme_palette"] == "amber_gold"

    # Verify Teams channels populated post-build
    for ch in ("design", "engineering", "qa-security", "general", "dm:Sam-Kai"):
        cm = client.get(f"/api/company/messages?project_id={first['project_id']}&channel={ch}")
        assert cm.status_code == 200
        assert len(cm.json()["messages"]) >= 1

    # @mention an agent specifically in #design
    mention_res = client.post(
        "/api/company/war-room/chat",
        json={
            "build_id": first["project_id"],
            "channel": "design",
            "message": "@Aria what palette are we running?",
            "llm_provider": "local-ast-synthesizer",
        },
    )
    assert mention_res.status_code == 200
    assert mention_res.json()["responder"] == "Aria"

    # Raise & resolve a mid-project question
    ask_mid = client.post(
        f"/api/company/projects/{first['project_id']}/ask-question",
        json={"topic": "Data export endpoint", "llm_provider": "local-ast-synthesizer"},
    )
    assert ask_mid.status_code == 200
    assert ask_mid.json()["question"]["question_id"].startswith("q_mid_")

    resolve_mid = client.post(
        f"/api/company/projects/{first['project_id']}/answer",
        json={"use_recommendations": True, "llm_provider": "local-ast-synthesizer"},
    )
    assert resolve_mid.status_code == 200
    assert resolve_mid.json()["midproject_updated"] is True


def test_parallel_launch_and_war_room_chat() -> None:
    r = client.post(
        "/api/company/launch-batch",
        json={
            "projects": [
                {"idea": "Online plant shop with cart and orders"},
                {"idea": "Quiz game arena with a global leaderboard"},
            ],
            "llm_provider": "local-ast-synthesizer",
        },
    )
    assert r.status_code == 200
    results = r.json()["results"]
    assert len(results) == 2
    assert all(x["status"] == "DONE" and x["files"] == 14 for x in results)
    assert results[0]["squad"] != results[1]["squad"]

    bid = results[0]["build_id"]
    chat = client.post(
        "/api/company/war-room/chat",
        json={"build_id": bid, "message": "What is the status?", "llm_provider": "local-ast-synthesizer"},
    )
    assert chat.status_code == 200
    data = chat.json()
    assert data["reply"]
    assert any(m["department"] == "founder" for m in data["messages"])


def test_web_research_bespoke_entities_and_quality_eval() -> None:
    from agentops_factory.archetypes import (
        build_archetype_html_template,
        default_design_spec_for_idea,
    )
    from agentops_factory.blueprints import extract_blueprint_from_idea
    from agentops_factory.web_research import evaluate_generated_app, run_internet_research

    bp_mkt = extract_blueprint_from_idea("SkillSwap Arena: skill trading marketplace with credits")
    bp_sch = extract_blueprint_from_idea("MediQueue: clinic patient booking calendar and queue")
    bp_crm = extract_blueprint_from_idea("LeadNest: agency crm kanban pipeline for deals")
    bp_gam = extract_blueprint_from_idea("TriviaClash: quiz game tournament with global leaderboard")

    assert bp_mkt.entity.name == "MarketplaceListing"
    assert bp_sch.entity.name == "ScheduleBooking"
    assert bp_crm.entity.name == "PipelineDeal"
    assert bp_gam.entity.name == "ArenaMatch"
    assert all("OPS-9001" not in str(bp.seed_records) for bp in (bp_mkt, bp_sch, bp_crm, bp_gam))

    def fake_get(url: str, **kwargs: object) -> httpx.Response:
        if "wikipedia.org" in url:
            return httpx.Response(200, request=httpx.Request("GET", url), json={"query": {"search": [{"title": "Time-based currency", "snippet": "Skill exchange system"}]}})
        if "api.github.com" in url:
            return httpx.Response(200, request=httpx.Request("GET", url), json={"items": [{"full_name": "skillswap/core", "stargazers_count": 420, "html_url": "https://github.com/skillswap/core", "description": "Peer skill exchange"}]})
        if "hn.algolia.com" in url:
            return httpx.Response(200, request=httpx.Request("GET", url), json={"hits": [{"objectID": "123", "title": "Peer Skill Exchange Launch", "points": 99}]})
        raise AssertionError(url)

    with patch("agentops_factory.web_research.httpx.get", fake_get):
        res = run_internet_research("SkillSwap Arena: skill trading marketplace", allow_network=True)

    assert res["live_web_hits"] == 3
    assert {s["source"] for s in res["live_sources"]} == {"Wikipedia", "GitHub", "HackerNews"}
    assert res["layout_shell"] == "shell-marketplace"
    assert len(res["custom_kpis"]) == 4

    spec = default_design_spec_for_idea("SkillSwap Arena", research=res)
    html = build_archetype_html_template(detect_app_archetype("SkillSwap Arena"), design_spec=spec)
    ev = evaluate_generated_app("SkillSwap Arena", html, bp_mkt, spec, research=res, test_passed=True)
    assert ev["overall_score"] >= 95
    assert ev["grade"] == "A+"


def test_chatbot_app_has_own_brain_and_chatgpt_ui() -> None:
    ko = client.post(
        "/api/company/projects/kickoff",
        json={
            "projects": [{"project_name": "PyTutorBot", "idea": "Build a chatbot application for Python and AI learning"}],
            "llm_provider": "local-ast-synthesizer",
        },
    )
    assert ko.status_code == 200
    proj = ko.json()["projects"][0]
    assert proj["app_mode"] == "ai_copilot_studio"

    ans = client.post(
        f"/api/company/projects/{proj['project_id']}/answer",
        json={"use_recommendations": True, "llm_provider": "local-ast-synthesizer"},
    )
    assert ans.status_code == 200
    built = ans.json()
    assert built["status"] == "DONE"
    assert built["evaluation_report"]["overall_score"] >= 90

    # Verify full-screen ChatGPT/Claude-style chatbot UI (no 4-KPI dashboard strip)
    prev = client.get(f"/api/builds/{proj['project_id']}/preview").text
    assert "chatbotShell" in prev
    assert "personaInput" in prev
    assert "webSearchChk" in prev
    assert "/api/chat" in prev
    assert 'class="kpis"' not in prev

    # Test real multi-turn conversational /api/chat endpoint & SQLite persistence
    c1 = client.post(
        f"/api/builds/{proj['project_id']}/try-endpoint",
        json={"method": "POST", "path": "/api/chat", "payload": {"message": "Hello!", "session_id": "t1", "use_web_search": False}},
    )
    assert c1.status_code == 200
    r1 = c1.json()["response"]
    assert "PyTutorBot" in r1["reply"]
    assert r1["brain_used"]

    c2 = client.post(
        f"/api/builds/{proj['project_id']}/try-endpoint",
        json={"method": "POST", "path": "/api/chat", "payload": {"message": "Show me current workspace records summary", "session_id": "t1", "use_web_search": False}},
    )
    assert c2.status_code == 200
    r2 = c2.json()["response"]
    assert "SQLite" in r2["reply"]
    assert "Guardrail Index:" not in r2["reply"]

    hist = client.post(
        f"/api/builds/{proj['project_id']}/try-endpoint",
        json={"method": "GET", "path": "/api/chat/history?session_id=t1"},
    )
    assert hist.status_code == 200
    assert len(hist.json()["response"]["history"]) == 4


def test_microsoft_github_models_phi4() -> None:
    db = get_db()
    db.save_llm_config("microsoft-github", "Phi-4", api_key="test_github_pat_12345")

    def fake_ms_post(self: httpx.Client, url: str, **kwargs: object) -> httpx.Response:
        assert "models.inference.ai.azure.com" in url or "models.github.ai" in url
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={"choices": [{"message": {"content": "READY_FROM_MICROSOFT_PHI4"}}]},
        )

    try:
        with patch.object(httpx.Client, "post", fake_ms_post):
            res = generate_with_llm("Say ready", "Be concise", provider_id="microsoft-github")
        assert res["live_neural_llm"] is True
        assert res["provider_used"] == "microsoft-github"
        assert res["model_used"] == "Phi-4"
        assert res["text"] == "READY_FROM_MICROSOFT_PHI4"
    finally:
        db.save_llm_config("microsoft-github", "Phi-4", api_key="")
        with db._connect() as conn:
            conn.execute("DELETE FROM llm_configs WHERE provider_id = 'microsoft-github'")
            conn.commit()



