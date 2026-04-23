# Feature Modules Map

This file explains how to work safely in `frontend/src/features/`.

## Purpose

`features/` is for domain-specific behavior that is too large or too cohesive to live directly in a page or generic component.

Examples include:
- imports
- provenance/review flows
- composition or refresh flows
- planning-domain feature modules
- export or governance feature modules

## What belongs here

Put code here when it is:
- specific to one product concept or workflow
- reused by a small set of related surfaces
- too stateful or domain-specific for `components/`

## What does not belong here

Do not put code here if it is:
- a generic visual primitive
- a global utility
- a route definition
- a backend contract type that should live in `types/`
- page-specific throwaway logic that should stay near one page

## Hard guardrails

- Do not fake success when backend truth is unavailable.
- Do not create optimistic UI that implies a workflow is operational if the backend or route contract does not support it.
- Do not create parallel state models for existing governed behavior.
- Do not invent cross-surface ownership shortcuts.

## Before editing

Check:
- which page consumes the feature
- which backend endpoints it depends on
- which types it depends on
- whether it is canonical or compatibility-only
- whether the current behavior is described in `docs/CURRENT_STATE.md`
