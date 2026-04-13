"""Automated multi-pass revision pipeline for NovelWriter.

Implements the M6 revision pipeline defined in workflows/revision_pipeline.md:
three structured passes (developmental → continuity → line editing),
each followed by re-evaluation, until QA passes or max iterations are reached.

Usage::

    from novelwriter.revision_engine import RevisionPipeline

    pipeline = RevisionPipeline(max_cycles=3)
    result = pipeline.run(spec, draft, ledger, qa)

Every revision cycle:
  1. Identifies failing QA checks
  2. Runs applicable revision passes (developmental, continuity, line)
  3. Applies targeted fixes to the draft
  4. Re-evaluates QA
  5. Repeats if issues remain (up to max_cycles)
"""

from __future__ import annotations

import secrets
from datetime import UTC, date, datetime
from typing import TYPE_CHECKING, Any

from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
    QaResults,
    RevisionChange,
    RevisionIssue,
    RevisionLog,
    RevisionPassResult,
)

if TYPE_CHECKING:
    from novelwriter.golden_path import (
        ChapterDraft,
        DraftBundle,
        NovelSpec,
        PlanningArtifact,
    )
    from novelwriter.models import ContinuityLedger

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MIN_CHAPTER_LENGTH = 50
"""Minimum character count for a chapter to be considered substantive."""

WORD_COUNT_THRESHOLD_RATIO = 0.3
"""Draft must reach at least this ratio of the target word count."""

TEMPORAL_KEYWORDS = [
    "morning",
    "evening",
    "day",
    "night",
    "week",
    "hour",
    "dawn",
    "dusk",
]
"""Keywords used to detect temporal anchors in chapter text."""

TIME_MARKERS = [
    "That morning",
    "By afternoon",
    "As evening fell",
    "The following day",
    "Later that week",
    "In the days that followed",
    "When dawn broke",
    "By midday",
    "As night descended",
    "The next morning",
    "Two days later",
    "By the end of the week",
]
"""Temporal markers inserted during continuity revision."""


def _child_summary_types(spec: NovelSpec) -> set[str]:
    return {summary.document_type for summary in spec.child_document_summaries}


def _resolve_authoritative_value(
    spec: NovelSpec,
    child_docs: dict[str, Any] | None,
    *,
    doc_type: str,
    inline_value: Any,
    field_name: str,
) -> Any:
    child_types = _child_summary_types(spec)
    child_doc = (child_docs or {}).get(doc_type)
    if doc_type in child_types:
        if child_doc is None:
            raise ValueError(
                f"Missing authoritative child document '{doc_type}' for field '{field_name}'."
            )
        return child_doc
    return inline_value

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _today() -> date:
    return date.today()


def _now_iso() -> str:
    return datetime.now(tz=UTC).isoformat()


def _metadata(
    prefix: str,
    artifact_type: str,
    summary: str,
    *,
    depends_on: list[str] | None = None,
) -> BaseMetadata:
    today = _today()
    return BaseMetadata(
        id=_make_id(prefix),
        type=artifact_type,
        status=ArtifactStatus.active,
        version="v1.0",
        created=today,
        updated=today,
        depends_on=depends_on or [],
        tags=[artifact_type],
        provenance=Provenance(
            source=ProvenanceSource.generated,
            rights=ProvenanceRights.owned,
        ),
        summary=summary,
    )


# ---------------------------------------------------------------------------
# Issue extraction from QA results
# ---------------------------------------------------------------------------

# Map QA check names to revision pass types
_CHECK_TO_PASS: dict[str, str] = {
    "Word count target": "developmental",
    "Chapter count": "developmental",
    "Draft content quality": "developmental",
    "Character continuity": "continuity",
    "Timeline completeness": "continuity",
    "Setup/payoff tracking": "continuity",
    "POV consistency": "line",
}


def extract_issues(qa: QaResults) -> list[RevisionIssue]:
    """Convert failing QA checks into actionable revision issues.

    Each issue includes the evidence (problematic text span) and
    expected fix approach in the description for traceability.
    """
    issues: list[RevisionIssue] = []
    for check in qa.checks:
        if check.status == "fail":
            # Build evidence-linked description with the problematic
            # detail and expected remediation approach.
            evidence_ref = f"[QA check: {check.check}]"
            text_span = check.notes[:200] if check.notes else ""
            fix_approach = check.remediation or "Manual review required"
            enriched_description = f"{evidence_ref} {text_span} " f"| Fix approach: {fix_approach}"
            issues.append(
                RevisionIssue(
                    issue_id=_make_id("ISS"),
                    check=check.check,
                    severity=check.severity,
                    description=enriched_description,
                    remediation=check.remediation,
                )
            )
    return issues


def categorize_issues(
    issues: list[RevisionIssue],
) -> dict[str, list[RevisionIssue]]:
    """Group issues by the revision pass type that should address them."""
    categories: dict[str, list[RevisionIssue]] = {
        "developmental": [],
        "continuity": [],
        "line": [],
    }
    for issue in issues:
        pass_type = _CHECK_TO_PASS.get(issue.check, "developmental")
        categories[pass_type].append(issue)
    return categories


# ---------------------------------------------------------------------------
# Individual revision passes
# ---------------------------------------------------------------------------


class DevelopmentalReviser:
    """Pass 1: Fix structural and content issues (word count, chapter count, content quality)."""

    def revise(
        self,
        spec: NovelSpec,
        draft: DraftBundle,
        planning: PlanningArtifact,
        issues: list[RevisionIssue],
        child_docs: dict[str, Any] | None = None,
    ) -> tuple[DraftBundle, list[RevisionChange]]:
        """Apply developmental fixes and return updated draft + change log."""
        from novelwriter.golden_path import DraftBundle as DB

        changes: list[RevisionChange] = []

        chapters = list(draft.chapters)

        for issue in issues:
            if issue.check == "Draft content quality":
                chapters, new_changes = self._fix_thin_chapters(
                    chapters,
                    spec,
                    planning,
                    issue,
                    child_docs=child_docs,
                )
                changes.extend(new_changes)
            elif issue.check == "Word count target":
                chapters, new_changes = self._fix_word_count(
                    chapters,
                    spec,
                    planning,
                    issue,
                    child_docs=child_docs,
                )
                changes.extend(new_changes)
            elif issue.check == "Chapter count":
                chapters, new_changes = self._fix_chapter_count(
                    chapters,
                    spec,
                    planning,
                    issue,
                    child_docs=child_docs,
                )
                changes.extend(new_changes)

        total_words = sum(ch.word_count for ch in chapters)
        revised_draft = DB(
            spec_id=draft.spec_id,
            chapters=chapters,
            total_word_count=total_words,
        )
        return revised_draft, changes

    def _fix_thin_chapters(
        self,
        chapters: list[ChapterDraft],
        spec: NovelSpec,
        planning: PlanningArtifact,
        issue: RevisionIssue,
        child_docs: dict[str, Any] | None = None,
    ) -> tuple[list[ChapterDraft], list[RevisionChange]]:
        """Expand chapters with insufficient content."""
        from novelwriter.golden_path import ChapterDraft

        min_length = MIN_CHAPTER_LENGTH
        changes: list[RevisionChange] = []
        new_chapters: list[ChapterDraft] = []

        character_document = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="character_document",
            inline_value=spec.characters,
            field_name="characters",
        )
        world_setting = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="world_setting",
            inline_value=spec.setting_plan,
            field_name="setting_plan",
        )
        characters = (
            character_document.characters
            if hasattr(character_document, "characters")
            else character_document
        )
        protagonist = characters[0] if characters else None
        pov_name = protagonist.name if protagonist else "the protagonist"
        setting = world_setting.setting_overview

        for ch in chapters:
            if len(ch.draft_text.strip()) >= min_length:
                new_chapters.append(ch)
                continue

            # Find matching outline for context
            outline = next(
                (o for o in planning.chapter_outlines if o.chapter_id == ch.chapter_id),
                None,
            )
            events_desc = ""
            if outline:
                events_desc = ", ".join(outline.key_events)

            expanded_text = (
                f"{pov_name} moved through {setting} with renewed purpose. "
                f"The events of the day — {events_desc or 'the unfolding situation'} — "
                f"had shifted something fundamental.\n\n"
                f"There was a weight to the silence now, different from before. "
                f"Not oppressive, but expectant, as if the world itself was waiting "
                f"to see what {pov_name} would do next.\n\n"
                f'"Sometimes," {pov_name} murmured, "the only way forward is through." '
                f"The words were borrowed, but the conviction behind them was entirely new.\n\n"
                f"The path ahead was clearer now — not easy, not simple, but visible "
                f"in a way it hadn't been before. {pov_name} took a breath and stepped "
                f"forward into whatever came next."
            )

            new_chapters.append(
                ChapterDraft(
                    chapter_id=ch.chapter_id,
                    chapter_number=ch.chapter_number,
                    title=ch.title,
                    draft_text=expanded_text,
                    word_count=len(expanded_text.split()),
                )
            )
            changes.append(
                RevisionChange(
                    change_id=_make_id("CHG"),
                    issue_id=issue.issue_id,
                    chapter_number=ch.chapter_number,
                    change_type="rewrite",
                    description=(
                        f"Expanded thin chapter {ch.chapter_number} " f"with substantive content."
                    ),
                    original_snippet=ch.draft_text[:100],
                    revised_snippet=expanded_text[:100],
                )
            )

        return new_chapters, changes

    def _fix_word_count(
        self,
        chapters: list[ChapterDraft],
        spec: NovelSpec,
        planning: PlanningArtifact,
        issue: RevisionIssue,
        child_docs: dict[str, Any] | None = None,
    ) -> tuple[list[ChapterDraft], list[RevisionChange]]:
        """Adjust chapter lengths to meet word count targets."""
        from novelwriter.golden_path import ChapterDraft

        chapter_outline = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="chapter_outline_document",
            inline_value=spec.chapter_plan,
            field_name="chapter_plan",
        )
        target = chapter_outline.target_word_count
        current = sum(ch.word_count for ch in chapters)
        changes: list[RevisionChange] = []

        if current >= target * WORD_COUNT_THRESHOLD_RATIO:
            return chapters, changes

        character_document = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="character_document",
            inline_value=spec.characters,
            field_name="characters",
        )
        characters = (
            character_document.characters
            if hasattr(character_document, "characters")
            else character_document
        )
        protagonist = characters[0] if characters else None
        pov_name = protagonist.name if protagonist else "the protagonist"

        new_chapters: list[ChapterDraft] = []
        for ch in chapters:
            extension = (
                f"\n\n{pov_name} paused, considering the implications of what had just "
                f"occurred. The complexity of the situation was becoming clearer with each "
                f"passing moment, and with that clarity came a responsibility that could "
                f"not be ignored.\n\n"
                f"The details mattered — every conversation, every glance, every silence "
                f"held meaning that was only now becoming apparent. {pov_name} began to "
                f"connect the threads, tracing patterns that had been invisible before."
            )
            new_text = ch.draft_text + extension
            new_chapters.append(
                ChapterDraft(
                    chapter_id=ch.chapter_id,
                    chapter_number=ch.chapter_number,
                    title=ch.title,
                    draft_text=new_text,
                    word_count=len(new_text.split()),
                )
            )
            changes.append(
                RevisionChange(
                    change_id=_make_id("CHG"),
                    issue_id=issue.issue_id,
                    chapter_number=ch.chapter_number,
                    change_type="insert",
                    description=f"Extended chapter {ch.chapter_number} to increase word count.",
                    original_snippet="",
                    revised_snippet=extension.strip()[:100],
                )
            )

        return new_chapters, changes

    def _fix_chapter_count(
        self,
        chapters: list[ChapterDraft],
        spec: NovelSpec,
        planning: PlanningArtifact,
        issue: RevisionIssue,
        child_docs: dict[str, Any] | None = None,
    ) -> tuple[list[ChapterDraft], list[RevisionChange]]:
        """Add missing chapters to meet the expected count."""
        from novelwriter.golden_path import ChapterDraft

        chapter_outline = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="chapter_outline_document",
            inline_value=spec.chapter_plan,
            field_name="chapter_plan",
        )
        expected = chapter_outline.chapter_count
        current = len(chapters)
        changes: list[RevisionChange] = []

        if current >= expected:
            return chapters, changes

        character_document = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="character_document",
            inline_value=spec.characters,
            field_name="characters",
        )
        world_setting = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="world_setting",
            inline_value=spec.setting_plan,
            field_name="setting_plan",
        )
        characters = (
            character_document.characters
            if hasattr(character_document, "characters")
            else character_document
        )
        protagonist = characters[0] if characters else None
        pov_name = protagonist.name if protagonist else "the protagonist"
        setting = world_setting.setting_overview

        new_chapters = list(chapters)
        for i in range(current, expected):
            ch_num = i + 1
            text = (
                f"Chapter {ch_num} found {pov_name} at a crossroads in {setting}. "
                f"The events that had led to this moment were both inevitable and "
                f"surprising, the way most important things turn out to be.\n\n"
                f"{pov_name} considered the options carefully. Each path forward "
                f"carried its own risks and promises, and there was no way to choose "
                f"without accepting both.\n\n"
                f"The decision, when it came, was quieter than expected. Not a dramatic "
                f"declaration but a steady turning, like a ship adjusting course by "
                f"degrees rather than dramatic maneuvers.\n\n"
                f"By the time the implications became clear, {pov_name} was already "
                f"committed. There was no going back — only forward, into the "
                f"consequences of a choice that felt both terrifying and right."
            )

            outline = next(
                (o for o in planning.chapter_outlines if o.chapter_number == ch_num),
                None,
            )
            title = outline.title if outline else f"Chapter {ch_num}"
            ch_id = outline.chapter_id if outline else _make_id("CH")

            new_chapters.append(
                ChapterDraft(
                    chapter_id=ch_id,
                    chapter_number=ch_num,
                    title=title,
                    draft_text=text,
                    word_count=len(text.split()),
                )
            )
            changes.append(
                RevisionChange(
                    change_id=_make_id("CHG"),
                    issue_id=issue.issue_id,
                    chapter_number=ch_num,
                    change_type="insert",
                    description=f"Added missing chapter {ch_num}.",
                    original_snippet="",
                    revised_snippet=text[:100],
                )
            )

        return new_chapters, changes


class ContinuityReviser:
    """Pass 2: Fix continuity issues (character tracking, timeline, setup/payoff)."""

    def revise(
        self,
        spec: NovelSpec,
        draft: DraftBundle,
        ledger: ContinuityLedger,
        issues: list[RevisionIssue],
        child_docs: dict[str, Any] | None = None,
    ) -> tuple[DraftBundle, ContinuityLedger, list[RevisionChange]]:
        """Apply continuity fixes and return updated draft + ledger + changes."""
        from novelwriter.golden_path import ContinuityUpdater

        changes: list[RevisionChange] = []

        for issue in issues:
            if issue.check == "Character continuity":
                draft, new_changes = self._fix_character_continuity(
                    spec,
                    draft,
                    issue,
                    child_docs=child_docs,
                )
                changes.extend(new_changes)
            elif issue.check == "Timeline completeness":
                draft, new_changes = self._fix_timeline(spec, draft, issue)
                changes.extend(new_changes)

        # Rebuild ledger from revised draft
        updater = ContinuityUpdater()
        ledger = updater.update(spec, draft, child_docs=child_docs)

        return draft, ledger, changes

    def _fix_character_continuity(
        self,
        spec: NovelSpec,
        draft: DraftBundle,
        issue: RevisionIssue,
        child_docs: dict[str, Any] | None = None,
    ) -> tuple[DraftBundle, list[RevisionChange]]:
        """Ensure all spec characters appear in the draft text."""
        from novelwriter.golden_path import ChapterDraft
        from novelwriter.golden_path import DraftBundle as DB

        # Find characters missing from draft
        character_document = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="character_document",
            inline_value=spec.characters,
            field_name="characters",
        )
        characters = (
            character_document.characters
            if hasattr(character_document, "characters")
            else character_document
        )
        spec_chars = {c.name for c in characters}
        draft_text_all = " ".join(ch.draft_text for ch in draft.chapters)
        mentioned = {name for name in spec_chars if name.lower() in draft_text_all.lower()}
        missing = spec_chars - mentioned

        if not missing:
            return draft, []

        changes: list[RevisionChange] = []
        chapters = list(draft.chapters)
        missing_list = sorted(missing)

        # Distribute missing characters across chapters
        for idx, char_name in enumerate(missing_list):
            # Find the character profile for context
            profile = next((c for c in characters if c.name == char_name), None)
            role = profile.role if profile else "a figure of importance"

            ch_idx = idx % len(chapters)
            ch = chapters[ch_idx]

            insertion = (
                f"\n\n{char_name}, {role}, appeared with a presence that shifted "
                f"the dynamics of the scene. There was an unspoken understanding "
                f"between them — the kind that comes from shared history, or perhaps "
                f"from shared stakes."
            )

            new_text = ch.draft_text + insertion
            chapters[ch_idx] = ChapterDraft(
                chapter_id=ch.chapter_id,
                chapter_number=ch.chapter_number,
                title=ch.title,
                draft_text=new_text,
                word_count=len(new_text.split()),
            )
            changes.append(
                RevisionChange(
                    change_id=_make_id("CHG"),
                    issue_id=issue.issue_id,
                    chapter_number=ch.chapter_number,
                    change_type="insert",
                    description=f"Added character reference for {char_name}.",
                    original_snippet="",
                    revised_snippet=insertion.strip()[:100],
                )
            )

        total_words = sum(ch.word_count for ch in chapters)
        return DB(spec_id=draft.spec_id, chapters=chapters, total_word_count=total_words), changes

    def _fix_timeline(
        self,
        spec: NovelSpec,
        draft: DraftBundle,
        issue: RevisionIssue,
    ) -> tuple[DraftBundle, list[RevisionChange]]:
        """Add temporal markers to chapters missing timeline entries."""
        from novelwriter.golden_path import ChapterDraft
        from novelwriter.golden_path import DraftBundle as DB

        changes: list[RevisionChange] = []
        chapters: list[ChapterDraft] = []

        for i, ch in enumerate(draft.chapters):
            has_time = any(kw.lower() in ch.draft_text.lower() for kw in TEMPORAL_KEYWORDS)
            if has_time:
                chapters.append(ch)
                continue

            marker = TIME_MARKERS[i % len(TIME_MARKERS)]
            insertion = (
                f"\n\n{marker}, the situation had evolved " f"in ways no one could have predicted."
            )
            new_text = ch.draft_text + insertion

            chapters.append(
                ChapterDraft(
                    chapter_id=ch.chapter_id,
                    chapter_number=ch.chapter_number,
                    title=ch.title,
                    draft_text=new_text,
                    word_count=len(new_text.split()),
                )
            )
            changes.append(
                RevisionChange(
                    change_id=_make_id("CHG"),
                    issue_id=issue.issue_id,
                    chapter_number=ch.chapter_number,
                    change_type="insert",
                    description=f"Added timeline marker to chapter {ch.chapter_number}.",
                    original_snippet="",
                    revised_snippet=insertion.strip()[:100],
                )
            )

        total_words = sum(ch.word_count for ch in chapters)
        return DB(spec_id=draft.spec_id, chapters=chapters, total_word_count=total_words), changes


class LineReviser:
    """Pass 3: Fix prose-level issues (POV consistency, style drift, repetition)."""

    def revise(
        self,
        spec: NovelSpec,
        draft: DraftBundle,
        issues: list[RevisionIssue],
        child_docs: dict[str, Any] | None = None,
    ) -> tuple[DraftBundle, list[RevisionChange]]:
        """Apply line-level fixes and return updated draft + changes."""
        from novelwriter.golden_path import DraftBundle as DB

        changes: list[RevisionChange] = []
        chapters = list(draft.chapters)

        for issue in issues:
            if issue.check == "POV consistency":
                chapters, new_changes = self._fix_pov(
                    spec,
                    chapters,
                    issue,
                    child_docs=child_docs,
                )
                changes.extend(new_changes)

        total_words = sum(ch.word_count for ch in chapters)
        return DB(spec_id=draft.spec_id, chapters=chapters, total_word_count=total_words), changes

    def _fix_pov(
        self,
        spec: NovelSpec,
        chapters: list[ChapterDraft],
        issue: RevisionIssue,
        child_docs: dict[str, Any] | None = None,
    ) -> tuple[list[ChapterDraft], list[RevisionChange]]:
        """Ensure POV character is referenced in every chapter."""
        from novelwriter.golden_path import ChapterDraft

        chapter_outline = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="chapter_outline_document",
            inline_value=spec.chapter_plan,
            field_name="chapter_plan",
        )
        character_document = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="character_document",
            inline_value=spec.characters,
            field_name="characters",
        )
        characters = (
            character_document.characters
            if hasattr(character_document, "characters")
            else character_document
        )
        pov_plan = chapter_outline.pov_plan.lower()
        if "single" not in pov_plan or not characters:
            return chapters, []

        pov_name = characters[0].name
        changes: list[RevisionChange] = []
        new_chapters: list[ChapterDraft] = []

        for ch in chapters:
            if pov_name.lower() in ch.draft_text.lower():
                new_chapters.append(ch)
                continue

            pov_insertion = (
                f"\n\n{pov_name} observed the scene with the careful attention that "
                f"had become second nature. Every detail mattered — every shadow, "
                f"every silence, every shift in the atmosphere."
            )
            new_text = ch.draft_text + pov_insertion

            new_chapters.append(
                ChapterDraft(
                    chapter_id=ch.chapter_id,
                    chapter_number=ch.chapter_number,
                    title=ch.title,
                    draft_text=new_text,
                    word_count=len(new_text.split()),
                )
            )
            changes.append(
                RevisionChange(
                    change_id=_make_id("CHG"),
                    issue_id=issue.issue_id,
                    chapter_number=ch.chapter_number,
                    change_type="insert",
                    description=(
                        f"Added POV character reference ({pov_name}) "
                        f"to chapter {ch.chapter_number}."
                    ),
                    original_snippet="",
                    revised_snippet=pov_insertion.strip()[:100],
                )
            )

        return new_chapters, changes


# ---------------------------------------------------------------------------
# Multi-pass revision pipeline
# ---------------------------------------------------------------------------


class RevisionPipeline:
    """Orchestrates the complete 3-pass revision cycle with QA re-evaluation.

    The pipeline runs up to ``max_cycles`` full revision cycles. Each cycle:

    1. Extracts failing checks from the current QA results
    2. Categorizes issues into developmental, continuity, and line buckets
    3. Runs each applicable pass (skipping passes with no issues)
    4. Re-evaluates QA after all passes
    5. Stops early if QA passes

    Usage::

        pipeline = RevisionPipeline(max_cycles=3)
        revised_draft, revised_ledger, qa, log = pipeline.run(
            spec, draft, planning, ledger, qa
        )
    """

    def __init__(self, max_cycles: int = 3) -> None:
        self.max_cycles = max(1, max_cycles)
        self._developmental = DevelopmentalReviser()
        self._continuity = ContinuityReviser()
        self._line = LineReviser()

    def run(
        self,
        spec: NovelSpec,
        draft: DraftBundle,
        planning: PlanningArtifact,
        ledger: ContinuityLedger,
        qa: QaResults,
        child_docs: dict[str, Any] | None = None,
    ) -> tuple[DraftBundle, ContinuityLedger, QaResults, RevisionLog]:
        """Execute the full revision pipeline.

        Returns the revised draft, updated ledger, final QA results,
        and a complete revision log.
        """
        from novelwriter.golden_path import ContinuityUpdater, QAEvaluator

        all_passes: list[RevisionPassResult] = []
        total_issues_found = 0
        total_issues_resolved = 0
        initial_qa_status = qa.overall_status
        pass_number = 0

        for _cycle in range(self.max_cycles):
            if qa.overall_status == "pass":
                break

            issues = extract_issues(qa)
            if not issues:
                break

            categories = categorize_issues(issues)
            cycle_issues = len(issues)
            total_issues_found += cycle_issues

            # Pass 1: Developmental
            if categories["developmental"]:
                pass_number += 1
                qa_before = qa.overall_status
                draft, dev_changes = self._developmental.revise(
                    spec, draft, planning, categories["developmental"], child_docs=child_docs
                )
                # Re-evaluate after developmental pass
                updater = ContinuityUpdater()
                ledger = updater.update(spec, draft, child_docs=child_docs)
                evaluator = QAEvaluator()
                qa = evaluator.evaluate(spec, draft, ledger, child_docs=child_docs)
                # Count how many originally-failing checks now pass
                addressed_checks = {iss.check for iss in categories["developmental"]}
                resolved = sum(
                    1 for c in qa.checks if c.check in addressed_checks and c.status == "pass"
                )
                all_passes.append(
                    RevisionPassResult(
                        pass_type="developmental",
                        pass_number=pass_number,
                        issues_addressed=len(categories["developmental"]),
                        issues_resolved=min(resolved, len(categories["developmental"])),
                        changes_applied=dev_changes,
                        qa_before=qa_before,
                        qa_after=qa.overall_status,
                        summary=f"Developmental pass: {len(dev_changes)} changes applied.",
                    )
                )
                total_issues_resolved += min(resolved, len(categories["developmental"]))

            if qa.overall_status == "pass":
                break

            # Pass 2: Continuity
            if categories["continuity"]:
                pass_number += 1
                qa_before = qa.overall_status
                draft, ledger, cont_changes = self._continuity.revise(
                    spec, draft, ledger, categories["continuity"], child_docs=child_docs
                )
                evaluator = QAEvaluator()
                qa = evaluator.evaluate(spec, draft, ledger, child_docs=child_docs)
                addressed_checks = {iss.check for iss in categories["continuity"]}
                resolved = sum(
                    1 for c in qa.checks if c.check in addressed_checks and c.status == "pass"
                )
                all_passes.append(
                    RevisionPassResult(
                        pass_type="continuity",
                        pass_number=pass_number,
                        issues_addressed=len(categories["continuity"]),
                        issues_resolved=min(resolved, len(categories["continuity"])),
                        changes_applied=cont_changes,
                        qa_before=qa_before,
                        qa_after=qa.overall_status,
                        summary=f"Continuity pass: {len(cont_changes)} changes applied.",
                    )
                )
                total_issues_resolved += min(resolved, len(categories["continuity"]))

            if qa.overall_status == "pass":
                break

            # Pass 3: Line editing
            if categories["line"]:
                pass_number += 1
                qa_before = qa.overall_status
                draft, line_changes = self._line.revise(
                    spec, draft, categories["line"], child_docs=child_docs
                )
                updater = ContinuityUpdater()
                ledger = updater.update(spec, draft, child_docs=child_docs)
                evaluator = QAEvaluator()
                qa = evaluator.evaluate(spec, draft, ledger, child_docs=child_docs)
                addressed_checks = {iss.check for iss in categories["line"]}
                resolved = sum(
                    1 for c in qa.checks if c.check in addressed_checks and c.status == "pass"
                )
                all_passes.append(
                    RevisionPassResult(
                        pass_type="line",
                        pass_number=pass_number,
                        issues_addressed=len(categories["line"]),
                        issues_resolved=min(resolved, len(categories["line"])),
                        changes_applied=line_changes,
                        qa_before=qa_before,
                        qa_after=qa.overall_status,
                        summary=f"Line editing pass: {len(line_changes)} changes applied.",
                    )
                )
                total_issues_resolved += min(resolved, len(categories["line"]))

        # Build revision log
        revision_complete = qa.overall_status == "pass"
        passed_count = sum(1 for c in qa.checks if c.status == "pass")
        total_count = len(qa.checks)

        log = RevisionLog(
            metadata=_metadata(
                "REV",
                "revision_log",
                f"Revision log: {pass_number} passes, "
                f"QA {'passed' if revision_complete else 'still failing'}",
                depends_on=[qa.metadata.id],
            ),
            target_id=spec.metadata.id,
            initial_qa_status=initial_qa_status,
            final_qa_status=qa.overall_status,
            total_passes=pass_number,
            total_issues_found=total_issues_found,
            total_issues_resolved=total_issues_resolved,
            passes=all_passes,
            revision_complete=revision_complete,
            summary=(
                f"Revision {'complete' if revision_complete else 'incomplete'}: "
                f"{pass_number} passes, "
                f"{total_issues_resolved}/{total_issues_found} issues resolved, "
                f"QA {passed_count}/{total_count} checks passing."
            ),
        )

        return draft, ledger, qa, log
