"""FastAPI service exposing Enterprise SDLC Factory, SQLite Memory Vault, LLM Gateway, Co-Pilot, Zip Import & Evals."""

from __future__ import annotations

import base64
import io
import zipfile
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse

from agentops_factory import __version__
from agentops_factory.agents.pipeline import get_orchestrator
from agentops_factory.blueprints import list_blueprints
from agentops_factory.company import get_company
from agentops_factory.database import get_db
from agentops_factory.eval_suite import run_factory_evals
from agentops_factory.llm_gateway import generate_with_llm, list_llm_providers
from agentops_factory.mcp_tools import invoke_mcp_tool, list_mcp_tools
from agentops_factory.models import (
    CopilotRequest,
    FactoryBuildRequest,
    FactoryBuildResult,
    FileEditRequest,
    FounderAnswerRequest,
    LaunchBatchRequest,
    LLMBatchConfigRequest,
    LLMConfigRequest,
    MCPToolCallRequest,
    MemoryCreateRequest,
    MidProjectQuestionRequest,
    ProjectImportRequest,
    ProjectKickoffRequest,
    TicketUpdateRequest,
    TryEndpointRequest,
    WarRoomChatRequest,
)
from agentops_factory.sandbox import run_sandbox_checks
from agentops_factory.webapp import render_factory_ide


def _ensure_warm_build() -> None:
    get_company().ensure_seeded()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    _ensure_warm_build()
    yield


app = FastAPI(
    title="AgentOps Enterprise Software Factory",
    description="Autonomous AI Software Company: Director Kickoff Meetings, Founder Q&A, Microsoft Teams Channels/DMs, Multi-LLM Failover & Custom Web Apps",
    version="0.5.0",
    lifespan=lifespan,
)


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    """Serve the Microsoft Teams-style AI Software Company Workspace."""
    return HTMLResponse(render_factory_ide())


@app.get("/health")
def health() -> dict[str, Any]:
    """Readiness probe for Docker and cloud deployments."""
    return {
        "status": "ok",
        "service": "agentops-factory",
        "version": "0.5.0",
        "package_version": __version__,
        "agents": 7,
        "mcp_tools": len(list_mcp_tools()),
        "database": "sqlite-wal",
        "mode": "hybrid-llm-and-zero-key-local",
        "billing": "enabled",
    }


@app.get("/api/company/state")
def company_state() -> dict[str, Any]:
    """Director, 6 departments, 24 agents, project statuses, pending Founder questions & Teams feed."""
    _ensure_warm_build()
    return get_company().get_company_state()


@app.get("/api/company/messages")
def company_messages(
    build_id: str | None = None,
    project_id: str | None = None,
    channel: str | None = None,
    limit: int = 150,
) -> dict[str, Any]:
    """List Microsoft Teams messages filtered optionally by project/build_id and channel or 1-on-1 DM."""
    target_id = build_id or project_id
    return {"messages": get_db().list_war_room_messages(build_id=target_id, channel=channel, limit=limit)}


@app.post("/api/company/projects/kickoff")
def company_projects_kickoff(req: ProjectKickoffRequest) -> dict[str, Any]:
    """Start 1-5 projects with a Director kickoff meeting and Founder questions with team recommendations."""
    return get_company().kickoff_batch(
        req.projects,
        llm_provider=req.llm_provider,
        auto_approve_seconds=req.auto_approve_seconds,
    )


@app.post("/api/company/projects/{project_id}/answer")
def company_project_answer(project_id: str, req: FounderAnswerRequest) -> dict[str, Any]:
    """Submit Founder answers (or 1-click team recommendations) to start building or apply mid-project updates."""
    try:
        return get_company().submit_founder_answers(
            project_id=project_id,
            answers=req.answers,
            use_recommendations=req.use_recommendations,
            llm_provider=req.llm_provider,
            run_async=req.run_async,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/company/projects/{project_id}/ask-question")
def company_project_ask_question(project_id: str, req: MidProjectQuestionRequest) -> dict[str, Any]:
    """Ask the assigned squad to propose a structured mid-project decision with options & recommendation."""
    try:
        return get_company().raise_midproject_question(
            project_id=project_id,
            topic=req.topic,
            llm_provider=req.llm_provider,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/company/launch-batch")
def company_launch_batch(req: LaunchBatchRequest) -> dict[str, Any]:
    """Launch 1-5 projects concurrently across squads (or hold for Founder approval if requested)."""
    return get_company().launch_batch(
        req.projects,
        llm_provider=req.llm_provider,
        run_async=req.run_async,
        await_founder_approval=req.await_founder_approval,
    )


@app.post("/api/company/war-room/chat")
def company_war_room_chat(req: WarRoomChatRequest) -> dict[str, Any]:
    """Founder message in a Teams channel or DM (supports @Agent mentions and live code edits)."""
    try:
        return get_company().post_founder_message(
            req.build_id,
            req.message,
            llm_provider=req.llm_provider,
            channel=req.channel,
            target_agent=req.target_agent,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/blueprints")
def get_blueprints() -> dict[str, Any]:
    """List pre-configured industry blueprints."""
    return {"blueprints": [b.model_dump() for b in list_blueprints()]}


@app.get("/api/builds")
def list_builds() -> dict[str, Any]:
    """List recent builds (auto-warming an initial showcase repo if empty)."""
    _ensure_warm_build()
    builds = get_orchestrator().list_builds()
    return {"builds": [b.model_dump() for b in builds]}


@app.post("/api/builds", response_model=FactoryBuildResult)
def create_build(request: FactoryBuildRequest) -> FactoryBuildResult:
    """Run all enterprise factory agents from idea to tested, audited, SQLite-backed repository."""
    return get_orchestrator().run_build(request)


@app.post("/api/builds/import", response_model=FactoryBuildResult)
def import_project_json(req: ProjectImportRequest) -> FactoryBuildResult:
    """Import an existing multi-file project from JSON map, audit AST + pytest + SBOM & persist to SQLite."""
    try:
        return get_orchestrator().import_project_files(
            project_name=req.project_name,
            description=req.description,
            file_map=req.files,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/builds/import-zip", response_model=FactoryBuildResult)
async def import_project_zip(
    request: Request,
    project_name: str = "ImportedProject",
    description: str = "Uploaded .zip repository",
) -> FactoryBuildResult:
    """Import an existing .zip archive (raw application/zip body or JSON {project_name, zip_base64})."""
    ctype = request.headers.get("content-type", "").lower()
    raw_bytes: bytes
    if "application/json" in ctype:
        payload = await request.json()
        project_name = str(payload.get("project_name") or project_name)
        description = str(payload.get("description") or description)
        b64_data = str(payload.get("zip_base64", ""))
        if "," in b64_data:
            b64_data = b64_data.split(",", 1)[1]
        raw_bytes = base64.b64decode(b64_data)
    else:
        raw_bytes = await request.body()

    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Empty zip payload received")

    file_map: dict[str, str] = {}
    try:
        with zipfile.ZipFile(io.BytesIO(raw_bytes), "r") as zf:
            names = [n for n in zf.namelist() if not n.endswith("/")]
            # Strip shared top-level folder prefix if all files share one root directory
            roots = {n.split("/", 1)[0] for n in names if "/" in n}
            strip_prefix = f"{next(iter(roots))}/" if len(roots) == 1 and all("/" in n for n in names) else ""
            for info in zf.infolist():
                if info.is_dir() or info.file_size > 300_000:
                    continue
                rel = info.filename[len(strip_prefix) :] if strip_prefix and info.filename.startswith(strip_prefix) else info.filename
                try:
                    file_map[rel] = zf.read(info.filename).decode("utf-8")
                except UnicodeDecodeError:
                    continue
    except zipfile.BadZipFile as exc:
        raise HTTPException(status_code=400, detail="Uploaded file is not a valid .zip archive") from exc

    try:
        return get_orchestrator().import_project_files(
            project_name=project_name,
            description=description,
            file_map=file_map,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/builds/{build_id}", response_model=FactoryBuildResult)
def get_build(build_id: str) -> FactoryBuildResult:
    """Fetch a single generated or imported repository build by ID."""
    build = get_orchestrator().get_build(build_id)
    if not build:
        raise HTTPException(status_code=404, detail=f"Build `{build_id}` not found")
    return build


@app.get("/api/builds/{build_id}/download")
def download_build_zip(build_id: str) -> FileResponse:
    """Download the verified repository bundle as a .zip archive."""
    orch = get_orchestrator()
    build = orch.get_build(build_id)
    zp = orch.get_zip_path(build_id)
    if not build or not zp or not zp.exists():
        raise HTTPException(status_code=404, detail=f"Zip archive for `{build_id}` not found")
    return FileResponse(
        path=str(zp),
        media_type="application/zip",
        filename=f"{build.prd.package_slug}.zip",
    )


@app.get("/api/builds/{build_id}/preview", response_class=HTMLResponse)
def preview_live_app(build_id: str) -> HTMLResponse:
    """Serve the generated app's interactive UI wired to execute live TestClient requests."""
    orch = get_orchestrator()
    try:
        resp = orch.try_endpoint(build_id=build_id, method="GET", path="/")
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    html = str(resp["response"])
    proxy_script = f'<script>window.__FACTORY_PROXY_URL = "/api/builds/{build_id}/try-endpoint";</script>'
    if "<head>" in html:
        html = html.replace("<head>", f"<head>\n{proxy_script}", 1)
    else:
        html = proxy_script + html
    return HTMLResponse(html)


@app.post("/api/builds/{build_id}/try-endpoint")
def try_generated_endpoint(build_id: str, req: TryEndpointRequest) -> dict[str, Any]:
    """Execute a live REST call against the generated FastAPI service."""
    try:
        return get_orchestrator().try_endpoint(
            build_id=build_id,
            method=req.method,
            path=req.path,
            payload=req.payload,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/builds/{build_id}/edit-file", response_model=FactoryBuildResult)
def edit_build_file(build_id: str, req: FileEditRequest) -> FactoryBuildResult:
    """Update a file inside the generated repo workspace, record version in SQLite, and re-run sandbox pytest + ruff."""
    try:
        return get_orchestrator().edit_file_and_retest(build_id, req.path, req.content)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/builds/{build_id}/copilot", response_model=FactoryBuildResult)
def copilot_modify_repo(build_id: str, req: CopilotRequest) -> FactoryBuildResult:
    """Apply natural-language AI Co-Pilot code edit via Neural LLM / AST patcher and verify via pytest."""
    try:
        return get_orchestrator().run_copilot_edit(
            build_id=build_id,
            instruction=req.instruction,
            target_file=req.target_file,
            llm_provider=req.llm_provider,
            api_key=req.api_key,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/builds/{build_id}/file-history")
def get_build_file_history(build_id: str, path: str | None = None) -> dict[str, Any]:
    """Return multi-version file history from SQLite project_files."""
    return {"build_id": build_id, "versions": get_db().get_file_history(build_id, path=path)}


@app.get("/api/builds/{build_id}/tickets")
def get_build_tickets(build_id: str) -> dict[str, Any]:
    """List Linear/Jira sprint work items persisted in SQLite for this build."""
    return {"build_id": build_id, "tickets": get_db().list_tickets(build_id)}


@app.post("/api/builds/{build_id}/tickets")
def upsert_build_ticket(build_id: str, req: TicketUpdateRequest) -> dict[str, Any]:
    """Create or update a sprint work item inside SQLite."""
    tkt = get_db().upsert_ticket(build_id, req.model_dump())
    return {"ticket": tkt}


@app.post("/api/builds/{build_id}/retest")
def retest_build(build_id: str) -> dict[str, Any]:
    """Re-run ruff + pytest directly inside a build workspace."""
    ws = get_orchestrator().get_workspace(build_id)
    if not ws or not ws.exists():
        raise HTTPException(status_code=404, detail=f"Workspace `{build_id}` not found")
    return run_sandbox_checks(ws)


@app.get("/api/database/overview")
def database_overview() -> dict[str, Any]:
    """Inspect SQLite database tables, size, recent file versions, memories, and audit trail."""
    return get_db().get_database_overview()


@app.get("/api/memories")
def search_memories(q: str = "", limit: int = 12) -> dict[str, Any]:
    """Semantic search over long-term agent memories stored in SQLite."""
    return {"query": q, "memories": get_db().search_memories(query=q, limit=limit)}


@app.post("/api/memories")
def create_memory(req: MemoryCreateRequest) -> dict[str, Any]:
    """Persist a new engineering pattern or rule inside SQLite agent memory."""
    mem = get_db().add_memory(
        build_id="user_studio",
        agent_name=req.agent_name,
        memory_type=req.memory_type,
        title=req.title,
        content=req.content,
        tags=req.tags,
        importance=0.92,
    )
    return {"memory": mem}


@app.get("/api/llm/providers")
def llm_providers() -> dict[str, Any]:
    """List supported LLM models (Gemini, Groq, Ollama, OpenAI, Anthropic, Local AST) and config status."""
    return {"providers": list_llm_providers()}


@app.post("/api/llm/configure")
def configure_llm(req: LLMConfigRequest) -> dict[str, Any]:
    """Persist LLM provider model name, API key, or Ollama base URL into SQLite llm_configs."""
    saved = get_db().save_llm_config(
        provider_id=req.provider_id,
        model_name=req.model_name,
        api_key=req.api_key,
        base_url=req.base_url,
        enabled=True,
    )
    return {"config": saved, "providers": list_llm_providers()}


@app.post("/api/llm/configure-batch")
def configure_llm_batch(req: LLMBatchConfigRequest) -> dict[str, Any]:
    """Persist multiple LLM providers simultaneously for automatic multi-provider failover."""
    saved_list = []
    db = get_db()
    for cfg in req.configs:
        if cfg.api_key.strip() or cfg.model_name.strip() or cfg.base_url.strip():
            saved_list.append(
                db.save_llm_config(
                    provider_id=cfg.provider_id,
                    model_name=cfg.model_name,
                    api_key=cfg.api_key,
                    base_url=cfg.base_url,
                    enabled=True,
                )
            )
    return {"saved": saved_list, "providers": list_llm_providers()}


@app.post("/api/llm/test")
def test_llm_connection(req: LLMConfigRequest) -> dict[str, Any]:
    """Run a live ping test against the selected LLM provider."""
    res = generate_with_llm(
        prompt="Respond strictly with: READY",
        system_prompt="Reply in one word.",
        provider_id=req.provider_id,
        model_name=req.model_name or None,
        api_key=req.api_key or None,
        timeout_s=10.0,
    )
    return res


@app.get("/mcp/tools")
def get_mcp_tools() -> dict[str, Any]:
    """List the 12 enterprise software-factory MCP tools."""
    return {"tools": list_mcp_tools()}


@app.post("/mcp/invoke")
def call_mcp_tool(req: MCPToolCallRequest) -> dict[str, Any]:
    """Invoke a factory MCP tool by name with JSON arguments."""
    try:
        return invoke_mcp_tool(req.tool_name, req.arguments)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/evals/run")
def run_evals_endpoint() -> dict[str, Any]:
    """Execute the 20-case benchmark suite on demand."""
    return run_factory_evals(write_reports=False)


@app.get("/billing/plans")
def billing_plans() -> dict[str, Any]:
    """Commercial SaaS monetization tiers."""
    return {
        "currency": "USD",
        "owner_cogs_per_build_usd": 0.0,
        "plans": [
            {
                "id": "starter-free",
                "name": "Starter Local",
                "price_monthly_usd": 0,
                "features": [
                    "Unlimited Zero-COGS 12-File FastAPI + SQLite generation",
                    "Sandboxed Pytest, Ruff & SQL Migrations",
                    "Full .zip source export & Docker Compose",
                ],
            },
            {
                "id": "pro-builder",
                "name": "Pro Software Factory",
                "price_monthly_usd": 79,
                "features": [
                    "Multi-Model Neural LLM Hub (Gemini, Groq, Ollama, OpenAI, Claude)",
                    "SQLite Agent Memory Vault & File Versioning",
                    "Jira/Linear Sprint Board, ADRs, SBOM & Project .zip Import",
                ],
            },
            {
                "id": "enterprise-factory",
                "name": "Enterprise Fleet Factory",
                "price_monthly_usd": 249,
                "features": [
                    "Unlimited BYOK + Self-Hosted Ollama fleet",
                    "AST SecOps Gate, CycloneDX SBOM & DORA Analytics",
                    "Multi-tenant RBAC & dedicated cloud runner",
                ],
            },
        ],
    }
