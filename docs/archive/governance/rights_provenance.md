---
title: "Rights, Provenance, and Usage Policy"
version: "1.0.0"
source: "M0 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Rights, Provenance, and Usage Policy

## Purpose
Define how sources are tracked, what permissions are required, and how usage flags control downstream generation.

## Rights Flags (Controlled Vocabulary)
- `rights:public_domain`
- `rights:licensed`
- `rights:owned`
- `rights:unknown`
- `rights:restricted`
- `usage:analysis_only`
- `usage:generative_allowed`
- `usage:blocked`

## Provenance Requirements
- All artifacts must include `source_refs` to original inputs.
- `source_refs` must include a stable pointer and a content hash when available.

## Usage Controls
- `usage:blocked` prohibits any downstream generative use.
- `usage:analysis_only` allows summarization and metadata extraction only.
- `usage:generative_allowed` permits usage in drafting subject to originality policy.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| rights_flags | array | controlled | yes | [] | Must include at least one rights flag | Rights status |
| source_refs | array | URIs/paths | yes | [] | Must be resolvable | Provenance |
| source_hash | string | hash | no | null | 32-128 chars | Deduplication |
| allowed_use | string | analysis_only/generative/blocked | yes | analysis_only | Must align with rights_flags | Usage mode |
| provenance_note | string | free text | no | null | <= 300 chars | Notes |

## Validation Rules
- Any `rights:unknown` must set `allowed_use=analysis_only`.
- Any `rights:restricted` must set `allowed_use=blocked` unless legal waiver exists.

## Invariants
- No generative output from sources lacking clear rights.

## Common Failure Modes
- Missing rights flags on imported sources.
- Conflicting rights flags across merged sources.

## Change Log
- 2026-01-28: Initial policy defined.
