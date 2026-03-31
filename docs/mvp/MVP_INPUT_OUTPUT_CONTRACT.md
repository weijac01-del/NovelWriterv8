# MVP Input/Output Contract

> Operational contract for what must go into an MVP Workflow and what must come out.

## 1) Required Inputs (Must Exist)

| Input | Type | Required | Notes |
|---|---|---|---|
| Seed premise | Text | Yes | One concise premise/logline/idea statement. |
| Genre target | Enum/text | Yes | Broad genre/subgenre intent. |
| Audience target | Text | Yes | Reader band and promise target. |
| Tone/style intent | Text/preset | Yes | Minimal style direction is required; richer slider-based style controls remain an enhancement, not a blocker. |
| Project metadata | Structured | Yes | Project ID, timestamps, source provenance. |
| Drafting mode | Boolean / mode flag | Yes | Guided Workflow defaults to AI drafting with deterministic fallback available. |

## 2) Optional Inputs (Allowed)

| Input | Type | Optional | Notes |
|---|---|---|---|
| Seed draft/outline | Document packet | Yes | Used as expansion substrate. |
| Research notes | Packet | Yes | World/technical/history/context notes. |
| Editorial feedback | Packet | Yes | Constraints, red lines, reviewer notes. |
| Prior-series documents | Packet | Yes | For continuity if applicable. |

## 3) Stage Outputs (Required by Sequence)

| Stage | Required Output Document | Required for Next Stage |
|---|---|---|
| Input capture | Input packet bundle | Yes |
| Normalization | Normalized packet + log | Yes |
| Concept generation | Concept packet set | Yes |
| Concept evaluation | Scored evaluation + greenlight record | Yes |
| Spec build | Draft Novel Blueprint | Yes |
| Readiness check/lock | Readiness report + locked Blueprint snapshot + lock record | Yes |
| Planning | Beat/chapter/scene planning documents + chapter review surface | Yes |
| Drafting | Chapter draft packets + trace logs (AI drafting standard path with procedural fallback) | Yes |
| Continuity | Continuity ledger update + conflict flags | Yes |
| Editorial Review | Editorial Review pass/fail report + severities | Yes |
| Revision | Revised manuscript version + change log | Yes |
| Export | Export package + manifest | Terminal |

## 4) Final Output Contract (MVP Complete)

A Workflow is output-complete only if final package includes:
1. Revised manuscript output.
2. Locked Blueprint snapshot used for generation.
3. Editorial Review report(s) that informed revision.
4. Revision change log/packet.
5. Continuity ledger snapshot.
6. Export manifest with Project metadata.

## 5) Required vs Optional vs Future

## Required now (MVP)
- End-to-end document chain from input packet to export manifest.
- Mandatory lock before drafting.
- At least one Editorial Review–informed revision pass.
- Traceability from manuscript output back to Project documents.

## Optional now (MVP-compatible)
- Additional corpora ingestion depth.
- Additional manual review steps between stages.
- Additional non-blocking Editorial Review diagnostics.

## Future (Perfect-target, not MVP requirement)
- Fully automated external trend connectors.
- Further Blueprint authoring ergonomics beyond the current guided review/edit/lock flow.
- Fully automated multi-pass revision Workflow.
- Rich visual orchestration/graph observability.
