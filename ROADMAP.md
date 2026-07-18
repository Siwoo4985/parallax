# Roadmap

Parallax is v0.1. The core protocol and engine are here, tested, and offline-
runnable. This roadmap is deliberately public so contributors can grab whole
chunks. Nothing here is promised by a date; it's an ordered statement of intent.

## v0.1 — Foundation ✅ (shipped)

- [x] The Parallax Protocol v0.1 (decompose → attest → score → cross-examine → adjudicate → ledger)
- [x] Confidence-weighted divergence index + calibrated confidence
- [x] Cross-provider panel (Anthropic, OpenAI, any OpenAI-compatible endpoint)
- [x] Deterministic mock panel — zero-dependency, offline, CI-friendly
- [x] `parallax verify` CLI with JSON ledger output
- [x] Test suite + CI on the mock panel (no keys, no cost)

## v0.2 — Grounding & quality

- [ ] **Retrieval-grounded panelists** — a panelist that must cite retrieved
      evidence, so divergence can come from *different evidence*, not just
      different weights (directly attacks the correlated-error blind spot).
- [ ] **LLM-assisted decomposition** as a first-class, optional decomposer.
- [ ] **Semantic divergence** — embedding-based scoring for free-form answers,
      not just support/refute/uncertain.
- [ ] Async engine (`asyncio`) alongside the threaded one for high-throughput use.
- [ ] Cost & token accounting in the ledger.

## v0.3 — Calibration & evaluation

- [ ] **Calibration harness** — measure Parallax's confidence against ground
      truth on public benchmarks (TruthfulQA, FEVER, SimpleQA) and publish
      reliability diagrams.
- [ ] **Panel diversity metric** — quantify how correlated a panel's members are,
      and warn when a panel is effectively one vantage point.
- [ ] Pluggable adjudication strategies (Bayesian, cost-sensitive, learned).

## v0.4 — Integration surface

- [ ] Framework adapters: LangChain / LlamaIndex tool, guardrail hook.
- [ ] OpenTelemetry export of ledgers.
- [ ] A tiny web viewer for ledgers (the "disagreement map").

## The North Star — the Divergence Atlas

A continuously updated, public dataset of **where frontier models systematically
disagree**, built from opt-in anonymized ledgers. A live map of the contested
frontier of machine knowledge — useful to researchers, model builders, and
anyone deciding how much to trust an answer. This is the artifact Parallax is
ultimately for; everything above is scaffolding toward it.

## How to help

Pick any unchecked box and open an issue to claim it, or bring your own idea.
Provider adapters, adversarial test cases, and calibration data are the highest-
leverage contributions right now. See [CONTRIBUTING.md](CONTRIBUTING.md).
