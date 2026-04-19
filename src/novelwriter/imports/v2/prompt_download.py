"""V2 prompt-download utilities.

Renders Markdown prompt files from a skeleton + document-specific template
and generates safe download filenames.
"""

from __future__ import annotations

import re
from pathlib import Path

from novelwriter.imports.v2.types import PlanningDocumentKind

# Resolve the prompt_templates directory relative to the workstreams tree.
# At runtime we expect the repo root to be discoverable; the caller may
# also pass an explicit template_path.
_WORKSTREAM_ROOT = Path(__file__).resolve().parents[3] / "workstreams" / "import_system"
_PROMPT_TEMPLATES_DIR = _WORKSTREAM_ROOT / "prompt_templates"

_SAFE_FILENAME_RE = re.compile(r"[^a-z0-9_\-]+")


def _load_template(path: Path) -> str:
    """Load a prompt template file, raising a clear error if missing."""
    if not path.is_file():
        raise FileNotFoundError(f"Prompt template not found: {path}")
    return path.read_text(encoding="utf-8")


def _slugify(text: str, max_len: int = 40) -> str:
    """Convert text to a safe filename slug."""
    slug = _SAFE_FILENAME_RE.sub("_", text.lower().strip())
    slug = slug.strip("_")
    return slug[:max_len] if slug else "document"


def generate_prompt_filename(
    kind: PlanningDocumentKind,
    target_label: str,
) -> str:
    """Generate a safe Markdown filename for a prompt download."""
    slug = _slugify(target_label)
    return f"{kind.value}_{slug}_prompt.md"


def render_prompt(
    kind: PlanningDocumentKind,
    context: dict[str, str],
    template_path: str | Path | None = None,
) -> str:
    """Render a Markdown prompt from the skeleton + document-specific template.

    Parameters
    ----------
    kind:
        Planning document kind — determines which template to load.
    context:
        Template variables to inject.  Expected keys include at minimum
        ``target_identity``, ``blueprint_context``, ``current_doc_context``,
        and ``output_contract``.  Missing keys are replaced with empty strings.
    template_path:
        Optional override for the template file path.  When ``None`` the
        default path under ``workstreams/import_system/prompt_templates/``
        is used.
    """
    # Load skeleton
    skeleton_path = _PROMPT_TEMPLATES_DIR / "skeleton.md"
    skeleton = _load_template(skeleton_path)

    # Load document-specific template
    if template_path is not None:
        doc_template = _load_template(Path(template_path))
    else:
        doc_template = _load_template(
            _PROMPT_TEMPLATES_DIR / f"{kind.value}_prompt.md"
        )

    # Merge context into skeleton slots
    merged = skeleton
    for key, value in context.items():
        placeholder = "{{" + key + "}}"
        merged = merged.replace(placeholder, value)

    # Replace remaining un-filled placeholders with empty strings
    merged = re.sub(r"\{\{[a-z_]+\}\}", "", merged)

    # Append document-specific template section
    merged += "\n\n" + doc_template

    return merged
