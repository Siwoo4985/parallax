# Parallax

**A disagreement engine for LLMs.**

> Parallax (n.) — the way an object's apparent position shifts when viewed from
> two different vantage points. Astronomers use it to measure the true distance
> to a star. Parallax uses it to measure the true reliability of an answer.

[![CI](https://github.com/Siwoo4985/parallax/actions/workflows/ci.yml/badge.svg)](https://github.com/Siwoo4985/parallax/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Protocol v0.1](https://img.shields.io/badge/protocol-v0.1-6f42c1.svg)](docs/PROTOCOL.md)

---

## The thesis

Every "put several models in a room" tool tries to squeeze them into **one
consensus answer**. Parallax does the opposite.

**When frontier models from _different providers_ disagree about a claim, that
disagreement is the single most useful early-warning signal you have** for
hallucination, ambiguity, missing context, or a genuinely open question. A lone
model that's confidently wrong looks exactly like a lone model that's confidently
right. A *panel* that splits does not.

So Parallax doesn't hide the disagreement — it **measures** it, tries to
**resolve** it through structured cross-examination, and when it can't, it
**abstains and escalates to a human** instead of averaging two wrong answers into
a plausible-sounding third one. Every run emits a **provenance ledger**: for each
atomic claim, who attested what, how far apart they were, and why Parallax
decided the way it did.

It's not a consensus engine. **It's an uncertainty engine.**

## Why cross-provider

The signal only works if the vantage points are genuinely different. Two GPT-4o
calls at `temperature=0` are the *same* vantage point. Claude, GPT, and an
open-weights model on Groq are three different ones — different training data,
different failure modes, different biases. Parallax is built to put them on the
same panel, which is exactly why it benefits from both the
[Anthropic](https://www.anthropic.com/) and [OpenAI](https://openai.com/) SDKs as
first-class citizens, plus any OpenAI-compatible endpoint (Groq, Together,
OpenRouter, vLLM, Ollama) for open models.

## Install

```bash
pip install parallax-llm                 # core, zero dependencies, runs offline
pip install "parallax-llm[all]"          # + anthropic + openai SDKs
```

## 60-second demo (no API key needed)

Parallax ships with a deterministic **mock panel** so you can watch the protocol
work before spending a token:

```bash
parallax verify "The Great Wall of China is visible from the Moon with the naked eye."
```

```
Task: The Great Wall of China is visible from the Moon with the naked eye.
Panel: mock:mock-optimist, mock:mock-skeptic, mock:mock-centrist
Protocol v0.1 · mean confidence 0.00
----------------------------------------------------------------
! ESCALATE  [support]  conf=0.00  divergence=1.00
    claim: The Great Wall of China is visible from the Moon with the naked eye.
      · mock:mock-optimist (r0) uncertain @ 0.70
      · mock:mock-skeptic  (r0) refute    @ 0.67
      · mock:mock-centrist (r0) support   @ 0.70
      >> models conflict — human review required
```

The mock panel is deterministic, so you'll see exactly this. The command exits
non-zero because a claim needs a human — handy as a CI/agent guardrail.

Point it at real models by exporting keys — the panel assembles itself:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
export OPENAI_API_KEY=sk-...
parallax verify "The 2008 financial crisis was primarily caused by subprime mortgage defaults."
```

## Use it as a library

```python
from parallax import Parallax, Panel, Policy
from parallax.providers import AnthropicProvider, OpenAIProvider

panel = Panel([
    AnthropicProvider("claude-sonnet-5"),
    OpenAIProvider("gpt-4o"),
    OpenAIProvider("llama-3.3-70b", base_url="https://api.groq.com/openai/v1",
                   family="groq"),                 # an open model, same panel
])

# Abstain unless the panel is aligned AND calibrated confidence clears 0.7.
engine = Parallax(panel, Policy(tau_low=0.3, tau_high=0.7, c_min=0.7))

ledger = engine.run(
    "Aspartame is classified by the WHO as a probable human carcinogen."
)

for r in ledger.results:
    print(r.decision.value, f"{r.confidence:.2f}", f"Δ={r.divergence:.2f}", r.claim.text)

# The headline output: where the models split.
for r in ledger.contested_claims:
    print("CONTESTED:", r.claim.text)

# Keep the receipts.
import json; print(json.dumps(ledger.to_dict(), indent=2))
```

## How it works

```
task
  │
  ▼
┌──────────────┐   atomic, independently
│  DECOMPOSE   │   checkable claims
└──────┬───────┘
       ▼
┌──────────────┐   every provider answers each claim in parallel:
│  ATTEST (r0) │   { verdict, confidence, rationale }
└──────┬───────┘
       ▼
┌──────────────┐   confidence-weighted entropy over verdicts
│   SCORE Δ    │   → divergence index in [0, 1]
└──────┬───────┘
       ▼
   split? ──yes──►┌──────────────────┐   show each model the anonymized
       │          │ CROSS-EXAMINE(r1)│   dissent; let it revise
       no         └────────┬─────────┘
       │                   ▼
       ▼          (re-score)
┌──────────────┐
│  ADJUDICATE  │  accept · reject · abstain · escalate-to-human
└──────┬───────┘
       ▼
  PROVENANCE LEDGER  (the answer + its receipts)
```

The decision rule is small and transparent by design — in high-stakes use you
must be able to explain *why* a claim was accepted or escalated. See
[`docs/PROTOCOL.md`](docs/PROTOCOL.md) for the formal spec and
[`docs/thesis.md`](docs/thesis.md) for the "why".

## What it's for

- **Guardrails for agents** — gate an autonomous action on a Parallax `ACCEPT`;
  a non-zero CLI exit code means "a human needs to look at this."
- **Fact-checking & research** — surface the claims your models *quietly
  disagree on*, which are exactly the ones worth a human's time.
- **High-stakes drafting** (medical, legal, finance) — never ship a claim the
  panel couldn't agree on without a person signing off.
- **Model evaluation** — a running ledger of where providers systematically
  diverge is a dataset in itself.

## Project status

Parallax is **v0.1, alpha** — the protocol and core engine are here and tested,
and the roadmap is public. This is a young project looking for contributors,
adversarial test cases, and provider adapters. See
[`ROADMAP.md`](ROADMAP.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

[Apache-2.0](LICENSE).
