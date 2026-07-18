# Architecture

Parallax is a small, layered library. Each layer depends only on the ones below
it, and the bottom layer has **zero third-party dependencies** so the core
installs and runs anywhere.

```
                    ┌───────────────────────────┐
   user-facing      │  cli.py   ·   engine.py    │   Parallax(), `parallax verify`
                    └─────────────┬─────────────┘
                                  │
   protocol         ┌────────────┴─────────────┐
   stages           │ decompose · panel ·       │
                    │ divergence · adjudicate   │
                    └─────────────┬─────────────┘
                                  │
   providers        ┌────────────┴─────────────┐
                    │ base · mock · anthropic · │   lazy SDK imports
                    │ openai · _parse           │
                    └─────────────┬─────────────┘
                                  │
   contract         ┌────────────┴─────────────┐
                    │ types.py                  │   stdlib only, JSON-serializable
                    └───────────────────────────┘
```

## Design rules

- **The type layer is the contract.** `types.py` imports nothing but the
  standard library. Providers, scoring, and policy are all written against these
  dataclasses, which keeps them swappable.

- **Providers hide everything model-specific.** Auth, retries, and the ugly job
  of coaxing valid JSON out of a model live behind `Provider.attest()`. The
  engine never imports `anthropic` or `openai`; provider SDKs are imported
  lazily so `pip install parallax-llm` pulls in nothing.

- **The prompt lives with the protocol, not the adapter.** Every panelist gets
  the *same* `ATTESTATION_SYSTEM_PROMPT`. If each adapter phrased the ask
  differently, divergence would measure prompt drift instead of model
  disagreement.

- **Scoring and adjudication are pure functions.** `divergence.score()` and
  `adjudicate()` take data and return data — no I/O, no clock, no randomness.
  That's what makes a ledger reproducible and the tests fast and deterministic.

- **Failure is data.** A provider that throws becomes an `uncertain @ 0.0`
  attestation with the error in its rationale. One flaky vendor lowers
  confidence; it never crashes a run.

## Concurrency

`Panel.attest()` fans out across panelists with a `ThreadPoolExecutor` (provider
SDKs are I/O-bound HTTP clients, so threads are the right tool and keep the core
free of async plumbing). Results are re-sorted into panel order so ledgers are
stable regardless of which model answered first.

## Extending Parallax

- **New provider?** Subclass `Provider`, implement `attest()`, reuse
  `build_user_prompt()` and `parse_attestation()`. See
  [CONTRIBUTING.md](../CONTRIBUTING.md).
- **Different decomposition?** Pass `decomposer=` to `Parallax(...)`.
- **Different decision policy?** Construct a `Policy(...)`, or replace the
  adjudication call for fully custom logic.
- **New scoring?** `divergence.score()` is one pure function; alternatives
  (e.g. embedding-based semantic divergence) slot in behind the same
  `DivergenceReport`.
