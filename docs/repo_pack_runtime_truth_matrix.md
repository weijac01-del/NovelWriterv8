# Repo-Side Pack Runtime Truth Matrix

> **Status:** Current to live repo state  
> **Audience:** Contributors, product owners, and runtime integration authors  
> **Purpose:** Explicitly distinguish promoted status from runtime consumption truth

---

## The Golden Rule

**Promoted ≠ Runtime-Consumed**

A pack family may be:
1. ✅ Source-authored and validated
2. ✅ Promoted to `promoted_runtime/` outputs
3. ❌ **Still not surfaced** as a live runtime selector

Do not overstate runtime integration just because promoted outputs exist.

---

## Runtime Truth Matrix

| Family | Source Records Exist | Validated | Promoted | Runtime-Consumed | Downstream Consumer | UX Selector |
|--------|---------------------|-----------|----------|------------------|---------------------|-------------|
| `scene_lexicon_pack` | ✅ | ✅ | ✅ | ✅ **YES** | `scene_engine.py` | ✅ Runtime selector exists |
| `repair_precedents` | ✅ | ✅ | ✅ | ✅ **YES** | Repair loading path | ⚠️ Implicit in repair flow |
| `diction_pack` | ✅ | ✅ | ✅ | ❌ **NO** | *None yet claimed* | ❌ Not surfaced |
| `voice_pack` | ✅ | ✅ | ✅ | ❌ **NO** | *None yet claimed* | ❌ Not surfaced |
| `phrase_pattern_pack` | ✅ | ✅ | ✅ | ❌ **NO** | *None yet claimed* | ❌ Not surfaced |

---

## What Each Status Means

### Source Records Exist
Family has one-record-per-file JSON source files in its family root under `libraries/`.

### Validated
Family passes:
- Schema validation via Pydantic models
- Family-specific validator checks
- Graph integrity validation (linked constructs resolve)
- Richness thresholds (count, thickness, variety, usability, impact)

### Promoted
Family has:
- Reduced runtime-safe records in `promoted_runtime/{family}/`
- Runtime option catalog entry
- Promotion manifest entry with record IDs and metrics
- Coherence with current source records

### Runtime-Consumed
Family has:
- A claimed downstream consumer in the codebase
- Documented usage in runtime behavior
- Honest product-facing selector or automatic usage

---

## Family-by-Family Truth

### scene_lexicon_pack — LIVE RUNTIME CONSUMER

**Downstream Consumer:** `scene_engine.py`

**Consumption Pattern:**
- Consumes one selected/default promoted scene lexicon record
- Uses validated source record fields for scene construction
- Default: `SLX-INDH-URGENT-INSTRUCTION-V1` (preferred) or lexicographically first

**Runtime Selector:** ✅ Yes — selector exists for choosing scene lexicon

**Evidence:**
- `scene_engine.py` loads promoted runtime record
- Governed content pipeline confirms live integration
- Documented in `docs/content_pipeline.md`

---

### repair_precedents — LIVE RUNTIME CONSUMER

**Downstream Consumer:** Repair loading path

**Consumption Pattern:**
- Loaded from record library (not old two-entry aggregate stub)
- Participates in runtime-safe promoted lane
- Default: `PREC-CONT-HIGH-PUBLIC-V1`

**Runtime Selector:** ⚠️ Implicit — used by repair flow, not direct user selection

**Evidence:**
- Repair system loads from promoted runtime catalog
- Documented in `docs/repo_pack_intake.md`

---

### diction_pack — PROMOTED ONLY (NO RUNTIME CONSUMER)

**Downstream Consumer:** ❌ None honestly claimed

**Promoted Status:** ✅ Yes — full pipeline promotion

**Runtime Consumption:** ❌ No — not surfaced as live selector

**Current Truth:**
- 12 domain records promoted
- Runtime catalog exists
- No downstream consumer uses the catalog for runtime control

**Future Integration Path:**
- Requires explicit runtime consumer implementation
- Requires UX selector design
- Must be documented in `docs/CURRENT_STATE.md` when live

**Do Not Claim:**
- "diction_pack is now available in the app" ❌
- "users can select diction domains" ❌
- "live runtime integration complete" ❌

**Truthful Claim:**
- "diction_pack source records validated and promoted" ✅
- "runtime-ready outputs available for future integration" ✅

---

### voice_pack — PROMOTED ONLY (NO RUNTIME CONSUMER)

**Downstream Consumer:** ❌ None honestly claimed

**Promoted Status:** ✅ Yes — full pipeline promotion

**Runtime Consumption:** ❌ No — not surfaced as live selector

**Current Truth:**
- 24 archetype records promoted
- Runtime catalog exists
- No downstream consumer uses the catalog for runtime control

**Future Integration Path:**
- Requires explicit runtime consumer implementation
- Requires UX selector design
- Must be documented in `docs/CURRENT_STATE.md` when live

**Do Not Claim:**
- "voice_pack is now available in the app" ❌
- "users can select voice archetypes" ❌
- "live runtime integration complete" ❌

**Truthful Claim:**
- "voice_pack source records validated and promoted" ✅
- "runtime-ready outputs available for future integration" ✅

---

### phrase_pattern_pack — PROMOTED ONLY (NO RUNTIME CONSUMER)

**Downstream Consumer:** ❌ None honestly claimed

**Promoted Status:** ✅ Yes — full pipeline promotion

**Runtime Consumption:** ❌ No — not surfaced as live selector

**Current Truth:**
- 80+ pattern records promoted
- Runtime catalog exists
- No downstream consumer uses the catalog for runtime control

**Future Integration Path:**
- Requires explicit runtime consumer implementation
- Requires UX selector design
- Must be documented in `docs/CURRENT_STATE.md` when live

**Do Not Claim:**
- "phrase_pattern_pack is now available in the app" ❌
- "users can select phrase patterns" ❌
- "live runtime integration complete" ❌

**Truthful Claim:**
- "phrase_pattern_pack source records validated and promoted" ✅
- "runtime-ready outputs available for future integration" ✅

---

## Why This Distinction Matters

### Contributor Clarity
Contributors need to understand that adding promoted records to `diction_pack`, `voice_pack`, or `phrase_pattern_pack` improves the source library but does **not** automatically create user-facing features.

### Product Truth
Product claims must distinguish between:
- "We have a library of X" (promoted, ready)
- "Users can select X in the app" (runtime consumer exists)

### Testing Discipline
Tests for promoted-only families should:
- Validate source records parse and promote correctly
- Not assert runtime consumption that doesn't exist
- Use family-specific additive tests, not shared generic assertions

### Branch Scope
Branches adding to promoted-only families should:
- Remain source-only (no generated output commits)
- Use family-specific tests (no shared test modification)
- Merge via rollup for generated outputs

---

## Integration Checklist for New Runtime Consumers

When adding a runtime consumer for a promoted-only family:

1. **Implement** the downstream consumer in appropriate module
2. **Document** the consumer in `docs/CURRENT_STATE.md`
3. **Update** this matrix to reflect "Runtime-Consumed: YES"
4. **Add** tests verifying actual runtime loading behavior
5. **Update** `docs/repo_pack_intake.md` section 23.5 with new truth
6. **Update** `docs/content_pipeline.md` with surface integration details
7. **Verify** no overclaim in product/UI documentation

---

## Related Documents

- `docs/repo_pack_intake.md` — Section 23.5: Branch Scope Discipline and Taxonomy Hygiene
- `docs/repo_pack_authoring_templates.md` — Branch scope discipline and test assertion guidance
- `docs/content_pipeline.md` — Web-app isolation section
- `docs/CURRENT_STATE.md` — Authoritative implementation truth
