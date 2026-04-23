# Implementation Map

This file is a machine-friendly repo map for contributors and coding agents.

It is not architecture canon. It is a navigation aid that points to the current live seams.

## Front-door truth docs

1. `docs/architecture/README.md`
2. `docs/CURRENT_STATE.md`
3. `docs/ACTIVE_ISSUES.md`
4. `README.md`
5. `AGENTS.md`

## Frontend entry points

- Route registry: `frontend/src/App.tsx`
- Frontend API seam: `frontend/src/api/client.ts`
- Route-level surfaces: `frontend/src/pages/`
- Domain feature modules: `frontend/src/features/`
- Shared components: `frontend/src/components/`
- App state / reentry / project context: `frontend/src/store/`

## Backend entry points

- HTTP app and route hub: `src/novelwriter/web/app.py`
- Core schema entities: `src/novelwriter/models.py`
- Composition / refresh / provenance seams: `src/novelwriter/composition/`
- Import logic: `src/novelwriter/imports/`
- Governed content pipeline: `src/novelwriter/content_pipeline/`

## Compatibility and caution zones

These seams often appear editable but are not the right place for product ownership drift:
- compatibility document/detail/editor routes
- migration-bridge behavior between old and current surfaces
- technical route/object names that are intentionally distinct from writer-facing canon

## First-check rule

Before editing, identify:
1. the owning surface
2. the real contract seam
3. whether the area is canonical or compatibility-only
4. the minimum validation needed
