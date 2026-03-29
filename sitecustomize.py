"""Repository-local Python startup hooks.

This ensures the procedural Golden Path fallback path loads the semantic-
fidelity hardening overrides automatically in local dev, tests, and CLI runs.
"""

from novelwriter.semantic_overrides import apply as _apply_semantic_overrides

_apply_semantic_overrides()
