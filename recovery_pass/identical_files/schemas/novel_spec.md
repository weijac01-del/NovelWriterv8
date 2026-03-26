---
title: "Novel Spec Canonical Schema"
version: "1.0.0"
source: "M0 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Novel Spec Canonical Schema

## Purpose
Define the fully populated, variable-first Novel Spec that must be locked before drafting begins.

## Scope
Applies to all projects that require deterministic drafting inputs. The spec is immutable post-lock except through change-control workflow.

## Variable Taxonomy (High-Level)
- **Core Identity:** genre, audience, market positioning
- **Narrative Design:** POV, tense, structure, pacing, themes
- **World & Setting:** era, location, rules, tech/magic constraints
- **Character System:** protagonist, antagonist, supporting cast, arcs
- **Plot System:** beats, turning points, climax, resolution
- **Style Palette:** linked palette ID and overrides
- **Compliance Controls:** content ratings, safety, originality safeguards

## Stable ID Rules
- **id format:** `spec_<slug>_<YYYYMMDD>_<seq>`
- Must include `lock_status` and `lock_timestamp` when locked.

## Versioning Rules
- Use SemVer for schema, and `spec_revision` for spec content revisions.

## Traceability Requirements
- Every major field must include `source_refs` or `rationale_refs`.
- Maintain `change_log` entries for any post-lock changes.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| id | string | `spec_*` | yes | n/a | Must match ID format | Stable identifier |
| created_at | datetime | ISO-8601 | yes | auto | <= updated_at | System timestamp |
| updated_at | datetime | ISO-8601 | yes | auto | >= created_at | System timestamp |
| version | string | SemVer | yes | `1.0.0` | SemVer format | Schema version |
| source_refs | array | URIs/paths | yes | [] | Non-empty | Provenance |
| rights_flags | array | controlled | yes | [] | Must be set | Rights controls |
| tags | array | controlled | no | [] | Must use taxonomy | Labels |
| status | string | draft/locked/retired | yes | draft | Valid status | Lifecycle |
| spec_revision | string | `r<NN>` | yes | r01 | Must increment on change | Spec version |
| lock_status | string | unlocked/locked | yes | unlocked | Must be valid | Lock state |
| lock_timestamp | datetime | ISO-8601 | no | null | Required if locked | Lock time |
| title_working | string | free text | yes | n/a | <= 120 chars | Working title |
| genre_primary | string | controlled | yes | n/a | Must be allowed | Primary genre |
| genre_secondary | array | controlled | no | [] | Allowed list | Secondary genres |
| audience_age_band | string | MG/YA/NA/Adult | yes | Adult | Must be allowed | Audience target |
| word_count_target | integer | 30k-200k | yes | n/a | Range 30k-200k | Length target |
| pov | string | first/third/limited/multi | yes | n/a | Must be allowed | POV mode |
| tense | string | past/present | yes | past | Must be allowed | Tense |
| structure_model | string | controlled | yes | n/a | Must be allowed | Narrative structure |
| pacing_profile | object | structured | yes | n/a | Must include act pacing | Pacing controls |
| themes | array | controlled/free | yes | [] | At least one | Theme list |
| setting | object | structured | yes | n/a | Must include era/location | World setting |
| character_roster | array | structured | yes | [] | Must include protagonist | Character system |
| plot_outline | object | structured | yes | n/a | Must include beats | Plot plan |
| style_palette_id | string | `style_*` | yes | n/a | Must resolve | Style reference |
| style_overrides | object | structured | no | {} | Must align with palette | Overrides |
| content_rating | string | clean/moderate/explicit | yes | moderate | Must be allowed | Ratings control |
| originality_controls | object | structured | yes | n/a | Must include safeguards | Anti-imitation |
| compliance_flags | array | controlled | no | [] | Use taxonomy | Platform policies |
| change_log | array | structured | no | [] | Required post-lock | Change history |

## Validation Rules
- `lock_status=locked` requires populated required fields and `lock_timestamp`.
- `style_palette_id` must resolve to an approved palette.
- `character_roster` must define arcs for core characters.

## Invariants
- Drafting cannot begin unless `lock_status=locked`.
- Post-lock changes must be recorded in `change_log` and approved.

## Common Failure Modes
- Missing style palette linkage.
- Plot outline mismatched to pacing profile.
- Unlocked spec used for drafting.
