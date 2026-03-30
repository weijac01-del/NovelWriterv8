# Shared Field Governance

This file collects governance-related notes and rules that apply across all packs. These shared guidelines prevent duplication and ensure consistency throughout the NovelWriter field-definition package.


### Metadata envelope (all documents)

Every first-class document in any pack should carry the standard `BaseMetadata` envelope that already exists in `models.py`: `id`, `type`, `status`, `version`, `created`, `updated`, `depends_on`, `tags`, `provenance`, `summary`.

### Governance state (governed documents)

Documents that participate in governance should carry `GovernanceStateSnapshot` fields: `lifecycle_state`, `review_state`, `governing_state`, `freshness_state`, `readiness_state`, `reconcile_state`, `export_state`. This already exists in the repo for `NovelSpec` and `ChapterPacket`.

### Dependencies (linked documents)

Documents with upstream/downstream relationships should carry `DocumentDependency` edges: `document_id`, `document_type`, `relation`, `impact_level`, `freshness_state`, `reconcile_state`. This already exists in the repo.

### Mode metadata

Documents affected by workflow mode should carry `ModeMetadata`: `workflow_mode`, `default_mode`, `stronger_lock_posture`, `mode_note`. This already exists.

### Runtime controls

Documents that reference editorial-intelligence packs should carry `RuntimeControls`: `genre_bundle_id`, `style_preset_id`, `selected_packs`, `control_notes`. This already exists.

---

## Shared Exclusion Rules (All Packs)

1. No software-jargon fields in writer-facing documents: no "sprint," "ticket," "story point," "velocity," "backlog," "user story," "acceptance criteria."
2. No fields that cannot be populated during normal writing work.
3. No nested document hierarchies deeper than two levels.
4. No "miscellaneous" or "other notes" fields that become unstructured dumping grounds.
5. No mandatory numeric scorecards unless the evaluator system provides them.
6. No duplicate storage of the same fact across character doc, world doc, continuity ledger, and series bible without one clear authority.
7. No fields that reward completionism over narrative usefulness (the RPG-sheet anti-pattern).
8. No lore-dump fields that encourage background accumulation without downstream story utility.
9. No required fields at the advanced tier. Advanced fields are always optional.
10. No framework-specific fields polluting the universal base template. They belong in overlay layers.

---
