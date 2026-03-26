# editorial_asset_base.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/editorial_asset_base.schema.json`

**Purpose:** Shared base definitions for all editorial intelligence assets.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "editorial_asset_base.schema.json",
  "title": "editorial_asset_base",
  "description": "Shared definitions for editorial intelligence assets.",
  "$defs": {
    "ArtifactStatus": {
      "type": "string",
      "enum": [
        "draft",
        "active",
        "locked",
        "superseded",
        "archived"
      ],
      "title": "ArtifactStatus"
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
      ],
      "title": "ProvenanceSource"
    },
    "ProvenanceRights": {
      "type": "string",
      "enum": [
        "public_domain",
        "owned",
        "licensed",
        "unknown",
        "do_not_use_for_generation"
      ],
      "title": "ProvenanceRights"
    },
    "Provenance": {
      "type": "object",
      "title": "Provenance",
      "additionalProperties": false,
      "properties": {
        "source": {
          "$ref": "#/$defs/ProvenanceSource",
          "description": "Origin of the asset."
        },
        "rights": {
          "$ref": "#/$defs/ProvenanceRights",
          "description": "Rights or generation restrictions."
        }
      },
      "required": [
        "source",
        "rights"
      ]
    },
    "BaseMetadata": {
      "type": "object",
      "title": "BaseMetadata",
      "additionalProperties": false,
      "properties": {
        "id": {
          "type": "string",
          "pattern": "^[A-Z0-9]+(?:-[A-Z0-9]+)*$",
          "description": "Stable asset identifier."
        },
        "type": {
          "type": "string",
          "description": "Editorial asset type."
        },
        "status": {
          "$ref": "#/$defs/ArtifactStatus",
          "description": "Lifecycle status."
        },
        "version": {
          "type": "string",
          "pattern": "^v\\d+\\.\\d+$",
          "description": "Semantic version."
        },
        "created": {
          "type": "string",
          "format": "date",
          "description": "Creation date."
        },
        "updated": {
          "type": "string",
          "format": "date",
          "description": "Last update date."
        },
        "summary": {
          "type": "string",
          "description": "Short human-readable summary."
        },
        "tags": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "description": "Search and routing tags."
        },
        "depends_on": {
          "type": "array",
          "items": {
            "type": "string",
            "pattern": "^[A-Z0-9]+(?:-[A-Z0-9]+)*$"
          },
          "description": "Upstream asset IDs."
        },
        "provenance": {
          "$ref": "#/$defs/Provenance",
          "description": "Source and rights metadata."
        }
      },
      "required": [
        "id",
        "type",
        "status",
        "version",
        "created",
        "updated",
        "provenance",
        "summary"
      ]
    },
    "Compatibility": {
      "type": "object",
      "title": "Compatibility",
      "additionalProperties": false,
      "properties": {
        "genres_include": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "genres_exclude": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "style_presets_include": {
          "type": "array",
          "items": {
            "type": "string",
            "pattern": "^[a-z0-9_]+$"
          }
        },
        "style_presets_exclude": {
          "type": "array",
          "items": {
            "type": "string",
            "pattern": "^[a-z0-9_]+$"
          }
        },
        "content_levels": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "audiences": {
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
        "era_modes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "tone_modes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      }
    },
    "QaCheck": {
      "type": "object",
      "title": "QaCheck",
      "additionalProperties": false,
      "properties": {
        "check": {
          "type": "string"
        },
        "expectation": {
          "type": "string"
        }
      },
      "required": [
        "check",
        "expectation"
      ]
    },
    "NamedGuideline": {
      "type": "object",
      "title": "NamedGuideline",
      "additionalProperties": false,
      "properties": {
        "name": {
          "type": "string"
        },
        "description": {
          "type": "string"
        }
      },
      "required": [
        "name",
        "description"
      ]
    },
    "RuleStatement": {
      "type": "object",
      "title": "RuleStatement",
      "additionalProperties": false,
      "properties": {
        "rule": {
          "type": "string"
        },
        "rationale": {
          "type": "string"
        }
      },
      "required": [
        "rule",
        "rationale"
      ]
    },
    "BaseAssetEnvelope": {
      "type": "object",
      "title": "BaseAssetEnvelope",
      "additionalProperties": false,
      "properties": {
        "metadata": {
          "$ref": "#/$defs/BaseMetadata"
        },
        "compatibility": {
          "$ref": "#/$defs/Compatibility"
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
            "$ref": "#/$defs/QaCheck"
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
        }
      },
      "required": [
        "metadata"
      ]
    }
  }
}
```
