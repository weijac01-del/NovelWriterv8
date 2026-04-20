# Family Collision Map — Fifth Corrective Pass

## Strongest Same-Family Pair

| Pair | Shared Opener Fields | Shared Logic Fields |
|------|---------------------|---------------------|
| SLX-CERM-PREVIOLENCE-HUSH-V1 / SLX-CERM-SURVEILLANCE-HANDOFF-V1 | 1 | 0 |

## Interpretation

With the coprime index distribution `(family_idx * 7 + subtype_idx * 3) % 20`, every record within a single family is guaranteed a different structural slot from its siblings. The maximum observed same-family opener collision is 1 field out of 8 tracked, indicating no systematic family-chassis reuse remains.

## Prior Pass Comparison

| Pass | Strongest Same-Family Shared Openers | Pattern |
|------|--------------------------------------|---------|
| PR #27 (inherited) | 8/8 | family-first chassis with subtype variable swapped |
| Fourth corrective (e1c0d58) | 0/8 | unique opener prefixes masking slot-substituted bodies |
| Fifth corrective (current) | 1/8 | genuinely different sentence architectures per record |

## Eliminated Patterns

- `[family mechanic] [note\|warning\|pressure\|angle\|test] on/for [subtype]:` — eliminated (0 occurrences)
- Family-first prose chassis with subtype obligations swapped — eliminated
- Shared family-level closers across subtypes — eliminated
