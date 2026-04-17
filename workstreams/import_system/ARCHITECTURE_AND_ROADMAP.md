# AI-Assisted External Content Import
Status: proposed architecture
Scope: future-facing feature architecture, not current implementation truth
Authority posture: architecture plan only; does not supersede `docs/CURRENT_STATE.md` for what is live now

## Purpose

This document defines the long-range architecture for AI-assisted external content import in NovelWriter.

The core product problem is straightforward:

- some users will begin their novel inside NovelWriter,
- some users will arrive with work already created outside the app,
- and some users will have a mixture of structured material, chapter prose, fragments, planning notes, and ad hoc files spread across multiple tools.

NovelWriter needs a governed import architecture that can progressively support those users without violating existing surface ownership or introducing fake state, silent misclassification, or misleading “AI completed it” behavior.

This document defines:

- the governing product rules,
- the staged rollout model,
- the architectural boundaries,
- the import contract model,
- the AI prompt-and-transform model,
- the review and provenance model,
- and the versioned implementation lane from V1 through V4.

---

## Non-negotiable product rules

### 1. Blueprint remains manual

Blueprint creation and Blueprint authorship remain manual.

External content import may eventually use Blueprint as context, and future versions may surface Blueprint recommendations or non-governing extraction suggestions, but the system must not auto-create or auto-populate governing Blueprint content as part of the import feature family unless product policy is explicitly changed in a later canon update.

### 2. Existing surface ownership remains intact

NovelWriter is a governed, document-first system with strict surface ownership.

The import architecture must preserve that model.

- Blueprint owns Blueprint section authoring.
- Planning Studio owns planning-document authoring.
- Writing Studio owns chapter prose authoring.
- Compatibility/detail routes may expose information, but import behavior must still commit changes to the owning surface and owning document type.

Import features must not blur those boundaries.

### 3. No fake certainty

The system must never silently guess and commit uncertain mappings as if they were authoritative.

When the system is unsure:

- it must leave content unmapped,
- or place it into an explicitly non-authoritative holding state,
- or require user review before commit.

### 4. Review-before-commit for AI-driven transformations

Any AI-assisted structured import that would populate governed documents must pass through an explicit user review step before the write is committed.

### 5. V1 through V3 stay inside existing surfaces

For V1, V2, and V3, the user experience stays within existing pages, primarily through added buttons, modals, review panels, and document-local actions.

No new global import center is introduced before V4.

### 6. V4 is the first project-wide import orchestration version

Multi-file, cross-document, project-wide synthesis belongs to a dedicated import workspace and is intentionally deferred to V4.

---

## Current product alignment

This architecture assumes the current product model and naming:

- Blueprint is the governing design surface.
- Planning Studio is the planning-document surface.
- Writing Studio is the chapter-prose surface.
- Current live planning document types are:
  - Chapter Packets
  - Scene Cards
  - Sequence Notes
  - Planning Notes
- Writing Studio edits chapter prose only and treats Blueprint and Planning as read-only references.
- Planning Studio is downstream of Blueprint.

This architecture is additive. It does not rewrite current ownership or surface responsibilities.

---

## Terminology

### External content
Any user-authored material created outside NovelWriter and later brought into the product.

### Source file
An uploaded user file, such as `.docx`, `.md`, or `.txt`.

### Import target
The destination document or field inside NovelWriter that external content is being transformed into.

### Import contract
A deterministic specification of the allowed target shape for a given import action. This includes:

- target document type,
- required fields,
- optional fields,
- field semantics,
- formatting constraints,
- and validation rules.

### Prompt pack
A generated, document-specific instruction package used in V2 and later to transform user material into an import-ready format.

### Review artifact
A temporary preview object representing proposed imported content before the user approves commit.

### Unmapped content
Imported or AI-produced content that the system cannot confidently place into the target shape.

### Provenance metadata
Metadata capturing source file identity, import time, transformation mode, and other traceability details.

---

## Product strategy

The import feature family is deliberately staged.

The product goal is not to solve the hardest import problem first.

The product goal is to:

1. create immediate user value with a narrow, reliable V1,
2. establish deterministic target contracts,
3. establish prompt generation and context assembly in V2,
4. internalize AI execution in V3,
5. then scale to project-wide synthesis in V4.

This sequencing reduces blast radius and avoids prematurely building a full ingestion system before the target document contracts are stable.

---

## Version model overview

## V1 — Chapter Draft Import

### Product goal
Allow a user to import one clean source file into the currently selected chapter prose draft in Writing Studio.

### Nature of the feature
Narrow, deterministic, non-AI, single-file, single-target import.

### Supported source types
- `.docx`
- `.md`
- `.txt`

### Supported target
- the currently selected chapter prose document in Writing Studio

### Out of scope
- Blueprint import
- planning-document import
- PDF support
- multi-file upload
- chapter splitting
- AI inference
- cross-document synthesis
- project-wide import

### UX placement
Writing Studio only.

### User value
A user who drafted chapter prose outside the app can move that prose into the governed Writing Studio without copy-paste friction.

---

## V2 — Planning Document Prompt Pack

### Product goal
Allow a user to generate a document-specific prompt package inside Planning Studio, using existing Blueprint and project context, so the user can take that prompt and their offline material to an external AI tool and receive a perfectly structured import-ready file.

### Nature of the feature
Prompt generation only.
No in-app AI execution.
Per-document only.

### Supported targets
Planning Studio document types:

- Chapter Packets
- Scene Cards
- Sequence Notes
- Planning Notes

### Source model
A user-selected offline document corresponding to one selected planning document.

### UX placement
Planning Studio only.

### User value
The app becomes the canonical schema-and-context generator while letting the user perform the AI step externally.

### Out of scope
- in-app AI execution
- cross-file synthesis
- project-wide orchestration
- Blueprint auto-population

---

## V3 — In-App Planning Document AI Import

### Product goal
Internalize the V2 workflow so that the selected planning document can be populated via in-app AI transformation rather than requiring the user to leave NovelWriter.

### Nature of the feature
In-app AI transform.
Per-document only.
Review-before-commit required.

### Supported targets
Same as V2:

- Chapter Packets
- Scene Cards
- Sequence Notes
- Planning Notes

### UX placement
Planning Studio only, via document-local actions and modals.

### User value
NovelWriter becomes the full per-document ingest-and-transform surface without yet taking on project-wide messy import.

### Out of scope
- Blueprint auto-population
- project-wide classification
- multi-document orchestration
- “upload random collection of files and sort everything out”

---

## V4 — Project Import Center

### Product goal
Allow a user to upload a random collection of files and have NovelWriter analyze, classify, cluster, and distribute the material across project planning targets in a reviewable workspace.

### Nature of the feature
Dedicated page.
Multi-file.
Cross-document.
AI-assisted classification and synthesis.

### UX placement
New top-level page or dedicated project-level import surface.

### User value
This is the first true “import a mess of material and reconcile it into the project” product.

### Out of scope
By current product rule, Blueprint remains manual even here unless canon changes later.

---

## Architecture principles by version

## Principle A — deterministic first, probabilistic later

The feature family should begin with deterministic transform paths and only later add probabilistic AI reasoning where the product and review model can safely support it.

## Principle B — narrow target contracts before orchestration

Before supporting broad import, NovelWriter must define stable, document-local target contracts. V2 and V3 exist partly to harden those contracts.

## Principle C — user review is a first-class product surface

Review is not cleanup. Review is part of the product architecture.

## Principle D — provenance is required, not optional

Every AI-assisted or file-derived import should be traceable.

## Principle E — failure must be explicit

If extraction fails, transformation fails, validation fails, or mapping fails, the product must say so directly. It must not present a “successful” import that is actually partial or ambiguous.

---

## Surface-specific architecture

## Blueprint

Blueprint is contextual input for later versions, not an import target.

### Allowed roles across versions
- V1: none
- V2: context source only
- V3: context source only
- V4: context source only, unless future canon explicitly allows recommendation-only or non-governing assistive extraction

### Forbidden role
Auto-authored governing Blueprint creation

---

## Planning Studio

Planning Studio is the core target surface for V2, V3, and V4.

### Document types in scope
- Chapter Packets
- Scene Cards
- Sequence Notes
- Planning Notes

### Required architecture behavior
- document-local prompt generation
- document-local output contracts
- document-local validation
- review-before-commit for AI-assisted transforms
- explicit unmapped-content handling

---

## Writing Studio

Writing Studio is the target surface for V1 and may optionally gain richer AI-driven per-chapter transforms later, but the initial plan is narrow.

### In-scope role for V1
Import chapter prose into the selected chapter only.

### Required architecture behavior
- no Blueprint or Planning mutation from Writing Studio import
- clear replace-vs-append behavior
- reuse of existing save path
- preview before write

---

## Import subsystem architecture

The import architecture is composed of six conceptual layers.

## Layer 1 — Intake

Responsible for:

- file selection
- file validation
- file type restrictions
- size restrictions
- import intent selection where needed
- basic metadata capture

### Intake outputs
- source file bytes or text
- filename
- mime type or extension
- user-selected intent, where applicable
- initial import session metadata

---

## Layer 2 — Extraction

Responsible for converting supported file types into normalized content usable by NovelWriter.

### By version
- V1: `.docx`, `.md`, `.txt`
- V2: no extraction required for prompt generation itself, but later import of the returned AI-generated file requires structured parsing
- V3: document-local source extraction for uploaded planning files
- V4: bulk extraction for mixed project files

### Normalized extraction output
A canonical extracted payload containing:

- plain text
- optional rich text / HTML representation where needed
- source metadata
- extraction warnings
- structural hints if present

### Extraction rule
Extraction does not imply semantic understanding.

---

## Layer 3 — Context assembly

Responsible for building the import context from the current project.

### Inputs
- project identity
- selected surface
- selected document
- Blueprint context
- target document contract
- any user-supplied extra context

### Outputs
A structured context package used by prompt generation or in-app AI calls.

### Important rule
Context assembly must be target-specific. It should not dump irrelevant project state into the prompt.

---

## Layer 4 — Transform contract

Responsible for defining what the target output must look like.

Each supported import target must have a canonical import contract that specifies:

- document type
- required fields
- optional fields
- field semantics
- disallowed content
- shape of valid output
- validation logic
- error messages
- import mode constraints

This layer is foundational for V2 and V3.

---

## Layer 5 — Review and validation

Responsible for ensuring that proposed transformed content is valid and reviewable before commit.

### Review responsibilities
- render target fields in readable form
- show the source preview where helpful
- show unmapped content
- show validation failures
- allow approve or cancel

### Validation responsibilities
- field presence checks
- type checks
- allowed-value checks
- document-local semantic checks where deterministic
- fail-open to review, not silent success

---

## Layer 6 — Commit and provenance

Responsible for writing the approved result into the real product state.

### Commit responsibilities
- use owning-surface save path
- preserve revision semantics
- preserve governance posture
- preserve document ownership boundaries

### Provenance responsibilities
Store enough import metadata to support traceability and future debugging.

Recommended metadata shape:

- import_session_id
- source_filename
- source_file_type
- imported_at
- imported_by
- import_mode
- transform_mode
  - manual
  - external_ai
  - in_app_ai
- target_document_type
- target_document_id
- prompt_template_id where applicable
- validation_status
- warnings

---

## Prompt system architecture

V2 and V3 require a repo-owned prompt system.

## Prompt template model

Each planning document type gets its own prompt template.

Each template contains:

- system instruction equivalent or governing instruction block
- product context block
- target document description
- field-by-field requirements
- formatting rules
- output contract
- non-negotiable rules
- refusal / uncertainty rules
- optional examples

## Placeholder model

Templates must support structured placeholders for:

- project title
- relevant Blueprint details
- relevant project setup details
- selected document type
- selected document context
- any user-provided extra information

## Template generation rule

Prompt generation must be deterministic and code-driven.

No ad hoc prompt composition in the UI.

---

## Output contract architecture

The external-AI and in-app-AI flows should not rely on “whatever the model returns.”

Each import target needs a strict output contract.

## Contract requirements

A contract should define:

- exact top-level shape
- field names
- allowed markdown or plain-text conventions
- ordering if needed
- required omissions where content is unknown
- how to represent uncertainty
- how to represent empty fields
- how to represent unmapped remainder

## V2 external contract
The downloadable Markdown prompt should instruct the external AI to output exactly this shape.

## V3 internal contract
The same contract should be used to validate model output before review.

---

## Uncertainty handling model

This feature family must be strict about uncertainty.

### Allowed behaviors
- leave content unmapped
- return empty optional fields
- produce an explicit warnings section
- require user follow-up via review modal

### Forbidden behaviors
- invent Blueprint facts
- silently infer non-obvious planning structure and commit it
- hide dropped content
- collapse ambiguity into fake precision

---

## Version-by-version detailed architecture

## V1 detailed architecture

### Product statement
“Import Chapter Draft” lets a user upload one `.docx`, `.md`, or `.txt` file into the currently selected chapter draft in Writing Studio.

### UX elements
- button: `Import Chapter Draft`
- modal: `Import chapter draft`
- file picker
- preview pane
- mode selection:
  - Replace current draft
  - Append to current draft
- confirm button
- cancel button

### Backend flow
1. validate file type
2. extract content
3. normalize to editor-compatible format
4. return preview payload
5. on approval, write via existing chapter save path

### Data flow
source file -> extracted content -> normalized prose -> preview -> write to selected chapter

### Validation
- file type allowed
- file not empty
- extraction succeeded
- normalized content not empty

### Failure modes
- unsupported file type
- extraction failed
- empty extracted content
- save failed

### Governance rule
No other project document may be mutated as part of V1.

---

## V2 detailed architecture

### Product statement
“Create Import Prompt” lets a user generate a Markdown prompt for the selected Planning Studio document so they can combine that prompt with their offline material in an external AI tool and receive a structured import-ready file.

### UX elements
- button: `Create Import Prompt`
- optional modal: `Add extra context`
- download action: `Download Prompt (.md)`
- optional later action: `Import Structured Result`

### Prompt inputs
- selected planning document type
- relevant Blueprint content
- project title and setup facts
- optional user-provided extra context
- document-local output contract

### Result
A downloaded Markdown file containing:
- contextual instructions
- target schema instructions
- formatting rules
- output contract
- strict anti-fabrication guidance

### Import return path
The resulting external-AI-produced file is later imported back into the same selected document target.

---

## V3 detailed architecture

### Product statement
“Import with AI” lets a user upload one planning source file for the selected Planning Studio document and have NovelWriter perform the transform internally, then review the result before commit.

### UX elements
- button: `Import with AI`
- file picker
- optional extra-context modal
- progress state
- review modal
- approve / cancel actions

### Backend flow
1. validate source file
2. extract source text
3. assemble context
4. generate prompt from repo template
5. call AI provider
6. validate output contract
7. return review artifact
8. user approves
9. commit to selected planning document

### Safety rules
- no auto-commit
- invalid model output does not write
- unmapped content surfaced explicitly

---

## V4 detailed architecture

### Product statement
“Project Import Center” lets a user upload many files and have NovelWriter classify, cluster, and propose mappings across project planning targets in a dedicated review workspace.

### UX elements
- dedicated page
- bulk upload
- source inventory
- classification view
- mapping view
- conflict view
- unmapped-content view
- commit controls

### Backend flow
1. bulk intake
2. extraction
3. classification
4. clustering
5. target proposals
6. review workspace assembly
7. selective commit

### Safety rules
- no invisible synthesis
- no silent cross-document writes
- no Blueprint auto-creation

---

## Recommended repository structure

This feature family should eventually have a dedicated internal structure such as:

- `docs/architecture/import_system/`
- `src/novelwriter/imports/`
- `frontend/src/features/imports/`
- `content/20_canonical_assets/import_prompts/` or equivalent prompt storage location

### Prompt assets
One prompt template per planning document type.

### Validation assets
One output contract per importable target type.

### Review UI
Shared review components should live in a reusable import feature module, not duplicated across surfaces.

---

## Suggested telemetry and diagnostics

Recommended events:

- import_started
- import_extraction_failed
- import_preview_rendered
- import_validation_failed
- import_review_approved
- import_review_cancelled
- import_commit_succeeded
- import_commit_failed
- prompt_generated
- prompt_downloaded
- in_app_ai_transform_started
- in_app_ai_transform_failed

These events are for product debugging and should never be used to present fake “success” states to the user.

---

## Security and trust posture

### Security goals
- only accept allowed file types
- limit file sizes
- sanitize extracted content before rendering previews
- prevent arbitrary HTML/script injection from imported files

### Trust goals
- always show what is being committed
- preserve traceability
- expose uncertainty rather than bury it
- never imply that AI-generated content is authoritative until the user approves it

---

## Open design choices intentionally deferred

These decisions are intentionally deferred out of this architecture document:

- exact UI styling
- exact provider choice for V3
- exact JSON-vs-Markdown structured output format for V2/V3
- whether Chapter Draft AI import parity should later exist in Writing Studio beyond V1
- whether V4 eventually supports recommendation-only Blueprint extraction

These should be resolved in version-specific implementation plans.

---

## Recommended rollout sequence

1. Build V1 as a narrow, deterministic chapter draft import.
2. Build V2 prompt-pack generation for Planning Studio.
3. Build V3 by internalizing the V2 AI step.
4. Build V4 only after target contracts and review UX are stable.

This preserves product integrity and avoids prematurely building project-wide ingestion before document-local import behavior is reliable.

---

## Final architectural posture

This feature family is not a single “import button.”

It is a staged ingestion architecture.

The product starts with narrow file-to-target import, then introduces repo-owned prompt contracts, then in-app AI transformation, and only after that graduates into project-wide orchestration.

That staged architecture is the safest way to support users who arrive with existing external writing material while preserving NovelWriter’s governed surface model.
