# Limits: what is real in this repo, and what is not

The README makes the claims. This file says what backs each one, what is missing,
and which numbers the code here can and cannot reproduce.

## What is real

From my own experiment records, as the README states them:

- **A 41% drop-off at identity verification**, from a Mixpanel funnel read by
  cohort.
- **An A/B test with 100 users per variant**, random assignment at sign-up.
- **Activation 34% to 46%**, a +12 point lift, relative +35.3%.
- **Two-sided p = 0.083**, significant at 90% and not at 95%.
- **One of two end-to-end experiments** I ran that year. That is my own account of
  the year's work: nothing in this repository lets a reader check how many other
  experiments ran, or who owned them.

## What is not here

- **No Mixpanel export.** No funnel counts, no cohort tables, no per-user events.
  The 41% cannot be recomputed from anything in this repo.
- **No per-user data.** The A/B result is recorded as the two-row table in
  `analysis/results_recorded.csv`: 34 of 100 and 46 of 100.
- **No screen designs.** The case study deliberately does not reproduce the
  individual screen changes.
- **No guardrail data.** Retention, support contacts, verification error rates and
  completion time were not measured. That is a gap in the experiment, not a gap in
  this repo.
- **The company, the product and the period are not named.**

## What the code is

`analysis/ab_test.py` and `design/sample_size.py` are a **reconstruction, written
for publication on 20 December 2026**. They implement the statistics the case
study describes, from the numbers my records hold. They are not the scripts that
produced the original readout, and they do not contain company data.

## Numbers this repo can and cannot reproduce

| Figure | Reproduced here | How |
| --- | --- | --- |
| 34% and 46% activation | Yes | read from `analysis/results_recorded.csv`, which holds the recorded counts |
| +12 points, +35.3% relative | Yes | `python3 analysis/ab_test.py` |
| z = 1.73, p = 0.083 two-sided, 0.042 one-sided | Yes | same script |
| chi-square = 3.00 | Yes | same script, z squared |
| 95% interval -1.6 to +25.6, 90% interval +0.6 to +23.4 | Yes | same script, pooled standard error |
| about 19 points and about 22 points detectable | Yes, as 19.5 and 22.6 | `python3 design/sample_size.py` |
| 41% drop at identity verification | **No** | the funnel export is not in my records |
| 100 users per arm | **No**, it is an input | the sample size was a decision, not a computation |

The 19.5 / 22.6 difference from the round numbers in the README is a method
difference, not a change: the pooled two-proportion formula gives 19.5, the simpler
equal-variance approximation gives 18.8. Neither is wrong; the conclusion is the
same either way.

## Method choices that a reader should know about

- **Pooled standard error.** The p-value and both intervals use the pooled standard
  error, which is the conventional choice for a hypothesis test and the one the
  recorded numbers used. The unpooled interval differs by about a tenth of a point
  and is printed by the script so the difference is visible rather than hidden.
- **Two-sided.** The p-value is two-sided, because the question was whether the new
  flow was different, not only whether it was better. The one-sided value is printed
  too, because it is the first thing a reader will compute, and it is the reason a
  90% two-sided bar and a 95% one-sided bar are the same test here.
- **No multiplicity adjustment.** No segments were tested, so there is nothing to
  adjust for. That is a deliberate choice, not an oversight.

## What a reader should not conclude

- That the 3 step flow causes a 12 point lift in general. One test, one flow, one
  period, 100 users per arm.
- That the effect is proven. At 95% the data are consistent with no effect.
- That activation is the outcome that matters. It is the metric the funnel fed; it
  is not retention.
- That the 41% diagnosis explains itself. It is where users left, not why.
