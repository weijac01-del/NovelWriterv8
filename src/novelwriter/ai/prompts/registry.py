"""Prompt registry — loads and manages repo-native prompt definitions.

Prompt definitions are YAML files in the ``definitions/`` directory
(relative to this module).  Each file defines a single prompt with
system/user templates, variable declarations, and metadata.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from novelwriter.ai.models import PromptDefinition

logger = logging.getLogger(__name__)

# Try to import yaml; fall back to a simple parser if not available
try:
    import yaml  # type: ignore[import-untyped]

    def _load_yaml(text: str) -> dict[str, Any]:
        return yaml.safe_load(text)  # type: ignore[no-any-return]

except ImportError:
    # Minimal YAML-subset parser for simple key-value + multiline strings.
    # Supports the subset used by our prompt definitions.
    def _load_yaml(text: str) -> dict[str, Any]:  # type: ignore[misc]
        return _simple_yaml_parse(text)


def _simple_yaml_parse(text: str) -> dict[str, Any]:
    """Parse a minimal YAML subset (flat keys, multiline strings, lists).

    Good enough for our .prompt.yml files which use:
    - ``key: value``
    - ``key: |`` for multiline block scalars
    - ``key: [item1, item2]`` for inline lists
    - ``- item`` for list items
    """
    result: dict[str, Any] = {}
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Skip comments and empty lines
        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        if ":" in stripped and not stripped.startswith("-"):
            key, _, value = stripped.partition(":")
            key = key.strip()
            value = value.strip()

            if value == "|":
                # Block scalar — collect indented lines
                block_lines = []
                i += 1
                while i < len(lines):
                    next_line = lines[i]
                    if (
                        next_line.strip()
                        and not next_line.startswith(" ")
                        and not next_line.startswith("\t")
                    ):
                        break
                    block_lines.append(next_line)
                    i += 1
                # Dedent block
                if block_lines:
                    min_indent = min(
                        (len(bl) - len(bl.lstrip()) for bl in block_lines if bl.strip()),
                        default=0,
                    )
                    result[key] = "\n".join(
                        bl[min_indent:] if len(bl) > min_indent else bl for bl in block_lines
                    ).strip()
                else:
                    result[key] = ""
                continue

            if value.startswith("[") and value.endswith("]"):
                # Inline list
                items = [v.strip().strip("'\"") for v in value[1:-1].split(",") if v.strip()]
                result[key] = items
            elif value == "":
                # Might be followed by list items
                items = []
                i += 1
                while i < len(lines):
                    next_line = lines[i].strip()
                    if next_line.startswith("- "):
                        items.append(next_line[2:].strip().strip("'\""))
                        i += 1
                    elif not next_line:
                        i += 1
                    else:
                        break
                result[key] = items if items else ""
                continue
            else:
                # Strip quotes
                if (value.startswith('"') and value.endswith('"')) or (
                    value.startswith("'") and value.endswith("'")
                ):
                    value = value[1:-1]
                result[key] = value
        i += 1
    return result


def _definitions_dir() -> Path:
    """Return the path to the prompt definitions directory."""
    return Path(__file__).parent / "definitions"


class PromptRegistry:
    """Registry of prompt definitions loaded from YAML files.

    Usage::

        registry = PromptRegistry.load_defaults()
        prompt = registry.get("concept_generation")
        rendered = prompt.user_template.format(seed_idea="A story about...")
    """

    def __init__(self) -> None:
        self._prompts: dict[str, PromptDefinition] = {}

    def register(self, prompt: PromptDefinition) -> None:
        """Register a prompt definition."""
        self._prompts[prompt.prompt_id] = prompt

    def get(self, prompt_id: str) -> PromptDefinition:
        """Retrieve a prompt by ID."""
        if prompt_id not in self._prompts:
            available = sorted(self._prompts.keys())
            raise KeyError(f"Prompt '{prompt_id}' not found. Available: {available}")
        return self._prompts[prompt_id]

    def list_ids(self) -> list[str]:
        """Return sorted list of registered prompt IDs."""
        return sorted(self._prompts.keys())

    def __len__(self) -> int:
        return len(self._prompts)

    @classmethod
    def load_defaults(cls) -> PromptRegistry:
        """Load all prompt definitions from the built-in definitions directory."""
        registry = cls()
        defs_dir = _definitions_dir()
        if not defs_dir.exists():
            return registry

        for yml_path in sorted(defs_dir.glob("*.prompt.yml")):
            try:
                raw = yml_path.read_text(encoding="utf-8")
                data = _load_yaml(raw)
                prompt = PromptDefinition(
                    prompt_id=data.get("prompt_id", yml_path.stem.replace(".prompt", "")),
                    version=data.get("version", "v1.0"),
                    stage=data.get("stage", ""),
                    description=data.get("description", ""),
                    system_template=data.get("system_template", ""),
                    user_template=data.get("user_template", ""),
                    output_format=data.get("output_format", "text"),
                    variables=data.get("variables", []),
                )
                registry.register(prompt)
            except (OSError, ValidationError, KeyError, TypeError) as exc:
                # Skip malformed prompt files rather than crashing the registry
                logger.debug("Skipping malformed prompt file %s: %s", yml_path.name, exc)
                continue

        return registry

    def render(self, prompt_id: str, variables: dict[str, str]) -> tuple[str, str]:
        """Render a prompt's templates with the given variables.

        Returns (system_message, user_message).
        """
        prompt = self.get(prompt_id)
        system = prompt.system_template.format_map(_SafeFormatDict(variables))
        user = prompt.user_template.format_map(_SafeFormatDict(variables))
        return system, user


class _SafeFormatDict(dict):  # type: ignore[type-arg]
    """Dict subclass that returns {key} for missing keys during str.format_map."""

    def __missing__(self, key: str) -> str:
        return f"{{{key}}}"
