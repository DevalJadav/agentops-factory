"""Tests for the virtual software company (departments, parallel launches, War-Room chat)."""

from fastapi.testclient import TestClient

from agentops_factory.api import app
from agentops_factory.archetypes import detect_app_archetype
from agentops_factory.company import COMPANY_AGENTS, COMPANY_DEPARTMENTS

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


def test_company_state_endpoint() -> None:
    r = client.get("/api/company/state")
    assert r.status_code == 200
    body = r.json()
    assert len(body["departments"]) == 6
    assert body["total_agents"] == 24
    assert body["projects"]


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
