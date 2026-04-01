# phrase_pattern_pack.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/phrase_pattern_pack.schema.json`

**Purpose:** Originality-safe phrase-pattern schema for abstract structural language support.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "phrase_pattern_pack.schema.json",
  "title": "phrase_pattern_pack",
  "description": "Schema for originality-safe phrase-pattern assets that encode structural language patterns rather than quote libraries.",
  "allOf": [
    {
      "$ref": "editorial_asset_base.schema.json#/$defs/BaseAssetEnvelope"
    },
    {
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
                  "const": "phrase_pattern_pack"
                }
              }
            }
          ]
        },
        "pattern_family": {
          "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
        },
        "goal": {
          "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
        },
        "patterns": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
              "pattern_id": {
                "$ref": "editorial_asset_base.schema.json#/$defs/AssetId"
              },
              "name": {
                "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
              },
              "abstract_shape": {
                "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
              },
              "usage_notes": {
                "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
              },
              "forbidden_forms": {
                "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
              }
            },
            "required": [
              "pattern_id",
              "name",
              "abstract_shape"
            ]
          }
        },
        "originality_rules": {
          "type": "array",
          "minItems": 1,
          "items": {
            "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
          },
          "uniqueItems": true
        }
      },
      "required": [
        "metadata",
        "pattern_family",
        "goal",
        "patterns",
        "originality_rules"
      ],
      "unevaluatedProperties": false
    }
  ]
}
```
