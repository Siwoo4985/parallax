# The Parallax Protocol — v0.1

This document specifies the Parallax Protocol: a deterministic procedure for
turning a natural-language task and a panel of language models into a set of
**adjudicated claims** with **calibrated confidence** and a full **provenance
ledger**.

The protocol is intentionally simple and inspectable. Nothing here is a learned
black box; every number can be recomputed by hand from the ledger.

## 1. Definitions

- **Claim** `k` — an atomic, independently checkable proposition.
- **Panelist** `m` — a single model behind a provider adapter.
- **Panel** `M = {m₁ … m_n}` — a set of panelists, `n ≥ 1`. A panel is
  *diverse* if its panelists differ in provider/training; diversity is what
  makes divergence informative rather than redundant.
- **Attestation** `a = (verdict, confidence, rationale)` — one panelist's answer
  about one claim. `verdict ∈ {support, refute, uncertain}`,
  `confidence ∈ [0, 1]`.

## 2. Stages

### 2.1 Decompose

The task `T` is split into an ordered list of claims `K = [k₁ … k_j]`. The
reference implementation ships a dependency-free heuristic splitter; any
`Callable[[str], list[str]]` (including an LLM-backed one) may be substituted.
A task with no separable structure is a single claim.

### 2.2 Attest (round 0)

Every panelist `m ∈ M` is queried **independently and in parallel** about each
claim `k`, using an *identical* system prompt across providers (see
`ATTESTATION_SYSTEM_PROMPT`). Prompt identity is a hard requirement: divergence
must reflect the models, not prompt drift between adapters.

A panelist that errors or times out contributes an `uncertain @ 0.0`
attestation and the failure is recorded. The run never dies on one bad vendor.

### 2.3 Score

For a claim's attestations `A_k`, define the **confidence mass** of each verdict
`v`:

```
mass(v) = Σ_{a ∈ A_k, verdict(a)=v} max(confidence(a), ε)          ε = 1e-3
```

Let `p(v) = mass(v) / Σ_v mass(v)`. The **divergence index** is the normalized
Shannon entropy over the three verdicts:

```
d = ( −Σ_v p(v)·ln p(v) ) / ln 3        ∈ [0, 1]
```

`d = 0` ⇔ unanimous (including unanimous *uncertainty*); `d = 1` ⇔ perfect
three-way split. Confidence weighting means a timid dissent moves `d` less than
a confident one.

The **majority verdict** `v* = argmax_v mass(v)`. The **calibrated confidence**
is

```
C = conf(v*) · (1 − d)
```

where `conf(v*)` is the mean self-reported confidence of the panelists who chose
`v*`. `C` is Parallax's number, not any single model's, and is by construction
never higher than the majority's mean confidence.

### 2.4 Cross-examine (round 1, conditional)

If `τ_low < d < τ_high` the claim is *contested but not hopeless*. Each panelist
is re-queried once, now shown the **anonymized** rationales of the round-0
panel, and may revise its verdict. The protocol re-scores using the round-1
attestations; round-0 attestations remain in the ledger. Cross-examination is
capped (`max_rounds`, default 1) to bound cost and prevent herd collapse.

### 2.5 Adjudicate

Given the (possibly re-scored) report and policy `(τ_low, τ_high, c_min)`:

| Condition                                             | Decision   |
|-------------------------------------------------------|------------|
| `v* = uncertain`                                      | `ABSTAIN`  |
| `d ≥ τ_high`                                          | `ESCALATE` |
| `d ≤ τ_low` and `C ≥ c_min` and `v* = support`        | `ACCEPT`   |
| `d ≤ τ_low` and `C ≥ c_min` and `v* = refute`         | `REJECT`   |
| otherwise                                             | `ABSTAIN`  |

`ESCALATE` = abstain **and** flag for a human. The distinction matters: an
abstention is "we couldn't reach the bar"; an escalation is "the models actively
conflict — a person must decide."

Default policy: `τ_low = 0.35`, `τ_high = 0.75`, `c_min = 0.60`.

### 2.6 Ledger

The run emits a `ProvenanceLedger`: task, panel roster, protocol version, and
for every claim the full attestation set (all rounds), the divergence index, the
calibrated confidence, the decision, and the policy label that produced it. The
ledger is JSON-serializable and is the artifact of record.

## 3. Guarantees & non-goals

**Guarantees**

- Determinism given fixed attestations: scoring and adjudication are pure
  functions. Two people with the same ledger compute the same decisions.
- Monotonic humility: `C ≤ min over v* panelists' confidence · (1 − d)`;
  disagreement can only *lower* Parallax's confidence.
- Liveness under partial failure: a panel of `n` degrades to `n − f` panelists
  when `f` fail, never to an exception.

**Non-goals**

- Parallax does not claim to find truth. It finds *agreement* and *disagreement*
  among models, and treats unresolved disagreement as a reason to defer to a
  human. Correlated error (all models wrong the same way) is a known blind spot,
  addressed only by panel diversity — see [thesis.md](thesis.md).

## 4. Versioning

The protocol is versioned independently of the package. Changes to scoring or
adjudication that alter decisions bump the protocol version, which is stamped
into every ledger for reproducibility.
