# Documentation Directory

> **Controlling authority:** the architecture canon in `docs/architecture/` defines product-model meaning, terminology, governance semantics, and surface semantics.
> Product docs, MVP docs, guides, trackers, and audits must align upward to that canon.

All project documentation is organized under `docs/` in the following subdirectories:

| Directory | Purpose |
|-----------|---------|
| `architecture/` | Controlling architecture canon and terminology policy |
| `product/` | Product thesis and governed lifecycle reference |
| `mvp/` | Active MVP truth hub, compatibility-path docs, acceptance criteria, and north-star tracker |
| `guides/` | Human and AI onboarding routers, quickstarts, and contributor guidance |
| `project-instructions/` | Legacy planning docs, file-management rules, and thin routing bridges |
| `audits/` | Historical audit snapshots and evidence logs |
| `governance/` | Governance policies: provenance, rights, originality, risk |
| `workflows/` | Stage-specific workflow documents |
| `schemas/` | Schema documentation |
| `qa/` | Editorial Review checklists, suites, test cases, and rubrics |
| `indexes/` | Index and manifest specifications |
| `templates/` | Templates for logging, packets, and manifests |

## Recommended entry points

- **Top-level product orientation:** [`../README.md`](../README.md)
- **Architecture canon:** [`architecture/README.md`](architecture/README.md)
- **Human onboarding router:** [`guides/START_HERE.md`](guides/START_HERE.md)
- **AI onboarding router:** [`guides/AI_AGENT_START_HERE.md`](guides/AI_AGENT_START_HERE.md)
- **Current implementation truth hub:** [`mvp/Development_Tracker_MVP.md`](mvp/Development_Tracker_MVP.md)
- **Developer setup:** [`guides/canonical_quickstart.md`](guides/canonical_quickstart.md)

## Truth-layer rule

Use these layers deliberately:

- **Canon:** `docs/architecture/`
- **Current reality:** `README.md` + `docs/mvp/Development_Tracker_MVP.md`
- **MVP compatibility path:** `docs/mvp/MVP_GOLDEN_PATH.md` and related MVP evaluation docs
- **Historical evidence:** dated files in `docs/audits/` and demoted legacy planning docs
