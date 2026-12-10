"""Agent-decided custom multi-view full-stack web application builder (6 distinct domain modes & 5 palettes)."""

from __future__ import annotations

import json
from typing import Any

THEME_PALETTES: dict[str, dict[str, str]] = {
    "indigo_glass": {"bg": "#090d16", "panel": "#111827", "card": "#161f33", "border": "#243047", "text": "#f3f4f6", "muted": "#9ca3af", "accent": "#6366f1", "accent2": "#22d3ee"},
    "emerald_mint": {"bg": "#06120e", "panel": "#0d1f19", "card": "#122921", "border": "#1e3f33", "text": "#ecfdf5", "muted": "#86efac", "accent": "#10b981", "accent2": "#34d399"},
    "amber_gold": {"bg": "#120d05", "panel": "#1f1709", "card": "#291f0d", "border": "#423217", "text": "#fffbeb", "muted": "#fcd34d", "accent": "#f59e0b", "accent2": "#fb923c"},
    "rose_neon": {"bg": "#140812", "panel": "#210e1d", "card": "#2c1327", "border": "#471e3f", "text": "#fdf2f8", "muted": "#f9a8d4", "accent": "#ec4899", "accent2": "#a855f7"},
    "cyan_slate": {"bg": "#07111a", "panel": "#0f1d2b", "card": "#15283b", "border": "#223c57", "text": "#f0f9ff", "muted": "#7dd3fc", "accent": "#06b6d4", "accent2": "#3b82f6"},
}

ARCHETYPE_CATALOG: dict[str, dict[str, Any]] = {
    "ecommerce": {
        "id": "ecommerce",
        "app_mode": "marketplace_swap",
        "default_palette": "emerald_mint",
        "badge": "🛒 Marketplace & Credit Exchange",
        "title": "Catalog Grid, Live Wallet / Cart & Swap Matchmaker",
        "cta": "Publish Listing / Order",
        "sim_label": "Simulate Peak Marketplace Traffic",
        "table_title": "SQLite Transactions & Listings Ledger",
        "default_tabs": ["Catalog & Matchmaker", "Publish & Ledger", "Stress Simulator", "Agent Architecture"],
    },
    "game_arena": {
        "id": "game_arena",
        "app_mode": "interactive_game",
        "default_palette": "rose_neon",
        "badge": "🎮 Playable Challenge Arena & Podium",
        "title": "Multi-Round Interactive Arena & Global Leaderboard",
        "cta": "Save Match Run",
        "sim_label": "Simulate Tournament Difficulty Surge",
        "table_title": "Global SQLite Leaderboard",
        "default_tabs": ["Play Arena", "Global Leaderboard", "Tournament Sim", "Agent Architecture"],
    },
    "crm_kanban": {
        "id": "crm_kanban",
        "app_mode": "kanban_crm",
        "default_palette": "indigo_glass",
        "badge": "📋 4-Stage Kanban & Deal Pipeline",
        "title": "Interactive Kanban Board, Funnel & Client Workspace",
        "cta": "Add Pipeline Deal",
        "sim_label": "Simulate Q4 Pipeline Pressure",
        "table_title": "CRM Deals & Accounts Table",
        "default_tabs": ["Kanban Pipeline", "Add Deal & Table", "Funnel Simulator", "Agent Architecture"],
    },
    "ai_assistant": {
        "id": "ai_assistant",
        "app_mode": "ai_copilot_studio",
        "default_palette": "cyan_slate",
        "badge": "🤖 AI Advisor & Playbook Studio",
        "title": "Multi-Turn Assistant Chat, Playbooks & Guardrails",
        "cta": "Log Prompt Session",
        "sim_label": "Simulate High-Concurrency Prompt Load",
        "table_title": "Saved Copilot Sessions",
        "default_tabs": ["Assistant Chat", "Prompt Logs & Form", "Load Simulator", "Agent Architecture"],
    },
    "tracker_planner": {
        "id": "tracker_planner",
        "app_mode": "booking_planner",
        "default_palette": "emerald_mint",
        "badge": "📅 Slot Scheduler & Live Queue Planner",
        "title": "Interactive Time-Slot Calendar & Operations Queue",
        "cta": "Create Booking / Entry",
        "sim_label": "Simulate Peak Booking Capacity",
        "table_title": "Bookings & Progress Ledger",
        "default_tabs": ["Schedule & Queue", "New Booking & Log", "Capacity Simulator", "Agent Architecture"],
    },
    "analytics_dashboard": {
        "id": "analytics_dashboard",
        "app_mode": "ops_command",
        "default_palette": "amber_gold",
        "badge": "📊 Real-Time Operations & Rule Engine",
        "title": "Factor Breakdown Radar, Rules & Analytics Command",
        "cta": "Evaluate New Record",
        "sim_label": "Run Policy Stress Test",
        "table_title": "Real-Time Domain Evaluations",
        "default_tabs": ["Operations Radar", "Evaluate & Ledger", "Policy Simulator", "Agent Architecture"],
    },
}


def detect_app_archetype(idea: str, explicit: str | None = None) -> dict[str, Any]:
    """Select the best matching interactive web application archetype for a project idea."""
    if explicit and explicit in ARCHETYPE_CATALOG:
        return ARCHETYPE_CATALOG[explicit]
    lower = idea.lower()
    if any(k in lower for k in ["ecommerce", "e-commerce", "shop", "store", "marketplace", "swap", "skillswap", "cart", "checkout", "retail", "food", "delivery", "fashion", "bookshop"]):
        return ARCHETYPE_CATALOG["ecommerce"]
    if any(k in lower for k in ["game", "quiz", "trivia", "arcade", "puzzle", "battle", "chess", "leaderboard", "play", "rpg", "tournament"]):
        return ARCHETYPE_CATALOG["game_arena"]
    if any(k in lower for k in ["crm", "kanban", "sales", "lead", "deal", "pipeline", "churn", "client", "agency", "recruit", "hiring", "hr", "support", "ticket"]):
        return ARCHETYPE_CATALOG["crm_kanban"]
    if any(k in lower for k in ["chatbot", "assistant", "tutor", "copilot", "rag", "knowledge", "study", "mentor", "coach", "advisor", "chat"]):
        return ARCHETYPE_CATALOG["ai_assistant"]
    if any(k in lower for k in ["tracker", "habit", "fitness", "workout", "budget", "expense", "planner", "booking", "calendar", "hotel", "clinic", "appointment", "queue"]):
        return ARCHETYPE_CATALOG["tracker_planner"]
    return ARCHETYPE_CATALOG["analytics_dashboard"]


def default_design_spec_for_idea(
    idea: str,
    archetype: dict[str, Any] | None = None,
    founder_decisions: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Construct an AgentDesignSpec dictionary when none is explicitly provided."""
    arch = archetype or detect_app_archetype(idea)
    decisions = founder_decisions or {}
    palette = decisions.get("theme_palette") or str(arch.get("default_palette", "indigo_glass"))
    if palette not in THEME_PALETTES:
        palette = str(arch.get("default_palette", "indigo_glass"))
    return {
        "app_mode": arch["app_mode"],
        "archetype_id": arch["id"],
        "theme_palette": palette,
        "nav_tabs": list(arch["default_tabs"]),
        "core_modules": [
            "Clean Architecture Domain Engine (SQLite 3 WAL)",
            str(arch["title"]),
            "Interactive REST + Scenario Stress Simulator",
        ],
        "db_tables": [
            {"name": "domain_records", "purpose": "Primary persisted domain entities, scores, status & factor JSON"},
        ],
        "api_contracts": [
            {"method": "GET", "path": "/api/meta", "summary": "Dynamic UI schema & domain field metadata"},
            {"method": "GET", "path": "/api/items", "summary": "List persisted SQLite records"},
            {"method": "POST", "path": "/api/items", "summary": "Score, validate & store new record"},
            {"method": "GET", "path": "/api/analytics", "summary": "Real-time KPI aggregations"},
            {"method": "POST", "path": "/api/simulate", "summary": "What-if stress simulation"},
            {"method": "GET", "path": "/design-spec", "summary": "Approved agent architecture & Founder choices"},
        ],
        "founder_decisions": decisions,
        "architecture_summary": f"Custom {arch['app_mode']} interface designed for `{idea[:90]}`.",
        "ux_wireframe_notes": f"Multi-tab layout with `{palette}` palette tailored to user workflow.",
    }


def _mode_workspace_html(app_mode: str, archetype: dict[str, Any]) -> str:
    """Return genuinely distinct primary tab workspace HTML for each of the 6 application modes."""
    if app_mode == "marketplace_swap":
        return """
        <div class="card" style="margin-bottom:14px;">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
            <div>
              <div style="font-weight:700;font-size:15px;">🛒 Interactive Exchange Catalog &amp; Smart Matchmaker</div>
              <div class="muted">Filter live SQLite offerings, trade credits, or checkout directly into the database</div>
            </div>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
              <span class="badge" id="walletPill">💳 Credits / Cart: 5 credits</span>
              <input id="catSearch" placeholder="Search listings..." oninput="renderPrimaryMode()" style="width:180px;margin:0;"/>
              <select id="catFilter" onchange="renderPrimaryMode()" style="width:140px;margin:0;">
                <option value="ALL">All Statuses</option>
                <option value="NOMINAL_ALLOW">Verified / Ready</option>
                <option value="WATCH_MEDIUM">In Review</option>
                <option value="ESCALATE_HIGH">High Priority</option>
              </select>
            </div>
          </div>
          <div id="catalogGrid" class="cards3" style="margin-top:14px;"></div>
        </div>
        <div class="grid2eq">
          <div class="card">
            <div style="font-weight:700;margin-bottom:8px;">⚡ Quick Action Bundles</div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button type="button" class="btnSm" onclick="marketAction('Starter Exchange Listing', 149, 1, 1)">+ Publish Starter ($149 / 1 cr)</button>
              <button type="button" class="btnSm sec" onclick="marketAction('Pro Skill / Bundle Offer', 4800, 3, 2)">+ Featured Swap (+2 cr)</button>
              <button type="button" class="btnSm sec" onclick="marketAction('High-Demand Bulk Request', 18500, 8, -1)">Order Express (-1 cr)</button>
            </div>
            <div id="matchBox" style="margin-top:12px;font-size:12.5px;color:var(--accent2);"></div>
          </div>
          <div class="card">
            <div style="font-weight:700;margin-bottom:8px;">🏆 Top Ranked Offerings (Live SQLite)</div>
            <div id="podiumMini"></div>
          </div>
        </div>"""

    if app_mode == "interactive_game":
        return """
        <div class="card" style="margin-bottom:14px;border-color:var(--accent);">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
            <div>
              <div style="font-weight:700;font-size:16px;">🎮 Interactive Multi-Round Challenge Arena</div>
              <div class="muted">Play tactical rounds to build streak multipliers, then commit your high score to SQLite</div>
            </div>
            <div style="display:flex;gap:8px;align-items:center;">
              <span class="badge" id="arenaScorePill">Score: 0 pts</span>
              <span class="badge" id="arenaComboPill">Combo: x1 • Round 0/5</span>
            </div>
          </div>
          <div class="grid2eq" style="margin-top:14px;">
            <div>
              <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px;">
                <button type="button" class="btnSm" onclick="arenaTurn('Safe Focus', 15, true)">🛡️ Safe Move (+15)</button>
                <button type="button" class="btnSm sec" onclick="arenaTurn('Balanced Blitz', Math.floor(15+Math.random()*25), true)">⚡ Tactical Blitz (+15..40)</button>
                <button type="button" class="btnSm sec" onclick="arenaTurn('Boss Gamble', Math.floor(Math.random()*65), Math.random()>0.3)">🎲 Boss Challenge (+0..65)</button>
              </div>
              <div style="display:flex;gap:8px;align-items:center;">
                <input id="playerTag" placeholder="Player / Squad Name" value="Commander-01" style="margin:0;flex:1;"/>
                <button type="button" class="btnSm okBtn" onclick="commitArenaRun()">🏆 Submit to Leaderboard</button>
              </div>
            </div>
            <div class="subBox" id="arenaFeed" style="max-height:140px;overflow:auto;">Ready in the arena! Pick a tactical move to start Round 1.</div>
          </div>
        </div>
        <div class="card">
          <div style="font-weight:700;margin-bottom:10px;">🏅 Global Leaderboard Podium (SQLite Persisted)</div>
          <div id="gamePodium" class="cards3"></div>
        </div>"""

    if app_mode == "kanban_crm":
        return """
        <div class="card" style="margin-bottom:14px;">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
            <div>
              <div style="font-weight:700;font-size:15px;">📋 4-Stage Interactive Kanban Pipeline</div>
              <div class="muted">Manage deals &amp; accounts across stages — click Advance to promote cards or add deals directly</div>
            </div>
            <div style="display:flex;gap:8px;">
              <input id="quickDealName" placeholder="Quick Deal / Client Name..." style="width:200px;margin:0;"/>
              <button type="button" class="btnSm" onclick="addQuickDeal()">+ Add Card</button>
            </div>
          </div>
          <div id="kanbanBoard" style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:14px;"></div>
        </div>
        <div class="card">
          <div style="font-weight:700;margin-bottom:8px;">📈 Pipeline Conversion Funnel</div>
          <div id="funnelBars"></div>
        </div>"""

    if app_mode == "booking_planner":
        return """
        <div class="grid2eq" style="margin-bottom:14px;">
          <div class="card">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
              <div style="font-weight:700;font-size:15px;">📅 Interactive Daily Time-Slot Schedule</div>
              <span class="badge" id="slotBookedCount">Slots Available</span>
            </div>
            <div class="muted" style="margin-bottom:10px;">Click any open time slot to reserve and persist immediately to SQLite</div>
            <div id="timeSlotsGrid" style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;"></div>
          </div>
          <div class="card">
            <div style="font-weight:700;font-size:15px;margin-bottom:8px;">⏱️ Live Operations Queue &amp; Capacity</div>
            <div style="display:flex;justify-content:space-between;margin-bottom:4px;font-size:12px;">
              <span>Daily Capacity Utilization</span><span id="goalPctText" style="font-weight:700;">0%</span>
            </div>
            <div style="height:10px;background:#0b1220;border-radius:999px;overflow:hidden;margin-bottom:12px;">
              <div id="goalBar" style="height:100%;width:0%;background:linear-gradient(90deg,var(--accent),var(--accent2));transition:.3s;"></div>
            </div>
            <div id="queueLanes"></div>
          </div>
        </div>"""

    if app_mode == "ai_copilot_studio":
        return """
        <div class="grid2eq" style="margin-bottom:14px;">
          <div class="card" style="display:flex;flex-direction:column;">
            <div style="font-weight:700;font-size:15px;margin-bottom:8px;">🤖 Interactive Domain AI Assistant Thread</div>
            <div id="assistantThread" class="subBox" style="height:260px;overflow:auto;margin-bottom:10px;"></div>
            <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px;">
              <button type="button" class="btnSm sec" onclick="runPlaybook('Diagnostic health scan & bottleneck report')">🩺 Diagnostic Scan</button>
              <button type="button" class="btnSm sec" onclick="runPlaybook('Recommend priority action plan & ROI forecast')">📈 Action Plan</button>
              <button type="button" class="btnSm sec" onclick="runPlaybook('Verify guardrail compliance & edge cases')">🛡️ Guardrail Audit</button>
            </div>
            <div style="display:flex;gap:8px;">
              <input id="chatPrompt" placeholder="Ask the domain assistant anything..." style="margin:0;flex:1;" onkeydown="if(event.key==='Enter')sendAssistantChat()"/>
              <button type="button" class="btnSm" onclick="sendAssistantChat()">Ask &amp; Persist</button>
            </div>
          </div>
          <div class="card">
            <div style="font-weight:700;font-size:15px;margin-bottom:8px;">📚 Guardrail Score &amp; Session Memory</div>
            <div id="assistantStats"></div>
          </div>
        </div>"""

    return """
    <div class="grid2eq" style="margin-bottom:14px;">
      <div class="card">
        <div style="font-weight:700;font-size:15px;margin-bottom:8px;">📡 Factor Contribution Radar (Live SQLite)</div>
        <div class="muted" style="margin-bottom:10px;">Weighted metric contribution across latest evaluated domain records</div>
        <div id="radarBars"></div>
      </div>
      <div class="card">
        <div style="font-weight:700;font-size:15px;margin-bottom:8px;">🚦 Automated Rule Engine Interventions</div>
        <div id="interventionFeed"></div>
      </div>
    </div>"""


def build_archetype_html_template(
    archetype: dict[str, Any],
    design_spec: dict[str, Any] | None = None,
) -> str:
    """Return a rich, multi-tab interactive web app shaped by the agents' design_spec and Founder choices."""
    spec = design_spec or default_design_spec_for_idea("", archetype=archetype)
    app_mode = str(spec.get("app_mode") or archetype.get("app_mode", "ops_command"))
    palette_id = str(spec.get("theme_palette") or archetype.get("default_palette", "indigo_glass"))
    pal = THEME_PALETTES.get(palette_id, THEME_PALETTES["indigo_glass"])
    tabs = spec.get("nav_tabs") or archetype.get("default_tabs") or ["Workspace", "Create & Ledger", "Simulator", "Architecture"]
    if len(tabs) < 4:
        tabs = ["Workspace", "Create & Ledger", "Simulator", "Architecture"]

    mode_html = _mode_workspace_html(app_mode, archetype)
    spec_json_safe = json.dumps(spec).replace("</", "<\\/")

    raw = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>__PROJECT_NAME__ — __ARCHETYPE_TITLE__</title>
<style>
  :root { --bg:__PAL_BG__; --panel:__PAL_PANEL__; --card:__PAL_CARD__; --border:__PAL_BORDER__; --text:__PAL_TEXT__; --muted:__PAL_MUTED__; --accent:__PAL_ACCENT__; --accent2:__PAL_ACCENT2__; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:Inter,system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--text); padding:16px 20px; }
  .hdr { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; border-bottom:1px solid var(--border); padding-bottom:12px; margin-bottom:12px; }
  .badge { background:rgba(99,102,241,0.16); color:var(--text); border:1px solid var(--accent); padding:4px 10px; border-radius:999px; font-size:11.5px; font-weight:600; }
  .tabs { display:flex; gap:8px; flex-wrap:wrap; margin-bottom:14px; border-bottom:1px solid var(--border); padding-bottom:10px; }
  .tabBtn { width:auto; margin:0; background:var(--panel); color:var(--text); border:1px solid var(--border); padding:8px 14px; border-radius:8px; cursor:pointer; font-size:12.5px; font-weight:600; }
  .tabBtn.active { background:var(--accent); border-color:var(--accent); color:#fff; }
  .tabPane { display:none; } .tabPane.active { display:block; }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:10px; margin-bottom:14px; }
  .card { background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:14px; }
  .subBox { background:var(--bg); border:1px solid var(--border); border-radius:10px; padding:10px; font-size:12px; }
  .kpi-val { font-size:22px; font-weight:700; margin-top:4px; }
  .kpi-lbl { font-size:11px; color:var(--muted); text-transform:uppercase; letter-spacing:.04em; }
  .grid { display:grid; grid-template-columns:340px 1fr; gap:14px; }
  .grid2eq { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
  .cards3 { display:grid; grid-template-columns:repeat(auto-fill,minmax(230px,1fr)); gap:10px; }
  .muted { color:var(--muted); font-size:12px; }
  @media (max-width:860px) { .grid, .grid2eq, #kanbanBoard, #timeSlotsGrid { grid-template-columns:1fr !important; } }
  label { display:block; font-size:12px; color:var(--muted); margin-top:10px; margin-bottom:4px; }
  input, select { width:100%; background:var(--bg); border:1px solid var(--border); color:var(--text); padding:8px 10px; border-radius:8px; font-size:13px; }
  button { margin-top:10px; width:100%; background:var(--accent); color:#fff; border:none; padding:9px 12px; border-radius:8px; font-weight:600; cursor:pointer; }
  .btnSm { width:auto; margin:0; padding:7px 11px; font-size:12px; }
  button.sec, .btnSm.sec { background:var(--card); border:1px solid var(--border); color:var(--text); }
  .okBtn { background:#10b981; color:#fff; }
  table { width:100%; border-collapse:collapse; font-size:12.5px; }
  th, td { text-align:left; padding:8px; border-bottom:1px solid var(--border); }
  th { color:var(--muted); font-size:11px; text-transform:uppercase; }
  .pill { padding:3px 8px; border-radius:999px; font-size:11px; font-weight:600; display:inline-block; }
  .ESCALATE_HIGH { background:rgba(239,68,68,.18); color:#fca5a5; }
  .WATCH_MEDIUM { background:rgba(245,158,11,.18); color:#fcd34d; }
  .NOMINAL_ALLOW { background:rgba(16,185,129,.18); color:#6ee7b7; }
</style>
</head>
<body>
  <div class="hdr">
    <div>
      <div style="font-size:20px;font-weight:700;">__PROJECT_NAME__</div>
      <div class="muted">__TAGLINE__</div>
    </div>
    <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
      <span class="badge">__ARCHETYPE_BADGE__</span>
      <span class="badge">Palette: __PALETTE_ID__</span>
    </div>
  </div>

  <div class="tabs">
    <button type="button" class="tabBtn active" onclick="switchTab(0,this)">1. __TAB0__</button>
    <button type="button" class="tabBtn" onclick="switchTab(1,this)">2. __TAB1__</button>
    <button type="button" class="tabBtn" onclick="switchTab(2,this)">3. __TAB2__</button>
    <button type="button" class="tabBtn" onclick="switchTab(3,this)">4. __TAB3__</button>
  </div>

  <div class="kpis" id="kpis"></div>

  <section id="pane0" class="tabPane active">
    __MODE_HTML__
  </section>

  <section id="pane1" class="tabPane">
    <div class="grid">
      <div class="card">
        <div style="font-weight:700;margin-bottom:6px;">__ARCHETYPE_CTA__</div>
        <form id="createForm"></form>
      </div>
      <div class="card" style="overflow-x:auto;">
        <div style="font-weight:700;margin-bottom:10px;">__ARCHETYPE_TABLE__</div>
        <table>
          <thead><tr id="tblHead"></tr></thead>
          <tbody id="tblBody"></tbody>
        </table>
      </div>
    </div>
  </section>

  <section id="pane2" class="tabPane">
    <div class="grid2eq">
      <div class="card">
        <div style="font-weight:700;margin-bottom:6px;">__ARCHETYPE_SIM__</div>
        <label>Intensity Multiplier (<span id="multLbl">1.45</span>x)</label>
        <input id="simMult" type="range" min="0.8" max="2.5" step="0.05" value="1.45" oninput="document.getElementById('multLbl').textContent=this.value"/>
        <label>Decision Threshold</label>
        <input id="simThresh" type="number" step="0.5" value="__THRESHOLD__"/>
        <button type="button" onclick="runSim(parseFloat(document.getElementById('simMult').value), parseFloat(document.getElementById('simThresh').value))">Execute What-If Simulation</button>
      </div>
      <div class="card">
        <div style="font-weight:700;margin-bottom:6px;">Live Simulation Output</div>
        <pre id="simOut" class="subBox" style="white-space:pre-wrap;min-height:140px;">Click "Execute What-If Simulation" to stress-test persisted SQLite records.</pre>
      </div>
    </div>
  </section>

  <section id="pane3" class="tabPane">
    <div class="card" id="archSpecBox"></div>
  </section>

<script id="design-spec-json" type="application/json">__DESIGN_SPEC_JSON__</script>
<script>
const APP_MODE = __APP_MODE_JSON__;
let DESIGN_SPEC = JSON.parse(document.getElementById("design-spec-json").textContent || "{}");
let META = null, ITEMS = [], KPIS = null;
let walletCredits = 5, arenaPoints = 0, arenaCombo = 1, arenaRound = 0;
let bookedSlots = {}, stageOverrides = {};

const esc = (s) => String(s ?? "").replace(/[&<>"]/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;" }[c]));

function switchTab(idx, btn) {
  document.querySelectorAll(".tabBtn").forEach(b => b.classList.remove("active"));
  if (btn) btn.classList.add("active");
  document.querySelectorAll(".tabPane").forEach((p, i) => p.classList.toggle("active", i === idx));
}

async function apiCall(path, method = "GET", payload = null) {
  if (window.__FACTORY_PROXY_URL) {
    const r = await fetch(window.__FACTORY_PROXY_URL, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ method, path, payload })
    });
    const wrapped = await r.json();
    return wrapped.response;
  }
  const opts = { method, headers: { "Content-Type": "application/json" } };
  if (payload !== null) opts.body = JSON.stringify(payload);
  const res = await fetch(path, opts);
  return await res.json();
}

async function boot() {
  META = await apiCall("/api/meta");
  try {
    const remoteSpec = await apiCall("/design-spec");
    if (remoteSpec && remoteSpec.app_mode) DESIGN_SPEC = remoteSpec;
  } catch (e) {}
  const form = document.getElementById("createForm");
  form.innerHTML = META.fields.map(f => {
    const step = f.field_type === "float" ? "step='any'" : "";
    const typ = f.field_type === "str" ? "text" : "number";
    return `<label>${esc(f.name)} (${esc(f.unit || f.field_type)})</label><input name="${esc(f.name)}" type="${typ}" ${step} value="${esc(f.example)}" required/>`;
  }).join("") + `<label>label</label><input name="label" value="Custom entry"/><button type="submit">__ARCHETYPE_CTA__</button>`;
  form.onsubmit = async (e) => {
    e.preventDefault();
    const fd = new FormData(form);
    const body = { label: fd.get("label") };
    for (const f of META.fields) {
      const v = fd.get(f.name);
      body[f.name] = f.field_type === "int" ? parseInt(v, 10) : (f.field_type === "float" ? parseFloat(v) : String(v));
    }
    await apiCall("/api/items", "POST", body);
    await refresh();
  };
  renderArchTab();
  await refresh();
}

async function refresh() {
  const [items, kpis] = await Promise.all([apiCall("/api/items"), apiCall("/api/analytics")]);
  ITEMS = items || [];
  KPIS = kpis || {};
  document.getElementById("kpis").innerHTML = `
    <div class="card"><div class="kpi-lbl">Total Records</div><div class="kpi-val">${KPIS.total_records}</div></div>
    <div class="card"><div class="kpi-lbl">Priority / Flagged</div><div class="kpi-val" style="color:#f87171">${KPIS.escalated_count} (${KPIS.escalation_rate_pct}%)</div></div>
    <div class="card"><div class="kpi-lbl">Average Score</div><div class="kpi-val">${KPIS["avg_" + META.primary_metric]}</div></div>
    <div class="card"><div class="kpi-lbl">Threshold</div><div class="kpi-val">${KPIS.threshold}</div></div>
  `;
  const idField = META.fields[0].name;
  document.getElementById("tblHead").innerHTML = `<th>${esc(idField)}</th><th>${esc(META.primary_metric)}</th><th>Status</th><th>Detail</th>`;
  document.getElementById("tblBody").innerHTML = ITEMS.map(r => `
    <tr>
      <td><code>${esc(r[idField])}</code></td>
      <td><b>${r[META.primary_metric]}</b></td>
      <td><span class="pill ${r.status}">${esc(r.status)}</span></td>
      <td class="muted">${esc(r.label)}</td>
    </tr>
  `).join("");
  renderPrimaryMode();
}

function renderPrimaryMode() {
  if (!META) return;
  const idField = META.fields[0].name;
  const mKey = META.primary_metric;
  const sorted = [...ITEMS].sort((a, b) => (b[mKey] || 0) - (a[mKey] || 0));

  if (APP_MODE === "marketplace_swap") {
    const q = (document.getElementById("catSearch")?.value || "").toLowerCase();
    const st = document.getElementById("catFilter")?.value || "ALL";
    const shown = ITEMS.filter(x => (st === "ALL" || x.status === st) && (!q || String(x.label + " " + x[idField]).toLowerCase().includes(q)));
    const grid = document.getElementById("catalogGrid");
    if (grid) {
      grid.innerHTML = shown.map((x, idx) => `
        <div class="subBox">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <b>${esc(x[idField])}</b>
            <span class="pill ${x.status}">${esc(x.status)}</span>
          </div>
          <div style="margin:6px 0;font-weight:600;">${esc(x.label)}</div>
          <div class="muted">${esc(mKey)}: <b>${x[mKey]}</b> · Slot #${idx + 1}</div>
          <button type="button" class="btnSm" style="margin-top:8px;" onclick="marketAction('Swap / Book: ${esc(x[idField])}', 2400, 2, 1)">🔄 Trade / Book (+1 cr)</button>
        </div>
      `).join("") || '<div class="muted">No matching offerings.</div>';
    }
    const wp = document.getElementById("walletPill");
    if (wp) wp.textContent = "💳 Credits / Cart: " + walletCredits + " credits";
    const mb = document.getElementById("matchBox");
    if (mb && sorted.length >= 2) mb.textContent = `Recommended Match: Pair "${sorted[0].label}" (${sorted[0][idField]}) with "${sorted[sorted.length-1].label}".`;
    const pod = document.getElementById("podiumMini");
    if (pod) pod.innerHTML = sorted.slice(0, 3).map((x, i) => `<div style="padding:5px 0;border-bottom:1px solid var(--border);">${["🥇","🥈","🥉"][i]} <b>${esc(x[idField])}</b> — ${esc(x.label)} (${x[mKey]})</div>`).join("");
  }

  else if (APP_MODE === "interactive_game") {
    const pod = document.getElementById("gamePodium");
    if (pod) pod.innerHTML = sorted.slice(0, 6).map((x, i) => `
      <div class="subBox">
        <div style="font-size:18px;">${["🥇 #1","🥈 #2","🥉 #3","#4","#5","#6"][i] || ("#" + (i+1))}</div>
        <b>${esc(x[idField])}</b>
        <div class="muted">${esc(x.label)}</div>
        <div style="font-size:18px;font-weight:700;margin-top:4px;color:var(--accent2);">${x[mKey]} score</div>
      </div>`).join("");
  }

  else if (APP_MODE === "kanban_crm") {
    const stages = [
      ["1. New / Intake", "NEW", "#7dd3fc"],
      ["2. Qualified", "QUALIFIED", "#fcd34d"],
      ["3. Review / Proposal", "REVIEW", "#c084fc"],
      ["4. Won / Resolved", "WON", "#34d399"]
    ];
    const groups = { NEW: [], QUALIFIED: [], REVIEW: [], WON: [] };
    ITEMS.forEach(it => {
      const ov = stageOverrides[it[idField]];
      const st = ov || (it.status === "ESCALATE_HIGH" ? "NEW" : it.status === "WATCH_MEDIUM" ? "QUALIFIED" : "WON");
      groups[st].push(it);
    });
    const kb = document.getElementById("kanbanBoard");
    if (kb) kb.innerHTML = stages.map(([lbl, key, col], sIdx) => `
      <div class="subBox">
        <div style="font-weight:700;color:${col};margin-bottom:8px;">${lbl} (${groups[key].length})</div>
        ${groups[key].map(x => `
          <div class="card" style="padding:8px;margin-bottom:8px;">
            <div style="font-weight:600;font-size:12px;">${esc(x[idField])}</div>
            <div class="muted">${esc(x.label)} · ${x[mKey]}</div>
            ${sIdx < 3 ? `<button type="button" class="btnSm sec" style="margin-top:6px;padding:4px 8px;" onclick="advanceDeal('${esc(x[idField])}', '${stages[sIdx+1][1]}')">Advance →</button>` : ""}
          </div>`).join("")}
      </div>`).join("");
    const fb = document.getElementById("funnelBars");
    if (fb) fb.innerHTML = stages.map(([lbl, key, col]) => {
      const pct = Math.round((groups[key].length / Math.max(1, ITEMS.length)) * 100);
      return `<div style="margin-bottom:6px;font-size:12px;"><div style="display:flex;justify-content:space-between;"><span>${lbl}</span><span>${groups[key].length} (${pct}%)</span></div><div style="height:8px;background:var(--bg);border-radius:99px;"><div style="height:100%;width:${pct}%;background:${col};border-radius:99px;"></div></div></div>`;
    }).join("");
  }

  else if (APP_MODE === "booking_planner") {
    const slots = ["09:00 AM", "10:00 AM", "11:00 AM", "01:00 PM", "02:00 PM", "03:30 PM"];
    const sg = document.getElementById("timeSlotsGrid");
    if (sg) {
      sg.innerHTML = slots.map(sl => {
        const owner = bookedSlots[sl];
        return `<div class="subBox">
          <b>${sl}</b>
          <div class="muted" style="margin:4px 0;">${owner ? "Booked: " + esc(owner) : "Open Slot"}</div>
          <button type="button" class="btnSm ${owner ? "sec" : ""}" onclick="bookTimeSlot('${sl}')">${owner ? "Re-book" : "Reserve Slot"}</button>
        </div>`;
      }).join("");
      document.getElementById("slotBookedCount").textContent = Object.keys(bookedSlots).length + "/" + slots.length + " Booked";
    }
    const gBar = document.getElementById("goalBar");
    if (gBar) {
      const pct = Math.min(100, Math.round(100 - (KPIS.escalation_rate_pct * 0.5)));
      gBar.style.width = pct + "%";
      document.getElementById("goalPctText").textContent = pct + "% Optimal";
    }
    const ql = document.getElementById("queueLanes");
    if (ql) ql.innerHTML = ITEMS.slice(0, 5).map(x => `<div style="display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid var(--border);font-size:12px;"><span><b>${esc(x[idField])}</b> — ${esc(x.label)}</span><span class="pill ${x.status}">${esc(x.status)}</span></div>`).join("");
  }

  else if (APP_MODE === "ai_copilot_studio") {
    const th = document.getElementById("assistantThread");
    if (th) {
      th.innerHTML = ITEMS.slice(0, 6).reverse().map(x => `
        <div style="margin-bottom:8px;">
          <div style="font-weight:600;color:var(--accent2);">👤 Prompt: ${esc(x.label)}</div>
          <div class="muted">🤖 Guardrail Score: <b>${x[mKey]}</b> (${esc(x.status)}) — ${esc(x.recommendation)}</div>
        </div>`).join("");
      th.scrollTop = 1e9;
    }
    const st = document.getElementById("assistantStats");
    if (st) st.innerHTML = sorted.slice(0, 4).map(x => `<div class="subBox" style="margin-bottom:6px;"><b>${esc(x[idField])}</b>: ${esc(x.label)} <span class="pill ${x.status}">${x[mKey]}</span></div>`).join("");
  }

  else {
    const rb = document.getElementById("radarBars");
    if (rb && ITEMS.length) {
      const parts = ITEMS[0].factor_breakdown || {};
      rb.innerHTML = Object.entries(parts).map(([k, v]) => `
        <div style="margin-bottom:8px;font-size:12px;">
          <div style="display:flex;justify-content:space-between;"><span>${esc(k)}</span><b>${v}</b></div>
          <div style="height:8px;background:var(--bg);border-radius:99px;"><div style="height:100%;width:${Math.min(100, Math.round(v*4))}%;background:var(--accent);border-radius:99px;"></div></div>
        </div>`).join("");
    }
    const inf = document.getElementById("interventionFeed");
    if (inf) inf.innerHTML = ITEMS.slice(0, 5).map(x => `<div class="subBox" style="margin-bottom:6px;"><span class="pill ${x.status}">${esc(x.status)}</span> <b>${esc(x[idField])}</b> — ${esc(x.recommendation)}</div>`).join("");
  }
}

function renderArchTab() {
  const box = document.getElementById("archSpecBox");
  if (!box) return;
  const dec = DESIGN_SPEC.founder_decisions || {};
  const decHtml = Object.keys(dec).length
    ? Object.entries(dec).map(([k, v]) => `<li><b>${esc(k)}:</b> ${esc(v)}</li>`).join("")
    : "<li>Standard agent-recommended Clean Architecture applied.</li>";
  const tblHtml = (DESIGN_SPEC.db_tables || []).map(t => `<li><code>${esc(t.name)}</code> — ${esc(t.purpose)}</li>`).join("");
  const apiHtml = (DESIGN_SPEC.api_contracts || []).map(c => `<li><code>${esc(c.method)} ${esc(c.path)}</code> — ${esc(c.summary)}</li>`).join("");
  box.innerHTML = `
    <h3 style="margin-top:0;">🏛️ Agent Architecture &amp; Founder Decisions</h3>
    <p class="muted">${esc(DESIGN_SPEC.architecture_summary || "")}</p>
    <div class="grid2eq">
      <div class="subBox"><b>Approved Founder Choices</b><ul>${decHtml}</ul></div>
      <div class="subBox"><b>Core Modules &amp; UX Notes</b><p>${esc(DESIGN_SPEC.ux_wireframe_notes || "")}</p><ul>${(DESIGN_SPEC.core_modules||[]).map(m=>`<li>${esc(m)}</li>`).join("")}</ul></div>
      <div class="subBox"><b>SQLite Tables</b><ul>${tblHtml}</ul></div>
      <div class="subBox"><b>REST API Endpoints</b><ul>${apiHtml}</ul></div>
    </div>`;
}

async function quickSubmit(lbl, val, mult) {
  if (!META) return;
  const body = { label: lbl };
  META.fields.forEach((f, idx) => {
    if (idx === 0) body[f.name] = "REC-" + Math.floor(1000 + Math.random()*9000);
    else if (idx === 1) body[f.name] = f.field_type === "int" ? Math.round(val) : val;
    else if (idx === 2) body[f.name] = f.field_type === "int" ? mult : mult * 1.0;
    else body[f.name] = f.example;
  });
  await apiCall("/api/items", "POST", body);
  await refresh();
}
async function marketAction(lbl, val, mult, creditDelta) {
  walletCredits = Math.max(0, walletCredits + creditDelta);
  await quickSubmit(lbl, val, mult);
}
function advanceDeal(idVal, nextStage) {
  stageOverrides[idVal] = nextStage;
  renderPrimaryMode();
}
async function bookTimeSlot(slot) {
  bookedSlots[slot] = "Confirmed (" + new Date().toLocaleTimeString() + ")";
  await quickSubmit("Reserved Slot " + slot, 320, 2);
}
function arenaTurn(move, pts, hit) {
  arenaRound += 1;
  arenaCombo = hit ? Math.min(4, arenaCombo + 1) : 1;
  const gained = pts * arenaCombo;
  arenaPoints += gained;
  document.getElementById("arenaScorePill").textContent = "Score: " + arenaPoints + " pts";
  document.getElementById("arenaComboPill").textContent = "Combo: x" + arenaCombo + " • Round " + arenaRound + "/5";
  const feed = document.getElementById("arenaFeed");
  feed.innerHTML += `<div>Round ${arenaRound}: <b>${esc(move)}</b> → +${gained} pts (combo x${arenaCombo})</div>`;
  feed.scrollTop = 1e9;
}
async function commitArenaRun() {
  const name = document.getElementById("playerTag")?.value || "Commander";
  await quickSubmit(name + " (" + arenaPoints + " pts)", Math.max(50, arenaPoints * 200), Math.max(1, Math.round(arenaPoints / 12)));
  arenaPoints = 0; arenaCombo = 1; arenaRound = 0;
  document.getElementById("arenaScorePill").textContent = "Score: 0 pts";
  document.getElementById("arenaComboPill").textContent = "Combo: x1 • Round 0/5";
}
async function runPlaybook(promptText) {
  document.getElementById("chatPrompt").value = promptText;
  await sendAssistantChat();
}
async function sendAssistantChat() {
  const inp = document.getElementById("chatPrompt");
  const txt = (inp ? inp.value.trim() : "") || "Routine AI diagnostic check";
  await quickSubmit(txt.slice(0, 64), txt.length * 160, Math.max(1, txt.split(" ").length));
  if (inp) inp.value = "";
}
async function runSim(mult, thresh) {
  const res = await apiCall("/api/simulate", "POST", { intensity_multiplier: mult, threshold: thresh });
  document.getElementById("simOut").textContent = JSON.stringify(res, null, 2);
}
boot();
</script>
</body>
</html>'''
    return (
        raw
        .replace("__PAL_BG__", pal["bg"])
        .replace("__PAL_PANEL__", pal["panel"])
        .replace("__PAL_CARD__", pal["card"])
        .replace("__PAL_BORDER__", pal["border"])
        .replace("__PAL_TEXT__", pal["text"])
        .replace("__PAL_MUTED__", pal["muted"])
        .replace("__PAL_ACCENT__", pal["accent"])
        .replace("__PAL_ACCENT2__", pal["accent2"])
        .replace("__PALETTE_ID__", palette_id)
        .replace("__TAB0__", str(tabs[0]))
        .replace("__TAB1__", str(tabs[1]))
        .replace("__TAB2__", str(tabs[2]))
        .replace("__TAB3__", str(tabs[3]))
        .replace("__ARCHETYPE_BADGE__", str(archetype["badge"]))
        .replace("__ARCHETYPE_TITLE__", str(archetype["title"]))
        .replace("__ARCHETYPE_CTA__", str(archetype["cta"]))
        .replace("__ARCHETYPE_SIM__", str(archetype["sim_label"]))
        .replace("__ARCHETYPE_TABLE__", str(archetype["table_title"]))
        .replace("__MODE_HTML__", mode_html)
        .replace("__DESIGN_SPEC_JSON__", spec_json_safe)
        .replace("__APP_MODE_JSON__", json.dumps(app_mode))
    )
