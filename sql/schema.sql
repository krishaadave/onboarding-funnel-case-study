-- Schema the funnel and cohort queries assume.
--
-- STATUS: assumed, reconstructed for publication on 20 December 2026. The funnel
-- was read in Mixpanel, and the event export is not in my records. These tables
-- are the shape a Mixpanel-style export takes when it is landed in a warehouse:
-- users, the ordered steps of the funnel, which step each user reached, and the
-- experiment assignment. The queries in funnel_queries.sql are written against
-- this shape.
--
-- Nothing here is a claim about the company's real schema, and no company data is
-- in this repo.

CREATE TABLE users (
    user_id            TEXT PRIMARY KEY,
    signup_at          TEXT NOT NULL,        -- ISO 8601
    signup_week        TEXT,                 -- DERIVED: Monday of the signup week, so week grouping stays portable
    device             TEXT,                 -- ios, android, web
    acquisition_source TEXT,                 -- organic, paid, referral, partner
    country            TEXT
);

-- The funnel definition, in order. The 41% drop the case study reports is the
-- step-to-step conversion at the identity verification row.
CREATE TABLE onboarding_steps (
    step_index INTEGER PRIMARY KEY,
    step_name  TEXT NOT NULL
);

-- One row per user per step they reached. A user who stopped at step 3 has rows
-- for steps 1 to 3 and nothing after.
CREATE TABLE funnel_progress (
    user_id    TEXT NOT NULL REFERENCES users(user_id),
    step_index INTEGER NOT NULL REFERENCES onboarding_steps(step_index),
    reached_at TEXT NOT NULL,
    PRIMARY KEY (user_id, step_index)
);

CREATE TABLE activations (
    user_id      TEXT PRIMARY KEY REFERENCES users(user_id),
    activated_at TEXT NOT NULL
);

CREATE TABLE experiment_assignments (
    user_id       TEXT NOT NULL REFERENCES users(user_id),
    experiment_id TEXT NOT NULL,             -- e.g. onboarding_3step
    variant       TEXT NOT NULL,             -- control, variant
    assigned_at   TEXT NOT NULL,
    PRIMARY KEY (user_id, experiment_id)
);

-- Guardrails the design called for. This table was never populated: retention,
-- support contacts, verification errors and completion time were not measured.
-- It is here so the readout query exists and so the gap is visible in the schema
-- rather than only in prose.
CREATE TABLE guardrail_daily (
    day                       TEXT NOT NULL,
    variant                   TEXT NOT NULL,
    users                     INTEGER,
    support_contacts          INTEGER,
    verification_errors       INTEGER,
    median_minutes_to_complete REAL,
    PRIMARY KEY (day, variant)
);

-- One row per user: the furthest step reached, whether they activated, and which
-- arm they were in. Every funnel query reads this.
CREATE VIEW v_user_funnel AS
SELECT
    u.user_id,
    u.signup_at,
    u.signup_week,
    u.device,
    u.acquisition_source,
    COALESCE(MAX(f.step_index), 0)                     AS furthest_step,
    CASE WHEN a.activated_at IS NULL THEN 0 ELSE 1 END AS activated,
    e.variant,
    e.experiment_id
FROM users u
LEFT JOIN funnel_progress f          ON f.user_id = u.user_id
LEFT JOIN activations a              ON a.user_id = u.user_id
LEFT JOIN experiment_assignments e   ON e.user_id = u.user_id
GROUP BY u.user_id, u.signup_at, u.signup_week, u.device, u.acquisition_source,
         a.activated_at, e.variant, e.experiment_id;
