from __future__ import annotations

from novelwriter.governance.dependency_graph import DependencyGraph
from novelwriter.governance.persistence import GovernancePersistenceAdapter
from novelwriter.governance.propagation_engine import ImpactPropagationEngine

def test_corrupt_governance_state_is_not_treated_as_legit_absent_state(
    tmp_path, corrupt_json_file
) -> None:
    project_id = "PROJ-GUARDRAIL"
    corrupt_json_file(tmp_path / project_id / "governance_state.json")

    adapter = GovernancePersistenceAdapter(project_id, data_dir=tmp_path)
    engine = ImpactPropagationEngine(DependencyGraph(project_id=project_id))

    try:
        status = adapter.load_into(engine)
    except (ValueError, RuntimeError, OSError):
        return

    assert status.state in {"loaded_with_warnings", "corrupt"}


def test_missing_governance_state_file_is_legitimately_empty(tmp_path) -> None:
    adapter = GovernancePersistenceAdapter("PROJ-EMPTY", data_dir=tmp_path)
    engine = ImpactPropagationEngine(DependencyGraph(project_id="PROJ-EMPTY"))
    status = adapter.load_into(engine)
    assert status.state == "missing"
