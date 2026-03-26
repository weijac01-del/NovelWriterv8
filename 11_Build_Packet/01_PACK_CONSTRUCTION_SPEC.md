# Pack Construction Spec

## Purpose

This file locks the governing construction logic for NovelWriter's editorial-intelligence layer.

## Core decision

The correct build order is:

**research reports -> locked construction spec -> hand-authored seed packs -> selective open-source ingestion -> extraction/normalization -> pack enrichment/validation -> scaled pack creation**

## Pack families

The first-class editorial asset families should be:

1. Scene lexicon packs
2. Diction packs
3. Editorial rule packs
4. Voice packs
5. Phrase-pattern packs

## MVP scope

The MVP should start with only:

1. Scene lexicon packs
2. Diction packs

Everything else should be treated as later-wave enrichment.

## What a scene lexicon pack is

A scene lexicon pack is not a synonym list and not a phrase bank.
It is a structured asset that captures:

- scene function
- narrative purpose
- emotional target
- diction tendencies
- syntax/rhythm tendencies
- sensory emphasis tendencies
- dialogue tendencies
- anti-patterns
- cliché risks
- QA checks
- compatibility constraints

## What a diction pack is

A diction pack is not a glossary dump.
It is a structured asset that captures:

- domain and subdomain
- reader-facing authenticity goal
- narration/dialogue/interiority register differences
- vocabulary bands
- what to translate for reader clarity
- what to leave in-domain
- context-sensitive density rules
- false-note risks
- anti-patterns
- QA checks
- compatibility constraints

## Content philosophy

All packs must be:

- machine-readable
- composable
- originality-safe
- QA-aware
- usable at novel/chapter/scene level
- compatible with style presets and genre bundles

## What the reports are sufficient to do now

The reports are sufficient to lock:

- pack-family definitions
- pack-field philosophy
- first-wave pack priorities
- originality-safe rules
- retrieval/composition model
- QA philosophy
- seed-pack candidates

## What still requires external sources

External open-source sources are still needed for:

- broader vocabulary evidence
- domain terminology depth
- corpus-backed distributions
- scene-function term clustering
- later QA calibration
- later expansion/scaling

## Immediate conclusion

Do not build the entire library yet.
Do not stop at research summaries.
Build a small, hand-authored, research-backed seed layer first.
