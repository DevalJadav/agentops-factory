"""Simple 3-view CEO Command Center for the AgentOps virtual software company."""

from __future__ import annotations


def render_factory_ide() -> str:
    """Return the single-page CEO Command Center (Projects & Team, War-Room, Live App)."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>AgentOps Enterprise Software Factory — CEO Command Center</title>
<style>
  :root { --bg:#0b1020; --card:#131a2e; --line:#243052; --txt:#e6e9f2; --mut:#8b95b3; --acc:#6366f1; --ok:#22c55e; --warn:#f59e0b; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:Inter,system-ui,Segoe UI,Arial,sans-serif; background:var(--bg); color:var(--txt); }
  header { display:flex; align-items:center; gap:16px; padding:14px 22px; border-bottom:1px solid var(--line); }
  header h1 { font-size:18px; margin:0; }
  header .sub { color:var(--mut); font-size:13px; }
  nav { display:flex; gap:8px; margin-left:auto; }
  nav button, .btn { background:var(--card); color:var(--txt); border:1px solid var(--line); padding:8px 14px; border-radius:8px; cursor:pointer; font-size:13px; }
  nav button.active, .btn.primary { background:var(--acc); border-color:var(--acc); }
  .btn:disabled { opacity:.5; cursor:wait; }
  main { padding:20px 22px; }
  .view { display:none; } .view.active { display:block; }
  .grid { display:grid; gap:14px; }
  .g2 { grid-template-columns: 1.3fr 1fr; } .g3 { grid-template-columns: repeat(3,1fr); }
  .card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:16px; }
  .card h2 { font-size:15px; margin:0 0 10px; }
  textarea, input, select { width:100%; background:#0e1427; color:var(--txt); border:1px solid var(--line); border-radius:8px; padding:9px; font-size:13px; }
  .row { display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-top:8px; }
  .muted { color:var(--mut); font-size:12px; }
  .pill { display:inline-block; padding:2px 8px; border-radius:999px; background:#1e2748; font-size:11px; margin:2px; }
  .ok { color:var(--ok); } .warn { color:var(--warn); }
  .proj { border:1px solid var(--line); border-radius:10px; padding:12px; margin-bottom:10px; }
  .proj h3 { margin:0 0 4px; font-size:14px; }
  .dept { margin-bottom:10px; } .dept b { font-size:13px; }
  .agent { display:inline-block; font-size:12px; background:#0e1427; border:1px solid var(--line); border-radius:8px; padding:4px 8px; margin:3px; }
  .agent.busy { border-color:var(--ok); box-shadow:0 0 6px rgba(34,197,94,.4); }
  #chat { height:58vh; overflow:auto; padding-right:6px; }
  .msg { display:flex; gap:10px; margin-bottom:10px; } .msg .av { font-size:22px; }
  .msg .bub { background:#0e1427; border:1px solid var(--line); border-radius:10px; padding:8px 11px; flex:1; }
  .msg.founder .bub { border-color:var(--acc); }
  iframe { width:100%; height:62vh; border:1px solid var(--line); border-radius:10px; background:#fff; }
  pre { background:#0e1427; border:1px solid var(--line); border-radius:10px; padding:12px; white-space:pre-wrap; max-height:62vh; overflow:auto; font-size:12px; }
  @media (max-width: 900px) { .g2, .g3 { grid-template-columns:1fr; } }
</style>
</head>
<body>
<header>
  <div>
    <h1>🏢 AgentOps Enterprise Software Factory</h1>
    <div class="sub">Your AI software company · 6 departments · 24 agents · many projects in parallel · free AI only (no card)</div>
  </div>
  <nav>
    <button class="active" data-v="v1">1 · Projects &amp; Team</button>
    <button data-v="v2">2 · War-Room</button>
    <button data-v="v3">3 · Live App &amp; Docs</button>
  </nav>
</header>
<main>
  <!-- VIEW 1 -->
  <section id="v1" class="view active">
    <div class="grid g2">
      <div class="card">
        <h2>🚀 Start new projects</h2>
        <div class="muted">Write one idea per line (max 5). Every line becomes a project, and they all run at the same time.</div>
        <textarea id="ideas" rows="5" placeholder="Online plant shop with cart and orders&#10;CRM kanban board for a small agency&#10;Quiz game with a leaderboard"></textarea>
        <div class="row">
          <label class="muted" style="width:auto">AI brain:</label>
          <select id="brain" style="width:auto">
            <option value="pollinations-free">Pollinations (free, no key, no card)</option>
            <option value="ollama-local">Local Qwen2.5-Coder 1.5B (Ollama)</option>
            <option value="groq-cloud">Groq (free key with email only)</option>
            <option value="google-gemini">Gemini (free key with email only)</option>
            <option value="local-ast-synthesizer">Offline built-in engine</option>
          </select>
          <button class="btn primary" id="launchBtn" onclick="launch()">Launch projects</button>
          <button class="btn" onclick="sample()">Try 3 sample ideas</button>
          <label class="btn">Import .zip<input type="file" accept=".zip" id="zipIn" style="display:none" onchange="importZip(this)"></label>
        </div>
        <div id="launchMsg" class="muted" style="margin-top:8px"></div>
      </div>
      <div class="card">
        <h2>📊 Company at a glance</h2>
        <div id="kpis" class="grid g3"></div>
        <div class="muted" style="margin-top:8px">Everything is saved in SQLite (<a href="/api/database/overview" style="color:#a5b4fc">/api/database/overview</a>).</div>
      </div>
    </div>
    <div class="grid g2" style="margin-top:14px">
      <div class="card"><h2>📁 Projects</h2><div id="projects"></div></div>
      <div class="card"><h2>👥 Team: 6 departments, 24 agents</h2><div id="team"></div></div>
    </div>
  </section>

  <!-- VIEW 2 -->
  <section id="v2" class="view">
    <div class="card">
      <div class="row" style="margin-top:0">
        <h2 style="margin:0">💬 Team War-Room</h2>
        <select id="chatProj" style="width:auto;margin-left:auto" onchange="loadChat()"></select>
      </div>
      <div id="chat" style="margin-top:10px"></div>
      <div class="row">
        <input id="founderMsg" placeholder="Message the team as founder, e.g. 'add a /export endpoint' or 'what's the status?'" onkeydown="if(event.key==='Enter')sendChat()" style="flex:1">
        <button class="btn primary" id="chatBtn" onclick="sendChat()">Send</button>
      </div>
    </div>
  </section>

  <!-- VIEW 3 -->
  <section id="v3" class="view">
    <div class="row" style="margin-top:0;margin-bottom:10px">
      <select id="appProj" style="width:auto" onchange="openApp(this.value)"></select>
      <button class="btn" onclick="showDoc('app')">Live app</button>
      <button class="btn" onclick="showDoc('docs/BUSINESS_PLAN.md')">Business plan</button>
      <button class="btn" onclick="showDoc('docs/PITCH_DECK.md')">Pitch deck</button>
      <button class="btn" onclick="showDoc('code')">Code</button>
      <button class="btn" onclick="showDoc('tests')">Test results</button>
      <a class="btn" id="zipLink" href="#">Download .zip</a>
    </div>
    <div id="appArea"></div>
  </section>
</main>
<script>
let STATE = null, CURRENT = null, BUILD = null;
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

document.querySelectorAll('nav button').forEach(b => b.onclick = () => show(b.dataset.v));
function show(v) {
  document.querySelectorAll('nav button').forEach(x => x.classList.toggle('active', x.dataset.v === v));
  document.querySelectorAll('.view').forEach(x => x.classList.toggle('active', x.id === v));
  if (v === 'v2') loadChat();
  if (v === 'v3' && CURRENT) openApp(CURRENT);
}

async function refresh() {
  STATE = await (await fetch('/api/company/state')).json();
  const p = STATE.projects, running = STATE.jobs.filter(j => j.status === 'RUNNING').length;
  $('kpis').innerHTML = [
    ['Projects', p.length], ['Running now', running], ['Agents', STATE.total_agents],
  ].map(([k, v]) => `<div class="card" style="padding:10px"><div class="muted">${k}</div><div style="font-size:22px">${v}</div></div>`).join('');
  const busy = new Set();
  STATE.jobs.filter(j => j.status === 'RUNNING').forEach(() => {});
  $('projects').innerHTML = (STATE.jobs.filter(j => j.status === 'RUNNING').map(j =>
    `<div class="proj"><h3>⏳ ${esc(j.project_name)}</h3><span class="warn">Team is building…</span> <span class="pill">${esc(j.archetype)}</span></div>`).join('')) +
    p.map(x => {
      (x.squad || []).forEach(a => busy.add(a.agent_id));
      return `<div class="proj"><h3>${esc(x.project_name)}</h3>
      <div class="muted">${esc(x.tagline)}</div>
      <div><span class="pill">${esc(x.app_archetype)}</span><span class="pill">${x.files} files</span>
      <span class="pill ${x.tests_passed === x.tests_total ? 'ok' : 'warn'}">tests ${x.tests_passed}/${x.tests_total}</span><span class="pill">grade ${esc(x.grade)}</span></div>
      <div class="muted">Squad: ${(x.squad || []).map(a => esc(a.avatar + ' ' + a.name)).join(', ') || '—'}</div>
      <div class="row"><button class="btn primary" onclick="CURRENT='${x.build_id}';show('v3')">Open live app</button>
      <button class="btn" onclick="CURRENT='${x.build_id}';show('v2')">War-Room</button>
      <a class="btn" href="${x.zip_download_url}">.zip</a></div></div>`;
    }).join('') || '<div class="muted">No projects yet.</div>';
  $('team').innerHTML = STATE.departments.map(d => `<div class="dept"><b>${d.icon} ${esc(d.name)}</b><br>` +
    d.agents.map(a => `<span class="agent ${busy.has(a.agent_id) ? 'busy' : ''}" title="${esc(a.role)}">${a.avatar} ${esc(a.name)} · <span class="muted">${esc(a.role)}</span></span>`).join('') + '</div>').join('');
  const opts = p.map(x => `<option value="${x.build_id}">${esc(x.project_name)}</option>`).join('');
  $('chatProj').innerHTML = '<option value="">All projects</option>' + opts;
  $('appProj').innerHTML = opts;
  if (!CURRENT && p.length) CURRENT = p[0].build_id;
  if (CURRENT) { $('chatProj').value = CURRENT; $('appProj').value = CURRENT; }
}

function sample() {
  $('ideas').value = 'Online plant shop with cart and orders\\nCRM kanban board for a small design agency\\nQuiz game arena with a global leaderboard';
}

async function launch() {
  const lines = $('ideas').value.split('\\n').map(s => s.trim()).filter(s => s.length >= 5).slice(0, 5);
  if (!lines.length) { $('launchMsg').textContent = 'Write at least one idea (5+ characters).'; return; }
  $('launchBtn').disabled = true;
  $('launchMsg').textContent = `Launching ${lines.length} project(s) in parallel…`;
  const res = await fetch('/api/company/launch-batch', { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ projects: lines.map(idea => ({ idea })), llm_provider: $('brain').value, run_async: true }) });
  const data = await res.json();
  $('launchMsg').textContent = res.ok ? `Started ${data.tickets.length} project(s). Watch them below or in the War-Room.` : 'Error: ' + JSON.stringify(data.detail);
  $('launchBtn').disabled = false;
  refresh();
}

async function importZip(input) {
  const f = input.files[0]; if (!f) return;
  const r = await fetch('/api/builds/import-zip?project_name=' + encodeURIComponent(f.name.replace(/\\.zip$/, '')), {
    method: 'POST', headers: { 'Content-Type': 'application/zip' }, body: await f.arrayBuffer() });
  $('launchMsg').textContent = r.ok ? 'Imported ' + f.name : 'Import failed';
  refresh();
}

async function loadChat() {
  const bid = $('chatProj').value;
  CURRENT = bid || CURRENT;
  const msgs = STATE ? STATE.war_room.filter(m => !bid || m.build_id === bid) : [];
  renderChat(msgs);
}
function renderChat(msgs) {
  $('chat').innerHTML = msgs.map(m => `<div class="msg ${m.department === 'founder' ? 'founder' : ''}"><div class="av">${m.avatar}</div>
    <div class="bub"><b>${esc(m.agent_name)}</b> <span class="muted">${esc(m.role)} · ${esc(m.project_name)}</span>
    ${m.artifact_badge ? `<span class="pill">${esc(m.artifact_badge)}</span>` : ''}<div>${esc(m.message)}</div></div></div>`).join('') || '<div class="muted">No messages yet.</div>';
  $('chat').scrollTop = 1e9;
}
async function sendChat() {
  const message = $('founderMsg').value.trim(); if (message.length < 2) return;
  $('chatBtn').disabled = true;
  const r = await fetch('/api/company/war-room/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ build_id: $('chatProj').value || null, message, llm_provider: $('brain').value }) });
  const d = await r.json();
  $('founderMsg').value = ''; $('chatBtn').disabled = false;
  if (r.ok) renderChat(d.messages);
  refresh();
}

async function openApp(bid) {
  CURRENT = bid; $('appProj').value = bid;
  BUILD = await (await fetch('/api/builds/' + bid)).json();
  $('zipLink').href = BUILD.zip_download_url;
  showDoc('app');
}
function showDoc(kind) {
  if (!BUILD) { $('appArea').innerHTML = '<div class="muted">Pick a project.</div>'; return; }
  if (kind === 'app') { $('appArea').innerHTML = `<iframe src="${BUILD.live_preview_url}"></iframe>`; return; }
  if (kind === 'tests') { const t = BUILD.test_report; $('appArea').innerHTML = `<pre>pytest: ${t.passed_tests}/${t.total_tests} passed · ruff clean: ${t.ruff_clean}\\n\\n${esc(t.pytest_stdout)}</pre>`; return; }
  if (kind === 'code') {
    $('appArea').innerHTML = BUILD.files.map(f => `<details class="card" style="margin-bottom:8px"><summary>${esc(f.path)} <span class="muted">(${f.lines_of_code} lines)</span></summary><pre>${esc(f.content)}</pre></details>`).join('');
    return;
  }
  const f = BUILD.files.find(x => x.path === kind);
  $('appArea').innerHTML = `<pre>${esc(f ? f.content : 'Not available for this project.')}</pre>`;
}

refresh();
setInterval(() => { refresh().then(() => { if ($('v2').classList.contains('active')) loadChat(); }); }, 5000);
</script>
</body>
</html>
"""
