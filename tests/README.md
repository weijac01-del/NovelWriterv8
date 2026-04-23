# Test Map

This file explains how to use the test suite safely and honestly.

## Purpose

Tests in this repo are not a decoration layer. They are part of the truthfulness contract. They should help distinguish:
- pre-existing red baseline
- change-introduced regression
- environment-limited failure
- missing coverage

## Test posture

When reporting validation:
- state exactly what ran
- state what did not run
- do not claim full validation from partial runs
- distinguish targeted validation from full-suite validation

## What to add when behavior changes

Prefer tests that prove real behavior over tests that merely snapshot markup.

Focus especially on:
- route ownership and rerouting behavior
- blocked/fail-closed behavior
- provenance and composition truth
- compatibility-route behavior
- project-context handling
- deep-link recovery paths
- loading, empty, error, and unavailable states

## Suggested organization rule

When adding tests, keep them near the behavior family they protect and name them so the owning surface or contract is obvious.
