from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
STATIC_ROOT = REPO_ROOT / "metagpt" / "ext" / "pm_max" / "web" / "static"


def test_shell_html_contains_first_prototype_layout():
    html = (STATIC_ROOT / "index.html").read_text(encoding="utf-8")

    assert 'data-shell="workspace"' in html
    assert 'data-panel="left-rail"' in html
    assert 'data-panel="status-strip"' in html
    assert 'data-panel="center-canvas"' in html
    assert 'data-panel="intelligence-rail"' in html
    assert 'data-panel="artifact-cards"' in html
    assert 'data-panel="pre-export-review"' in html
    assert 'data-panel="risk-matrix"' in html
    assert "mission-canvas" in html
    assert "Current Run" in html
    assert "Readiness" in html
    assert "Decision Log" in html
    assert "Pre-Export Review" in html
    assert "Current Run" in html
    assert "Structured Brief" in html


def test_shell_css_contains_command_center_tokens():
    css = (STATIC_ROOT / "app.css").read_text(encoding="utf-8")

    assert "--shell-bg" in css
    assert "--shell-edge" in css
    assert "--violet" in css
    assert ".workspace-shell" in css
    assert ".mission-canvas" in css
    assert ".artifact-card" in css
    assert ".artifact-status.amber" in css
    assert ".artifact-status.indigo" in css
    assert ".artifact-status.rose" in css
    assert ".artifact-status.silver" in css
    assert ".pre-export-review" in css
    assert ".risk-matrix" in css


def test_shell_js_boots_health_check_and_empty_run_state():
    js = (STATIC_ROOT / "app.js").read_text(encoding="utf-8")

    assert 'fetch("/health")' in js
    assert 'apiFetch("/api/runs/current")' in js
    assert "No active run yet" in js
    assert "renderMetricStrip" in js
    assert "renderRunPlaceholder" in js


def test_shell_html_exposes_live_state_hooks():
    html = (STATIC_ROOT / "index.html").read_text(encoding="utf-8")

    assert 'id="start-run-button"' in html
    assert 'id="artifact-band"' in html
    assert 'id="readiness-score"' in html
    assert 'id="readiness-summary"' in html
    assert 'id="blocker-list"' in html
    assert 'id="assumption-list"' in html
    assert 'id="dependency-warning-list"' in html
    assert 'id="activity-stack"' in html
    assert 'id="kpi-grid"' in html
    assert 'id="clarification-question"' in html
    assert 'id="clarification-answer-thread"' in html
    assert 'id="brief-summary-list"' in html
    assert 'id="clarification-why"' in html
    assert 'id="synthesis-workspace"' in html
    assert 'id="synthesis-definition-list"' in html
    assert 'id="synthesis-gap-list"' in html
    assert 'id="generate-artifacts-button"' in html
    assert 'id="artifact-review-workspace"' in html
    assert 'id="artifact-review-list"' in html
    assert 'id="artifact-review-summary"' in html
    assert 'id="unresolved-dimension-matrix"' in html
    assert 'id="dependency-health-matrix"' in html
    assert 'id="artifact-board-view"' in html
    assert 'id="artifact-board-groups"' in html
    assert 'id="artifact-filter-kind"' in html
    assert 'id="artifact-filter-status"' in html
    assert 'id="artifact-filter-blocked"' in html
    assert 'id="artifact-detail-view"' in html
    assert 'id="artifact-detail-title"' in html
    assert 'id="artifact-detail-meta"' in html
    assert 'id="artifact-detail-body"' in html
    assert 'id="artifact-detail-warning"' in html


def test_shell_js_wires_run_payload_to_locked_shell():
    js = (STATIC_ROOT / "app.js").read_text(encoding="utf-8")

    assert 'apiFetch("/api/runs", {' in js
    assert 'method: "POST"' in js
    assert "renderRunState" in js
    assert "renderResearchState" in js
    assert "renderArtifactCards" in js
    assert "renderActivityState" in js
    assert "renderKpiCards" in js
    assert "renderDiagnostics" in js
    assert "renderRiskMatrix" in js
    assert "renderClarificationWorkspace" in js
    assert "renderSynthesisWorkspace" in js
    assert "renderArtifactReviewWorkspace" in js
    assert "renderArtifactBoard" in js
    assert "renderArtifactDetail" in js
    assert "selectArtifact" in js
    assert "artifact.treatment" in js
    assert "startGeneration" in js
    assert "setWorkspaceMode" in js
    assert "readiness.blocker_count" in js


def test_shell_html_exposes_responsive_and_error_state_hooks():
    html = (STATIC_ROOT / "index.html").read_text(encoding="utf-8")

    assert 'id="auth-gate"' in html
    assert 'id="login-email"' in html
    assert 'id="login-password"' in html
    assert 'id="login-button"' in html
    assert 'id="logout-button"' in html
    assert 'id="intelligence-drawer-toggle"' in html
    assert 'id="mobile-stage-bar"' in html
    assert 'id="mobile-review-sheet"' in html
    assert 'id="inline-error-panel"' in html
    assert 'id="export-button"' in html


def test_shell_css_contains_tablet_and_mobile_review_rules():
    css = (STATIC_ROOT / "app.css").read_text(encoding="utf-8")

    assert ".auth-gate" in css
    assert ".auth-card" in css
    assert ".auth-status" in css
    assert ".workspace-shell[data-right-rail=\"collapsed\"] .intelligence-rail" in css
    assert ".mobile-stage-bar" in css
    assert ".mobile-review-sheet" in css
    assert "@media (max-width: 1120px)" in css
    assert "@media (max-width: 820px)" in css
    assert ".artifact-band" in css and "overflow-x" in css
    assert ".inline-error-panel" in css
    assert ".is-loading" in css


def test_shell_js_wires_loading_empty_error_and_responsive_states():
    js = (STATIC_ROOT / "app.js").read_text(encoding="utf-8")

    assert "signInWithSupabase" in js
    assert "apiFetch" in js
    assert "Authorization" in js
    assert "sessionStorage" in js
    assert "/auth/v1/token?grant_type=password" in js
    assert "renderAuthGate" in js
    assert "renderInlineError" in js
    assert "clearInlineError" in js
    assert "setActionLoading" in js
    assert "renderMobileStageState" in js
    assert "toggleIntelligenceDrawer" in js
    assert "renderNoArtifactEmptyState" in js
    assert "Export is blocked" in js
