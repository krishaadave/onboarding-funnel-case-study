# Experiment design: the 3 step onboarding test

**Status: reconstructed.** Written up for publication on 20 December 2026 from the
experiment as it was run and as the case study reports it. The original design
document is not in my records; where a line below is a reconstruction of what the
design had to specify rather than a record of what it said, the row says so.

The point of this file is that an experiment is a set of decisions made *before*
the data arrives. Writing them down afterwards is still worth doing, because it
shows which decisions were made and which were never made at all.

## Hypothesis

> A 3 step onboarding flow will lift activation above the existing flow, because
> the same verification requirement is reached with less of the flow still ahead
> of the user.

Two things make this testable rather than directional: the metric is named
(activation), and the mechanism is named (less flow ahead of the verification
step). What the hypothesis does not name is the size of the effect worth acting
on, which is the omission that the sample size section deals with.

## Unit of randomisation

| Item | Value | Recorded or reconstructed |
| --- | --- | --- |
| Unit | the user, at sign-up | recorded |
| Assignment | random, one flow per user, so nobody saw both | recorded |
| Assignment mechanism | not in my records (no seed, no tool, no audit of the split) | not recorded |
| Stratification | none | reconstructed: nothing in the write-up suggests any |
| Exposure | first session after sign-up | reconstructed |

Randomising the user rather than the session matters: a session-level split would
let the same person see both flows and contaminate both arms. A user-level split
also means the analysis is a comparison of two independent groups, which is why a
two-proportion test is the right test.

## Sample size and what it could detect

100 users per arm, 200 in total.

That number was a decision, not a calculation. Run the calculation now and it says
what the test could see:

| Power | Smallest detectable effect at a 34% baseline | Users per arm needed for a 5 point effect |
| --- | --- | --- |
| 80% | 19.5 points (34% to 53.5%) | 1,455 |
| 90% | 22.6 points (34% to 56.6%) | about 1,900 |

```bash
python3 design/sample_size.py                     # the table above
python3 design/sample_size.py --effect 0.05       # what a 5 point effect would need
```

The case study says "about 19 points" and "about 22 points". Those round numbers
come from the simpler equal-variance approximation; the script's pooled formula
gives 19.5 and 22.6. The difference changes nothing: the observed 12 point lift is
below both, so this test could only have caught a very large change.

## Metrics

**Primary: activation.** The share of new users who finished onboarding and
reached the activated state, measured the same way in both arms. Measured the same
way is the load-bearing part: a metric defined differently in the two arms measures
the definition, not the flow.

**Secondary, in the design:** per-step completion in both arms, so a lift could be
attributed to a step rather than to the flow as a whole. Not reported in the
case study, so treat it as designed and not analysed.

## Guardrails

A guardrail is a metric that must not get worse while the primary improves. The
design called for these:

| Guardrail | Why it matters | What happened |
| --- | --- | --- |
| 30, 60 and 90 day retention | a faster path to activation that churns is a worse product | not measured |
| Support contacts per 100 users | a confusing shorter flow generates tickets | not measured |
| Verification failure or error rate | shortening the flow around verification can push the failure later | not measured |
| Time to complete onboarding | the mechanism the hypothesis rests on | not measured |
| Reversal or undo rate | a shorter flow can hide a mistake the user later corrects | not measured |

None of them were tracked. That is the single largest weakness in this
experiment: the primary metric could improve while the product got worse, and the
test as run could not see it. It is the first thing I would add before re-running.

## Decision rule

The rule that was applied at the time: report the result at 90% confidence with the
95% bar stated alongside it, because the effect does not clear 95%. That is how the
case study reports it, and it is the honest version of a rule written after the
fact.

The rule a test like this should have before launch, written here as a design rule
rather than as a record of what was agreed:

- **Ship** if the primary metric improves by at least the effect worth acting on,
  the two-sided 95% interval excludes zero, and no guardrail degrades.
- **Iterate** if the point estimate improves but the interval crosses zero, and the
  change is cheap to keep testing.
- **Stop** if the point estimate is flat or negative, or a guardrail degrades.

Under that rule this result is an **iterate**: +12 points with a 95% interval of
-1.6 to +25.6. The 90% interval (+0.6 to +23.4) is enough to justify keeping a
cheap, reversible change and not enough to tell anyone the effect is proven. That
is exactly what the case study concludes, and it is worth noticing that the
conclusion holds whichever rule you write down.

## Analysis plan

- Two-proportion z-test on 100 users per arm, two-sided.
- Report the absolute lift in percentage points, the relative lift, the p-value and
  the confidence interval at both 90% and 95%.
- Report the chi-square form as a check: for two groups it is the same test, and
  z squared should equal chi-square.
- Do not test segments. At 100 per arm a segment split leaves cells too small to
  read, and a handful of segment tests produces a "significant" finding by
  arithmetic alone.

```bash
python3 analysis/ab_test.py     # reproduces z = 1.73, p = 0.083, both intervals
```

## Threats to validity

- **Novelty.** Users in a changed flow behave differently in the first weeks
  because it is new. The test ran in one period and cannot separate novelty from
  improvement.
- **One period, one flow, one company.** A single result in a single context.
- **Underpowered for the effect that matters.** A real 5 to 8 point improvement
  would have been missed.
- **One bundled change.** "3 steps instead of the existing flow" is a bundle; the
  test cannot say which part did the work.
- **Activation only.** No downstream behaviour, so the lift could be a faster path
  to a worse outcome.
- **The diagnosis is correlational.** The 41% drop at identity verification says
  where users leave, not why. The test tested a fix for a cause that was inferred,
  not established.

## What I would do differently

1. Size the test for the effect I would act on, and write that effect down first.
   1,455 users per arm for a 5 point effect is not a big number for an onboarding
   funnel; the 100 per arm was the choice that made the result unreadable.
2. Track the guardrails from day one, retention first.
3. Pre-register the decision rule, so the bar cannot move after the readout.
4. Run long enough to separate novelty from effect, or run a switchback so each
   user population sees both flows over time.
5. Instrument per-step completion, so a bundle becomes a mechanism.
