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
    assert "Interactive Daily Time-Slot Schedule" in prev1
    assert "4-Stage Interactive Kanban Pipeline" in prev2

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
