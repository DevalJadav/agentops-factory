# AgentOps Enterprise Software Factory (v0.2.0)

**Autonomous Multi-Model AI Software Engineering Platform** built around real-company SDLC workflows: natural-language planning with semantic memory recall, multi-provider Neural LLM support, 12-file Clean Architecture + SQLite synthesis, real subprocess `pytest`/`ruff` verification with self-healing unified diff repair, AST SecOps gating, CycloneDX SBOM, Jira/Linear sprint boards, Architecture Decision Records (ADRs), `.zip` existing-project import, and iterative AI Co-Pilot code editing.

## Enterprise Capabilities

- **Real Multi-Provider Neural LLM Gateway (`llm_gateway.py`)**: Connect **Google Gemini** (`gemini-2.5-flash`), **Groq** (`llama-3.3-70b-versatile`), **Local Ollama** (`qwen2.5-coder:7b` via `host.docker.internal:11434`), **OpenAI** (`gpt-4o-mini`), or **Anthropic Claude**, or run 100% offline at **\$0.00 COGS** via the deterministic AST synthesizer fallback.
- **Persistent SQLite WAL Database & Semantic Memory (`database.py`)**: 7 SQLite tables persisting generated builds, `v1/v2/...` multi-version file history, TF-IDF semantic engineering memories, sprint tickets, ADRs, audit logs, and LLM configs.
- **12-File Enterprise Repo Output**: Generates `pyproject.toml`, non-root `Dockerfile`, `docker-compose.yml`, GitHub Actions CI, `README.md`, `migrations/001_init.sql`, `docs/ADR-001-architecture.md`, `models.py`, SQLite-backed `engine.py`, FastAPI + UI `api.py`, and 6 automated `pytest` tests.
- **Import Existing Project (`.zip`) & AI Co-Pilot**: Upload any `.zip` codebase to run sandbox `pytest`, `ruff`, AST OWASP audit, and SBOM inventory, or instruct the AI Co-Pilot to add routes/tune thresholds and auto-retest.
- **12 FastMCP Tools & 20-Case Verification Benchmark**: Full MCP endpoint compatibility plus `factory eval` (`20/20` passing at `\$0.00` owner cost).

## Run on Your Laptop via Docker (Directly from GitHub)

Host port `8010` runs cleanly side-by-side with `agentops-cloud` on port `8000`:

```powershell
docker build --no-cache -t agentops-factory:latest https://github.com/DevalJadav/agentops-factory.git ; docker rm -f agentops-factory 2>$null ; docker run -d --name agentops-factory -p 8010:8000 --restart unless-stopped agentops-factory:latest ; Start-Sleep -Seconds 6 ; Start-Process "http://localhost:8010"
```

## Local CLI & Verification

```bash
pip install -e .
ruff check .
pytest -v
factory eval
uvicorn agentops_factory.api:app --host 0.0.0.0 --port 8010
```
