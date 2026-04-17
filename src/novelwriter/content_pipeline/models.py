from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AssetFamily(StrEnum):
    templates = "templates"
    structure_models = "structure_models"
    heuristics = "heuristics"
    editorial_packs = "editorial_packs"
    resources = "resources"
    source_index = "source_index"
    corpus_derived_signals = "corpus_derived_signals"


class AssetVisibility(StrEnum):
    user_visible = "user_visible"
    support_visible = "support_visible"
    hidden_runtime_support = "hidden_runtime_support"
    provenance_only = "provenance_only"


class ReviewState(StrEnum):
    reviewed = "reviewed"
    imported = "imported"
    provisional = "provisional"
    canonical = "canonical"


class AssetDisplay(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str
    summary: str
    compact_summary: str | None = None


class AssetTargets(BaseModel):
    model_config = ConfigDict(extra="forbid")

    surface_targets: list[str] = Field(default_factory=list)
    visibility: AssetVisibility
    runtime_roles: list[str] = Field(default_factory=list)


class AssetGovernance(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_bundle: str
    overlay_applied: bool = False
    review_state: ReviewState
    provisional: bool = False
    ship_to_frontend: bool = False
    source_traces: list[dict[str, Any]] = Field(default_factory=list)


class AssetProvenance(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_path: str | None = None
    source_manifest_id: str | None = None
    source_layer: str | None = None
    source_refs: list[str] = Field(default_factory=list)
    rights: str | None = None
    notes: str | None = None


class AssetEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid")

    asset_id: str
    asset_family: AssetFamily
    asset_subfamily: str
    schema_version: str = "content.asset-envelope.v1"
    status: str
    display: AssetDisplay
    targets: AssetTargets
    governance: AssetGovernance
    provenance: AssetProvenance
    payload: Any


class CorpusMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")

    derivation_method: str
    source_manifest_id: str
    source_layer: str
    confidence_level: str
    not_user_visible_raw: bool = True


class CorpusRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    asset_id: str
    schema_version: str = "content.corpus-record.v1"
    corpus_namespace: str
    record_type: str
    status: str
    targets: AssetTargets
    governance: AssetGovernance
    provenance: AssetProvenance
    corpus: CorpusMetadata
    payload: Any


class RegistryEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    asset_id: str
    family: str
    subfamily: str
    visibility: str
    label: str
    summary: str
    path: str
    surface_targets: list[str] = Field(default_factory=list)
    runtime_roles: list[str] = Field(default_factory=list)


class RuntimeBundleItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    asset_id: str
    family: str
    subfamily: str
    kind: str
    label: str
    summary: str
    visibility: str
    runtime_roles: list[str] = Field(default_factory=list)
    source_asset_path: str
    data: dict[str, Any] = Field(default_factory=dict)


class RuntimeBundle(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bundle_id: str
    surface: str
    schema_version: str = "content.runtime-bundle.v1"
    description: str
    compactness_model: dict[str, Any]
    items: list[RuntimeBundleItem]


class SearchIndexEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    asset_id: str
    label: str
    summary: str
    family: str
    subfamily: str
    surfaces: list[str] = Field(default_factory=list)
    visibility: str
    keywords: list[str] = Field(default_factory=list)
