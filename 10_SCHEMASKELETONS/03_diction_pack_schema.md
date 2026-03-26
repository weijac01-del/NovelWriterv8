# diction_pack.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/diction_pack.schema.json`

**Purpose:** Subject-matter diction schema for domain-authentic but readable narrative language control.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "diction_pack.schema.json",
  "title": "diction_pack",
  "description": "Schema for subject-matter diction assets that balance domain authenticity, readability, and narrative utility.",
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
                  "const": "diction_pack"
                }
              }
            }
          ]
        },
        "domain": {
          "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
        },
        "subdomain": {
          "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
        },
        "reader_facing_goal": {
          "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
        },
        "register_model": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "insider_register": {
              "$ref": "editorial_asset_base.schema.json#/$defs/RegisterScale"
            },
            "narrator_register": {
              "$ref": "editorial_asset_base.schema.json#/$defs/RegisterScale"
            },
            "dialogue_register": {
              "$ref": "editorial_asset_base.schema.json#/$defs/RegisterScale"
            },
            "translation_required": {
              "type": "boolean"
            },
            "translation_strategy": {
              "type": "string",
              "enum": [
                "none",
                "light_inference",
                "inline_context",
                "explicit_gloss"
              ]
            }
          },
          "required": [
            "insider_register",
            "narrator_register",
            "dialogue_register",
            "translation_required",
            "translation_strategy"
          ]
        },
        "term_bands": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "core_terms": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "secondary_terms": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "rare_terms": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "terms_to_translate_for_reader": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "terms_to_avoid_or_limit": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            }
          },
          "required": [
            "core_terms"
          ]
        },
        "speech_habits": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "what_insiders_say": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "what_narrators_say": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "false_notes": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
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
                "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
              },
              "recommended_density": {
                "$ref": "editorial_asset_base.schema.json#/$defs/DensityScale"
              },
              "warnings": {
                "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
              }
            },
            "required": [
              "context",
              "recommended_density"
            ]
          }
        },
        "authenticity_rules": {
          "type": "array",
          "minItems": 1,
          "items": {
            "$ref": "editorial_asset_base.schema.json#/$defs/RuleStatement"
          }
        }
      },
      "required": [
        "metadata",
        "domain",
        "subdomain",
        "reader_facing_goal",
        "register_model",
        "term_bands",
        "authenticity_rules"
      ],
      "unevaluatedProperties": false
    }
  ]
}
```
