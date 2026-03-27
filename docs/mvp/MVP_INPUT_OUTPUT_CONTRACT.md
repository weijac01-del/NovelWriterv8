# MVP Input/Output Contract

> Operational contract for what must go into an MVP run and what must come out.

## 1) Required Inputs (Must Exist)

| Input | Type | Required | Notes |
|---|---|---|---|
| Seed premise | Text | Yes | One concise premise/logline/idea statement. |
| Genre target | Enum/text | Yes | Broad genre/subgenre intent. |
| Audience target | Text | Yes | Reader band and promise target. |
| Tone/style intent | Text/sliders/preset | Yes | Minimal style direction (e.g., dark/cozy, plain/elevated). |
| Run metadata | Structured | Yes | Run ID, timestamps, source provenance. |

## 2) Optional Inputs (Allowed)

| Input | Type | Optional | Notes |
|---|---|---|---|
| Seed draft/outline | Document packet | Yes | Used as expansion substrate. |
| Research notes | Packet | Yes | World/technical/history/context notes. |
| Editorial feedback | Packet | Yes | Constraints, red lines, reviewer notes. |
| Prior-series artifacts | Packet | Yes | For continuity if applicable. |

## 3) Stage Outputs (Required by Sequence)

| Stage | Required Output Artifact | Required for Next Stage |
|---|---|---|
| Input capture | Input packet bundle | Yes |
| Normalization | Normalized packet + log | Yes |
| Concept generation | Concept packet set | Yes |
| Concept evaluation | Scored evaluation + greenlight record | Yes |
| Spec build | Draft Novel Spec | Yes |
| Validate/lock | Validation report + locked spec snapshot + lock record | Yes |
| Planning | Beat/chapter/scene planning artifacts | Yes |
| Drafting | Chapter draft packets + trace logs | Yes |
| Continuity | Continuity ledger update + conflict flags | Yes |
| QA | QA pass/fail report + severities | Yes |
| Revision | Revised manuscript version + change log | Yes |
| Export | Export package + manifest | Terminal |

## 4) Final Output Contract (MVP Complete)

A run is output-complete only if final package includes:
1. Revised manuscript output.
2. Locked spec snapshot used for generation.
3. QA report(s) that informed revision.
4. Revision change log/packet.
5. Continuity ledger snapshot.
6. Export manifest with run metadata.

## 5) Required vs Optional vs Future

## Required now (MVP)
- End-to-end artifact chain from input packet to export manifest.
- Mandatory lock before drafting.
- At least one QA-informed revision pass.
- Traceability from manuscript output back to run artifacts.

## Optional now (MVP-compatible)
- Additional corpora ingestion depth.
- Additional manual review steps between stages.
- Additional non-blocking QA diagnostics.

## Future (Perfect-target, not MVP requirement)
- Fully automated external trend connectors.
- Full UI-led spec editing/lock workflows.
- Fully automated multi-pass revision pipeline.
- Rich visual orchestration/graph observability.
