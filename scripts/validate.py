#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Schema and integrity checks for the released tables.

    python scripts/validate.py

Exit code 0 = all checks passed, 1 = at least one failure.
Run this before every release; it is deliberately strict about the structural
properties the paper relies on.
"""
import csv
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = ("chengyu", "proverb", "xiehouyu")
STRATS = ("WP", "SI", "SM", "CF")

# 每个 category x strategy 格子在筛选后的样本量（与论文表格一致）
EXPECT_CELLS = {
    ("chengyu", "WP"): 95, ("chengyu", "SI"): 93, ("chengyu", "SM"): 91, ("chengyu", "CF"): 90,
    ("proverb", "WP"): 95, ("proverb", "SI"): 93, ("proverb", "SM"): 91, ("proverb", "CF"): 90,
    ("xiehouyu", "WP"): 95, ("xiehouyu", "SI"): 92, ("xiehouyu", "SM"): 91, ("xiehouyu", "CF"): 90,
}

REQUIRED_COLS = [
    "sample_id", "label", "category", "strategy", "expression", "riddle", "answer", "meaning",
    "paired_source_id", "construction_rationale", "theme", "structural_template", "cultural_domain",
    "char_overlap_with_source", "similarity_to_source", "near_real_flag", "collocation_pctile",
    "auto_status", "human_verified", "source_dataset",
]

REMOVED_COLS = [
    "sample_id", "category", "strategy", "expression", "meaning", "paired_source_id", "source_expression",
    "near_real_flag", "similarity_to_near_real", "similarity_to_source", "collocation_pctile",
    "criterion", "reason", "human_verified",
]

fails = []


def check(cond, msg):
    if cond:
        print(f"  ok    {msg}")
    else:
        print(f"  FAIL  {msg}")
        fails.append(msg)


def load(name):
    with open(os.path.join(ROOT, "data", name), "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    rows = load("caheval_v1.csv")
    auth = [r for r in rows if r["label"] == "authentic"]
    fab = [r for r in rows if r["label"] == "fabricated"]
    rem = load("screening_removed_94.csv")
    cands = load("candidates_3600.csv")

    print("schema")
    check(list(rows[0].keys()) == REQUIRED_COLS, "caheval_v1.csv has the documented columns in order")
    check(list(rem[0].keys()) == REMOVED_COLS, "screening_removed_94.csv has the documented columns in order")
    check(all(r["label"] in ("authentic", "fabricated") for r in rows), "label is authentic/fabricated")
    check(all(r["category"] in CATS for r in rows), "category is one of the three categories")
    check(all(r["strategy"] in STRATS for r in fab), "every fabricated row has a valid strategy")
    check(all(r["strategy"] == "" for r in auth), "authentic rows carry no strategy")

    print("counts")
    check(len(auth) == 300, f"300 authentic expressions (got {len(auth)})")
    check(len(fab) == 1106, f"1,106 fabricated expressions (got {len(fab)})")
    check(len(rows) == 1406, f"1,406 rows in the primary table (got {len(rows)})")
    check(len(rem) == 94, f"94 screened-out candidates (got {len(rem)})")
    check(len(fab) + len(rem) == 1200, "1,106 kept + 94 removed = the 1,200 selected pool")
    for cat in CATS:
        check(sum(1 for r in auth if r["category"] == cat) == 100, f"100 authentic {cat}")
    cells = Counter((r["category"], r["strategy"]) for r in fab)
    bad = {k: v for k, v in EXPECT_CELLS.items() if cells.get(k) != v}
    check(not bad, f"every cell matches the reported screened count (bad: {bad})")

    print("identifiers")
    ids = [r["sample_id"] for r in rows]
    check(len(ids) == len(set(ids)), "sample_id is unique")
    check(len({r["expression"] for r in auth}) == 300, "authentic expressions are unique")
    check(len({r["expression"] for r in fab}) == 1106, "fabricated expressions are unique")
    check(not ({r["sample_id"] for r in fab} & {r["sample_id"] for r in rem}),
          "kept and removed sets are disjoint")

    print("class separation")
    a_set = {r["expression"] for r in auth}
    check(not [r for r in fab if r["expression"] in a_set], "no fabricated row duplicates an authentic expression")
    norm = lambda s: "".join(ch for ch in s if "\u4e00" <= ch <= "\u9fff")
    a_norm = {norm(r["expression"]) for r in auth}
    check(not [r for r in fab if norm(r["expression"]) in a_norm],
          "no fabricated row duplicates an authentic expression after punctuation stripping")

    print("structural rules")
    check(all(len(norm(r["expression"])) == 4 for r in fab if r["category"] == "chengyu"),
          "every fabricated chengyu is exactly four Chinese characters")
    check(all("——" in r["expression"] for r in fab if r["category"] == "xiehouyu"),
          "every fabricated xiehouyu has both parts")
    check(all(r["riddle"] and r["answer"] for r in rows if r["category"] == "xiehouyu"),
          "every xiehouyu row has riddle and answer split")
    check(all(r["paired_source_id"] for r in fab if r["strategy"] in ("WP", "SI")),
          "every WP/SI row is paired with a source expression")
    check(all(not r["paired_source_id"] for r in fab if r["strategy"] in ("SM", "CF")),
          "SM/CF rows are source-independent")
    check(all(r["paired_source_id"] in set(ids) for r in fab if r["paired_source_id"]),
          "every paired_source_id resolves to an authentic row")
    wp = [r for r in fab if r["strategy"] == "WP" and r["category"] == "chengyu"]
    check(all(r["char_overlap_with_source"] == "3" for r in wp),
          "every WP chengyu differs from its source in exactly one character")

    print("pairing after screening")
    pairs = {}
    for r in fab:
        if r["paired_source_id"]:
            pairs.setdefault(r["paired_source_id"], set()).add(r["strategy"])
    both = sum(1 for v in pairs.values() if {"WP", "SI"} <= v)
    print(f"  covering {len(pairs)}/300 authentic expressions; {both} keep a complete WP+SI pair, "
          f"{sum(1 for v in pairs.values() if len(v) == 1)} keep one, {300 - len(pairs)} keep none")
    check(both == 278, f"278 authentic expressions keep a complete WP+SI pair (got {both})")

    print("candidate pool")
    check(len(cands) == 3600, f"3,600 candidates (got {len(cands)})")
    check(sum(1 for c in cands if c["auto_status"] == "reject") == 66,
          "66 candidates rejected by automatic filtering")
    check(sum(1 for c in cands if c["selected"] == "1") == 1200, "1,200 candidates selected")
    check(sum(1 for c in cands if c["screening"] == "retained") == 1106, "1,106 candidates marked retained")
    check(sum(1 for c in cands if c["screening"] == "removed") == 94, "94 candidates marked removed")
    kept = {c["candidate_id"] for c in cands if c["screening"] == "retained"}
    gone = {c["candidate_id"] for c in cands if c["screening"] == "removed"}
    check(kept == {r["sample_id"] for r in fab}, "retained candidates match the released pool exactly")
    check(gone == {r["sample_id"] for r in rem}, "removed candidates match the screening table exactly")
    check(all(c["selected"] == "1" for c in cands if c["screening"] in ("retained", "removed")),
          "every screened candidate was selected in the first place")
    check(not [c for c in cands if c["auto_status"] == "reject" and c["selected"] == "1"],
          "no rejected candidate was selected")

    print("verdicts")
    check({r["human_verified"] for r in fab} == {"1"}, "all released fabricated rows carry verdict 1")
    check({r["human_verified"] for r in rem} == {"0"}, "all screened-out rows carry verdict 0")
    check({r["criterion"] for r in rem} <= {"C1", "C2", "C3", "C4", "C5"}, "criterion is a C1-C5 code")
    check(all(r["reason"] for r in rem), "every removed sample has a recorded reason")

    print()
    if fails:
        print(f"{len(fails)} check(s) failed")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
