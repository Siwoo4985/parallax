# Applying for OSS / research credits (Anthropic & OpenAI)

Parallax is unusually well-suited to model-provider credit programs because its
**core mechanism structurally requires calling multiple providers at once.** The
credits aren't a subsidy for a nice-to-have — they are load-bearing for the one
thing the project does. That's the honest, strong version of the pitch, and it's
the version to make.

> ⚠️ Program names, eligibility, and application flows change. Treat the links
> below as starting points and confirm current terms on each provider's site
> before applying. This doc is a playbook, not a guarantee.

## Why Parallax qualifies (the pitch, in their terms)

- **It showcases the models doing something genuinely useful and safety-relevant.**
  Hallucination detection and calibrated abstention are squarely in both
  companies' stated priorities. Parallax is a positive, on-mission demonstration.
- **It is provider-neutral and non-competitive.** Parallax is not a model, not a
  gateway reselling tokens, and not a benchmark that ranks one vendor over
  another. It puts them on a panel *together*. Neither program is being asked to
  fund a competitor.
- **Consumption scales with the mission, transparently.** The Divergence Atlas
  (see [ROADMAP.md](../ROADMAP.md)) — a public dataset of where frontier models
  disagree — is a research artifact whose value grows with usage, and every token
  spent is auditable in the ledgers.
- **It's real and running.** Working code, tests, CI, a formal protocol, and a
  public launch plan. Applications from live projects with traction beat
  applications from ideas.

## Where to apply (verify current details)

**Anthropic**
- Anthropic's startup/credits and "build with Claude" programs — check
  <https://www.anthropic.com/> and the Claude Developer Platform console for the
  current credits/startup offer.
- If Parallax's calibration work matures, Anthropic's external-research channels
  are a fit for the safety framing.

**OpenAI**
- OpenAI's researcher access / credits and startup programs — check
  <https://openai.com/> and the platform dashboard for the current offering.
- Framing to lead with: reliability/eval tooling that helps developers use models
  more safely.

**Both** also have general startup-program routes via major accelerators and
cloud marketplaces (AWS/Azure/GCP credits often bundle model credits) — worth a
parallel application.

## What to have ready before you apply

1. **A one-paragraph project summary** — the positioning sentence from
   [PROMOTION.md](PROMOTION.md) plus the safety framing above.
2. **A working demo link** — the repo, the README GIF, and ideally a hosted
   ledger example. "Try it in 60 seconds, no key" is a strong differentiator.
3. **A concrete usage/impact estimate** — "N claims/month across a K-model panel
   → ~X tokens," with the Divergence Atlas as the growth story. Providers fund
   trajectories, not vanity.
4. **Traction, if any** — stars, contributors, newsletter mentions, production
   users. Even early numbers help; attach them.
5. **A responsible-use note** — explicitly acknowledge the correlated-error
   limitation and that Parallax is a reliability aid, not a safety guarantee.
   Programs reward teams that understand their tool's limits.

## Sequencing

Apply *after* the launch has produced a little traction (a week or two post Show
HN), not before — a live repo with early stars and one or two contributors is a
materially stronger application than a cold one. Then let the content engine's
numbers strengthen renewal/expansion requests.

## The honest line to hold

Don't inflate. If a program asks for projected usage, give a real estimate and
show the math. The strongest thing about Parallax's case is that it's *true*:
this project cannot exist on a single provider, so multi-provider credits map
exactly onto what it's for. Lead with that and you don't need to embellish.
