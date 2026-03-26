# scene_lexicon_pack.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/scene_lexicon_pack.schema.json`

**Purpose:** Scene-function schema for content-generation steering at the scene level.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "scene_lexicon_pack.schema.json",
  "title": "scene_lexicon_pack",
  "description": "Schema for scene-function editorial assets used to steer scene-level language, pacing, and moves.",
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
        "scene_function": {
          "type": "string",
          "description": "Primary narrative function, such as confrontation or revelation."
        },
        "emotional_target": {
          "type": "string",
          "description": "Primary emotional effect sought in the scene."
        },
        "narrative_purpose": {
          "type": "string",
          "description": "Why this scene-function asset exists and what it should help accomplish."
        },
        "diction_profile": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "register": {
              "type": "string"
            },
            "density": {
              "type": "string"
            },
            "preferred_word_classes": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "avoid_word_classes": {
              "type": "array",
              "items": {
                "type": "string"
              }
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
              "type": "string"
            },
            "fragment_tolerance": {
              "type": "string"
            },
            "interruption_rate": {
              "type": "string"
            },
            "rhetorical_question_rate": {
              "type": "string"
            }
          }
        },
        "sensory_profile": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "preferred_channels": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "deprioritized_channels": {
              "type": "array",
              "items": {
                "type": "string"
              }
            }
          }
        },
        "move_patterns": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
              "name": {
                "type": "string"
              },
              "description": {
                "type": "string"
              },
              "priority": {
                "type": "string"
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
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "support_terms": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "taboo_terms": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "cliche_terms": {
              "type": "array",
              "items": {
                "type": "string"
              }
            }
          }
        }
      },
      "required": [
        "metadata",
        "scene_function",
        "emotional_target",
        "narrative_purpose"
      ]
    }
  ]
}
```
