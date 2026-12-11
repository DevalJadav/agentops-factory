"""Microsoft Teams-style AI Software Company Workspace for AgentOps v0.4.0."""

from __future__ import annotations


def render_factory_ide() -> str:
    """Return the Teams-style AI Software Company UI (Director kickoff, Founder Q&A, Channels & DMs, Live Custom Apps)."""
    return r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>AgentOps Enterprise Software Factory — AI Software Company Teams Workspace</title>
<style>
  :root {
    --bg:#0b0f19; --rail:#0f1628; --side:#141b30; --main:#0e1424; --card:#161f38;
    --line:#253152; --txt:#e8ecf8; --mut:#8e99b8; --acc:#6264a7; --acc2:#4f46e5;
    --ok:#22c55e; --warn:#f59e0b; --cyan:#22d3ee;
  }
  * { box-sizing:border-box; }
  body { margin:0; font-family:Inter,system-ui,"Segoe UI",Arial,sans-serif; background:var(--bg); color:var(--txt); height:100vh; display:flex; flex-direction:column; overflow:hidden; }
  header { display:flex; align-items:center; gap:12px; padding:10px 18px; background:var(--rail); border-bottom:1px solid var(--line); flex-shrink:0; }
  header h1 { font-size:16px; margin:0; display:flex; align-items:center; gap:8px; }
  header .sub { font-size:11.5px; color:var(--mut); }
  .hdrRight { margin-left:auto; display:flex; gap:8px; align-items:center; flex-wrap:wrap; }
  .btn { background:var(--card); color:var(--txt); border:1px solid var(--line); padding:7px 12px; border-radius:8px; cursor:pointer; font-size:12.5px; font-weight:600; text-decoration:none; display:inline-flex; align-items:center; gap:5px; }
  .btn.primary { background:var(--acc2); border-color:var(--acc2); color:#fff; }
  .btn.ok { background:#15803d; border-color:#16a34a; color:#fff; }
  .btn.sm { padding:5px 9px; font-size:11.5px; }
  .btn:disabled { opacity:.55; cursor:wait; }
  .shell { flex:1; display:grid; grid-template-columns:280px 1fr; min-height:0; }
  aside { background:var(--side); border-right:1px solid var(--line); display:flex; flex-direction:column; overflow-y:auto; padding:12px; gap:12px; }
  .secHdr { font-size:11px; text-transform:uppercase; letter-spacing:.06em; color:var(--mut); font-weight:700; margin:4px 0 6px; display:flex; justify-content:space-between; align-items:center; }
  .projItem { padding:8px 10px; border-radius:8px; border:1px solid transparent; cursor:pointer; margin-bottom:4px; background:rgba(255,255,255,0.02); }
  .projItem:hover { background:rgba(255,255,255,0.05); }
  .projItem.active { background:rgba(98,100,167,0.22); border-color:var(--acc); }
  .chanItem { display:flex; justify-content:space-between; align-items:center; padding:6px 10px; border-radius:6px; cursor:pointer; font-size:13px; color:#cbd5e1; margin-bottom:2px; }
  .chanItem:hover { background:rgba(255,255,255,0.05); color:#fff; }
  .chanItem.active { background:var(--acc); color:#fff; font-weight:600; }
  .badge { display:inline-block; padding:2px 7px; border-radius:999px; font-size:10.5px; font-weight:700; background:#232f53; color:#c7d2fe; }
  .badge.wait { background:rgba(245,158,11,0.2); color:#fcd34d; }
  .badge.live { background:rgba(34,197,94,0.2); color:#86efac; }
  .badge.build { background:rgba(34,211,238,0.2); color:#67e8f9; }
  .badge.rec { background:rgba(34,197,94,0.22); color:#86efac; border:1px solid #22c55e; }
  main { background:var(--main); display:flex; flex-direction:column; min-height:0; overflow-y:auto; padding:16px 20px; gap:14px; }
  .card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px; }
  .meetingBar { display:flex; gap:8px; flex-wrap:wrap; align-items:center; padding:10px 12px; background:#10172b; border:1px solid var(--line); border-radius:10px; }
  .chip { display:inline-flex; align-items:center; gap:5px; padding:4px 9px; border-radius:999px; background:#1a2342; border:1px solid var(--line); font-size:11.5px; cursor:pointer; }
  .chip:hover { border-color:var(--cyan); }
  .qCard { background:#101629; border:1px solid var(--line); border-radius:10px; padding:12px; margin-bottom:10px; }
  .optLbl { display:flex; align-items:flex-start; gap:8px; padding:8px 10px; border-radius:8px; border:1px solid var(--line); margin-top:6px; cursor:pointer; background:#141c33; font-size:12.5px; }
  .optLbl.recOpt { border-color:rgba(34,197,94,0.45); background:rgba(21,128,61,0.1); }
  .chatFeed { flex:1; overflow-y:auto; display:flex; flex-direction:column; gap:10px; max-height:46vh; padding-right:6px; }
  .msgRow { display:flex; gap:10px; align-items:flex-start; }
  .msgAv { width:34px; height:34px; border-radius:10px; background:#1e2949; display:flex; align-items:center; justify-content:center; font-size:18px; flex-shrink:0; }
  .msgBub { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:9px 12px; flex:1; font-size:13px; line-height:1.45; }
  .msgRow.founder .msgBub { border-color:var(--acc2); background:rgba(79,70,229,0.14); }
  .composer { border-top:1px solid var(--line); padding-top:10px; display:flex; flex-direction:column; gap:8px; }
  .row { display:flex; gap:8px; align-items:center; flex-wrap:wrap; }
  input, textarea, select { background:#0b1020; color:var(--txt); border:1px solid var(--line); border-radius:8px; padding:8px 10px; font-size:13px; }
  textarea, input[type=text], input[type=password] { width:100%; }
  iframe { width:100%; height:68vh; border:1px solid var(--line); border-radius:10px; background:#fff; }
  pre { background:#090d1a; border:1px solid var(--line); border-radius:10px; padding:12px; white-space:pre-wrap; font-size:12px; overflow:auto; max-height:60vh; }
  .modalBg { display:none; position:fixed; inset:0; background:rgba(0,0,0,0.68); z-index:90; align-items:center; justify-content:center; padding:16px; }
  .modalBg.open { display:flex; }
  .modalBox { background:var(--side); border:1px solid var(--line); border-radius:14px; padding:18px; width:min(640px, 100%); max-height:90vh; overflow-y:auto; }
  .grid2 { display:grid; grid-template-columns:1fr 1fr; gap:10px; }
  @media (max-width:860px) { .shell { grid-template-columns:1fr; } aside { max-height:220px; } .grid2 { grid-template-columns:1fr; } }
</style>
</head>
<body>
<header>
  <div>
    <h1>🏢 AgentOps Enterprise Software Factory <span class="badge">v0.6.0 Teams</span></h1>
    <div class="sub">Live Internet Research · Director Kickoff Meetings · Founder Q&amp;A · Multi-Team Parallel Delivery</div>
  </div>
  <div class="hdrRight">
    <select id="brainSelect" title="Primary AI Router (fails over automatically when needed)" style="width:auto;">
      <option value="multi-failover" selected>🌐 Live Internet Research + Failover (Microsoft / Groq / Gemini / Ollama)</option>
      <option value="microsoft-github">🪟 Microsoft Phi-4 / GitHub Models (Free GitHub Token)</option>
      <option value="auto">🔄 Key-Only Failover (Microsoft → Groq → Gemini → Ollama)</option>
      <option value="groq-cloud">⚡ Groq LPU Free Tier (Email key)</option>
      <option value="google-gemini">✨ Google Gemini Flash (Email key)</option>
      <option value="ollama-local">🖥️ Ollama Local (qwen2.5-coder / phi4-mini)</option>
      <option value="local-ast-synthesizer">🛡️ Offline Built-in Engine</option>
    </select>
    <button class="btn" onclick="openKeysModal()">🔑 AI Brains &amp; Keys</button>
    <button class="btn primary" onclick="openNewBriefModal()">➕ New Project Brief</button>
    <a class="btn sm" href="/api/database/overview" target="_blank">🗄️ DB</a>
  </div>
</header>

<div class="shell">
  <aside>
    <div>
      <div class="secHdr"><span>Projects &amp; Squads</span><span id="projCount" class="badge">0</span></div>
      <div id="projectList"></div>
    </div>

    <div>
      <div class="secHdr"><span>Teams Channels</span></div>
      <div id="channelList"></div>
    </div>

    <div>
      <div class="secHdr"><span>1-on-1 Agent DMs</span></div>
      <div id="dmList"></div>
    </div>

    <div>
      <div class="secHdr"><span>Project Deliverables</span></div>
      <div class="chanItem" data-view="deliver:app" onclick="switchView('deliver:app')">🚀 Live Web App</div>
      <div class="chanItem" data-view="deliver:research" onclick="switchView('deliver:research')">🌐 Research &amp; QA Eval</div>
      <div class="chanItem" data-view="deliver:arch" onclick="switchView('deliver:arch')">📐 Architecture &amp; DB</div>
      <div class="chanItem" data-view="deliver:biz" onclick="switchView('deliver:biz')">📈 Business Plan &amp; Deck</div>
      <div class="chanItem" data-view="deliver:code" onclick="switchView('deliver:code')">💻 Code, Pytest &amp; .zip</div>
    </div>

    <div>
      <div class="secHdr"><span>Company Roster (24 Agents)</span></div>
      <button class="btn sm" style="width:100%" onclick="switchView('roster')">👥 View All 6 Departments &amp; Staff</button>
      <label class="btn sm" style="width:100%;margin-top:6px;justify-content:center;">📦 Import Existing .zip<input type="file" accept=".zip" style="display:none" onchange="importZip(this)"></label>
    </div>
  </aside>

  <main id="workspace"></main>
</div>

<!-- NEW PROJECT BRIEF MODAL -->
<div id="briefModal" class="modalBg">
  <div class="modalBox">
    <div class="row" style="justify-content:space-between;margin-bottom:8px;">
      <h2 style="margin:0;font-size:17px;">👔 Brief the Company Director</h2>
      <button class="btn sm" onclick="closeModal('briefModal')">✕</button>
    </div>
    <p class="sub" style="margin:0 0 10px;">Write 1–3 project ideas (one per line). Director Marcus Vance will assign separate Squads, hold a live Kickoff Meeting in <b>#meeting-room</b>, and ask clarifying questions with recommendations before building.</p>
    <textarea id="briefIdeas" rows="5" placeholder="SkillSwap Arena: skill trading marketplace where users teach and learn using time credits and a weekly leaderboard&#10;MediQueue: clinic appointment scheduler with daily capacity tracker"></textarea>
    <div class="row" style="margin-top:10px;">
      <label style="font-size:12px;color:var(--mut);">Auto-proceed timer (seconds): <input id="autoSec" type="number" value="180" style="width:80px;display:inline-block;"></label>
      <button class="btn sm" onclick="fillSampleBriefs()">Load 3 Diverse Sample Ideas</button>
    </div>
    <div class="row" style="margin-top:14px;justify-content:flex-end;">
      <button class="btn" onclick="closeModal('briefModal')">Cancel</button>
      <button class="btn primary" id="startKickoffBtn" onclick="startKickoff()">🎥 Hold Director Kickoff Meeting</button>
    </div>
  </div>
</div>

<!-- AI BRAINS & FAILOVER MODAL -->
<div id="keysModal" class="modalBg">
  <div class="modalBox">
    <div class="row" style="justify-content:space-between;margin-bottom:8px;">
      <h2 style="margin:0;font-size:17px;">🔑 Multi-Brain Free AI Failover Setup (No Credit Card)</h2>
      <button class="btn sm" onclick="closeModal('keysModal')">✕</button>
    </div>
    <p class="sub" style="margin:0 0 12px;">Add free keys (Microsoft via GitHub account, Groq, Gemini — no credit card) or local Ollama (`qwen2.5-coder:1.5b` / Microsoft `phi4-mini`). Agents fail over automatically.</p>
    <div style="display:flex;flex-direction:column;gap:10px;">
      <div class="grid2">
        <div>
          <label style="font-size:12px;color:var(--mut);">1. Microsoft AI / GitHub Models Token (github.com/marketplace/models — No Card)</label>
          <input id="keyMicrosoft" type="password" placeholder="github_pat_... (free GitHub PAT)">
        </div>
        <div>
          <label style="font-size:12px;color:var(--mut);">Microsoft Model</label>
          <select id="modelMicrosoft">
            <option value="Phi-4">Microsoft Phi-4 (14B Reasoning)</option>
            <option value="Phi-4-mini-instruct">Microsoft Phi-4 Mini</option>
            <option value="Phi-3.5-mini-instruct">Microsoft Phi-3.5 Mini</option>
            <option value="MAI-DS-R1">Microsoft AI MAI-DS-R1</option>
            <option value="gpt-4o-mini">Azure GitHub GPT-4o-mini</option>
          </select>
        </div>
      </div>
      <div>
        <label style="font-size:12px;color:var(--mut);">2. Groq API Key (Free at console.groq.com — Llama 3.3 70B)</label>
        <input id="keyGroq" type="password" placeholder="gsk_... (leave blank to keep current)">
      </div>
      <div>
        <label style="font-size:12px;color:var(--mut);">3. Google Gemini API Key (Free at aistudio.google.com — Gemini 2.5 Flash)</label>
        <input id="keyGemini" type="password" placeholder="AIza... (leave blank to keep current)">
      </div>
      <div>
        <label style="font-size:12px;color:var(--mut);">4. Local Ollama Host URL (Offline laptop AI — qwen2.5-coder:1.5b or phi4-mini)</label>
        <input id="urlOllama" type="text" value="http://host.docker.internal:11434">
      </div>
      <div id="providerStatus" style="font-size:12px;color:var(--cyan);"></div>
    </div>
    <div class="row" style="margin-top:14px;justify-content:flex-end;">
      <button class="btn" onclick="testActiveBrain()">Ping Router</button>
      <button class="btn primary" onclick="saveBrainsBatch()">Save Failover Keys</button>
    </div>
  </div>
</div>

<script>
let STATE = null;
let CURRENT_PID = null;
let CURRENT_VIEW = "meeting-room";
let CURRENT_BUILD = null;
let TIMER_PAUSED = false;
let AUTO_SENT_PIDS = new Set();

const esc = (s) => String(s ?? "").replace(/[&<>"]/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;" }[c]));

function openNewBriefModal() { document.getElementById("briefModal").classList.add("open"); }
function openKeysModal() { loadProviders(); document.getElementById("keysModal").classList.add("open"); }
function closeModal(id) { document.getElementById(id).classList.remove("open"); }

function fillSampleBriefs() {
  document.getElementById("briefIdeas").value =
    "SkillSwap Arena: neighborhood skill trading marketplace with time credits, lesson booking and leaderboard\n" +
    "MediQueue: clinic patient booking calendar with appointment slots and wait-time queue\n" +
    "LeadNest: agency CRM kanban pipeline for tracking client deals and revenue conversion";
}

async function refresh() {
  STATE = await (await fetch("/api/company/state")).json();
  const projs = STATE.projects || [];
  document.getElementById("projCount").textContent = projs.length;
  if (!CURRENT_PID || !projs.find(p => p.project_id === CURRENT_PID)) {
    CURRENT_PID = projs.length ? projs[0].project_id : null;
  }
  renderSidebar();
  await renderMain();
}

function renderSidebar() {
  const projs = STATE.projects || [];
  document.getElementById("projectList").innerHTML = projs.map(p => {
    const active = p.project_id === CURRENT_PID ? "active" : "";
    const stCls = p.status === "AWAITING_FOUNDER" ? "wait" : (p.status === "BUILDING" ? "build" : "live");
    const stTxt = p.status === "AWAITING_FOUNDER" ? "Questions (" + (p.pending_questions||[]).length + ")" : (p.status === "BUILDING" ? "Building..." : "Live");
    return `<div class="projItem ${active}" onclick="selectProject('${p.project_id}')">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
        <b style="font-size:13px;">${esc(p.project_name)}</b>
        <span class="badge ${stCls}">${stTxt}</span>
      </div>
      <div style="font-size:11px;color:var(--mut);margin-top:2px;">${esc(p.squad_name)} · ${esc(p.app_mode || p.app_archetype)}</div>
    </div>`;
  }).join("") || '<div style="font-size:12px;color:var(--mut);">No active projects.</div>';

  const cur = projs.find(p => p.project_id === CURRENT_PID);
  const qCnt = cur ? (cur.pending_questions || []).length : 0;
  const chans = (STATE.channels || []).filter(c => c.kind === "channel");
  const dms = (STATE.channels || []).filter(c => c.kind === "dm");

  document.getElementById("channelList").innerHTML = chans.map(c => {
    const badge = c.id === "meeting-room" && qCnt ? `<span class="badge wait">${qCnt} Q</span>` : "";
    return `<div class="chanItem ${CURRENT_VIEW === c.id ? "active" : ""}" onclick="switchView('${c.id}')"><span>${esc(c.label)}</span>${badge}</div>`;
  }).join("");

  document.getElementById("dmList").innerHTML = dms.map(c =>
    `<div class="chanItem ${CURRENT_VIEW === c.id ? "active" : ""}" onclick="switchView('${c.id}')"><span>${esc(c.label)}</span></div>`
  ).join("");

  document.querySelectorAll("[data-view]").forEach(el => {
    el.classList.toggle("active", el.dataset.view === CURRENT_VIEW);
  });
}

function selectProject(pid) {
  CURRENT_PID = pid;
  CURRENT_BUILD = null;
  const cur = (STATE.projects || []).find(p => p.project_id === pid);
  if (cur && (cur.pending_questions || []).length) CURRENT_VIEW = "meeting-room";
  renderSidebar();
  renderMain();
}

function switchView(view) {
  CURRENT_VIEW = view;
  renderSidebar();
  renderMain();
}

async function renderMain() {
  const ws = document.getElementById("workspace");
  if (!STATE) return;
  const cur = (STATE.projects || []).find(p => p.project_id === CURRENT_PID);

  if (CURRENT_VIEW === "roster") {
    const dir = STATE.director;
    ws.innerHTML = `<div class="card">
      <h2 style="margin-top:0;">🏢 AgentOps Software Company Directory</h2>
      <div class="meetingBar" style="margin-bottom:14px;">
        <span style="font-size:24px;">${dir.avatar}</span>
        <div><b>${esc(dir.full_name)}</b> — ${esc(dir.role)}<div class="sub">Holds kickoff meetings, coordinates squads, and gathers Founder decisions</div></div>
      </div>
      <div class="grid2">` +
      STATE.departments.map(d => `<div class="qCard"><b>${d.icon} ${esc(d.name)}</b><div style="margin-top:8px;display:flex;flex-wrap:wrap;gap:6px;">` +
        d.agents.map(a => `<span class="chip">${a.avatar} <b>${esc(a.name)}</b> · ${esc(a.role)}</span>`).join("") +
      `</div></div>`).join("") + `</div></div>`;
    return;
  }

  if (!cur) {
    ws.innerHTML = `<div class="card"><h2>Welcome Founder!</h2><p class="sub">Click <b>➕ New Project Brief</b> above to start a company project with Director Marcus Vance.</p></div>`;
    return;
  }

  if (CURRENT_VIEW.startsWith("deliver:")) {
    const kind = CURRENT_VIEW.split(":")[1];
    if (kind === "research") {
      const rr = cur.research_report || {};
      const ev = cur.evaluation_report || {};
      const srcs = rr.live_sources || (cur.design_spec && cur.design_spec.live_sources) || [];
      const bk = ev.breakdown || {};
      ws.innerHTML = `<div class="grid2">
        <div class="card">
          <h2 style="margin-top:0;">🌐 Live Internet Research — ${esc(cur.project_name)}</h2>
          <p class="sub">${esc(rr.summary || (cur.design_spec && cur.design_spec.research_summary) || "Web benchmarks pulled from Wikipedia, GitHub & HackerNews.")}</p>
          ${srcs.map(s => `<div class="qCard">
            <div><span class="badge">${esc(s.source)}</span> <a href="${esc(s.url)}" target="_blank" style="color:var(--cyan);font-weight:700;">${esc(s.title)}</a></div>
            <div class="sub" style="margin-top:4px;">${esc(s.snippet)}</div>
          </div>`).join("") || '<div class="sub">No external sources captured for this build.</div>'}
        </div>
        <div class="card">
          <h2 style="margin-top:0;">🧪 QA App Uniqueness &amp; Quality Eval</h2>
          ${ev.summary ? `
            <div style="font-size:26px;font-weight:800;color:var(--ok);">${ev.overall_score}/100 (${esc(ev.grade)})</div>
            <p class="sub">${esc(ev.summary)}</p>
            ${Object.entries(bk).map(([k, v]) => `<div class="qCard"><b>${esc(k)}</b>: <span class="badge live">${v} pts</span></div>`).join("")}
          ` : '<div class="sub">Complete build in Kickoff Meeting Room to score app uniqueness &amp; test quality.</div>'}
        </div>
      </div>`;
      return;
    }
    if (cur.status !== "DONE") {
      ws.innerHTML = `<div class="card"><h3>⏳ Waiting for ${esc(cur.project_name)} to build</h3><p class="sub">Answer the team's questions in <b>🎥 Kickoff Meeting Room</b> first so the Squad knows what architecture & UI to build.</p><button class="btn primary" onclick="switchView('meeting-room')">Go to Kickoff Meeting Room</button></div>`;
      return;
    }
    if (!CURRENT_BUILD || CURRENT_BUILD.build_id !== cur.build_id) {
      CURRENT_BUILD = await (await fetch("/api/builds/" + cur.build_id)).json();
    }
    if (kind === "app") {
      ws.innerHTML = `<div class="row" style="justify-content:space-between;">
        <div><b>🚀 ${esc(cur.project_name)}</b> <span class="badge live">${esc(cur.app_mode || cur.app_archetype)}</span></div>
        <div class="row"><a class="btn sm" href="${CURRENT_BUILD.live_preview_url}" target="_blank">Open Fullscreen ↗</a><a class="btn sm primary" href="${CURRENT_BUILD.zip_download_url}">Download .zip</a></div>
      </div><iframe src="${CURRENT_BUILD.live_preview_url}"></iframe>`;
      return;
    }
    if (kind === "arch") {
      const ds = CURRENT_BUILD.design_spec || {};
      const adr = CURRENT_BUILD.files.find(f => f.path.includes("ADR"));
      const sql = CURRENT_BUILD.files.find(f => f.path.endsWith(".sql"));
      ws.innerHTML = `<div class="card">
        <h2 style="margin-top:0;">📐 ${esc(cur.project_name)} — Agent Architecture &amp; Founder Decisions</h2>
        <p class="sub">${esc(ds.architecture_summary || "")}</p>
        <div class="grid2">
          <div class="qCard"><b>Approved Founder Choices</b><pre>${esc(JSON.stringify(ds.founder_decisions || {}, null, 2))}</pre></div>
          <div class="qCard"><b>SQL Migration (001_init.sql)</b><pre>${esc(sql ? sql.content : "")}</pre></div>
        </div>
        <div class="qCard"><b>Architecture Decision Record</b><pre>${esc(adr ? adr.content : "")}</pre></div>
      </div>`;
      return;
    }
    if (kind === "biz") {
      const bp = CURRENT_BUILD.files.find(f => f.path === "docs/BUSINESS_PLAN.md");
      const pd = CURRENT_BUILD.files.find(f => f.path === "docs/PITCH_DECK.md");
      ws.innerHTML = `<div class="grid2">
        <div class="card"><h3>📈 BUSINESS_PLAN.md</h3><pre>${esc(bp ? bp.content : "")}</pre></div>
        <div class="card"><h3>🎤 PITCH_DECK.md</h3><pre>${esc(pd ? pd.content : "")}</pre></div>
      </div>`;
      return;
    }
    if (kind === "code") {
      const t = CURRENT_BUILD.test_report;
      ws.innerHTML = `<div class="card">
        <div class="row" style="justify-content:space-between;">
          <h2 style="margin:0;">💻 14 Generated Files · Pytest ${t.passed_tests}/${t.total_tests} · Grade ${esc(CURRENT_BUILD.scorecard.grade)}</h2>
          <a class="btn primary sm" href="${CURRENT_BUILD.zip_download_url}">⬇ Download Full .zip Repo</a>
        </div>
        <pre style="margin-top:10px;">${esc(t.pytest_stdout)}</pre>
        ${CURRENT_BUILD.files.map(f => `<details class="qCard"><summary><b>${esc(f.path)}</b> <span class="sub">(${f.lines_of_code} LOC — ${esc(f.description)})</span></summary><pre>${esc(f.content)}</pre></details>`).join("")}
      </div>`;
      return;
    }
  }

  // Channel or DM or Meeting Room
  const msgs = (STATE.war_room || []).filter(m => m.build_id === cur.project_id && m.channel === CURRENT_VIEW);
  const chanObj = (STATE.channels || []).find(c => c.id === CURRENT_VIEW) || { label: CURRENT_VIEW };
  const qs = cur.pending_questions || [];
  const secLeft = cur.auto_approve_deadline_ts ? Math.max(0, Math.round(cur.auto_approve_deadline_ts - Date.now() / 1000)) : 0;

  const squadBar = `<div class="meetingBar">
    <span class="chip" onclick="insertMention('Marcus')">${STATE.director.avatar} <b>Marcus</b> (Director)</span>
    ${(cur.squad || []).map(a => `<span class="chip" onclick="insertMention('${esc(a.name)}')">${a.avatar} <b>${esc(a.name)}</b> (${esc(a.role)})</span>`).join("")}
  </div>`;

  const questionsHtml = (qs.length && (CURRENT_VIEW === "meeting-room" || CURRENT_VIEW === "general")) ? `
    <div class="card" style="border-color:var(--warn);">
      <div class="row" style="justify-content:space-between;margin-bottom:8px;">
        <div>
          <h3 style="margin:0;">✋ Director &amp; Team Questions for Founder (${qs.length})</h3>
          <div class="sub">${esc(cur.director_brief)}</div>
        </div>
        ${cur.status === "AWAITING_FOUNDER" && secLeft > 0 ? `<div class="row">
          <span class="badge wait" id="timerBadge">⏱️ Auto-approve in ${secLeft}s</span>
          <button class="btn sm" onclick="TIMER_PAUSED=!TIMER_PAUSED;renderMain()">${TIMER_PAUSED ? "Resume Timer" : "Pause Timer"}</button>
        </div>` : ""}
      </div>
      ${qs.map(q => `<div class="qCard">
        <div><b>${q.avatar} ${esc(q.asked_by)} (${esc(q.asked_by_role)})</b> · <span class="badge">${esc(q.category)}</span></div>
        <div style="margin:6px 0;font-weight:600;">${esc(q.question)}</div>
        ${q.options.map(o => `<label class="optLbl ${o.is_recommended ? "recOpt" : ""}">
          <input type="radio" name="q_${esc(q.question_id)}" value="${esc(o.option_id)}" ${o.is_recommended ? "checked" : ""}>
          <div>
            <div><b>${esc(o.label)}</b> ${o.is_recommended ? '<span class="badge rec">★ RECOMMENDED</span>' : ""}</div>
            <div class="sub">${esc(o.rationale)}</div>
          </div>
        </label>`).join("")}
      </div>`).join("")}
      <div class="row" style="justify-content:flex-end;margin-top:8px;">
        <button class="btn ok" id="btnRec" onclick="submitFounderAnswers('${cur.project_id}', true)">⚡ 1-Click: Go With Team Recommendations</button>
        <button class="btn primary" id="btnApprove" onclick="submitFounderAnswers('${cur.project_id}', false)">✅ Approve Selected &amp; Build</button>
      </div>
    </div>` : "";

  const feedHtml = `<div class="card" style="flex:1;display:flex;flex-direction:column;min-height:280px;">
    <div class="row" style="justify-content:space-between;margin-bottom:10px;">
      <h3 style="margin:0;">${esc(chanObj.label)} — ${esc(cur.project_name)}</h3>
      ${cur.status === "DONE" ? `<button class="btn sm" onclick="askMidProjectQuestion('${cur.project_id}')">💡 Ask Team to Propose Next Decision</button>` : ""}
    </div>
    <div class="chatFeed" id="chatFeed">
      ${msgs.map(m => `<div class="msgRow ${m.department === "founder" ? "founder" : ""}">
        <div class="msgAv">${m.avatar || "🤖"}</div>
        <div class="msgBub">
          <div style="display:flex;justify-content:space-between;gap:8px;margin-bottom:3px;">
            <span><b>${esc(m.agent_name)}</b> <span class="sub">${esc(m.role)}${m.recipient ? " → " + esc(m.recipient) : ""}</span></span>
            ${m.artifact_badge ? `<span class="badge">${esc(m.artifact_badge)}</span>` : ""}
          </div>
          <div>${esc(m.message)}</div>
        </div>
      </div>`).join("") || '<div class="sub">No messages in this channel yet. Mention @Marcus or a squad specialist below!</div>'}
    </div>
    <div class="composer">
      <div class="row" style="gap:5px;">
        <span class="sub">@mention:</span>
        ${["Marcus","Maya","Aria","Ethan","Kai","Luna","Mia","Sam","Viktor","Olivia"].map(n =>
          `<span class="chip" onclick="insertMention('${n}')">@${n}</span>`).join("")}
      </div>
      <div class="row">
        <input id="chatInput" type="text" style="flex:1;" placeholder="Message ${esc(chanObj.label)} as Founder (e.g. '@Kai add a /export endpoint' or ask any question)..." onkeydown="if(event.key==='Enter')sendChannelMessage()">
        <button class="btn primary" id="sendMsgBtn" onclick="sendChannelMessage()">Send</button>
      </div>
    </div>
  </div>`;

  ws.innerHTML = squadBar + questionsHtml + feedHtml;
  const cf = document.getElementById("chatFeed");
  if (cf) cf.scrollTop = cf.scrollHeight;
}

function insertMention(name) {
  const inp = document.getElementById("chatInput");
  if (!inp) return;
  inp.value = "@" + name + " " + inp.value;
  inp.focus();
}

async function startKickoff() {
  const lines = document.getElementById("briefIdeas").value.split("\n").map(s => s.trim()).filter(s => s.length >= 5).slice(0, 5);
  if (!lines.length) return;
  const btn = document.getElementById("startKickoffBtn");
  btn.disabled = true; btn.textContent = "Meeting in progress...";
  const res = await fetch("/api/company/projects/kickoff", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      projects: lines.map(idea => ({ idea })),
      llm_provider: document.getElementById("brainSelect").value,
      auto_approve_seconds: parseInt(document.getElementById("autoSec").value || "180", 10),
    }),
  });
  const data = await res.json();
  btn.disabled = false; btn.textContent = "🎥 Hold Director Kickoff Meeting";
  closeModal("briefModal");
  if (data.projects && data.projects.length) {
    CURRENT_PID = data.projects[0].project_id;
    CURRENT_VIEW = "meeting-room";
  }
  await refresh();
}

async function submitFounderAnswers(pid, useRecs) {
  const cur = (STATE.projects || []).find(p => p.project_id === pid);
  const answers = {};
  if (!useRecs && cur) {
    (cur.pending_questions || []).forEach(q => {
      const sel = document.querySelector(`input[name="q_${q.question_id}"]:checked`);
      if (sel) answers[q.question_id] = sel.value;
    });
  }
  const b1 = document.getElementById("btnRec"), b2 = document.getElementById("btnApprove");
  if (b1) b1.disabled = true;
  if (b2) { b2.disabled = true; b2.textContent = "Team building app..."; }
  await fetch(`/api/company/projects/${pid}/answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      answers,
      use_recommendations: useRecs,
      llm_provider: document.getElementById("brainSelect").value,
    }),
  });
  AUTO_SENT_PIDS.add(pid);
  CURRENT_BUILD = null;
  await refresh();
}

async function askMidProjectQuestion(pid) {
  await fetch(`/api/company/projects/${pid}/ask-question`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic: "Next feature or export capability", llm_provider: document.getElementById("brainSelect").value }),
  });
  CURRENT_VIEW = "meeting-room";
  await refresh();
}

async function sendChannelMessage() {
  const inp = document.getElementById("chatInput");
  const msg = (inp ? inp.value : "").trim();
  if (msg.length < 2) return;
  document.getElementById("sendMsgBtn").disabled = true;
  await fetch("/api/company/war-room/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      build_id: CURRENT_PID,
      message: msg,
      channel: CURRENT_VIEW.startsWith("deliver:") ? "general" : CURRENT_VIEW,
      llm_provider: document.getElementById("brainSelect").value,
    }),
  });
  if (inp) inp.value = "";
  CURRENT_BUILD = null;
  document.getElementById("sendMsgBtn").disabled = false;
  await refresh();
}

async function loadProviders() {
  const data = await (await fetch("/api/llm/providers")).json();
  const ready = data.providers.filter(p => p.configured).map(p => p.provider_id);
  document.getElementById("providerStatus").textContent = "Ready providers in failover pool: " + ready.join(", ");
}

async function saveBrainsBatch() {
  const configs = [
    { provider_id: "microsoft-github", model_name: document.getElementById("modelMicrosoft").value, api_key: document.getElementById("keyMicrosoft").value },
    { provider_id: "groq-cloud", model_name: "llama-3.3-70b-versatile", api_key: document.getElementById("keyGroq").value },
    { provider_id: "google-gemini", model_name: "gemini-2.5-flash", api_key: document.getElementById("keyGemini").value },
    { provider_id: "ollama-local", model_name: "qwen2.5-coder:1.5b", base_url: document.getElementById("urlOllama").value },
  ];
  await fetch("/api/llm/configure-batch", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ configs }),
  });
  await loadProviders();
  closeModal("keysModal");
}

async function testActiveBrain() {
  const r = await (await fetch("/api/llm/test", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ provider_id: document.getElementById("brainSelect").value }),
  })).json();
  document.getElementById("providerStatus").textContent =
    `Used: ${r.provider_used} (${r.model_used}) · Tried: ${(r.failover_chain_tried||[]).join(" → ")} · ${r.fallback_reason || "LIVE OK"}`;
}

async function importZip(input) {
  const f = input.files[0]; if (!f) return;
  const r = await fetch("/api/builds/import-zip?project_name=" + encodeURIComponent(f.name.replace(/\.zip$/, "")), {
    method: "POST", headers: { "Content-Type": "application/zip" }, body: await f.arrayBuffer(),
  });
  if (r.ok) {
    const b = await r.json();
    CURRENT_PID = b.build_id;
    CURRENT_VIEW = "deliver:code";
  }
  await refresh();
}

// Auto-approve countdown tick + periodic state sync
setInterval(() => {
  if (!STATE || TIMER_PAUSED) return;
  const cur = (STATE.projects || []).find(p => p.project_id === CURRENT_PID);
  if (cur && cur.status === "AWAITING_FOUNDER" && cur.auto_approve_deadline_ts > 0) {
    const left = Math.max(0, Math.round(cur.auto_approve_deadline_ts - Date.now() / 1000));
    const el = document.getElementById("timerBadge");
    if (el) el.textContent = `⏱️ Auto-approve in ${left}s`;
    if (left === 0 && !AUTO_SENT_PIDS.has(cur.project_id)) {
      submitFounderAnswers(cur.project_id, true);
    }
  }
}, 1000);

setInterval(() => {
  if (!document.querySelector(".modalBg.open") && document.activeElement?.id !== "chatInput") refresh();
}, 7000);

refresh();
</script>
</body>
</html>
"""
