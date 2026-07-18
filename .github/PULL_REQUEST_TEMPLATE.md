## What & why

<!-- What does this change, and what problem does it solve? Explain the *why*. -->

## Checklist

- [ ] `ruff check .` is clean
- [ ] `python -m pytest -q` passes (offline, on the mock panel)
- [ ] New behavior has a test that runs without API keys
- [ ] No provider SDK is imported at module top level (core stays zero-dependency)
- [ ] The shared attestation prompt was **not** altered (unless that *is* the change, with rationale)
- [ ] Docs/CHANGELOG updated if user-facing

## Notes for reviewers

<!-- Anything non-obvious, trade-offs considered, follow-ups deferred. -->
