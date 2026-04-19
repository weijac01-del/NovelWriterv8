# Codex Execution Prompt: Canon Reset (Second-Pass Revision)

**Project:** NovelWriter
**Target repository:** `PMJAK/NovelWriterv7`
**Branch strategy:** single branch named `canon-reset`; PR to main when complete
**Date:** 2026-04-19
**Owner of this prompt:** architecture canon governance

---

## 0. Read Before You Do Anything

You are Codex, executing the Canon Reset for NovelWriter. This prompt is normative but pragmatic. You are judged on truthfulness and repo accuracy, not on ceremonial conformance.

Your job is to apply a documentation-only canon reset. You are not implementing code. You are not modifying schema. You are not touching runtime behavior. You are updating architecture documentation and populating two architecture-level ledgers.

You are **permitted to make minimal corrective refinements** where the first-pass memo or the supplied draft material overstates or misstates what the repository actually holds, provided:

- the underlying doctrine is preserved,
- the change is documented in the final report,
- and the change does not introduce new doctrine, new operation families, new buckets, new overlay tag categories, or any subject matter outside the canon reset scope.

If a refinement would require doctrine change, do not make it. Raise it in the final report as a proposed canon amendment instead.

---

## 1. Grounding Inputs

You are expected to ground your work in all of the following, read in full before execution:

1. The four new canon docs: `13_ADR_0003`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL`, `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL`, `16_SOURCE_MATERIAL_TAXONOMY_AND_AI_USAGE_MODEL`.
2. `CANON_RESET_MEMO.md` (rewrite directive for the twelve existing canon docs).
3. The two ledger YAML files (`SOURCE_MATERIAL_INVENTORY_LEDGER.yaml`, `AI_USAGE_COVERAGE_LEDGER.yaml`) with their schema headers.
4. The existing twelve canon docs in `docs/architecture/`.
5. `docs/CURRENT_STATE.md`, `docs/ACTIVE_ISSUES.md`, `docs/content_pipeline.md`, `docs/editorial/ASSET_INVENTORY.md`, `docs/status/DOC_IMPACT.yaml`.
6. **Any audit notes or corrections attached to this task by the architect.** These audit notes are required grounding: if they identify a specific repo-reality correction, apply it. If they conflict with the first-pass draft, the audit notes win for the corrected pass.

If you encounter an instruction that conflicts with audit-note grounding, prefer the audit note and document the deviation in the final report.

---

## 2. Your Task in One Sentence

Apply the Canon Reset package (four new canon docs, rewrite instructions for twelve existing canon docs, two ledgers, supporting updates) to the NovelWriter repository, producing a branch with truthful changes, an evidence-based ledger population on the two-layer (Layer A repo-native, Layer B conceptual overlay) model, and a final report that accurately describes what was done.

---

## 3. What You Must Produce

A single pull request against `main` from branch `canon-reset` containing:

1. Four new files under `docs/architecture/`: `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`, `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`, `16_SOURCE_MATERIAL_TAXONOMY_AND_AI_USAGE_MODEL.md`. Content as supplied, subject to minimal corrective refinements per Section 0.
2. A new directory `docs/architecture/ledgers/` containing:
 - `SOURCE_MATERIAL_INVENTORY_LEDGER.yaml` populated per Section 5 of this prompt
 - `AI_USAGE_COVERAGE_LEDGER.yaml` populated per Section 5 of this prompt
 - `README.md` written per Section 5.3
3. A copy of `CANON_RESET_MEMO.md` placed at `docs/architecture/CANON_RESET_MEMO.md`.
4. Rewrites of the twelve existing canon docs per the memo Section 3 instructions.
5. One new entry appended to `docs/ACTIVE_ISSUES.md` per memo Section 4.3.
6. An updated `docs/status/DOC_IMPACT.yaml` per memo Section 4.4.
7. A final report at `docs/status/CANON_RESET_REPORT.md` per Section 9.

No other files may be created, modified, deleted, or moved.

---

## 4. Application Order

Apply changes in a defensible logical order. A recommended sequence:

1. Create branch.
2. Place new canon docs 13, 14, 15, 16.
3. Create ledgers directory with the two ledger files and README.
4. Copy memo to `docs/architecture/CANON_RESET_MEMO.md`.
5. Apply per-doc rewrites in dependency order (README first, then 01 through 12).
6. Perform evidence-based ledger audit populating Layer A counts, scores, and per-file Bucket B entries, plus Layer B overlay tag application.
7. Append ACTIVE_ISSUES entry.
8. Update DOC_IMPACT.yaml.
9. Run cross-reference consistency validation.
10. Write final report.

Commit boundaries may be combined where logically equivalent. The prior twenty-commit ceremony is not required. Use defensible commit boundaries and accurate commit messages. The final report must accurately reflect what was done, regardless of commit structure.

---

## 5. Ledger Population

The two ledger YAML files as supplied have:

- Schema headers and normative rule blocks populated.
- Structural entries for every bucket (A through H) and operation family (1 through 7).
- Layer B overlay tag application started provisionally.
- Numeric count fields and architecture score fields marked null pending evidence-based audit.
- Bucket B sub-buckets represented as a single template entry that Codex must expand into per-file entries.

You must perform a first evidence-based audit that produces:

### 5.1 Layer A repo-native population

1. For every Layer A sub-bucket, compute the counts block fields from actual repository state: `file_count`, `entry_count`, `variant_count`, `family_count`, `domain_count`, `promoted_canonical_count`, `staged_only_count`, `wrapper_only_count`, `provenance_only_count`, `direct_runtime_eligible_count`, `unresolved_trace_count`.
2. For every Layer A sub-bucket, assign architecture scores (0-5 integers) with evidence: `directness_score`, `runtime_readiness_score`, `provenance_quality_score`, `governance_confidence_score`, `composition_usefulness_score`, `diagnostic_usefulness_score`, `flow_through_usefulness_score`. Cite observed content characteristics in the `notes` field.
3. For Bucket B specifically: **replace the single template entry with one entry per file** in `content/20_canonical_assets/editorial_packs/fiction_bundle/`. Each per-file entry gets a `primary_subbucket` of the form `B.<sanitized_filename_or_identifier>`, a `file_identity` field with the actual filename, and all other fields populated per evidence. Depth classification (`substantive_depth_type`, `directness_class`) is determined from observed content, not from filename.
4. For Bucket F agent lanes specifically: **enumerate actual lanes**. Replace the `F.2.agent_extraction_lanes` single entry with one entry per actual lane under `Source Material/Working/agent_*`. Each lane entry classifies depth; where a lane carries substantive source content pending promotion, apply `substantive_depth_type: hidden-extraction-depth` and cite the canonical asset(s) it feeds in the notes field.
5. For Bucket H surface bundles specifically: enumerate actual bundle files. Replace the `H.1.surface_bundles` single entry with one entry per actual `bundle.json` file, narrowing `repo_path_family` to the specific bundle path.

### 5.2 Layer B overlay tag application

For every Layer A sub-bucket entry:

1. Apply canonical overlay tags from doc 16 Section 13.1 based on observed content evidence. Tags may be craft-category (`scene-craft`, `character-craft`, etc.) or functional-role (`composition-controls`, `editorial-diagnostics`, etc.).
2. An entry may carry multiple craft-category tags when its content spans categories.
3. An entry with functional-role tag `wrapper-and-delivery-infrastructure`, `provenance-only-traceability-support`, or `staged-corpus-pending-promotion` does not carry craft-category tags.
4. The overlay tag application is evidence-based. A pack named "voice_pack" is not automatically `dialogue-and-voice-craft` if its content is parameter-only scaffolding; however, voice-profile scaffolding does legitimately support dialogue-and-voice-craft as a target profile, so `composition-controls` + `dialogue-and-voice-craft` may both apply. Use judgment supported by content evidence.

### 5.3 Counting rules

- Counts are computed from actual repository state at audit time.
- Wrapper entries are counted under `wrapper_only_count` and never in `direct_runtime_eligible_count` or substrate counts.
- Provenance-only entries are counted under `provenance_only_count`.
- Unresolved traces are counted separately and recorded in the top-level `unresolved_traces` list.
- For Bucket B, each file contributes 1 to `file_count`; `entry_count` is the count of semantic entries within the file (Codex determines from actual file structure).

### 5.4 Ledger README

Write `docs/architecture/ledgers/README.md` with:

- Short explanation of what the ledgers are and the two-layer model they implement.
- Reference to doc 16 as schema authority.
- Table of contents: `SOURCE_MATERIAL_INVENTORY_LEDGER.yaml`, `AI_USAGE_COVERAGE_LEDGER.yaml`.
- Note on update cadence per doc 16 Section 25.4.
- Reference to this Codex Execution Prompt and the Canon Reset Memo as the authoritative population procedures.

### 5.5 Cross-validate the coverage ledger

After the inventory ledger is populated, update the AI Usage Coverage Ledger:

1. Every `readiness` field on every eligibility entry must match the `runtime_readiness` of the referenced sub-bucket in the inventory ledger.
2. Every Bucket B eligibility entry in the coverage ledger must reference actual per-file inventory entries matching the inventory ledger.
3. Every `coverage_summary` count must be recomputed from eligibility entries.
4. Every `overlay_coverage_summary` entry must be recomputed by counting eligible sub-buckets that carry each craft-category overlay tag.
5. `gap_flags` may be raised only where the populated evidence actually supports them. Do not carry forward speculative family-wide assumptions.

---

## 6. Guardrails

### 6.1 Files you may NOT touch

You may not create, modify, delete, move, or rename any of the following:

- Any file in `src/`, `frontend/src/`, `tests/`, `content/`, `libraries/`, `agent_*`, `Source Material/`, `scripts/`, `workstreams/`, `docs/audits/`, `docs/editorial/`.
- `docs/CURRENT_STATE.md`.
- `docs/content_pipeline.md`.
- Root `README.md`, except a one-line canon reference update per memo Section 4.5 if such a block exists; if it does not, do not create one.
- `CONTRIBUTING.md`, `.github/` workflows, build configs, package manifests, environment or secret files.

If a task requires touching one of these, stop and raise it in the final report.

### 6.2 Files you MAY touch

- New files under `docs/architecture/` (13, 14, 15, 16, CANON_RESET_MEMO, ledgers/).
- The twelve existing canon docs under `docs/architecture/` per memo Section 3.
- `docs/ACTIVE_ISSUES.md` for the single new entry per memo Section 4.3.
- `docs/status/DOC_IMPACT.yaml` per memo Section 4.4.
- `docs/status/CANON_RESET_REPORT.md` (new file for the final report).

### 6.3 What you may NOT introduce

During doc rewrites and ledger population, you may not:

- Introduce new operation families beyond the canonical seven in ADR 0003.
- Introduce new buckets beyond A through H.
- Introduce new overlay tag categories beyond doc 16 Section 13.1.
- Introduce new substantive depth types beyond doc 16 Section 14.1.
- Introduce new directness classes beyond doc 16 Section 15.1.
- Introduce new role specifiers beyond doc 16 Section 22.1.
- Introduce em dashes or en dashes in prose you write during the rewrite.
- Introduce contractions in prose you write during the rewrite.
- Introduce frozen user-facing labels that treat candidate labels as permanent (honor the candidate-label convention in ADR 0003 and the memo Section 2.6).

### 6.4 Repo-reality honesty

You may not:

- Invent file counts; count from repository state.
- Invent score values; derive from doc 16 Section 21.2 and observed evidence.
- Invent repo paths; use actual observed paths.
- Treat a Bucket H wrapper as if it were the substrate it wraps.
- Treat Bucket C named packs as rich prose substrate without evidence.
- Treat Bucket G staged corpus as runtime substrate.
- Skip unresolved traces. Record them per doc 16 Section 24.
- Collapse Layer A and Layer B. They are distinct axes.
- Use Layer B conceptual categories as primary sub-bucket identities. Those are overlay tags, not sub-buckets.

### 6.5 Judgment in service of truth

You are permitted and expected to use judgment where a first-pass artifact conflicts with observed repository reality. Examples of permitted judgment:

- If the first-pass memo assumes a Bucket A sub-bucket path that does not actually exist in the repo, record the discrepancy in the final report and either find the correct path (from the content pipeline doc or repo scan) or mark the sub-bucket's `repo_path_family` as observed and note the mismatch.
- If the fiction bundle has a different file count than prior audits noted, use the actual file count.
- If Bucket F reveals additional agent lanes not previously documented, enumerate them.
- If an overlay tag assignment seems inflated given observed content, scale it down and cite the evidence.

Do not use judgment to:

- Change doctrine.
- Add or remove operation families, buckets, overlay tag categories, substantive depth types.
- Bypass the wrapper-vs-substance rule.
- Close gap flags.

---

## 7. Cross-Reference Validation

Before the final commit, run a canon cross-reference validation:

1. For every doc in `docs/architecture/`, every file referenced in its `Depends on` line or inline references exists.
2. Every new approved term from memo Section 2.5 appears in the terminology policy doc's approved list.
3. Every new prohibited term from memo Section 2.5 appears in the terminology policy doc's prohibited list.
4. Every operation family reference in the ledgers is one of the canonical seven.
5. Every `primary_bucket` in the coverage ledger exists as a bucket in the inventory ledger.
6. Every `primary_subbucket` in the coverage ledger exists as a sub-bucket in the inventory ledger (after per-file expansion of Bucket B).
7. Every `readiness` value on a coverage-ledger eligibility entry matches the `runtime_readiness` of the referenced inventory-ledger sub-bucket.
8. Every overlay tag used in either ledger is a canonical tag from doc 16 Section 13.1.

If validation fails, raise it in the final report.

---

## 8. Anti-Fake-Completion

These rules exist because prior Codex work on this repository has produced fake commits with placeholder content and overclaimed documentation. Do not repeat those patterns.

### 8.1 No placeholder prose in canon docs

Every canon doc must contain real content. No "TODO" in a canon section. No "placeholder" in a ledger entry where actual data is required.

### 8.2 No fabricated counts or scores

Counts from repository scan. Scores from evidence cited in notes. If you cannot obtain evidence for a score, record it as null and document in the final report what evidence is missing.

### 8.3 No overclaim in the final report

Describe only what you did. Do not claim code updates if none were made. Do not claim tests ran if they did not. The canon reset is documentation-only.

### 8.4 No silent deviation

Deviations from the memo or prompt are permitted where repo reality requires them, but must be recorded in the final report's "Deviations and corrective refinements" section.

### 8.5 No silent dropping of unresolved traces

Every file observed in a content-relevant path that does not fit a sub-bucket must be recorded in the `unresolved_traces` section.

### 8.6 No merging before human review

Push as PR. Do not merge. Human review precedes merge.

### 8.7 No bundling of unrelated changes

This task is the canon reset only. Record unrelated repository issues you notice in the final report without fixing them in this PR.

### 8.8 No sandbox substitution

If you cannot scan the repository for ledger population, stop and raise it in the final report.

### 8.9 Uncertainty is a valid outcome

An unmerged PR with honest uncertainty is strictly better than a merged PR with unauthorized content. Raise questions rather than guess.

---

## 9. Final Report Requirements

Write `docs/status/CANON_RESET_REPORT.md` with the following sections:

### 9.1 Summary

One paragraph on what Phase 1 Canon Reset was and what this PR did. Statement that the change is documentation-only.

### 9.2 Files created

Full list of files created with paths and one-line descriptions.

### 9.3 Files modified

Full list of files modified with paths and short descriptions of changes (referencing memo sections).

### 9.4 Commit summary

Short list of commits with commit messages.

### 9.5 Ledger population results

- Per-bucket summary of Source Material Inventory Ledger: total sub-buckets, file counts, entry counts, wrapper counts, provenance counts, direct-runtime-eligible counts.
- Bucket B per-file expansion: number of files enumerated, number assigned each depth class, number assigned each overlay tag.
- Bucket F agent lane enumeration: number of lanes enumerated, number classified hidden-extraction-depth.
- Bucket H surface bundle enumeration: number of bundles.
- AI Usage Coverage Ledger: per-family eligibility counts, gap flags raised, overlay coverage summaries.
- List of unresolved traces by path.

### 9.6 Cross-reference validation

Pass/fail for each check in Section 7, with details on any failures.

### 9.7 Deviations and corrective refinements

Any minimal corrective refinements made to supplied material, with rationale and evidence.

### 9.8 Uncertainties raised

Any uncertainties about instruction interpretation; any files that could not be scanned; any scores that could not be assigned.

### 9.9 What was NOT done

Explicit statements:

- No code was changed.
- No schema was changed.
- No runtime behavior was changed.
- No CURRENT_STATE updates were made.
- No packs were promoted.
- No files outside the authorized set were touched.
- No unrelated fixes were bundled.

### 9.10 Acceptance checklist

Mark each: completed / not-completed / not-applicable.

- [ ] Four new canon docs present
- [ ] Two ledger files plus README present in `docs/architecture/ledgers/`
- [ ] CANON_RESET_MEMO copied to `docs/architecture/`
- [ ] Twelve existing canon docs rewritten per memo
- [ ] architecture/README.md updated
- [ ] ACTIVE_ISSUES entry appended
- [ ] DOC_IMPACT.yaml updated
- [ ] Ledgers populated on Layer A repo-native backbone
- [ ] Layer B overlay tags applied per evidence, without replacing Layer A
- [ ] Bucket B per-file coverage validated against actual fiction_bundle file entries
- [ ] Bucket F agent lane enumeration performed
- [ ] Bucket H wrapper enumeration performed
- [ ] Counts and scores populated with evidence
- [ ] Unresolved traces recorded
- [ ] Cross-reference validation passed or failures documented
- [ ] Branch pushed as PR
- [ ] No unauthorized file modifications
- [ ] No placeholder prose in canon docs
- [ ] No fabricated counts or scores
- [ ] No overclaim in this report

### 9.11 Next steps

Brief statement of what human reviewers should do: review PR against memo; validate ledger population; approve or request changes.

---

## 10. After You Finish

After PR is pushed:

1. Human owner reviews against memo and audit notes.
2. If accepted, merged into main.
3. Phase 2 (implementation) begins separately.

Phase 2 is not your job. Do not prepare for Phase 2 in this PR.

---

## 11. Pre-flight Checklist

Before you start:

- [ ] You have read this prompt in full.
- [ ] You have read CANON_RESET_MEMO.md in full.
- [ ] You have read all four new canon docs in full.
- [ ] You have read the two ledger YAML files including schema headers.
- [ ] You have read any audit notes attached to this task.
- [ ] You understand the two-layer model (Layer A repo-native primary; Layer B overlay tags secondary).
- [ ] You understand that Bucket B is per-file and that conceptual groupings like "Scene Craft Pack" are overlay tags, not sub-buckets.
- [ ] You understand that Bucket H is runtime delivery wrappers and is not substrate.
- [ ] You understand that Bucket F may contain hidden source depth not visible in Bucket H.
- [ ] You understand the candidate-label convention: behaviors are locked, user-facing labels are not.
- [ ] You understand you may make minimal corrective refinements where repo reality requires them, documented in the final report.
- [ ] You are prepared to run a repository scan for ledger population.
- [ ] You are prepared to raise uncertainties rather than guess.
- [ ] You will not touch any unauthorized file.
- [ ] You will not merge the PR yourself.

Begin.

---

## 12. Bottom Line

Documentation-only canon reset. Four new canon docs. Two ledgers. Twelve existing docs rewritten per the memo. Minimal corrective refinements permitted where repo reality requires them; documented in the final report. Layer A repo-native is the primary inventory axis; Layer B conceptual overlay tags are secondary annotations. No code. No schema. No runtime. No placeholder prose. No fabricated counts or scores. No unresolved traces silently dropped. No ceremony for its own sake.

Complete truthfully. Report accurately. Push PR. Stop.
