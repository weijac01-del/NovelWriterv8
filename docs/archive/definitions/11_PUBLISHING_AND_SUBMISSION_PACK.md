## Pack 10: Publishing / Submission Pack

**Purpose:** Path-aware publishing artifacts. Traditional, indie, and hybrid publishing require overlapping but materially different documents. These appear only when the project has a publishing-path choice or export objective.

**Pack type:** Publishing-path-specific. Optional until export stage.

---

### 10.1 Query Letter

**Writer-facing label:** Query Letter
**Internal repo mapping:** No standalone schema. Publishing artifacts are referenced in export workflows.
**Scope:** Per-submission. Traditional path.

#### Required

| Field | Type | Notes |
|---|---|---|
| agent_personalization_hook | string | Why this specific agent. |
| story_hook | string | 1-3 sentences. The pitch, not the synopsis. |
| title | string | |
| word_count | integer | |
| genre | string | |
| comps | array[object] | 1-3 titles. Each: title, author, year. |
| synopsis_hook | string | Brief plot summary. Not the full synopsis. |
| author_bio | string | |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| publishing_credits | string | |
| personalization_notes | string | Research notes on the agent. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| requested_materials | string | What the agent's guidelines say to include. |
| submission_date | date | |
| response_status | enum | pending / requested / rejected / offer |

#### Excluded

- Full synopsis embedded in query (they are separate documents)
- "Elevator pitch" as a separate artifact (it is a component of the query)

---

### 10.2 Synopsis

**Writer-facing label:** Synopsis
**Internal repo mapping:** No standalone schema.
**Scope:** Project-level. Traditional path.

#### Required

| Field | Type | Notes |
|---|---|---|
| synopsis_text | string | 1-2 pages. Full arc. |
| length_version | enum | one_page / two_page |
| protagonist_name | string | |
| central_conflict | string | |
| major_plot_beats | array[string] | Act structure or beat-level. |
| ending_revealed | boolean | Must be true. A synopsis that does not reveal the ending is a blurb, not a synopsis. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| main_character_labels | array[string] | Keep attention on principal cast only. |
| genre | string | |
| word_count | integer | |

#### Excluded

- Cliffhanger blurbs
- Back-cover tone
- "Spoiler-free" logic (the synopsis must reveal the ending)

---

### 10.3 Back Cover Blurb / Jacket Copy

**Writer-facing label:** Blurb
**Internal repo mapping:** No standalone schema. Distinct from synopsis.
**Scope:** Project-level. Indie path primarily, but useful for all paths.

#### Required

| Field | Type | Notes |
|---|---|---|
| target_audience | string | |
| hook_line | string | The grabber. |
| body_copy | string | 150-300 words for fiction. Reader-facing marketing copy. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| reading_experience_promise | string | "For fans of X and Y" comp positioning. |
| genre | string | |
| tone_signal | string | |

#### Optional

| Field | Type | Notes |
|---|---|---|
| retailer_variants | array[object] | Platform-specific versions (Amazon, etc.). |

#### Excluded

- Ending reveals (the blurb is a hook, not a synopsis)
- Auto-generation from synopsis (the logic is different enough that the result will be wrong; flag as linked, do not generate)

---

### 10.4 Metadata Sheet

**Writer-facing label:** Publication Metadata
**Internal repo mapping:** No standalone schema. Related to export bundle fields.
**Scope:** Project-level. Indie path.

#### Required

| Field | Type | Notes |
|---|---|---|
| title | string | |
| author_name | string | |
| genre_or_bisac_primary | string | |
| keywords | array[string] | Up to 7 for KDP. |
| book_description | string | Platform-ready, formatted. |
| publication_date | date | |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| isbn_ebook | string | |
| isbn_print | string | |
| bisac_secondary | string | |
| price_ebook | string | |
| price_print | string | |
| series_name | string | If applicable. |
| series_number | integer | If applicable. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| subtitle | string | |
| expanded_distribution | boolean | |
| kdp_select_enrollment | boolean | |
| trim_size | string | |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| platform_specific_overrides | array[object] | Per-platform metadata differences. |
| territory_language_strategy | string | |

#### Excluded

- Platform-specific pricing as schema-locked required fields (prices change frequently)
- Fields requiring information not yet available (ISBN before purchase, pub date before decision)

---

### 10.5 Comp Title Sheet (Publishing Context)

**Writer-facing label:** Comp Titles (Submission)
**Internal repo mapping:** Overlaps with Pack 1 comp titles. In publishing context, comps serve the agent/editor, not internal planning.
**Scope:** Per-submission.

#### Required

| Field | Type | Notes |
|---|---|---|
| comp_title | string | |
| comp_author | string | |
| comp_year | integer | |
| comparison_rationale | string | What makes this a valid comp. |
| contrast_rationale | string | How the submission differs. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| comp_publisher | string | |
| sales_category_notes | string | For nonfiction proposals. |

#### Excluded

- More than 5 comps for fiction queries (2-3 is standard)
- Comps older than 5 years without strong justification

---

### 10.6 Submission Tracker

**Writer-facing label:** Submission Tracker
**Internal repo mapping:** No standalone schema. Database/table structure, not a traditional document.
**Scope:** Per-project. Traditional path.

#### Required

| Field | Type | Notes |
|---|---|---|
| agent_or_editor | string | |
| date_sent | date | |
| materials_sent | array[string] | |
| response_status | enum | pending / full_requested / partial_requested / rejected / offer / no_response |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| agent_target_notes | string | Research notes on this agent. |
| response_date | date | |
| follow_up_date | date | |
| personalization_notes | string | |

#### Excluded

- Full query letter text duplicated per submission entry

---

### 10.7 Export Package Checklist

**Writer-facing label:** Export Checklist
**Internal repo mapping:** `ExportBundle` in `models.py`. Fields: `export_id`, `project_title`, `exported_at`, `spec_summary`, `chapter_count`, `total_word_count`, `qa_passed`, `qa_summary`, `files_written`.
**Scope:** Per-export.

#### Required

| Field | Type | Notes |
|---|---|---|
| export_format | enum | epub / pdf / docx / json_bundle |
| file_status | enum | not_started / in_progress / complete / verified |
| manuscript_included | boolean | |
| metadata_included | boolean | |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| qa_reports_included | boolean | |
| spec_snapshot_included | boolean | |
| cover_file_status | string | |
| formatting_verified | boolean | |

#### Optional

| Field | Type | Notes |
|---|---|---|
| platform_specific_requirements | array[object] | Per-platform file specs. |

#### Excluded

- Detailed file-spec validation rules embedded in the checklist (those belong in the export engine)

---

### 10.8 Distribution Checklist

**Writer-facing label:** Distribution Checklist
**Internal repo mapping:** No standalone schema. Indie path.
**Scope:** Per-release.

#### Required

| Field | Type | Notes |
|---|---|---|
| platform | string | KDP, IngramSpark, Draft2Digital, etc. |
| upload_status | enum | not_started / uploaded / verified |
| metadata_consistent | boolean | |
| isbn_assigned | boolean | |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| pricing_set | boolean | |
| expanded_distribution_toggled | boolean | |
| proof_copy_reviewed | boolean | |

#### Excluded

- Platform login credentials
- Detailed API integration fields

---


## See also

- [Field Definition Package Index](00_FIELD_DEFINITION_PACKAGE_INDEX.md)
- [Shared Field Governance](01_SHARED_FIELD_GOVERNANCE.md)