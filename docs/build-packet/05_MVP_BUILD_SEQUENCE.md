# MVP Build Sequence

## Purpose

This file turns the construction spec into an execution sequence.

## Phase 1: Lock the blueprint

Produce and freeze:

- pack families
- MVP scope
- pack-field philosophy
- originality-safe rules
- source-ingestion philosophy
- QA philosophy

## Phase 2: Create the seed layer

Hand-author:

- 5 first-wave scene lexicon packs
- 5 first-wave diction packs

The goal is not scale.
The goal is proving the system.

## Phase 3: Connect top external sources

Begin ingesting only a small, curated set of top sources.
Do not ingest everything.

Suggested first source wave:

- book-scale extraction tooling
- cleaned fiction corpus
- fiction-only corpus subset
- one semantic/event resource
- one domain terminology source

## Phase 4: Normalize and abstract

For each source, extract only:

- structured metadata
- vocabulary distributions
- semantic/action structures
- dialogue/continuity signals
- QA-relevant statistics

Do not expose raw source passages downstream.

## Phase 5: Enrich and validate seed packs

Use the extracted signals to:

- refine vocabulary bands
- refine anti-patterns
- refine QA thresholds
- validate compatibility assumptions
- identify missing fields

## Phase 6: Expand cautiously

Only after the MVP seed layer works should the project expand into:

- second-wave scene lexicons
- second-wave diction packs
- voice packs
- editorial rule packs
- later phrase-pattern packs

## Immediate practical next artifact

The next artifact after this packet should be:

**schema skeletons only**

Not full content.
Not broad ingestion.
Not giant libraries.

The correct next move is to turn the locked design into machine-readable schema skeletons and example empty shells.
