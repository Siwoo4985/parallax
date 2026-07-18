# Parallax — Launch & Growth Plan

This is the go-to-market plan for an open-source developer tool. The strategy is
built around one insight: **Parallax's own mechanism produces its own marketing.**
Every run generates a "here's where Claude and GPT disagree" artifact, and that
artifact is inherently interesting. We don't market the library; we publish the
disagreements and let the library ride along.

---

## 0. Positioning (the one sentence)

> **Parallax is a disagreement engine for LLMs: when Claude and GPT quietly
> disagree, that's the signal — and it's the one every other multi-model tool
> throws away.**

Everything below reinforces that single, contrarian, memorable claim. Contrarian
+ true is the most shareable combination in developer marketing.

---

## 1. Pre-launch (before any announcement)

A launch fails if the repo looks empty when the crowd arrives. Ship these first
(all present in this repo):

- [x] Working code, tests green, CI badge live.
- [x] A README that states the thesis in the first screen and shows real output.
- [x] `docs/PROTOCOL.md` and `docs/thesis.md` — proof this is an idea, not a wrapper.
- [x] Zero-dependency, no-API-key demo so anyone can `pip install` and run in 60s.
- [ ] **A 20-second terminal GIF** of `parallax verify` escalating a contested
      claim. This is the single highest-ROI asset — it goes in the README, the
      tweet, and the HN post.
- [ ] A one-paragraph "why" pinned as the repo description and social preview image.
- [ ] 3–5 "good first issue" tickets so arrivals have somewhere to land.

**The signature content piece** — write this before launch, publish it *as* the
launch:

> ### "We asked Claude and GPT the same 1,000 questions. Here's where they disagree — and why that's the most useful dataset in AI."

A short post + a public ledger dump. Findings like "the models agree 94% of the
time, but the 6% where they split contains 70% of the factual errors" are the
kind of concrete, counterintuitive numbers that get shared. The post sells the
idea; the repo is the call to action at the bottom.

---

## 2. Launch week (sequenced, not simultaneous)

Order matters — each channel warms up the next.

**Day 1 — Show HN.** Title: *"Show HN: Parallax – a disagreement engine for
LLMs (treats model disagreement as the signal)."* Post early US morning. First
comment from the author: the thesis in three sentences + the honest limitation
(correlated error). *Leading with the limitation earns credibility and preempts
the top critical comment.* Be present all day to answer.

**Day 2 — r/LocalLLaMA and r/MachineLearning.** LocalLLaMA loves that open models
sit on the same panel as Claude/GPT — lead with that. Frame as a tool + an
open question ("what's the best way to measure panel diversity?"), not an ad.

**Day 3 — X/Twitter thread.** The GIF + the 1,000-questions findings as a
6-tweet thread, one surprising number per tweet. Tag no one; let it stand on the
data. Cross-post to the AI-engineering corners of LinkedIn.

**Day 4 — dev.io / Hashnode long-form** cross-post of the signature piece with
the code walkthrough, for SEO longevity.

**Day 5 — Newsletters.** Submit to *TLDR AI*, *Ben's Bites*, *Latent Space*,
*Last Week in AI*, *Python Weekly*. They run on tips; send a two-line pitch + the
GIF.

**Anti-pattern to avoid:** blasting all channels on the same day. Staggering lets
you fold "the top HN question was X" into the Reddit post, which reads as
momentum rather than spam.

---

## 3. The content engine (weeks 2–12)

Parallax generates evergreen content by *running*. A cheap cron job + a blog:

- **"Divergence of the week"** — one juicy claim the models split on, with the
  ledger. Screenshotable, recurring, low-effort, compounding.
- **Model-release reactions** — when a new frontier model ships, publish "how
  much does it agree with the incumbents?" within 48 hours. Free traffic on
  someone else's launch.
- **Calibration report** — once the v0.3 harness lands, publish reliability
  diagrams vs. TruthfulQA/FEVER. This is the piece that gets cited.

Each post ends with the same CTA: `pip install parallax-llm` and a good-first-issue.

---

## 4. Community & contributor flywheel

Stars are vanity; contributors are survival.

- **Provider adapters are the recruiting funnel.** "Add your favorite model as a
  vantage point" is a perfectly scoped first PR. Keep the adapter template in
  CONTRIBUTING.md pristine and label adapter issues `good first issue`.
- Respond to every issue/PR within 24h during launch month. Early responsiveness
  is what converts a drive-by star into a repeat contributor.
- Add a `CONTRIBUTORS` shout-out and an all-contributors bot.
- Open a **GitHub Discussions** "Panels" board where people share interesting
  divergences — user-generated content that doubles as testimonials.

---

## 5. Standards & credibility plays (slow, high-value)

- Publish the **Parallax Protocol** as a stable, versioned spec others can
  implement. Owning a small standard is worth more than owning one library.
- Submit a **workshop paper / arXiv note** on confidence-weighted divergence vs.
  majority voting for hallucination detection. Academic citation is durable
  distribution.
- Talk proposals: PyData, local Python/AI meetups, an "AI reliability" track.

---

## 6. Metrics (what we actually watch)

| Horizon   | Signal that matters                          | Vanity metric to ignore |
|-----------|----------------------------------------------|-------------------------|
| Launch    | HN front page + time-on-repo, not raw stars  | one-day star spike      |
| Month 1   | # external contributors, # provider adapters | Twitter impressions     |
| Quarter 1 | production users citing it, newsletter picks | total stars             |
| Year 1    | Protocol implemented by someone else         | GitHub trending badge   |

The honest goal for a young project isn't a star count — it's **five external
contributors and one team using it in production.** Those two things mean it's
alive; everything else is noise.

---

## 7. Tone rules (non-negotiable)

- **Lead with the limitation.** The correlated-error blind spot goes in the
  README, the HN post, and the paper. Credibility compounds; hype evaporates.
- **Never fake output.** Every screenshot is a real run. One fabricated demo
  discovered ends the project's credibility.
- **No growth-hacking the disagreement data.** We publish what the models
  actually said. The moment the data is curated for drama, the signal is dead.
