from __future__ import annotations

import json
import secrets
import sys
from datetime import date
from pathlib import Path
from typing import Optional

import typer
from pydantic import ValidationError

from novelwriter.models import SCHEMA_MODEL_REGISTRY

app = typer.Typer(add_completion=False)

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = REPO_ROOT / "03_PIPELINE" / "schemas"
SCHEMA_EXAMPLES_DIR = SCHEMA_DIR / "examples"
SCHEMA_REGISTRY_PATH = REPO_ROOT / "03_PIPELINE" / "SCHEMA_REGISTRY.json"


def _generate_id(prefix: str) -> str:
    token = secrets.token_hex(3).upper()
    return f"{prefix}-{token}"


@app.command("export-schemas")
def export_schemas() -> None:
    """Export JSON schema files and update the schema registry."""
    SCHEMA_DIR.mkdir(parents=True, exist_ok=True)

    registry_entries = []
    for name, model in SCHEMA_MODEL_REGISTRY.items():
        schema_path = SCHEMA_DIR / f"{name}.schema.json"
        schema = model.model_json_schema()
        schema["title"] = name
        schema["version"] = "v1.0"
        schema["description"] = schema.get("description") or model.__doc__ or name
        schema_path.write_text(json.dumps(schema, indent=2, sort_keys=True))
        registry_entries.append(
            {
                "name": name,
                "version": "v1.0",
                "schema_path": str(schema_path.relative_to(REPO_ROOT)),
                "description": schema.get("description") or name,
                "forward_compat_notes": schema.get("forward_compat_notes", ""),
            }
        )

    registry = {
        "id": "REG-SCHEMA",
        "type": "schema_registry",
        "status": "active",
        "version": "v1.0",
        "created": "2025-01-28",
        "updated": date.today().isoformat(),
        "entries": registry_entries,
    }
    SCHEMA_REGISTRY_PATH.write_text(json.dumps(registry, indent=2, sort_keys=True))
    typer.echo(f"Exported {len(registry_entries)} schemas to {SCHEMA_DIR}.")


@app.command("smoke")
def smoke() -> None:
    """Run a smoke validation across schema examples."""
    errors = []
    for example_path in sorted(SCHEMA_EXAMPLES_DIR.glob("*.json")):
        payload = json.loads(example_path.read_text())
        schema_key = example_path.stem
        model = SCHEMA_MODEL_REGISTRY.get(schema_key)
        if not model:
            errors.append(f"No model registered for {schema_key}.")
            continue
        try:
            model.model_validate(payload)
        except ValidationError as exc:
            errors.append(f"{schema_key}: {exc}")

    if errors:
        typer.echo("Smoke run failed:")
        for error in errors:
            typer.echo(f"- {error}")
        raise typer.Exit(code=1)

    typer.echo("Smoke run passed.")


@app.command("ingest")
def ingest(
    source: Path = typer.Option(..., exists=True, readable=True, help="Path to source file."),
    corpus: str = typer.Option("static", help="Target corpus: static or run."),
    tags: Optional[str] = typer.Option(None, help="Comma-separated tags."),
    summary: str = typer.Option("Ingested corpus item.", help="Short summary."),
    rights: str = typer.Option("unknown", help="Rights classification."),
) -> None:
    """Ingest a corpus file as metadata-only entry."""
    target_root = (
        REPO_ROOT / "01_CORPUS_STATIC" if corpus == "static" else REPO_ROOT / "02_CORPUS_RUNS"
    )
    ingest_dir = target_root / "ingested"
    ingest_dir.mkdir(parents=True, exist_ok=True)

    metadata = {
        "id": _generate_id("CORP"),
        "type": "corpus_item",
        "status": "active",
        "version": "v1.0",
        "created": date.today().isoformat(),
        "updated": date.today().isoformat(),
        "depends_on": [],
        "tags": [tag.strip() for tag in tags.split(",") if tag.strip()] if tags else [],
        "provenance": {"source": "imported", "rights": rights},
        "summary": summary,
        "original_path": str(source.resolve()),
        "media_type": source.suffix.lstrip(".").lower(),
    }

    record_path = ingest_dir / f"{metadata['id']}__{source.stem}.json"
    record_path.write_text(json.dumps(metadata, indent=2, sort_keys=True))
    typer.echo(f"Ingested metadata to {record_path}.")


if __name__ == "__main__":
    sys.exit(app())
