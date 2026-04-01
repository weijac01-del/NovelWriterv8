---
title: "Trend Sources Policy"
version: "1.0.0"
source: "M2 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Trend Sources Policy

## Purpose
Define approved and prohibited sources for trend harvesting.

## Approved Sources (Examples)
- Internal sales and catalog analytics
- Licensed market reports
- Public-domain datasets with clear rights
- Internal keyword performance logs

## Prohibited Sources
- Scraped content from protected storefronts or platforms
- Pirated or rights-unclear datasets
- Content that violates platform ToS or privacy laws

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| source_type | string | internal/licensed/public | yes | n/a | Allowed set | Source category |
| approval_status | string | approved/rejected | yes | approved | Must be set | Governance state |
| retention_period | string | `PnD` ISO-8601 | yes | P365D | Must be valid | Data retention |
| usage_limits | string | free text | no | null | <= 200 chars | Restrictions |

## Validation Rules
- Any unapproved source must be rejected during intake.

## Invariants
- All sources must pass rights and provenance checks.

## Common Failure Modes
- Ambiguous rights status on public datasets.

## Change Log
- 2026-01-28: Initial trend source policy defined.
