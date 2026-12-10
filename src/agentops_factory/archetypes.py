"""Agent-decided custom multi-view full-stack web application builder (6 structural shells, custom domain KPIs, live research)."""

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

MODE_PROFILES: dict[str, dict[str, Any]] = {
    "marketplace_swap": {
        "layout_shell": "shell-marketplace",
        "custom_kpis": [
            {"label": "Catalog Listings", "kind": "total"},
            {"label": "High-Demand Featured", "kind": "escalated"},
            {"label": "Avg Demand Index", "kind": "avg"},
            {"label": "Top Listing Score", "kind": "max"},
        ],
        "status_labels": {
            "ESCALATE_HIGH": "🔥 Featured / High Demand",
            "WATCH_MEDIUM": "⚡ Active Listing",
            "NOMINAL_ALLOW": "✅ Verified Offer",
        },
    },
    "kanban_crm": {
        "layout_shell": "shell-kanban",
        "custom_kpis": [
            {"label": "Active Pipeline Deals", "kind": "total"},
            {"label": "Closing Priority", "kind": "escalated"},
            {"label": "Avg Deal Momentum", "kind": "avg"},
            {"label": "Peak Opportunity Score", "kind": "max"},
        ],
        "status_labels": {
            "ESCALATE_HIGH": "🔥 Hot / Closing Soon",
            "WATCH_MEDIUM": "👀 Negotiation Stage",
            "NOMINAL_ALLOW": "✅ Qualified Account",
        },
    },
    "booking_planner": {
        "layout_shell": "shell-scheduler",
        "custom_kpis": [
            {"label": "Scheduled Bookings", "kind": "total"},
            {"label": "Priority Appointments", "kind": "escalated"},
            {"label": "Avg Slot Utilization", "kind": "avg"},
            {"label": "Peak Demand Load", "kind": "max"},
        ],
        "status_labels": {
            "ESCALATE_HIGH": "🔴 Peak / Priority Slot",
            "WATCH_MEDIUM": "🟡 Checked-In Queue",
            "NOMINAL_ALLOW": "🟢 Open / Confirmed",
        },
    },
    "interactive_game": {
        "layout_shell": "shell-arcade",
        "custom_kpis": [
            {"label": "Recorded Matches", "kind": "total"},
            {"label": "Champion Tier Runs", "kind": "escalated"},
            {"label": "Avg Mastery Rating", "kind": "avg"},
            {"label": "All-Time High Score", "kind": "max"},
        ],
        "status_labels": {
            "ESCALATE_HIGH": "🏆 Champion Rank",
            "WATCH_MEDIUM": "⚔️ Contender Tier",
            "NOMINAL_ALLOW": "🎯 Match Cleared",
        },
    },
    "ai_copilot_studio": {
        "layout_shell": "shell-copilot",
        "custom_kpis": [
            {"label": "Logged Sessions", "kind": "total"},
            {"label": "Policy / Guardrail Reviews", "kind": "escalated"},
            {"label": "Avg Faithfulness", "kind": "avg"},
            {"label": "Peak Guardrail Index", "kind": "max"},
        ],
        "status_labels": {
            "ESCALATE_HIGH": "🛡️ Policy Reviewed",
            "WATCH_MEDIUM": "🔎 Needs Citation",
            "NOMINAL_ALLOW": "✨ Approved Answer",
        },
    },
    "ops_command": {
        "layout_shell": "shell-ops",
        "custom_kpis": [
            {"label": "Tracked Streams", "kind": "total"},
            {"label": "Active Interventions", "kind": "escalated"},
            {"label": "Avg Health Index", "kind": "avg"},
            {"label": "Peak Signal Intensity", "kind": "max"},
        ],
        "status_labels": {
            "ESCALATE_HIGH": "🚨 Escalate Action",
            "WATCH_MEDIUM": "⚠️ Watch Telemetry",
            "NOMINAL_ALLOW": "✅ Nominal SLA",
        },
    },
}


def get_mode_profile(app_mode: str) -> dict[str, Any]:
    """Return structural layout shell, 4 custom domain KPIs, and domain status labels."""
    return MODE_PROFILES.get(app_mode, MODE_PROFILES["ops_command"])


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
        "default_tabs": ["Catalog & Matchmaker", "Publish & Ledger", "Stress Simulator", "Web Research & Arch"],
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
        "default_tabs": ["Play Arena", "Global Leaderboard", "Tournament Sim", "Web Research & Arch"],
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
        "default_tabs": ["Kanban Pipeline", "Add Deal & Table", "Funnel Simulator", "Web Research & Arch"],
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
        "default_tabs": ["Assistant Chat", "Prompt Logs & Form", "Load Simulator", "Web Research & Arch"],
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
        "default_tabs": ["Schedule & Queue", "New Booking & Log", "Capacity Simulator", "Web Research & Arch"],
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
        "default_tabs": ["Operations Radar", "Evaluate & Ledger", "Policy Simulator", "Web Research & Arch"],
    },
}


def detect_app_archetype(idea: str, explicit: str | None = None) -> dict[str, Any]:
    """Select the best matching interactive web application archetype for a project idea."""
    if explicit and explicit in ARCHETYPE_CATALOG:
        return ARCHETYPE_CATALOG[explicit]
    lower = idea.lower()
    if any(k in lower for k in ["chatbot", "assistant", "copilot", "rag", "tutor", "mentor", "advisor", "ai bot"]):
        return ARCHETYPE_CATALOG["ai_assistant"]
    if any(k in lower for k in ["ecommerce", "e-commerce", "marketplace", "swap", "skillswap", "shop", "store", "cart", "checkout", "retail", "food", "delivery", "fashion", "bookshop"]):
        return ARCHETYPE_CATALOG["ecommerce"]
    if any(k in lower for k in ["game", "quiz", "trivia", "arcade", "puzzle", "battle", "chess", "leaderboard", "play", "rpg", "tournament"]):
        return ARCHETYPE_CATALOG["game_arena"]
    if any(k in lower for k in ["crm", "kanban", "sales", "lead", "deal", "pipeline", "churn", "client", "agency", "recruit", "hiring", "hr", "support", "ticket"]):
        return ARCHETYPE_CATALOG["crm_kanban"]
    if any(k in lower for k in ["study", "coach", "chat", "knowledge"]):
        return ARCHETYPE_CATALOG["ai_assistant"]
    if any(k in lower for k in ["tracker", "habit", "fitness", "workout", "budget", "expense", "planner", "booking", "calendar", "hotel", "clinic", "appointment", "queue"]):
        return ARCHETYPE_CATALOG["tracker_planner"]
    return ARCHETYPE_CATALOG["analytics_dashboard"]


def default_design_spec_for_idea(
    idea: str,
    archetype: dict[str, Any] | None = None,
    founder_decisions: dict[str, str] | None = None,
    research: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Construct an AgentDesignSpec dict grounded in live research and Founder decisions."""
    arch = archetype or detect_app_archetype(idea)
    app_mode = str(arch["app_mode"])
    profile = get_mode_profile(app_mode)
    decisions = founder_decisions or {}
    palette = decisions.get("theme_palette") or str(arch.get("default_palette", "indigo_glass"))
    if palette not in THEME_PALETTES:
        palette = str(arch.get("default_palette", "indigo_glass"))
    res = research or {}
    return {
        "app_mode": app_mode,
        "archetype_id": arch["id"],
        "layout_shell": res.get("layout_shell") or profile["layout_shell"],
        "theme_palette": palette,
        "custom_kpis": res.get("custom_kpis") or profile["custom_kpis"],
        "status_labels": res.get("status_labels") or profile["status_labels"],
        "live_sources": res.get("live_sources") or [],
        "research_summary": res.get("summary") or f"Tailored {app_mode} design for `{idea[:90]}`.",
        "nav_tabs": list(arch["default_tabs"]),
        "core_modules": [
            "Clean Architecture Domain Engine (SQLite 3 WAL)",
            "Embedded Multi-LLM + Wikipedia Web-RAG AppBrain (/api/chat)",
            str(arch["title"]),
        ],
        "db_tables": [
            {"name": "domain_records", "purpose": "Primary persisted domain entities, scores, status & factor JSON"},
            {"name": "chat_messages", "purpose": "Multi-turn AI conversation history, brain attribution & web sources"},
        ],
        "api_contracts": [
            {"method": "POST", "path": "/api/chat", "summary": "Embedded AI + Live Web-RAG Brain multi-turn chat"},
            {"method": "GET", "path": "/api/chat/history", "summary": "Persisted conversation turns per session"},
            {"method": "GET", "path": "/api/meta", "summary": "Dynamic UI schema & domain field metadata"},
            {"method": "GET", "path": "/api/items", "summary": "List persisted SQLite records"},
            {"method": "POST", "path": "/api/items", "summary": "Score, validate & store new record"},
            {"method": "GET", "path": "/api/analytics", "summary": "Real-time KPI aggregations"},
            {"method": "POST", "path": "/api/simulate", "summary": "What-if stress simulation"},
            {"method": "GET", "path": "/design-spec", "summary": "Approved agent architecture, live web research & Founder choices"},
        ],
        "founder_decisions": decisions,
        "architecture_summary": f"Custom `{profile['layout_shell']}` (`{app_mode}`) interface grounded in live web research for `{idea[:90]}`.",
        "ux_wireframe_notes": f"Structural shell `{profile['layout_shell']}` with `{palette}` palette and embedded AI Brain.",
    }


def _mode_workspace_html(app_mode: str) -> str:
    """Return genuinely distinct primary tab workspace HTML for each of the 6 application modes."""
    if app_mode == "marketplace_swap":
        return """
        <div class="heroBanner shellHero-mkt">
          <div>
            <div style="font-weight:700;font-size:16px;">🛒 Interactive Exchange Catalog &amp; Smart Matchmaker</div>
            <div class="muted">Filter live SQLite offerings, trade credits, or checkout directly into the database</div>
          </div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
            <span class="badge" id="walletPill">💳 Credits / Cart: 5 credits</span>
            <input id="catSearch" placeholder="Search listings..." oninput="renderPrimaryMode()" style="width:170px;margin:0;"/>
            <select id="catFilter" onchange="renderPrimaryMode()" style="width:150px;margin:0;">
              <option value="ALL">All Offerings</option>
              <option value="ESCALATE_HIGH">Featured / Hot</option>
              <option value="WATCH_MEDIUM">Active Listings</option>
              <option value="NOMINAL_ALLOW">Verified Offers</option>
            </select>
          </div>
        </div>
        <div class="card" style="margin-bottom:14px;">
          <div id="catalogGrid" class="cards3"></div>
        </div>
        <div class="grid2eq">
          <div class="card">
            <div style="font-weight:700;margin-bottom:8px;">⚡ Quick Exchange Actions</div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button type="button" class="btnSm" onclick="marketAction('Starter Exchange Offer', 950, 2, 1)">+ Publish Starter (+1 cr)</button>
              <button type="button" class="btnSm sec" onclick="marketAction('Featured Swap Session', 13500, 16, 2)">+ Featured Listing (+2 cr)</button>
              <button type="button" class="btnSm sec" onclick="marketAction('Instant Bundle Checkout', 6400, 9, -1)">Reserve Swap (-1 cr)</button>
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
        <div class="heroBanner shellHero-arc">
          <div>
            <div style="font-weight:700;font-size:16px;">🎮 Interactive Multi-Round Challenge Arena</div>
            <div class="muted">Play tactical rounds to build streak multipliers, then commit your high score to SQLite</div>
          </div>
          <div style="display:flex;gap:8px;align-items:center;">
            <span class="badge" id="arenaScorePill">Score: 0 pts</span>
            <span class="badge" id="arenaComboPill">Combo: x1 • Round 0/5</span>
          </div>
        </div>
        <div class="card" style="margin-bottom:14px;border-color:var(--accent);">
          <div class="grid2eq">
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
        <div class="heroBanner shellHero-kan">
          <div>
            <div style="font-weight:700;font-size:16px;">📋 4-Stage Interactive Kanban Pipeline</div>
            <div class="muted">Manage deals &amp; accounts across stages — click Advance to promote cards or add deals directly</div>
          </div>
          <div style="display:flex;gap:8px;">
            <input id="quickDealName" placeholder="Quick Deal / Client Name..." style="width:200px;margin:0;"/>
            <button type="button" class="btnSm" onclick="addQuickDeal()">+ Add Card</button>
          </div>
        </div>
        <div class="card" style="margin-bottom:14px;">
          <div id="kanbanBoard" style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;"></div>
        </div>
        <div class="card">
          <div style="font-weight:700;margin-bottom:8px;">📈 Pipeline Conversion Funnel</div>
          <div id="funnelBars"></div>
        </div>"""

    if app_mode == "booking_planner":
        return """
        <div class="heroBanner shellHero-sch">
          <div>
            <div style="font-weight:700;font-size:16px;">📅 Interactive Daily Time-Slot Schedule &amp; Live Queue</div>
            <div class="muted">Click any open time slot to reserve and persist immediately to SQLite</div>
          </div>
          <span class="badge" id="slotBookedCount">Slots Available</span>
        </div>
        <div class="grid2eq" style="margin-bottom:14px;">
          <div class="card">
            <div style="font-weight:700;font-size:15px;margin-bottom:10px;">🗓️ Available Time Slots</div>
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
        <div class="heroBanner shellHero-cop">
          <div>
            <div style="font-weight:700;font-size:16px;">🤖 Interactive Domain AI Assistant Thread</div>
            <div class="muted">Guided multi-turn workflows persisted to SQLite with guardrail confidence scoring</div>
          </div>
          <span class="badge">✨ Guardrail Monitor Active</span>
        </div>
        <div class="grid2eq" style="margin-bottom:14px;">
          <div class="card" style="display:flex;flex-direction:column;">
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
    <div class="heroBanner shellHero-ops">
      <div>
        <div style="font-weight:700;font-size:16px;">📡 Live Operations Command &amp; Factor Radar</div>
        <div class="muted">Weighted domain contribution breakdown and automated rule interventions</div>
      </div>
      <span class="badge">⚙️ Real-Time Engine</span>
    </div>
    <div class="grid2eq" style="margin-bottom:14px;">
      <div class="card">
        <div style="font-weight:700;font-size:15px;margin-bottom:8px;">📊 Factor Contribution Radar (Live SQLite)</div>
        <div id="radarBars"></div>
      </div>
      <div class="card">
        <div style="font-weight:700;font-size:15px;margin-bottom:8px;">🚦 Automated Rule Engine Interventions</div>
        <div id="interventionFeed"></div>
      </div>
    </div>"""


def _build_chatbot_app_html(
    archetype: dict[str, Any],
    spec: dict[str, Any],
    pal: dict[str, str],
    layout_shell: str,
    palette_id: str,
) -> str:
    """Return a dedicated ChatGPT/Claude-style full-screen conversational chatbot web application."""
    spec_json_safe = json.dumps(spec).replace("</", "<\\/")
    raw = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>__PROJECT_NAME__ — AI Brain &amp; Web-RAG Chatbot</title>
<style>
  :root { --bg:__PAL_BG__; --panel:__PAL_PANEL__; --card:__PAL_CARD__; --border:__PAL_BORDER__; --text:__PAL_TEXT__; --muted:__PAL_MUTED__; --accent:__PAL_ACCENT__; --accent2:__PAL_ACCENT2__; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:Inter,system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--text); height:100vh; display:flex; overflow:hidden; }
  aside { width:290px; background:var(--panel); border-right:1px solid var(--border); display:flex; flex-direction:column; padding:14px; gap:12px; overflow-y:auto; flex-shrink:0; }
  .botBrand { display:flex; align-items:center; gap:10px; padding:10px; background:var(--card); border:1px solid var(--border); border-radius:12px; }
  .botAv { width:38px; height:38px; border-radius:10px; background:var(--accent); display:flex; align-items:center; justify-content:center; font-size:20px; }
  .badge { display:inline-block; background:rgba(6,182,212,0.16); color:var(--text); border:1px solid var(--accent); padding:3px 9px; border-radius:999px; font-size:11px; font-weight:600; }
  .btn { background:var(--accent); color:#fff; border:none; padding:9px 12px; border-radius:8px; font-weight:600; cursor:pointer; font-size:12.5px; }
  .btn.sec { background:var(--card); border:1px solid var(--border); color:var(--text); }
  .btn:disabled { opacity:.55; cursor:wait; }
  main { flex:1; display:flex; flex-direction:column; min-width:0; height:100vh; }
  header { padding:12px 18px; border-bottom:1px solid var(--border); background:var(--panel); display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; }
  #chatStream { flex:1; overflow-y:auto; padding:18px 24px; display:flex; flex-direction:column; gap:14px; }
  .welcomeHero { max-width:740px; margin:20px auto; text-align:center; padding:20px; background:var(--panel); border:1px solid var(--border); border-radius:16px; }
  .starterGrid { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:16px; text-align:left; }
  .starterBtn { background:var(--card); border:1px solid var(--border); color:var(--text); padding:11px 13px; border-radius:10px; cursor:pointer; font-size:12.5px; line-height:1.4; }
  .starterBtn:hover { border-color:var(--accent2); }
  .turn { display:flex; gap:12px; max-width:820px; width:100%; }
  .turn.user { margin-left:auto; flex-direction:row-reverse; }
  .tAv { width:34px; height:34px; border-radius:10px; background:var(--card); border:1px solid var(--border); display:flex; align-items:center; justify-content:center; font-size:17px; flex-shrink:0; }
  .tBub { background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:11px 15px; line-height:1.5; font-size:13.5px; white-space:pre-wrap; }
  .turn.user .tBub { background:var(--accent); border-color:var(--accent); color:#fff; }
  .citBox { margin-top:8px; padding-top:6px; border-top:1px solid var(--border); font-size:11.5px; color:var(--muted); display:flex; gap:6px; flex-wrap:wrap; align-items:center; }
  .citLink { color:var(--accent2); text-decoration:none; border:1px solid var(--border); padding:2px 7px; border-radius:6px; }
  .composerWrap { padding:12px 24px 16px; border-top:1px solid var(--border); background:var(--panel); }
  .composerBar { max-width:820px; margin:0 auto; display:flex; gap:10px; align-items:flex-end; }
  textarea, input { width:100%; background:var(--bg); border:1px solid var(--border); color:var(--text); border-radius:10px; padding:10px 12px; font-family:inherit; font-size:13.5px; resize:none; }
  .sub { font-size:11.5px; color:var(--muted); }
  .inspBg { display:none; position:fixed; inset:0; background:rgba(0,0,0,0.72); z-index:50; align-items:center; justify-content:center; padding:16px; }
  .inspBg.open { display:flex; }
  .inspBox { background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:18px; width:min(860px,100%); max-height:88vh; overflow:auto; }
  @media (max-width:780px) { body { flex-direction:column; } aside { width:100%; max-height:190px; } .starterGrid { grid-template-columns:1fr; } }
</style>
</head>
<body class="__LAYOUT_SHELL__ chatbotShell">
  <aside>
    <div class="botBrand">
      <div class="botAv">🤖</div>
      <div>
        <div style="font-weight:700;font-size:14px;" id="botNameHdr">__PROJECT_NAME__ AI</div>
        <div class="sub">Embedded Neural + Web-RAG</div>
      </div>
    </div>
    <button type="button" class="btn" onclick="newSession()">＋ New Conversation</button>
    <div>
      <label class="sub" style="display:block;margin-bottom:4px;">System Persona / Brain Instructions</label>
      <textarea id="personaInput" rows="4" style="font-size:12px;"></textarea>
    </div>
    <label style="display:flex;align-items:center;gap:8px;font-size:12.5px;cursor:pointer;">
      <input type="checkbox" id="webSearchChk" checked style="width:auto;"> 🌐 Live Wikipedia Web-RAG
    </label>
    <div style="flex:1;overflow:auto;">
      <div class="sub" style="font-weight:700;margin-bottom:6px;">Researched Knowledge Base</div>
      <div id="kbFacts" class="sub" style="line-height:1.45;"></div>
    </div>
    <button type="button" class="btn sec" onclick="openInspector()">⚙️ Data, Sim &amp; API Inspector</button>
  </aside>

  <main>
    <header>
      <div>
        <b style="font-size:16px;">__PROJECT_NAME__</b>
        <span class="sub" style="margin-left:8px;">__TAGLINE__</span>
      </div>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <span class="badge">__ARCHETYPE_BADGE__</span>
        <span class="badge">Palette: __PALETTE_ID__</span>
        <span class="badge" id="lastBrainBadge">Brain Ready</span>
      </div>
    </header>

    <div id="chatStream"></div>

    <div class="composerWrap">
      <div class="composerBar">
        <textarea id="chatBox" rows="2" placeholder="Ask __PROJECT_NAME__ AI anything (press Enter to send)..." onkeydown="if(event.key==='Enter'&&!event.shiftKey){event.preventDefault();sendChat();}"></textarea>
        <button type="button" class="btn" id="sendBtn" onclick="sendChat()" style="height:44px;white-space:nowrap;">Send ↗</button>
      </div>
    </div>
  </main>

  <div id="inspModal" class="inspBg">
    <div class="inspBox">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <h3 style="margin:0;">⚙️ SQLite Memory, Records &amp; Architecture Inspector</h3>
        <button type="button" class="btn sec" onclick="document.getElementById('inspModal').classList.remove('open')">✕ Close</button>
      </div>
      <div id="inspBody" class="sub">Loading backend endpoints...</div>
    </div>
  </div>

<script id="design-spec-json" type="application/json">__DESIGN_SPEC_JSON__</script>
<script>
const APP_MODE = __APP_MODE_JSON__;
let DESIGN_SPEC = JSON.parse(document.getElementById("design-spec-json").textContent || "{}");
let SESSION_ID = "default";
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;" }[c]));

async function apiCall(path, method = "GET", payload = null) {
  if (window.__FACTORY_PROXY_URL) {
    const r = await fetch(window.__FACTORY_PROXY_URL, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ method, path, payload })
    });
    return (await r.json()).response;
  }
  const opts = { method, headers: { "Content-Type": "application/json" } };
  if (payload !== null) opts.body = JSON.stringify(payload);
  return await (await fetch(path, opts)).json();
}

function initSidebar() {
  const bp = DESIGN_SPEC.brain_profile || {};
  document.getElementById("botNameHdr").textContent = bp.bot_name || "__PROJECT_NAME__ AI";
  document.getElementById("personaInput").value = bp.system_persona || "";
  const facts = bp.knowledge_facts || [];
  const srcs = DESIGN_SPEC.live_sources || [];
  document.getElementById("kbFacts").innerHTML =
    facts.map(f => `<div style="margin-bottom:6px;">• ${esc(f)}</div>`).join("") +
    srcs.map(s => `<div style="margin-top:4px;"><a class="citLink" href="${esc(s.url)}" target="_blank">${esc(s.source)}: ${esc(s.title)}</a></div>`).join("");
}

function renderHistory(history) {
  const box = document.getElementById("chatStream");
  const bp = DESIGN_SPEC.brain_profile || {};
  if (!history || !history.length) {
    const starters = bp.starter_prompts || [
      "What can you help me with inside __PROJECT_NAME__?",
      "Show live workspace data and stats",
      "Look up the latest background concepts for this domain",
      "Suggest best practices to get started"
    ];
    box.innerHTML = `<div class="welcomeHero">
      <div style="font-size:32px;margin-bottom:6px;">🤖</div>
      <h2 style="margin:0 0 6px;">${esc(bp.bot_name || "__PROJECT_NAME__ AI")}</h2>
      <div class="sub">${esc(bp.welcome_message || "__TAGLINE__")}</div>
      <div class="starterGrid">${starters.map(q => `<button type="button" class="starterBtn" onclick="askStarter(${esc(JSON.stringify(q))})">💬 ${esc(q)}</button>`).join("")}</div>
    </div>`;
    return;
  }
  box.innerHTML = history.map(m => {
    const isUser = m.role === "user";
    const srcs = m.sources || [];
    const cit = !isUser && (m.brain_used || srcs.length) ? `<div class="citBox">
      <span>🧠 ${esc(m.brain_used || "AI Brain")}</span>
      ${srcs.map(s => `<a class="citLink" href="${esc(s.url)}" target="_blank">${esc(s.source || "Web")}: ${esc(s.title)}</a>`).join("")}
    </div>` : "";
    return `<div class="turn ${isUser ? "user" : "bot"}">
      <div class="tAv">${isUser ? "👤" : "🤖"}</div>
      <div class="tBub">${esc(m.content)}${cit}</div>
    </div>`;
  }).join("");
  box.scrollTop = box.scrollHeight;
}

async function askStarter(q) {
  document.getElementById("chatBox").value = q;
  await sendChat();
}

async function newSession() {
  SESSION_ID = "chat_" + Date.now();
  renderHistory([]);
}

async function sendChat() {
  const inp = document.getElementById("chatBox");
  const msg = (inp.value || "").trim();
  if (!msg) return;
  const btn = document.getElementById("sendBtn");
  btn.disabled = true; inp.value = "";
  const box = document.getElementById("chatStream");
  if (box.querySelector(".welcomeHero")) box.innerHTML = "";
  box.innerHTML += `<div class="turn user"><div class="tAv">👤</div><div class="tBub">${esc(msg)}</div></div>` +
    `<div id="thinkingTurn" class="turn bot"><div class="tAv">🤖</div><div class="tBub">🧠 Thinking &amp; searching Wikipedia Web-RAG...</div></div>`;
  box.scrollTop = box.scrollHeight;

  const res = await apiCall("/api/chat", "POST", {
    message: msg,
    session_id: SESSION_ID,
    system_persona: document.getElementById("personaInput").value,
    use_web_search: document.getElementById("webSearchChk").checked
  });
  btn.disabled = false;
  if (res && res.brain_used) {
    document.getElementById("lastBrainBadge").textContent = "Brain: " + res.brain_used;
    renderHistory(res.history || []);
  }
}

async function openInspector() {
  document.getElementById("inspModal").classList.add("open");
  const [meta, items, kpis, sim] = await Promise.all([
    apiCall("/api/meta"),
    apiCall("/api/items"),
    apiCall("/api/analytics"),
    apiCall("/api/simulate", "POST", { intensity_multiplier: 1.4, threshold: __THRESHOLD__ })
  ]);
  const spec = await apiCall("/design-spec").catch(() => DESIGN_SPEC);
  document.getElementById("inspBody").innerHTML = `
    <p><b>Endpoints active:</b> <code>POST /api/chat</code> · <code>GET /api/chat/history</code> · <code>GET /api/items</code> · <code>GET /api/analytics</code> · <code>POST /api/simulate</code> · <code>GET /design-spec</code></p>
    <pre style="white-space:pre-wrap;background:var(--bg);padding:10px;border-radius:8px;">Records (${(items||[]).length}): ${esc(JSON.stringify(kpis, null, 2))}\nSim: ${esc(JSON.stringify(sim, null, 2))}\nDesign: ${esc(JSON.stringify(spec.founder_decisions || {}, null, 2))}</pre>`;
  _ = meta;
}

(async function boot() {
  try {
    const remote = await apiCall("/design-spec");
    if (remote && remote.app_mode) DESIGN_SPEC = remote;
  } catch (e) {}
  initSidebar();
  const hist = await apiCall("/api/chat/history?session_id=" + encodeURIComponent(SESSION_ID)).catch(() => ({ history: [] }));
  renderHistory(hist.history || []);
})();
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
        .replace("__LAYOUT_SHELL__", layout_shell)
        .replace("__ARCHETYPE_BADGE__", str(archetype["badge"]))
        .replace("__DESIGN_SPEC_JSON__", spec_json_safe)
        .replace("__APP_MODE_JSON__", json.dumps(str(spec.get("app_mode") or "ai_copilot_studio")))
    )


def build_archetype_html_template(
    archetype: dict[str, Any],
    design_spec: dict[str, Any] | None = None,
) -> str:
    """Return a rich, bespoke interactive web app shaped by live research, DesignSpec & embedded AppBrain."""
    spec = design_spec or default_design_spec_for_idea("", archetype=archetype)
    app_mode = str(spec.get("app_mode") or archetype.get("app_mode", "ops_command"))
    profile = get_mode_profile(app_mode)
    layout_shell = str(spec.get("layout_shell") or profile["layout_shell"])
    palette_id = str(spec.get("theme_palette") or archetype.get("default_palette", "indigo_glass"))
    pal = THEME_PALETTES.get(palette_id, THEME_PALETTES["indigo_glass"])
    tabs = spec.get("nav_tabs") or archetype.get("default_tabs") or ["Workspace", "Create & Ledger", "Simulator", "Web Research & Arch"]
    if len(tabs) < 4:
        tabs = ["Workspace", "Create & Ledger", "Simulator", "Web Research & Arch"]

    if "custom_kpis" not in spec or not spec["custom_kpis"]:
        spec["custom_kpis"] = profile["custom_kpis"]
    if "status_labels" not in spec or not spec["status_labels"]:
        spec["status_labels"] = profile["status_labels"]
    if "layout_shell" not in spec:
        spec["layout_shell"] = layout_shell

    if app_mode == "ai_copilot_studio":
        return _build_chatbot_app_html(archetype, spec, pal, layout_shell, palette_id)

    mode_html = _mode_workspace_html(app_mode)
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
  .heroBanner { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; padding:14px 16px; border-radius:12px; margin-bottom:14px; border:1px solid var(--border); background:linear-gradient(135deg, var(--panel), var(--card)); }
  body.shell-marketplace .card { border-radius:16px; }
  body.shell-arcade .card { border-width:2px; border-style:solid; }
  body.shell-scheduler .heroBanner { border-left:5px solid var(--accent); }
  body.shell-kanban .heroBanner { border-top:4px solid var(--accent); }
  body.shell-copilot .heroBanner { box-shadow:0 0 18px rgba(6,182,212,0.15); }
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
  .aiFab { position:fixed; right:18px; bottom:18px; width:auto; z-index:40; padding:10px 16px; border-radius:999px; box-shadow:0 6px 22px rgba(0,0,0,0.45); }
  .aiDrawer { display:none; position:fixed; right:18px; bottom:66px; width:360px; max-width:92vw; z-index:45; background:var(--panel); border:1px solid var(--accent); border-radius:14px; padding:12px; box-shadow:0 12px 30px rgba(0,0,0,0.6); }
  .aiDrawer.open { display:block; }
</style>
</head>
<body class="__LAYOUT_SHELL__">
  <div class="hdr">
    <div>
      <div style="font-size:20px;font-weight:700;">__PROJECT_NAME__</div>
      <div class="muted">__TAGLINE__</div>
    </div>
    <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
      <span class="badge">__ARCHETYPE_BADGE__</span>
      <span class="badge">Palette: __PALETTE_ID__</span>
      <span class="badge">Shell: __LAYOUT_SHELL__</span>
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

  <button type="button" class="aiFab" onclick="document.getElementById('aiDrawer').classList.toggle('open')">🤖 Ask __PROJECT_NAME__ AI</button>
  <div id="aiDrawer" class="aiDrawer">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
      <b>🤖 __PROJECT_NAME__ AI Brain</b>
      <button type="button" class="btnSm sec" onclick="document.getElementById('aiDrawer').classList.remove('open')">✕</button>
    </div>
    <div id="miniChatFeed" class="subBox" style="height:190px;overflow:auto;margin-bottom:8px;">Ask me anything about your data or the web!</div>
    <div style="display:flex;gap:6px;">
      <input id="miniChatIn" placeholder="Ask AI..." style="margin:0;flex:1;" onkeydown="if(event.key==='Enter')sendMiniChat()"/>
      <button type="button" class="btnSm" onclick="sendMiniChat()">Ask</button>
    </div>
  </div>

<script id="design-spec-json" type="application/json">__DESIGN_SPEC_JSON__</script>
<script>
const APP_MODE = __APP_MODE_JSON__;
let DESIGN_SPEC = JSON.parse(document.getElementById("design-spec-json").textContent || "{}");
let META = null, ITEMS = [], KPIS = null;
let walletCredits = 5, arenaPoints = 0, arenaCombo = 1, arenaRound = 0;
let bookedSlots = {}, stageOverrides = {};

const esc = (s) => String(s ?? "").replace(/[&<>"]/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;" }[c]));
const statusLabel = (raw) => (DESIGN_SPEC.status_labels && DESIGN_SPEC.status_labels[raw]) || raw;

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
  const specs = DESIGN_SPEC.custom_kpis || [
    { label: "Records", kind: "total" },
    { label: "Highlighted", kind: "escalated" },
    { label: "Average Index", kind: "avg" },
    { label: "Peak Score", kind: "max" },
  ];
  const valMap = {
    total: KPIS.total_records,
    escalated: `${KPIS.escalated_count} (${KPIS.escalation_rate_pct}%)`,
    avg: KPIS["avg_" + META.primary_metric],
    max: KPIS["max_" + META.primary_metric],
  };
  document.getElementById("kpis").innerHTML = specs.map((k, idx) => `
    <div class="card">
      <div class="kpi-lbl">${esc(k.label)}</div>
      <div class="kpi-val" style="${idx===1 ? "color:var(--accent2);" : ""}">${valMap[k.kind] ?? KPIS.total_records}</div>
    </div>`).join("");

  const idField = META.fields[0].name;
  document.getElementById("tblHead").innerHTML = `<th>${esc(idField)}</th><th>${esc(META.primary_metric)}</th><th>Stage / Status</th><th>Detail</th>`;
  document.getElementById("tblBody").innerHTML = ITEMS.map(r => `
    <tr>
      <td><code>${esc(r[idField])}</code></td>
      <td><b>${r[META.primary_metric]}</b></td>
      <td><span class="pill ${r.status}">${esc(statusLabel(r.status))}</span></td>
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
            <span class="pill ${x.status}">${esc(statusLabel(x.status))}</span>
          </div>
          <div style="margin:6px 0;font-weight:600;">${esc(x.label)}</div>
          <div class="muted">${esc(mKey)}: <b>${x[mKey]}</b> · Offering #${idx + 1}</div>
          <button type="button" class="btnSm" style="margin-top:8px;" onclick="marketAction('Swap / Book: ${esc(x[idField])}', 2400, 2, 1)">🔄 Trade / Book (+1 cr)</button>
        </div>
      `).join("") || '<div class="muted">No matching offerings.</div>';
    }
    const wp = document.getElementById("walletPill");
    if (wp) wp.textContent = "💳 Credits / Cart: " + walletCredits + " credits";
    const mb = document.getElementById("matchBox");
    if (mb && sorted.length >= 2) mb.textContent = `Recommended Swap Match: Pair "${sorted[0].label}" with "${sorted[sorted.length-1].label}".`;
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
        <div style="font-size:18px;font-weight:700;margin-top:4px;color:var(--accent2);">${x[mKey]} mastery</div>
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
    if (ql) ql.innerHTML = ITEMS.slice(0, 5).map(x => `<div style="display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid var(--border);font-size:12px;"><span><b>${esc(x[idField])}</b> — ${esc(x.label)}</span><span class="pill ${x.status}">${esc(statusLabel(x.status))}</span></div>`).join("");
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
    if (inf) inf.innerHTML = ITEMS.slice(0, 5).map(x => `<div class="subBox" style="margin-bottom:6px;"><span class="pill ${x.status}">${esc(statusLabel(x.status))}</span> <b>${esc(x[idField])}</b> — ${esc(x.label)}</div>`).join("");
  }
}

function renderArchTab() {
  const box = document.getElementById("archSpecBox");
  if (!box) return;
  const dec = DESIGN_SPEC.founder_decisions || {};
  const decHtml = Object.keys(dec).length
    ? Object.entries(dec).map(([k, v]) => `<li><b>${esc(k)}:</b> ${esc(v)}</li>`).join("")
    : "<li>Standard agent-recommended Clean Architecture applied.</li>";
  const srcs = DESIGN_SPEC.live_sources || [];
  const srcHtml = srcs.length
    ? srcs.map(s => `<li><b>[${esc(s.source)}]</b> <a href="${esc(s.url)}" target="_blank" style="color:var(--accent2);">${esc(s.title)}</a> — <span class="muted">${esc(s.snippet)}</span></li>`).join("")
    : "<li>Domain pattern heuristics applied.</li>";
  const ev = DESIGN_SPEC.evaluation_report || {};
  const evalHtml = ev.summary
    ? `<p><b>${esc(ev.summary)}</b></p><ul>${Object.entries(ev.breakdown || {}).map(([k,v]) => `<li><code>${esc(k)}</code>: ${v}</li>`).join("")}</ul>`
    : `<p class="muted">${esc(DESIGN_SPEC.research_summary || "")}</p>`;
  const apiHtml = (DESIGN_SPEC.api_contracts || []).map(c => `<li><code>${esc(c.method)} ${esc(c.path)}</code> — ${esc(c.summary)}</li>`).join("");
  box.innerHTML = `
    <h3 style="margin-top:0;">🌐 Live Internet Research, QA Quality Eval &amp; Architecture</h3>
    <p class="muted">${esc(DESIGN_SPEC.architecture_summary || "")}</p>
    <div class="grid2eq">
      <div class="subBox"><b>🌐 Internet Research Sources</b><ul>${srcHtml}</ul></div>
      <div class="subBox"><b>🧪 QA App Uniqueness &amp; Quality Eval</b>${evalHtml}</div>
      <div class="subBox"><b>👑 Approved Founder Choices</b><ul>${decHtml}</ul></div>
      <div class="subBox"><b>⚡ REST API Contracts</b><ul>${apiHtml}</ul></div>
    </div>`;
}

async function sendMiniChat() {
  const inp = document.getElementById("miniChatIn");
  const msg = (inp.value || "").trim();
  if (!msg) return;
  inp.value = "";
  const feed = document.getElementById("miniChatFeed");
  feed.innerHTML += `<div style="margin-top:6px;"><b>You:</b> ${esc(msg)}</div><div class="muted" id="miniWait">Thinking...</div>`;
  feed.scrollTop = feed.scrollHeight;
  const r = await apiCall("/api/chat", "POST", { message: msg, session_id: "drawer", use_web_search: true });
  document.getElementById("miniWait")?.remove();
  feed.innerHTML += `<div style="margin-top:4px;color:var(--accent2);"><b>AI (${esc(r.brain_used || "")}):</b> ${esc(r.reply || "")}</div>`;
  feed.scrollTop = feed.scrollHeight;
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
async function addQuickDeal() {
  const inp = document.getElementById("quickDealName");
  const title = (inp ? inp.value.trim() : "") || "New Agency Deal";
  await quickSubmit(title, 12800, 14);
  if (inp) inp.value = "";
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
        .replace("__LAYOUT_SHELL__", layout_shell)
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
