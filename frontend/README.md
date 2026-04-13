# NovelWriter Frontend

The frontend is the web control plane for NovelWriter. It must implement the architecture canon; it does not define product truth.

## Frontend surface responsibilities

- maintain current project context
- provide guided **Workflow** entry and continuation
- expose **Blueprint** as the governing design surface
- expose **Planning Studio** as the planning-document editing surface
- expose **Writing Studio** as the chapter-prose surface
- expose compatibility document browser/detail routes for search, preview, and deep links

## Surface ownership rules (must be preserved)

- Blueprint Sections are edited only in **Blueprint** (`/blueprint`).
- Planning Documents are edited only in **Planning Studio** (`/planning`).
- Chapter prose is edited only in **Writing Studio** (`/workstation`).
- Writing Studio may show Blueprint and Planning materials only as read-only reference.

## Primary routes

| Route | Visible surface | Role |
|---|---|---|
| `/projects` | Project Selection | Choose/switch current project |
| `/new-run` | Workflow launch | Start guided workflow |
| `/dashboard` | Project Overview | Project-level status and next actions |
| `/runs` | Workflow History | Guided workflow history |
| `/runs/:checkpointId` | Workflow detail | Workflow timeline and outputs |
| `/blueprint` | Blueprint | Governing Blueprint Sections |
| `/planning` | Planning Studio | Editable Planning Documents |
| `/workstation` | Writing Studio | Chapter prose editor + reference pane |
| `/artifacts` | Documents | Compatibility/search document browser |
| `/artifacts/:artifactId` | Document detail | Compatibility detail + ownership rerouting |
| `/editor/:artifactId` | Document editor | Compatibility editor path |
| `/compare/:artifactId/:otherRevision` | Compare Versions | Version diff |
| `/analytics` | Progress & Quality | Metrics and quality visibility |
| `/settings` | Settings | Environment and engine settings |

Internal route names remain technical. Visible language must stay canon-aligned.

## Documentation entry points

- Product entry: [`../README.md`](../README.md)
- Architecture canon: [`../docs/architecture/README.md`](../docs/architecture/README.md)
- Current implementation truth: [`../docs/CURRENT_STATE.md`](../docs/CURRENT_STATE.md)
- Open issue ledger: [`../docs/ACTIVE_ISSUES.md`](../docs/ACTIVE_ISSUES.md)
- Contributor protocol: [`../AGENTS.md`](../AGENTS.md)
