"""6 distinct interactive full-stack application archetypes for generated projects."""

from __future__ import annotations

from typing import Any

ARCHETYPE_CATALOG: dict[str, dict[str, str]] = {
    "ecommerce": {
        "id": "ecommerce",
        "badge": "🛒 E-Commerce Store & SQLite Orders",
        "title": "Storefront Catalog, Cart & Order Verification Console",
        "cta": "Place Order & Score Risk",
        "sim_label": "Simulate Holiday Flash Sale Traffic",
        "table_title": "Live Storefront Orders & Cart Feed",
    },
    "crm_kanban": {
        "id": "crm_kanban",
        "badge": "📋 CRM Pipeline & Kanban Board",
        "title": "Customer Accounts, Kanban Deal Stages & Retention Board",
        "cta": "Add Lead / Deal to Pipeline",
        "sim_label": "Simulate Q4 Churn / Deal Pressure",
        "table_title": "Kanban Pipeline & Account Stages",
    },
    "ai_assistant": {
        "id": "ai_assistant",
        "badge": "🤖 AI Assistant & Playbook Studio",
        "title": "Interactive AI Advisor, Prompt Guardrail & Knowledge Console",
        "cta": "Run Assistant & Save Session",
        "sim_label": "Simulate High-Concurrency Prompt Spike",
        "table_title": "Persisted Assistant Interactions",
    },
    "game_arena": {
        "id": "game_arena",
        "badge": "🎮 Playable Challenge Arena & Leaderboard",
        "title": "Interactive Strategy Simulator & Live SQLite Leaderboard",
        "cta": "Submit Match Score to Leaderboard",
        "sim_label": "Simulate Tournament Difficulty Surge",
        "table_title": "Live SQLite Global Leaderboard",
    },
    "tracker_planner": {
        "id": "tracker_planner",
        "badge": "📅 Smart Tracker & Goal Planner",
        "title": "Habit, Budget, Booking & Operational Progress Tracker",
        "cta": "Log Entry & Update Progress",
        "sim_label": "Simulate Peak Goal Capacity Stress",
        "table_title": "Tracked Entries & Milestone Progress",
    },
    "analytics_dashboard": {
        "id": "analytics_dashboard",
        "badge": "📊 Real-Time Executive Analytics",
        "title": "Operational Telemetry, Anomaly Scoring & Stress Dashboard",
        "cta": "Evaluate & Persist Telemetry",
        "sim_label": "Run 1.45x Peak Stress Test",
        "table_title": "SQLite Evaluated Telemetry Ledger",
    },
}


def detect_app_archetype(idea: str, explicit: str | None = None) -> dict[str, str]:
    """Select the best matching interactive web application archetype for a project idea."""
    if explicit and explicit in ARCHETYPE_CATALOG:
        return ARCHETYPE_CATALOG[explicit]
    lower = idea.lower()
    if any(k in lower for k in ["ecommerce", "e-commerce", "shop", "store", "marketplace", "cart", "checkout", "retail", "food", "delivery", "fashion", "bookshop"]):
        return ARCHETYPE_CATALOG["ecommerce"]
    if any(k in lower for k in ["game", "quiz", "trivia", "arcade", "puzzle", "battle", "chess", "leaderboard", "play", "rpg", "tournament"]):
        return ARCHETYPE_CATALOG["game_arena"]
    if any(k in lower for k in ["crm", "kanban", "sales", "lead", "deal", "pipeline", "churn", "client", "agency", "recruit", "hiring", "hr", "support", "ticket"]):
        return ARCHETYPE_CATALOG["crm_kanban"]
    if any(k in lower for k in ["chatbot", "assistant", "tutor", "copilot", "rag", "knowledge", "study", "mentor", "coach", "advisor", "chat"]):
        return ARCHETYPE_CATALOG["ai_assistant"]
    if any(k in lower for k in ["tracker", "habit", "fitness", "workout", "budget", "expense", "planner", "booking", "calendar", "hotel", "parking"]):
        return ARCHETYPE_CATALOG["tracker_planner"]
    return ARCHETYPE_CATALOG["analytics_dashboard"]


def build_archetype_html_template(archetype: dict[str, Any]) -> str:
    """Return full interactive HTML5 dashboard tailored specifically to the project's archetype."""
    aid = archetype["id"]
    extra_widget = ""
    if aid == "ecommerce":
        extra_widget = """
        <div class="card" style="margin-bottom:14px;border-color:rgba(99,102,241,0.4);">
          <div style="font-weight:700;margin-bottom:8px;">🛍️ Instant Storefront Quick-Cart Items</div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <button type="button" style="width:auto;margin:0;padding:8px 12px;" onclick="quickSubmit('Pro Starter Kit', 149, 1)">Buy Pro Kit ($149)</button>
            <button type="button" class="sec" style="width:auto;margin:0;padding:8px 12px;" onclick="quickSubmit('Enterprise Bundle', 4900, 3)">Order Enterprise Bundle ($4,900)</button>
            <button type="button" class="sec" style="width:auto;margin:0;padding:8px 12px;" onclick="quickSubmit('Bulk Wholesale Pallet', 19500, 9)">Wholesale Order ($19,500)</button>
          </div>
        </div>"""
    elif aid == "crm_kanban":
        extra_widget = """
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:14px;" id="kanbanCols"></div>"""
    elif aid == "game_arena":
        extra_widget = """
        <div class="card" style="margin-bottom:14px;border-color:rgba(236,72,153,0.45);">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
            <div>
              <div style="font-weight:700;font-size:15px;">🎮 Live Mini-Game Arena</div>
              <div style="font-size:12px;color:var(--muted);">Roll strategy boosts or take high-risk bosses, then commit your run to SQLite Leaderboard!</div>
            </div>
            <div style="display:flex;gap:8px;align-items:center;">
              <span id="arenaScorePill" class="badge">Current Run: 0 pts</span>
              <button type="button" style="width:auto;margin:0;padding:8px 12px;" onclick="playTurn(12)">⚡ Safe Move (+12)</button>
              <button type="button" class="sec" style="width:auto;margin:0;padding:8px 12px;" onclick="playTurn(Math.floor(Math.random()*45))">🎲 High-Risk Boss Roll</button>
              <button type="button" style="width:auto;margin:0;padding:8px 12px;background:#10b981;" onclick="commitArenaRun()">🏆 Submit Score</button>
            </div>
          </div>
        </div>"""
    elif aid == "ai_assistant":
        extra_widget = """
        <div class="card" style="margin-bottom:14px;border-color:rgba(34,211,238,0.4);">
          <div style="font-weight:700;margin-bottom:8px;">🤖 Interactive Assistant Prompt Console</div>
          <div style="display:flex;gap:8px;">
            <input id="chatPrompt" placeholder="Ask the assistant to analyze a scenario or execute a workflow..." style="margin:0;"/>
            <button type="button" style="width:auto;margin:0;white-space:nowrap;" onclick="sendAssistantChat()">Ask &amp; Log</button>
          </div>
          <div id="chatReply" style="font-size:12px;color:#93c5fd;margin-top:8px;"></div>
        </div>"""
    elif aid == "tracker_planner":
        extra_widget = """
        <div class="card" style="margin-bottom:14px;border-color:rgba(16,185,129,0.4);">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
            <b>📅 Target Completion &amp; Consistency Meter</b>
            <span id="goalPctText" style="color:#6ee7b7;font-weight:700;">0%</span>
          </div>
          <div style="height:10px;background:#0b1220;border-radius:999px;overflow:hidden;">
            <div id="goalBar" style="height:100%;width:0%;background:linear-gradient(90deg,#10b981,#22d3ee);transition:.3s;"></div>
          </div>
        </div>"""

    raw = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>__PROJECT_NAME__ — __ARCHETYPE_TITLE__</title>
<style>
  :root { --bg:#090d16; --panel:#111827; --border:#1f2937; --text:#f3f4f6; --muted:#9ca3af; --accent:__ACCENT__; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:Inter,system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--text); padding:18px; }
  .hdr { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; border-bottom:1px solid var(--border); padding-bottom:14px; margin-bottom:16px; }
  .badge { background:rgba(99,102,241,0.16); color:#c7d2fe; border:1px solid var(--accent); padding:4px 10px; border-radius:999px; font-size:12px; font-weight:600; }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:12px; margin-bottom:16px; }
  .card { background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:14px; }
  .kpi-val { font-size:24px; font-weight:700; margin-top:4px; }
  .kpi-lbl { font-size:12px; color:var(--muted); text-transform:uppercase; letter-spacing:.04em; }
  .grid { display:grid; grid-template-columns:340px 1fr; gap:16px; }
  @media (max-width:860px) { .grid { grid-template-columns:1fr; } }
  label { display:block; font-size:12px; color:var(--muted); margin-top:10px; margin-bottom:4px; }
  input { width:100%; background:#0b1220; border:1px solid #374151; color:#fff; padding:8px 10px; border-radius:8px; font-size:13px; }
  button { margin-top:12px; width:100%; background:var(--accent); color:#fff; border:none; padding:10px 12px; border-radius:8px; font-weight:600; cursor:pointer; }
  button.sec { background:#1f2937; margin-top:8px; }
  table { width:100%; border-collapse:collapse; font-size:13px; }
  th, td { text-align:left; padding:9px 8px; border-bottom:1px solid var(--border); }
  th { color:var(--muted); font-size:11px; text-transform:uppercase; }
  .pill { padding:3px 8px; border-radius:999px; font-size:11px; font-weight:600; }
  .ESCALATE_HIGH { background:rgba(239,68,68,.18); color:#fca5a5; }
  .WATCH_MEDIUM { background:rgba(245,158,11,.18); color:#fcd34d; }
  .NOMINAL_ALLOW { background:rgba(16,185,129,.18); color:#6ee7b7; }
</style>
</head>
<body>
  <div class="hdr">
    <div>
      <div style="font-size:20px;font-weight:700;">__PROJECT_NAME__</div>
      <div style="font-size:13px;color:var(--muted);">__TAGLINE__</div>
    </div>
    <span class="badge">__ARCHETYPE_BADGE__</span>
  </div>
  <div class="kpis" id="kpis"></div>
  __EXTRA_WIDGET__
  <div class="grid">
    <div class="card">
      <div style="font-weight:700;margin-bottom:6px;">__ARCHETYPE_CTA__</div>
      <form id="createForm"></form>
      <div style="margin-top:14px;border-top:1px solid var(--border);padding-top:12px;">
        <div style="font-weight:700;margin-bottom:6px;">Scenario Stress Simulator</div>
        <button type="button" class="sec" onclick="runSim(1.45, __THRESHOLD__)">__ARCHETYPE_SIM__</button>
        <pre id="simOut" style="font-size:11px;color:#93c5fd;white-space:pre-wrap;margin-top:8px;"></pre>
      </div>
    </div>
    <div class="card" style="overflow-x:auto;">
      <div style="font-weight:700;margin-bottom:10px;">__ARCHETYPE_TABLE__</div>
      <table>
        <thead><tr id="tblHead"></tr></thead>
        <tbody id="tblBody"></tbody>
      </table>
    </div>
  </div>
<script>
let META = null;
let arenaPoints = 0;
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
  const form = document.getElementById("createForm");
  form.innerHTML = META.fields.map(f => {
    const step = f.field_type === "float" ? "step='any'" : "";
    const typ = f.field_type === "str" ? "text" : "number";
    return `<label>${f.name} (${f.unit || f.field_type})</label><input name="${f.name}" type="${typ}" ${step} value="${f.example}" required/>`;
  }).join("") + `<label>label</label><input name="label" value="Live app submission"/><button type="submit">__ARCHETYPE_CTA__</button>`;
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
  await refresh();
}
async function refresh() {
  const [items, kpis] = await Promise.all([apiCall("/api/items"), apiCall("/api/analytics")]);
  document.getElementById("kpis").innerHTML = `
    <div class="card"><div class="kpi-lbl">Total Records</div><div class="kpi-val">${kpis.total_records}</div></div>
    <div class="card"><div class="kpi-lbl">Priority / Flagged</div><div class="kpi-val" style="color:#f87171">${kpis.escalated_count} (${kpis.escalation_rate_pct}%)</div></div>
    <div class="card"><div class="kpi-lbl">Average Score</div><div class="kpi-val">${kpis["avg_" + META.primary_metric]}</div></div>
    <div class="card"><div class="kpi-lbl">Peak Score</div><div class="kpi-val">${kpis["max_" + META.primary_metric]}</div></div>
  `;
  const idField = META.fields[0].name;
  document.getElementById("tblHead").innerHTML = `<th>${idField}</th><th>${META.primary_metric}</th><th>Status</th><th>Note</th>`;
  document.getElementById("tblBody").innerHTML = items.map(r => `
    <tr>
      <td><code>${r[idField]}</code></td>
      <td><b>${r[META.primary_metric]}</b></td>
      <td><span class="pill ${r.status}">${r.status}</span></td>
      <td style="color:var(--muted)">${r.label}</td>
    </tr>
  `).join("");

  const kCols = document.getElementById("kanbanCols");
  if (kCols) {
    const groups = { ESCALATE_HIGH: [], WATCH_MEDIUM: [], NOMINAL_ALLOW: [] };
    items.forEach(it => (groups[it.status] || groups.NOMINAL_ALLOW).push(it));
    kCols.innerHTML = [
      ["🔥 Urgent / Escalate", "ESCALATE_HIGH", "#f87171"],
      ["👀 In Review", "WATCH_MEDIUM", "#fbbf24"],
      ["✅ Healthy / Won", "NOMINAL_ALLOW", "#34d399"]
    ].map(([lbl, key, col]) => `<div class="card" style="padding:10px;"><div style="font-weight:700;color:${col};margin-bottom:6px;">${lbl} (${groups[key].length})</div>${groups[key].slice(0,4).map(x=>`<div style="font-size:11.5px;padding:4px 0;border-bottom:1px solid var(--border);"><b>${x[idField]}</b> • ${x[META.primary_metric]}</div>`).join("")}</div>`).join("");
  }
  const gBar = document.getElementById("goalBar");
  if (gBar) {
    const pct = Math.min(100, Math.round(100 - (kpis.escalation_rate_pct * 0.6)));
    gBar.style.width = pct + "%";
    document.getElementById("goalPctText").textContent = pct + "% On Track";
  }
}
async function quickSubmit(lbl, val, mult) {
  if (!META) return;
  const body = { label: lbl };
  META.fields.forEach((f, idx) => {
    if (idx === 0) body[f.name] = "ORD-" + Math.floor(1000 + Math.random()*9000);
    else if (idx === 1) body[f.name] = f.field_type === "int" ? Math.round(val) : val;
    else if (idx === 2) body[f.name] = f.field_type === "int" ? mult : mult * 1.0;
    else body[f.name] = f.example;
  });
  await apiCall("/api/items", "POST", body);
  await refresh();
}
function playTurn(pts) {
  arenaPoints += pts;
  const el = document.getElementById("arenaScorePill");
  if (el) el.textContent = "Current Run: " + arenaPoints + " pts";
}
async function commitArenaRun() {
  await quickSubmit("Arena Run (" + arenaPoints + " pts)", Math.max(50, arenaPoints * 250), Math.max(1, Math.round(arenaPoints / 10)));
  arenaPoints = 0;
  playTurn(0);
}
async function sendAssistantChat() {
  const inp = document.getElementById("chatPrompt");
  const txt = (inp ? inp.value.trim() : "") || "Routine AI diagnostic check";
  await quickSubmit("AI Prompt: " + txt.slice(0, 48), txt.length * 180, Math.max(1, txt.split(" ").length));
  const rep = document.getElementById("chatReply");
  if (rep) rep.textContent = "✅ Analyzed prompt `" + txt + "` and persisted interaction to SQLite.";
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
        .replace("__ARCHETYPE_BADGE__", str(archetype["badge"]))
        .replace("__ARCHETYPE_TITLE__", str(archetype["title"]))
        .replace("__ARCHETYPE_CTA__", str(archetype["cta"]))
        .replace("__ARCHETYPE_SIM__", str(archetype["sim_label"]))
        .replace("__ARCHETYPE_TABLE__", str(archetype["table_title"]))
        .replace("__EXTRA_WIDGET__", extra_widget)
    )
