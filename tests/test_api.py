"""FastAPI integration tests covering IDE serving, builds, live preview proxy, file editing, and evals."""

from __future__ import annotations

from fastapi.testclient import TestClient

from agentops_factory.api import app

client = TestClient(app)


def test_health_and_ide_page() -> None:
    h = client.get("/health")
    assert h.status_code == 200
    body = h.json()
    assert body["status"] == "ok"
    assert body["agents"] == 6
    assert body["mcp_tools"] == 8

    home = client.get("/")
    assert home.status_code == 200
    assert "AgentOps Software Factory" in home.text
    assert "/api/builds" in home.text


def test_create_build_live_preview_and_endpoint_execution() -> None:
    res = client.post(
        "/api/builds",
        json={
            "idea": "Build ShieldGate LLM prompt injection firewall",
            "blueprint_id": "ai-prompt-firewall",
            "inject_fault_demo": True,
        },
    )
    assert res.status_code == 200
    bld = res.json()
    bid = bld["build_id"]
    assert bld["test_report"]["passed"] is True
    assert bld["test_report"]["self_healed"] is True
    assert len(bld["files"]) == 9

    # Live HTML preview embeds proxy variable
    prev = client.get(f"/api/builds/{bid}/preview")
    assert prev.status_code == 200
    assert "__FACTORY_PROXY_URL" in prev.text
    assert "ShieldGate" in prev.text

    # Execute generated REST endpoint via TestClient bridge
    try_get = client.post(f"/api/builds/{bid}/try-endpoint", json={"method": "GET", "path": "/api/items"})
    assert try_get.status_code == 200
    assert try_get.json()["status_code"] == 200
    assert len(try_get.json()["response"]) >= 2

    try_sim = client.post(
        f"/api/builds/{bid}/try-endpoint",
        json={"method": "POST", "path": "/api/simulate", "payload": {"intensity_multiplier": 1.5, "threshold": 60.0}},
    )
    assert try_sim.status_code == 200
    assert try_sim.json()["response"]["simulated_escalated"] >= try_sim.json()["response"]["baseline_escalated"]

    # Download zip artifact
    dl = client.get(f"/api/builds/{bid}/download")
    assert dl.status_code == 200
    assert dl.headers["content-type"] == "application/zip"
    assert dl.content[:2] == b"PK"


def test_live_file_edit_retest_and_mcp_routes() -> None:
    builds_resp = client.get("/api/builds")
    assert builds_resp.status_code == 200
    builds = builds_resp.json()["builds"]
    assert len(builds) >= 1
    bid = builds[0]["build_id"]

    readme_file = next(f for f in builds[0]["files"] if f["path"] == "README.md")
    edited = client.post(
        f"/api/builds/{bid}/edit-file",
        json={"path": "README.md", "content": readme_file["content"] + "\nCustom Smoke Note\n"},
    )
    assert edited.status_code == 200
    assert edited.json()["test_report"]["passed"] is True

    mcp_list = client.get("/mcp/tools")
    assert mcp_list.status_code == 200
    assert len(mcp_list.json()["tools"]) == 8

    mcp_call = client.post(
        "/mcp/invoke",
        json={"tool_name": "audit_repo_readiness", "arguments": {"build_id": bid}},
    )
    assert mcp_call.status_code == 200
    assert mcp_call.json()["result"]["release_approved"] is True

    plans = client.get("/billing/plans")
    assert plans.status_code == 200
    assert len(plans.json()["plans"]) == 3
