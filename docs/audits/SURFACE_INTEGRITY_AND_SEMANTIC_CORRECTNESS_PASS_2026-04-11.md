# Surface Integrity & Semantic Correctness Pass — 2026-04-11

> **Historical snapshot (non-authoritative):** This audit may contain superseded terminology. Use `docs/architecture/README.md`, `docs/CURRENT_STATE.md`, and `docs/ACTIVE_ISSUES.md` for active truth.


## 1) Surface Integrity Report

### B. Internal type leakage
- **Issue:** Unknown-value fallback labels exposed raw internal keys via bracketed strings (for example, `[Unknown ...: raw_key]`).
- **Resolution:** Replaced all unknown fallbacks with safe, writer-facing copy that does not leak internal keys, IDs, or schema names.

### C. Search model / IA conflicts
- **Issue:** Search inputs lacked explicit scope explanation on key surfaces.
- **Resolution:** Added explicit scope messaging:
  - Global search now states global scope and selected filter scope.
  - Writing Studio now distinguishes binder search from document-library search.

### F. Internal / advanced tool exposure
- **Issue:** Settings exposed provider connection IDs in writer-facing UI.
- **Resolution:** Removed visible provider IDs from default surface and reframed technical details as advanced details.

### G. Workflow capability gaps (surface level)
- **Issue:** Document library surfaced internal document/workflow identifiers as primary content instead of writer actions.
- **Resolution:** Removed writer-facing raw identifier columns/filters from the compatibility Document Library view and focused rows on document type, lock/version state, and actionable controls.

### H. Ambiguous control semantics
- **Issue:** Chevron glyph was used on row controls that perform navigation/selection, which could imply expand/collapse behavior.
- **Resolution:** Replaced row chevrons with navigation arrows (`→`) where interaction opens/selects content.

---

## 2) Label Mapping System (writer-facing coverage)

- **Document types:** unknown values now map to `"Document"` as a safe generic.
- **Workflow stages:** unknown values now map to `"Workflow stage unavailable"`.
- **Governance/status surfaces:** unknown values now map to category-safe unavailable states (for example, `"Review status unavailable"`), never raw keys.
- **Planning/workflow modes/surfaces:** unknown values map to neutral writer-facing fallbacks without internal leakage.

---

## 3) Control Semantics Spec

- **Chevrons (`▾`, `▸`)**: expand/collapse only.
- **Arrows (`→`)**: navigate/select/open only.
- **Buttons**: execute explicit actions (open, save, preview, edit).
- **No dual-meaning controls:** iconography and behavior aligned per interaction intent.

---

## 4) Search Model Spec

- **Global Search (`/search`)**
  - Scope: across all projects.
  - Controls: one global query input + one result-scope selector (All / Workflows / Documents).
  - UX contract: scope description always visible.

- **Writing Studio binder search**
  - Scope: currently loaded binder/tree context.
  - UX label: “Binder search (current project outline)”.

- **Writing Studio document-library search**
  - Scope: project document library listing.
  - UX label: “Library search (project documents)”.

---

## 5) Verification Checklist

- [x] No raw `[Unknown ...]` fallback labels in writer-facing mappings.
- [x] No raw provider IDs displayed in Settings default surface.
- [x] No ambiguous chevron-for-navigation pattern in planning binder rows.
- [x] Search scopes are explicitly labeled where multiple search inputs exist.
- [x] Document Library compatibility surface emphasizes writer actions over internal identifiers.
