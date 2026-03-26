# diction_pack.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/diction_pack.schema.json`

**Purpose:** Subject-matter diction schema for controlling domain language and authenticity.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "diction_pack.schema.json",
  "title": "diction_pack",
  "description": "Schema for subject-matter diction assets used to control terminology, authenticity, and domain register.",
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
        "domain": {
          "type": "string",
          "description": "Primary subject-matter domain."
        },
        "subdomain": {
          "type": "string",
          "description": "Narrower subject-matter specialization."
        },
        "reader_facing_goal": {
          "type": "string",
          "description": "Desired effect on the reader when this diction pack is applied."
        },
        "register_model": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "insider_register": {
              "type": "string"
            },
            "narrator_register": {
              "type": "string"
            },
            "dialogue_register": {
              "type": "string"
            },
            "translation_required": {
              "type": "boolean"
            }
          },
          "required": [
            "insider_register",
            "narrator_register",
            "dialogue_register",
            "translation_required"
          ]
        },
        "term_bands": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "core_terms": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "secondary_terms": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "rare_terms": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "terms_to_translate_for_reader": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "terms_to_avoid_or_limit": {
              "type": "array",
              "items": {
                "type": "string"
              }
            }
          }
        },
        "speech_habits": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "what_insiders_say": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "what_narrators_say": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "false_notes": {
              "type": "array",
              "items": {
                "type": "string"
              }
            }
          }
        },
        "scene_contexts": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
              "context": {
                "type": "string"
              },
              "recommended_density": {
                "type": "string"
              },
              "warnings": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            },
            "required": [
              "context"
            ]
          }
        },
        "authenticity_rules": {
          "type": "array",
          "items": {
            "$ref": "editorial_asset_base.schema.json#/$defs/RuleStatement"
          }
        }
      },
      "required": [
        "metadata",
        "domain",
        "reader_facing_goal",
        "register_model"
      ]
    }
  ]
}
```
