# scene_lexicon_pack.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/scene_lexicon_pack.schema.json`

**Purpose:** Scene-function schema for content-generation steering at the scene level.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "scene_lexicon_pack.schema.json",
  "title": "scene_lexicon_pack",
  "description": "Schema for scene-function editorial assets used to steer scene-level language, pacing, sensory emphasis, and move patterns.",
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
                  "const": "scene_lexicon_pack"
                }
              }
            }
          ]
        },
        "scene_function": {
          "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
        },
        "emotional_target": {
          "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
        },
        "narrative_purpose": {
          "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
        },
        "diction_profile": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "register": {
              "$ref": "editorial_asset_base.schema.json#/$defs/RegisterScale"
            },
            "density": {
              "$ref": "editorial_asset_base.schema.json#/$defs/DensityScale"
            },
            "preferred_word_classes": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "avoid_word_classes": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            }
          },
          "required": [
            "register",
            "density"
          ]
        },
        "syntax_profile": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "sentence_length_bias": {
              "$ref": "editorial_asset_base.schema.json#/$defs/SentenceLengthBias"
            },
            "fragment_tolerance": {
              "$ref": "editorial_asset_base.schema.json#/$defs/FragmentToleranceScale"
            },
            "interruption_rate": {
              "$ref": "editorial_asset_base.schema.json#/$defs/FrequencyScale"
            },
            "rhetorical_question_rate": {
              "$ref": "editorial_asset_base.schema.json#/$defs/FrequencyScale"
            }
          }
        },
        "sensory_profile": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "preferred_channels": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "deprioritized_channels": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            }
          }
        },
        "move_patterns": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
              "name": {
                "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
              },
              "description": {
                "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
              },
              "priority": {
                "type": "string",
                "enum": [
                  "primary",
                  "secondary",
                  "optional"
                ]
              }
            },
            "required": [
              "name",
              "description"
            ]
          }
        },
        "lexicon_bands": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "anchor_terms": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "support_terms": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "taboo_terms": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "cliche_terms": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            }
          }
        }
      },
      "required": [
        "metadata",
        "scene_function",
        "emotional_target",
        "narrative_purpose",
        "diction_profile",
        "move_patterns"
      ],
      "unevaluatedProperties": false
    }
  ]
}
```
