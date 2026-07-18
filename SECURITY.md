# Security Policy

## Reporting a vulnerability

Please report security issues **privately** via GitHub's
[private vulnerability reporting](https://github.com/Siwoo4985/parallax/security/advisories/new)
rather than a public issue. We aim to acknowledge reports within a few days.

## Scope notes specific to Parallax

- **API keys.** Parallax reads provider keys from environment variables and
  never logs them. The provenance ledger stores model *outputs*, not
  credentials. Still: treat ledgers as you would the prompts and responses they
  contain, and never commit a `.env`.

- **Ledger contents.** A ledger contains the full task, every claim, and every
  model rationale. If your tasks contain sensitive data, the ledger does too —
  store and share it accordingly.

- **Not a security control by itself.** Parallax lowers the odds of acting on a
  confident hallucination; it is not a guarantee of correctness. Do not use an
  `ACCEPT` as the sole gate on a safety-critical action. See the correlated-error
  discussion in [docs/thesis.md](docs/thesis.md).
