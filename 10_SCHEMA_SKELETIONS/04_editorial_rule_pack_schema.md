# editorial_rule_pack.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/editorial_rule_pack.schema.json`

**Purpose:** Reusable editorial do/don't schema for content-generation constraints.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "editorial_rule_pack.schema.json",
  "title": "editorial_rule_pack",
  "description": "Schema for reusable editorial do/don't rule packs keyed to narrative functions.",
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
        "function": {
          "type": "string",
          "description": "Writing function the rule pack is intended to govern."
        },
        "goal": {
          "type": "string",
          "description": "What successful use of the rule pack should produce."
        },
        "rules": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
              "rule_id": {
                "type": "string",
                "pattern": "^[A-Z0-9]+(?:-[A-Z0-9]+)*$"
              },
              "type": {
                "type": "string",
                "enum": [
                  "do",
                  "dont",
                  "warning",
                  "preference"
                ]
              },
              "rule": {
                "type": "string"
              },
              "rationale": {
                "type": "string"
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
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "genres": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "pov_modes": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "draft_phases": {
              "type": "array",
              "items": {
                "type": "string"
              }
            }
          }
        },
        "diagnostic_questions": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "metadata",
        "function",
        "goal",
        "rules"
      ]
    }
  ]
}
```
