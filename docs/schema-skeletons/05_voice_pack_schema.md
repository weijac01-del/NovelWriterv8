# voice_pack.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/voice_pack.schema.json`

**Purpose:** Archetypal and character-specific voice schema for dialogue and interiority control.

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
      "properties": {
        "metadata": {
          "allOf": [
            {
              "$ref": "editorial_asset_base.schema.json#/$defs/BaseMetadata"
            },
            {
              "properties": {
                "type": {
                  "const": "voice_pack"
                }
              }
            }
          ]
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
          "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
        },
        "idiolect": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "formality": {
              "$ref": "editorial_asset_base.schema.json#/$defs/FormalityScale"
            },
            "verbosity": {
              "$ref": "editorial_asset_base.schema.json#/$defs/VerbosityScale"
            },
            "metaphor_tendency": {
              "$ref": "editorial_asset_base.schema.json#/$defs/MetaphorScale"
            },
            "hedging_rate": {
              "$ref": "editorial_asset_base.schema.json#/$defs/HedgingScale"
            },
            "directness": {
              "$ref": "editorial_asset_base.schema.json#/$defs/DirectnessScale"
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
              "$ref": "editorial_asset_base.schema.json#/$defs/SentenceLengthBias"
            },
            "pause_style": {
              "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
            },
            "interruption_style": {
              "type": "string",
              "enum": [
                "rare",
                "selective",
                "frequent"
              ]
            }
          }
        },
        "lexical_preferences": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "preferred_terms": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "avoided_terms": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            },
            "taboo_phrases": {
              "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
            }
          }
        },
        "emotional_leakage": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "baseline_masking": {
              "$ref": "editorial_asset_base.schema.json#/$defs/MaskingScale"
            },
            "stress_shift": {
              "$ref": "editorial_asset_base.schema.json#/$defs/NonEmptyString"
            }
          }
        },
        "dialogue_markers": {
          "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
        },
        "interiority_markers": {
          "$ref": "editorial_asset_base.schema.json#/$defs/UniqueStringArray"
        }
      },
      "required": [
        "metadata",
        "voice_model_type",
        "voice_label",
        "idiolect"
      ],
      "allOf": [
        {
          "if": {
            "properties": {
              "voice_model_type": {
                "const": "character_specific"
              }
            },
            "required": [
              "voice_model_type"
            ]
          },
          "then": {
            "required": [
              "target_character_id"
            ],
            "properties": {
              "target_character_id": {
                "type": "string",
                "pattern": "^[A-Z0-9]+(?:-[A-Z0-9]+)*$"
              }
            }
          },
          "else": {
            "properties": {
              "target_character_id": {
                "type": [
                  "string",
                  "null"
                ],
                "pattern": "^[A-Z0-9]+(?:-[A-Z0-9]+)*$"
              }
            }
          }
        }
      ],
      "unevaluatedProperties": false
    }
  ]
}
```
