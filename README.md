# Onboarding funnel case study: a 41% drop at identity verification

Company name withheld. Every number in this write-up comes from my own experiment records for this project. No revenue figures, user data, quotes or company details are included.

## Summary

- Mixpanel funnel and cohort analysis found a **41% drop-off at identity verification**.
- I redesigned onboarding to **3 steps** and tested it as an A/B test with **100 users per variant**.
- Activation moved from **34% to 46%**, a **12 point lift**. The result is significant at **90% confidence and not at 95%** (two-sided p = 0.083).
- It was one of two end-to-end experiments I ran that year, which means I owned the diagnosis, the test design, the readout and the recommendation.

## Context

The onboarding funnel was the first real product surface a new user met. Activation was the metric the funnel fed: the share of new users who finished onboarding and reached the activated state in the product. A drop anywhere in the funnel showed up directly in that number, and the funnel was the only place we could see where the loss happened.

I started from the funnel rather than from a theory about why people were leaving.

## The diagnosis

I pulled the funnel step by step in Mixpanel, then read it again by cohort. The funnel shows where users leave. The cohort view is what tells you whether a drop is a product problem or a bad week, because a step that only leaks in one cohort is usually a release, a campaign or a tracking fault rather than a design fault.

Identity verification came out of that as the step to work on: **41% of the users who reached it did not continue**. That figure is recorded from the Mixpanel funnel and cannot be recomputed from this repo, because the export is not in my records.

![Onboarding funnel with the drop at identity verification](design/funnel.svg)

*The funnel with the drop at identity verification. The steps are drawn without widths on purpose: per-step counts are not in my records. The 41% is the recorded figure, and 34% is the control arm's activation in the A/B test ([analysis/results_recorded.csv](analysis/results_recorded.csv)).*


The diagnosis is correlational. The funnel says where people leave, not why. The 41% is a measurement of behaviour, and the reason behind it had to be tested.

## The hypothesis

If identity verification is the wall, then shortening the flow around it should recover some of those users. The hypothesis was specific enough to test:

> A 3 step onboarding flow will lift activation above the existing flow, because the same verification requirement is reached with less of the flow still ahead of the user.

The change under test was the flow structure: 3 steps instead of the longer existing flow. I am not reproducing the individual screen changes here, because the write-up has to stand on the numbers I can show.

## The test design

- **Type:** A/B test, random assignment at sign-up, so each user saw one flow only.
- **Sample:** 100 users per variant, 200 in total.
- **Primary metric:** activation, measured the same way in both arms. My records define it as the share of new users who finished onboarding and reached the activated state; the event that counts as activated is not defined there.
- **Reporting bar:** the result is reported at 90% confidence, with the 95% bar stated alongside it, because the effect does not clear 95%.

The sample size is the most important line in this section. 100 per arm is small, and it limits what the test could have found. That is covered in the limits below.

No date is recorded for the test. My records do not hold the period it ran in, only that it was one of two experiments I ran that year.

## The result

| | Users | Activated | Activation rate |
| --- | --- | --- | --- |
| Control, existing flow | 100 | 34 | 34% |
| Variant, 3 step flow | 100 | 46 | 46% |

- Absolute lift: **+12 percentage points** (46% minus 34%).
- Relative lift: **+35.3%** (12 divided by 34).

![Activation by arm with both intervals](design/ab-result.svg)

*Activation by arm, with the 90% and 95% intervals for the 12 point difference. The counts are in [analysis/results_recorded.csv](analysis/results_recorded.csv); the intervals are recomputed from them by [analysis/ab_test.py](analysis/ab_test.py).*


## The arithmetic, so a reader can check it

This is a two-proportion z-test on 100 users per arm.

**Pooled proportion**

p = (34 + 46) / 200 = 80 / 200 = **0.40**

**Standard error of the difference**

SE = sqrt( p × (1 - p) × (1/n1 + 1/n2) )
SE = sqrt( 0.40 × 0.60 × (1/100 + 1/100) )
SE = sqrt( 0.24 × 0.02 )
SE = sqrt( 0.0048 ) = **0.0693**

**z statistic**

z = (0.46 - 0.34) / 0.0693 = 0.12 / 0.0693 = **1.73**

**p value**

- Two-sided: p = **0.083**
- One-sided: p = **0.042**

**Chi-square check**

The same test written as a chi-square on the 2x2 table gives chi-square = z squared = **3.00**, with p = **0.083**. Same answer, which is expected, because the two tests are the same test for two groups.

**Confidence intervals for the 12 point difference**

- 95% interval: 12 ± 1.96 × 6.93 = **-1.6 to +25.6 percentage points**
- 90% interval: 12 ± 1.64 × 6.93 = **+0.6 to +23.4 percentage points**

The 95% interval crosses zero, so at 95% confidence the data are consistent with no effect. The 90% interval does not cross zero. That is exactly what "significant at 90%, not at 95%" means, and it is why the result is reported with the bar attached instead of as a flat 12 point win.

One more point, because it is the first thing a careful reader will spot: the one-sided p of 0.042 would clear 95% if the test were one-sided. A 90% two-sided test and a 95% one-sided test are the same test here. The bar I reported against was two-sided, because the question was whether the new flow was different, not only whether it was better, so 90% is the correct label.

**What the test could have detected**

With 100 users per arm and a 34% baseline, the smallest effect detectable at 95% confidence with 80% power is about **19 points**, and with 90% power about **22 points**. The observed 12 point lift is well below that. The test was built to catch a large change, not a moderate one.

## What I would do

Ship the three-step flow, because a 12 point lift at 90% on a decision that is cheap to reverse is worth taking, and run a larger test before the effect is quoted as a fact. The risk is that at 100 per arm the test could only catch a 19 point change, so a real 5 to 8 point effect would have been missed and a null result would not settle it. With another month I would rerun at a sample sized to detect a five point effect, and add a 30-day retention readout, because activation without retention counts a user who churns the same as one who stays.

## Honest limits

- **Small sample.** 100 users per arm. The 12 point difference is about 1.7 standard errors, and p = 0.083 is close to the 0.10 line rather than comfortably past it.
- **90%, not 95%.** At the conventional 95% bar this result would not be called significant, and the 95% interval includes zero.
- **Underpowered for smaller effects.** A real 5 to 8 point improvement would have been missed at this sample size. The test cannot rule that out, and it cannot tell a large effect from a lucky draw.
- **Activation only.** There is no 30, 60 or 90 day retention data. A user who activates and churns counts the same as a user who stays, so the lift could be a faster path to a worse outcome.
- **Where the lift came from is not separated.** The 3 step flow is one bundle of changes. This test does not say which part of it did the work.
- **Single company, single flow, single period.** One result in one context. It is evidence, not a law.
- **No segment analysis.** At 100 per arm, cutting by device or acquisition source would leave cells too small to read.
- **Novelty is not ruled out.** Users in a changed flow can behave differently in the first weeks simply because it is new.
- **The 41% is a where, not a why.** Funnel data localises the leak. It does not explain it.

## What I would do next, in order

1. **Re-run with more users.** 1,000 per arm, or a sequential design that stops when the effect is clear, with the primary metric and the 95% bar fixed before launch.
2. **Add retention as a guardrail.** 30, 60 and 90 day retention alongside activation, so a faster activation that churns is visible.
3. **Break the 3 steps down.** Per step completion in both arms, to see where the remaining drop sits and whether the redesign moved the wall rather than removed it.
4. **Talk to people who dropped.** A short set of interviews with users who stopped at verification, to turn the 41% into a reason.
5. **Segment once the sample allows.** Device, acquisition source and new versus returning users.
6. **Keep a post-launch holdback.** A small percentage left on the old flow for a few weeks, to check the effect outside the test window.

## What I took from it

The number I quote from this project is 34% to 46%, and I quote the confidence bar with it. A 90% result on 100 users per arm is enough to support a decision that is cheap to reverse, and it is not enough to tell a stakeholder the effect is proven. Saying which one it is, at the time, is the part that keeps the number honest later.

## Method notes

- Analysis tool: Mixpanel, funnel and cohort views.
- Test type: A/B, random assignment, 100 users per variant.
- Primary metric: activation, measured identically in both arms.
- Reported result: 34% to 46%, +12 points, two-sided p = 0.083.

## The working material in this repo

The write-up above is the argument. These files are the experiment behind it, as a design you can read and statistics you can run. Each row says what the file is and how far it can be trusted.

| File | What it is | Status |
| --- | --- | --- |
| [LIMITS.md](LIMITS.md) | What is real, what is missing, and which figures this repo can and cannot reproduce | Statement of record |
| [design/experiment-design.md](design/experiment-design.md) | The design: hypothesis, unit of randomisation, sample size and what it could detect, metrics, guardrails, decision rule, analysis plan, threats to validity | **Reconstructed** write-up of the design |
| [design/sample_size.py](design/sample_size.py) | Runnable power and MDE calculation: reproduces the "about 19 points" and "about 22 points" lines, and sizes a test for a 5 point effect | **Reconstructed** |
| [analysis/ab_test.py](analysis/ab_test.py) | Runnable readout: lift, pooled standard error, z, two-sided and one-sided p, chi-square check, 90% and 95% intervals | **Reconstructed** |
| [analysis/results_recorded.csv](analysis/results_recorded.csv) | The recorded result as two rows: 34 of 100 and 46 of 100 | Recorded figures |
| [sql/schema.sql](sql/schema.sql) | The schema the funnel and cohort queries assume | **Assumed** |
| [sql/funnel_queries.sql](sql/funnel_queries.sql) | Seven parameterised queries: step conversion, conversion by cohort, where users stop, activation by variant, sample ratio check, weekly activation, guardrail readout | **Reconstructed** |
| [sql/check_queries.py](sql/check_queries.py) | Runs every query against the schema, so a renamed column cannot rot here quietly | Check |

Run all of it:

```bash
python3 analysis/ab_test.py          # 34% vs 46%, z = 1.73, p = 0.083, both intervals
python3 design/sample_size.py        # what 100 users per arm could detect
python3 sql/check_queries.py
```

`ab_test.py` reproduces the recorded readout exactly: +12.0 points, relative +35.3%, z 1.73, two-sided p 0.083, one-sided 0.042, chi-square 3.00, 95% interval -1.6 to +25.6 points, 90% interval +0.6 to +23.4 points.

The 41% funnel drop cannot be reproduced here, and [LIMITS.md](LIMITS.md) says why: the Mixpanel export is not in my records.
