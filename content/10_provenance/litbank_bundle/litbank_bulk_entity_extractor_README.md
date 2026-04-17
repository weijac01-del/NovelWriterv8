# LitBank bulk entity extractor

This script is the practical next step after the LitBank manifest and pilot extract.

## What it does

It reads the `litbank_entities_manifest_100works.json` manifest, downloads each LitBank entity-layer BRAT file from GitHub, parses text-bound entity annotations, normalizes them into `EntityMention`-style records, and writes combined output files.

## Required inputs

- `litbank_entities_manifest_100works.json`

## Outputs

Inside the output directory, the script writes:

- `litbank_entities_combined.json`
- `litbank_entities_combined.jsonl`
- `litbank_entities_combined.csv`
- `litbank_entities_per_work_summary.json`
- `litbank_entities_failures.json`
- `litbank_entities_extraction_report.json`

## Example

```bash
pip install requests

python litbank_bulk_entity_extractor.py   --manifest litbank_entities_manifest_100works.json   --outdir litbank_entity_extraction_output
```

## Notes

- This script requires normal internet access.
- It is intentionally limited to the LitBank entity layer.
- It skips non-text-bound BRAT rows automatically.
- It preserves work-level provenance and source status from the manifest.
