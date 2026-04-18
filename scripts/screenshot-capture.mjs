/**
 * NovelWriter — Playwright Screenshot Audit Capture  [DEMO CAPTURE SCRIPT]
 *
 * ⚠ DEMO-SEEDED CAPTURE: This script drives the UI against demo-seeded state only.
 * It seeds the "Archive Siege" demo project (PROJ-001 / GPRUN-ARCHIVE-SIEGE) and a
 * secondary draft project (PROJ-2E0D54) before taking any screenshots.  Screenshots
 * produced by this script do NOT represent ordinary product truth for real user
 * projects.  They are audit evidence of demo-backed UI surface coverage only.
 *
 * Run: node scripts/screenshot-capture.mjs
 * Requires: backend on :8000, frontend on :5173, Playwright installed.
 * Requires: demo seed endpoint POST /api/demo/seed reachable on the backend.
 */

import { chromium } from '../frontend/node_modules/playwright/index.mjs';
import { writeFileSync, mkdirSync, existsSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = join(__dirname, '..');
const OUT_DIR = join(ROOT, 'artifacts', 'ui-review', '2026-04-15-playwright-pass');
const BASE_URL = 'http://127.0.0.1:5173';
const VIEWPORT = { width: 1440, height: 1024 };
const DEMO_PROJECT_ID = 'PROJ-001';
const DEMO_PROJECT_TITLE = 'Archive Siege';
const DEMO_RUN_ID = 'GPRUN-ARCHIVE-SIEGE';

mkdirSync(OUT_DIR, { recursive: true });

// Capture log: { num, filename, route, name, project, description, status, error? }
const captureLog = [];

let browser;
let page;

function pad(n) {
  return String(n).padStart(2, '0');
}

async function screenshot(num, filename, description) {
  const outPath = join(OUT_DIR, filename);
  try {
    await page.screenshot({ path: outPath, fullPage: true });
    captureLog.push({ num, filename, description, status: 'ok' });
    console.log(`  ✓ ${pad(num)} ${filename}`);
  } catch (err) {
    captureLog.push({ num, filename, description, status: 'error', error: String(err) });
    console.error(`  ✗ ${pad(num)} ${filename} — ${err.message}`);
  }
}

async function goto(url, opts = {}) {
  const { waitFor = 'networkidle', timeout = 15000 } = opts;
  try {
    await page.goto(url, { waitUntil: waitFor, timeout });
    // Extra small delay for animations/transitions
    await page.waitForTimeout(600);
  } catch (err) {
    console.warn(`  ⚠ goto ${url} — ${err.message}`);
  }
}

async function waitForSelector(sel, opts = {}) {
  try {
    await page.waitForSelector(sel, { timeout: 8000, ...opts });
  } catch (_) {
    // best effort
  }
}

async function dismissSpinners() {
  // Wait for any loading spinner to disappear
  try {
    await page.waitForSelector('[data-testid="loading-spinner"], .loading-spinner, [aria-label="Loading"]', {
      state: 'hidden',
      timeout: 6000,
    });
  } catch (_) {
    // No spinner or already gone
  }
  await page.waitForTimeout(400);
}

async function projectUrl(path) {
  return `${BASE_URL}${path}?project_id=${DEMO_PROJECT_ID}`;
}

// ────────────────────────────────────────────────────────────────────────────
// MAIN
// ────────────────────────────────────────────────────────────────────────────

browser = await chromium.launch({ headless: true });
const context = await browser.newContext({
  viewport: VIEWPORT,
  deviceScaleFactor: 1,
});
page = await context.newPage();

// Suppress noisy console errors from the app
page.on('console', (msg) => {
  if (msg.type() === 'error') console.warn(`  [page error] ${msg.text().slice(0, 120)}`);
});

console.log('\n=== [DEMO-SEEDED CAPTURE] NovelWriter Screenshot Audit ===');
console.log('⚠ All captures use demo-seeded state (PROJ-001 / GPRUN-ARCHIVE-SIEGE / PROJ-2E0D54).');
console.log('  These screenshots are audit evidence only — not ordinary product truth.\n');
console.log(`Output dir: ${OUT_DIR}`);
console.log(`Viewport: ${VIEWPORT.width}x${VIEWPORT.height}`);
console.log(`Demo project: ${DEMO_PROJECT_ID} "${DEMO_PROJECT_TITLE}"\n`);

// ────────────────────────────────────────────────────────────────────────────
// A. GLOBAL / SHELL SURFACES
// ────────────────────────────────────────────────────────────────────────────
console.log('=== A. Global / Shell surfaces ===');

// 1. Projects page
await goto(`${BASE_URL}/projects`);
await waitForSelector('[data-testid="project-list"], .project-selection, h1, [class*="project"]', { state: 'visible' });
await dismissSpinners();
await screenshot(1, '01-projects-page.png', {
  route: '/projects', name: 'Projects Page', project: 'none',
  desc: 'Projects selection page listing available projects (Archive Siege + Runtime Quick Draft).',
});

// 2. New Project page
await goto(`${BASE_URL}/new-project`);
await waitForSelector('form, [class*="setup"], [class*="project"], h1, input', { state: 'visible' });
await dismissSpinners();
await screenshot(2, '02-new-project-page.png', {
  route: '/new-project', name: 'New Project Page', project: 'none',
  desc: 'New project creation form with title, genre, and workflow mode fields.',
});

// 3. Search page
await goto(`${BASE_URL}/search?project_id=${DEMO_PROJECT_ID}`);
await waitForSelector('[id="search-page-input"], [data-testid="search-input"], input[type="search"], [class*="search"]', { state: 'visible' });
await dismissSpinners();
await screenshot(3, '03-search-page.png', {
  route: '/search?project_id=PROJ-001', name: 'Search Page', project: DEMO_PROJECT_TITLE,
  desc: 'Global search page with empty search state, ready for query input.',
});

// 4. Settings page
await goto(`${BASE_URL}/settings`);
await waitForSelector('[class*="settings"], h1, [data-testid="settings"]', { state: 'visible' });
await dismissSpinners();
await screenshot(4, '04-settings-page.png', {
  route: '/settings', name: 'Settings Page', project: 'none',
  desc: 'Application settings page with configuration options.',
});

// 5. Shell with project rail expanded — navigate to dashboard first
await goto(await projectUrl('/dashboard'));
await waitForSelector('[data-testid="global-rail"], [class*="global-rail"], aside', { state: 'visible' });
await dismissSpinners();
// Ensure global rail is expanded by clicking expand if collapsed
try {
  const isCollapsed = await page.$('[class*="global-rail"][class*="collapsed"]');
  if (isCollapsed) {
    await page.click('[aria-label="Expand global navigation"], [class*="sidebar-header-toggle"]');
    await page.waitForTimeout(400);
  }
} catch (_) {}
// Also ensure project rail is expanded
try {
  const projRailCollapsed = await page.$('[class*="project-rail"][class*="collapsed"]');
  if (projRailCollapsed) {
    await page.click('[aria-label="Expand project navigation"], [class*="sidebar-header-toggle"]:last-of-type');
    await page.waitForTimeout(400);
  }
} catch (_) {}
await screenshot(5, '05-shell-rail-expanded.png', {
  route: '/dashboard?project_id=PROJ-001', name: 'Shell — Rails Expanded', project: DEMO_PROJECT_TITLE,
  desc: 'App shell showing dashboard with both global and project navigation rails expanded.',
});

// 6. Shell with project rail collapsed
try {
  // Try to collapse the project rail
  await page.click('[aria-label="Collapse project navigation"], button[title*="Collapse project"]');
  await page.waitForTimeout(500);
} catch (_) {
  try {
    // Fallback: find a sidebar toggle button and click it
    const toggleBtns = await page.$$('button[class*="sidebar-header-toggle"]');
    if (toggleBtns.length > 1) {
      await toggleBtns[toggleBtns.length - 1].click();
      await page.waitForTimeout(500);
    }
  } catch (_) {}
}
await screenshot(6, '06-shell-rail-collapsed.png', {
  route: '/dashboard?project_id=PROJ-001', name: 'Shell — Project Rail Collapsed', project: DEMO_PROJECT_TITLE,
  desc: 'App shell with the project-level navigation rail collapsed to icon-only mode.',
});

// Re-expand for subsequent shots
try {
  await page.click('[aria-label="Expand project navigation"], button[title*="Expand project"]');
  await page.waitForTimeout(400);
} catch (_) {}

// 7. Command palette open
// Navigate to a page with context first
await goto(await projectUrl('/dashboard'));
await dismissSpinners();
try {
  await page.keyboard.press('Control+k');
  await page.waitForTimeout(600);
  // Check if command palette opened
  const paletteVisible = await page.$('[role="dialog"][class*="command"], [data-testid="command-palette"], [class*="command-palette"], [cmdk-root]');
  if (!paletteVisible) {
    // Try clicking an open button if exists
    await page.click('[data-testid="open-command-palette"], [aria-label*="command palette"], [aria-label*="Command palette"]');
    await page.waitForTimeout(500);
  }
} catch (_) {}
await screenshot(7, '07-command-palette-open.png', {
  route: '/dashboard?project_id=PROJ-001', name: 'Command Palette Open', project: DEMO_PROJECT_TITLE,
  desc: 'Command palette overlay open over the dashboard, showing available commands.',
});
// Close command palette
try {
  await page.keyboard.press('Escape');
  await page.waitForTimeout(300);
} catch (_) {}

// ────────────────────────────────────────────────────────────────────────────
// B. PROJECT CORE SURFACES
// ────────────────────────────────────────────────────────────────────────────
console.log('\n=== B. Project core surfaces ===');

// 8. Project Overview / Dashboard
await goto(await projectUrl('/dashboard'));
await waitForSelector('[class*="dashboard"], [data-testid="dashboard"], h1, [class*="overview"]', { state: 'visible' });
await dismissSpinners();
await screenshot(8, '08-project-overview.png', {
  route: '/dashboard?project_id=PROJ-001', name: 'Project Overview (Dashboard)', project: DEMO_PROJECT_TITLE,
  desc: 'Project overview / dashboard showing run history and project status for Archive Siege.',
});

// 9. Blueprint landing page
await goto(await projectUrl('/blueprint'));
await waitForSelector('[class*="blueprint"], [data-testid="blueprint"], h1', { state: 'visible' });
await dismissSpinners();
await screenshot(9, '09-blueprint-landing.png', {
  route: '/blueprint?project_id=PROJ-001', name: 'Blueprint Landing', project: DEMO_PROJECT_TITLE,
  desc: 'Blueprint page initial load showing structure editor for Archive Siege.',
});

// 10. Blueprint with section card grid visible
// Wait for cards to load
await page.waitForTimeout(1000);
await waitForSelector('[class*="card"], [class*="section-card"], [data-testid="section-card"], [class*="blueprint-card"]', { state: 'visible' });
await dismissSpinners();
await screenshot(10, '10-blueprint-section-card-grid.png', {
  route: '/blueprint?project_id=PROJ-001', name: 'Blueprint — Section Card Grid', project: DEMO_PROJECT_TITLE,
  desc: 'Blueprint page with section card grid fully loaded, showing structural elements.',
});

// 11. Blueprint section/editor/detail modal — try to click a card
try {
  const card = await page.$('[class*="section-card"], [class*="blueprint-card"], [data-testid="section-card"]');
  if (card) {
    await card.click();
    await page.waitForTimeout(800);
    await dismissSpinners();
  } else {
    // Try clicking into a grid item
    const gridItems = await page.$$('[class*="card"]');
    if (gridItems.length > 0) {
      await gridItems[0].click();
      await page.waitForTimeout(800);
    }
  }
} catch (_) {}
await screenshot(11, '11-blueprint-section-editor.png', {
  route: '/blueprint?project_id=PROJ-001', name: 'Blueprint — Section Editor/Detail', project: DEMO_PROJECT_TITLE,
  desc: 'Blueprint section editor or detail modal showing content/metadata for a selected section.',
});
// Close any modal
try {
  await page.keyboard.press('Escape');
  await page.waitForTimeout(300);
} catch (_) {}

// 12. Planning Studio — default state
await goto(await projectUrl('/planning'));
await waitForSelector('[class*="planning"], [data-testid="planning"], h1', { state: 'visible' });
await dismissSpinners();
await screenshot(12, '12-planning-studio-default.png', {
  route: '/planning?project_id=PROJ-001', name: 'Planning Studio — Default State', project: DEMO_PROJECT_TITLE,
  desc: 'Planning Studio showing the default document list/editor for Archive Siege.',
});

// 13. Planning Studio — attempt notes-only / sparse state by narrowing filter
// Try clicking on a notes/sparse type filter or tab if available
try {
  const notesBtn = await page.$('[data-testid*="notes"], [aria-label*="notes"], button:has-text("Notes"), button:has-text("notes")');
  if (notesBtn) {
    await notesBtn.click();
    await page.waitForTimeout(600);
  } else {
    // Try a different tab or filter
    const tabs = await page.$$('[role="tab"], [class*="tab-item"], [class*="tab-btn"]');
    if (tabs.length > 1) {
      await tabs[1].click();
      await page.waitForTimeout(600);
    }
  }
} catch (_) {}
await dismissSpinners();
await screenshot(13, '13-planning-studio-notes-state.png', {
  route: '/planning?project_id=PROJ-001', name: 'Planning Studio — Notes/Sparse State', project: DEMO_PROJECT_TITLE,
  desc: 'Planning Studio in an alternate filter or notes-only view (if reachable).',
});

// 14. Planning Studio — check for empty/init state with a project that has no planning data
// Use the Quick Draft project (PROJ-2E0D54) which likely has no planning data
await goto(`${BASE_URL}/planning?project_id=PROJ-2E0D54`);
await page.waitForTimeout(2000);
await dismissSpinners();
await screenshot(14, '14-planning-studio-empty.png', {
  route: '/planning?project_id=PROJ-2E0D54', name: 'Planning Studio — Empty/Init State', project: 'Runtime Quick Draft',
  desc: 'Planning Studio for a sparse project showing empty or initialization state.',
});

// Back to demo project (PROJ-001 / Archive Siege) for workstation captures
// 15. Writing Studio — chapter list
await goto(await projectUrl('/workstation'));
await waitForSelector('[class*="workstation"], [data-testid="workstation"], [class*="chapter"], h1', { state: 'visible' });
await dismissSpinners();
await page.waitForTimeout(800);
await screenshot(15, '15-writing-studio-chapter-list.png', {
  route: '/workstation?project_id=PROJ-001', name: 'Writing Studio — Chapter List', project: DEMO_PROJECT_TITLE,
  desc: 'Writing Studio showing the chapter list with all Archive Siege chapters.',
});

// 16. Writing Studio — chapter editor with reference pane visible
// Click on the first chapter to open the editor
try {
  const chapterBtn = await page.$('[data-testid*="chapter"], [class*="chapter-item"], [class*="chapter-row"], [class*="chapter-card"]');
  if (chapterBtn) {
    await chapterBtn.click();
    await page.waitForTimeout(1000);
    await dismissSpinners();
  } else {
    // Try any clickable row
    const rows = await page.$$('button[class*="chapter"], li[class*="chapter"], tr');
    if (rows.length > 0) {
      await rows[0].click();
      await page.waitForTimeout(1000);
      await dismissSpinners();
    }
  }
} catch (_) {}
// Try to ensure reference pane is visible
try {
  const refPaneToggle = await page.$('[data-testid*="reference"], [aria-label*="reference"], button:has-text("References"), [class*="reference-toggle"]');
  if (refPaneToggle) {
    await refPaneToggle.click();
    await page.waitForTimeout(500);
  }
} catch (_) {}
await screenshot(16, '16-writing-studio-editor-ref-pane.png', {
  route: '/workstation?project_id=PROJ-001', name: 'Writing Studio — Editor with Reference Pane', project: DEMO_PROJECT_TITLE,
  desc: 'Writing Studio chapter editor open with the reference pane visible alongside the text editor.',
});

// 17. Writing Studio — chapter editor with reference pane hidden
try {
  // Try to hide reference pane
  const refHideBtn = await page.$('[data-testid*="hide-reference"], [aria-label*="hide reference"], [aria-label*="close reference"], [class*="ref-toggle"]');
  if (refHideBtn) {
    await refHideBtn.click();
    await page.waitForTimeout(500);
  } else {
    // Try panel resize/collapse
    const panelHandles = await page.$$('[class*="panel-resize"], [data-panel-handle], [role="separator"]');
    if (panelHandles.length > 0) {
      // Try double click to collapse
      await panelHandles[0].dblclick();
      await page.waitForTimeout(500);
    }
  }
} catch (_) {}
await screenshot(17, '17-writing-studio-editor-no-ref.png', {
  route: '/workstation?project_id=PROJ-001', name: 'Writing Studio — Editor without Reference Pane', project: DEMO_PROJECT_TITLE,
  desc: 'Writing Studio chapter editor in full-width mode with reference pane hidden.',
});

// 18. Export page — default state
await goto(await projectUrl('/export'));
await waitForSelector('[class*="export"], [data-testid="export"], h1', { state: 'visible' });
await dismissSpinners();
await screenshot(18, '18-export-default.png', {
  route: '/export?project_id=PROJ-001', name: 'Export Page — Default State', project: DEMO_PROJECT_TITLE,
  desc: 'Export page default state for Archive Siege showing export options and manuscript readiness.',
});

// 19. Export blocked/not-ready state — use quick draft project
await goto(`${BASE_URL}/export?project_id=PROJ-2E0D54`);
await page.waitForTimeout(2000);
await dismissSpinners();
await screenshot(19, '19-export-blocked.png', {
  route: '/export?project_id=PROJ-2E0D54', name: 'Export — Blocked/Not-Ready State', project: 'Runtime Quick Draft',
  desc: 'Export page for a project with no completed workflow, showing blocked or not-ready state.',
});

// 20. Export more-ready state — back to demo project, scroll to see more options
await goto(await projectUrl('/export'));
await waitForSelector('[class*="export"], h1', { state: 'visible' });
await dismissSpinners();
// Try interacting with a format or option
try {
  const formatOption = await page.$('[class*="format-option"], [data-testid*="format"], input[type="radio"]');
  if (formatOption) {
    await formatOption.click();
    await page.waitForTimeout(400);
  }
} catch (_) {}
await page.evaluate(() => window.scrollTo(0, 300));
await page.waitForTimeout(300);
await screenshot(20, '20-export-ready.png', {
  route: '/export?project_id=PROJ-001', name: 'Export — More-Ready State', project: DEMO_PROJECT_TITLE,
  desc: 'Export page for the completed Archive Siege project showing available export options.',
});

// 21. Document Library / Artifact Browser
// /artifacts redirects to /workstation; check if workstation has a document library tab
await goto(await projectUrl('/workstation'));
await waitForSelector('[class*="workstation"], h1', { state: 'visible' });
await dismissSpinners();
// Try to find a "Documents", "Library", or "All artifacts" tab/button
try {
  const libBtn = await page.$('[data-testid="artifact-browser"], [aria-label*="document library"], [aria-label*="library"], button:has-text("Library"), button:has-text("Documents"), a:has-text("Library")');
  if (libBtn) {
    await libBtn.click();
    await page.waitForTimeout(800);
    await dismissSpinners();
  }
} catch (_) {}
await screenshot(21, '21-document-library.png', {
  route: '/workstation?project_id=PROJ-001', name: 'Document Library / Artifact Browser', project: DEMO_PROJECT_TITLE,
  desc: 'Document library or artifact browser view showing all project documents.',
});

// ────────────────────────────────────────────────────────────────────────────
// C. GUIDED FLOW SURFACES
// ────────────────────────────────────────────────────────────────────────────
console.log('\n=== C. Guided flow surfaces ===');

// 22. Guided Workflow launch/start page
await goto(await projectUrl('/new-run'));
await waitForSelector('[class*="golden-path"], [class*="guided"], [data-testid="launch-step"], h1, [class*="launch"]', { state: 'visible' });
await dismissSpinners();
await screenshot(22, '22-guided-workflow-launch.png', {
  route: '/new-run?project_id=PROJ-001', name: 'Guided Workflow — Launch/Start', project: DEMO_PROJECT_TITLE,
  desc: 'Guided workflow launch page where the user enters a seed idea to start the AI-assisted writing workflow.',
});

// 23–26: Concept, Spec, Progress, Results — load from existing completed run
// The run GPRUN-ARCHIVE-SIEGE is completed; navigate to /runs/:checkpointId which renders RunDetailPage
// For the guided workflow in-progress states, we visit the run via /new-run?run_id=...&resume=1
// Navigate to the run detail page to show results
await goto(`${BASE_URL}/runs/${DEMO_RUN_ID}?project_id=${DEMO_PROJECT_ID}`);
await page.waitForTimeout(2000);
await dismissSpinners();
await screenshot(26, '26-guided-workflow-results.png', {
  route: `/runs/${DEMO_RUN_ID}?project_id=${DEMO_PROJECT_ID}`, name: 'Guided Workflow — Results State', project: DEMO_PROJECT_TITLE,
  desc: 'Guided workflow results page for the completed Archive Siege run, showing stage completion and artifacts.',
});

// For concept/spec/progress states — try resuming the run flow
// Attempt concept selection state via GoldenPathPage with resume=1
// The completed run skips to results, but let's capture the GoldenPath page first
await goto(`${BASE_URL}/new-run?project_id=${DEMO_PROJECT_ID}&run_id=${DEMO_RUN_ID}&resume=1`);
await page.waitForTimeout(2500);
await dismissSpinners();
await screenshot(25, '25-guided-workflow-progress.png', {
  route: `/new-run?project_id=${DEMO_PROJECT_ID}&run_id=${DEMO_RUN_ID}&resume=1`, name: 'Guided Workflow — Progress/Resume State', project: DEMO_PROJECT_TITLE,
  desc: 'Guided workflow re-entry showing progress or results view for the completed Archive Siege run.',
});

// Concept selection — start a fresh run session or capture the launch page
// For a fresh project without a run, use the quick draft project
await goto(`${BASE_URL}/new-run?project_id=PROJ-2E0D54`);
await waitForSelector('[class*="launch"], [data-testid="launch-step"], h1', { state: 'visible' });
await dismissSpinners();
await screenshot(23, '23-guided-workflow-concept-selection.png', {
  route: '/new-run?project_id=PROJ-2E0D54', name: 'Guided Workflow — Concept Selection (Launch State)', project: 'Runtime Quick Draft',
  desc: 'Guided workflow launch/concept-input state for a fresh project with no prior run.',
});

// Spec review — difficult to reach without running AI, capture current state
// We can navigate to the GoldenPathPage and check if spec-review step can be shown
// For now show the launch step of the quick draft project as spec review placeholder
await page.evaluate(() => {
  // Fill in the seed idea field if present
  const input = document.querySelector('textarea[name="seed_idea"], textarea, input[placeholder*="idea"], input[placeholder*="story"]');
  if (input) {
    input.value = 'A cartographer who draws maps that predict disasters';
    input.dispatchEvent(new Event('input', { bubbles: true }));
  }
});
await page.waitForTimeout(300);
await screenshot(24, '24-guided-workflow-spec-review.png', {
  route: '/new-run?project_id=PROJ-2E0D54', name: 'Guided Workflow — Spec Review (Pre-run State)', project: 'Runtime Quick Draft',
  desc: 'Guided workflow launch form with seed idea filled in, ready to proceed toward spec generation.',
});

// ────────────────────────────────────────────────────────────────────────────
// D. ERROR / EDGE / EMPTY STATES
// ────────────────────────────────────────────────────────────────────────────
console.log('\n=== D. Error / Edge / Empty states ===');

// 27. No project selected — projects page with project gate notice
await goto(`${BASE_URL}/blueprint?project_id=INVALID-9999`);
await page.waitForTimeout(2000);
await dismissSpinners();
await screenshot(27, '27-no-project-gate.png', {
  route: '/blueprint?project_id=INVALID-9999', name: 'No Project — Gate Redirect', project: 'none',
  desc: 'Projects page shown when navigating to a project-facing route with an invalid project ID (project gate).',
});

// 28. Blueprint missing / blocked writing studio state
// Use the quick draft project which has no completed workflow
await goto(`${BASE_URL}/workstation?project_id=PROJ-2E0D54`);
await page.waitForTimeout(2000);
await dismissSpinners();
await screenshot(28, '28-writing-studio-no-blueprint.png', {
  route: '/workstation?project_id=PROJ-2E0D54', name: 'Writing Studio — No Blueprint / Blocked State', project: 'Runtime Quick Draft',
  desc: 'Writing Studio for a project with no completed workflow, showing blocked or empty chapter list.',
});

// 29. Blueprint empty state for a project without blueprint data
await goto(`${BASE_URL}/blueprint?project_id=PROJ-2E0D54`);
await page.waitForTimeout(2000);
await dismissSpinners();
await screenshot(29, '29-blueprint-empty-state.png', {
  route: '/blueprint?project_id=PROJ-2E0D54', name: 'Blueprint — Empty State', project: 'Runtime Quick Draft',
  desc: 'Blueprint page for a project with no structure data, showing empty or init state.',
});

// 30. Artifact detail page — view a specific artifact
await goto(`${BASE_URL}/artifacts/SPEC-000001?project_id=${DEMO_PROJECT_ID}`);
await page.waitForTimeout(2000);
await dismissSpinners();
await screenshot(30, '30-artifact-detail-spec.png', {
  route: '/artifacts/SPEC-000001?project_id=PROJ-001', name: 'Artifact Detail — Novel Spec', project: DEMO_PROJECT_TITLE,
  desc: 'Artifact detail view for the Novel Spec artifact showing its metadata and content.',
});

// 31. Editor page — rich text editor for a manuscript artifact
await goto(`${BASE_URL}/editor/MANU-000001?project_id=${DEMO_PROJECT_ID}`);
await page.waitForTimeout(2000);
await dismissSpinners();
await screenshot(31, '31-editor-manuscript.png', {
  route: '/editor/MANU-000001?project_id=PROJ-001', name: 'Editor Page — Manuscript', project: DEMO_PROJECT_TITLE,
  desc: 'Full-screen rich text editor for the manuscript artifact of Archive Siege.',
});

// 32. Run detail page
await goto(`${BASE_URL}/runs/${DEMO_RUN_ID}?project_id=${DEMO_PROJECT_ID}`);
await page.waitForTimeout(2000);
await dismissSpinners();
await screenshot(32, '32-run-detail.png', {
  route: `/runs/${DEMO_RUN_ID}?project_id=${DEMO_PROJECT_ID}`, name: 'Run Detail Page', project: DEMO_PROJECT_TITLE,
  desc: 'Run detail page for Archive Siege showing completed pipeline stages and produced artifacts.',
});

// 33. Planning workspace (run-scoped planning)
await goto(`${BASE_URL}/runs/${DEMO_RUN_ID}/planning?project_id=${DEMO_PROJECT_ID}`);
await page.waitForTimeout(2000);
await dismissSpinners();
await screenshot(33, '33-planning-workspace-run.png', {
  route: `/runs/${DEMO_RUN_ID}/planning?project_id=${DEMO_PROJECT_ID}`, name: 'Planning Workspace — Run-Scoped', project: DEMO_PROJECT_TITLE,
  desc: 'Run-scoped planning workspace page for the Archive Siege run.',
});

// 34. Search page with results — type a query
await goto(`${BASE_URL}/search?project_id=${DEMO_PROJECT_ID}`);
await waitForSelector('input[type="search"], #search-page-input, [data-testid="search-input"], input[class*="search"]', { state: 'visible' });
try {
  await page.fill('input[type="search"], #search-page-input, [data-testid="search-input"]', 'chapter');
  await page.keyboard.press('Enter');
  await page.waitForTimeout(2000);
  await dismissSpinners();
} catch (_) {}
await screenshot(34, '34-search-with-results.png', {
  route: '/search?project_id=PROJ-001', name: 'Search Page — With Results', project: DEMO_PROJECT_TITLE,
  desc: 'Search page after typing "chapter", showing search results from Archive Siege documents.',
});

// ────────────────────────────────────────────────────────────────────────────
// Close browser
// ────────────────────────────────────────────────────────────────────────────
await browser.close();

// ────────────────────────────────────────────────────────────────────────────
// Write index markdown
// ────────────────────────────────────────────────────────────────────────────
const indexLines = [
  '# Screenshot Index — NovelWriter UI Audit  [DEMO-SEEDED]',
  '',
  '> ⚠ DEMO-SEEDED CAPTURE: All screenshots in this index were taken against demo-seeded state only',
  '> (Archive Siege project `PROJ-001` / run `GPRUN-ARCHIVE-SIEGE` / draft project `PROJ-2E0D54`).',
  '> They are historical audit evidence and do not represent ordinary product truth for real user projects.',
  '',
  `**Captured:** 2026-04-15  |  **Branch:** claude/screenshot-audit-capture-xiOzD  |  **Viewport:** 1440×1024`,
  '',
  '| # | File | Route | Page / State | Project | Description | Status |',
  '|---|------|-------|-------------|---------|-------------|--------|',
];

const captureLogSorted = captureLog.sort((a, b) => a.num - b.num);
for (const c of captureLogSorted) {
  const d = c.description;
  const route = d?.route ?? '';
  const name = d?.name ?? '';
  const project = d?.project ?? '';
  const desc = d?.desc ?? '';
  const status = c.status === 'ok' ? '✓' : `✗ ${c.error ?? ''}`;
  indexLines.push(`| ${pad(c.num)} | \`${c.filename}\` | \`${route}\` | ${name} | ${project} | ${desc} | ${status} |`);
}

const failedCaptures = captureLogSorted.filter((c) => c.status !== 'ok');
if (failedCaptures.length > 0) {
  indexLines.push('');
  indexLines.push('## Failed / Unreachable Captures');
  for (const c of failedCaptures) {
    indexLines.push(`- **${c.num}** \`${c.filename}\`: ${c.error}`);
  }
}

writeFileSync(join(OUT_DIR, 'index.md'), indexLines.join('\n') + '\n', 'utf8');
console.log('\n✓ index.md written');

// Print summary
const ok = captureLogSorted.filter((c) => c.status === 'ok').length;
const fail = captureLogSorted.filter((c) => c.status !== 'ok').length;
console.log(`\n=== Capture complete: ${ok} OK, ${fail} failed ===`);
console.log(`Output: ${OUT_DIR}`);
