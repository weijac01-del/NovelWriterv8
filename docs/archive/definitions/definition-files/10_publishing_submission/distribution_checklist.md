# Distribution Checklist

## Definition summary

The Distribution Checklist holds channel-specific distribution-readiness checks for release. It tracks whether the manuscript has been uploaded, metadata is consistent, ISBNs are assigned, pricing is set, and proof copies have been reviewed for each target distribution platform.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Publishing / Submission Pack |
| **Item** | Distribution Checklist |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Mixed |
| **Current Repo Status** | Missing |
| **Priority** | Later |

## Short purpose

Hold channel-specific distribution-readiness checks for release.

## Definition boundaries

**What belongs in this item:**
- Platform name (KDP, IngramSpark, Draft2Digital, etc.)
- Upload status
- Metadata consistency check
- ISBN assignment status
- Pricing and distribution settings
- Proof copy review status

**What does not belong in this item:**
- Platform login credentials
- Detailed API integration fields
- Manuscript content or metadata content (those are in other documents)

**How it differs from nearby item types:**
- **Distribution Checklist vs Export Package Checklist:** The Export Package Checklist tracks file assembly readiness; the Distribution Checklist tracks platform-specific distribution readiness
- **Distribution Checklist vs Submission Tracker:** The Submission Tracker is for traditional-path agent/editor submissions; the Distribution Checklist is for indie-path platform distribution

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| platform | Target distribution platform | KDP, IngramSpark, Draft2Digital, etc. |
| upload_status | Current upload status | not_started / uploaded / verified |
| metadata_consistent | Whether metadata matches across platforms | |
| isbn_assigned | Whether ISBN has been assigned | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| pricing_set | Whether pricing has been configured | |
| expanded_distribution_toggled | Whether expanded distribution is enabled | |
| proof_copy_reviewed | Whether a proof copy has been reviewed | |

### Optional

None defined.

### Advanced

None defined.

### Excluded

- Platform login credentials
- Detailed API integration fields

## Relationships and dependencies

- **Depends on:** Export Package Checklist, Metadata Sheet
- **Informs:** Release readiness decision
- **Feeds downstream:** Final publication

## Template eligibility

**Template eligible later**

The Distribution Checklist is a valid document but is specific to the indie publishing path and the distribution stage.

## Runtime-promotion note

**Needs verification**

No standalone schema exists. Indie path document.

## Internal mapping note

- Current related repo file(s): Needs verification
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema

## Notes

The Distribution Checklist is an operational per-platform tracking document. Each entry represents a distribution channel. It is most relevant for indie-path writers managing multi-platform distribution.
