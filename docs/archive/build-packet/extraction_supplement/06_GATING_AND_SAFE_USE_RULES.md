# Gating and Safe-Use Rules

## Purpose

This file defines how supplemental extraction outputs should be gated.
Treat the architecture canon as controlling authority for product interpretation and the terminology policy as binding for visible language, but keep compatibility literals in this file unchanged unless a verified migration-safe change explicitly requires a rename.

## Core rule

Supplemental extraction outputs may be larger, messier, and less directly pack-ready than MVP outputs.

Therefore they require stronger gating.

## Allowed downstream-use classes

Every extracted record or bundle must be labeled as one of:

1. `direct_structured_ingestion`
2. `abstraction_only`
3. `qa_only`
4. `quarantined`

## Default posture by class

### Voice-supporting sources
Default: `abstraction_only`

### Phrase-pattern-supporting sources
Default: `abstraction_only`

### Giant persona systems
Default: `abstraction_only`

### Omnibus scene databases
Default: `abstraction_only`

### Massive narrative graphs
Default: `direct_structured_ingestion` for graph structure, but `abstraction_only` for any text-bearing payloads

## Human review triggers

Flag `requires_human_review = true` when:
- the source is IP-heavy
- memorable phrasing is present in large quantity
- voice behavior looks too tied to recognizable characters
- scene units are inseparable from copyrighted expressive text
- provenance is mixed or unclear
- downstream use is not obvious

## Extraction-safe transformations

Preferred transformations include:
- clustering
- tagging
- summarizing
- role labeling
- edge extraction
- register labeling
- cadence labeling
- abstract pattern extraction
- forbidden-form extraction

## Forbidden transformations

Do not allow:
- quote-bank generation
- memorized line harvesting
- signature-phrase preservation as an active asset
- author-like language templates
- direct retrieval of expressive source passages for generation

## Relationship to fixed packet rules

These rules extend, and do not weaken, the fixed packet’s originality-safe authoring rules.

## Operational conclusion

Agents can extract broadly now, but the outputs must remain:
- evidence-oriented
- provenance-tagged
- risk-aware
- and downstream-constrained
