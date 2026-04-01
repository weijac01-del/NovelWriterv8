# Fixtures policy

`golden_path_demo.json` is a **demo-only narrative seed** for showcase-style Golden Path coverage.

- It is intentionally story-specific and should not be treated as generic runtime truth.
- Contract/default behavior tests should prefer minimal or purpose-built inputs.
- If a test relies on product invariants rather than demo storytelling context, use dedicated in-test builders.
