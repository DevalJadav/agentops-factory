"""Interactive 7-Tab Enterprise Software Factory Web IDE."""

from __future__ import annotations


def render_factory_ide() -> str:
    """Return self-contained HTML5/CSS/JS Enterprise Software Factory IDE."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>AgentOps Enterprise Software Factory — Real LLM, SQLite Memory &amp; SDLC</title>
<style>
  :root {
    --bg: #070b14;
    --surface: #0e1525;
    --surface2: #141e33;
    --border: #22304d;
    --text: #eef2ff;
    --muted: #94a3b8;
    --accent: #6366f1;
    --accent2: #22d3ee;
    --green: #10b981;
    --amber: #f59e0b;
    --red: #ef4444;
    --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  }
  * { box-sizing: border-box; }
  html, body { height: 100%; margin: 0; background: var(--bg); color: var(--text); font-family: Inter, system-ui, -apple-system, sans-serif; font-size: 13px; }
  ::-webkit-scrollbar { width: 7px; height: 7px; }
  ::-webkit-scrollbar-thumb { background: #2b3a5c; border-radius: 4px; }

  .topbar {
    display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
    padding: 9px 15px; background: linear-gradient(90deg, #0b1120 0%, #111b33 100%);
    border-bottom: 1px solid var(--border);
  }
  .brand { display: flex; align-items: center; gap: 10px; }
  .logo {
    width: 34px; height: 34px; border-radius: 9px;
    background: linear-gradient(135deg, #6366f1, #06b6d4);
    display: flex; align-items: center; justify-content: center;
    font-weight: 800; font-size: 14px; color: #fff; box-shadow: 0 0 18px rgba(99,102,241,0.4);
  }
  .pill {
    display: inline-flex; align-items: center; gap: 5px; padding: 3px 9px; border-radius: 999px;
    background: rgba(16,185,129,0.12); border: 1px solid rgba(16,185,129,0.35);
    color: #6ee7b7; font-size: 11px; font-weight: 600;
  }
  .metrics-strip { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .metric-box {
    background: var(--surface); border: 1px solid var(--border); border-radius: 8px;
    padding: 4px 9px; display: flex; flex-direction: column; min-width: 78px;
  }
  .metric-box small { font-size: 9.5px; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }
  .metric-box strong { font-size: 12.5px; color: #fff; margin-top: 1px; }

  .actions-bar { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
  button, .btn {
    background: var(--accent); color: #fff; border: 1px solid transparent; border-radius: 8px;
    padding: 7px 11px; font-size: 12px; font-weight: 600; cursor: pointer; text-decoration: none;
    display: inline-flex; align-items: center; gap: 5px; transition: .15s;
  }
  button:hover, .btn:hover { filter: brightness(1.1); }
  button.secondary, .btn.secondary { background: var(--surface2); border-color: var(--border); color: var(--text); }
  button.green { background: #059669; }
  button.amber { background: #d97706; }
  button:disabled { opacity: 0.55; cursor: not-allowed; }
  select, input[type="text"], input[type="password"] {
    background: var(--surface2); border: 1px solid var(--border); color: var(--text);
    border-radius: 8px; padding: 6px 9px; font-size: 12px;
  }

  .workspace {
    display: grid; grid-template-columns: 345px 1fr; height: calc(100vh - 59px); min-height: 620px;
  }
  @media (max-width: 1020px) { .workspace { grid-template-columns: 1fr; height: auto; } }

  .left-rail {
    background: var(--surface); border-right: 1px solid var(--border);
    padding: 13px; overflow-y: auto; display: flex; flex-direction: column; gap: 11px;
  }
  .section-title {
    font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em;
    color: var(--accent2); margin-bottom: 4px;
  }
  textarea {
    width: 100%; background: #070b14; border: 1px solid var(--border); color: var(--text);
    border-radius: 8px; padding: 8px 10px; font-family: inherit; font-size: 12.5px; resize: vertical;
  }
  textarea:focus, input:focus, select:focus { outline: none; border-color: var(--accent); }

  .chips { display: flex; flex-wrap: wrap; gap: 5px; }
  .chip {
    background: var(--surface2); border: 1px solid var(--border); color: #cbd5e1;
    padding: 4px 8px; border-radius: 6px; font-size: 11px; cursor: pointer;
  }
  .chip:hover, .chip.active { border-color: var(--accent); background: rgba(99,102,241,0.2); color: #fff; }

  .toggle-row {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    background: rgba(245,158,11,0.08); border: 1px solid rgba(245,158,11,0.28);
    border-radius: 8px; padding: 7px 10px; font-size: 11.5px;
  }
  .import-box {
    background: rgba(34,211,238,0.06); border: 1px dashed rgba(34,211,238,0.38);
    border-radius: 9px; padding: 9px 10px; display: flex; flex-direction: column; gap: 6px;
  }
  .history-item {
    background: var(--surface2); border: 1px solid var(--border); border-radius: 8px;
    padding: 8px 10px; cursor: pointer; margin-bottom: 6px;
  }
  .history-item:hover, .history-item.active { border-color: var(--accent2); background: rgba(34,211,238,0.08); }

  .main-pane { display: flex; flex-direction: column; overflow: hidden; background: var(--bg); }
  .tabs {
    display: flex; gap: 4px; padding: 8px 14px 0; background: var(--surface);
    border-bottom: 1px solid var(--border); overflow-x: auto;
  }
  .tab {
    background: transparent; color: var(--muted); border: 1px solid transparent; border-bottom: none;
    border-radius: 8px 8px 0 0; padding: 8px 12px; font-weight: 600; cursor: pointer; white-space: nowrap; font-size: 12px;
  }
  .tab.active { background: var(--bg); color: #fff; border-color: var(--border); }
  .tab-body { flex: 1; overflow-y: auto; padding: 15px; }

  .card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
    padding: 14px; margin-bottom: 14px;
  }
  .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 14px; }
  .grid-4 { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; margin-bottom: 12px; }
  .dag-wrap {
    background: #060a12; border: 1px solid var(--border); border-radius: 10px;
    padding: 12px; overflow-x: auto; margin-bottom: 14px;
  }

  .copilot-bar {
    display: flex; gap: 8px; align-items: center; flex-wrap: wrap;
    background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.35);
    border-radius: 10px; padding: 9px 11px; margin-bottom: 12px;
  }
  .code-split { display: grid; grid-template-columns: 250px 1fr; gap: 12px; min-height: 490px; }
  @media (max-width: 880px) { .code-split { grid-template-columns: 1fr; } }
  .file-tree {
    background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 8px;
    overflow-y: auto;
  }
  .file-item {
    display: flex; justify-content: space-between; align-items: center; padding: 6px 8px;
    border-radius: 6px; cursor: pointer; font-family: var(--mono); font-size: 11px; color: #cbd5e1;
  }
  .file-item:hover, .file-item.active { background: rgba(99,102,241,0.22); color: #fff; }
  .editor-pane {
    display: flex; flex-direction: column; gap: 8px; background: var(--surface);
    border: 1px solid var(--border); border-radius: 10px; padding: 10px;
  }
  .code-area {
    flex: 1; min-height: 410px; background: #050811; color: #e2e8f0; border: 1px solid #1e293b;
    border-radius: 8px; padding: 12px; font-family: var(--mono); font-size: 12px; line-height: 1.5;
  }

  .terminal {
    background: #04070d; border: 1px solid #1e293b; border-radius: 8px; padding: 12px;
    font-family: var(--mono); font-size: 11.5px; white-space: pre-wrap; color: #d1fae5; overflow-x: auto;
  }
  .diff-line-add { color: #4ade80; display: block; }
  .diff-line-del { color: #f87171; display: block; }
  .diff-line-hdr { color: #38bdf8; display: block; }

  .preview-split { display: grid; grid-template-columns: 1.25fr 1fr; gap: 14px; min-height: 550px; }
  @media (max-width: 1080px) { .preview-split { grid-template-columns: 1fr; } }
  iframe.live-frame {
    width: 100%; height: 530px; border: 1px solid var(--border); border-radius: 10px; background: #090d16;
  }

  table { width: 100%; border-collapse: collapse; font-size: 12px; }
  th, td { text-align: left; padding: 8px; border-bottom: 1px solid var(--border); vertical-align: top; }
  th { color: var(--muted); font-size: 10.5px; text-transform: uppercase; }
  .badge-pass { background: rgba(16,185,129,0.16); color: #6ee7b7; padding: 2px 8px; border-radius: 999px; font-size: 10.5px; font-weight: 700; display:inline-block; }
  .badge-fail { background: rgba(239,68,68,0.16); color: #fca5a5; padding: 2px 8px; border-radius: 999px; font-size: 10.5px; font-weight: 700; display:inline-block; }
  .badge-warn { background: rgba(245,158,11,0.16); color: #fcd34d; padding: 2px 8px; border-radius: 999px; font-size: 10.5px; font-weight: 700; display:inline-block; }
  .badge-info { background: rgba(99,102,241,0.2); color: #c7d2fe; padding: 2px 8px; border-radius: 999px; font-size: 10.5px; font-weight: 700; display:inline-block; }
</style>
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <div class="logo">AF2</div>
      <div>
        <div style="font-weight:800;font-size:14.5px;">AgentOps Enterprise Software Factory <small style="color:var(--accent2);font-weight:600;">v0.2</small></div>
        <div style="font-size:11px;color:var(--muted);">Real LLM Gateway • SQLite Memory Vault • Jira/ADR/SBOM • Sandboxed Pytest</div>
      </div>
      <span class="pill" id="activeLlmBadge">SQLite WAL • AST $0</span>
    </div>

    <div class="metrics-strip">
      <div class="metric-box"><small>Files</small><strong id="mFiles">-</strong></div>
      <div class="metric-box"><small>LOC</small><strong id="mLoc">-</strong></div>
      <div class="metric-box"><small>Pytest</small><strong id="mTests">-</strong></div>
      <div class="metric-box"><small>SecOps</small><strong id="mGrade">-</strong></div>
      <div class="metric-box"><small>SBOM / ROI</small><strong id="mHours">-</strong></div>
    </div>

    <div class="actions-bar">
      <select id="llmProviderSelect" title="Select AI Engine for Code & Architecture">
        <option value="auto">Auto Hybrid (Configured Key / Local AST)</option>
        <option value="local-ast-synthesizer">Local Deterministic AST ($0 Offline)</option>
        <option value="google-gemini">Google Gemini (gemini-2.5-flash)</option>
        <option value="groq-cloud">Groq Cloud (llama-3.3-70b)</option>
        <option value="ollama-local">Local Ollama (qwen2.5-coder:7b)</option>
        <option value="openai">OpenAI (gpt-4o-mini)</option>
        <option value="anthropic">Anthropic (claude-3-5-sonnet)</option>
      </select>
      <button class="secondary" onclick="switchTab('llm')">🤖 Configure LLMs</button>
      <a class="btn green" id="downloadZipBtn" href="#" download>⬇ Export Repo (.zip)</a>
    </div>
  </header>

  <main class="workspace">
    <aside class="left-rail">
      <div>
        <div class="section-title">1. Describe Software To Build</div>
        <textarea id="ideaInput" rows="3" placeholder="Describe any microservice, SaaS API, or operational platform..."></textarea>
      </div>

      <div>
        <div class="section-title">Optional Project Name</div>
        <input type="text" id="projectNameInput" style="width:100%" placeholder="e.g. SentinelPay, NovaArbitrage..." />
      </div>

      <div>
        <div class="section-title">Industry Blueprints &amp; Starter Ideas</div>
        <div class="chips" id="blueprintChips"></div>
      </div>

      <label class="toggle-row">
        <div>
          <div style="font-weight:700;color:#fcd34d;">Self-Healing Bug Demo</div>
          <div style="font-size:10.5px;color:var(--muted);">Inject logic bug -> fail pytest -> patch diff</div>
        </div>
        <input type="checkbox" id="injectFaultToggle" style="width:17px;height:17px;cursor:pointer;" />
      </label>

      <button id="buildBtn" onclick="triggerBuild()" style="width:100%;justify-content:center;padding:10px;font-size:12.5px;">
        ⚡ Generate 12-File Enterprise Repo (Ctrl+Enter)
      </button>

      <div id="buildBanner" style="font-size:11px;color:var(--muted);min-height:16px;"></div>

      <div class="import-box">
        <div class="section-title" style="margin:0;">📦 Put Your Existing Project (.zip)</div>
        <input type="text" id="importProjectName" placeholder="Project name (e.g. MyPaymentApp)" style="width:100%" />
        <input type="file" id="importZipFile" accept=".zip" style="font-size:11px;color:var(--muted);" />
        <button class="secondary" id="importZipBtn" onclick="uploadZipProject()" style="width:100%;justify-content:center;">
          ⬆ Import Repo -> Run Pytest &amp; SecOps Audit
        </button>
      </div>

      <div style="border-top:1px solid var(--border);padding-top:8px;flex:1;">
        <div class="section-title">SQLite Persisted Builds</div>
        <div id="historyList"></div>
      </div>
    </aside>

    <section class="main-pane">
      <nav class="tabs">
        <button class="tab active" data-tab="pipeline" onclick="switchTab('pipeline')">1. SDLC Pipeline &amp; PRD</button>
        <button class="tab" data-tab="code" onclick="switchTab('code')">2. Code, Co-Pilot &amp; Versions</button>
        <button class="tab" data-tab="verify" onclick="switchTab('verify')">3. Pytest, Diff, SecOps &amp; SBOM</button>
        <button class="tab" data-tab="preview" onclick="switchTab('preview')">4. 🚀 Live SQLite App &amp; API</button>
        <button class="tab" data-tab="db" onclick="switchTab('db')">5. 🧠 SQLite DB &amp; Agent Memory</button>
        <button class="tab" data-tab="sdlc" onclick="switchTab('sdlc')">6. 📋 Jira Sprint, ADRs &amp; DORA</button>
        <button class="tab" data-tab="llm" onclick="switchTab('llm')">7. 🤖 Models, 12 MCP &amp; Evals</button>
      </nav>

      <div class="tab-body">
        <!-- TAB 1: SDLC & PRD -->
        <div id="tab-pipeline" class="tab-panel">
          <div class="dag-wrap">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
              <strong style="font-size:13px;">Enterprise SDLC Execution Graph &amp; Memory Context</strong>
              <span id="buildLatencyBadge" style="font-size:11px;color:var(--accent2);"></span>
            </div>
            <svg id="pipelineSvg" viewBox="0 0 980 110" width="100%" height="106"></svg>
          </div>
          <div id="recalledMemoryBanner" class="card" style="padding:10px 14px;display:none;"></div>
          <div id="stagesDetail" class="grid-2" style="margin-bottom:14px;"></div>
          <div class="grid-2">
            <div class="card">
              <div class="section-title">Product Requirements Document (PRD)</div>
              <div id="prdSummary"></div>
            </div>
            <div class="card">
              <div class="section-title">Clean Architecture + SQLite &amp; STRIDE Threat Model</div>
              <div id="archSummary"></div>
            </div>
          </div>
        </div>

        <!-- TAB 2: CODE, COPILOT & VERSIONING -->
        <div id="tab-code" class="tab-panel" style="display:none;">
          <div class="copilot-bar">
            <span style="font-weight:700;color:#c7d2fe;">✨ AI Co-Pilot:</span>
            <input type="text" id="copilotPrompt" style="flex:1;min-width:220px;" placeholder="e.g. Add a GET /api/version endpoint OR Lower threshold to 55" />
            <button id="copilotBtn" onclick="runCopilotEdit()">Apply Edit &amp; Re-Test</button>
          </div>
          <div class="code-split">
            <div class="file-tree">
              <div class="section-title" style="padding:4px 6px;">Repository Files (<span id="fileCountLabel">12</span>)</div>
              <div id="fileList"></div>
            </div>
            <div class="editor-pane">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
                <div>
                  <strong id="activeFilePath" style="font-family:var(--mono);color:var(--accent2);"></strong>
                  <span id="activeFileMeta" style="font-size:11px;color:var(--muted);margin-left:8px;"></span>
                </div>
                <div style="display:flex;gap:8px;align-items:center;">
                  <select id="fileVersionSelect" onchange="loadSelectedVersion()" title="SQLite File Versions"></select>
                  <button class="green" id="saveEditBtn" onclick="saveAndRetestFile()">💾 Save &amp; Run Pytest</button>
                </div>
              </div>
              <textarea id="codeEditor" class="code-area" spellcheck="false"></textarea>
              <div id="editStatusMsg" style="font-size:11.5px;color:var(--muted);"></div>
            </div>
          </div>
        </div>

        <!-- TAB 3: PYTEST, DIFF, SECOPS & SBOM -->
        <div id="tab-verify" class="tab-panel" style="display:none;">
          <div id="healingCard" class="card" style="display:none;border-color:rgba(245,158,11,0.45);">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
              <strong style="color:#fcd34d;">🩹 Autonomous Self-Healing Repair Applied</strong>
              <span class="badge-pass">Verified Green After Patch</span>
            </div>
            <div id="healingMeta" style="font-size:12px;margin-bottom:8px;color:#fde68a;"></div>
            <div id="diffViewer" class="terminal"></div>
          </div>
          <div class="grid-2">
            <div class="card">
              <div class="section-title">Subprocess Pytest Output (`pytest -v`)</div>
              <div id="pytestOutput" class="terminal" style="max-height:310px;overflow-y:auto;"></div>
            </div>
            <div class="card">
              <div class="section-title">Ruff Linter &amp; AST SecOps Scorecard</div>
              <div id="scorecardPanel"></div>
            </div>
          </div>
          <div class="card">
            <div class="section-title">CycloneDX Software Bill of Materials (SBOM)</div>
            <div id="sbomPanel"></div>
          </div>
        </div>

        <!-- TAB 4: LIVE SQLITE APP PREVIEW & API -->
        <div id="tab-preview" class="tab-panel" style="display:none;">
          <div class="preview-split">
            <div class="card" style="margin:0;">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                <div>
                  <strong style="font-size:13px;">Live Running App (SQLite WAL Persisted)</strong>
                  <div style="font-size:11px;color:var(--muted);">Every record submitted here persists into the generated app's SQLite DB</div>
                </div>
                <div style="display:flex;gap:6px;">
                  <button class="secondary" onclick="reloadPreviewIframe()">↻ Reload</button>
                  <a id="openPreviewNewTab" class="btn secondary" href="#" target="_blank">↗ Fullscreen</a>
                </div>
              </div>
              <iframe id="liveAppFrame" class="live-frame" title="Generated App Live Preview"></iframe>
            </div>

            <div class="card" style="margin:0;display:flex;flex-direction:column;gap:8px;">
              <div class="section-title">Live FastAPI Endpoint Tester</div>
              <div style="display:flex;gap:8px;">
                <select id="apiMethod"><option value="GET">GET</option><option value="POST">POST</option></select>
                <select id="apiPathPreset" style="flex:1;" onchange="onSelectEndpointPreset()">
                  <option value="/health">/health</option>
                  <option value="/api/meta">/api/meta</option>
                  <option value="/api/items">/api/items</option>
                  <option value="/api/analytics">/api/analytics</option>
                  <option value="/api/simulate">/api/simulate</option>
                </select>
                <button onclick="sendTryEndpoint()">Send</button>
              </div>
              <textarea id="apiPayloadInput" rows="7" style="font-family:var(--mono);font-size:11.5px;">{}</textarea>
              <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--muted);">
                <span>HTTP Response</span><span id="apiLatencyOut"></span>
              </div>
              <div id="apiResponseOut" class="terminal" style="min-height:210px;max-height:260px;overflow-y:auto;"></div>
            </div>
          </div>
        </div>

        <!-- TAB 5: SQLITE DATABASE & SEMANTIC AGENT MEMORY -->
        <div id="tab-db" class="tab-panel" style="display:none;">
          <div class="grid-4" id="dbStatsGrid"></div>
          <div class="grid-2">
            <div class="card">
              <div class="section-title">Semantic Agent Memory Vault (SQLite)</div>
              <div style="display:flex;gap:8px;margin-bottom:10px;">
                <input type="text" id="memSearchInput" style="flex:1;" placeholder="Search engineering patterns (e.g. sqlite, security, pytest)..." />
                <button onclick="searchMemories()">Search</button>
              </div>
              <div id="memoriesList" style="max-height:290px;overflow-y:auto;"></div>
              <div style="border-top:1px solid var(--border);margin-top:12px;padding-top:10px;">
                <div class="section-title">Teach Agents a New Rule / Memory</div>
                <input type="text" id="newMemTitle" style="width:100%;margin-bottom:6px;" placeholder="Title (e.g. Always paginate list endpoints)" />
                <textarea id="newMemContent" rows="2" placeholder="Rule / pattern stored persistently in SQLite..."></textarea>
                <button class="green" onclick="saveNewMemory()" style="margin-top:6px;">+ Persist Memory to SQLite</button>
              </div>
            </div>
            <div class="card">
              <div class="section-title">Multi-Version File History &amp; Audit Logs</div>
              <div id="dbAuditPanel" style="max-height:430px;overflow-y:auto;"></div>
            </div>
          </div>
        </div>

        <!-- TAB 6: JIRA SPRINT BOARD, ADRs & DORA METRICS -->
        <div id="tab-sdlc" class="tab-panel" style="display:none;">
          <div class="grid-4" id="doraGrid"></div>
          <div class="grid-2">
            <div class="card">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                <div class="section-title" style="margin:0;">Jira / Linear Sprint Backlog (SQLite Backed)</div>
              </div>
              <div style="display:flex;gap:6px;margin-bottom:10px;">
                <input type="text" id="newTicketTitle" style="flex:1;" placeholder="Add engineering ticket..." />
                <button onclick="addSprintTicket()">+ Add Ticket</button>
              </div>
              <div id="ticketsTableWrap"></div>
            </div>
            <div class="card">
              <div class="section-title">Architecture Decision Records (ADRs)</div>
              <div id="adrListPanel"></div>
            </div>
          </div>
        </div>

        <!-- TAB 7: MULTI-MODEL LLM HUB, 12 MCP TOOLS & 20-CASE EVALS -->
        <div id="tab-llm" class="tab-panel" style="display:none;">
          <div class="card">
            <div class="section-title">Real Neural LLM Providers &amp; Local Ollama Config (Persisted in SQLite)</div>
            <div id="llmProvidersGrid" class="grid-2"></div>
            <div id="llmTestResult" class="terminal" style="margin-top:10px;display:none;"></div>
          </div>
          <div class="grid-2">
            <div class="card">
              <div class="section-title">12 FastMCP Enterprise Factory Tools</div>
              <div id="mcpToolsList" style="display:flex;flex-direction:column;gap:6px;max-height:240px;overflow-y:auto;margin-bottom:8px;"></div>
              <textarea id="mcpArgsInput" rows="3" style="font-family:var(--mono);font-size:11.5px;">{}</textarea>
              <button onclick="runSelectedMcpTool()" style="margin-top:6px;">Invoke MCP Tool</button>
              <div id="mcpOutput" class="terminal" style="margin-top:8px;max-height:220px;overflow-y:auto;"></div>
            </div>
            <div class="card">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                <div>
                  <div class="section-title" style="margin:0;">20-Case Enterprise Verification Suite</div>
                  <div style="font-size:11px;color:var(--muted);">Blueprints, LLM Gateway, SQLite Memory, Project Import, Co-Pilot, SBOM</div>
                </div>
                <button class="green" id="runEvalBtn" onclick="runAllEvals()">▶ Run 20-Case Evals</button>
              </div>
              <div id="evalSummaryBar" style="margin-bottom:10px;"></div>
              <div id="evalTableWrap" style="max-height:380px;overflow-y:auto;"></div>
            </div>
          </div>
        </div>
      </div>
    </section>
  </main>

<script>
const STATE = {
  blueprints: [],
  builds: [],
  current: null,
  activeFile: null,
  fileHistory: [],
  mcpTools: [],
  selectedMcpTool: null,
  selectedBlueprintId: null
};

function esc(s) {
  return String(s ?? "").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
}

async function init() {
  try {
    const [bpsRes, bldsRes, mcpRes] = await Promise.all([
      fetch("/api/blueprints"),
      fetch("/api/builds"),
      fetch("/mcp/tools")
    ]);
    if (bpsRes.ok) {
      STATE.blueprints = (await bpsRes.json()).blueprints || [];
      renderBlueprints();
    }
    if (bldsRes.ok) {
      STATE.builds = (await bldsRes.json()).builds || [];
      renderHistory();
      if (STATE.builds.length > 0) await loadBuild(STATE.builds[0]);
    }
    if (mcpRes.ok) {
      STATE.mcpTools = (await mcpRes.json()).tools || [];
      renderMcpTools();
    }
    await Promise.all([refreshDatabaseOverview(), refreshLlmProviders()]);
  } catch (err) {
    document.getElementById("buildBanner").textContent = "Preview mode: run via Docker for live SQLite, Pytest & LLM features.";
  }
}

function renderBlueprints() {
  const box = document.getElementById("blueprintChips");
  const extraIdeas = [
    { label: "Crypto Arbitrage Engine", idea: "Build NovaArbitrage: cross-exchange crypto arbitrage spread and liquidity slippage execution scorer" },
    { label: "SaaS Churn Ops", idea: "Build RetainPulse: B2B SaaS customer churn prediction, seat utilization and renewal alert platform" }
  ];
  const bpButtons = STATE.blueprints.map(b =>
    `<button type="button" class="chip ${STATE.selectedBlueprintId === b.blueprint_id ? 'active' : ''}" onclick="pickBlueprint('${b.blueprint_id}')">${esc(b.name)}</button>`
  );
  const customButtons = extraIdeas.map(c =>
    `<button type="button" class="chip" onclick="pickCustomIdea('${esc(c.idea)}')">${esc(c.label)}</button>`
  );
  box.innerHTML = bpButtons.concat(customButtons).join("");
  if (!document.getElementById("ideaInput").value && STATE.blueprints.length > 0) {
    document.getElementById("ideaInput").value = STATE.blueprints[0].default_idea;
    STATE.selectedBlueprintId = STATE.blueprints[0].blueprint_id;
  }
}

function pickBlueprint(id) {
  const bp = STATE.blueprints.find(x => x.blueprint_id === id);
  if (!bp) return;
  STATE.selectedBlueprintId = id;
  document.getElementById("ideaInput").value = bp.default_idea;
  document.getElementById("projectNameInput").value = bp.project_name;
  renderBlueprints();
}

function pickCustomIdea(idea) {
  STATE.selectedBlueprintId = null;
  document.getElementById("ideaInput").value = idea;
  document.getElementById("projectNameInput").value = "";
  renderBlueprints();
}

async function triggerBuild() {
  const idea = document.getElementById("ideaInput").value.trim();
  if (idea.length < 5) return alert("Enter a software description.");
  const btn = document.getElementById("buildBtn");
  const banner = document.getElementById("buildBanner");
  btn.disabled = true;
  btn.textContent = "⏳ Running Enterprise SDLC + Pytest...";
  banner.textContent = "Memory Recall -> LLM Architect -> 12-File SQLite Coder -> Pytest -> SecOps/SBOM...";
  try {
    const res = await fetch("/api/builds", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        idea,
        blueprint_id: STATE.selectedBlueprintId,
        project_name: document.getElementById("projectNameInput").value.trim() || null,
        inject_fault_demo: document.getElementById("injectFaultToggle").checked,
        llm_provider: document.getElementById("llmProviderSelect").value
      })
    });
    const build = await res.json();
    if (!res.ok) throw new Error(build.detail || "Build failed");
    STATE.builds.unshift(build);
    renderHistory();
    await loadBuild(build);
    await refreshDatabaseOverview();
    banner.textContent = `Built ${build.prd.project_name} (${build.files.length} files, ${build.total_loc} LOC) via ${build.llm_provider_used}`;
  } catch (e) {
    banner.textContent = "Error: " + e.message;
  } finally {
    btn.disabled = false;
    btn.textContent = "⚡ Generate 12-File Enterprise Repo (Ctrl+Enter)";
  }
}

async function uploadZipProject() {
  const fileEl = document.getElementById("importZipFile");
  if (!fileEl.files || fileEl.files.length === 0) return alert("Pick a .zip repository archive first.");
  const f = fileEl.files[0];
  const pname = document.getElementById("importProjectName").value.trim() || f.name.replace(/\\.zip$/i, "");
  const btn = document.getElementById("importZipBtn");
  const banner = document.getElementById("buildBanner");
  btn.disabled = true;
  banner.textContent = `Importing ${f.name} into sandbox workspace & SQLite...`;
  try {
    const res = await fetch(`/api/builds/import-zip?project_name=${encodeURIComponent(pname)}`, {
      method: "POST",
      headers: {"Content-Type": "application/zip"},
      body: f
    });
    const build = await res.json();
    if (!res.ok) throw new Error(build.detail || "Import failed");
    STATE.builds.unshift(build);
    renderHistory();
    await loadBuild(build);
    await refreshDatabaseOverview();
    switchTab("verify");
    banner.textContent = `Imported ${build.prd.project_name} (${build.files.length} files), AST Score ${build.scorecard.overall_score}/100!`;
  } catch (e) {
    banner.textContent = "Import error: " + e.message;
  } finally {
    btn.disabled = false;
  }
}

function renderHistory() {
  const wrap = document.getElementById("historyList");
  wrap.innerHTML = STATE.builds.map(b => {
    const active = STATE.current && STATE.current.build_id === b.build_id ? "active" : "";
    const tag = b.live_neural_llm ? '<span class="badge-info">Neural LLM</span>' : (b.llm_provider_used === 'imported-workspace' ? '<span class="badge-warn">Imported</span>' : '');
    return `<div class="history-item ${active}" onclick="selectBuild('${b.build_id}')">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong>${esc(b.prd.project_name)}</strong>
        <span class="${b.test_report.passed ? 'badge-pass' : 'badge-fail'}">${b.test_report.passed_tests}/${b.test_report.total_tests}</span>
      </div>
      <div style="font-size:10.5px;color:var(--muted);margin-top:3px;">${esc(b.prd.domain_category)} ${tag}</div>
    </div>`;
  }).join("");
}

function selectBuild(id) {
  const b = STATE.builds.find(x => x.build_id === id);
  if (b) loadBuild(b);
}

async function loadBuild(b) {
  STATE.current = b;
  renderHistory();

  document.getElementById("mFiles").textContent = b.files.length;
  document.getElementById("mLoc").textContent = b.total_loc;
  document.getElementById("mTests").textContent = `${b.test_report.passed_tests}/${b.test_report.total_tests} ${b.test_report.passed ? '✓' : '✗'}`;
  document.getElementById("mGrade").textContent = `${b.scorecard.grade} (${b.scorecard.overall_score})`;
  document.getElementById("mHours").textContent = `${(b.sbom || []).length} pkgs / ${b.estimated_eng_hours_saved}h`;
  document.getElementById("activeLlmBadge").textContent = `${b.llm_provider_used} • SQLite WAL`;

  document.getElementById("downloadZipBtn").href = b.zip_download_url;
  document.getElementById("openPreviewNewTab").href = b.live_preview_url;
  document.getElementById("liveAppFrame").src = b.live_preview_url;
  document.getElementById("buildLatencyBadge").textContent = `Build ${b.build_id} • ${b.total_duration_ms} ms • ${b.llm_model_used}`;

  renderSvgPipeline(b.stages);
  renderStagesAndPrd(b);
  renderFileTree(b);
  renderVerification(b);
  renderSdlcAndDora(b);
  onSelectEndpointPreset();
  await loadFileHistory(b.build_id);
}

function renderSvgPipeline(stages) {
  const svg = document.getElementById("pipelineSvg");
  const n = Math.max(stages.length, 1);
  const w = Math.floor((950 - (n - 1) * 14) / n), gap = 14, startX = 12;
  const nodes = stages.map((st, i) => {
    const x = startX + i * (w + gap);
    const col = st.status === "COMPLETED" ? "#10b981" : "#f59e0b";
    const arrow = i < stages.length - 1
      ? `<line x1="${x+w}" y1="54" x2="${x+w+gap}" y2="54" stroke="#4f46e5" stroke-width="2.5" marker-end="url(#arr)"/>`
      : "";
    return `${arrow}<rect x="${x}" y="16" width="${w}" height="76" rx="10" fill="#111827" stroke="${col}" stroke-width="1.6"/>
      <text x="${x+10}" y="37" fill="#94a3b8" font-size="10" font-weight="700">STAGE ${i+1}</text>
      <text x="${x+10}" y="55" fill="#f8fafc" font-size="12" font-weight="700">${esc(st.agent_name)}</text>
      <text x="${x+10}" y="75" fill="${col}" font-size="10" font-weight="600">${st.duration_ms} ms • ${esc(st.status)}</text>`;
  }).join("");
  svg.innerHTML = `<defs><marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L0,6 L6,3 z" fill="#4f46e5"/></marker></defs>${nodes}`;
}

function renderStagesAndPrd(b) {
  const memBox = document.getElementById("recalledMemoryBanner");
  const mems = b.recalled_memories || [];
  if (mems.length > 0) {
    memBox.style.display = "block";
    memBox.innerHTML = `<div class="section-title">🧠 Semantic Memories Recalled Before Code Generation</div>` +
      mems.map(m => `<span class="badge-info" style="margin:2px 4px 2px 0;">${esc(m.agent_name)}: ${esc(m.title)}</span>`).join("");
  } else {
    memBox.style.display = "none";
  }

  document.getElementById("stagesDetail").innerHTML = b.stages.map((st, idx) => `
    <div class="card" style="padding:10px 12px;margin-bottom:0;">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong>${idx+1}. ${esc(st.agent_name)}</strong><span class="badge-pass">${st.duration_ms} ms</span>
      </div>
      <div style="font-size:11px;color:var(--accent2);margin:2px 0 6px;">${esc(st.role)}</div>
      <div style="font-size:12px;color:#cbd5e1;">${esc(st.summary)}</div>
    </div>
  `).join("");

  const ent = b.prd.entities[0];
  document.getElementById("prdSummary").innerHTML = `
    <div style="font-size:15px;font-weight:700;">${esc(b.prd.project_name)} <code style="font-size:11px;color:var(--accent2);">(${esc(b.prd.package_slug)})</code></div>
    <p style="color:var(--muted);margin:4px 0 10px;">${esc(b.prd.tagline)}</p>
    <table><thead><tr><th>Field</th><th>Type</th><th>Description</th></tr></thead>
    <tbody>${ent.fields.map(f => `<tr><td><code>${esc(f.name)}</code></td><td>${esc(f.field_type)}</td><td>${esc(f.description)}</td></tr>`).join("")}</tbody></table>
  `;

  document.getElementById("archSummary").innerHTML = `
    <pre class="terminal" style="font-size:11px;color:#93c5fd;margin-top:0;">${esc(b.architecture.mermaid_diagram)}</pre>
    <table><thead><tr><th>STRIDE</th><th>Surface</th><th>Control</th></tr></thead>
    <tbody>${b.architecture.threat_model.map(t => `<tr><td><b>${esc(t.stride)}</b></td><td>${esc(t.surface)}</td><td>${esc(t.mitigation)}</td></tr>`).join("")}</tbody></table>
  `;
}

function renderFileTree(b) {
  document.getElementById("fileCountLabel").textContent = b.files.length;
  const list = document.getElementById("fileList");
  if (!STATE.activeFile || !b.files.some(f => f.path === STATE.activeFile)) {
    const engine = b.files.find(f => f.path.endsWith("engine.py")) || b.files[0];
    STATE.activeFile = engine.path;
  }
  list.innerHTML = b.files.map(f => `
    <div class="file-item ${f.path === STATE.activeFile ? 'active' : ''}" onclick="openFile('${esc(f.path)}')">
      <span style="overflow:hidden;text-overflow:ellipsis;">${esc(f.path)}</span>
      <span style="color:var(--muted);font-size:10px;">${f.lines_of_code}L</span>
    </div>
  `).join("");
  openFile(STATE.activeFile);
}

async function loadFileHistory(buildId) {
  const res = await fetch(`/api/builds/${buildId}/file-history`);
  if (res.ok) {
    STATE.fileHistory = (await res.json()).versions || [];
    updateVersionDropdown();
  }
}

function updateVersionDropdown() {
  const sel = document.getElementById("fileVersionSelect");
  const matches = STATE.fileHistory.filter(v => v.path === STATE.activeFile);
  if (matches.length === 0) {
    sel.innerHTML = `<option value="">v1 (current)</option>`;
    return;
  }
  sel.innerHTML = matches.map(m => `<option value="${m.id}">v${m.version} • ${esc(m.author_agent)}</option>`).join("");
}

async function loadSelectedVersion() {
  if (!STATE.current || !STATE.activeFile) return;
  const res = await fetch(`/api/builds/${STATE.current.build_id}/file-history?path=${encodeURIComponent(STATE.activeFile)}`);
  if (!res.ok) return;
  const list = (await res.json()).versions || [];
  const chosenId = parseInt(document.getElementById("fileVersionSelect").value, 10);
  const found = list.find(x => x.id === chosenId);
  if (found && found.content) document.getElementById("codeEditor").value = found.content;
}

function openFile(path) {
  if (!STATE.current) return;
  const gf = STATE.current.files.find(f => f.path === path);
  if (!gf) return;
  STATE.activeFile = path;
  document.querySelectorAll(".file-item").forEach(el => el.classList.toggle("active", el.textContent.includes(path)));
  document.getElementById("activeFilePath").textContent = gf.path;
  document.getElementById("activeFileMeta").textContent = `${gf.lines_of_code} lines • sha256:${gf.sha256}`;
  document.getElementById("codeEditor").value = gf.content;
  updateVersionDropdown();
}

async function saveAndRetestFile() {
  if (!STATE.current || !STATE.activeFile) return;
  const btn = document.getElementById("saveEditBtn");
  const msg = document.getElementById("editStatusMsg");
  btn.disabled = true;
  msg.textContent = "Persisting version to SQLite + running pytest...";
  try {
    const res = await fetch(`/api/builds/${STATE.current.build_id}/edit-file`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ path: STATE.activeFile, content: document.getElementById("codeEditor").value })
    });
    const updated = await res.json();
    const idx = STATE.builds.findIndex(x => x.build_id === updated.build_id);
    if (idx >= 0) STATE.builds[idx] = updated;
    await loadBuild(updated);
    await refreshDatabaseOverview();
    msg.innerHTML = updated.test_report.passed
      ? `<span style="color:#6ee7b7">Saved new SQLite version! Pytest passed (${updated.test_report.passed_tests}/${updated.test_report.total_tests}).</span>`
      : `<span style="color:#fca5a5">Saved, but pytest reported failures (${updated.test_report.passed_tests}/${updated.test_report.total_tests}).</span>`;
  } finally {
    btn.disabled = false;
  }
}

async function runCopilotEdit() {
  if (!STATE.current) return;
  const instr = document.getElementById("copilotPrompt").value.trim();
  if (instr.length < 3) return alert("Enter a Co-Pilot instruction.");
  const btn = document.getElementById("copilotBtn");
  btn.disabled = true;
  btn.textContent = "⏳ Applying & Re-Testing...";
  try {
    const res = await fetch(`/api/builds/${STATE.current.build_id}/copilot`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        instruction: instr,
        target_file: STATE.activeFile,
        llm_provider: document.getElementById("llmProviderSelect").value
      })
    });
    const updated = await res.json();
    if (!res.ok) throw new Error(updated.detail || "Co-Pilot failed");
    const idx = STATE.builds.findIndex(x => x.build_id === updated.build_id);
    if (idx >= 0) STATE.builds[idx] = updated;
    await loadBuild(updated);
    await refreshDatabaseOverview();
    document.getElementById("editStatusMsg").innerHTML = `<span style="color:#6ee7b7">Co-Pilot applied edit -> saved new SQLite version -> pytest ${updated.test_report.passed_tests}/${updated.test_report.total_tests} passed!</span>`;
  } finally {
    btn.disabled = false;
    btn.textContent = "Apply Edit & Re-Test";
  }
}

function renderVerification(b) {
  const healCard = document.getElementById("healingCard");
  if (b.test_report.self_healed && b.test_report.healing_events.length > 0) {
    const ev = b.test_report.healing_events[0];
    healCard.style.display = "block";
    document.getElementById("healingMeta").innerHTML = `<b>Fault:</b> ${esc(ev.fault_type)} | <b>Fix:</b> ${esc(ev.fix_applied)}`;
    document.getElementById("diffViewer").innerHTML = ev.diff_preview.split("\\n").map(line => {
      if (line.startsWith("+") && !line.startsWith("+++")) return `<span class="diff-line-add">${esc(line)}</span>`;
      if (line.startsWith("-") && !line.startsWith("---")) return `<span class="diff-line-del">${esc(line)}</span>`;
      if (line.startsWith("@@") || line.startsWith("---") || line.startsWith("+++")) return `<span class="diff-line-hdr">${esc(line)}</span>`;
      return `<span>${esc(line)}</span>\\n`;
    }).join("");
  } else {
    healCard.style.display = "none";
  }

  document.getElementById("pytestOutput").textContent = b.test_report.pytest_stdout;
  const sc = b.scorecard;
  document.getElementById("scorecardPanel").innerHTML = `
    <div style="display:flex;gap:14px;align-items:center;margin-bottom:10px;">
      <div style="font-size:26px;font-weight:800;color:${sc.release_approved ? '#6ee7b7' : '#fca5a5'};">${sc.overall_score}/100 (${esc(sc.grade)})</div>
      <div style="font-size:11.5px;color:var(--muted);">Type Safety ${sc.type_coverage_pct}% • Docstrings ${sc.doc_score}% • Ruff: ${esc(b.test_report.ruff_stdout)}</div>
    </div>
    <table><thead><tr><th>Rule</th><th>Status</th><th>Detail</th></tr></thead>
    <tbody>${sc.findings.map(f => `<tr><td><code>${esc(f.rule_id)}</code></td><td><span class="${f.status==='PASS'?'badge-pass':(f.status==='WARN'?'badge-warn':'badge-fail')}">${esc(f.status)}</span></td><td>${esc(f.detail)}</td></tr>`).join("")}</tbody></table>
  `;

  const sbom = b.sbom || [];
  document.getElementById("sbomPanel").innerHTML = `<table>
    <thead><tr><th>Package</th><th>Version</th><th>License</th><th>Scope</th><th>PURL</th></tr></thead>
    <tbody>${sbom.map(c => `<tr><td><b>${esc(c.name)}</b></td><td><code>${esc(c.version)}</code></td><td>${esc(c.license)}</td><td>${esc(c.scope)}</td><td><code>${esc(c.purl)}</code></td></tr>`).join("")}</tbody>
  </table>`;
}

function renderSdlcAndDora(b) {
  const d = b.dora_metrics || {};
  document.getElementById("doraGrid").innerHTML = `
    <div class="card" style="margin:0;"><div class="section-title">Deploy Frequency</div><strong style="font-size:15px;">${esc(d.deployment_frequency || 'Continuous')}</strong></div>
    <div class="card" style="margin:0;"><div class="section-title">Change Lead Time</div><strong style="font-size:15px;color:#6ee7b7;">${esc(d.lead_time_for_changes || '-')}</strong></div>
    <div class="card" style="margin:0;"><div class="section-title">Change Failure Rate</div><strong style="font-size:15px;">${d.change_failure_rate_pct ?? 0}%</strong></div>
    <div class="card" style="margin:0;"><div class="section-title">MTTR &amp; Tier</div><strong style="font-size:15px;color:#22d3ee;">${d.mttr_minutes ?? 0}m (${d.elite_tier ? 'DORA ELITE' : 'STANDARD'})</strong></div>
  `;

  const tkts = b.sprint_tickets || [];
  document.getElementById("ticketsTableWrap").innerHTML = `<table>
    <thead><tr><th>Key</th><th>Title</th><th>Points</th><th>Assignee</th><th>Status</th></tr></thead>
    <tbody>${tkts.map(t => `<tr>
      <td><code>${esc(t.ticket_key)}</code></td>
      <td><b>${esc(t.title)}</b><div style="font-size:10.5px;color:var(--muted);">${esc(t.acceptance_criteria)}</div></td>
      <td>${t.story_points}</td>
      <td>${esc(t.assignee_agent)}</td>
      <td><select onchange="updateTicketStatus('${esc(t.ticket_id)}', this.value)">
        ${['TODO','IN_PROGRESS','DONE','BLOCKED'].map(s => `<option value="${s}" ${t.status===s?'selected':''}>${s}</option>`).join("")}
      </select></td>
    </tr>`).join("")}</tbody>
  </table>`;

  const adrs = b.adr_records || [];
  document.getElementById("adrListPanel").innerHTML = adrs.map(a => `
    <div class="card" style="background:var(--surface2);margin-bottom:10px;">
      <div style="display:flex;justify-content:space-between;"><strong>${esc(a.adr_number)}: ${esc(a.title)}</strong><span class="badge-pass">${esc(a.status)}</span></div>
      <div style="font-size:11.5px;color:var(--muted);margin-top:5px;"><b>Context:</b> ${esc(a.context)}</div>
      <div style="font-size:11.5px;margin-top:4px;"><b>Decision:</b> ${esc(a.decision)}</div>
      <div style="font-size:11.5px;color:#93c5fd;margin-top:4px;"><b>Consequences:</b> ${esc(a.consequences)}</div>
    </div>
  `).join("");
}

async function addSprintTicket() {
  if (!STATE.current) return;
  const title = document.getElementById("newTicketTitle").value.trim();
  if (title.length < 3) return;
  const res = await fetch(`/api/builds/${STATE.current.build_id}/tickets`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ title, status: "IN_PROGRESS", priority: "P1" })
  });
  if (res.ok) {
    const tkts = (await (await fetch(`/api/builds/${STATE.current.build_id}/tickets`)).json()).tickets;
    STATE.current.sprint_tickets = tkts;
    document.getElementById("newTicketTitle").value = "";
    renderSdlcAndDora(STATE.current);
  }
}

async function updateTicketStatus(tid, status) {
  if (!STATE.current) return;
  await fetch(`/api/builds/${STATE.current.build_id}/tickets`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ ticket_id: tid, status })
  });
}

async function refreshDatabaseOverview() {
  const res = await fetch("/api/database/overview");
  if (!res.ok) return;
  const d = await res.json();
  const c = d.table_counts;
  document.getElementById("dbStatsGrid").innerHTML = `
    <div class="card" style="margin:0;"><div class="section-title">SQLite Engine</div><strong>${d.db_size_kb} KB (WAL)</strong></div>
    <div class="card" style="margin:0;"><div class="section-title">Persisted Builds</div><strong>${c.projects} projects</strong></div>
    <div class="card" style="margin:0;"><div class="section-title">File Versions</div><strong>${c.project_files} versions</strong></div>
    <div class="card" style="margin:0;"><div class="section-title">Agent Memories</div><strong>${c.agent_memories} vectors</strong></div>
  `;
  renderMemoriesList(d.recent_memories || []);
  document.getElementById("dbAuditPanel").innerHTML = `
    <div style="font-weight:700;margin-bottom:6px;">Recent File Versions</div>
    <table><thead><tr><th>Build</th><th>File</th><th>Ver</th><th>Author</th></tr></thead>
    <tbody>${(d.recent_file_versions||[]).slice(0,8).map(v => `<tr><td><code>${esc(v.build_id)}</code></td><td><code>${esc(v.path)}</code></td><td>v${v.version}</td><td>${esc(v.author_agent)}</td></tr>`).join("")}</tbody></table>
    <div style="font-weight:700;margin:12px 0 6px;">System Audit Log</div>
    <table><thead><tr><th>Actor</th><th>Event</th><th>Summary</th></tr></thead>
    <tbody>${(d.recent_audit_logs||[]).slice(0,8).map(l => `<tr><td><b>${esc(l.actor)}</b></td><td><code>${esc(l.event_type)}</code></td><td>${esc(l.summary)}</td></tr>`).join("")}</tbody></table>
  `;
}

function renderMemoriesList(mems) {
  document.getElementById("memoriesList").innerHTML = mems.map(m => `
    <div class="history-item" style="cursor:default;">
      <div style="display:flex;justify-content:space-between;">
        <strong>${esc(m.title)}</strong><span class="badge-info">${esc(m.agent_name)}</span>
      </div>
      <div style="font-size:11.5px;color:#cbd5e1;margin-top:3px;">${esc(m.content)}</div>
    </div>
  `).join("");
}

async function searchMemories() {
  const q = document.getElementById("memSearchInput").value.trim();
  const res = await fetch(`/api/memories?q=${encodeURIComponent(q)}`);
  if (res.ok) renderMemoriesList((await res.json()).memories || []);
}

async function saveNewMemory() {
  const title = document.getElementById("newMemTitle").value.trim();
  const content = document.getElementById("newMemContent").value.trim();
  if (title.length < 3 || content.length < 5) return alert("Enter title and rule content.");
  const res = await fetch("/api/memories", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ title, content, tags: ["custom", "team-rule"] })
  });
  if (res.ok) {
    document.getElementById("newMemTitle").value = "";
    document.getElementById("newMemContent").value = "";
    await refreshDatabaseOverview();
  }
}

async function refreshLlmProviders() {
  const res = await fetch("/api/llm/providers");
  if (!res.ok) return;
  const list = (await res.json()).providers || [];
  document.getElementById("llmProvidersGrid").innerHTML = list.map(p => `
    <div class="card" style="background:var(--surface2);margin:0;">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong>${esc(p.name)}</strong>
        <span class="${p.configured ? 'badge-pass' : 'badge-warn'}">${p.configured ? 'READY' : 'NEEDS KEY / DAEMON'}</span>
      </div>
      <div style="font-size:11px;color:var(--muted);margin:4px 0 8px;">${esc(p.description)} • <i>${esc(p.cost_tier)}</i></div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <input type="text" id="model-${p.provider_id}" value="${esc(p.active_model)}" style="flex:1;min-width:130px;" placeholder="Model ID" />
        ${p.requires_key ? `<input type="password" id="key-${p.provider_id}" placeholder="${p.key_present ? 'Key Saved (replace...)' : 'Paste API Key...'}" style="flex:1;min-width:130px;" />` : ''}
        ${p.provider_id === 'ollama-local' ? `<input type="text" id="url-${p.provider_id}" value="${esc(p.base_url)}" style="flex:1;min-width:150px;" placeholder="Ollama URL" />` : ''}
      </div>
      <div style="display:flex;gap:6px;margin-top:8px;">
        <button class="secondary" onclick="saveProviderCfg('${p.provider_id}')">Save Config</button>
        <button class="green" onclick="testProviderCfg('${p.provider_id}')">Test Live Call</button>
      </div>
    </div>
  `).join("");
}

async function saveProviderCfg(pid) {
  const modelEl = document.getElementById(`model-${pid}`);
  const keyEl = document.getElementById(`key-${pid}`);
  const urlEl = document.getElementById(`url-${pid}`);
  await fetch("/api/llm/configure", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      provider_id: pid,
      model_name: modelEl ? modelEl.value.trim() : "",
      api_key: keyEl ? keyEl.value.trim() : "",
      base_url: urlEl ? urlEl.value.trim() : ""
    })
  });
  await refreshLlmProviders();
}

async function testProviderCfg(pid) {
  await saveProviderCfg(pid);
  const out = document.getElementById("llmTestResult");
  out.style.display = "block";
  out.textContent = `Testing ${pid}...`;
  const res = await fetch("/api/llm/test", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ provider_id: pid })
  });
  out.textContent = JSON.stringify(await res.json(), null, 2);
}

function reloadPreviewIframe() {
  if (STATE.current) document.getElementById("liveAppFrame").src = STATE.current.live_preview_url + "?t=" + Date.now();
}

function onSelectEndpointPreset() {
  const p = document.getElementById("apiPathPreset").value;
  const methodEl = document.getElementById("apiMethod");
  const payloadEl = document.getElementById("apiPayloadInput");
  if (p === "/api/items" && STATE.current) {
    methodEl.value = "POST";
    const ex = {};
    for (const f of STATE.current.prd.entities[0].fields) ex[f.name] = f.example;
    ex.label = "Live SQLite console check";
    payloadEl.value = JSON.stringify(ex, null, 2);
  } else if (p === "/api/simulate" && STATE.current) {
    methodEl.value = "POST";
    payloadEl.value = JSON.stringify({ intensity_multiplier: 1.55, threshold: STATE.current.prd.entities[0].high_threshold }, null, 2);
  } else {
    methodEl.value = "GET";
    payloadEl.value = "{}";
  }
}

async function sendTryEndpoint() {
  if (!STATE.current) return;
  const method = document.getElementById("apiMethod").value;
  const path = document.getElementById("apiPathPreset").value;
  let payload = null;
  if (method === "POST") {
    try { payload = JSON.parse(document.getElementById("apiPayloadInput").value || "{}"); }
    catch { return alert("Invalid JSON payload"); }
  }
  const res = await fetch(`/api/builds/${STATE.current.build_id}/try-endpoint`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ method, path, payload })
  });
  const data = await res.json();
  document.getElementById("apiLatencyOut").textContent = `HTTP ${data.status_code} • ${data.latency_ms} ms`;
  document.getElementById("apiResponseOut").textContent = JSON.stringify(data.response, null, 2);
}

function renderMcpTools() {
  const box = document.getElementById("mcpToolsList");
  box.innerHTML = STATE.mcpTools.map((t, i) => `
    <div class="history-item ${i===0 ? 'active' : ''}" id="mcp-${esc(t.name)}" onclick="selectMcpTool('${esc(t.name)}')">
      <div style="display:flex;justify-content:space-between;">
        <code>${esc(t.name)}</code><span style="font-size:10px;color:var(--accent2);">${esc(t.category)}</span>
      </div>
      <div style="font-size:10.5px;color:var(--muted);margin-top:2px;">${esc(t.description)}</div>
    </div>
  `).join("");
  if (STATE.mcpTools.length > 0) selectMcpTool(STATE.mcpTools[0].name);
}

function selectMcpTool(name) {
  STATE.selectedMcpTool = name;
  document.querySelectorAll("#mcpToolsList .history-item").forEach(el => el.classList.toggle("active", el.id === "mcp-" + name));
  const tool = STATE.mcpTools.find(t => t.name === name);
  if (tool) document.getElementById("mcpArgsInput").value = JSON.stringify(tool.default_args, null, 2);
}

async function runSelectedMcpTool() {
  if (!STATE.selectedMcpTool) return;
  let args = {};
  try { args = JSON.parse(document.getElementById("mcpArgsInput").value || "{}"); }
  catch { return alert("Invalid JSON args"); }
  const out = document.getElementById("mcpOutput");
  out.textContent = "Calling MCP tool...";
  const res = await fetch("/mcp/invoke", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ tool_name: STATE.selectedMcpTool, arguments: args })
  });
  out.textContent = JSON.stringify(await res.json(), null, 2);
}

async function runAllEvals() {
  const btn = document.getElementById("runEvalBtn");
  btn.disabled = true;
  btn.textContent = "⏳ Running 20 Evals...";
  try {
    const res = await fetch("/api/evals/run", { method: "POST" });
    const data = await res.json();
    document.getElementById("evalSummaryBar").innerHTML = `
      <span class="badge-pass">${data.passed_cases}/${data.total_cases} PASSED (${data.pass_rate_pct}%)</span>
      <span style="margin-left:10px;font-size:12px;color:var(--muted);">Cost: $${data.total_api_cost_usd.toFixed(2)} • ${data.total_duration_ms} ms</span>
    `;
    document.getElementById("evalTableWrap").innerHTML = `<table>
      <thead><tr><th>Case</th><th>Category</th><th>Status</th><th>Detail</th></tr></thead>
      <tbody>${data.cases.map(c => `<tr><td><code>${esc(c.case_id)}</code></td><td>${esc(c.category)}</td><td><span class="${c.passed?'badge-pass':'badge-fail'}">${c.passed?'PASS':'FAIL'}</span></td><td>${esc(c.detail)}</td></tr>`).join("")}</tbody>
    </table>`;
  } finally {
    btn.disabled = false;
    btn.textContent = "▶ Run 20-Case Evals";
  }
}

function switchTab(name) {
  document.querySelectorAll(".tab").forEach(t => t.classList.toggle("active", t.dataset.tab === name));
  document.querySelectorAll(".tab-panel").forEach(p => { p.style.display = p.id === "tab-" + name ? "block" : "none"; });
}

document.addEventListener("keydown", e => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") triggerBuild();
});
init();
</script>
</body>
</html>"""
