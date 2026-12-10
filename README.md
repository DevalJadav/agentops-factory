# AgentOps Software Factory

**Autonomous 6-Agent Software Factory (`Planner -> Architect -> Coder -> Sandbox Tester -> AST Reviewer -> Packager`)** that transforms natural-language software ideas into complete, verified, Dockerized full-stack FastAPI applications with embedded interactive previews and downloadable GitHub-ready `.zip` repositories at **$0.00 mandatory API cost**.

## What It Generates & Verifies

Every prompt executes a real 6-agent engineering lifecycle:

1. **PlannerAgent**: Synthesizes a structured Product Requirements Document (PRD), typed domain entity schema, business rules, SLOs, and REST contract.
2. **ArchitectAgent**: Builds a 9-file Clean Architecture repository tree, Mermaid system topology, and STRIDE threat model.
3. **CoderAgent**: Writes a complete full-stack service (`models.py`, `engine.py`, `api.py` with tailored HTML5 UI, `tests/test_app.py`, `Dockerfile`, `pyproject.toml`, `.github/workflows/ci.yml`, `README.md`) to disk.
4. **TesterAgent (Real Subprocess Sandbox + Self-Healing)**: Runs real `ruff check .` and `pytest -v` in a subprocess. When **Self-Healing Bug Demo** is toggled (or tests fail), inspects the failure trace, applies a unified diff fix, and re-verifies 100% green tests.
5. **ReviewerAgent (AST Security Gate)**: Inspects all generated `.py` modules with Python `ast` (banning `eval`/`exec`/`os.system`/`shell=True`, scanning for leaked secrets, computing type coverage and non-root Docker hardening).
6. **DeployerAgent**: Bundles the repository into a downloadable `.zip` archive and mounts a **Live Running App Preview** & **Interactive API Console** powered by `FastAPI TestClient`.

## 5-Second Laptop Quickstart (Docker Directly from GitHub)

Run alongside or independent of `agentops-cloud` (host port `8010`):

```powershell
docker build --no-cache -t agentops-factory:latest https://github.com/DevalJadav/agentops-factory.git ; docker rm -f agentops-factory 2>$null ; docker run -d --name agentops-factory -p 8010:8000 --restart unless-stopped agentops-factory:latest ; Start-Sleep -Seconds 4 ; Start-Process "http://localhost:8010"
```

Or via Python locally:

```bash
pip install -e .
ruff check .
pytest -v
factory eval
uvicorn agentops_factory.api:app --host 0.0.0.0 --port 8010
```

## Capabilities

- **5 Industry Blueprints + Arbitrary NLP Domain Synthesizer**: FinTech Fraud & Double-Entry Ledger, Clinical FHIR Vitals Triage, Supply Chain Dynamic Pricing, LLM Prompt Firewall, Autonomous Drone/EV Fleet Ops, plus custom prompt synthesis (Crypto Arbitrage, SaaS Churn Ops, Custom APIs).
- **Live Code Editor + Instant Sandbox Re-Test**: Edit any of the 9 generated files right in the browser IDE and re-run real `pytest` & `ruff` checks in one click.
- **Live Running Preview & REST API Tester**: Test your generated app's interactive HTML5 dashboard and JSON endpoints before even downloading the `.zip`.
- **8 FastMCP Tools & 15-Case Verification Suite**: Test individual factory capabilities or execute `factory eval` (`15/15` passing at `$0.00` COGS).
