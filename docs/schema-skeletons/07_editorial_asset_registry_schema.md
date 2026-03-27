# editorial_asset_registry.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/editorial_asset_registry.schema.json`

**Purpose:** Registry schema for discoverable editorial intelligence assets.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "editorial_asset_registry.schema.json",
  "title": "editorial_asset_registry",
  "description": "Registry schema for discoverable editorial intelligence assets.",
  "type": "object",
  "properties": {
    "metadata": {
      "allOf": [
        {
          "$ref": "editorial_asset_base.schema.json#/$defs/BaseMetadata"
        },
        {
          "properties": {
            "type": {
              "const": "editorial_asset_registry"
            }
          }
        }
      ]
    },
    "entries": {
      "type": "array",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "id": {
            "$ref": "editorial_asset_base.schema.json#/$defs/AssetId"
          },
          "name": {
            "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
          },
          "asset_type": {
            "type": "string",
            "enum": [
              "scene_lexicon_pack",
              "diction_pack",
              "editorial_rule_pack",
              "voice_pack",
              "phrase_pattern_pack"
            ]
          },
          "schema_path": {
            "$ref": "editorial_asset_base.schema.json#/$defs/RelativeSchemaPath"
          },
          "asset_path": {
            "$ref": "editorial_asset_base.schema.json#/$defs/RelativeJsonPath"
          },
          "status": {
            "$ref": "editorial_asset_base.schema.json#/$defs/ArtifactStatus"
          },
          "version": {
            "type": "string",
            "pattern": "^v\\d+\\.\\d+$"
          },
          "description": {
            "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
          },
          "tags": {
            "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
          },
          "compatible_genres": {
            "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
          },
          "compatible_style_presets": {
            "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStylePresetArray"
          },
          "forward_compat_notes": {
            "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
          },
          "checksum": {
            "type": "string",
            "pattern": "^[A-Fa-f0-9]{32,128}$"
          }
        },
        "required": [
          "id",
          "name",
          "asset_type",
          "schema_path",
          "asset_path",
          "status",
          "version",
          "description"
        ]
      }
    }
  },
  "required": [
    "metadata",
    "entries"
  ],
  "unevaluatedProperties": false
}
```
