# Supplementary Note S1 — Collocation Scoring, Percentile Coverage and Redundancy Constraints

This note documents the mechanisms referred to in §IV-C of the paper but not specified there: the lexical resources
behind the collocation score and the quantity it aggregates, the choice of the saturation threshold, the exact form of
the coverage, redundancy and ranking constraints that turn 3,600 candidates into the selected pool, and the screening
step that reduces that pool to the released negative samples. Every count below is reproducible from the released tables
with `scripts/stats.py`; the notation follows the paper (Eq. 5 for the collocation score, Eq. 6 for its percentile).

---

## S1.1 Resource base and the collocation score

The score is computed over six lexical resource files.

**Table S1.** Integrated lexical resources, by role.

| Resource | Distinct entries |
|---|---|
| Idiom dictionary | 30,884 |
| Verified idiom list | 7,208 |
| Idiom frequency table | 8,519 |
| Idiom-and-proverb dictionary | 30,298 |
| General word dictionary | 264,370 |
| Xiehouyu collection | 14,031 leads, 18,386 punchline variants |
| **Total** | **311,851 distinct / 373,784 slots** |

Normalisation strips punctuation and parenthetical phonetic glosses and reduces every entry to its character string.
Two consequences matter for Eq. (5): homophonic xiehouyu are indexed under both their annotated and their unannotated
form (1,394 entries), and a xiehouyu contributes its lead and its punchline as separate entries. The resulting bigram
table holds 334,782 types and 837,165 tokens, over an inventory of 11,014 characters.

The quantity entering Eq. (5) is an **attestation count**. For a bigram *b*, *f*(*b*) is the number of dictionary
entries containing *b*, accumulated over the integrated resources without cross-resource de-duplication; an expression
listed by three dictionaries therefore contributes three times, and 90.2% of distinct expressions are attested by a
single resource. The accumulation reflects that independent lexicographic listing is itself evidence of conventionality,
with the caveat that the six files are not mutually independent, since several of them are compiled from overlapping
sources, so *f* is neither a corpus frequency nor a calibrated probability. Counting each expression once changes 73.0%
of candidate scores (median change −0.04) and leaves the ranking essentially intact (Spearman ρ = 0.91, 89.2% of the
selected pool reproduced), while reducing the separation between authentic and fabricated strings from AUC 0.84 to 0.72.
The score is consequently used only to order candidates within a cell, never as a filter: no candidate was removed for a
low score, and all 3,600 candidates are released with their scores.

**Table S2.** Sensitivity to the saturation threshold τ.

| τ | AUC (authentic vs all candidates) | Authentic bigrams saturated | ρ vs τ = 20 | Pool overlap (of 1,200) |
|---|---|---|---|---|
| 5 | 0.956 | 0.85 | 0.874 | 920 |
| 10 | 0.911 | 0.57 | 0.957 | 1,066 |
| 15 | 0.871 | 0.42 | 0.991 | 1,148 |
| **20** | **0.844** | **0.34** | **1.000** | **1,194** |
| 30 | 0.806 | 0.24 | 0.984 | 1,123 |
| 50 | 0.761 | 0.14 | 0.939 | 1,058 |
| 100 | 0.723 | 0.07 | 0.884 | 997 |

Machine-readable: [`tau_sweep.csv`](tau_sweep.csv).

Bigram frequencies are strongly skewed: median 1, 90th percentile 5, and only 1.15% of types (3,858 of 334,782) occur
20 times or more. τ = 20 is chosen as a resolution control rather than by maximising discrimination. At τ = 5, 85% of
the bigrams in authentic expressions saturate at 1 and the score degenerates towards a near-binary indicator of whether
a candidate contains any unattested bigram, which is the surface-form cue the score is designed to avoid; at τ = 20 the
saturated share falls to 34% while the score still separates the two classes. The ranking is stable for 10 ≤ τ ≤ 50
(ρ ≥ 0.94), and the selected set changes only in its tail: 920 of 1,200 samples are preserved at τ = 5 and 997 at
τ = 100, so τ shifts which plausible candidates are drawn without altering the composition of the benchmark.

---

## S1.2 Coverage, redundancy and ranking

Selection runs independently on each of the 12 category × strategy cells and combines three coverage requirements with
three redundancy constraints.

| Requirement | Definition | Realised |
|---|---|---|
| Cell coverage | 100 samples in every category × strategy cell | 12/12 cells |
| Source coverage | every authentic expression receives one WP and one SI negative | 300/300 in the pool |
| Theme coverage | each of the 100 theme slots used once per synthetic cell (steps 7 and 11, both coprime with 100) | 100/100 |
| R1 source concentration | at most one sample per generation task within a cell | max 1; all 100 tasks used |
| R2 within-cell similarity | a candidate whose `SequenceMatcher` ratio to any admitted sample is ≥ 0.85 is skipped | applied per cell |
| R3 pool duplication | candidates identical after punctuation removal are dropped | 5 removed |

Ordering is lexicographic: collocation percentile descending, then raw collocation score descending, then task
identifier, so ties are resolved deterministically.

```
for cell in 12 cells:
    pool = [c for c in candidates if c.auto_status == "candidate"]
    pool.sort(key = (-collocation_pctile, -collocation_score))   # stable; third key = task_id
    picked = []
    for c in pool:
        if len(picked) == 100: break
        if picks[c.task] >= 1: continue                          # R1
        if max_sim(c, picked) >= 0.85: continue                  # R2
        picked.append(c); picks[c.task] += 1
```

The percentile is computed against the 100 authentic expressions of the same category, so its resolution is 0.01 and
ties at the cut-off are unavoidable: between 4 and 218 candidates share the cut-off percentile in a cell. In the
`chengyu` × CF cell the cut-off is 0.00 with 218 candidates tied there, of which 47 are admitted to the pool and 37 of
those survive screening. Across the release, 151 of the 1,106 samples (13.7%) carry a percentile of 0.00 — 190 of the
1,200 before screening — concentrated in the two synthetic-strategy cells (SM 68, CF 67) rather than in the source-based
ones (SI 9, WP 7). For those samples the score supplies no within-cell ordering and the cell is effectively sampled from
a tied stratum. Coverage of the four strategies, rather than plausibility, is the binding constraint by design;
percentiles are therefore read within a cell and never compared across cells or strategies.

---

## S1.3 Per-cell construction outcome

**Table S3.** Candidates per cell, from generation to the released samples.

| Category | Strategy | Generated | Passed | Auto-removed | Selected | Review-removed | Released | Median percentile |
|---|---|---|---|---|---|---|---|---|
| chengyu | WP | 300 | 294 | 6 | 100 | 5 | 95 | 0.28 |
| chengyu | SI | 300 | 297 | 3 | 100 | 7 | 93 | 0.30 |
| chengyu | SM | 300 | 277 | 23 | 100 | 9 | 91 | 0.11 |
| chengyu | CF | 300 | 290 | 10 | 100 | 10 | 90 | 0.01 |
| proverb | WP | 300 | 298 | 2 | 100 | 5 | 95 | 0.35 |
| proverb | SI | 300 | 300 | 0 | 100 | 7 | 93 | 0.28 |
| proverb | SM | 300 | 300 | 0 | 100 | 9 | 91 | 0.07 |
| proverb | CF | 300 | 300 | 0 | 100 | 10 | 90 | 0.08 |
| xiehouyu | WP | 300 | 296 | 4 | 100 | 5 | 95 | 0.47 |
| xiehouyu | SI | 300 | 299 | 1 | 100 | 8 | 92 | 0.23 |
| xiehouyu | SM | 300 | 291 | 9 | 100 | 9 | 91 | 0.02 |
| xiehouyu | CF | 300 | 292 | 8 | 100 | 10 | 90 | 0.02 |
| **Total** | | **3,600** | **3,534** | **66** | **1,200** | **94** | **1,106** | |

Automatic filtering removes 66 candidates (1.83%). The reasons, counted with multiple labels allowed, are: resemblance
to a real expression within the length-dependent threshold (33), a real expression reused as the lead of a fabricated
xiehouyu (15), a hit in the local dictionary (9), duplication (5), two-character substitution (3), rare characters (3),
no character in common with the source (2), no modification (1), collision with a gold item (1), non-four-character
form (1). Removal is concentrated in one cell: `chengyu` × SM accounts for 23 of the 66, almost all cases where
structural mimicry landed on an existing four-character idiom.

---

## S1.4 Screening of the selected pool

Every selected candidate is then read against five criteria (C1 conventional authenticity, C2 variant validity,
C3 linguistic naturalness, C4 semantic interpretability, C5 strategy compliance; see
[`../annotation/guideline.md`](../annotation/guideline.md)). 94 of the 1,200 candidates (7.83%) are rejected, leaving the
1,106 released negatives.

Of the 94, 80 fail **C2** in one of two forms: 57 whose nearest attested expression is too close to be coincidental
(median surface similarity 0.62), and 23 whose edit to their own source is a single character, so the string reads as a
typographical error rather than as an independent expression. The remaining 14 fail **C3**: no established collocation
supports the string. Each rejection is released with its criterion and a written reason in
[`../data/screening_removed_94.csv`](../data/screening_removed_94.csv), and all 1,200 verdicts are in
[`../annotation/screening_record.csv`](../annotation/screening_record.csv).

Screening was a single pass over the criteria, so no inter-annotator agreement statistic is reported. Because WP and SI
samples are rejected together with their source triple, the 300 complete source triples of the pool become 278; 7
authentic expressions keep one source-based negative and 15 keep none. `scripts/stats.py` prints the pairing status and
the affected IDs (22 in total).

---

## S1.5 Reproduction

`scripts/stats.py` recomputes every count in Tables S1–S3 and in the repository README from the released tables, and
`scripts/validate.py` asserts the same numbers structurally (1,106 = 1,200 − 94, per-cell counts, disjointness of the
kept and removed sets, absence of fabricated/authentic overlap). The sensitivity analyses in Table S2 and the
de-duplication comparison require the integrated lexical resources, which are not redistributed with the benchmark; the
scripts that produce them are available from the authors on request.
