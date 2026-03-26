# editorial_asset_base.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/editorial_asset_base.schema.json`

**Purpose:** Shared base definitions for all editorial intelligence assets.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "editorial_asset_base.schema.json",
  "title": "editorial_asset_base",
  "description": "Shared definitions and envelope for NovelWriter editorial intelligence assets.",
  "$defs": {
    "AssetId": {
      "type": "string",
      "pattern": "^[A-Z0-9]+(?:-[A-Z0-9]+)*$",
      "description": "Stable uppercase hyphenated identifier. Example: SLX-CONFRONTATION-TENSE-V1"
    },
    "StylePresetId": {
      "type": "string",
      "pattern": "^[a-z0-9_]+$"
    },
    "RelativeJsonPath": {
      "type": "string",
      "pattern": "^(?!/)(?:[^\\\\\\x00]+/)*[^/\\\\\\x00]+\\\\.json$"
    },
    "RelativeSchemaPath": {
      "type": "string",
      "pattern": "^(?!/)(?:[^\\\\\\x00]+/)*[^/\\\\\\x00]+\\\\.schema\\\\.json$"
    },
    "NonEmptyString": {
      "type": "string",
      "minLength": 1
    },
    "ArtifactStatus": {
      "type": "string",
      "enum": [
        "draft",
        "active",
        "locked",
        "superseded",
        "archived"
      ]
    },
    "EditorialAssetType": {
      "type": "string",
      "enum": [
        "scene_lexicon_pack",
        "diction_pack",
        "editorial_rule_pack",
        "voice_pack",
        "phrase_pattern_pack",
        "editorial_asset_registry"
      ]
    },
    "ProvenanceSource": {
      "type": "string",
      "enum": [
        "user",
        "generated",
        "imported",
        "web",
        "vendor",
        "other"
      ]
    },
    "ProvenanceRights": {
      "type": "string",
      "enum": [
        "public_domain",
        "owned",
        "licensed",
        "unknown",
        "do_not_use_for_generation"
      ]
    },
    "Provenance": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "source": {
          "$ref": "#/$defs/ProvenanceSource"
        },
        "rights": {
          "$ref": "#/$defs/ProvenanceRights"
        },
        "notes": {
          "$ref": "#/$defs/NonEmptyString"
        }
      },
      "required": [
        "source",
        "rights"
      ]
    },
    "ContentLevel": {
      "type": "string",
      "enum": [
        "clean",
        "fade_to_black",
        "open_door",
        "explicit"
      ]
    },
    "Audience": {
      "type": "string",
      "enum": [
        "adult",
        "new_adult",
        "young_adult",
        "middle_grade",
        "crossover"
      ]
    },
    "PovMode": {
      "type": "string",
      "enum": [
        "close_first",
        "close_third",
        "limited_third",
        "omniscient",
        "epistolary",
        "mixed"
      ]
    },
    "EraMode": {
      "type": "string",
      "enum": [
        "contemporary",
        "historical",
        "future",
        "secondary_world",
        "mixed"
      ]
    },
    "ToneMode": {
      "type": "string",
      "enum": [
        "light",
        "balanced",
        "dark",
        "bleak",
        "comic",
        "romantic",
        "ominous",
        "urgent"
      ]
    },
    "RegisterScale": {
      "type": "string",
      "enum": [
        "low",
        "mid",
        "high",
        "mixed"
      ]
    },
    "DensityScale": {
      "type": "string",
      "enum": [
        "lean",
        "balanced",
        "rich"
      ]
    },
    "IntensityScale": {
      "type": "string",
      "enum": [
        "low",
        "moderate",
        "high"
      ]
    },
    "SentenceLengthBias": {
      "type": "string",
      "enum": [
        "very_short",
        "short_to_medium",
        "medium",
        "medium_to_long",
        "long"
      ]
    },
    "FrequencyScale": {
      "type": "string",
      "enum": [
        "low",
        "moderate",
        "high"
      ]
    },
    "FormalityScale": {
      "type": "string",
      "enum": [
        "low",
        "mid",
        "high"
      ]
    },
    "VerbosityScale": {
      "type": "string",
      "enum": [
        "low",
        "mid",
        "high"
      ]
    },
    "DirectnessScale": {
      "type": "string",
      "enum": [
        "low",
        "mid",
        "high"
      ]
    },
    "HedgingScale": {
      "type": "string",
      "enum": [
        "low",
        "mid",
        "high"
      ]
    },
    "MetaphorScale": {
      "type": "string",
      "enum": [
        "low",
        "mid",
        "high"
      ]
    },
    "MaskingScale": {
      "type": "string",
      "enum": [
        "low",
        "mid",
        "high"
      ]
    },
    "FragmentToleranceScale": {
      "type": "string",
      "enum": [
        "low",
        "moderate",
        "high"
      ]
    },
    "UniqueStringArray": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/NonEmptyString"
      },
      "uniqueItems": true
    },
    "UniqueAssetIdArray": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/AssetId"
      },
      "uniqueItems": true
    },
    "UniqueStylePresetArray": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/StylePresetId"
      },
      "uniqueItems": true
    },
    "Compatibility": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "genres_include": {
          "$ref": "#/$defs/UniqueStringArray"
        },
        "genres_exclude": {
          "$ref": "#/$defs/UniqueStringArray"
        },
        "style_presets_include": {
          "$ref": "#/$defs/UniqueStylePresetArray"
        },
        "style_presets_exclude": {
          "$ref": "#/$defs/UniqueStylePresetArray"
        },
        "content_levels": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/ContentLevel"
          },
          "uniqueItems": true
        },
        "audiences": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/Audience"
          },
          "uniqueItems": true
        },
        "pov_modes": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/PovMode"
          },
          "uniqueItems": true
        },
        "era_modes": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/EraMode"
          },
          "uniqueItems": true
        },
        "tone_modes": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/ToneMode"
          },
          "uniqueItems": true
        }
      }
    },
    "QaExpectation": {
      "type": "string",
      "enum": [
        "must_pass",
        "should_pass",
        "warn_if_missing",
        "manual_review"
      ]
    },
    "QaCheck": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "check": {
          "$ref": "#/$defs/NonEmptyString"
        },
        "expectation": {
          "$ref": "#/$defs/QaExpectation"
        },
        "notes": {
          "$ref": "#/$defs/NonEmptyString"
        }
      },
      "required": [
        "check",
        "expectation"
      ]
    },
    "RuleStatement": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "rule": {
          "$ref": "#/$defs/NonEmptyString"
        },
        "rationale": {
          "$ref": "#/$defs/NonEmptyString"
        }
      },
      "required": [
        "rule",
        "rationale"
      ]
    },
    "BaseMetadata": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "id": {
          "$ref": "#/$defs/AssetId"
        },
        "type": {
          "$ref": "#/$defs/EditorialAssetType"
        },
        "status": {
          "$ref": "#/$defs/ArtifactStatus"
        },
        "version": {
          "type": "string",
          "pattern": "^v\\d+\\.\\d+$"
        },
        "created": {
          "type": "string",
          "format": "date"
        },
        "updated": {
          "type": "string",
          "format": "date"
        },
        "summary": {
          "$ref": "#/$defs/NonEmptyString"
        },
        "tags": {
          "$ref": "#/$defs/UniqueStringArray"
        },
        "depends_on": {
          "$ref": "#/$defs/UniqueAssetIdArray"
        },
        "provenance": {
          "$ref": "#/$defs/Provenance"
        }
      },
      "required": [
        "id",
        "type",
        "status",
        "version",
        "created",
        "updated",
        "summary",
        "provenance"
      ]
    },
    "BaseAssetEnvelope": {
      "type": "object",
      "properties": {
        "metadata": {
          "$ref": "#/$defs/BaseMetadata"
        },
        "compatibility": {
          "$ref": "#/$defs/Compatibility"
        },
        "risk_flags": {
          "$ref": "#/$defs/UniqueStringArray"
        },
        "qa_checks": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/QaCheck"
          }
        },
        "usage_notes": {
          "$ref": "#/$defs/UniqueStringArray"
        },
        "anti_patterns": {
          "$ref": "#/$defs/UniqueStringArray"
        }
      },
      "required": [
        "metadata"
      ]
    }
  }
}
```
