# Source Library Mapping Layer

> **Purpose:** Complete, authoritative, pack-aware, target-aware source library mapping for all legacy and support materials in the NovelWriter repository.
>
> **Date:** 2026-03-30

---

## What This Layer Does

This mapping layer answers the following questions with precision:

- What old repo material feeds each Definition?
- What old repo material feeds each Template?
- What old repo material should remain a Library Asset?
- What source items are example candidates rather than template content?
- What is stale, duplicated, archival, or non-adopted?
- What source items belong to Packs 8 and 9 only?
- What should be promoted now, next, or later?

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

## Deliverables

| # | File | Description |
|---|------|------------|
| 1 | [`00_MASTER_SOURCE_MAPPING_MATRIX.md`](00_MASTER_SOURCE_MAPPING_MATRIX.md) | Master matrix with one row per source item — pack, target, layer, action, priority |
| 2 | [`01_PACK_BY_PACK_ADOPTION_SUMMARY.md`](01_PACK_BY_PACK_ADOPTION_SUMMARY.md) | Pack-by-pack summary of what was adopted, deferred, rejected, or kept as support |
| 3 | [`02_PROMOTION_QUEUE.md`](02_PROMOTION_QUEUE.md) | Priority queue (Now / Next / Later) for all mapped actions |
| 4 | [`03_DEAD_DUPLICATE_ARCHIVE_LIST.md`](03_DEAD_DUPLICATE_ARCHIVE_LIST.md) | Dedicated list of duplicates, stale, archive candidates with rationale |

---

## Coverage Summary

| Metric | Count |
|--------|-------|
| Total inventoried items | 200 |
| Mapped to Definition (support source) | 18 |
| Mapped to Library Asset | 91 |
| Mapped to Example | 1 |
| Archive / duplicate / stale / non-adopted | 90 |
| Priority: Now | 78 |
| Priority: Next | 24 |
| Priority: Later | 98 |

---

## Terminology

This mapping layer uses the canonical terminology stack:

| Term | Meaning |
|------|--------|
| **Definition** | Authoritative abstract structure |
| **Template** | Fillable starter form derived from a Definition |
| **Document** | Populated durable thing |
| **Library Asset** | Reusable internal support / overlay / preset content |
| **Example** | Populated specimen illustrating a Template |

---

## Rules Followed

1. **Writer-facing templates stay clean** — No machine language leaked into writer-facing classifications.
2. **Packs 8 and 9 remain support layers** — All Pack 8/9 items classified as Library Assets, not writer-facing Documents.
3. **Definitions not re-authored** — No architecture or definition changes made; conflicts marked for revision or archive.
4. **Duplicate content collapsed** — All multi-parent ambiguity resolved with primary/secondary/archive designations.

---

## Waves Completed

- **Wave 1** — `docs/schemas/` + `docs/schema-skeletons/` — 19 items mapped
- **Wave 2** — `libraries/` — 75 items mapped
- **Wave 3** — `done/production_extraction_layer_v2/` — 106 items mapped
