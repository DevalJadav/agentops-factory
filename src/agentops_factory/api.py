"""FastAPI service exposing the 6-agent Software Factory, Live Preview proxy, MCP hub & Eval runner."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse

from agentops_factory import __version__
from agentops_factory.agents.pipeline import get_orchestrator
from agentops_factory.blueprints import list_blueprints
from agentops_factory.eval_suite import run_factory_evals
from agentops_factory.mcp_tools import invoke_mcp_tool, list_mcp_tools
from agentops_factory.models import (
    FactoryBuildRequest,
    FactoryBuildResult,
    FileEditRequest,
    MCPToolCallRequest,
    TryEndpointRequest,
)
from agentops_factory.sandbox import run_sandbox_checks
from agentops_factory.webapp import render_factory_ide


def _ensure_warm_build() -> None:
    orch = get_orchestrator()
    if not orch.list_builds():
        bp = list_blueprints()[0]
        orch.run_build(
            FactoryBuildRequest(
                idea=bp.default_idea,
                blueprint_id=bp.blueprint_id,
                project_name=bp.project_name,
            )
        )


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    _ensure_warm_build()
    yield


app = FastAPI(
    title="AgentOps Software Factory",
    description="Autonomous 6-Agent Software Factory ($0 COGS)",
    version=__version__,
    lifespan=lifespan,
)


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    """Serve the 6-agent Software Factory Web IDE."""
    return HTMLResponse(render_factory_ide())


@app.get("/health")
def health() -> dict[str, Any]:
    """Readiness probe for Docker and cloud deployments."""
    return {
        "status": "ok",
        "service": "agentops-factory",
        "version": __version__,
        "agents": 6,
        "mcp_tools": len(list_mcp_tools()),
        "mode": "zero-key-local",
        "billing": "enabled",
    }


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
    """Run all 6 factory agents from idea to tested, audited, packaged repository."""
    return get_orchestrator().run_build(request)


@app.get("/api/builds/{build_id}", response_model=FactoryBuildResult)
def get_build(build_id: str) -> FactoryBuildResult:
    """Fetch a single generated repository build by ID."""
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
    """Update a file inside the generated repo workspace and re-run sandbox pytest + ruff."""
    try:
        return get_orchestrator().edit_file_and_retest(build_id, req.path, req.content)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/builds/{build_id}/retest")
def retest_build(build_id: str) -> dict[str, Any]:
    """Re-run ruff + pytest directly inside a build workspace."""
    ws = get_orchestrator().get_workspace(build_id)
    if not ws or not ws.exists():
        raise HTTPException(status_code=404, detail=f"Workspace `{build_id}` not found")
    return run_sandbox_checks(ws)


@app.get("/mcp/tools")
def get_mcp_tools() -> dict[str, Any]:
    """List the 8 software-factory MCP tools."""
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
    """Execute the 15-case benchmark suite on demand."""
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
                    "Unlimited Zero-COGS FastAPI generation",
                    "Sandboxed Pytest & Ruff verification",
                    "Full .zip source export & Dockerfiles",
                ],
            },
            {
                "id": "pro-builder",
                "name": "Pro Software Factory",
                "price_monthly_usd": 79,
                "features": [
                    "All Starter features + Autonomous Self-Healing Repair",
                    "AST Security Gate & STRIDE Threat Reports",
                    "Live Interactive App Preview & Editor",
                ],
            },
            {
                "id": "enterprise-factory",
                "name": "Enterprise Fleet Factory",
                "price_monthly_usd": 249,
                "features": [
                    "Custom organizational blueprints & white-label repos",
                    "GitHub Actions CI/CD templates + MCP API access",
                    "Multi-tenant RBAC & dedicated cloud runner",
                ],
            },
        ],
    }
