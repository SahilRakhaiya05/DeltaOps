/* DeltaOps — enterprise change remediation console */

const API = "";

const LIFECYCLE_STEPS = [
  "Intake — parse change notification and detect policy domain",
  "Understand — extract enforceable obligations and deadlines",
  "Impact — map to Orchestrator automations and risk score",
  "Plan — generate remediation plan and patch targets",
  "Patch — apply rule pack updates via coding agents",
  "Validate — run domain regression test suite",
  "Govern — route to Action Center if human review required",
  "Deploy — stage assets to Orchestrator",
  "Audit — generate compliance evidence pack",
];

const VIEW_ALIASES = {
  home: "overview",
  workspace: "cases",
  codex: "agents",
};

let allCases = [];
let allDomains = [];
let domainBreakdown = [];
let productStatus = null;
let activeCaseId = null;
let activeWorkspace = null;
let activeDomainFilter = "all";
let selectedStageIndex = 0;
let activeTab = "policy";

/* ── API ─────────────────────────────────────────────────── */
async function api(path, opts = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...opts,
  });
  const text = await res.text();
  if (!res.ok) {
    let msg = text || `Request failed (${res.status})`;
    try {
      const j = JSON.parse(text);
      msg = j.detail || j.message || msg;
      if (Array.isArray(msg)) msg = msg.map(e => e.msg || e).join("; ");
    } catch (_) { /* keep raw */ }
    throw new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
  }
  return text ? JSON.parse(text) : {};
}

function toast(msg, type = "info") {
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = msg;
  document.getElementById("toast-container").appendChild(el);
  setTimeout(() => el.remove(), 4500);
}

function showLoading(show, msg = "Processing…") {
  document.getElementById("overlay").classList.toggle("hidden", !show);
  const m = document.getElementById("overlay-msg");
  if (m) m.textContent = msg;
}

function esc(s) {
  return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

/* ── Badges ──────────────────────────────────────────────── */
function riskClass(level) {
  const l = (level || "").toLowerCase();
  if (l === "critical" || l === "high") return "badge-critical";
  if (l === "medium") return "badge-warn";
  if (l === "low") return "badge-ok";
  return "badge-neutral";
}

function statusClass(status) {
  if (!status) return "badge-neutral";
  if (["Closed", "Staged", "Deployed", "AuditGenerated"].includes(status)) return "badge-ok";
  if (["HumanReviewRequired", "ValidationFailed", "Escalated"].includes(status)) return "badge-warn";
  if (["Rejected", "StageFailed"].includes(status)) return "badge-critical";
  if (["ValidationPassed", "ValidationRunning", "ImpactMapped", "PatchGenerated", "IntakeParsed"].includes(status)) return "badge-info";
  return "badge-neutral";
}

function statusLabel(status) {
  const map = {
    HumanReviewRequired: "Awaiting review",
    Closed: "Closed",
    Rejected: "Rejected",
    Escalated: "Escalated",
    Staged: "Staged",
    ValidationPassed: "Validated",
    ValidationFailed: "Validation failed",
    StageFailed: "Deploy blocked",
    AuditGenerated: "Audit complete",
    ImpactMapped: "Impact mapped",
  };
  return map[status] || status || "—";
}

function badge(text, cls) {
  return `<span class="badge ${cls}">${esc(text)}</span>`;
}
function riskBadge(level) { return badge(level || "—", riskClass(level)); }
function statusBadge(status) { return badge(statusLabel(status), statusClass(status)); }

function domainById(id) { return allDomains.find(d => d.id === id) || {}; }
function domainAccent(d) { return (d?.theme?.color) || "#FA4616"; }

/* ── Navigation ──────────────────────────────────────────── */
function navigate(name) {
  const view = VIEW_ALIASES[name] || name;
  document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
  document.querySelectorAll(".nav-item").forEach(b => b.classList.remove("active"));
  document.getElementById(`${view}-view`)?.classList.add("active");
  document.querySelector(`[data-view="${view}"]`)?.classList.add("active");
  location.hash = view;

  if (view === "overview") loadOverview();
  if (view === "cases") loadCasesShell();
  if (view === "domains") loadDomainsTable();
  if (view === "agents") loadAgents();
  if (view === "platform") loadPlatform();
  if (view === "intake") loadIntakeForm();
}

function showView(name) { navigate(name); }

/* ── Data ────────────────────────────────────────────────── */
async function refreshData() {
  const [stats, cases, breakdown, activity, status] = await Promise.all([
    api("/api/dashboard/stats"),
    api("/api/cases"),
    api("/api/dashboard/domain-breakdown"),
    api("/api/dashboard/activity"),
    api("/api/product/status"),
  ]);
  allCases = cases;
  domainBreakdown = breakdown;
  productStatus = status;
  return { stats, cases, breakdown, activity, status };
}

/* ── Overview ────────────────────────────────────────────── */
async function loadOverview() {
  const { stats, activity } = await refreshData();
  renderTopbar(stats);
  renderStatCards(stats);
  renderHeroStats(stats);
  renderDomainGrid();
  renderCaseTable(allCases.slice(0, 25));
  renderActivity(activity.slice(0, 15));
}

function renderTopbar(stats) {
  const el = document.getElementById("topbar-stats");
  if (el) {
    el.innerHTML = [
      `<span class="stat-pill"><strong>${stats.open_cases}</strong> open</span>`,
      `<span class="stat-pill"><strong>${stats.high_risk_pending}</strong> review</span>`,
    ].join("");
  }
}

function renderStatCards(stats) {
  const el = document.getElementById("stat-cards");
  if (!el) return;
  el.innerHTML = [
    { label: "Total cases", value: stats.total_cases, sub: "All Maestro cases" },
    { label: "Open", value: stats.open_cases, sub: "Active remediation", accent: true },
    { label: "Awaiting review", value: stats.high_risk_pending, sub: "Action Center queue" },
    { label: "Staged", value: stats.auto_staged, sub: "Orchestrator staging" },
  ].map(c => `
    <div class="stat-card${c.accent ? " accent" : ""}">
      <div class="label">${c.label}</div>
      <div class="value">${c.value}</div>
      <div class="sub">${c.sub}</div>
    </div>`).join("");
}

function renderHeroStats(stats) {
  const sb = document.getElementById("status-bar");
  if (!sb) return;
  sb.innerHTML = [
    `<span><strong>${productStatus?.domains_active || 8}</strong> policy domains active</span>`,
    `<span class="sep">·</span>`,
    `<span><strong>${stats.failed_validations || 0}</strong> validation failures</span>`,
    `<span class="sep">·</span>`,
    `<span>Maestro 9-stage lifecycle</span>`,
  ].join("");
}

function renderDomainGrid() {
  const el = document.getElementById("domain-grid");
  if (!el) return;
  el.innerHTML = allDomains.map(d => {
    const br = domainBreakdown.find(b => b.id === d.id) || {};
    const accent = domainAccent(d);
    return `<div class="domain-card" style="--card-accent:${accent}" onclick="openDomainCases('${d.id}')">
      <div class="domain-card-name">${esc(d.display_name)}</div>
      <div class="domain-card-bot">${esc(d.primary_bot)}</div>
      <div class="domain-card-meta">${br.total || 0} cases · ${br.open || 0} open${br.pending_review ? ` · ${br.pending_review} in review` : ""}</div>
      <button class="domain-card-btn" onclick="event.stopPropagation();submitDomainChange('${d.id}')">Submit change →</button>
    </div>`;
  }).join("");
}

function renderCaseTable(cases) {
  const tbody = document.getElementById("home-case-tbody");
  if (!tbody) return;
  if (!cases.length) {
    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;padding:32px;color:var(--uip-gray-400)">No cases — submit a policy change to begin</td></tr>`;
    return;
  }
  tbody.innerHTML = cases.map(c => {
    const d = domainById(c.domain);
    const upd = (c.updated_at || "").slice(0, 16).replace("T", " ");
    return `<tr onclick="openCase('${c.case_id}')">
      <td class="mono">${esc(c.case_id)}</td>
      <td>${esc(d.display_name || c.domain)}</td>
      <td style="max-width:260px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(c.title)}</td>
      <td>${riskBadge(c.risk_level)}</td>
      <td>${statusBadge(c.status)}</td>
      <td style="color:var(--uip-gray-400)">${esc(c.owner)}</td>
      <td class="mono">${upd}</td>
    </tr>`;
  }).join("");
}

function renderActivity(activity) {
  const el = document.getElementById("home-activity");
  if (!el) return;
  if (!activity.length) {
    el.innerHTML = `<p class="muted" style="padding:16px;font-size:13px">Activity stream populates as cases process</p>`;
    return;
  }
  el.innerHTML = activity.map(a => {
    const live = ["ValidationRunning", "ImpactMapped", "PatchGenerated"].includes(a.status);
    const time = (a.timestamp || "").slice(0, 16).replace("T", " ");
    return `<div class="activity-item" onclick="openCase('${a.case_id}')">
      <div class="activity-dot${live ? " live" : ""}"></div>
      <div>
        <div class="activity-time">${time}</div>
        <div class="activity-case">${esc(a.case_id)} · ${esc(a.stage)}</div>
        <div class="activity-msg">${esc(a.message)}</div>
      </div>
    </div>`;
  }).join("");
}

/* ── Cases workspace ─────────────────────────────────────── */
async function loadCasesShell() {
  const { stats, cases } = await refreshData();
  renderTopbar(stats);
  renderDomainChips();
  renderCaseQueue();
  if (activeCaseId && cases.find(c => c.case_id === activeCaseId)) {
    await selectCase(activeCaseId);
  } else if (cases.length) {
    const review = cases.find(c => c.status === "HumanReviewRequired");
    await selectCase((review || cases[0]).case_id);
  }
}

function renderDomainChips() {
  const el = document.getElementById("domain-filters");
  if (!el) return;
  const chips = [`<button class="chip ${activeDomainFilter === "all" ? "active" : ""}" onclick="setDomainFilter('all')">All</button>`];
  allDomains.forEach(d => {
    const n = domainBreakdown.find(b => b.id === d.id)?.open || 0;
    chips.push(`<button class="chip ${activeDomainFilter === d.id ? "active" : ""}" onclick="setDomainFilter('${d.id}')">${esc(d.display_name)}${n ? ` (${n})` : ""}</button>`);
  });
  el.innerHTML = chips.join("");
}

function setDomainFilter(id) {
  activeDomainFilter = id;
  renderDomainChips();
  renderCaseQueue();
}

function renderCaseQueue() {
  const q = (document.getElementById("case-search")?.value || "").toLowerCase();
  let list = allCases;
  if (activeDomainFilter !== "all") list = list.filter(c => c.domain === activeDomainFilter);
  if (q) list = list.filter(c => (c.case_id || "").toLowerCase().includes(q) || (c.title || "").toLowerCase().includes(q));

  const el = document.getElementById("case-queue");
  if (!el) return;
  if (!list.length) {
    el.innerHTML = `<p class="muted" style="padding:16px;font-size:12px">No matching cases</p>`;
    return;
  }
  el.innerHTML = list.map(c => `
    <div class="case-row ${c.case_id === activeCaseId ? "active" : ""}" onclick="selectCase('${c.case_id}')">
      <div class="case-row-id">${esc(c.case_id)}</div>
      <div class="case-row-title">${esc(c.title || "Untitled")}</div>
      <div class="case-row-meta">${riskBadge(c.risk_level)} ${statusBadge(c.status)}</div>
    </div>`).join("");
}

function openCase(caseId) { navigate("cases"); selectCase(caseId); }

async function selectCase(caseId) {
  activeCaseId = caseId;
  showLoading(true, "Loading case workspace…");
  try {
    activeWorkspace = await api(`/api/cases/${caseId}/workspace`);
    selectedStageIndex = activeWorkspace.pipeline?.active_index ?? 0;
    document.getElementById("workspace-empty")?.classList.add("hidden");
    document.getElementById("workspace-content")?.classList.remove("hidden");
    renderCaseHeader();
    renderPipeline();
    renderStageDetail();
    renderWorkspaceTab();
    renderCaseActions();
    renderCaseQueue();
  } catch (e) {
    toast(e.message, "error");
  } finally {
    showLoading(false);
  }
}

function renderCaseHeader() {
  const c = activeWorkspace.case;
  const d = activeWorkspace.domain || {};
  const el = document.getElementById("case-header");
  if (!el) return;
  el.classList.remove("hidden");
  const rl = (c.risk_level || "").toLowerCase();
  const upd = (c.updated_at || "").slice(0, 16).replace("T", " ");
  el.innerHTML = `
    <div>
      <div class="case-domain">${esc(d.display_name)} · ${esc(d.department || "")}</div>
      <div class="case-title">${esc(c.title)}</div>
      <div class="case-meta">
        <span class="mono">${esc(c.case_id)}</span><span>·</span>
        <span>${esc(c.owner)}</span><span>·</span>
        <span>${c.deadline || "No deadline"}</span><span>·</span>
        ${statusBadge(c.status)}<span>·</span>
        <span class="muted">Updated ${upd}</span>
      </div>
    </div>
    <div class="risk-block">
      <div class="risk-num ${rl}">${c.risk_score ?? "—"}</div>
      ${riskBadge(c.risk_level)}
    </div>`;
}

function renderPipeline() {
  const pipe = activeWorkspace.pipeline;
  const el = document.getElementById("pipeline-stages");
  if (!el || !pipe) return;
  el.innerHTML = pipe.stages.map((s, i) => {
    const parts = [];
    if (i > 0) parts.push(`<div class="p-sep"></div>`);
    parts.push(`<div class="p-stage ${s.state || "pending"}${i === selectedStageIndex ? " selected" : ""}" onclick="selectStage(${i})">
      <div class="p-num">${i + 1}</div><div class="p-name">${esc(s.name)}</div></div>`);
    return parts.join("");
  }).join("");
}

function selectStage(i) { selectedStageIndex = i; renderPipeline(); renderStageDetail(); }

function renderStageDetail() {
  const pipe = activeWorkspace.pipeline;
  if (!pipe?.stages) return;
  const stage = pipe.stages[selectedStageIndex];
  if (!stage) return;
  const p = stage.payload || {};
  const el = document.getElementById("stage-detail");
  if (!el) return;
  let body = "";

  if (stage.id === "intake") {
    body = `<div class="info-grid">${[["Summary", p.summary], ["Priority", `${p.priority || "—"} · ${p.source || "—"}`], ["Owner", p.owner], ["Deadline", p.deadline || "None"]]
      .map(([h, v]) => `<div class="info-cell"><h5>${h}</h5><p>${esc(v)}</p></div>`).join("")}</div>`;
  } else if (stage.id === "understand") {
    body = (p.obligations || []).map(o =>
      `<div class="obligation-row"><div><span class="obl-id">${esc(o.id)}</span>${esc(o.text)}</div>${riskBadge(o.severity)}</div>`
    ).join("") || `<p class="muted">No obligations extracted</p>`;
  } else if (stage.id === "impact") {
    body = `<div style="margin-bottom:8px">Risk <strong class="mono">${p.risk_score ?? "—"}</strong> ${riskBadge(p.risk_level)}</div>
      <div>${(p.keywords || []).map(k => `<span class="kw-pill">${esc(k)}</span>`).join("")}</div>
      ${(p.automations || []).map(a => `<div class="bot-row"><div><strong>${esc(a.name)}</strong><br><small class="muted">${esc(a.impact_reason)}</small></div>${riskBadge(a.risk_level)}</div>`).join("")}`;
  } else if (stage.id === "plan") {
    body = `<p><strong>${esc(p.type)}</strong></p>${(p.files || []).map(f => `<span class="kw-pill">${esc(f)}</span>`).join(" ")}`;
  } else if (stage.id === "patch") {
    body = `<div class="policy-block">${esc(p.summary_preview || "Patch applied to rule pack")}</div>`;
  } else if (stage.id === "validate") {
    body = `${statusBadge(p.status)} <span class="mono">${p.passed ?? 0}/${p.total ?? 0}</span>
      ${(p.scenarios || []).map(s => `<div class="test-row"><span>${esc(s.name)}</span>${badge(s.passed ? "PASS" : "FAIL", s.passed ? "badge-ok" : "badge-critical")}</div>`).join("")}`;
  } else if (stage.id === "govern") {
    body = `<p class="mono">${esc(p.route)}</p><p class="muted">${esc(p.reason)}</p>`;
  } else if (stage.id === "deploy") {
    body = p.status ? `${statusBadge(p.status)} <span class="mono">${esc(p.environment || "Staging")}</span>` : `<p class="muted">Pending approval</p>`;
  } else if (stage.id === "audit") {
    body = `<div class="policy-block">${esc((p.patch_summary || "").slice(0, 600))}</div>`;
  }

  el.innerHTML = `<h4>${esc(stage.name)} <span class="muted" style="font-weight:400">— ${esc(stage.agent)}</span></h4>${body}`;
}

function renderWorkspaceTab() {
  const c = activeWorkspace.case;
  document.querySelectorAll("#workspace-tabs .tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === activeTab));
  let html = "";
  if (activeTab === "policy") html = `<div class="policy-block">${esc(c.raw_policy_text)}</div>`;
  else if (activeTab === "obligations") {
    html = (c.obligations?.obligations || []).map(o =>
      `<div class="obligation-row"><div><span class="obl-id">${esc(o.id)}</span>${esc(o.text)}</div>${riskBadge(o.severity)}</div>`
    ).join("") || `<p class="muted">No obligations</p>`;
  } else if (activeTab === "impact") {
    html = (c.impact?.impacted_automations || []).map(a =>
      `<div class="bot-row"><div><strong>${esc(a.name)}</strong> · ${esc(a.owner)}<br><small class="muted">${esc(a.impact_reason)}</small></div>${riskBadge(a.risk_level)}</div>`
    ).join("") || `<p class="muted">No impacted automations</p>`;
  } else if (activeTab === "validation") {
    const v = c.validation || {};
    html = `${statusBadge(v.status)} <span class="mono">${v.passed ?? 0}/${v.total ?? 0}</span>
      ${(v.scenarios || []).map(s => `<div class="test-row"><span>${esc(s.name)}</span>${badge(s.passed ? "PASS" : "FAIL", s.passed ? "badge-ok" : "badge-critical")}</div>`).join("")}`;
  } else if (activeTab === "history") {
    html = (c.history || []).map(h =>
      `<div class="history-item"><div class="time">${(h.timestamp || "").slice(0, 19).replace("T", " ")}</div>
        <div><strong>${esc(h.stage)}</strong> → <span class="mono">${esc(h.status)}</span><br><span class="muted">${esc(h.message)}</span></div></div>`
    ).join("");
  }
  document.getElementById("workspace-tab-content").innerHTML = html;
}

function renderCaseActions() {
  const ws = activeWorkspace;
  const el = document.getElementById("case-actions");
  if (!el) return;
  el.innerHTML = (ws.actions || []).map(a => {
    const cls = { primary: "btn-primary", danger: "btn-danger" }[a.type] || "btn-outline";
    const fn = { approve: `openReviewModal('${ws.case.case_id}')`, reject: `submitReview('${ws.case.case_id}','Rejected')`, escalate: `submitReview('${ws.case.case_id}','Escalated')`, codex: `validateCase('${ws.case.case_id}')` }[a.id] || "";
    return `<button class="btn ${cls}" onclick="${fn}">${esc(a.label)}</button>`;
  }).join("") || `<span class="muted" style="font-size:12px">No actions for current state</span>`;
}

/* ── Domain actions ──────────────────────────────────────── */
async function submitDomainChange(domainId) {
  const d = domainById(domainId);
  showLoading(true, `Processing ${d.display_name || domainId}…`);
  try {
    const result = await api(`/api/domains/${domainId}/process`, { method: "POST" });
    toast(`${result.case_id} — ${statusLabel(result.status)}`, "success");
    await refreshData();
    navigate("cases");
    await selectCase(result.case_id);
  } catch (e) {
    toast(e.message, "error");
  } finally {
    showLoading(false);
  }
}

function openDomainCases(domainId) {
  activeDomainFilter = domainId;
  navigate("cases");
}

async function loadDomainsTable() {
  await refreshData();
  const tbody = document.getElementById("domain-grid-table");
  if (!tbody) return;
  tbody.innerHTML = allDomains.map(d => {
    const br = domainBreakdown.find(b => b.id === d.id) || {};
    return `<tr onclick="openDomainCases('${d.id}')">
      <td><strong>${esc(d.display_name)}</strong><br><span class="muted" style="font-size:12px">${esc(d.compliance_label || "")}</span></td>
      <td class="mono">${esc(d.primary_bot)}</td>
      <td class="mono">${br.total || 0}</td>
      <td class="mono">${br.open || 0}</td>
      <td class="mono">${br.pending_review || 0}</td>
      <td>${badge(d.regulated ? "Yes" : "No", d.regulated ? "badge-warn" : "badge-neutral")}</td>
      <td><button class="btn btn-outline" onclick="event.stopPropagation();submitDomainChange('${d.id}')">Submit change</button></td>
    </tr>`;
  }).join("");
}

/* ── Intake ──────────────────────────────────────────────── */
function loadIntakeForm() {
  document.getElementById("intake-steps").innerHTML = LIFECYCLE_STEPS.map(s => `<li>${esc(s)}</li>`).join("");
  document.getElementById("intake-domain-picks").innerHTML = allDomains.map(d =>
    `<button type="button" class="chip" onclick="loadPolicyTemplate('${d.id}')">${esc(d.display_name)}</button>`
  ).join("");
}

async function loadPolicyTemplate(domainId) {
  try {
    const data = await api(`/api/domains/${domainId}/policy`);
    const ta = document.querySelector('textarea[name="raw_text"]');
    if (ta) ta.value = data.policy_text;
    document.getElementById("domain-preset").value = domainId;
    toast(`${data.display_name} template loaded`, "info");
  } catch (e) {
    toast(e.message, "error");
  }
}

/* ── Agents ──────────────────────────────────────────────── */
async function loadAgents() {
  const data = await api("/api/codex/prompts");
  const list = document.getElementById("codex-manifest");
  if (!list) return;
  list.innerHTML = data.prompts.map((p, i) => `
    <div class="agent-item" onclick="selectAgentPrompt(${i})">
      <div class="agent-item-name">${esc(p.name || p.id)}</div>
      <div class="agent-item-id">${esc(p.id)}</div>
    </div>`).join("");
  window._agentPrompts = data.prompts;
  if (data.prompts.length) selectAgentPrompt(0);
}

function selectAgentPrompt(idx) {
  document.querySelectorAll(".agent-item").forEach((el, i) => el.classList.toggle("active", i === idx));
  const p = (window._agentPrompts || [])[idx];
  const preview = document.getElementById("codex-preview");
  if (!preview || !p) return;
  preview.innerHTML = `<h4 style="font-size:14px;font-weight:600;margin-bottom:8px">${esc(p.name || p.id)}</h4>
    <p class="muted" style="font-size:12px;margin-bottom:12px">${esc(p.file || "")}</p>
    <pre>${esc(p.preview || "No preview")}</pre>`;
}

async function validateCase(caseId) {
  if (!caseId) { toast("Select a case first", "error"); return; }
  showLoading(true, "Running validation workflow…");
  try {
    const result = await api(`/api/codex/workflow?case_id=${caseId}&prompt_id=patch_kyc`, { method: "POST" });
    toast(result.pytest_passed ? "Validation passed" : "Validation failed", result.pytest_passed ? "success" : "error");
  } catch (e) {
    toast(e.message, "error");
  } finally {
    showLoading(false);
  }
}

/* ── Platform ────────────────────────────────────────────── */
function cliLoginOk(s) {
  return s.login?.logged_in || (s.login_status?.stdout || "").includes('"Status": "Logged in"');
}

function cliLoginNotes(s) {
  if (!s.uip_version?.available) return "Install: npm install -g @uipath/cli";
  if (cliLoginOk(s)) {
    const org = s.login?.organization || "Automation Cloud";
    const tenant = s.login?.tenant || "DefaultTenant";
    return `Logged in — ${org} / ${tenant}`;
  }
  return "Run: uip login (then refresh Platform tab)";
}

async function loadPlatform() {
  const [readiness, status, cli, cloud, studio] = await Promise.all([
    api("/api/submission/readiness"),
    api("/api/product/status"),
    api("/api/uipath/cli-status"),
    api("/api/uipath/cloud-readiness"),
    api("/api/uipath/studio"),
  ]);
  const cliState = cliLoginOk(cli) ? "ok" : (cli.uip_version?.available ? "warn" : "check");
  document.getElementById("platform-status-tbody").innerHTML = [
    ["Maestro Case engine", "ok", "9-stage lifecycle · 8 policy domains"],
    ["Orchestrator", status.orchestrator_connected ? "ok" : "warn", status.orchestrator_source || "Local bridge"],
    ["UiPath CLI", cliState, cliLoginNotes(cli)],
    ["Studio Web editor", studio.designer_url ? "ok" : "warn", studio.designer_url ? "DeltaOpsMaestroCase ready" : "Run Sync to Studio Web"],
    ["Regression suite", "ok", "pytest validators per domain"],
  ].map(([name, st, notes]) =>
    `<tr><td>${esc(name)}</td><td>${badge(st === "ok" ? "Connected" : st === "warn" ? "Local" : "Check", st === "ok" ? "badge-ok" : st === "warn" ? "badge-warn" : "badge-neutral")}</td><td class="muted" style="font-size:12px">${esc(notes)}</td></tr>`
  ).join("");

  const readinessEl = document.getElementById("cloud-readiness-list");
  if (readinessEl && cloud.steps) {
    readinessEl.innerHTML = cloud.steps.map(s => `
      <div class="readiness-item">
        <div class="readiness-dot ${s.done ? "done" : "pending"}"></div>
        <div>
          <div>${esc(s.label)}</div>
          ${s.detail ? `<div class="muted" style="font-size:11px;word-break:break-all">${esc(s.detail)}</div>` : ""}
          ${!s.done && s.command ? `<div class="readiness-cmd">${esc(s.command)}</div>` : ""}
        </div>
      </div>`).join("");
  }

  const studioBtn = document.getElementById("btn-open-studio");
  if (studioBtn) {
    if (studio.designer_url) {
      studioBtn.href = studio.designer_url;
      studioBtn.classList.remove("disabled");
      studioBtn.textContent = "Open Maestro Case in Studio Web";
    } else {
      studioBtn.href = "#";
      studioBtn.textContent = "Upload to Studio Web first";
    }
  }

  document.getElementById("submission-status").innerHTML = `
    <strong>${cloud.progress || "—"}</strong> cloud steps complete ·
    ${status.domains_active}/${status.domains_total} domains ·
    ${status.cases_total} cases ·
    ${status.pending_review} in review`;

  document.getElementById("component-list").innerHTML = [
    "Maestro Case — DeltaOpsMaestroCase (Studio Web)",
    "8 universal policy domains (KYC, credit, HR, procurement…)",
    "Coded agents + API Workflows bridge",
    "Action Center human review",
    "Data Fabric entities",
    "Solution pack → publish → deploy",
  ].map(c => `<li>${esc(c)}</li>`).join("");

  document.getElementById("cloud-commands").innerHTML = [
    "npm run studio:open          # open Maestro Case editor",
    "npm run studio:sync          # sync caseplan + upload",
    "npm run solution:pack        # pack .uipx",
    "npm run cloud:publish        # publish to Orchestrator",
    "npm run cloud:deploy         # deploy solution",
  ].join("<br>");

  loadConnectionStatus();
}

async function uploadToStudio(force = false) {
  showLoading(true, "Uploading to Studio Web…");
  try {
    const result = await api(`/api/uipath/studio/upload?force=${force}`, { method: "POST" });
    if (result.designer_url) {
      toast("Studio Web ready — opening editor", "success");
      window.open(result.designer_url, "_blank", "noopener");
      loadPlatform();
    } else {
      toast("Upload finished — check Platform tab", "info");
      loadPlatform();
    }
  } catch (e) {
    toast(e.message, "error");
  } finally {
    showLoading(false);
  }
}

async function loadConnectionStatus() {
  const chip = document.getElementById("cli-chip");
  const pill = document.getElementById("conn-pill");
  try {
    const s = await api("/api/uipath/cli-status");
    const uip = s.uip_version?.available;
    const login = cliLoginOk(s);
    if (chip) {
      chip.textContent = uip ? (login ? "CLI connected" : "CLI: login required") : "CLI not installed";
      chip.className = `sidebar-meta ${uip && login ? "ok" : "warn"}`;
    }
    if (pill) {
      pill.textContent = uip && login
        ? `${s.login?.organization || "Cloud"} ready`
        : "Local mode";
      pill.className = `conn-pill ${uip && login ? "" : "warn"}`;
    }
  } catch (_) {
    if (chip) { chip.textContent = "CLI offline"; chip.className = "sidebar-meta warn"; }
    if (pill) { pill.textContent = "Local mode"; pill.className = "conn-pill warn"; }
  }
}

/* ── Search ──────────────────────────────────────────────── */
function handleGlobalSearch(q) {
  const dropdown = document.getElementById("search-results");
  if (!q || q.length < 2) { dropdown.classList.add("hidden"); return; }
  const ql = q.toLowerCase();
  const cHits = allCases.filter(c => (c.case_id || "").toLowerCase().includes(ql) || (c.title || "").toLowerCase().includes(ql)).slice(0, 6);
  const dHits = allDomains.filter(d => d.display_name.toLowerCase().includes(ql) || d.id.includes(ql)).slice(0, 4);
  const items = [
    ...dHits.map(d => `<div class="search-item" onclick="openDomainCases('${d.id}');hideSearch()"><div class="si-type">Domain</div><div class="si-title">${esc(d.display_name)}</div></div>`),
    ...cHits.map(c => `<div class="search-item" onclick="openCase('${c.case_id}');hideSearch()"><div class="si-type">Case</div><div class="si-title">${esc(c.case_id)} — ${esc(c.title)}</div></div>`),
  ];
  if (!items.length) { dropdown.classList.add("hidden"); return; }
  dropdown.innerHTML = items.join("");
  dropdown.classList.remove("hidden");
}

function hideSearch() {
  document.getElementById("search-results").classList.add("hidden");
  document.getElementById("global-search").value = "";
}

/* ── Review ──────────────────────────────────────────────── */
function openReviewModal(caseId) {
  const c = activeWorkspace?.case;
  if (!c) return;
  document.getElementById("review-modal-content").innerHTML = `
    <h2>Compliance review — ${esc(caseId)}</h2>
    <p class="muted" style="margin:8px 0 14px">${esc(c.risk_route?.reason || "")}</p>
    <div class="modal-score-row">
      <span class="modal-score">${c.risk_score ?? "—"}</span>
      ${riskBadge(c.risk_level)}
      <span class="muted" style="font-size:13px">${c.validation?.passed ?? 0}/${c.validation?.total ?? 0} tests passed</span>
    </div>
    <div class="review-actions">
      <button class="btn btn-success" onclick="submitReview('${caseId}','Approved')">Approve staging</button>
      <button class="btn btn-danger" onclick="submitReview('${caseId}','Rejected')">Reject</button>
      <button class="btn btn-outline" onclick="submitReview('${caseId}','Escalated')">Escalate</button>
      <button class="btn btn-ghost" onclick="closeReviewModal()">Cancel</button>
    </div>`;
  document.getElementById("review-modal").classList.remove("hidden");
}

function closeReviewModal() { document.getElementById("review-modal").classList.add("hidden"); }

async function submitReview(caseId, decision) {
  showLoading(true);
  closeReviewModal();
  try {
    await api(`/api/cases/${caseId}/approve`, { method: "POST", body: JSON.stringify({ decision, reviewer: "Compliance Lead" }) });
    toast(`${caseId}: ${statusLabel(decision === "Approved" ? "Staged" : decision)}`, decision === "Approved" ? "success" : "info");
    await refreshData();
    await selectCase(caseId);
  } catch (e) {
    toast(e.message, "error");
  } finally {
    showLoading(false);
  }
}

/* ── Events ──────────────────────────────────────────────── */
document.getElementById("global-search")?.addEventListener("input", e => handleGlobalSearch(e.target.value));
document.getElementById("global-search")?.addEventListener("blur", () => setTimeout(hideSearch, 200));
document.getElementById("case-search")?.addEventListener("input", renderCaseQueue);

document.getElementById("create-form")?.addEventListener("submit", async e => {
  e.preventDefault();
  showLoading(true, "Running Maestro remediation lifecycle…");
  try {
    const fd = new FormData(e.target);
    const domainId = document.getElementById("domain-preset")?.value || null;
    const payload = {
      raw_text: fd.get("raw_text"),
      source_type: fd.get("source_type") || "api",
      source_name: "ComplianceOps",
      domain_id: domainId || null,
    };
    const result = await api("/api/cases", { method: "POST", body: JSON.stringify(payload) });
    toast(`${result.case_id} — ${statusLabel(result.status)}`, "success");
    await refreshData();
    navigate("cases");
    await selectCase(result.case_id);
  } catch (err) {
    toast(err.message, "error");
  } finally {
    showLoading(false);
  }
});

document.querySelectorAll("#workspace-tabs .tab-btn").forEach(btn =>
  btn.addEventListener("click", () => { activeTab = btn.dataset.tab; renderWorkspaceTab(); })
);

document.querySelectorAll(".nav-item").forEach(btn =>
  btn.addEventListener("click", () => { if (btn.dataset.view) navigate(btn.dataset.view); })
);

document.getElementById("run-codex-workflow")?.addEventListener("click", () => validateCase(activeCaseId));
document.getElementById("btn-upload-studio")?.addEventListener("click", () => uploadToStudio(true));
document.getElementById("btn-cloud-readiness")?.addEventListener("click", () => loadPlatform());
document.getElementById("domain-preset")?.addEventListener("change", e => { if (e.target.value) loadPolicyTemplate(e.target.value); });

window.addEventListener("hashchange", () => {
  const view = location.hash.replace("#", "") || "overview";
  if (document.getElementById(`${VIEW_ALIASES[view] || view}-view`)) navigate(view);
});

/* ── Connection ──────────────────────────────────────────── */
function showOfflineBanner(show) {
  document.getElementById("api-offline-banner")?.classList.toggle("hidden", !show);
}

function setConnState(state) {
  const pill = document.getElementById("conn-pill");
  if (!pill) return;
  if (state === "ok") {
    pill.textContent = "Connected";
    pill.className = "conn-pill";
  } else if (state === "local") {
    pill.textContent = "Local mode";
    pill.className = "conn-pill warn";
  } else {
    pill.textContent = "API offline";
    pill.className = "conn-pill off";
  }
}

async function checkHealth() {
  const res = await fetch("/health", { headers: { Accept: "application/json" } });
  if (!res.ok) throw new Error(`Health check failed (${res.status})`);
  const data = await res.json();
  if (data.service !== "DeltaOps") throw new Error("Unexpected API response");
  return data;
}

/* ── Init ────────────────────────────────────────────────── */
async function init() {
  showOfflineBanner(false);
  try {
    await checkHealth();
    setConnState("ok");
    allDomains = await api("/api/domains");
    const sel = document.getElementById("domain-preset");
    if (sel) {
      sel.innerHTML = '<option value="">Auto-detect from content</option>' +
        allDomains.map(d => `<option value="${d.id}">${esc(d.display_name)}</option>`).join("");
    }
    loadConnectionStatus();
    await refreshData();
    const hash = location.hash.replace("#", "");
    navigate(hash && document.getElementById(`${VIEW_ALIASES[hash] || hash}-view`) ? hash : "overview");
  } catch (e) {
    showOfflineBanner(true);
    setConnState("off");
    const isFile = location.protocol === "file:";
    toast(
      isFile
        ? "Open http://localhost:8000 after running npm run start (do not open index.html directly)"
        : `API offline — run npm run start. (${e.message})`,
      "error"
    );
  }
}

document.getElementById("api-retry-btn")?.addEventListener("click", () => init());
init();