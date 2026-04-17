# Blueprint section template schema

Required top-level keys:
- id
- label
- surface
- purpose
- description
- status_model
- default_editor_mode
- field_groups
- optional_scaffolds
- source_refs

## field_groups[]
Each field group should include:
- id
- label
- fields

## fields[]
Each field should include:
- id
- label
- type
- required

Optional:
- help_text
- options
- placeholder
- prompt
- scaffold_visibility
