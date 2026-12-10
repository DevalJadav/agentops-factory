# AgentOps Enterprise Software Factory (v0.5.0)

**Your autonomous AI software company in a Microsoft Teams-style workspace.**
Director **Marcus Vance** leads **6 departments (24 AI agents)** divided into parallel project squads (`Squad Alpha`, `Squad Beta`, `Squad Gamma`, `Squad Delta`).

## How It Works (Real Company Workflow)

1. **Live Internet Research & Kickoff (`➕ New Project Brief`)**: Give 1–3 ideas. Agents query live **Wikipedia**, **GitHub Repositories**, and **HackerNews** threads over HTTPS (`web_research.py`), assign separate squads, and hold a live **Kickoff Meeting** in `#meeting-room`, `#design`, and 1-on-1 DMs (`Marcus ↔ Maya`, `Aria ↔ Luna`, `Ethan ↔ Mia`, `Sam ↔ Kai`).
2. **Founder Questions & Team Recommendations**: The Director presents 4 structured clarifying questions with `(Recommended)` choices and rationales. You can:
   - Pick your own options and click **Approve Selected & Build**
   - Click **1-Click: Go With Team Recommendations**
   - Or let the **Auto-Approve Countdown Timer** proceed automatically with recommendations if you step away.
3. **Microsoft Teams Collaboration & `@mention` Chat**: Read every conversation in `#meeting-room`, `#general`, `#design`, `#engineering`, `#qa-security`, and 1-on-1 DMs. Tag `@Kai`, `@Aria`, `@Marcus`, `@Sam`, etc. directly, ask the team to propose mid-project decisions, or request code edits that automatically modify files and re-run `pytest`.
4. **6 Distinct Structural App Shells & QA Uniqueness Evaluator**: Depending on live web research, domain brief, and Founder choices, teams generate tailored Pydantic entities (`MarketplaceListing`, `ScheduleBooking`, `PipelineDeal`, `ArenaMatch`, `CopilotTurn`), custom KPIs, human-friendly status labels, and 6 distinct CSS/UX shells (`shell-marketplace`, `shell-kanban`, `shell-scheduler`, `shell-arcade`, `shell-copilot`, `shell-ops`). After `pytest`/`ruff` pass, QA Reviewer **Ava** scores every generated app (0–100) across 5 uniqueness & quality dimensions (`🌐 Research & QA Eval` view).

## Multi-Brain Free Failover AI (No Credit Card Required)

Configure multiple free providers together in **🔑 AI Brains & Keys** (`/api/llm/configure-batch`); the gateway automatically fails over in order whenever a provider hits rate limits or quota:

| Priority | Provider | Setup |
|---|---|---|
| 1 | `groq-cloud` (`llama-3.3-70b-versatile`) | Free key with email/GitHub at `console.groq.com` (no card) |
| 2 | `google-gemini` (`gemini-2.5-flash`) | Free key with Google account at `aistudio.google.com` (no card) |
| 3 | `ollama-local` (`qwen2.5-coder:1.5b`) | Local laptop CPU/GPU via Ollama (`ollama pull qwen2.5-coder:1.5b`) |
| 4 | `pollinations-free` (`multi-failover`) | Keyless cloud option (~1 call/45s window) |
| 5 | `local-ast-synthesizer` | Zero-latency built-in fallback — always available |

## Company & Teams API

- `GET /api/company/state` — Director, 6 departments, 24 agents, project statuses, `pending_questions`, and Teams messages
- `GET /api/company/messages?project_id=...&channel=...` — Filter messages by project and `#channel` or `dm:...`
- `POST /api/company/projects/kickoff` — Start 1–5 projects with a Director kickoff meeting and `AWAITING_FOUNDER` questions
- `POST /api/company/projects/{project_id}/answer` — Submit Founder choices (`answers` or `use_recommendations: true`) to build or apply mid-project updates
- `POST /api/company/projects/{project_id}/ask-question` — Trigger a structured mid-project proposal from the squad
- `POST /api/company/war-room/chat` — Post in a channel or DM with `@Agent` mention support & live code editing
- `POST /api/llm/configure-batch` — Save Groq, Gemini, Ollama configurations together for failover routing

## Run on Your Laptop (Docker)

```powershell
docker rm -f agentops-factory 2>$null
docker build --no-cache -t agentops-factory:latest https://github.com/DevalJadav/agentops-factory.git
docker run -d --name agentops-factory -p 8010:8000 --restart unless-stopped agentops-factory:latest
Start-Sleep -Seconds 6; Start-Process "http://localhost:8010"
```
