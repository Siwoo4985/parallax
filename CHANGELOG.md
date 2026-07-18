# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project aims to
follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

See [ROADMAP.md](ROADMAP.md) for what's next.

## [0.1.0] — 2026-07-18

Initial public release.

### Added
- The Parallax Protocol v0.1: decompose → attest → score → cross-examine →
  adjudicate → provenance ledger.
- Confidence-weighted **divergence index** (normalized entropy) and **calibrated
  confidence**.
- `ACCEPT` / `REJECT` / `ABSTAIN` / `ESCALATE` adjudication with a transparent,
  configurable `Policy`.
- Cross-provider panel: `AnthropicProvider`, `OpenAIProvider` (+ any
  OpenAI-compatible endpoint via `base_url`), and a deterministic `MockProvider`.
- `parallax verify` CLI with human-readable and `--json` ledger output; non-zero
  exit on escalation for use as a guardrail.
- Zero-dependency core; full offline test suite on the mock panel; CI across
  Python 3.10–3.13.
