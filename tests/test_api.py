"""FastAPI integration tests covering 7-tab IDE, builds, Co-Pilot, .zip Import, SQLite DB, LLM hub & Evals."""

from __future__ import annotations

import io
import zipfile

from fastapi.testclient import TestClient

from agentops_factory.api import app

client = TestClient(app)


def test_health_and_ide_page() -> None:
    h = client.get("/health")
    assert h.status_code == 200
    body = h.json()
    assert body["status"] == "ok"
    assert body["version"] == "0.4.0"
    assert body["mcp_tools"] == 12
    assert body["database"] == "sqlite-wal"

    home = client.get("/")
    assert home.status_code == 200
    assert "AgentOps Enterprise Software Factory" in home.text
    assert "/api/database/overview" in home.text


def test_create_build_live_preview_copilot_and_tickets() -> None:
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
    assert len(bld["files"]) == 14
    assert len(bld["sprint_tickets"]) == 6
    assert len(bld["adr_records"]) == 2
    assert len(bld["sbom"]) >= 6

    prev = client.get(f"/api/builds/{bid}/preview")
    assert prev.status_code == 200
    assert "__FACTORY_PROXY_URL" in prev.text
    assert "ShieldGate" in prev.text

    cop = client.post(
        f"/api/builds/{bid}/copilot",
        json={"instruction": "Add GET /api/version service info route"},
    )
    assert cop.status_code == 200
    assert cop.json()["test_report"]["passed"] is True

    ver = client.post(
        f"/api/builds/{bid}/try-endpoint",
        json={"method": "GET", "path": "/api/version"},
    )
    assert ver.status_code == 200
    assert ver.json()["status_code"] == 200

    hist = client.get(f"/api/builds/{bid}/file-history")
    assert hist.status_code == 200
    assert any(v["version"] == 2 for v in hist.json()["versions"])

    tkt_post = client.post(
        f"/api/builds/{bid}/tickets",
        json={"title": "Add Prometheus metrics middleware", "status": "IN_PROGRESS", "priority": "P1"},
    )
    assert tkt_post.status_code == 200
    assert tkt_post.json()["ticket"]["ticket_key"].startswith("ENG-")


def test_zip_import_database_memory_and_llm_hub() -> None:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("sample_repo/Dockerfile", "FROM python:3.12-slim\nUSER appuser\n")
        zf.writestr("sample_repo/app.py", '"""Math utilities."""\n\n\ndef add(a: int, b: int) -> int:\n    """Add two integers."""\n    return a + b\n')
        zf.writestr("sample_repo/tests/test_math.py", '"""Math tests."""\n\nfrom app import add\n\n\ndef test_add() -> None:\n    assert add(2, 3) == 5\n')

    imp = client.post(
        "/api/builds/import-zip?project_name=SampleMathRepo",
        content=buf.getvalue(),
        headers={"Content-Type": "application/zip"},
    )
    assert imp.status_code == 200
    body = imp.json()
    assert body["prd"]["project_name"] == "SampleMathRepo"
    assert body["test_report"]["passed"] is True
    assert body["scorecard"]["release_approved"] is True

    mem_create = client.post(
        "/api/memories",
        json={
            "title": "API Rate Limit Guard",
            "content": "Protect public endpoints with Redis token-bucket throttling.",
            "tags": ["ratelimit", "security"],
        },
    )
    assert mem_create.status_code == 200
    mem_search = client.get("/api/memories?q=ratelimit")
    assert mem_search.status_code == 200
    assert any("Rate Limit" in m["title"] for m in mem_search.json()["memories"])

    ov = client.get("/api/database/overview")
    assert ov.status_code == 200
    assert ov.json()["table_counts"]["projects"] >= 1
    assert ov.json()["table_counts"]["agent_memories"] >= 5

    provs = client.get("/api/llm/providers")
    assert provs.status_code == 200
    assert len(provs.json()["providers"]) == 7

    llm_ping = client.post(
        "/api/llm/test",
        json={"provider_id": "local-ast-synthesizer"},
    )
    assert llm_ping.status_code == 200
    assert llm_ping.json()["provider_used"] == "local-ast-synthesizer"
