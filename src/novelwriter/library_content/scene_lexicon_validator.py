from __future__ import annotations

from dataclasses import dataclass

from .models import RuntimeOptionRecord, SceneLexiconRecord


@dataclass(frozen=True)
class SceneLexiconValidationReport:
    passed: bool
    failure_reasons: list[str]

def validate_scene_lexicon_pack(
    records: list[SceneLexiconRecord],
    runtime_records: list[RuntimeOptionRecord] | None = None,
) -> SceneLexiconValidationReport:
    failures: list[str] = []
    if not records:
        return SceneLexiconValidationReport(False, ["scene_lexicon_pack is empty"])

    if runtime_records:
        source_ids = {record.record_id for record in records}
        runtime_ids = [item.record_id for item in runtime_records]
        if len(runtime_ids) != len(set(runtime_ids)):
            failures.append("Runtime scene record set contains duplicate record_ids.")
        for runtime_record in runtime_records:
            if runtime_record.record_id not in source_ids:
                failures.append(
                    f"Runtime scene record {runtime_record.record_id!r} has no source match."
                )
            if not runtime_record.summary.strip():
                failures.append(
                    f"Runtime scene record {runtime_record.record_id!r} has an empty summary."
                )
            if not runtime_record.selection_cues:
                failures.append(
                    f"Runtime scene record {runtime_record.record_id!r} has no selection cues."
                )

    return SceneLexiconValidationReport(
        passed=not failures,
        failure_reasons=sorted(set(failures)),
    )
