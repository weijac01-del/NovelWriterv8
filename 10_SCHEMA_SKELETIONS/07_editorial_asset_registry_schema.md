# editorial_asset_registry.schema.json

**Proposed repo path:** `03_PIPELINE/schemas/editorial_asset_registry.schema.json`

**Purpose:** Registry schema for discoverable editorial intelligence assets.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "editorial_asset_registry.schema.json",
  "title": "editorial_asset_registry",
  "description": "Registry schema for discoverable editorial intelligence assets.",
  "type": "object",
  "additionalProperties": false,
  "properties": {
    "id": {
      "type": "string",
      "pattern": "^[A-Z0-9]+(?:-[A-Z0-9]+)*$"
    },
    "type": {
      "type": "string",
      "const": "editorial_asset_registry"
    },
    "status": {
      "type": "string",
      "enum": [
        "draft",
        "active",
        "locked",
        "superseded",
        "archived"
      ]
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
    "entries": {
      "type": "array",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "id": {
            "type": "string",
            "pattern": "^[A-Z0-9]+(?:-[A-Z0-9]+)*$"
          },
          "name": {
            "type": "string"
          },
          "asset_type": {
            "type": "string",
            "enum": [
              "scene_lexicon_pack",
              "diction_pack",
              "editorial_rule_pack",
              "voice_pack",
              "phrase_pattern_pack"
            ]
          },
          "schema_path": {
            "type": "string"
          },
          "asset_path": {
            "type": "string"
          },
          "status": {
            "type": "string",
            "enum": [
              "draft",
              "active",
              "locked",
              "superseded",
              "archived"
            ]
          },
          "version": {
            "type": "string",
            "pattern": "^v\\d+\\.\\d+$"
          },
          "description": {
            "type": "string"
          },
          "tags": {
            "type": "array",
            "items": {
              "type": "string"
            }
          },
          "compatible_genres": {
            "type": "array",
            "items": {
              "type": "string"
            }
          },
          "compatible_style_presets": {
            "type": "array",
            "items": {
              "type": "string",
              "pattern": "^[a-z0-9_]+$"
            }
          },
          "forward_compat_notes": {
            "type": "string"
          }
        },
        "required": [
          "id",
          "name",
          "asset_type",
          "schema_path",
          "asset_path",
          "status",
          "version",
          "description"
        ]
      }
    }
  },
  "required": [
    "id",
    "type",
    "status",
    "version",
    "created",
    "updated",
    "entries"
  ]
}
```
