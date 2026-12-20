-- Funnel and cohort queries.
--
-- STATUS: reconstructed for publication on 20 December 2026, rewritten against the
-- assumed schema in schema.sql. The company's Mixpanel project and its numbers are
-- not published.
--
-- Every query is parameterised with named parameters (:like_this), which both
-- SQLite and PostgreSQL drivers accept, and every query is executed against the
-- schema by check_queries.py so a renamed column cannot rot here silently.

-- name: step_conversion
-- question: where does the funnel leak? The drop at the identity verification row
-- is the 41% the case study reports: step_conversion_pct is the share of users who
-- reached the previous step and reached this one, so the drop is 100 minus it.
-- params: :start_date, :end_date
SELECT
    s.step_index,
    s.step_name,
    (SELECT COUNT(*) FROM v_user_funnel f
      WHERE f.furthest_step >= s.step_index
        AND f.signup_at >= :start_date AND f.signup_at < :end_date) AS users_reached,
    (SELECT COUNT(*) FROM v_user_funnel f
      WHERE f.furthest_step >= s.step_index - 1
        AND f.signup_at >= :start_date AND f.signup_at < :end_date) AS users_at_previous_step,
    ROUND(100.0 *
        (SELECT COUNT(*) FROM v_user_funnel f
          WHERE f.furthest_step >= s.step_index
            AND f.signup_at >= :start_date AND f.signup_at < :end_date)
        / NULLIF((SELECT COUNT(*) FROM v_user_funnel f
          WHERE f.furthest_step >= s.step_index - 1
            AND f.signup_at >= :start_date AND f.signup_at < :end_date), 0), 1) AS step_conversion_pct
FROM onboarding_steps s
ORDER BY s.step_index;

-- name: step_conversion_by_cohort
-- question: is the drop a product problem or a bad week? A step that only leaks in
-- one signup cohort is usually a release, a campaign or a tracking fault.
-- params: :start_date, :end_date
SELECT
    f.signup_week,
    s.step_index,
    s.step_name,
    COUNT(*) AS users_reached
FROM v_user_funnel f
JOIN onboarding_steps s ON s.step_index <= f.furthest_step
WHERE f.signup_at >= :start_date
  AND f.signup_at <  :end_date
GROUP BY f.signup_week, s.step_index, s.step_name
ORDER BY f.signup_week, s.step_index;

-- name: where_users_stop
-- question: at which step does each user stop, by device? This is the distribution
-- the funnel summary hides: a step can convert well overall and still be where one
-- device gives up.
-- params: :start_date, :end_date
SELECT
    f.device,
    s.step_index,
    s.step_name,
    COUNT(*) AS users_stopped_here
FROM v_user_funnel f
JOIN onboarding_steps s ON s.step_index = f.furthest_step
WHERE f.signup_at >= :start_date
  AND f.signup_at <  :end_date
GROUP BY f.device, s.step_index, s.step_name
ORDER BY f.device, s.step_index;

-- name: activation_by_variant
-- question: the A/B readout from raw data. Two rows, which is the table the case
-- study reports: 100 users and 34 activated against 100 and 46.
-- params: :experiment_id
SELECT
    e.variant,
    COUNT(*)                                              AS users,
    SUM(CASE WHEN a.activated_at IS NULL THEN 0 ELSE 1 END) AS activated,
    ROUND(100.0 * SUM(CASE WHEN a.activated_at IS NULL THEN 0 ELSE 1 END) / COUNT(*), 1) AS activation_pct
FROM experiment_assignments e
LEFT JOIN activations a ON a.user_id = e.user_id
WHERE e.experiment_id = :experiment_id
GROUP BY e.variant
ORDER BY e.variant;

-- name: sample_ratio_mismatch
-- question: did the split land where it was supposed to? Run this before reading
-- any result: a 60/40 split means the randomisation is broken and the comparison
-- is not the one you think it is.
-- params: :experiment_id
SELECT
    e.variant,
    COUNT(*) AS users,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM experiment_assignments x
                               WHERE x.experiment_id = e.experiment_id), 1) AS share_pct
FROM experiment_assignments e
WHERE e.experiment_id = :experiment_id
GROUP BY e.variant
ORDER BY e.variant;

-- name: weekly_activation
-- question: activation week by week, for the trend the funnel summary hides. A
-- lift that only exists in the first week of a test is novelty.
-- params: :start_date, :end_date
SELECT
    f.signup_week,
    COUNT(*)                                  AS users,
    SUM(f.activated)                          AS activated,
    ROUND(100.0 * SUM(f.activated) / COUNT(*), 1) AS activation_pct
FROM v_user_funnel f
WHERE f.signup_at >= :start_date
  AND f.signup_at <  :end_date
GROUP BY f.signup_week
ORDER BY f.signup_week;

-- name: guardrail_readout
-- question: did anything get worse while the primary metric improved? This query
-- reads the guardrail table, which was never populated in this experiment: the
-- rows come back empty, and that emptiness is the finding.
-- params: :start_date, :end_date
SELECT
    g.day,
    g.variant,
    g.users,
    g.support_contacts,
    ROUND(100.0 * g.support_contacts / NULLIF(g.users, 0), 2) AS support_contacts_per_100_users,
    g.verification_errors,
    ROUND(g.median_minutes_to_complete, 1)                    AS median_minutes_to_complete
FROM guardrail_daily g
WHERE g.day >= :start_date
  AND g.day <  :end_date
ORDER BY g.day, g.variant;
