const metricStrip = document.getElementById("status-strip");
const authGate = document.getElementById("auth-gate");
const authStatus = document.getElementById("auth-status");
const loginForm = document.getElementById("login-form");
const loginEmail = document.getElementById("login-email");
const loginPassword = document.getElementById("login-password");
const loginButton = document.getElementById("login-button");
const logoutButton = document.getElementById("logout-button");
const runPlaceholder = document.getElementById("run-empty-state");
const researchState = document.getElementById("research-state");
const ideaInput = document.getElementById("idea-input");
const startRunButton = document.getElementById("start-run-button");
const artifactBand = document.getElementById("artifact-band");
const readinessScore = document.getElementById("readiness-score");
const readinessSummary = document.getElementById("readiness-summary");
const timelineReadiness = document.getElementById("timeline-readiness");
const blockerList = document.getElementById("blocker-list");
const assumptionList = document.getElementById("assumption-list");
const dependencyWarningList = document.getElementById("dependency-warning-list");
const activityStack = document.getElementById("activity-stack");
const kpiGrid = document.getElementById("kpi-grid");
const unresolvedDimensionMatrix = document.getElementById("unresolved-dimension-matrix");
const dependencyHealthMatrix = document.getElementById("dependency-health-matrix");
const workspaceCanvas = document.getElementById("workspace-canvas");
const clarificationQuestion = document.getElementById("clarification-question");
const clarificationWhy = document.getElementById("clarification-why");
const clarificationAnswerThread = document.getElementById("clarification-answer-thread");
const briefSummaryList = document.getElementById("brief-summary-list");
const synthesisDefinitionList = document.getElementById("synthesis-definition-list");
const synthesisGapList = document.getElementById("synthesis-gap-list");
const synthesisResearchList = document.getElementById("synthesis-research-list");
const generateArtifactsButton = document.getElementById("generate-artifacts-button");
const artifactReviewList = document.getElementById("artifact-review-list");
const artifactReviewSummary = document.getElementById("artifact-review-summary");
const artifactBoardGroups = document.getElementById("artifact-board-groups");
const artifactFilterKind = document.getElementById("artifact-filter-kind");
const artifactFilterStatus = document.getElementById("artifact-filter-status");
const artifactFilterBlocked = document.getElementById("artifact-filter-blocked");
const artifactDetailTitle = document.getElementById("artifact-detail-title");
const artifactDetailMeta = document.getElementById("artifact-detail-meta");
const artifactDetailWarning = document.getElementById("artifact-detail-warning");
const artifactDetailBody = document.getElementById("artifact-detail-body");
const exportRequiredCount = document.getElementById("export-required-count");
const exportApprovedCount = document.getElementById("export-approved-count");
const exportBlockerCount = document.getElementById("export-blocker-count");
const exportStateLabel = document.getElementById("export-state-label");
const exportAlertList = document.getElementById("export-alert-list");
const exportIncludedList = document.getElementById("export-included-list");
const exportButton = document.getElementById("export-button");
const workspaceShell = document.querySelector("[data-shell='workspace']");
const intelligenceDrawerToggle = document.getElementById("intelligence-drawer-toggle");
const inlineErrorPanel = document.getElementById("inline-error-panel");
const mobileStageBar = document.getElementById("mobile-stage-bar");
const mobileReviewReadiness = document.getElementById("mobile-review-readiness");
const mobileReviewBlockers = document.getElementById("mobile-review-blockers");
let currentRunState = null;
let selectedArtifactId = null;
let authConfig = { mode: "disabled", supabase_url: "", supabase_anon_key: "" };
const TOKEN_STORAGE_KEY = "pm_max_access_token";

function renderMetricStrip(health, runState = {}) {
  const readiness = runState.readiness || {};
  const research = runState.research || {};
  const exportState = runState.export_state || {};
  const artifactCards = runState.artifact_cards || [];
  const score = readiness.score == null ? "Pending" : `${readiness.score}/14`;
  const completed = artifactCards.filter((artifact) => artifact.status === "approved").length;

  const metrics = [
    ["Readiness", score, readiness.is_blocked ? "Blocked by unresolved signal" : "Gate signal available"],
    ["Research", titleCase(research.mode || "pending"), research.completed ? "Research complete" : "Waiting for research decision"],
    ["Approvals", `${completed}/${artifactCards.length || 7}`, `${readiness.blocker_count || 0} blockers visible`],
    ["Export", exportState.is_export_ready ? "Ready" : health.status === "ok" ? "Blocked" : "Offline", "Final bundle waits on approvals"],
  ];

  metricStrip.innerHTML = metrics
    .map(
      ([label, value, detail]) =>
        `<article class="status-chip"><span>${escapeHtml(label)}</span><strong>${escapeHtml(value)}</strong><em>${escapeHtml(detail)}</em></article>`,
    )
    .join("");
}

function renderRunPlaceholder() {
  runPlaceholder.textContent =
    "No active run yet. Paste a fuzzy product idea and PM Max will shape it into a build-ready handoff.";
  researchState.textContent = "No active run yet. Research mode will stay pending until intake signal appears.";
  readinessScore.textContent = "10/14";
  readinessSummary.textContent = "Passable once user, problem, and outcome stop drifting.";
  timelineReadiness.textContent = "10/14 ready";
  renderList(blockerList, ["User segment still soft", "Scope boundary not locked", "Research need unconfirmed"]);
  renderList(assumptionList, ["Desktop-first workspace", "Artifacts center workflow", "Clarification gate before generation"]);
  renderDiagnostics();
  renderActivityState();
  renderKpiCards();
  setWorkspaceMode("intake");
  renderClarificationWorkspace();
  renderSynthesisWorkspace();
  renderArtifactReviewWorkspace();
  renderArtifactBoard();
  renderExportReview();
  renderMobileStageState();
  clearInlineError();
}

function renderRunState(runState) {
  if (!runState.run) {
    renderRunPlaceholder();
    return;
  }

  const run = runState.run;
  currentRunState = runState;
  const readiness = runState.readiness || {};
  const reasons = readiness.reasons || [];
  const score = readiness.score == null ? "Pending" : `${readiness.score}/14`;
  const summary = reasons[0] || `Run ${run.run_id} is in ${titleCase(run.stage)}.`;
  const readinessState = readiness.is_blocked ? "Blocked" : "Pass";
  const blockerCount = readiness.blocker_count || 0;

  runPlaceholder.textContent = `${run.title || "Current Run"} is in ${titleCase(run.stage)}. ${summary}`;
  readinessScore.textContent = score;
  readinessSummary.textContent = `${readinessState}: ${summary} ${blockerCount} blockers visible.`;
  timelineReadiness.textContent = `${score} ready`;
  renderResearchState(runState.research);
  renderList(blockerList, runState.blockers && runState.blockers.length ? runState.blockers : ["No artifact blockers reported yet"]);
  renderDiagnostics(runState.diagnostics, reasons);
  renderArtifactCards(runState.artifact_cards || []);
  renderActivityState(runState.activity);
  renderKpiCards(runState);
  renderClarificationWorkspace(runState.clarification);
  renderSynthesisWorkspace(runState.synthesis);
  renderArtifactReviewWorkspace(runState.artifact_cards || []);
  renderArtifactBoard(runState.artifact_board || {});
  renderExportReview(runState.export_state);
  renderMobileStageState(runState);
  setWorkspaceMode(run.stage === "clarification" ? "clarification" : run.stage);
}

function setWorkspaceMode(mode) {
  workspaceCanvas.dataset.workspaceMode = mode || "intake";
}

function renderClarificationWorkspace(clarification = {}) {
  const question = clarification.current_question || {
    label: "User",
    prompt: "Who is this for?",
    why: "Clarifies user so PM Max can safely pass the synthesis gate.",
  };
  const answers = clarification.answers || [];
  const summary = clarification.brief_summary || [{ label: "Initial idea", value: "Initial idea will appear after intake." }];

  clarificationQuestion.textContent = question.prompt || question.label;
  clarificationWhy.textContent = question.why || "This answer improves gate confidence.";
  clarificationAnswerThread.innerHTML = answers.length
    ? answers
        .map(
          (answer) => `
            <article>
              <strong>${escapeHtml(titleCase(answer.dimension))}</strong>
              ${escapeHtml(answer.answer)}
            </article>
          `,
        )
        .join("")
    : "<article>No answers captured yet.</article>";
  briefSummaryList.innerHTML = summary
    .filter((item) => item.value)
    .map((item) => `<li><strong>${escapeHtml(item.label)}:</strong> ${escapeHtml(item.value)}</li>`)
    .join("");
}

function renderSynthesisWorkspace(synthesis = {}) {
  const sections = synthesis.definition_sections || [];
  const gaps = synthesis.unresolved_gaps || [];
  const researchNotes = synthesis.research_notes || [];
  const action = synthesis.generation_action || {};

  synthesisDefinitionList.innerHTML = sections.length
    ? sections
        .map(
          (section) => `
            <article>
              <strong>${escapeHtml(section.label)}</strong>
              ${escapeHtml(section.value)}
            </article>
          `,
        )
        .join("")
    : "<article>Clarification answers will become structured product definition sections.</article>";
  renderList(synthesisGapList, gaps.length ? gaps : ["No unresolved synthesis gaps reported."]);
  renderList(synthesisResearchList, researchNotes.length ? researchNotes : ["No research notes attached yet."]);
  generateArtifactsButton.disabled = !action.enabled;
  generateArtifactsButton.dataset.endpoint = action.endpoint || "";
  generateArtifactsButton.textContent = action.label || "Generate Artifacts";
}

function renderArtifactReviewWorkspace(artifactCards = []) {
  artifactReviewSummary.textContent = `${artifactCards.length} artifacts ready`;
  artifactReviewList.innerHTML = artifactCards.length
    ? artifactCards
        .map(
          (artifact) => `
            <article>
              <strong>${escapeHtml(artifact.title)}</strong>
              ${escapeHtml(titleCase(artifact.kind))} - ${escapeHtml(titleCase(artifact.status))} - ${escapeHtml(String(artifact.blocker_count))} blockers
            </article>
          `,
        )
        .join("")
    : "<article>Generated artifacts will appear here for review.</article>";
}

function renderArtifactBoard(board = {}) {
  const allArtifacts = board.artifacts || [];
  const groups = board.groups || [];
  const currentKind = artifactFilterKind.value || "all";
  const currentStatus = artifactFilterStatus.value || "all";
  const blockedOnly = artifactFilterBlocked.getAttribute("aria-pressed") === "true";

  syncArtifactFilters(board.filters || {}, currentKind, currentStatus);

  if (!allArtifacts.length) {
    selectedArtifactId = null;
    artifactBoardGroups.innerHTML = renderNoArtifactEmptyState("Generate artifacts to populate the board.");
    renderArtifactDetail();
    return;
  }

  if (!selectedArtifactId || !allArtifacts.some((artifact) => artifact.artifact_id === selectedArtifactId)) {
    selectedArtifactId = (board.selected_artifact || allArtifacts[0]).artifact_id;
  }

  const filteredGroups = groups
    .map((group) => ({
      ...group,
      artifacts: (group.artifacts || []).filter((artifact) => {
        const detail = allArtifacts.find((item) => item.artifact_id === artifact.artifact_id) || artifact;
        const kindMatches = artifactFilterKind.value === "all" || artifact.kind === artifactFilterKind.value;
        const statusMatches = artifactFilterStatus.value === "all" || artifact.status === artifactFilterStatus.value;
        const blockerMatches = !blockedOnly || artifact.blocker_count > 0 || detail.status === "blocked";
        return kindMatches && statusMatches && blockerMatches;
      }),
    }))
    .filter((group) => group.artifacts.length);

  artifactBoardGroups.innerHTML = filteredGroups.length
    ? filteredGroups
        .map(
          (group) => `
            <section class="artifact-group">
              <div class="artifact-group-header">
                <strong>${escapeHtml(group.label || titleCase(group.status))}</strong>
                <span>${escapeHtml(String(group.artifacts.length))}</span>
              </div>
              ${group.artifacts
                .map(
                  (artifact) => {
                    const treatment = artifact.treatment || {};
                    return `
                    <button class="artifact-board-card ${artifact.artifact_id === selectedArtifactId ? "is-selected" : ""}" type="button" data-artifact-id="${escapeHtml(artifact.artifact_id)}">
                      <h4>${escapeHtml(artifact.title)}</h4>
                      <p>${escapeHtml(treatment.label || titleCase(artifact.kind))} - ${escapeHtml(titleCase(artifact.status))} - ${escapeHtml(String(artifact.blocker_count))} blockers</p>
                    </button>
                  `;
                  },
                )
                .join("")}
            </section>
          `,
        )
        .join("")
    : renderNoArtifactEmptyState("No artifacts match current filters.");

  artifactBoardGroups.querySelectorAll("[data-artifact-id]").forEach((card) => {
    card.addEventListener("click", () => selectArtifact(card.dataset.artifactId));
  });

  renderArtifactDetail(allArtifacts.find((artifact) => artifact.artifact_id === selectedArtifactId));
}

function renderNoArtifactEmptyState(message) {
  return `<article class="artifact-board-empty">${escapeHtml(message)}</article>`;
}

function syncArtifactFilters(filters = {}, currentKind, currentStatus) {
  const kinds = filters.kinds || [];
  const statuses = filters.statuses || [];
  artifactFilterKind.innerHTML = ['<option value="all">All kinds</option>']
    .concat(kinds.map((kind) => `<option value="${escapeHtml(kind)}">${escapeHtml(titleCase(kind))}</option>`))
    .join("");
  artifactFilterStatus.innerHTML = ['<option value="all">All statuses</option>']
    .concat(statuses.map((status) => `<option value="${escapeHtml(status)}">${escapeHtml(titleCase(status))}</option>`))
    .join("");
  artifactFilterKind.value = kinds.includes(currentKind) ? currentKind : "all";
  artifactFilterStatus.value = statuses.includes(currentStatus) ? currentStatus : "all";
}

function selectArtifact(artifactId) {
  selectedArtifactId = artifactId;
  renderArtifactBoard((currentRunState && currentRunState.artifact_board) || {});
}

function renderArtifactDetail(artifact = null) {
  if (!artifact) {
    artifactDetailTitle.textContent = "No artifact selected";
    artifactDetailMeta.innerHTML = "<li>Awaiting generated artifact.</li>";
    artifactDetailWarning.classList.add("is-clear");
    artifactDetailWarning.textContent = "No dependency warnings.";
    artifactDetailBody.innerHTML = "<article>Artifact sections will appear here for review.</article>";
    return;
  }

  artifactDetailTitle.textContent = artifact.title;
  artifactDetailMeta.innerHTML = [
    (artifact.treatment && artifact.treatment.label) || titleCase(artifact.kind),
    titleCase(artifact.status),
    `Version ${artifact.version}`,
    artifact.include_in_export ? "Included in export" : "Excluded from export",
  ]
    .map((item) => `<li>${escapeHtml(item)}</li>`)
    .join("");

  const warnings = (artifact.dependency_warnings || []).map((warning) => warning.message);
  const blockers = artifact.blockers || [];
  const alerts = blockers.concat(warnings);
  artifactDetailWarning.classList.toggle("is-clear", alerts.length === 0);
  artifactDetailWarning.innerHTML = alerts.length
    ? blockers.map((blocker) => `<span>${escapeHtml(blocker)}</span>`).join(" ")
      + (artifact.dependency_warnings || [])
        .map(
          (warning) => `
            <span>${escapeHtml(warning.message)}</span>
            <button class="artifact-related-link" type="button" data-artifact-id="${escapeHtml(warning.artifact_id)}">${escapeHtml(warning.artifact_id)}</button>
          `,
        )
        .join(" ")
    : "No blockers or dependency warnings.";
  artifactDetailWarning.querySelectorAll("[data-artifact-id]").forEach((button) => {
    button.addEventListener("click", () => selectArtifact(button.dataset.artifactId));
  });

  const focusSection = artifact.treatment && artifact.treatment.review_focus
    ? `<article class="artifact-detail-section"><h4>Review Focus</h4><p>${escapeHtml(artifact.treatment.review_focus)}</p></article>`
    : "";
  const actions = artifact.review_actions || {};
  const approvalLabel = artifact.approval && artifact.approval.is_approved ? `Approved by ${artifact.approval.approved_by || "reviewer"}` : "Needs approval";
  const actionBar = `
    <div class="artifact-review-actions">
      <button class="primary-button" type="button" data-approve-artifact="${escapeHtml(artifact.artifact_id)}" ${actions.can_approve ? "" : "disabled"}>Approve</button>
      <button class="ghost-button" type="button" data-revise-artifact="${escapeHtml(artifact.artifact_id)}" ${actions.can_revise ? "" : "disabled"}>Revise</button>
      <span>${escapeHtml(approvalLabel)}</span>
    </div>
  `;
  artifactDetailBody.innerHTML = artifact.sections && artifact.sections.length
    ? actionBar
      + focusSection
      + artifact.sections
        .map(
          (section) => `
            <article class="artifact-detail-section">
              <h4>${escapeHtml(section.heading)}</h4>
              <p>${escapeHtml(section.body)}</p>
            </article>
          `,
        )
        .join("")
    : actionBar + "<article>No sections attached yet.</article>";

  artifactDetailBody.querySelectorAll("[data-approve-artifact]").forEach((button) => {
    button.addEventListener("click", () => approveArtifact(button.dataset.approveArtifact));
  });
  artifactDetailBody.querySelectorAll("[data-revise-artifact]").forEach((button) => {
    button.addEventListener("click", () => reviseArtifact(button.dataset.reviseArtifact));
  });
}

function renderExportReview(exportState = {}) {
  const included = exportState.included_artifacts || [];
  const requiredCount = exportState.required_artifact_count || included.length || 0;
  const approvedCount = exportState.approved_artifact_count || 0;
  const blockerCount = (exportState.blocker_count || 0) + (exportState.dependency_warning_count || 0);

  exportRequiredCount.textContent = `${included.length || 0}/${requiredCount}`;
  exportApprovedCount.textContent = `${approvedCount}/${requiredCount}`;
  exportBlockerCount.textContent = String(blockerCount);
  exportStateLabel.textContent = exportState.can_export ? "Ready" : "Blocked";
  exportButton.disabled = !exportState.can_export;
  exportButton.dataset.endpoint = exportState.export_endpoint || "";

  const alerts = [];
  if (!included.length) {
    alerts.push(["Artifacts pending", "Generate artifacts before export."]);
  }
  if (approvedCount < requiredCount) {
    alerts.push(["Approvals incomplete", "Approve all included artifacts before export."]);
  }
  if (blockerCount > 0) {
    alerts.push(["Dependencies unresolved", "Clear blockers and stale dependency warnings."]);
  }
  if (!alerts.length) {
    alerts.push(["Bundle ready", "Export can generate the Markdown handoff pack."]);
  }

  exportAlertList.innerHTML = alerts
    .map(
      ([title, body]) => `
        <article class="alert-card ${title === "Bundle ready" ? "success" : "danger"}">
          <h3>${escapeHtml(title)}</h3>
          <p>${escapeHtml(body)}</p>
        </article>
      `,
    )
    .join("");

  exportIncludedList.innerHTML = included.length
    ? included
        .map(
          (artifact) => `
            <article class="recommendation-card">
              <h3>${escapeHtml(artifact.title)}</h3>
              <p>${escapeHtml(titleCase(artifact.status))}</p>
            </article>
          `,
        )
        .join("")
    : `
      <article class="recommendation-card">
        <h3>No bundle yet</h3>
        <p>Generated artifacts will appear in this export list.</p>
      </article>
    `;
}

function renderMobileStageState(runState = {}) {
  const run = runState.run || {};
  const readiness = runState.readiness || {};
  const stage = run.stage ? titleCase(run.stage) : "Intake";
  const score = readiness.score == null ? "Pending" : `${readiness.score}/14`;
  mobileStageBar.querySelector("span").textContent = stage;
  mobileStageBar.querySelector("strong").textContent = score;
  mobileReviewReadiness.textContent = score;
  mobileReviewBlockers.textContent = String(readiness.blocker_count || 0);
}

function renderInlineError(message) {
  inlineErrorPanel.hidden = false;
  inlineErrorPanel.textContent = message;
}

function clearInlineError() {
  inlineErrorPanel.hidden = true;
  inlineErrorPanel.textContent = "";
}

function setActionLoading(button, isLoading, label) {
  button.disabled = isLoading;
  button.classList.toggle("is-loading", isLoading);
  if (label) {
    button.textContent = label;
  }
}

function toggleIntelligenceDrawer() {
  const isCollapsed = workspaceShell.dataset.rightRail === "collapsed";
  workspaceShell.dataset.rightRail = isCollapsed ? "expanded" : "collapsed";
  intelligenceDrawerToggle.setAttribute("aria-expanded", String(isCollapsed));
}

function renderDiagnostics(diagnostics = {}, fallbackAssumptions = []) {
  const assumptions = diagnostics.assumptions || fallbackAssumptions || [];
  const dependencyWarnings = diagnostics.dependency_warnings || [];
  renderList(assumptionList, assumptions.length ? assumptions : ["Clarification gate before generation"]);
  renderList(dependencyWarningList, dependencyWarnings.length ? dependencyWarnings : ["No dependency warnings yet"]);
  renderRiskMatrix(diagnostics.risk_matrix || {});
}

function renderRiskMatrix(riskMatrix = {}) {
  renderMatrixCells(unresolvedDimensionMatrix, riskMatrix.unresolved_dimensions || [], "unresolved");
  renderMatrixCells(dependencyHealthMatrix, riskMatrix.dependency_health || [], "healthy");
}

function renderMatrixCells(container, cells, fallbackState) {
  const visibleCells = cells.length ? cells : Array.from({ length: 9 }, () => ({ state: fallbackState, label: "" }));
  container.innerHTML = visibleCells
    .slice(0, 9)
    .map((cell) => `<span class="${escapeHtml(cell.state || fallbackState)}" title="${escapeHtml(cell.label || "")}"></span>`)
    .join("");
}

function renderResearchState(research = {}) {
  const mode = titleCase(research.mode || "pending");
  const reason = (research.reasons && research.reasons[0]) || "Research mode will stay pending until intake signal appears.";
  const findingCount = research.findings ? research.findings.length : 0;
  const firstFinding = research.findings && research.findings[0];
  const preview = firstFinding ? firstFinding.summary || firstFinding.title || firstFinding.finding || "" : "";
  researchState.textContent = `${mode}. ${research.completed ? `${findingCount} findings attached. ${preview}` : reason}`;
}

function renderArtifactCards(artifactCards) {
  if (!artifactCards.length) {
    artifactBand.innerHTML = `
      <article class="artifact-card surface-card">
        <div class="artifact-head">
          <p class="eyebrow">Artifact Card</p>
          <span class="artifact-status violet">Pipeline</span>
        </div>
        <h3>Artifacts Awaiting Generation</h3>
        <p>Brief, PRD, architecture, execution, QA, and decision log cards will populate after synthesis.</p>
        <ul class="artifact-meta">
          <li>Version pending</li>
          <li>Needs generation</li>
          <li>0 blockers</li>
        </ul>
      </article>
    `;
    return;
  }

  artifactBand.innerHTML = artifactCards
    .map((artifact, index) => {
      const treatment = artifact.treatment || {};
      const tone = treatment.tone || ["violet", "cyan", "lime"][index % 3];
      const label = treatment.short_label || artifact.kind;
      const focus = treatment.review_focus || `${titleCase(artifact.status)} artifact attributed to ${formatAttribution(artifact.attributed_to)}.`;
      return `
        <article class="artifact-card surface-card">
          <div class="artifact-head">
            <p class="eyebrow">Artifact Card</p>
            <span class="artifact-status ${escapeHtml(tone)}">${escapeHtml(label)}</span>
          </div>
          <h3>${escapeHtml(artifact.title)}</h3>
          <p>${escapeHtml(focus)}</p>
          <ul class="artifact-meta">
            <li>Version ${escapeHtml(String(artifact.version))}</li>
            <li>${escapeHtml(titleCase(artifact.status))}</li>
            <li>${escapeHtml(String(artifact.blocker_count))} blockers</li>
          </ul>
        </article>
      `;
    })
    .join("");
}

function renderActivityState(activity = {}) {
  const items = [];
  if (activity.current_job) {
    items.push(formatJob(activity.current_job));
  }
  (activity.completed_jobs || []).slice(-2).forEach((job) => items.push(formatJob(job)));
  (activity.failed_jobs || []).slice(-2).forEach((job) => items.push(formatJob(job)));

  const visibleItems = items.length ? items : ["Conductor waiting for intake", "PM adapter idle", "Architect idle"];
  activityStack.innerHTML = visibleItems
    .map((item) => `<div class="activity-item"><span></span> ${escapeHtml(item)}</div>`)
    .join("");
}

function renderKpiCards(runState = {}) {
  const artifactCards = runState.artifact_cards || [];
  const approved = artifactCards.filter((artifact) => artifact.status === "approved").length;
  const blockers = runState.readiness ? runState.readiness.blocker_count || 0 : 3;
  const researchCount = runState.research && runState.research.completed ? 1 : 0;
  const cards = [
    ["Artifacts", artifactCards.length || 7],
    ["Approved", approved],
    ["Blockers", blockers],
    ["Research", researchCount],
  ];

  kpiGrid.innerHTML = cards
    .map(
      ([label, value]) => `
        <div class="kpi-card">
          <span>${escapeHtml(label)}</span>
          <strong>${escapeHtml(String(value).padStart(2, "0"))}</strong>
        </div>
      `,
    )
    .join("");
}

async function startRun() {
  const initialPrompt = ideaInput.value.trim();
  if (!initialPrompt) {
    runPlaceholder.textContent = "Paste a fuzzy product idea first, then PM Max can start clarification.";
    ideaInput.focus();
    return;
  }

  clearInlineError();
  setActionLoading(startRunButton, true, "Starting...");
  try {
    const response = await apiFetch("/api/runs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ initial_prompt: initialPrompt, title: "Current Run" }),
    });
    const runState = await response.json();
    if (!response.ok) {
      renderInlineError((runState.error && runState.error.message) || "Clarification loading state failed.");
      return;
    }
    renderMetricStrip({ status: response.ok ? "ok" : "degraded" }, runState);
    renderRunState(runState);
  } catch (error) {
    renderInlineError("Clarification loading state failed.");
  } finally {
    setActionLoading(startRunButton, false, "Start Clarification");
  }
}

async function startGeneration() {
  const endpoint = generateArtifactsButton.dataset.endpoint;
  if (!endpoint) {
    return;
  }

  clearInlineError();
  setActionLoading(generateArtifactsButton, true, "Generating...");
  try {
    const response = await apiFetch(endpoint, { method: "POST" });
    const runState = await response.json();
    if (!response.ok) {
      renderInlineError((runState.error && runState.error.message) || "Generation loading state failed.");
      return;
    }
    renderMetricStrip({ status: response.ok ? "ok" : "degraded" }, runState);
    renderRunState(runState);
  } catch (error) {
    renderInlineError("Generation loading state failed.");
  } finally {
    setActionLoading(generateArtifactsButton, false, "Generate Artifacts");
  }
}

async function approveArtifact(artifactId) {
  clearInlineError();
  const response = await apiFetch(`/api/artifacts/${encodeURIComponent(artifactId)}/approve`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ approved_by: "reviewer" }),
  });
  const runState = await response.json();
  if (!response.ok) {
    renderInlineError((runState.error && runState.error.message) || "Approval failed.");
  }
  renderMetricStrip({ status: response.ok ? "ok" : "degraded" }, runState);
  renderRunState(runState);
}

async function reviseArtifact(artifactId) {
  const instruction = window.prompt("Revision instruction");
  if (!instruction || !instruction.trim()) {
    return;
  }
  clearInlineError();
  const response = await apiFetch(`/api/artifacts/${encodeURIComponent(artifactId)}/revise`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ instruction: instruction.trim(), requested_by: "reviewer" }),
  });
  const runState = await response.json();
  if (!response.ok) {
    renderInlineError((runState.error && runState.error.message) || "Revision failed.");
  }
  renderMetricStrip({ status: response.ok ? "ok" : "degraded" }, runState);
  renderRunState(runState);
}

async function exportHandoffPack() {
  const endpoint = exportButton.dataset.endpoint;
  if (!endpoint) {
    return;
  }
  clearInlineError();
  setActionLoading(exportButton, true, "Exporting...");
  try {
    const response = await apiFetch(endpoint, { method: "POST" });
    const runState = await response.json();
    if (!response.ok) {
      renderInlineError((runState.error && runState.error.message) || "Export is blocked.");
      renderMetricStrip({ status: "degraded" }, runState);
      renderRunState(runState);
      return;
    }
    renderMetricStrip({ status: response.ok ? "ok" : "degraded" }, runState);
    renderRunState(runState);
  } catch (error) {
    renderInlineError("Export is blocked.");
  } finally {
    exportButton.classList.remove("is-loading");
    exportButton.textContent = "Export Handoff Pack";
    exportButton.disabled = !(
      currentRunState
      && currentRunState.export_state
      && currentRunState.export_state.can_export
    );
  }
}

async function bootWorkspace() {
  try {
    const healthResponse = await fetch("/health");
    const health = await healthResponse.json();
    authConfig = health.auth || { mode: "disabled", supabase_url: "", supabase_anon_key: "" };
    logoutButton.hidden = authConfig.mode !== "supabase" || !getAccessToken();
    if (authConfig.mode === "supabase" && !getAccessToken()) {
      renderMetricStrip(health);
      renderRunPlaceholder();
      renderAuthGate();
      return;
    }

    const runResponse = await apiFetch("/api/runs/current");
    if (runResponse.status === 401) {
      renderMetricStrip(health);
      renderRunPlaceholder();
      renderAuthGate("Session expired. Sign in again.");
      return;
    }
    const runState = await runResponse.json();
    renderMetricStrip(health, runState);

    if (!runState.run) {
      renderRunPlaceholder();
      return;
    }
    renderRunState(runState);
  } catch (error) {
    renderMetricStrip({ status: "degraded" });
    renderRunPlaceholder();
    renderInlineError("Unable to load PM Max state.");
  }
}

async function apiFetch(input, options = {}) {
  const headers = new Headers(options.headers || {});
  const token = getAccessToken();
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  const response = await fetch(input, { ...options, headers });
  if (response.status === 401 && authConfig.mode === "supabase") {
    clearAccessToken();
    renderAuthGate("Session expired. Sign in again.");
  }
  return response;
}

async function signInWithSupabase(event) {
  event.preventDefault();
  clearInlineError();
  setActionLoading(loginButton, true, "Signing in...");
  authStatus.textContent = "";
  try {
    const email = loginEmail.value.trim();
    const password = loginPassword.value;
    if (!email || !password) {
      authStatus.textContent = "Email and password are required.";
      return;
    }
    if (!authConfig.supabase_url || !authConfig.supabase_anon_key) {
      authStatus.textContent = "Supabase auth is not configured.";
      return;
    }

    const response = await fetch(`${authConfig.supabase_url.replace(/\/$/, "")}/auth/v1/token?grant_type=password`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "apikey": authConfig.supabase_anon_key,
        "Authorization": `Bearer ${authConfig.supabase_anon_key}`,
      },
      body: JSON.stringify({ email, password }),
    });
    const payload = await response.json();
    if (!response.ok || !payload.access_token) {
      authStatus.textContent = "Sign in failed. Check the email and password.";
      return;
    }
    setAccessToken(payload.access_token);
    hideAuthGate();
    await bootWorkspace();
  } catch (error) {
    authStatus.textContent = "Sign in failed. Check the connection and try again.";
  } finally {
    setActionLoading(loginButton, false, "Sign In");
  }
}

function signOut() {
  clearAccessToken();
  renderAuthGate("Signed out.");
  renderRunPlaceholder();
}

function renderAuthGate(message = "") {
  authGate.hidden = false;
  logoutButton.hidden = true;
  authStatus.textContent = message;
  loginPassword.value = "";
  loginEmail.focus();
}

function hideAuthGate() {
  authGate.hidden = true;
  logoutButton.hidden = authConfig.mode !== "supabase";
  authStatus.textContent = "";
}

function getAccessToken() {
  try {
    return window.sessionStorage.getItem(TOKEN_STORAGE_KEY);
  } catch (error) {
    return "";
  }
}

function setAccessToken(token) {
  try {
    window.sessionStorage.setItem(TOKEN_STORAGE_KEY, token);
  } catch (error) {
    authStatus.textContent = "Browser session storage is unavailable.";
  }
}

function clearAccessToken() {
  try {
    window.sessionStorage.removeItem(TOKEN_STORAGE_KEY);
  } catch (error) {
    return;
  }
}

function renderList(container, items) {
  container.innerHTML = items.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
}

function formatJob(job) {
  const status = job.error ? `failed: ${job.error}` : job.message || titleCase(job.status);
  return `${titleCase(job.kind)} ${status}`;
}

function formatAttribution(value) {
  if (Array.isArray(value)) {
    return value.join(", ") || "PM Max";
  }
  return value || "PM Max";
}

function titleCase(value) {
  return String(value)
    .replaceAll("_", " ")
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

startRunButton.addEventListener("click", startRun);
loginForm.addEventListener("submit", signInWithSupabase);
logoutButton.addEventListener("click", signOut);
generateArtifactsButton.addEventListener("click", startGeneration);
exportButton.addEventListener("click", exportHandoffPack);
artifactFilterKind.addEventListener("change", () => renderArtifactBoard((currentRunState && currentRunState.artifact_board) || {}));
artifactFilterStatus.addEventListener("change", () => renderArtifactBoard((currentRunState && currentRunState.artifact_board) || {}));
artifactFilterBlocked.addEventListener("click", () => {
  const isPressed = artifactFilterBlocked.getAttribute("aria-pressed") === "true";
  artifactFilterBlocked.setAttribute("aria-pressed", String(!isPressed));
  renderArtifactBoard((currentRunState && currentRunState.artifact_board) || {});
});
intelligenceDrawerToggle.addEventListener("click", toggleIntelligenceDrawer);
bootWorkspace();
