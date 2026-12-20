#!/usr/bin/env python3
"""
Sample size and minimum detectable effect for a two-arm test on a proportion.

STATUS: reconstructed for publication, 20 December 2026. This is the calculation
behind the case study's line that 100 users per arm could only detect a large
change: with a 34% baseline, the smallest effect detectable at 95% confidence with
80% power is about 19 points, and with 90% power about 22 points.

It runs in reverse too: give it the effect you care about and it returns the users
per arm you would need, which is the calculation that should happen before a test
starts rather than after it finishes.

Standard library only. Python 3.8 or newer.

Run it:
  python3 design/sample_size.py                          # the recorded design
  python3 design/sample_size.py --baseline 0.34 --n 100 --power 0.8
  python3 design/sample_size.py --baseline 0.34 --effect 0.05 --power 0.8
"""
import argparse
import math
from statistics import NormalDist

ND = NormalDist()


def users_per_arm(p1, p2, alpha=0.05, power=0.8):
    """Users per arm needed to detect p1 -> p2 with a two-sided test."""
    z_alpha = ND.inv_cdf(1 - alpha / 2)
    z_beta = ND.inv_cdf(power)
    pbar = (p1 + p2) / 2
    numerator = (z_alpha * math.sqrt(2 * pbar * (1 - pbar)) +
                 z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return numerator / ((p2 - p1) ** 2)


def mde(p1, n, alpha=0.05, power=0.8, step=0.0005):
    """Smallest detectable absolute effect, in proportion points, for n per arm."""
    p2 = p1 + step
    while p2 < 0.999:
        if users_per_arm(p1, p2, alpha, power) <= n:
            return p2 - p1
        p2 += step
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="Sample size and MDE for a two-arm proportion test.")
    ap.add_argument("--baseline", type=float, default=0.34, help="control conversion rate, 0 to 1")
    ap.add_argument("--n", type=int, default=100, help="users per arm in the recorded test")
    ap.add_argument("--effect", type=float, help="absolute effect to size for, 0 to 1")
    ap.add_argument("--alpha", type=float, default=0.05, help="two-sided alpha")
    ap.add_argument("--power", type=float, default=0.8)
    args = ap.parse_args(argv)

    print("Baseline conversion   %.1f%%" % (100 * args.baseline))
    print("Users per arm         %d" % args.n)
    print()

    if args.effect:
        need = users_per_arm(args.baseline, args.baseline + args.effect, args.alpha, args.power)
        print("To detect %+.1f points at %.0f%% power and %.0f%% confidence you need"
              % (100 * args.effect, 100 * args.power, 100 * (1 - args.alpha)))
        print("  %s users per arm (%.1f%%)" % (format(math.ceil(need), ","),
                                               100 * (args.baseline + args.effect)))
        return 0

    for power in (0.8, 0.9):
        effect = mde(args.baseline, args.n, args.alpha, power)
        print("Smallest detectable effect at %.0f%% power: %+.1f points (%.1f%% to %.1f%%)"
              % (100 * power, 100 * effect, 100 * args.baseline, 100 * (args.baseline + effect)))

    print()
    print("The observed lift was +12.0 points, which is below both of those, so the test")
    print("was built to catch a large change and could not have settled a moderate one.")
    print("Sizing for the effect you would act on is the calculation to run first;")
    print("see design/experiment-design.md for what that would have meant here.")
    return 0


if __name__ == "__main__":
    main()
