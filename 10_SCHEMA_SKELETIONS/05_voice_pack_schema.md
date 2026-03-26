# voice_pack.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/voice_pack.schema.json`

**Purpose:** Character or archetype voice schema for dialogue and interiority control.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "voice_pack.schema.json",
  "title": "voice_pack",
  "description": "Schema for archetypal or character-specific voice control assets.",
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
        "voice_model_type": {
          "type": "string",
          "enum": [
            "archetype",
            "character_specific"
          ]
        },
        "target_character_id": {
          "type": [
            "string",
            "null"
          ],
          "pattern": "^[A-Z0-9]+(?:-[A-Z0-9]+)*$"
        },
        "voice_label": {
          "type": "string"
        },
        "idiolect": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "formality": {
              "type": "string"
            },
            "verbosity": {
              "type": "string"
            },
            "metaphor_tendency": {
              "type": "string"
            },
            "hedging_rate": {
              "type": "string"
            },
            "directness": {
              "type": "string"
            }
          },
          "required": [
            "formality",
            "verbosity",
            "directness"
          ]
        },
        "cadence_profile": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "sentence_shape": {
              "type": "string"
            },
            "pause_style": {
              "type": "string"
            },
            "interruption_style": {
              "type": "string"
            }
          }
        },
        "lexical_preferences": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "preferred_terms": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "avoided_terms": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "taboo_phrases": {
              "type": "array",
              "items": {
                "type": "string"
              }
            }
          }
        },
        "emotional_leakage": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "baseline_masking": {
              "type": "string"
            },
            "stress_shift": {
              "type": "string"
            }
          }
        },
        "dialogue_markers": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "interiority_markers": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "metadata",
        "voice_model_type",
        "voice_label",
        "idiolect"
      ]
    }
  ]
}
```
