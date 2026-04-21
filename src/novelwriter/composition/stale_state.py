"""Stale-state classification seam for downstream compose refresh slices.

This module intentionally provides scaffold interfaces only. Canonical stale/fresh
classification wiring is deferred to the dedicated stale-state implementation slice.
"""

from __future__ import annotations

from typing import Any


class StaleStateClassifier:
    """Boundary object for future stale-state classification logic."""

    def classify(self, *_args: Any, **_kwargs: Any) -> str:
        raise NotImplementedError(
            "Stale-state classification is not yet implemented in this backend slice."
        )
