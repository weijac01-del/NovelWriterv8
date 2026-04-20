# Subtype Collision Map — Fifth Corrective Pass

## Strongest Same-Subtype Pair

| Pair | Shared Opener Fields | Shared Logic Fields |
|------|---------------------|---------------------|
| SLX-INST-AFTERSHOCK-TRIAGE-V1 / SLX-TRNS-AFTERSHOCK-TRIAGE-V1 | 1 | 0 |

## Interpretation

With the coprime index distribution `(family_idx * 7 + subtype_idx * 3) % 20`, every record sharing a subtype across families is guaranteed a different structural slot. The maximum observed same-subtype opener collision is 1 field out of 8 tracked, confirming no systematic cross-family slot substitution remains.

## Prior Pass Comparison

| Pass | Strongest Same-Subtype Shared Openers | Pattern |
|------|---------------------------------------|---------|
| PR #27 (inherited) | 8/8 | identical sentence shells with family terms swapped |
| Fourth corrective (e1c0d58) | 0/8 | unique opener prefixes masking identical post-lead logic |
| Fifth corrective (current) | 1/8 | genuinely different sentence architectures per record |

## Eliminated Patterns

- `[subtype] under/through/against [family mechanic]:` — eliminated (0 occurrences as field-opening label)
- Cross-family sentence shells with family-specific inserts — eliminated
- Shared subtype-level baseline/repair templates — eliminated

## Named Exemplar Verification

### domestic_private urgent-instruction vs public_urban urgent-instruction

These records now use completely different angles:
- DOMP: fighting past the domestic register—people in kitchens resist military-style orders
- URBN: words compete with traffic, get overheard by strangers, risk becoming viral clips

No shared sentence architecture, no shared closer, no shared field-assembly recipe.

### domestic_private urgent-instruction vs domestic_private public-masking

These records now use completely different angles:
- DOMP urgent-instruction: register resistance—domesticity contradicts emergency
- DOMP public-masking: embedded deception—normalcy woven from real domesticity as infrastructure

No family-first chassis with subtype text swapped in.
