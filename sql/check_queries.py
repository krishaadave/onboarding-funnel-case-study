#!/usr/bin/env python3
"""
Check that every query in funnel_queries.sql still runs against schema.sql.

Builds the assumed schema in an in-memory SQLite database and executes each named
query with sample parameters. Empty tables give empty results, which is what a
schema check needs: a renamed table or column, or a syntax error, fails loudly here
instead of rotting in the repo.

This checks the SQL, not the company's numbers. No company data is here.

Run it:
  python3 sql/check_queries.py
"""
import os
import re
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

SAMPLE_PARAMS = {
    "start_date": "2026-01-01",
    "end_date": "2026-04-01",
    "experiment_id": "onboarding_3step",
}


def parse_queries(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    blocks = re.split(r"^--\s*name:\s*(\S+)\s*$", text, flags=re.M)
    queries = []
    for i in range(1, len(blocks), 2):
        name = blocks[i]
        body = "\n".join(line for line in blocks[i + 1].splitlines()
                         if not line.strip().startswith("--"))
        queries.append((name, body.strip().rstrip(";")))
    return queries


def main():
    conn = sqlite3.connect(":memory:")
    with open(os.path.join(HERE, "schema.sql"), encoding="utf-8") as fh:
        conn.executescript(fh.read())

    queries = parse_queries(os.path.join(HERE, "funnel_queries.sql"))
    if not queries:
        print("no queries found: check the '-- name:' markers")
        return 1

    failed = 0
    for name, sql in queries:
        try:
            rows = conn.execute(sql, SAMPLE_PARAMS).fetchall()
            print("OK    %-28s %d rows" % (name, len(rows)))
        except sqlite3.Error as exc:
            failed += 1
            print("FAIL  %-28s %s" % (name, exc))

    print()
    print("%d queries, %d failed" % (len(queries), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
