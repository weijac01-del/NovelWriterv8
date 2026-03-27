---
id: DOC-SAFETY-ORIGINALITY
type: policy
status: active
version: v1.0
created: 2025-01-28
updated: 2025-01-28
depends_on: []
tags: [safety, originality]
provenance:
  source: generated
  rights: owned
summary: Originality and safety guardrails for NovelWriter.
---

# Safety & Originality Guardrails

## Non-negotiable rules

- **No living-author imitation**: style palettes must be parameterized and anonymized.
- **No copying**: outputs must be original and not derived from protected text.
- **Rights-aware ingestion**: materials without rights clearance are metadata-only and analysis-only.

## Style system constraints

- Palettes encode sliders (tone, rhythm, diction) without author names.
- QA checks flag too-close phrasing, excessive trope mimicry, or unsafe content.

## Traceability

Every output must list its inputs and versions. This is enforced in schema validation and manifests.
