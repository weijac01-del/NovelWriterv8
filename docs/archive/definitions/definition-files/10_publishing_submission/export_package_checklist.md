# Export Package Checklist

## Definition summary

The Export Package Checklist holds the export-readiness checklist tied to final package assembly. It tracks whether the manuscript, metadata, Editorial Review reports, Blueprint snapshot, cover file, and formatting have been included and verified for the target export format.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Publishing / Submission Pack |
| **Item** | Export Package Checklist |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Partial |
| **Priority** | Next |

## Short purpose

Hold the export-readiness checklist tied to final package assembly.

## Definition boundaries

**What belongs in this item:**
- Export format (epub / pdf / docx / json_bundle)
- File status tracking
- Inclusion flags for manuscript, metadata, Editorial Review reports, Blueprint snapshot
- Cover file status, formatting verification
- Platform-specific requirements

**What does not belong in this item:**
- Detailed file-spec validation rules embedded in the checklist (those belong in the export engine)
- Manuscript content
- Metadata content (that belongs in the Metadata Sheet)

**How it differs from nearby item types:**
- **Export Package Checklist vs Metadata Sheet:** The Metadata Sheet holds the metadata content; the Export Package Checklist tracks whether metadata is included and verified
- **Export Package Checklist vs Distribution Checklist:** The Export Package Checklist tracks file assembly readiness; the Distribution Checklist tracks platform-specific distribution readiness

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| export_format | Target export format | epub / pdf / docx / json_bundle |
| file_status | Current assembly status | not_started / in_progress / complete / verified |
| manuscript_included | Whether the manuscript is included | |
| metadata_included | Whether metadata is included | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| qa_reports_included | Whether Editorial Review reports are included | |
| spec_snapshot_included | Whether a Blueprint snapshot is included | |
| cover_file_status | Status of the cover file | |
| formatting_verified | Whether formatting has been verified | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| platform_specific_requirements | Per-platform file specifications | |

### Advanced

None defined.

### Excluded

- Detailed file-spec validation rules embedded in the checklist (those belong in the export engine)

## Relationships and dependencies

- **Depends on:** Draft Manuscript, Metadata Sheet, Editorial Assessment
- **Informs:** Distribution Checklist
- **References:** Blueprint (for snapshot inclusion)
- **Feeds downstream:** Export and distribution workflow

## Template eligibility

**Template eligible later**

The Export Package Checklist is a valid document but is specific to the export stage.

## Runtime-promotion note

**Possible runtime candidate**

Maps to existing `ExportBundle` in `models.py` with fields for `export_id`, `project_title`, `exported_at`, `spec_summary`, `chapter_count`, `total_word_count`, `qa_passed`, `qa_summary`, `files_written`.

## Internal mapping note

- Current related repo file(s): `ExportBundle` in `models.py`
- Embedded or standalone status: Partial (related structure exists but checklist form is not first-class)
- Known internal naming: `ExportBundle`, `export_id`

## Notes

The Export Package Checklist bridges the editorial/revision workflow and the publishing/distribution workflow. It ensures that all necessary components are assembled and verified before the package leaves the system.
