# LitBank entity manifest, 100 works

This artifact packages a deterministic manifest for the LitBank `entities/brat` layer across the 100 works listed in the repository README.

## What is included
- Full 100-work manifest
- Candidate raw GitHub URL for each entity annotation file
- One known slug override discovered during live repo validation:
  - `2489` → `moby_dick`

## Live validations completed in this pass
- `1023_bleak_house_brat.ann`
- `514_little_women_brat.ann`
- `24_o_pioneers_brat.ann`
- `1206_the_flying_u_ranch_brat.ann`
- `2489_moby_dick_brat.ann` inferred from live repo search path, then encoded as override

## Limits
The connector used here exposes single-file fetches cleanly, but not a repo-wide raw download. That made a true one-pass full extraction impractical inside this conversation. This manifest is the deterministic handoff artifact needed to continue the extraction without guessing filenames.

## Related pilot artifact
- `litbank_pilot_entity_extract_1023_bleak_house_sample.json`
