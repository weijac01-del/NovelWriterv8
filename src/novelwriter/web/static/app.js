const state = {
  view: localStorage.getItem("nw_view") || "dashboard",
  selectedCheckpoint: null,
  activeRunId: null,
  runs: [],
  artifacts: [],
  searchResults: [],
  dashboard: null,
  lockMode: "locked",
  activeRunStream: null,
};

const viewRoot = document.getElementById("view-root");
const inspectorContent = document.getElementById("inspector-content");
const toast = document.getElementById("toast");
const savedViews = document.getElementById("saved-views");

const COMMANDS = [
  { id: "dashboard", label: "Open Dashboard" },
  { id: "runs", label: "Open Projects & Runs" },
  { id: "run-detail", label: "Open Run Workstation" },
  { id: "artifacts", label: "Open Artifact Explorer" },
  { id: "spec", label: "Open Packet/Spec Workspace" },
  { id: "graph", label: "Open Workflow Graph" },
  { id: "qa", label: "Open QA/Repair Console" },
  { id: "continuity", label: "Open Continuity Workspace" },
  { id: "benchmarks", label: "Open Benchmark Console" },
  { id: "context", label: "Open Context Inspector" },
  { id: "export", label: "Open Export Center" },
];

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

async function api(path, options = {}) {
  const resp = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await resp.json();
  if (!resp.ok) throw new Error(data.error || "Request failed");
  return data;
}

function showToast(message) {
  toast.textContent = message;
  toast.classList.remove("hidden");
  setTimeout(() => toast.classList.add("hidden"), 2400);
}

function card(title, body, span = 4) {
  return `<article class="card span-${span}"><h3>${title}</h3>${body}</article>`;
}

function table(headers, rows) {
  return `
    <div class="table-wrap">
      <table class="table">
        <thead><tr>${headers.map((h) => `<th>${h}</th>`).join("")}</tr></thead>
        <tbody>
          ${rows
            .map((r) => `<tr>${r.map((c) => `<td>${c ?? ""}</td>`).join("")}</tr>`)
            .join("")}
        </tbody>
      </table>
    </div>
  `;
}

function setInspector(title, payload) {
  inspectorContent.innerHTML = `<h3>${title}</h3><pre>${JSON.stringify(payload, null, 2)}</pre>`;
}

function highlightNav() {
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.view === state.view);
  });
}

function setView(view) {
  if (
    state.activeRunStream &&
    (state.activeRunStream.readyState === EventSource.OPEN ||
      state.activeRunStream.readyState === EventSource.CONNECTING)
  ) {
    state.activeRunStream.close();
    state.activeRunStream = null;
  }
  state.view = view;
  localStorage.setItem("nw_view", view);
  highlightNav();
  render();
}

function renderSavedViews() {
  const views = (state.dashboard?.saved_views || []).map((x) => `<span class="badge ok">${x}</span>`).join(" ");
  savedViews.innerHTML = `<h3>Saved Views</h3><div class="panel-actions">${views || "<span class='muted'>None yet</span>"}</div>`;
}

function badge(status) {
  if (status === "completed") return `<span class="badge ok">completed</span>`;
  if (status === "failed") return `<span class="badge err">failed</span>`;
  return `<span class="badge warn">${status}</span>`;
}

function skeletons(count = 3) {
  const tpl = document.getElementById("skeleton-template").innerHTML;
  return new Array(count).fill(tpl).join("");
}

async function loadDashboard() {
  viewRoot.innerHTML = skeletons(4);
  state.dashboard = await api("/api/dashboard");
  renderSavedViews();

  const d = state.dashboard;
  const recentRows = (d.recent_runs || []).map((r) => [
    `<button class="pill-button" data-open-run="${r.checkpoint_id}">${r.checkpoint_id}</button>`,
    r.project_id,
    r.created_at,
    r.step_count,
  ]);

  viewRoot.innerHTML = [
    card("Recent Runs", `<div class="metric">${d.recent_runs.length}</div><div class="muted">Run status and recency</div>`, 3),
    card("Continuity Warnings", `<div class="metric">${d.continuity_warnings}</div><div class="muted">Drift/obligation checks</div>`, 3),
    card("Repair Queue", `<div class="metric">${d.repair_queue}</div><div class="muted">Pending repair opportunities</div>`, 3),
    card("Artifacts Produced", `<div class="metric">${d.recent_artifacts}</div><div class="muted">Output IDs observed in latest runs</div>`, 3),
    card(
      "Quick Actions",
      `<div class="panel-actions">${(d.quick_actions || []).map((a) => `<button class="pill-button action">${a}</button>`).join("")}</div>`,
      6,
    ),
    card(
      "Provider Usage Summary",
      table(["Provider", "Runs"], (d.provider_usage || []).map((x) => [x.provider, x.runs])),
      6,
    ),
    card("Recent Runs", table(["Checkpoint", "Project", "Created", "Steps"], recentRows), 12),
  ].join("");

  document.querySelectorAll("[data-open-run]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.selectedCheckpoint = btn.dataset.openRun;
      setView("run-detail");
    });
  });
}

async function loadRuns() {
  viewRoot.innerHTML = skeletons(3);
  const data = await api("/api/runs");
  state.runs = data.runs || [];

  const rows = state.runs.map((r) => [
    `<button class="pill-button" data-open-run="${r.checkpoint_id}">${r.checkpoint_id}</button>`,
    badge(r.status),
    r.project_id,
    (r.providers || []).join(", "),
    r.token_total,
    `$${r.cost_total}`,
    r.created_at,
  ]);

  const pinned = state.runs.slice(0, 4).map((r) => `<span class="badge warn">${r.project_id}</span>`).join(" ");

  viewRoot.innerHTML = [
    card("Projects Browser", `<div class="muted">Filter by status, provider, project, and date.</div><div class="panel-actions">${pinned}</div>`, 4),
    card(
      "Create Run",
      `<div class="panel-actions"><select id="pipeline-select"><option>full</option><option>chapter</option><option>repair</option><option>benchmark</option></select><input id="project-id" value="PROJ-001"/><button class="pill-button accent" id="start-run">Start Run</button></div>`,
      8,
    ),
    card("Run Listing", table(["Run", "Status", "Project", "Providers", "Tokens", "Cost", "Created"], rows), 12),
  ].join("");

  document.querySelectorAll("[data-open-run]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.selectedCheckpoint = btn.dataset.openRun;
      setView("run-detail");
    });
  });

  document.getElementById("start-run").addEventListener("click", async () => {
    const pipeline = document.getElementById("pipeline-select").value;
    const projectId = document.getElementById("project-id").value || "PROJ-001";
    const result = await api("/api/runs", {
      method: "POST",
      body: JSON.stringify({ pipeline, project_id: projectId }),
    });
    state.activeRunId = result.run_id;
    subscribeRunEvents(result.run_id);
    showToast(`Run queued: ${result.run_id}`);
    await loadRuns();
  });
}

async function loadRunDetail() {
  if (!state.selectedCheckpoint) {
    if (!state.runs.length) {
      const data = await api("/api/runs");
      state.runs = data.runs || [];
    }
    state.selectedCheckpoint = state.runs[0]?.checkpoint_id;
  }

  if (!state.selectedCheckpoint) {
    viewRoot.innerHTML = card("Run Workstation", "<p class='muted'>No runs available yet. Start one from Projects & Runs.</p>", 12);
    return;
  }

  const data = await api(`/api/runs/${state.selectedCheckpoint}`);
  const cp = data.checkpoint;

  const timelineRows = (data.timeline || []).map((t) => [
    t.step_id,
    badge(t.status),
    t.started_at || "—",
    t.completed_at || "—",
    t.tokens || 0,
    t.cost || 0,
  ]);

  const issueRows = (data.issues || []).map((i) => [i.id, i.severity, i.description]);

  viewRoot.innerHTML = [
    card(
      "Run Summary",
      `<div class="metric">${cp.run_id}</div><div class="muted">Project ${cp.project_id} • Steps ${cp.step_records.length}</div>`,
      6,
    ),
    card(
      "Run Controls",
      `<div class="panel-actions"><button class="pill-button" id="refresh-run">Refresh</button><button class="pill-button" id="open-graph">Open Graph</button><button class="pill-button" id="open-artifacts">Open Artifacts</button><button class="pill-button" id="generate-report">Generate Run Report</button></div>`,
      6,
    ),
    card("Event Stream", table(["Step", "Status", "Started", "Completed", "Tokens", "Cost"], timelineRows), 8),
    card("QA / Issues", table(["Issue", "Severity", "Description"], issueRows.length ? issueRows : [["—", "—", "No issues"]]), 4),
    card("Artifacts", `<div class="muted">${(data.artifacts || []).join("<br>") || "No artifacts"}</div>`, 6),
    card("Continuity Panel", `<div class="muted">${(data.continuity || []).map((c) => c.id).join("<br>") || "No continuity nodes"}</div>`, 6),
  ].join("");

  document.getElementById("refresh-run").addEventListener("click", () => loadRunDetail());
  document.getElementById("open-graph").addEventListener("click", () => setView("graph"));
  document.getElementById("open-artifacts").addEventListener("click", () => setView("artifacts"));
  document.getElementById("generate-report").addEventListener("click", async () => {
    const rep = await api(`/api/editorial/run-report/${state.selectedCheckpoint}`, { method: "POST" });
    showToast(`Report generated: ${rep.path}`);
  });

  setInspector("Run Detail", cp);
}

async function loadArtifacts() {
  const data = await api("/api/artifacts");
  state.artifacts = data.artifacts || [];

  const rows = state.artifacts.map((a) => [
    `<button class="pill-button" data-open-artifact="${a.artifact_id}">${a.artifact_id}</button>`,
    a.type,
    a.producer_step,
    a.checkpoint_id,
    a.project_id,
  ]);

  viewRoot.innerHTML = [
    card("Artifact Explorer", `<div class="panel-actions"><input id="artifact-search" placeholder="Filter artifacts" /><button class="pill-button" id="artifact-filter">Apply</button></div>`, 12),
    card("Artifacts", table(["Artifact", "Type", "Step", "Checkpoint", "Project"], rows), 12),
  ].join("");

  document.querySelectorAll("[data-open-artifact]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = state.artifacts.find((a) => a.artifact_id === btn.dataset.openArtifact);
      setInspector("Artifact", item);
    });
  });

  document.getElementById("artifact-filter").addEventListener("click", async () => {
    const q = document.getElementById("artifact-search").value || "";
    const filtered = await api(`/api/artifacts?query=${encodeURIComponent(q)}`);
    state.artifacts = filtered.artifacts || [];
    loadArtifacts();
  });
}

async function loadSpecWorkspace() {
  const specResp = await api("/api/artifacts/SPEC-000001");
  const spec = specResp.artifact;
  const specText = JSON.stringify(spec, null, 2);

  viewRoot.innerHTML = [
    card(
      "Packet / Spec Workspace",
      `<div class="panel-actions"><span class="badge ${spec.lock_status === "locked" ? "warn" : "ok"}">Lock: ${spec.lock_status}</span><button class="pill-button" id="toggle-lock">${spec.lock_status === "locked" ? "Unlock" : "Lock"}</button><label class="muted"><input id="create-revision" type="checkbox" /> Create revision</label><button class="pill-button" id="validate-spec">Validate JSON</button><button class="pill-button accent" id="save-spec">Save</button></div><p class="muted">Validated edits with persisted revisions and lock semantics.</p>`,
      12,
    ),
    card(
      "Editor",
      `<textarea id="spec-editor">${escapeHtml(specText)}</textarea>`,
      8,
    ),
    card(
      "Diff / Validation",
      `<pre id="spec-validation" class="muted">No validation run yet.</pre>`,
      4,
    ),
  ].join("");

  document.getElementById("toggle-lock").addEventListener("click", async () => {
    const action = spec.lock_status === "locked" ? "unlock" : "lock";
    await api(`/api/artifacts/SPEC-000001/${action}`, { method: "POST" });
    await loadSpecWorkspace();
  });

  document.getElementById("validate-spec").addEventListener("click", async () => {
    const value = document.getElementById("spec-editor").value;
    try {
      const parsed = JSON.parse(value);
      await api("/api/artifacts/SPEC-000001/validate", {
        method: "POST",
        body: JSON.stringify({ payload: parsed }),
      });
      const lock = parsed.lock_status;
      document.getElementById("spec-validation").textContent = `Valid NovelSpec JSON ✅\nlock_status=${lock}`;
      setInspector("Spec Packet", parsed);
    } catch (err) {
      document.getElementById("spec-validation").textContent = `Validation failed ❌\n${err.message}`;
    }
  });

  document.getElementById("save-spec").addEventListener("click", async () => {
    const value = document.getElementById("spec-editor").value;
    const shouldCreateRevision = document.getElementById("create-revision").checked;
    try {
      const parsed = JSON.parse(value);
      const result = await api("/api/artifacts/SPEC-000001", {
        method: "POST",
        body: JSON.stringify({
          payload: parsed,
          editor: "control-plane-ui",
          create_revision: shouldCreateRevision,
        }),
      });
      showToast(`Spec saved: ${result.artifact_id}`);
      await loadSpecWorkspace();
    } catch (err) {
      showToast(err.message);
    }
  });
}

async function loadGraph() {
  if (!state.selectedCheckpoint) {
    const data = await api("/api/runs");
    state.selectedCheckpoint = data.runs?.[0]?.checkpoint_id;
  }

  if (!state.selectedCheckpoint) {
    viewRoot.innerHTML = card("Workflow Graph", "<p class='muted'>Run a pipeline to inspect graph state.</p>", 12);
    return;
  }

  const data = await api(`/api/runs/${state.selectedCheckpoint}`);
  const nodes = data.graph?.nodes || [];

  viewRoot.innerHTML = [
    card("Workflow Graph", `<div class="panel-actions"><button class="pill-button" id="zoom-in">Zoom +</button><button class="pill-button" id="zoom-out">Zoom -</button><button class="pill-button" id="active-path">Highlight Active Path</button></div><p class="muted">Node inspection with status color coding and metadata panel.</p>`, 12),
    card(
      "Graph Topology",
      `<div class="muted">${(data.graph?.edges || []).map((e) => `${e.source} → ${e.target}`).join("<br>") || "No edges available"}</div>`,
      4,
    ),
    card(
      "Graph Nodes",
      `<div class="graph-grid">${nodes
        .map(
          (n) => `<button class="graph-node ${n.status}" data-node="${n.id}"><strong>${n.id}</strong><div class="muted">${n.label}</div><div>${badge(n.status)}</div></button>`,
        )
        .join("")}</div>`,
      8,
    ),
  ].join("");

  document.querySelectorAll("[data-node]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const node = nodes.find((n) => n.id === btn.dataset.node);
      setInspector("Graph Node", node);
    });
  });

  document.getElementById("active-path").addEventListener("click", () => showToast("Active path highlighted (status-first ordering)."));
}

async function loadQa() {
  if (!state.selectedCheckpoint) {
    const data = await api("/api/runs");
    state.selectedCheckpoint = data.runs?.[0]?.checkpoint_id;
  }

  const runData = state.selectedCheckpoint ? await api(`/api/runs/${state.selectedCheckpoint}`) : { issues: [] };
  const issues = runData.issues || [];

  viewRoot.innerHTML = [
    card("QA / Repair Console", `<div class="panel-actions"><button class="pill-button" id="run-eval">Run Evaluator</button><button class="pill-button">Approve Repair</button><button class="pill-button">Reject Repair</button></div><p class="muted">Severity triage, evidence spans, and bounded repair controls.</p>`, 12),
    card("Issue Queue", table(["Issue", "Severity", "Description"], issues.map((i) => [i.id, i.severity, i.description])), 7),
    card("Repair Recommendations", `<ul>${issues.map((i) => `<li>Fix ${i.id}: ${i.description}</li>`).join("") || "<li>No active issues</li>"}</ul>`, 5),
  ].join("");

  document.getElementById("run-eval").addEventListener("click", async () => {
    const result = await api("/api/eval", {
      method: "POST",
      body: JSON.stringify({
        target_id: "UI-QA-TARGET",
        content: "I walked into the room. He thought I was gone. I smiled and left.",
      }),
    });
    setInspector("Eval Report", result.report);
    const score = result.report?.overall_score;
    const prettyScore = typeof score === "number" ? score.toFixed(2) : "n/a";
    showToast(`Evaluator score: ${prettyScore}`);
  });
}

async function loadContinuity() {
  if (!state.selectedCheckpoint) {
    const data = await api("/api/runs");
    state.selectedCheckpoint = data.runs?.[0]?.checkpoint_id;
  }

  const runData = state.selectedCheckpoint ? await api(`/api/runs/${state.selectedCheckpoint}`) : { continuity: [] };
  const continuity = runData.continuity || [];

  viewRoot.innerHTML = [
    card("Continuity Ledger Workspace", `<p class="muted">Narrative obligations, state drift, and contradiction visibility.</p>`, 12),
    card("Continuity Signals", continuity.length ? continuity.map((c) => `<div class="badge warn">${c.id}</div>`).join(" ") : "<div class='muted'>No continuity nodes in current run.</div>", 4),
    card("Obligations", `<ul><li>Unresolved setup/payoff registry</li><li>Character state transitions</li><li>Location/object custody checks</li></ul>`, 4),
    card("Contradictions", `<div class="muted">${runData.issues?.length || 0} potential contradictions flagged in this checkpoint.</div>`, 4),
  ].join("");
}

async function loadBenchmarks() {
  const data = await api("/api/benchmarks");
  const rows = (data.runs || []).map((r) => [r.id, r.provider_id, r.aggregate_score, r.passed_count, r.failed_count]);

  viewRoot.innerHTML = [
    card("Benchmark Console", `<div class="panel-actions"><button class="pill-button" id="benchmark-scenarios">Inspect Scenarios</button><button class="pill-button">Saved Experiment View</button></div><p class="muted">Compare provider quality, latency, and failure patterns.</p>`, 12),
    card("Recent Benchmark Runs", table(["Run", "Provider", "Score", "Passed", "Failed"], rows.length ? rows : [["—", "—", "—", "—", "—"]]), 8),
    card("Scenario Coverage", `<div class="muted">${(data.scenarios || []).map((s) => s.name).join("<br>") || "No scenarios loaded"}</div>`, 4),
  ].join("");

  document.getElementById("benchmark-scenarios").addEventListener("click", () => {
    setInspector("Benchmark Scenarios", data.scenarios || []);
  });
}

async function loadContextInspector() {
  const sample = JSON.stringify(await api("/api/examples/context-bundle"), null, 2);

  viewRoot.innerHTML = [
    card("Context Inspector", `<p class="muted">Inspect assembled context, budget utilization, and source inclusion rationale.</p>`, 12),
    card("Bundle JSON", `<textarea id="context-json">${escapeHtml(sample)}</textarea>`, 8),
    card("Analysis", `<pre id="context-result" class="muted">Run inspection to view budget and source stats.</pre><button class="pill-button accent" id="inspect-context">Inspect Context</button>`, 4),
  ].join("");

  document.getElementById("inspect-context").addEventListener("click", async () => {
    const payload = document.getElementById("context-json").value;
    try {
      const result = await api("/api/context/inspect", {
        method: "POST",
        body: JSON.stringify({ bundle_json: payload }),
      });
      document.getElementById("context-result").textContent = JSON.stringify(result, null, 2);
      setInspector("Context Summary", result);
    } catch (err) {
      document.getElementById("context-result").textContent = err.message;
    }
  });
}

async function loadExportCenter() {
  const data = await api("/api/export-center");
  const rows = (data.exports || []).map((e) => [e.name, e.format, e.size, e.path]);

  viewRoot.innerHTML = [
    card("Export Center", `<div class="panel-actions"><button class="pill-button">Artifact Package</button><button class="pill-button">Run Package</button><button class="pill-button">QA Report</button></div><p class="muted">Preview and export generated artifacts in JSON/Markdown/HTML formats.</p>`, 12),
    card("Export Inventory", table(["Name", "Format", "Size", "Path"], rows.length ? rows : [["—", "—", "—", "No export files yet"]]), 12),
  ].join("");
}

async function render() {
  if (state.view === "dashboard") return loadDashboard();
  if (state.view === "runs") return loadRuns();
  if (state.view === "run-detail") return loadRunDetail();
  if (state.view === "artifacts") return loadArtifacts();
  if (state.view === "spec") return loadSpecWorkspace();
  if (state.view === "graph") return loadGraph();
  if (state.view === "qa") return loadQa();
  if (state.view === "continuity") return loadContinuity();
  if (state.view === "benchmarks") return loadBenchmarks();
  if (state.view === "context") return loadContextInspector();
  if (state.view === "export") return loadExportCenter();
}

function initCommandPalette() {
  const palette = document.getElementById("palette");
  const input = document.getElementById("palette-input");
  const results = document.getElementById("palette-results");

  const renderCommands = (filter = "") => {
    const f = filter.toLowerCase().trim();
    const items = COMMANDS.filter((c) => c.label.toLowerCase().includes(f));
    results.innerHTML = items.map((c) => `<li data-command="${c.id}">${c.label}</li>`).join("");
    results.querySelectorAll("[data-command]").forEach((el) => {
      el.addEventListener("click", () => {
        setView(el.dataset.command);
        palette.classList.add("hidden");
      });
    });
  };

  renderCommands();

  document.getElementById("command-palette-button").addEventListener("click", () => {
    palette.classList.remove("hidden");
    input.focus();
  });

  input.addEventListener("input", () => renderCommands(input.value));

  document.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      palette.classList.toggle("hidden");
      if (!palette.classList.contains("hidden")) input.focus();
    }
    if (e.key === "Escape") palette.classList.add("hidden");
  });
}

function initSearch() {
  const search = document.getElementById("global-search");
  search.addEventListener("change", async () => {
    const q = search.value.trim();
    if (!q) return;
    const result = await api(`/api/search?q=${encodeURIComponent(q)}`);
    state.searchResults = result.results || [];
    setInspector("Global Search", state.searchResults);
    showToast(`Found ${state.searchResults.length} results`);
  });
}

function initTopbarActions() {
  document.getElementById("refresh").addEventListener("click", () => render());
  document.getElementById("run-full").addEventListener("click", async () => {
    const result = await api("/api/runs", {
      method: "POST",
      body: JSON.stringify({ pipeline: "full", project_id: "PROJ-001" }),
    });
    state.activeRunId = result.run_id;
    subscribeRunEvents(result.run_id);
    showToast(`Full pipeline queued: ${result.run_id}`);
    setView("runs");
  });
}

function subscribeRunEvents(runId) {
  if (
    state.activeRunStream &&
    (state.activeRunStream.readyState === EventSource.OPEN ||
      state.activeRunStream.readyState === EventSource.CONNECTING)
  ) {
    state.activeRunStream.close();
  }
  const stream = new EventSource(`/api/runs/${runId}/events`);
  state.activeRunStream = stream;
  stream.onmessage = async (event) => {
    const payload = JSON.parse(event.data);
    if (payload.type === "step_status") {
      showToast(`Step ${payload.step_id}: ${payload.status}`);
    }
    if (payload.type === "run_completed") {
      showToast(`Run ${runId} ${payload.success ? "completed" : "failed"}`);
      stream.close();
      state.activeRunStream = null;
      await loadRuns();
      if (state.view === "run-detail") {
        await loadRunDetail();
      }
    }
  };
  stream.onerror = () => {
    showToast(`Live stream disconnected for ${runId}`);
    stream.close();
    if (state.activeRunStream === stream) {
      state.activeRunStream = null;
    }
  };
}

document.querySelectorAll(".nav-item").forEach((btn) => {
  btn.addEventListener("click", () => setView(btn.dataset.view));
});

highlightNav();
initCommandPalette();
initSearch();
initTopbarActions();
render().catch((err) => {
  viewRoot.innerHTML = card("Error", `<pre>${err.message}</pre>`, 12);
});
