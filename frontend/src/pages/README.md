# Route Surfaces Map

This file explains how to work safely in `frontend/src/pages/`.

## Purpose

Files in this folder are route-level surfaces. They should express surface behavior, not become dumping grounds for reusable logic, shared contracts, or duplicated backend policy.

## Current route model

The route registry lives in `frontend/src/App.tsx`.

Use `App.tsx` as the source for:
- current live route paths
- demoted route redirects
- compatibility route entry points
- surface names actually mounted in the app

## Ownership law

Pages must preserve the repo's ownership model:

- Blueprint page owns Blueprint authoring
- Planning surface owns Planning Document authoring
- Writing Studio owns chapter prose authoring
- compatibility/detail/editor pages may reroute or remain read-only where appropriate

## Do not do these things

- Do not add real editing authority to a compatibility page because it is convenient.
- Do not duplicate backend policy checks in several pages when the rule belongs in a shared hook or API seam.
- Do not introduce writer-facing terminology that conflicts with canon docs.
- Do not silently treat unavailable data as healthy data.

## Common page categories in this repo

- primary owned surfaces
- workflow/guided surfaces
- compatibility/detail surfaces
- settings/analytics/supporting surfaces

When editing a page, state which category it belongs to before changing behavior.

## Validation expectation

For any page change:
- validate the route behavior
- validate project-context handling if query params are involved
- validate loading, empty, blocked, and error states when applicable
- validate deep-link behavior if the page participates in reroute or compare flows
