# phrase_pattern_pack.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/phrase_pattern_pack.schema.json`

**Purpose:** Originality-safe phrase-pattern schema for structural language support.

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
      "additionalProperties": false,
      "properties": {
        "metadata": {
          "$ref": "editorial_asset_base.schema.json#/$defs/BaseMetadata"
        },
        "compatibility": {
          "$ref": "editorial_asset_base.schema.json#/$defs/Compatibility"
        },
        "risk_flags": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "qa_checks": {
          "type": "array",
          "items": {
            "$ref": "editorial_asset_base.schema.json#/$defs/QaCheck"
          }
        },
        "usage_notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "anti_patterns": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "pattern_family": {
          "type": "string",
          "description": "Family of structural phrase patterns."
        },
        "goal": {
          "type": "string",
          "description": "What these patterns help accomplish."
        },
        "patterns": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
              "pattern_id": {
                "type": "string",
                "pattern": "^[A-Z0-9]+(?:-[A-Z0-9]+)*$"
              },
              "name": {
                "type": "string"
              },
              "abstract_shape": {
                "type": "string"
              },
              "usage_notes": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              },
              "forbidden_forms": {
                "type": "array",
                "items": {
                  "type": "string"
                }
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
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "metadata",
        "pattern_family",
        "goal",
        "patterns"
      ]
    }
  ]
}
```
