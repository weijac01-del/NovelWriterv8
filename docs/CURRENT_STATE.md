# CURRENT_STATE

This file is the authoritative current implementation truth for NovelWriter.

## Scope

- Covers what is live now in repo implementation and active contributor docs.
- Does not replace architecture canon (`docs/architecture/`).

## Last verified

- Branch: current working branch
- Verified on: 2026-04-13
- Basis: direct inspection of current docs and frontend/backend surface code.

## Live implementation truth

- NovelWriter is a governed, document-first system with a Python backend and React frontend.
- Active documentation authority stack is: architecture canon -> current state -> active issues -> contributor entry docs -> historical/audit docs.
- Core surface law is implemented in live UI routing and labels:
  - Blueprint (`/blueprint`) as governing upstream surface.
  - Planning Studio (`/planning`) as editable planning-document surface.
  - Writing Studio (`/workstation`) as chapter-prose surface with read-only Blueprint/Planning references.
- Blueprint is implemented as a seven-section model with section cards and full-screen section editing.
- Planning Studio is implemented as list-plus-editor planning workflow for Chapter Packets, Scene Cards, Sequence Notes, and Planning Notes.
- Writing Studio is implemented as chapter-focused workspace with owner-aware reference pane and non-editable upstream reference behavior.
- Compatibility document routes (`/artifacts`, `/artifacts/:artifactId`, `/editor/:artifactId`) remain available for search/detail/deep links and route writers back to owning surfaces when ownership is clear.
- Internal technical naming remains in code and route paths (for example `/workstation`, `novel_spec`, `artifact`) while writer-facing copy is canon-aligned.

## Not yet real now

- Deferred workflow modes (Heavy Outliner, Discovery, Series) remain canon-defined but non-operational.
- Legacy terminology still exists in historical docs/audits and internal technical contexts; those layers are non-authoritative for active product truth.

## Documentation reconciliation status (2026-04-13)

- Architecture canon updated to the settled surface model, including dedicated Blueprint, Planning Studio, and Writing Studio refinement/spec files.
- Contributor entry docs updated to remove stale active terms and ownership ambiguity.
- Audit docs remain historical and non-authoritative.
