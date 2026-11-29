#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Reproduce every count quoted in README.md.

    python scripts/stats.py
"""
import csv
import os
import statistics
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = ("chengyu", "proverb", "xiehouyu")
CRIT = {"C1": "conventional authenticity", "C2": "variant validity",
        "C3": "linguistic naturalness", "C4": "semantic interpretability",
        "C5": "strategy compliance"}
STRATS = ("WP", "SI", "SM", "CF")


def load(name):
    path = os.path.join(ROOT, "data", name)
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    rows = load("caheval_v1.csv")
    auth = [r for r in rows if r["label"] == "authentic"]
    fab = [r for r in rows if r["label"] == "fabricated"]
    rem = load("screening_removed_94.csv")
    cands = load("candidates_3600.csv")

    print("CaHEvaL v1.0 — released tables")
    print("-" * 46)
    print(f"authentic expressions            {len(auth):>6}")
    print(f"fabricated expressions           {len(fab):>6}")
    print(f"total rows (caheval_v1.csv)      {len(rows):>6}")

    print("\ncandidate pool")
    print(f"candidates generated             {len(cands):>6}")
    print(f"  rejected by automatic filters  {sum(1 for c in cands if c['auto_status'] == 'reject'):>6}")
    print(f"  kept                           {sum(1 for c in cands if c['auto_status'] != 'reject'):>6}")
    print(f"  selected into the pool         {sum(1 for c in cands if c['selected'] == '1'):>6}")
    print(f"  retained after screening       {sum(1 for c in cands if c['screening'] == 'retained'):>6}")
    print(f"  removed by screening           {sum(1 for c in cands if c['screening'] == 'removed'):>6}")

    print("\nscreening")
    print(f"  pool before screening          {len(fab) + len(rem):>6}")
    print(f"  accepted                       {len(fab):>6}")
    print(f"  rejected                       {len(rem):>6}  ({100 * len(rem) / (len(fab) + len(rem)):.2f}%)")
    for crit, n in Counter(r["criterion"] for r in rem).most_common():
        print(f"    {crit} {CRIT[crit]:<26}{n:>6}")

    print("\ncategory x strategy (fabricated)")
    print(" " * 10 + "".join(f"{s:>7}" for s in STRATS) + f"{'total':>8}")
    for cat in CATS:
        line = f"  {cat:<8}"
        for st in STRATS:
            line += f"{sum(1 for r in fab if r['category'] == cat and r['strategy'] == st):>7}"
        line += f"{sum(1 for r in fab if r['category'] == cat):>8}"
        print(line)

    print("\nauthentic per category")
    for cat in CATS:
        print(f"  {cat:<8}{sum(1 for r in auth if r['category'] == cat):>7}")

    # pairing after screening: same-source WP/SI removals break some triples
    pairs = defaultdict(set)
    for r in fab:
        if r["paired_source_id"]:
            pairs[r["paired_source_id"]].add(r["strategy"])
    both = sum(1 for v in pairs.values() if {"WP", "SI"} <= v)
    one = sum(1 for v in pairs.values() if len(v) == 1)
    print(f"\nauthentic expressions covered by a source-based negative: {len(pairs)}/{len(auth)}")
    print(f"  complete WP+SI pair            {both:>6}")
    print(f"  one source-based negative only {one:>6}")
    print(f"  none                           {len(auth) - len(pairs):>6}")

    # collocation percentile by strategy (the quality cost of full-grid coverage)
    print("\ncollocation percentile by strategy (median / mean)")
    for st in STRATS:
        xs = [float(r["collocation_pctile"]) for r in fab
              if r["strategy"] == st and r["collocation_pctile"]]
        if xs:
            print(f"  {st:<4}{statistics.median(xs):>7.2f}{sum(xs) / len(xs):>8.2f}")

    lost = [a["sample_id"] for a in auth if pairs.get(a["sample_id"], set()) != {"WP", "SI"}]
    print(f"  affected IDs ({len(lost)}): " + " ".join(lost))

    print("\nscreened-out cells (94)")
    print(" " * 10 + "".join(f"{st:>7}" for st in STRATS) + f"{'total':>8}")
    for cat in CATS:
        line = f"  {cat:<8}"
        for st in STRATS:
            line += f"{sum(1 for r in rem if r['category'] == cat and r['strategy'] == st):>7}"
        line += f"{sum(1 for r in rem if r['category'] == cat):>8}"
        print(line)

    # sanity: no fabricated string equals an authentic string
    a_set = {r["expression"] for r in auth}
    dup = [r["expression"] for r in fab if r["expression"] in a_set]
    print(f"\nfabricated strings identical to an authentic expression: {len(dup)}")
    if dup:
        print("  !!", dup[:10])
    print(f"duplicate fabricated strings: {len(fab) - len({r['expression'] for r in fab})}")

    print("\ncounts by source dataset (authentic)")
    for k, v in Counter(r["source_dataset"] for r in auth).most_common():
        print(f"  {v:>4}  {k}")


if __name__ == "__main__":
    sys.exit(main())
