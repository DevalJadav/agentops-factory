# AgentOps Enterprise Software Factory (v0.6.0)

**Your autonomous AI software company in a Microsoft Teams-style workspace.**
Director **Marcus Vance** leads **6 departments (24 AI agents)** divided into parallel project squads (`Squad Alpha`, `Squad Beta`, `Squad Gamma`, `Squad Delta`).

## How It Works (Real Company Workflow)

1. **Live Internet Research & Brain Synthesis (`➕ New Project Brief`)**: Give 1–3 ideas. Agents query live **Wikipedia**, **GitHub Repositories**, and **HackerNews** threads over HTTPS (`web_research.py`), synthesize a project-specific `brain_profile` (custom bot persona, starter prompts, and researched knowledge facts), and hold a live **Kickoff Meeting** in `#meeting-room`, `#design`, and 1-on-1 DMs (`Marcus ↔ Maya`, `Aria ↔ Luna`, `Ethan ↔ Mia`, `Sam ↔ Kai`).
2. **Founder Questions & Team Recommendations**: The Director presents 4 structured clarifying questions with `(Recommended)` choices and rationales. You can:
   - Pick your own options and click **Approve Selected & Build**
   - Click **1-Click: Go With Team Recommendations**
   - Or let the **Auto-Approve Countdown Timer** proceed automatically with recommendations if you step away.
3. **Every Generated App Ships Its Own Embedded AI Brain (`POST /api/chat`)**:
   - **Chatbot / Assistant apps** (`ai_copilot_studio`) render a **dedicated ChatGPT/Claude-style full-screen workspace** with custom system persona editor, live Wikipedia Web-RAG toggle, multi-turn SQLite memory (`chat_messages`), starter prompts, and source citations (`🤖`, no 4-KPI dashboard boilerplate).
   - **All 5 other app types** (`shell-marketplace`, `shell-kanban`, `shell-scheduler`, `shell-arcade`, `shell-ops`) also embed an **`🤖 Ask AI Assistant`** drawer wired to the same `AppBrain` endpoint (`/api/chat`).
4. **QA App Uniqueness & Quality Evaluator**: After `pytest`/`ruff` pass, QA Reviewer **Ava** scores every generated app (0–100) across 5 uniqueness & quality dimensions (`🌐 Research & QA Eval` view).

## Multi-Brain Free Failover AI (No Credit Card Required)

Configure multiple free providers together in **🔑 AI Brains & Keys** (`/api/llm/configure-batch`); the gateway automatically fails over in order whenever a provider hits rate limits or quota:

| Priority | Provider | Setup |
|---|---|---|
| 1 | `microsoft-github` (`Phi-4`, `Phi-3.5-mini-instruct`, `MAI-DS-R1`) | Free GitHub Personal Access Token (`github.com/marketplace/models`, no credit card) |
| 2 | `groq-cloud` (`llama-3.3-70b-versatile`) | Free key with email/GitHub at `console.groq.com` (no card) |
| 3 | `google-gemini` (`gemini-2.5-flash`) | Free key with Google account at `aistudio.google.com` (no card) |
| 4 | `ollama-local` (`qwen2.5-coder:1.5b` or Microsoft `phi4-mini`) | Local laptop CPU/GPU via Ollama |
| 5 | `pollinations-free` (`multi-failover`) | Keyless cloud option (~1 call/45s window) |
| 6 | `local-ast-synthesizer` | Zero-latency built-in fallback — always available |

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
