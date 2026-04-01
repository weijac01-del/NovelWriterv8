# editorial_rule_pack.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/editorial_rule_pack.schema.json`

**Purpose:** Reusable editorial do/don't schema for function-level control and QA alignment.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "editorial_rule_pack.schema.json",
  "title": "editorial_rule_pack",
  "description": "Schema for reusable editorial do/don't guidance applied by narrative function.",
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
                  "const": "editorial_rule_pack"
                }
              }
            }
          ]
        },
        "function": {
          "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
        },
        "goal": {
          "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
        },
        "rules": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
              "rule_id": {
                "$ref": "editorial_asset_base.schema.json#/$defs/AssetId"
              },
              "type": {
                "type": "string",
                "enum": [
                  "do",
                  "dont"
                ]
              },
              "rule": {
                "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
              },
              "rationale": {
                "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
              },
              "severity": {
                "type": "string",
                "enum": [
                  "advisory",
                  "strong",
                  "critical"
                ]
              }
            },
            "required": [
              "rule_id",
              "type",
              "rule",
              "rationale"
            ]
          }
        },
        "applicability": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "scene_types": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "genres": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "pov_modes": {
              "type": "array",
              "items": {
                "$ref": "editorial_asset_base.schema.json#/$defs/PovMode"
              },
              "uniqueItems": true
            }
          }
        },
        "diagnostic_questions": {
          "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
        }
      },
      "required": [
        "metadata",
        "function",
        "goal",
        "rules"
      ],
      "unevaluatedProperties": false
    }
  ]
}
```
