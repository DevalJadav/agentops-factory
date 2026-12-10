# AgentOps Enterprise Software Factory (v0.3.0)

**Your own AI software company.** 6 departments with 24 AI agents work like a real company and build several software projects at the same time. Every project gets a cross-department squad, and each one ships a 14-file FastAPI + SQLite app with an interactive UI, pytest/ruff checks, a security audit, `docs/BUSINESS_PLAN.md`, `docs/PITCH_DECK.md` and a downloadable `.zip`.

## CEO Command Center (3 views)

1. **Projects & Team**: write up to 5 ideas (one per line) and launch them in parallel. See every project card and the 6 departments / 24 agents.
2. **War-Room**: the team posts its work in a live chat. You message them as the founder. If you ask for a change (for example "add a /export endpoint"), they edit the code and run the tests again.
3. **Live App & Docs**: open the running generated app, its business plan, pitch deck, code, test results and `.zip`.

App types it can build: e-commerce store, CRM / kanban board, AI assistant, game with leaderboard, tracker / planner, analytics dashboard.

## Free AI only (no credit card)

| Option | Setup |
|---|---|
| `pollinations-free` (default) | Nothing to set up. No key and no card. Limited to about 1 reply every 45 s, then it switches to the built-in engine |
| `ollama-local` | Install Ollama, then run `ollama pull qwen2.5-coder:1.5b` (runs on CPU) |
| `groq-cloud` / `google-gemini` | Free API key, sign up with email only |
| `local-ast-synthesizer` | Offline built-in engine, always available |

## Company API

- `GET /api/company/state` returns departments, agents, projects, running jobs and the War-Room feed
- `POST /api/company/launch-batch` takes `{"projects":[{"idea":"..."}], "llm_provider":"pollinations-free", "run_async":true}`
- `POST /api/company/war-room/chat` takes `{"build_id":"...", "message":"..."}`

## Run on your laptop (Docker)

```powershell
docker build --no-cache -t agentops-factory:latest https://github.com/DevalJadav/agentops-factory.git
docker run -d --name agentops-factory -p 8010:8000 agentops-factory:latest
Start-Sleep -Seconds 6; start http://localhost:8010
```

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
