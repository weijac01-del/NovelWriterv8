from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from novelwriter.models import ProjectRecord
from novelwriter.web.archive_siege_seed import (
    ARCHIVE_SIEGE_DEMO_ARTIFACT_IDS,
    ARCHIVE_SIEGE_DEMO_PROJECT_ID,
    ARCHIVE_SIEGE_INTERIM_PLAN_ID,
    ARCHIVE_SIEGE_PLANNING_BOARD_ID,
)


@dataclass(frozen=True)
class ArchiveSiegeProvider:
    """Encapsulates Archive Siege demo wiring for web app orchestration."""

    ensure_seeded: Callable[[], None]
    project_record: Callable[[], ProjectRecord]
    runtime_control_definitions_builder: Callable[[], list[dict[str, Any]]]
    runtime_control_options_builder: Callable[[str], list[dict[str, Any]]]
    seed_artifacts_builder: Callable[[], dict[str, dict[str, Any]]]

    def is_demo_project(self, project_id: str | None) -> bool:
        return bool(project_id) and project_id == ARCHIVE_SIEGE_DEMO_PROJECT_ID

    def is_demo_artifact(self, artifact_id: str | None) -> bool:
        return bool(artifact_id) and artifact_id in ARCHIVE_SIEGE_DEMO_ARTIFACT_IDS

    def seed_project(self, save_record: Callable[[ProjectRecord], None]) -> ProjectRecord:
        self.ensure_seeded()
        record = self.project_record()
        save_record(record)
        return record

    def runtime_control_definitions(self) -> list[dict[str, Any]]:
        return self.runtime_control_definitions_builder()

    def runtime_control_options(self, control_path: str) -> list[dict[str, Any]]:
        return self.runtime_control_options_builder(control_path)

    def seed_artifacts(self) -> dict[str, dict[str, Any]]:
        return self.seed_artifacts_builder()

    def planning_board_project_id(
        self, artifact_id: str, session_project_id: str | None
    ) -> str | None:
        if session_project_id:
            return session_project_id
        if artifact_id == ARCHIVE_SIEGE_PLANNING_BOARD_ID:
            return ARCHIVE_SIEGE_DEMO_PROJECT_ID
        return None

    def project_graph_artifact_ids(
        self,
        *,
        project_id: str,
        binder_order: list[Any],
        all_artifact_ids: list[str],
        artifact_type_for_id: Callable[[str], str | None],
    ) -> list[str]:
        if self.is_demo_project(project_id):
            return [
                artifact_id
                for artifact_id in all_artifact_ids
                if artifact_id != ARCHIVE_SIEGE_INTERIM_PLAN_ID
                and artifact_type_for_id(artifact_id) != "chapter_packet"
            ]
        return [
            artifact_id
            for artifact_id in binder_order
            if isinstance(artifact_id, str)
            and artifact_id
            and artifact_type_for_id(artifact_id) != "chapter_packet"
        ]
