#!/usr/bin/env python3
"""
A/B readout: lift, confidence interval and p-value from a results table.

STATUS: reconstructed for publication, 20 December 2026. The analysis method is
the one the case study describes (a two-proportion z-test on 100 users per arm);
this script is a clean implementation of it, written so the recorded numbers can be
checked by anyone. It reads a results table and prints the arithmetic.

It reproduces the recorded result from analysis/results_recorded.csv:

    control 100 users, 34 activated -> 34%
    variant 100 users, 46 activated -> 46%
    lift +12 points, z = 1.73, two-sided p = 0.083

Standard library only. Python 3.8 or newer.

Run it:
  python3 analysis/ab_test.py
  python3 analysis/ab_test.py --results analysis/results_recorded.csv
  python3 analysis/ab_test.py --results my_results.csv --json
"""
import argparse
import csv
import json
import math
import os
import sys
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RESULTS = os.path.join(HERE, "results_recorded.csv")
ND = NormalDist()


def two_sided_p(z):
    return 2 * (1 - ND.cdf(abs(z)))


def analyse(control, variant, alpha=0.05):
    """control and variant are (users, activations) tuples."""
    n1, x1 = control
    n2, x2 = variant
    p1, p2 = x1 / n1, x2 / n2
    diff = p2 - p1

    pooled = (x1 + x2) / (n1 + n2)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    se_unpooled = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)

    z = diff / se_pooled if se_pooled else float("nan")
    p_two = two_sided_p(z)
    p_one = 1 - ND.cdf(z)
    chi2 = z * z  # identical test for two groups, one degree of freedom

    z_crit_95 = ND.inv_cdf(0.975)
    z_crit_90 = ND.inv_cdf(0.95)

    def interval(zc):
        lo = diff - zc * se_pooled
        hi = diff + zc * se_pooled
        return [round(100 * lo, 1), round(100 * hi, 1)]

    return {
        "control": {"users": n1, "activated": x1, "rate_pct": round(100 * p1, 1)},
        "variant": {"users": n2, "activated": x2, "rate_pct": round(100 * p2, 1)},
        "absolute_lift_points": round(100 * diff, 1),
        "relative_lift_pct": round(100 * diff / p1, 1) if p1 else None,
        "pooled_proportion": round(pooled, 4),
        "standard_error_pooled": round(se_pooled, 4),
        "standard_error_unpooled": round(se_unpooled, 4),
        "z": round(z, 2),
        "p_two_sided": round(p_two, 3),
        "p_one_sided": round(p_one, 3),
        "chi_square": round(chi2, 2),
        "ci_95_points": interval(z_crit_95),
        "ci_90_points": interval(z_crit_90),
        "significant_at_95": p_two < 0.05,
        "significant_at_90": p_two < 0.10,
    }


def read_results(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise SystemExit("no rows in %s" % path)
    missing = [c for c in ("arm", "users", "activated") if c not in rows[0]]
    if missing:
        raise SystemExit("results file is missing columns: " + ", ".join(missing))
    by_arm = {}
    for r in rows:
        by_arm[r["arm"].strip().lower()] = (int(r["users"]), int(r["activated"]))
    if "control" not in by_arm or "variant" not in by_arm:
        raise SystemExit("results file needs one row with arm=control and one with arm=variant")
    return by_arm["control"], by_arm["variant"]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Two-proportion readout for the onboarding A/B test.")
    ap.add_argument("--results", default=DEFAULT_RESULTS, help="CSV with arm, users, activated")
    ap.add_argument("--json", action="store_true", help="print JSON instead of a report")
    args = ap.parse_args(argv)

    control, variant = read_results(args.results)
    out = analyse(control, variant)

    if args.json:
        print(json.dumps(out, indent=2))
        return 0

    c, v = out["control"], out["variant"]
    print("CONTROL  %d users, %d activated = %.1f%%" % (c["users"], c["activated"], c["rate_pct"]))
    print("VARIANT  %d users, %d activated = %.1f%%" % (v["users"], v["activated"], v["rate_pct"]))
    print()
    print("Absolute lift            %+.1f percentage points" % out["absolute_lift_points"])
    print("Relative lift            %+.1f%%" % out["relative_lift_pct"])
    print("Pooled proportion        %.4f" % out["pooled_proportion"])
    print("Standard error (pooled)  %.4f" % out["standard_error_pooled"])
    print("Standard error (unpooled)%.4f" % out["standard_error_unpooled"])
    print("z                        %.2f" % out["z"])
    print("p, two-sided             %.3f" % out["p_two_sided"])
    print("p, one-sided             %.3f" % out["p_one_sided"])
    print("chi-square (1 df)        %.2f   (same test: z squared)" % out["chi_square"])
    print("95%% interval             %+.1f to %+.1f points" % tuple(out["ci_95_points"]))
    print("90%% interval             %+.1f to %+.1f points" % tuple(out["ci_90_points"]))
    print()
    print("Significant at 95%%: %s. Significant at 90%%: %s." % (
        "yes" if out["significant_at_95"] else "no",
        "yes" if out["significant_at_90"] else "no"))
    print()
    print("The interval is the pooled-standard-error Wald interval, which is the one the")
    print("recorded readout used; the unpooled interval differs by a tenth of a point and")
    print("changes nothing. A p-value near a bar is not a result; see LIMITS.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
