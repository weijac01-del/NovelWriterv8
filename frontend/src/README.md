# Frontend Source Map

This file is a local wayfinding map for `frontend/src/`.

The frontend implements NovelWriter's web control plane. It does not define product truth. Product truth is controlled by:

1. `docs/architecture/README.md`
2. `docs/CURRENT_STATE.md`
3. `docs/ACTIVE_ISSUES.md`
4. `README.md`
5. `AGENTS.md`

## What lives here

- `pages/` — route-level surfaces
- `features/` — larger domain-specific UI and interaction seams
- `components/` — shared UI building blocks and cross-surface primitives
- `api/` — frontend HTTP client contracts to backend endpoints
- `types/` — frontend contract and shape definitions
- `store/` — app-level state and persistence
- `utils/` — small reusable helpers
- `hooks/` — reusable React hooks
- `planning/` — planning-domain authority and helpers
- `styles/` — global or shared styling

## Canonical surface ownership rules

These rules are non-negotiable and must be preserved:

- Blueprint Sections are edited only in Blueprint.
- Planning Documents are edited only in Planning Studio.
- Chapter prose is edited only in Writing Studio.
- Compatibility routes may inspect, preview, deep-link, or reroute, but they do not become the owning edit surface.

## Edit guidance

When making a frontend change, identify first whether the change belongs to:

- a route-level page
- a shared feature module
- a shared component
- an API contract
- app-wide state or routing

Do not patch a compatibility surface when the real change belongs to the owning surface.

## High-risk seams

The following files and areas require extra care because they span many concepts or old and new seams:

- `App.tsx` — primary route registry and compatibility redirects
- `api/client.ts` — mixed frontend API seam across multiple surfaces and migration layers
- `store/` — project-context and reentry behavior
- compatibility routes under document/detail/editor flows

## Required validation after frontend changes

At minimum, run the checks appropriate to the touched surface.

Examples:
- route/page change: relevant frontend tests for that page plus type-check if contracts moved
- shared component change: all directly affected consumers
- API contract change: type-check and affected route/component tests
- broad/shared change: `npm test --prefix frontend`, `npx tsc -b --noEmit`, `npx vite build`, and `npm run lint` in `frontend/`

## Read next

- `frontend/README.md`
- `frontend/src/pages/README.md`
- `frontend/src/features/README.md`
- `docs/architecture/06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`
- `docs/CURRENT_STATE.md`
