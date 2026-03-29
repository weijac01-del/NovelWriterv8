"""Repair subsystem for NovelWriter.

Provides bounded repair planning from evaluation scorecards.
"""

from __future__ import annotations

from novelwriter.repair.planner import BoundedRepairPlanner
from novelwriter.repair.precedents import load_revision_precedents, match_precedent

__all__ = [
    "BoundedRepairPlanner",
    "load_revision_precedents",
    "match_precedent",
]
