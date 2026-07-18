---
name: New provider adapter
about: Propose or claim a new model provider as a panelist
title: "[provider] add <vendor>"
labels: good first issue, provider
---

**Provider / model(s)**
Which vendor and model(s) you want to add as a vantage point.

**SDK**
Package name and whether it's OpenAI-compatible (if so, `OpenAIProvider` with a
`base_url` may already work — try that first!).

**Why it adds diversity**
One line: how does this model fail *differently* from Claude/GPT? That's what
makes it worth a panel seat.

**Checklist** (see [CONTRIBUTING.md](../../CONTRIBUTING.md))
- [ ] Lazy SDK import (core stays zero-dependency)
- [ ] Reuses `ATTESTATION_SYSTEM_PROMPT` and `parse_attestation`
- [ ] Never raises on a bad response
- [ ] Test with an injected fake `client`
