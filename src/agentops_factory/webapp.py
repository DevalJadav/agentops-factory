"""Interactive dark-mode Web IDE HTML generator for AgentOps Software Factory."""

from __future__ import annotations


def render_factory_ide() -> str:
    """Return self-contained HTML5/CSS/JS Software Factory IDE."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>AgentOps Software Factory — 6-Agent Autonomous App Builder</title>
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
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    padding: 10px 16px; background: linear-gradient(90deg, #0b1120 0%, #111b33 100%);
    border-bottom: 1px solid var(--border);
  }
  .brand { display: flex; align-items: center; gap: 10px; }
  .logo {
    width: 34px; height: 34px; border-radius: 9px;
    background: linear-gradient(135deg, #6366f1, #06b6d4);
    display: flex; align-items: center; justify-content: center;
    font-weight: 800; font-size: 15px; color: #fff; box-shadow: 0 0 18px rgba(99,102,241,0.4);
  }
  .pill {
    display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px;
    background: rgba(16,185,129,0.12); border: 1px solid rgba(16,185,129,0.35);
    color: #6ee7b7; font-size: 11px; font-weight: 600;
  }
  .metrics-strip { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .metric-box {
    background: var(--surface); border: 1px solid var(--border); border-radius: 8px;
    padding: 5px 10px; display: flex; flex-direction: column; min-width: 82px;
  }
  .metric-box small { font-size: 10px; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }
  .metric-box strong { font-size: 13px; color: #fff; margin-top: 1px; }

  .actions-bar { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  button, .btn {
    background: var(--accent); color: #fff; border: 1px solid transparent; border-radius: 8px;
    padding: 7px 12px; font-size: 12px; font-weight: 600; cursor: pointer; text-decoration: none;
    display: inline-flex; align-items: center; gap: 6px; transition: .15s;
  }
  button:hover, .btn:hover { filter: brightness(1.1); }
  button.secondary, .btn.secondary { background: var(--surface2); border-color: var(--border); color: var(--text); }
  button.green { background: #059669; }
  button.amber { background: #d97706; }
  button:disabled { opacity: 0.55; cursor: not-allowed; }
  select {
    background: var(--surface2); border: 1px solid var(--border); color: var(--text);
    border-radius: 8px; padding: 6px 10px; font-size: 12px;
  }

  .workspace {
    display: grid; grid-template-columns: 340px 1fr; height: calc(100vh - 61px); min-height: 620px;
  }
  @media (max-width: 1020px) { .workspace { grid-template-columns: 1fr; height: auto; } }

  .left-rail {
    background: var(--surface); border-right: 1px solid var(--border);
    padding: 14px; overflow-y: auto; display: flex; flex-direction: column; gap: 12px;
  }
  .section-title {
    font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em;
    color: var(--accent2); margin-bottom: 4px;
  }
  textarea, input[type="text"] {
    width: 100%; background: #070b14; border: 1px solid var(--border); color: var(--text);
    border-radius: 8px; padding: 9px 10px; font-family: inherit; font-size: 12.5px; resize: vertical;
  }
  textarea:focus, input:focus { outline: none; border-color: var(--accent); }

  .chips { display: flex; flex-wrap: wrap; gap: 6px; }
  .chip {
    background: var(--surface2); border: 1px solid var(--border); color: #cbd5e1;
    padding: 5px 8px; border-radius: 6px; font-size: 11px; cursor: pointer; transition: .12s;
  }
  .chip:hover, .chip.active { border-color: var(--accent); background: rgba(99,102,241,0.18); color: #fff; }

  .toggle-row {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    background: rgba(245,158,11,0.08); border: 1px solid rgba(245,158,11,0.28);
    border-radius: 8px; padding: 8px 10px; font-size: 12px;
  }
  .history-item {
    background: var(--surface2); border: 1px solid var(--border); border-radius: 8px;
    padding: 8px 10px; cursor: pointer; margin-bottom: 6px; transition: .12s;
  }
  .history-item:hover, .history-item.active { border-color: var(--accent2); background: rgba(34,211,238,0.08); }

  .main-pane { display: flex; flex-direction: column; overflow: hidden; background: var(--bg); }
  .tabs {
    display: flex; gap: 4px; padding: 8px 14px 0; background: var(--surface);
    border-bottom: 1px solid var(--border); overflow-x: auto;
  }
  .tab {
    background: transparent; color: var(--muted); border: 1px solid transparent; border-bottom: none;
    border-radius: 8px 8px 0 0; padding: 9px 14px; font-weight: 600; cursor: pointer; white-space: nowrap;
  }
  .tab.active { background: var(--bg); color: #fff; border-color: var(--border); }
  .tab-body { flex: 1; overflow-y: auto; padding: 16px; }

  .card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
    padding: 14px; margin-bottom: 14px;
  }
  .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 14px; }
  .dag-wrap {
    background: #060a12; border: 1px solid var(--border); border-radius: 10px;
    padding: 12px; overflow-x: auto; margin-bottom: 14px;
  }

  .code-split { display: grid; grid-template-columns: 245px 1fr; gap: 12px; min-height: 520px; }
  @media (max-width: 880px) { .code-split { grid-template-columns: 1fr; } }
  .file-tree {
    background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 8px;
    overflow-y: auto;
  }
  .file-item {
    display: flex; justify-content: space-between; align-items: center; padding: 7px 9px;
    border-radius: 6px; cursor: pointer; font-family: var(--mono); font-size: 11.5px; color: #cbd5e1;
  }
  .file-item:hover, .file-item.active { background: rgba(99,102,241,0.2); color: #fff; }
  .editor-pane {
    display: flex; flex-direction: column; gap: 8px; background: var(--surface);
    border: 1px solid var(--border); border-radius: 10px; padding: 10px;
  }
  .code-area {
    flex: 1; min-height: 440px; background: #050811; color: #e2e8f0; border: 1px solid #1e293b;
    border-radius: 8px; padding: 12px; font-family: var(--mono); font-size: 12px; line-height: 1.5;
  }

  .terminal {
    background: #04070d; border: 1px solid #1e293b; border-radius: 8px; padding: 12px;
    font-family: var(--mono); font-size: 11.5px; white-space: pre-wrap; color: #d1fae5; overflow-x: auto;
  }
  .diff-line-add { color: #4ade80; display: block; }
  .diff-line-del { color: #f87171; display: block; }
  .diff-line-hdr { color: #38bdf8; display: block; }

  .preview-split { display: grid; grid-template-columns: 1.25fr 1fr; gap: 14px; min-height: 560px; }
  @media (max-width: 1080px) { .preview-split { grid-template-columns: 1fr; } }
  iframe.live-frame {
    width: 100%; height: 540px; border: 1px solid var(--border); border-radius: 10px; background: #090d16;
  }

  table { width: 100%; border-collapse: collapse; font-size: 12px; }
  th, td { text-align: left; padding: 8px; border-bottom: 1px solid var(--border); }
  th { color: var(--muted); font-size: 11px; text-transform: uppercase; }
  .badge-pass { background: rgba(16,185,129,0.16); color: #6ee7b7; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; }
  .badge-fail { background: rgba(239,68,68,0.16); color: #fca5a5; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; }
  .badge-warn { background: rgba(245,158,11,0.16); color: #fcd34d; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; }

  .modal-backdrop {
    position: fixed; inset: 0; background: rgba(2,6,23,0.75); display: none;
    align-items: center; justify-content: center; z-index: 50; padding: 16px;
  }
  .modal-backdrop.open { display: flex; }
  .modal {
    background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
    max-width: 560px; width: 100%; padding: 18px;
  }
</style>
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <div class="logo">AF</div>
      <div>
        <div style="font-weight:800;font-size:15px;">AgentOps Software Factory</div>
        <div style="font-size:11px;color:var(--muted);">Planner → Architect → Coder → Sandbox Pytest → AST SecOps → Live Deploy</div>
      </div>
      <span class="pill" id="statusPill">6 Agents Online • $0.00 COGS</span>
    </div>

    <div class="metrics-strip">
      <div class="metric-box"><small>Files</small><strong id="mFiles">-</strong></div>
      <div class="metric-box"><small>Lines (LOC)</small><strong id="mLoc">-</strong></div>
      <div class="metric-box"><small>Pytest Gate</small><strong id="mTests">-</strong></div>
      <div class="metric-box"><small>SecOps Grade</small><strong id="mGrade">-</strong></div>
      <div class="metric-box"><small>Hours Saved</small><strong id="mHours">-</strong></div>
    </div>

    <div class="actions-bar">
      <select id="planSelect" title="SaaS Subscription Tier">
        <option value="starter-free">Starter ($0/mo • Local)</option>
        <option value="pro-builder">Pro Builder ($79/mo)</option>
        <option value="enterprise-factory">Enterprise ($249/mo)</option>
      </select>
      <button class="secondary" onclick="openByokModal()">BYOK Keys</button>
      <a class="btn green" id="downloadZipBtn" href="#" download>⬇ Export Repo (.zip)</a>
    </div>
  </header>

  <main class="workspace">
    <aside class="left-rail">
      <div>
        <div class="section-title">1. Describe Software To Build</div>
        <textarea id="ideaInput" rows="4" placeholder="Describe any microservice, SaaS API, or operational platform..."></textarea>
      </div>

      <div>
        <div class="section-title">Optional Project Name</div>
        <input type="text" id="projectNameInput" placeholder="e.g. SentinelPay, NovaArbitrage..." />
      </div>

      <div>
        <div class="section-title">One-Click Industry Blueprints & Ideas</div>
        <div class="chips" id="blueprintChips"></div>
      </div>

      <label class="toggle-row">
        <div>
          <div style="font-weight:700;color:#fcd34d;">Self-Healing Bug Demo</div>
          <div style="font-size:11px;color:var(--muted);">Inject a real logic bug so TesterAgent fails & patches it</div>
        </div>
        <input type="checkbox" id="injectFaultToggle" style="width:18px;height:18px;cursor:pointer;" />
      </label>

      <button id="buildBtn" onclick="triggerBuild()" style="width:100%;justify-content:center;padding:11px;font-size:13px;">
        ⚡ Generate, Test &amp; Deploy Software (Ctrl+Enter)
      </button>

      <div id="buildBanner" style="font-size:11.5px;color:var(--muted);min-height:18px;"></div>

      <div style="border-top:1px solid var(--border);padding-top:10px;flex:1;">
        <div class="section-title">Generated Builds History</div>
        <div id="historyList"></div>
      </div>
    </aside>

    <section class="main-pane">
      <nav class="tabs">
        <button class="tab active" data-tab="pipeline" onclick="switchTab('pipeline')">1. 6-Agent Pipeline &amp; PRD</button>
        <button class="tab" data-tab="code" onclick="switchTab('code')">2. Code Explorer &amp; Live Editor</button>
        <button class="tab" data-tab="verify" onclick="switchTab('verify')">3. Pytest, Self-Heal Diff &amp; SecOps</button>
        <button class="tab" data-tab="preview" onclick="switchTab('preview')">4. 🚀 Live App Preview &amp; API Tester</button>
        <button class="tab" data-tab="mcp" onclick="switchTab('mcp')">5. MCP Tools &amp; 15-Case Evals</button>
      </nav>

      <div class="tab-body">
        <!-- TAB 1: PIPELINE & PRD -->
        <div id="tab-pipeline" class="tab-panel">
          <div class="dag-wrap">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
              <strong style="font-size:13px;">Autonomous 6-Agent Execution Graph</strong>
              <span id="buildLatencyBadge" style="font-size:11px;color:var(--accent2);"></span>
            </div>
            <svg id="pipelineSvg" viewBox="0 0 980 110" width="100%" height="106"></svg>
          </div>

          <div id="stagesDetail" class="grid-2"></div>

          <div class="grid-2">
            <div class="card">
              <div class="section-title">Product Requirements Document (PRD)</div>
              <div id="prdSummary"></div>
            </div>
            <div class="card">
              <div class="section-title">Clean Architecture &amp; STRIDE Threat Model</div>
              <div id="archSummary"></div>
            </div>
          </div>
        </div>

        <!-- TAB 2: CODE EXPLORER & EDITOR -->
        <div id="tab-code" class="tab-panel" style="display:none;">
          <div class="code-split">
            <div class="file-tree">
              <div class="section-title" style="padding:4px 6px;">Repository Tree (9 Files)</div>
              <div id="fileList"></div>
            </div>
            <div class="editor-pane">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
                <div>
                  <strong id="activeFilePath" style="font-family:var(--mono);color:var(--accent2);"></strong>
                  <span id="activeFileMeta" style="font-size:11px;color:var(--muted);margin-left:8px;"></span>
                </div>
                <button class="green" id="saveEditBtn" onclick="saveAndRetestFile()">💾 Save File &amp; Re-Run Sandbox Pytest</button>
              </div>
              <textarea id="codeEditor" class="code-area" spellcheck="false"></textarea>
              <div id="editStatusMsg" style="font-size:11.5px;color:var(--muted);"></div>
            </div>
          </div>
        </div>

        <!-- TAB 3: PYTEST, DIFF & SECOPS -->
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
              <div id="pytestOutput" class="terminal" style="max-height:320px;overflow-y:auto;"></div>
            </div>
            <div class="card">
              <div class="section-title">Ruff Linter &amp; AST Security Gate Scorecard</div>
              <div id="scorecardPanel"></div>
            </div>
          </div>
        </div>

        <!-- TAB 4: LIVE APP PREVIEW & API CONSOLE -->
        <div id="tab-preview" class="tab-panel" style="display:none;">
          <div class="preview-split">
            <div class="card" style="margin:0;">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                <div>
                  <strong style="font-size:13px;">Live Interactive App Runtime</strong>
                  <div style="font-size:11px;color:var(--muted);">Directly executes your newly generated FastAPI + Engine code</div>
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
                <select id="apiMethod">
                  <option value="GET">GET</option>
                  <option value="POST">POST</option>
                </select>
                <select id="apiPathPreset" style="flex:1;" onchange="onSelectEndpointPreset()">
                  <option value="/health">/health</option>
                  <option value="/api/meta">/api/meta</option>
                  <option value="/api/items">/api/items</option>
                  <option value="/api/analytics">/api/analytics</option>
                  <option value="/api/simulate">/api/simulate</option>
                </select>
                <button onclick="sendTryEndpoint()">Send</button>
              </div>
              <div style="font-size:11px;color:var(--muted);">Request JSON Payload (for POST calls):</div>
              <textarea id="apiPayloadInput" rows="7" style="font-family:var(--mono);font-size:11.5px;">{}</textarea>
              <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--muted);">
                <span>HTTP Response</span>
                <span id="apiLatencyOut"></span>
              </div>
              <div id="apiResponseOut" class="terminal" style="min-height:220px;max-height:270px;overflow-y:auto;"></div>
            </div>
          </div>
        </div>

        <!-- TAB 5: MCP TOOLS & EVALS -->
        <div id="tab-mcp" class="tab-panel" style="display:none;">
          <div class="grid-2">
            <div class="card">
              <div class="section-title">8 FastMCP Factory Tools Playground</div>
              <div id="mcpToolsList" style="display:flex;flex-direction:column;gap:8px;margin-bottom:10px;"></div>
              <div style="font-size:11px;color:var(--muted);margin-bottom:4px;">Tool Arguments (JSON):</div>
              <textarea id="mcpArgsInput" rows="4" style="font-family:var(--mono);font-size:11.5px;">{}</textarea>
              <div style="margin-top:8px;display:flex;gap:8px;">
                <button onclick="runSelectedMcpTool()">Invoke MCP Tool</button>
              </div>
              <div id="mcpOutput" class="terminal" style="margin-top:10px;min-height:150px;max-height:260px;overflow-y:auto;"></div>
            </div>

            <div class="card">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                <div>
                  <div class="section-title" style="margin:0;">15-Case Zero-Key Verification Suite</div>
                  <div style="font-size:11px;color:var(--muted);">Tests blueprints, custom NLP builds, self-healing, AST security &amp; live runtime</div>
                </div>
                <button class="green" id="runEvalBtn" onclick="runAllEvals()">▶ Run 15-Case Evals</button>
              </div>
              <div id="evalSummaryBar" style="margin-bottom:10px;"></div>
              <div id="evalTableWrap" style="max-height:420px;overflow-y:auto;"></div>
            </div>
          </div>
        </div>
      </div>
    </section>
  </main>

  <div class="modal-backdrop" id="byokModal">
    <div class="modal">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <strong style="font-size:15px;">Optional BYOK Cloud Model Keys ($0 Default)</strong>
        <button class="secondary" onclick="closeByokModal()">✕</button>
      </div>
      <p style="color:var(--muted);font-size:12px;margin-top:0;">
        AgentOps Software Factory runs 100% locally at <b>$0.00 mandatory API cost</b> via deterministic AST + Clean Architecture synthesis.
        If you want to connect your own Frontier LLM keys in browser session storage for extended prompting, configure them here (never persisted on our servers).
      </p>
      <label style="font-size:11px;color:var(--muted);">OpenAI / Anthropic / Gemini Key (Browser-Only)</label>
      <input type="text" id="byokInput" placeholder="sk-... or AIza... (optional)" style="margin:6px 0 12px;" />
      <div style="display:flex;justify-content:flex-end;gap:8px;">
        <button class="secondary" onclick="closeByokModal()">Cancel</button>
        <button onclick="saveByok()">Save Locally</button>
      </div>
    </div>
  </div>

<script>
const STATE = {
  blueprints: [],
  builds: [],
  current: null,
  activeFile: null,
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
      const data = await bpsRes.json();
      STATE.blueprints = data.blueprints || [];
      renderBlueprints();
    }
    if (bldsRes.ok) {
      const data = await bldsRes.json();
      STATE.builds = data.builds || [];
      renderHistory();
      if (STATE.builds.length > 0) loadBuild(STATE.builds[0]);
    }
    if (mcpRes.ok) {
      const data = await mcpRes.json();
      STATE.mcpTools = data.tools || [];
      renderMcpTools();
    }
  } catch (err) {
    document.getElementById("buildBanner").textContent = "Preview mode: start FastAPI server (`uvicorn agentops_factory.api:app`) for live builds.";
  }
}

function renderBlueprints() {
  const box = document.getElementById("blueprintChips");
  const extraIdeas = [
    { id: "custom-crypto", label: "Crypto Arbitrage Engine", idea: "Build NovaArbitrage: cross-exchange crypto arbitrage spread and liquidity slippage execution scorer" },
    { id: "custom-churn", label: "SaaS Churn Ops", idea: "Build RetainPulse: B2B SaaS customer churn prediction, seat utilization and renewal alert platform" }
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
  if (idea.length < 5) return alert("Enter at least a short software description.");
  const btn = document.getElementById("buildBtn");
  const banner = document.getElementById("buildBanner");
  btn.disabled = true;
  btn.textContent = "⏳ Running 6 Agents + Subprocess Pytest...";
  banner.textContent = "Planner → Architect → Coder → Pytest Sandbox → AST Reviewer → Packager...";
  try {
    const res = await fetch("/api/builds", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        idea,
        blueprint_id: STATE.selectedBlueprintId,
        project_name: document.getElementById("projectNameInput").value.trim() || null,
        inject_fault_demo: document.getElementById("injectFaultToggle").checked,
        tenant_id: document.getElementById("planSelect").value
      })
    });
    const build = await res.json();
    if (!res.ok) throw new Error(build.detail || "Build failed");
    STATE.builds.unshift(build);
    renderHistory();
    loadBuild(build);
    banner.textContent = `Built ${build.prd.project_name} (${build.total_loc} LOC) in ${build.total_duration_ms} ms`;
  } catch (e) {
    banner.textContent = "Error: " + e.message;
  } finally {
    btn.disabled = false;
    btn.textContent = "⚡ Generate, Test & Deploy Software (Ctrl+Enter)";
  }
}

function renderHistory() {
  const wrap = document.getElementById("historyList");
  wrap.innerHTML = STATE.builds.map(b => {
    const active = STATE.current && STATE.current.build_id === b.build_id ? "active" : "";
    const healTag = b.test_report.self_healed ? '<span class="badge-warn" style="margin-left:4px;">Self-Healed</span>' : '';
    return `<div class="history-item ${active}" onclick="selectBuild('${b.build_id}')">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong>${esc(b.prd.project_name)}</strong>
        <span class="${b.test_report.passed ? 'badge-pass' : 'badge-fail'}">${b.test_report.passed_tests}/${b.test_report.total_tests}</span>
      </div>
      <div style="font-size:11px;color:var(--muted);margin-top:3px;">${esc(b.prd.domain_category)} ${healTag}</div>
    </div>`;
  }).join("");
}

function selectBuild(id) {
  const b = STATE.builds.find(x => x.build_id === id);
  if (b) loadBuild(b);
}

function loadBuild(b) {
  STATE.current = b;
  renderHistory();

  document.getElementById("mFiles").textContent = b.files.length;
  document.getElementById("mLoc").textContent = b.total_loc;
  document.getElementById("mTests").textContent = `${b.test_report.passed_tests}/${b.test_report.total_tests} ${b.test_report.passed ? '✓' : '✗'}`;
  document.getElementById("mGrade").textContent = `${b.scorecard.grade} (${b.scorecard.overall_score})`;
  document.getElementById("mHours").textContent = `${b.estimated_eng_hours_saved}h ($${Math.round(b.estimated_cloud_cost_saved_usd)})`;

  document.getElementById("downloadZipBtn").href = b.zip_download_url;
  document.getElementById("openPreviewNewTab").href = b.live_preview_url;
  document.getElementById("liveAppFrame").src = b.live_preview_url;
  document.getElementById("buildLatencyBadge").textContent = `Build ${b.build_id} • ${b.total_duration_ms} ms • $0.00 COGS`;

  renderSvgPipeline(b.stages);
  renderStagesAndPrd(b);
  renderFileTree(b);
  renderVerification(b);
  onSelectEndpointPreset();
}

function renderSvgPipeline(stages) {
  const svg = document.getElementById("pipelineSvg");
  const w = 145, gap = 16, startX = 12;
  const nodes = stages.map((st, i) => {
    const x = startX + i * (w + gap);
    const col = st.status === "COMPLETED" ? "#10b981" : "#f59e0b";
    const arrow = i < stages.length - 1
      ? `<line x1="${x+w}" y1="54" x2="${x+w+gap}" y2="54" stroke="#4f46e5" stroke-width="2.5" marker-end="url(#arr)"/>`
      : "";
    return `
      ${arrow}
      <rect x="${x}" y="16" width="${w}" height="76" rx="10" fill="#111827" stroke="${col}" stroke-width="1.6"/>
      <text x="${x+10}" y="37" fill="#94a3b8" font-size="10" font-weight="700">STAGE ${i+1}</text>
      <text x="${x+10}" y="55" fill="#f8fafc" font-size="12.5" font-weight="700">${esc(st.agent_name)}</text>
      <text x="${x+10}" y="75" fill="${col}" font-size="10.5" font-weight="600">${st.duration_ms} ms • ${esc(st.status)}</text>
    `;
  }).join("");
  svg.innerHTML = `<defs><marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L0,6 L6,3 z" fill="#4f46e5"/></marker></defs>${nodes}`;
}

function renderStagesAndPrd(b) {
  document.getElementById("stagesDetail").innerHTML = b.stages.map((st, idx) => `
    <div class="card" style="padding:10px 12px;margin-bottom:0;">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong>${idx+1}. ${esc(st.agent_name)}</strong>
        <span class="badge-pass">${st.duration_ms} ms</span>
      </div>
      <div style="font-size:11px;color:var(--accent2);margin:2px 0 6px;">${esc(st.role)}</div>
      <div style="font-size:12px;color:#cbd5e1;">${esc(st.summary)}</div>
    </div>
  `).join("");

  const ent = b.prd.entities[0];
  document.getElementById("prdSummary").innerHTML = `
    <div style="font-size:15px;font-weight:700;">${esc(b.prd.project_name)} <code style="font-size:11px;color:var(--accent2);">(${esc(b.prd.package_slug)})</code></div>
    <p style="color:var(--muted);margin:4px 0 10px;">${esc(b.prd.tagline)}</p>
    <div style="font-weight:700;margin-bottom:6px;">Domain Entity: ${esc(ent.name)} (${esc(ent.metric_label)})</div>
    <table>
      <thead><tr><th>Field</th><th>Type</th><th>Description</th><th>Example</th></tr></thead>
      <tbody>
        ${ent.fields.map(f => `<tr><td><code>${esc(f.name)}</code></td><td>${esc(f.field_type)}</td><td>${esc(f.description)}</td><td><code>${esc(f.example)}</code></td></tr>`).join("")}
      </tbody>
    </table>
    <div style="font-weight:700;margin:12px 0 6px;">Generated REST Endpoints</div>
    <table>
      <thead><tr><th>Method</th><th>Path</th><th>Contract</th></tr></thead>
      <tbody>
        ${b.prd.endpoints.map(ep => `<tr><td><span class="badge-pass">${esc(ep.method)}</span></td><td><code>${esc(ep.path)}</code></td><td>${esc(ep.summary)}</td></tr>`).join("")}
      </tbody>
    </table>
  `;

  document.getElementById("archSummary").innerHTML = `
    <div style="font-weight:700;margin-bottom:6px;">Mermaid Topology</div>
    <pre class="terminal" style="font-size:11px;color:#93c5fd;margin-top:0;">${esc(b.architecture.mermaid_diagram)}</pre>
    <div style="font-weight:700;margin:10px 0 6px;">STRIDE Threat Mitigations</div>
    <table>
      <thead><tr><th>Category</th><th>Surface</th><th>Control</th></tr></thead>
      <tbody>
        ${b.architecture.threat_model.map(t => `<tr><td><b>${esc(t.stride)}</b></td><td>${esc(t.surface)}</td><td>${esc(t.mitigation)}</td></tr>`).join("")}
      </tbody>
    </table>
  `;
}

function renderFileTree(b) {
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

function openFile(path) {
  if (!STATE.current) return;
  const gf = STATE.current.files.find(f => f.path === path);
  if (!gf) return;
  STATE.activeFile = path;
  document.querySelectorAll(".file-item").forEach(el => {
    el.classList.toggle("active", el.textContent.includes(path));
  });
  document.getElementById("activeFilePath").textContent = gf.path;
  document.getElementById("activeFileMeta").textContent = `${gf.lines_of_code} lines • sha256:${gf.sha256} • ${gf.description}`;
  document.getElementById("codeEditor").value = gf.content;
  document.getElementById("editStatusMsg").textContent = "";
}

async function saveAndRetestFile() {
  if (!STATE.current || !STATE.activeFile) return;
  const btn = document.getElementById("saveEditBtn");
  const msg = document.getElementById("editStatusMsg");
  btn.disabled = true;
  msg.textContent = "Writing file to workspace and running real pytest + ruff...";
  try {
    const res = await fetch(`/api/builds/${STATE.current.build_id}/edit-file`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ path: STATE.activeFile, content: document.getElementById("codeEditor").value })
    });
    const updated = await res.json();
    if (!res.ok) throw new Error(updated.detail || "Save failed");
    const idx = STATE.builds.findIndex(x => x.build_id === updated.build_id);
    if (idx >= 0) STATE.builds[idx] = updated;
    loadBuild(updated);
    msg.innerHTML = updated.test_report.passed
      ? `<span style="color:#6ee7b7">Saved! Subprocess pytest passed (${updated.test_report.passed_tests}/${updated.test_report.total_tests}) in ${updated.test_report.duration_ms} ms.</span>`
      : `<span style="color:#fca5a5">Saved, but pytest reported failures (${updated.test_report.passed_tests}/${updated.test_report.total_tests}). Check Tab 3!</span>`;
  } catch (e) {
    msg.textContent = "Error: " + e.message;
  } finally {
    btn.disabled = false;
  }
}

function renderVerification(b) {
  const healCard = document.getElementById("healingCard");
  if (b.test_report.self_healed && b.test_report.healing_events.length > 0) {
    const ev = b.test_report.healing_events[0];
    healCard.style.display = "block";
    document.getElementById("healingMeta").innerHTML = `<b>Fault Detected:</b> ${esc(ev.fault_type)} in <code>${esc(ev.file_path)}</code><br/><b>Fix Applied:</b> ${esc(ev.fix_applied)}`;
    const diffHtml = ev.diff_preview.split("\\n").map(line => {
      if (line.startsWith("+") && !line.startsWith("+++")) return `<span class="diff-line-add">${esc(line)}</span>`;
      if (line.startsWith("-") && !line.startsWith("---")) return `<span class="diff-line-del">${esc(line)}</span>`;
      if (line.startsWith("@@") || line.startsWith("---") || line.startsWith("+++")) return `<span class="diff-line-hdr">${esc(line)}</span>`;
      return `<span>${esc(line)}</span>\\n`;
    }).join("");
    document.getElementById("diffViewer").innerHTML = diffHtml;
  } else {
    healCard.style.display = "none";
  }

  document.getElementById("pytestOutput").textContent = b.test_report.pytest_stdout;
  const sc = b.scorecard;
  document.getElementById("scorecardPanel").innerHTML = `
    <div style="display:flex;gap:14px;align-items:center;margin-bottom:10px;">
      <div style="font-size:28px;font-weight:800;color:${sc.release_approved ? '#6ee7b7' : '#fca5a5'};">${sc.overall_score}/100</div>
      <div>
        <div><b>Grade ${esc(sc.grade)}</b> • Type Safety ${sc.type_coverage_pct}% • Docstrings ${sc.doc_score}%</div>
        <div style="font-size:11px;color:var(--muted);">Ruff: ${esc(b.test_report.ruff_stdout)}</div>
      </div>
    </div>
    <table>
      <thead><tr><th>Rule</th><th>Severity</th><th>Status</th><th>Detail</th></tr></thead>
      <tbody>
        ${sc.findings.map(f => `<tr><td><code>${esc(f.rule_id)}</code></td><td>${esc(f.severity)}</td><td><span class="${f.status==='PASS' ? 'badge-pass' : (f.status==='WARN' ? 'badge-warn' : 'badge-fail')}">${esc(f.status)}</span></td><td>${esc(f.detail)}</td></tr>`).join("")}
      </tbody>
    </table>
  `;
}

function reloadPreviewIframe() {
  if (!STATE.current) return;
  document.getElementById("liveAppFrame").src = STATE.current.live_preview_url + "?t=" + Date.now();
}

function onSelectEndpointPreset() {
  const p = document.getElementById("apiPathPreset").value;
  const methodEl = document.getElementById("apiMethod");
  const payloadEl = document.getElementById("apiPayloadInput");
  if (p === "/api/items" && STATE.current) {
    methodEl.value = "POST";
    const ex = {};
    for (const f of STATE.current.prd.entities[0].fields) ex[f.name] = f.example;
    ex.label = "Live API Console test";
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
        <code>${esc(t.name)}</code>
        <span style="font-size:10px;color:var(--accent2);">${esc(t.category)}</span>
      </div>
      <div style="font-size:11px;color:var(--muted);margin-top:2px;">${esc(t.description)}</div>
    </div>
  `).join("");
  if (STATE.mcpTools.length > 0) selectMcpTool(STATE.mcpTools[0].name);
}

function selectMcpTool(name) {
  STATE.selectedMcpTool = name;
  document.querySelectorAll("#mcpToolsList .history-item").forEach(el => {
    el.classList.toggle("active", el.id === "mcp-" + name);
  });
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
  const data = await res.json();
  out.textContent = JSON.stringify(data, null, 2);
}

async function runAllEvals() {
  const btn = document.getElementById("runEvalBtn");
  btn.disabled = true;
  btn.textContent = "⏳ Running 15 Evals...";
  try {
    const res = await fetch("/api/evals/run", { method: "POST" });
    const data = await res.json();
    document.getElementById("evalSummaryBar").innerHTML = `
      <span class="badge-pass">${data.passed_cases}/${data.total_cases} PASSED (${data.pass_rate_pct}%)</span>
      <span style="margin-left:10px;font-size:12px;color:var(--muted);">Cost: $${data.total_api_cost_usd.toFixed(2)} • ${data.total_duration_ms} ms</span>
    `;
    document.getElementById("evalTableWrap").innerHTML = `
      <table>
        <thead><tr><th>Case</th><th>Category</th><th>Status</th><th>Detail</th></tr></thead>
        <tbody>
          ${data.cases.map(c => `<tr><td><code>${esc(c.case_id)}</code></td><td>${esc(c.category)}</td><td><span class="${c.passed?'badge-pass':'badge-fail'}">${c.passed?'PASS':'FAIL'}</span></td><td>${esc(c.detail)}</td></tr>`).join("")}
        </tbody>
      </table>
    `;
  } finally {
    btn.disabled = false;
    btn.textContent = "▶ Run 15-Case Evals";
  }
}

function switchTab(name) {
  document.querySelectorAll(".tab").forEach(t => t.classList.toggle("active", t.dataset.tab === name));
  document.querySelectorAll(".tab-panel").forEach(p => { p.style.display = p.id === "tab-" + name ? "block" : "none"; });
}

function openByokModal() { document.getElementById("byokModal").classList.add("open"); }
function closeByokModal() { document.getElementById("byokModal").classList.remove("open"); }
function saveByok() {
  const v = document.getElementById("byokInput").value.trim();
  if (v) localStorage.setItem("agentops_factory_byok", v);
  closeByokModal();
}

document.addEventListener("keydown", e => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") triggerBuild();
});
init();
</script>
</body>
</html>"""
