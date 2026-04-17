# V1 Chapter Draft Import — Implementation Plan
Status: implementation plan
Scope: V1 only
Related architecture: `docs/architecture/12_AI_ASSISTED_EXTERNAL_CONTENT_IMPORT.md`

## Objective

Implement V1 of external content import for NovelWriter.

V1 is intentionally narrow.

The only supported user story is:

> A user opens a chapter in Writing Studio, uploads one clean source file, previews the imported content, and writes it into the currently selected chapter prose draft.

This plan does not implement:

- Blueprint import
- planning-document import
- AI prompt generation
- in-app AI execution
- PDF support
- multi-file import
- chapter splitting
- project-wide import workflows

---

## Product scope

## In scope

### User-facing capability
Inside Writing Studio, when a chapter is selected for editing, the user can:

- click `Import Chapter Draft`
- upload one file of type:
  - `.docx`
  - `.md`
  - `.txt`
- preview the extracted content
- choose:
  - `Replace current draft`
  - `Append to current draft`
- confirm import
- have the chapter saved through the existing Writing Studio save path

### Technical scope
- frontend import modal on Writing Studio
- backend extraction endpoint or import service
- supported file parsing for `.docx`, `.md`, `.txt`
- normalization into Writing Studio-compatible content
- preview flow
- final write through existing chapter update path
- basic provenance metadata capture
- validation and failure states

---

## Out of scope

The following are explicitly excluded from V1:

- any Blueprint mutation
- any Planning Studio mutation
- AI usage of any kind
- cross-file synthesis
- chapter inference from a full manuscript
- importing one file into multiple chapters
- PDF parsing
- ZIP or multi-file upload
- project-wide import workspace
- external prompt generation
- document-local planning import contracts

---

## Success criteria

V1 is successful only if all of the following are true:

1. The user can import one `.docx`, `.md`, or `.txt` file into the currently selected chapter in Writing Studio.
2. The user sees a preview before the write happens.
3. The user can choose replace or append behavior.
4. The import writes only to the selected chapter prose target.
5. No Blueprint or Planning documents are modified.
6. Unsupported or failed imports fail visibly and safely.
7. The feature does not fake success when extraction or save fails.

---

## Surface placement

## Owning surface
Writing Studio

## Reason
Writing Studio is the existing owner of chapter prose authoring. V1 is strictly a chapter prose import feature and must remain there.

## UI placement
When a chapter is open in the Writing Studio editor:

- add a new button in the editor action area or editor header:
  - `Import Chapter Draft`

This button must not appear when no chapter is selected.

---

## User flow

## Primary flow

1. User opens Writing Studio.
2. User selects a chapter.
3. User clicks `Import Chapter Draft`.
4. Modal opens.
5. User selects one `.docx`, `.md`, or `.txt` file.
6. App uploads file to the backend import preview path.
7. Backend extracts and normalizes content.
8. Modal shows:
   - filename
   - file type
   - extracted preview
   - approximate word count
   - import mode choice:
     - Replace current draft
     - Append to current draft
9. User clicks confirm.
10. App composes final chapter content:
    - replace: imported content replaces current editor content
    - append: imported content is appended to existing chapter content
11. App saves via existing chapter update path.
12. User sees success toast and updated editor content.

---

## Cancel flow

At any point before confirm, the user can cancel.
No write occurs.

---

## Failure flow

If extraction fails, the modal must show a real error and no write occurs.

If save fails after confirm, the user must see a real save error and the UI must not present the import as committed.

---

## UX specification

## Button label
`Import Chapter Draft`

## Modal title
`Import Chapter Draft`

## Modal body
The modal should contain:

### File input
- single-file only
- accepted extensions:
  - `.docx`
  - `.md`
  - `.txt`

### File metadata display
- filename
- detected extension / type

### Preview area
- extracted content preview
- scrollable
- safe rendering only
- no execution of source HTML/scripts

### Import mode controls
Radio choice:

- `Replace current draft`
- `Append to current draft`

Default:
- `Replace current draft`

### Warning copy
If the current chapter already contains prose, show a clear message that replacing will overwrite the current draft content in the editor.

### Actions
- `Cancel`
- `Import Draft`

---

## Functional behavior

## Source types

### `.txt`
Treat as plain text.

### `.md`
Treat as Markdown source.
Convert to a normalized prose representation suitable for Writing Studio storage.

### `.docx`
Extract textual content and normalize it into Writing Studio-compatible content.

---

## Normalization behavior

V1 must normalize extracted content into the same editor-compatible content model already used by Writing Studio.

The exact internal format may be HTML or another editor-specific rich-text representation, but the behavior must be:

- deterministic
- sanitized
- editor-safe
- visually reasonable in the existing editor
- not lossy beyond what V1 explicitly accepts

### Allowed normalization simplifications in V1
- basic paragraph preservation
- simple line-break handling
- simple heading flattening if needed
- no attempt at perfect Word fidelity

### Not allowed
- broken or unsafe HTML
- random wrapper markup
- malformed editor state
- fake “rich formatting” that the editor cannot safely render

---

## Replace vs append semantics

## Replace
Final editor content becomes normalized imported content only.

## Append
Final editor content becomes:

- current chapter content
- separator behavior, if any
- imported content

### Recommended append rule
Append imported content after two paragraph breaks or equivalent normalized separation.

### Important rule
Append must not silently duplicate the current content or reimport stale preview content.

---

## Data and API design

## Recommended backend structure

### New backend import module
Create a narrow V1 import module, for example:

- `src/novelwriter/imports/`
- `src/novelwriter/imports/chapter_import.py`

This module should contain:

- file type validation
- extraction logic
- normalization logic
- preview payload generation

### New API path
Recommended new endpoint for preview:

- `POST /api/workstation/chapter-import/preview`

Request:
- project identifier if needed
- selected chapter packet reference if needed
- uploaded file

Response:
- filename
- file_type
- extracted_text or normalized_content
- preview_content
- approximate_word_count
- warnings if any

### Commit path
Do not create a separate import commit endpoint unless truly necessary.

Preferred implementation:
- use preview endpoint for extraction
- then commit using the existing chapter update path already used by Writing Studio

This reduces blast radius and preserves the current ownership and persistence semantics.

---

## Frontend implementation structure

## Recommended frontend location
Create a small import feature module under something like:

- `frontend/src/features/imports/`
- or a Writing Studio local component folder if you want it tightly scoped for V1

### Suggested components
- `ChapterDraftImportButton`
- `ChapterDraftImportModal`
- `ChapterDraftImportPreview`

### Suggested hook
- `useChapterDraftImportPreview`

The V1 feature should stay local to Writing Studio and not prematurely introduce a generalized import framework unless it is truly clean and minimal.

---

## State model

The modal needs local state for:

- selected file
- preview loading state
- preview error state
- preview payload
- import mode
- commit-in-progress state

### Important rule
The preview result is temporary state only.
Nothing writes to the chapter until explicit user confirmation.

---

## Provenance metadata

V1 should capture minimal provenance metadata even if it is not yet fully surfaced in the UI.

Recommended fields:

- source filename
- source extension / type
- imported at timestamp
- import mode:
  - replace
  - append
- target chapter packet id
- target chapter number
- transform mode:
  - `manual_file_import_v1`

### Storage options
If there is no clean existing metadata location for this on the chapter object, store it in a narrow import history/metadata field only if it can be done without creating fake governance state.

If that is too invasive for V1, capture the metadata in logs/telemetry first and defer durable user-visible provenance display.

---

## Validation rules

## File validation
Reject if:

- no file selected
- unsupported extension
- empty file
- file too large for the chosen limit

## Extraction validation
Reject if:

- extraction yields no usable content
- normalization fails
- output is invalid for editor consumption

## Commit validation
Reject if:

- selected chapter is missing
- project context is invalid
- existing save call fails

---

## Error handling

## Required error states

### Unsupported file type
Message should clearly state allowed file types.

### Extraction failure
Message should say import preview could not be generated.

### Empty content
Message should say the selected file did not contain usable prose.

### Save failure
Message should say import could not be saved into the chapter.

## Forbidden error behavior
- generic silent failure
- fake preview from partial extraction without warning
- fake success toast after failed save
- invisible fallback to some other target

---

## Security and sanitization

V1 must sanitize imported content before preview rendering and before editor insertion.

### Requirements
- no script execution
- no unsafe raw HTML injection
- safe markdown conversion
- editor-safe normalized content only

### Important
V1 is not a fidelity-preservation feature.
It is a safe prose import feature.

---

## Accessibility

The modal and import controls must be keyboard accessible.

Required:
- focus trap in modal
- labeled file input
- labeled replace/append controls
- accessible preview region
- accessible loading and error messaging

---

## Testing plan

## Backend tests

### File validation tests
- accepts `.txt`
- accepts `.md`
- accepts `.docx`
- rejects unsupported file types

### Extraction tests
- extracts plain text from `.txt`
- extracts markdown content from `.md`
- extracts usable text from `.docx`

### Normalization tests
- returns non-empty normalized content for valid inputs
- sanitizes unsafe content
- preserves paragraph structure at a basic level

### Failure tests
- empty file rejected
- malformed file handled safely
- extraction failure returns explicit error

---

## Frontend tests

### Rendering tests
- import button only visible when chapter editor is open
- modal opens and closes correctly

### Flow tests
- file selection triggers preview request
- preview renders extracted content
- replace mode saves imported content only
- append mode saves current plus imported content

### Error tests
- preview error shown correctly
- save error shown correctly
- no false success state after failure

---

## Manual QA checklist

1. Open a chapter in Writing Studio.
2. Import a `.txt` file with normal prose.
3. Confirm preview appears.
4. Confirm replace works.
5. Confirm append works.
6. Import a `.md` file with headings and paragraphs.
7. Confirm output is readable in editor.
8. Import a `.docx` file with normal body text.
9. Confirm output is readable in editor.
10. Try unsupported file type.
11. Confirm error is clear.
12. Try empty file.
13. Confirm error is clear.
14. Simulate save failure.
15. Confirm no fake success state.

---

## Documentation updates required

If V1 is implemented, update at minimum:

- `docs/CURRENT_STATE.md`
- relevant architecture index if needed
- any user-facing help text for Writing Studio if appropriate
- `docs/status/DOC_IMPACT.yaml` if that is the correct receipt path for the implementation

Do not claim broader import capability than what V1 actually supports.

---

## Hard guardrails for implementation

- Do not implement AI behavior in V1.
- Do not touch Blueprint authoring.
- Do not touch Planning Studio authoring.
- Do not create a fake generalized import framework that pretends later versions already exist.
- Do not add project-wide orchestration.
- Do not silently guess target documents.
- Do not write anywhere except the currently selected chapter prose target.
- Do not present placeholder UI that implies import features that are not actually implemented.
- Fail visibly instead of faking success.

---

## Definition of done

V1 is done only when:

- the user can import one `.docx`, `.md`, or `.txt` file into a selected chapter in Writing Studio,
- preview works,
- replace and append both work,
- save uses the real chapter update path,
- the feature stays strictly within Writing Studio,
- no other document types are mutated,
- all failure states are explicit,
- and the implementation does not pretend to support anything beyond this narrow V1.
