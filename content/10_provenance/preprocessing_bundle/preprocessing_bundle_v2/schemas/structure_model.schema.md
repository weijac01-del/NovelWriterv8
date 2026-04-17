# Structure model schema

Required top-level keys:
- id
- label
- type
- description
- blueprint_targets
- planning_targets
- source_refs

For stage-based models:
- stages[]

Each stage should include:
- id
- label
- prompt

For plot-family models:
- families[]
- meta_plot_phases[]
