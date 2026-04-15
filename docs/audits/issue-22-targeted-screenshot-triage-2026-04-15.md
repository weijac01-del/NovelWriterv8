# Issue #22 Targeted Screenshot Triage (Verification Pass)

Date: 2026-04-15  
Scope: Targeted validation of candidate issues against the Playwright screenshot package only (not live interaction).  
Primary package: `artifacts/ui-review/2026-04-15-playwright-pass/` (`index.md` + `capture-report.md` + PNG set).

---

## Issue candidate 1 — Writer-facing internal/system language is still visible

### Verdict

Confirmed from screenshots

### Evidence

- Search UI copy says: “Find projects, workflows, and documents” and filter includes “Workflows” (`03`, `34`, Archive Siege).  
- Planning Studio uses internal-sounding nouns in visible labels: “Chapter Packets,” “Scene Cards,” and many status badges like “In progress” (`12`, `13`, `33`, Archive Siege).  
- Export includes explicitly technical/internal wording: “Advanced readiness checks (internal),” “Drafting Readiness,” and blocker framing (`18`, `19`, `20`, Archive Siege + Runtime Quick Draft).  
- Artifact/detail pages expose internal governance phrasing: “Governance State,” “Run Readiness Check,” “Documents Affected by This Change,” “Downstream Documents Affected,” and “Workflow Health Summary” (`30`, `32`, Archive Siege).

### Why this classification is correct

These terms are plainly visible in multiple screenshots and do not require any inference about hidden states.

### Recommended next action

Safe to include in a final fix list

---

## Issue candidate 2 — Raw IDs and placeholder-like result text in writer-facing UI

### Verdict

Confirmed from screenshots

### Evidence

- Search results display repeated generic title “Document result” and raw-ish project token “PROJ-001 · Document” (`34`, Archive Siege).  
- Artifact detail page header shows raw artifact ID: “SPEC-000001” (`30`, Archive Siege).  
- Run detail route/state includes run ID token `GPRUN-ARCHIVE-SIEGE` in page context and list entries with identifier-style labels (`32`, Archive Siege).

### Why this classification is correct

Generic repeated result labels and identifier-first headings are directly visible in screenshot content.

### Recommended next action

Safe to include in a final fix list

---

## Issue candidate 3 — Export page still reads like a system console

### Verdict

Confirmed from screenshots

### Evidence

- Export page exposes blocker dump-style sections with dense technical lines (“approval pending,” “qa unresolved,” “Packet is seeded...”) (`18`, `20`, Archive Siege).  
- Runtime Quick Draft blocked state includes “1 blocker,” “Show blocked export actions,” and “Advanced readiness checks (internal)” (`19`, Runtime Quick Draft).  
- CTA wording is operational/systemic (“Resolve in Writing Studio”) rather than user-goal oriented in blocked contexts (`18`, `19`, `20`).

### Why this classification is correct

The issue is text-driven and clearly visible without requiring route guessing.

### Recommended next action

Safe to include in a final fix list

---

## Issue candidate 4 — Artifact-detail / run-detail surfaces feel admin-console-like

### Verdict

Confirmed from screenshots

### Evidence

- Artifact detail (`30`, Archive Siege): stacked governance/metadata tables and operational chips (freshness/review/version/source/rights/governance) dominate the page.  
- Run detail (`32`, Archive Siege): “Workflow Health Summary,” stage timeline/map, issue buckets, and long documents registry are presented in a monitoring style.

### Why this classification is correct

The visual structure is unmistakably registry/operations-first in these captures.

### Recommended next action

Safe to include in a final fix list

---

## Issue candidate 5 — Empty/error states using “Retry” where directional CTA may be needed

### Verdict

Needs live-app/repo verification

### Evidence

- Planning Studio unavailable state uses “Retry” (`14`, Runtime Quick Draft).  
- Writing Studio blocked state also centers a “Retry” action even when copy references missing blueprint/planning context (`28`, Runtime Quick Draft).

### Why this classification is correct

The screenshots show “Retry,” but from screenshot-only evidence we cannot prove whether these are true empty states vs transient load failures vs intentionally fail-closed error handling. Correct CTA behavior depends on underlying error contract and product intent.

### Recommended next action

Safe to include only in a verification checklist

---

## Issue candidate 6 — Search quality issues (generic titles / classification quality)

### Verdict

Confirmed from screenshots

### Evidence

- Results page shows many repeated “Document result” rows with weak differentiation (`34`, Archive Siege).  
- Type chips/filters are broad (“All / Workflows / Documents”), but visible results in this capture all appear under a generic “Document” class (`34`).

### Why this classification is correct

Generic naming and weak differentiation are directly visible. However, deeper relevance ranking quality is not inferable from one query.

### Recommended next action

Safe to include in a final fix list

---

## Issue candidate 7 — State-label plausibility contradictions inside same project

### Verdict

Needs live-app/repo verification

### Evidence

- Archive Siege shows mixed labels that could be interpreted as tension: project card “completed” (`01`) while rail badge shows “in progress” and Project Overview says “Current stage: Drafting” (`08`).  
- Blueprint cards show “Not started” in Archive Siege screenshots (`09`/`10`/`11`) while other Archive Siege surfaces are populated (Planning/Writing/Run detail).  
- Capture report explicitly warns that some states are approximated/subtle and that screenshot differences may be minimal for key captures (`capture-report.md`, notes for `13`, `16` vs `17`, and approximation caveats for `23`/`24`).

### Why this classification is correct

Potential inconsistency is plausible, but screenshot-only proof is insufficient without confirming whether labels refer to different state models (project lifecycle vs section completion vs run phase) and whether captures reflect same runtime window semantics.

### Recommended next action

Safe to include only in a verification checklist

---

## Issue candidate 8 — “Missing capture” claims about Blueprint editor / Writing Studio editor

### Verdict

Rejected / overstated

### Evidence

- Screenshot index explicitly lists successful captures for:  
  - `11` Blueprint section editor/detail (Archive Siege)  
  - `16` Writing Studio editor with reference pane  
  - `17` Writing Studio editor without reference pane  
  - `21` Document library / artifact browser  
- Capture report states all 34 captures succeeded and calls out subtle-visibility caveats for `16` vs `17`.

### Why this classification is correct

The package metadata directly contradicts blanket “never captured” claims. At most, those captures may be subtle or not semantically distinct.

### Recommended next action

Drop from the issue list

---

## Issue candidate 9 — Cross-project contradiction claims (Archive Siege vs Runtime Quick Draft)

### Verdict

Rejected / overstated

### Evidence

- Screenshot index and capture report clearly separate project contexts: Archive Siege (`PROJ-001`) is seeded/completed-run rich; Runtime Quick Draft (`PROJ-2E0D54`) is sparse/no-workflow-run and used for empty/blocked states.

### Why this classification is correct

Any contradiction claim that mixes these two projects without same-project/same-surface/same-state-window proof is methodologically invalid.

### Recommended next action

Drop from the issue list

---

## Final synthesis

### 1. Safe-to-use issues list

- Writer-facing internal/system language remains visible across Search, Planning, Export, Artifact detail, and Run detail.
- Raw IDs / generic placeholder-like labels are exposed in Search and detail headers.
- Export page messaging structure is still console-like (blocker dumps + internal/readiness framing).
- Artifact and run detail screens present as ops/admin registries rather than writer-centered views.
- Search result quality visibly uses repetitive generic naming.

### 2. Verification-required issues list

- Retry-only CTAs on blocked/empty-looking states (`14`, `28`) should be validated against actual error contracts and intended next-step routing.
- Same-project state-label plausibility (Archive Siege “completed” vs “in progress” vs “not started” labels) needs repo/live-state model verification before filing as a bug.
- Subtle capture distinctions (`11`, `16`, `17`, `21`) should be treated as verification tasks, not confirmed failures.

### 3. Rejected / overstated issues list

- “Blueprint section editor was never captured.”
- “Writing Studio chapter editor was never captured.”
- Any contradiction argument that compares Archive Siege and Runtime Quick Draft as if they are a single project timeline.

### 4. Promptable follow-up buckets

- **tiny final polish fixes**
  - Replace obvious internal-visible labels in Search/Export/detail UI.
  - Rename repetitive Search result titles from generic placeholders to meaningful document titles.
  - Remove or soften overtly technical inline phrases where they are not needed for writers.

- **real product/state follow-up work**
  - Decide canonical writer-facing information architecture for artifact/run detail surfaces (summary-first vs registry-first).
  - Validate and align lifecycle/status taxonomies across project, Blueprint, Planning, and workflow-run domains.
  - Rework blocked/empty CTA routing to direct users to concrete recovery actions when state is genuinely uninitialized.
