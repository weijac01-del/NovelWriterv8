# Source Library Mapping Layer

> **Purpose:** Complete, authoritative, pack-aware, target-aware source library mapping for all legacy and support materials in the NovelWriter repository.
>
> **Date:** 2026-03-30

---

## What This Layer Does

This layer answers the following questions with explicit, repo-truthful classification:

- What source material supports a **Definition** directly?
- What source material supports a **Template** directly?
- What source material remains a **Document support source** rather than becoming a reusable asset?
- What source material should remain or be promoted as a **Library Asset**?
- What source material should be retained as an **Example**?
- What source material is **archive / duplicate / stale / non-adopted**?
- What belongs to Packs 8 and 9 as support-layer material only?
- What should be handled **Now**, **Next**, or **Later**?

---

## Source Reservoirs Mapped

| Reservoir | Path | Items | Wave |
|-----------|------|-------|------|
| Structure schemas | `docs/schemas/` | 11 | Wave 1 |
| Schema skeletons | `docs/schema-skeletons/` | 8 | Wave 1 |
| Support/overlay libraries | `libraries/` | 75 | Wave 2 |
| Extracted candidates | `done/production_extraction_layer_v2/` | 106 | Wave 3 |
| **Total** | | **200** | |

---

## Destination-Layer Coverage and KPI Summary

| Destination layer | Count |
|---|---|
| **Definition** | 8 |
| **Template support** | 10 |
| **Document support source** | 2 |
| **Library Asset** | 87 |
| **Example** | 3 |
| **Archive / duplicate / stale / non-adopted** | 90 |
| **Total inventoried items** | **200** |

### Priority buckets

| Priority bucket | Count |
|---|---|
| **Now** | 78 |
| **Next** | 24 |
| **Later** | 98 |
| **Total inventoried items** | **200** |

### Priority × destination-layer cross-check

| Bucket | Definition | Template support | Document support source | Library Asset | Example | Archive / duplicate / stale / non-adopted | Total |
|---|---|---|---|---|---|---|---|
| **Now** | 0 | 8 | 0 | 70 | 0 | 0 | 78 |
| **Next** | 8 | 2 | 2 | 9 | 3 | 0 | 24 |
| **Later** | 0 | 0 | 0 | 8 | 0 | 90 | 98 |
| **Total** | **8** | **10** | **2** | **87** | **3** | **90** | **200** |

---

## Pack Coverage Summary

| Pack | Assigned source items | Summary |
|---|---:|---|
| **01 — Project Foundation** | 4 | Template-support sources only |
| **02 — Structure Planning** | 1 | Template-support source only |
| **03 — Character** | 1 | Example-only source |
| **04 — World / Setting / Research** | 1 | Template-support source only |
| **05 — Continuity Ledger** | 3 | 1 template-support source, 1 document support source, 1 example |
| **06 — Editorial Assessment + Revision Plan** | 5 | 3 template-support sources, 1 document support source, 1 example |
| **07 — Series Bible** | 0 | No mapped source items; authored from first principles in the definition layer |
| **08 — Workflow Mode Bundles** | 1 | Internal-only Library Asset support/configuration source |
| **09 — Framework Overlays** | 169 | 8 Definition inputs, 86 Library Assets, 75 archive / duplicate / stale / non-adopted items |
| **10 — Publishing / Submission** | 0 | No mapped source items; authored from first principles in the definition layer |
| **Pack-unassigned process-era archive items** | 15 | Process documentation and superseded reports retained only for archive / traceability handling |
| **Total** | **200** | |

---

## Destination-Layer Taxonomy Used in This Repair Pass

| Term | Meaning |
|------|--------|
| **Definition** | Source supports a definition file directly |
| **Template support** | Source supports a template directly and remains upstream of writer-completed Documents |
| **Document support source** | Source remains a support input for a writer-completed Document family rather than becoming a reusable Library Asset |
| **Library Asset** | Reusable internal support / overlay / preset content |
| **Example** | Worked specimen or example seed used to illustrate population of a template/document family |
| **Archive / duplicate / stale / non-adopted** | Superseded, duplicate, stale, or deliberately non-adopted source material |

This layer therefore separates **destination layer** from **promotion action**:

- `Use as support source` is an action, not a destination layer by itself.
- `Use as example seed` lands in **Example**.
- `Promote after rewrite` can land in **Document support source** or **Library Asset**, depending on the final destination.
- `Keep internal only` can still land in **Library Asset** or in **Archive / duplicate / stale / non-adopted**, depending on whether the item remains a governed support asset or only traceability material.

---

## Waves, Phases, Rules, and Deliverables

### Waves explicitly covered

- **Wave 1** — `docs/schemas/` + `docs/schema-skeletons/`
- **Wave 2** — `libraries/`
- **Wave 3** — `done/production_extraction_layer_v2/`

### Five phases explicitly represented

1. **Master source inventory** — all 200 items inventoried in the master matrix
2. **Destination-layer classification** — every item classified into one of the six destination-layer outcomes above
3. **Pack mapping** — every pack-assigned item mapped to one of the 10 packs
4. **Specific target mapping** — every adopted/support item mapped to a specific definition, template, document family, or support target
5. **Promotion action** — every item assigned a practical downstream action and a Now / Next / Later bucket

### Four rules preserved

1. **Writer-facing templates stay clean**
2. **Packs 8 and 9 remain support layers**
3. **Definitions are not re-authored during mapping**
4. **Duplicate content gets collapsed**

### Four deliverables complete

| # | File | Description |
|---|------|------------|
| 1 | [`00_MASTER_SOURCE_MAPPING_MATRIX.md`](00_MASTER_SOURCE_MAPPING_MATRIX.md) | Master matrix with one row per source item, explicit destination layer, action, and priority |
| 2 | [`01_PACK_BY_PACK_ADOPTION_SUMMARY.md`](01_PACK_BY_PACK_ADOPTION_SUMMARY.md) | Pack-by-pack summary of what was adopted, deferred, rejected, retained as support-only, or still held for verification |
| 3 | [`02_PROMOTION_QUEUE.md`](02_PROMOTION_QUEUE.md) | Priority queue aligned to Now / Next / Later and to the corrected destination-layer taxonomy |
| 4 | [`03_DEAD_DUPLICATE_ARCHIVE_LIST.md`](03_DEAD_DUPLICATE_ARCHIVE_LIST.md) | Dedicated duplicate / stale / archive / non-adopted control list with primary-versus-secondary resolution |

---

## Repo-Truth Notes

- **Packs 7 and 10** legitimately have **zero** mapped source items from the audited reservoirs; both remain authored from first principles in the definition layer.
- **Pack 8** legitimately has **one** mapped source item and remains support/configuration by default.
- **Pack 9** legitimately carries the largest load because it absorbs the legacy overlay libraries plus duplicate-format extracts from Wave 3.
- The pack totals sum to **185** because **15 inventoried items are intentionally pack-unassigned process-era archive material**, not because of a counting error.
- Duplicate treatment is fully resolved: every duplicate group names a primary source and a secondary/archive treatment.
