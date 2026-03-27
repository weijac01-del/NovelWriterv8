import json
from pathlib import Path

from novelwriter.models import SCHEMA_MODEL_REGISTRY


def test_schema_examples_validate():
    repo_root = Path(__file__).resolve().parents[1]
    examples_dir = repo_root / "pipeline" / "03_PIPELINE" / "schemas" / "examples"

    for example_path in sorted(examples_dir.glob("*.json")):
        payload = json.loads(example_path.read_text())
        schema_key = example_path.stem
        model = SCHEMA_MODEL_REGISTRY.get(schema_key)
        assert model is not None, f"No model registered for {schema_key}"
        model.model_validate(payload)
