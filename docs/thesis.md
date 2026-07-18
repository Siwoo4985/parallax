# Why Parallax exists

## The problem with a single model

A language model's confidence is nearly uncorrelated with its correctness in the
cases that hurt you most. A model that has hallucinated a citation states it with
the same fluent assurance as a fact it has seen ten thousand times. From the
outside — the only side you're on in production — a confident hallucination and a
confident truth are **indistinguishable**.

This is the core reason "just add a confidence threshold" doesn't work: you're
thresholding a number the model made up.

## The problem with a consensus of models

The popular fix is an ensemble: ask several models, take the majority, move on.
This helps, but it throws away the most valuable thing the ensemble produced.

When a majority-vote ensemble returns "3 of 5 said yes," it reports *yes* and
discards the *3-of-5*. But `5-of-5` and `3-of-5` are wildly different epistemic
situations, and collapsing them into a single answer destroys exactly the signal
you'd want a human to see. Worse, if the ensemble is all one provider — five
GPT-4o calls — the five "votes" are near-clones. You've paid five times for one
vantage point.

## Parallax's bet

**Disagreement between genuinely different models is the cheapest, earliest, most
reliable hallucination detector available, and almost everyone throws it away.**

So Parallax is built around three commitments:

1. **Diversity of vantage point is the product.** Claude, GPT, and an
   open-weights model fail differently because they were trained differently. The
   value of the panel is proportional to how *un*correlated its members are —
   which is why cross-provider is a design requirement, not a feature.

2. **Disagreement is measured, not hidden.** The divergence index is a
   first-class output. The headline of a Parallax run is not the answer; it's
   *the list of claims the models quietly disagreed on*. Those are the claims
   worth a human's scarce attention.

3. **Abstention is a valid, first-class answer.** Most systems are structurally
   incapable of saying "I don't know — a person should look at this." Parallax
   can `ESCALATE`, and in high-stakes settings that is the single most valuable
   thing it does.

## The honest limitation: correlated error

Panels fail when models are wrong *the same way* — shared training data, shared
internet myths, shared blind spots. Parallax cannot detect an error every
panelist makes. This is not a bug to be patched; it is a fundamental property of
consensus methods, and pretending otherwise would be the real failure.

Our only defense is honest: maximize panel diversity (providers, model families,
open vs closed, and — on the roadmap — retrieval-grounded panelists that reason
from *different evidence*, not just different weights), and never let Parallax's
confidence exceed what genuine agreement warrants. A system that knows the shape
of its own blind spot is worth more than one that claims not to have one.

## Where this goes

If disagreement is signal, then a running ledger of *where frontier models
systematically diverge* is a public good: a live map of the contested frontier of
machine knowledge. That map — not any single answer — is the long-term artifact
Parallax is trying to build. See [ROADMAP.md](../ROADMAP.md).
