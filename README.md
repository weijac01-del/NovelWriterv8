# NovelWriter

NovelWriter is a governed, document-first writing system.

## Product model (canonical summary)

- **Blueprint defines the book.**
- **Planning Studio operationalizes the book.**
- **Writing Studio writes the book.**

Surface ownership is strict:
- Blueprint Sections are edited only in **Blueprint**.
- Planning Documents are edited only in **Planning Studio**.
- Chapter prose is edited only in **Writing Studio**.
- Blueprint and Planning materials may appear in Writing Studio only as read-only reference.

## Documentation authority stack

1. `docs/architecture/README.md` — controlling architecture canon index
2. `docs/CURRENT_STATE.md` — authoritative current implementation truth
3. `docs/ACTIVE_ISSUES.md` — authoritative open issue ledger
4. `docs/status/DOC_IMPACT.yaml` — receipt path only when a pass has no current-state or active-issues impact

Historical and audit docs are background-only context and are non-authoritative for current product truth.

Do not create parallel truth systems. Resolve implementation/documentation impact in the authority stack above.
