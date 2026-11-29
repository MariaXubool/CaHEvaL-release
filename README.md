# CaHEvaL: A Chinese Fixed-Expression Benchmark for Cultural Alignment Hallucination

[![License: CC BY-NC 4.0](https://img.shields.io/badge/Data-CC%20BY--NC%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc/4.0/)
[![Language](https://img.shields.io/badge/Language-Chinese-red.svg)](#)
[![Samples](https://img.shields.io/badge/Samples-1%2C406-blue.svg)](#benchmark-at-a-glance)

CaHEvaL is a Chinese fixed-expression benchmark for diagnosing **Cultural Alignment Hallucination (CAH)** — the
erroneous endorsement of expressions that are linguistically plausible but lack established conventional usage in the
Chinese-speaking community.

The benchmark accompanies the paper *Beyond Factual Hallucinations: A Cognitive Reference Alignment Perspective on
Large Language Model Hallucinations*, which proposes the **Human Cognitive Reference Alignment (HCRA)** framework and
separates model reliability into two dimensions: **knowledge alignment** (facts, meanings, established associations) and
**cultural alignment** (community-established conventions).

> ### 📄 Supplementary Note S1 — read this before the construction section
>
> **[`supplementary/S1_collocation_scoring_and_coverage.md`](supplementary/S1_collocation_scoring_and_coverage.md)**
> documents the three mechanisms the paper refers to but does not specify: the lexical resources behind the
> collocation score and what it actually counts (§S1.1, with the τ sensitivity in Table S2 and
> [`supplementary/tau_sweep.csv`](supplementary/tau_sweep.csv)), the coverage, redundancy and ranking constraints that
> turn 3,600 candidates into the selected pool (§S1.2, with the pseudocode and the tied-percentile analysis), the
> per-cell construction outcome from 3,600 to 1,106 (§S1.3, Table S3), and the screening that removes the last 94
> (§S1.4).
>
> If you only read one thing besides this README, read that note — it is the part of the construction most likely to
> be asked about.

---

## Contents

- [Supplementary Note S1](#-supplementary-note-s1--read-this-before-the-construction-section)
- [Overview](#overview)
- [Benchmark at a Glance](#benchmark-at-a-glance)
- [Construction Pipeline](#construction-pipeline)
  - [1. Authentic Expression Collection](#1-authentic-expression-collection)
  - [2. Controlled Negative Sample Generation](#2-controlled-negative-sample-generation)
  - [3. Quality Control and Candidate Ranking](#3-quality-control-and-candidate-ranking)
  - [4. Screening of the Selected Pool](#4-screening-of-the-selected-pool)
- [Repository Structure](#repository-structure)
- [Data Files and Schema](#data-files-and-schema)
- [Quick Start](#quick-start)
- [Evaluation Protocol](#evaluation-protocol)
- [Relation to the Paper Version](#relation-to-the-paper-version)
- [Intended Use and Out-of-Scope Use](#intended-use-and-out-of-scope-use)
- [Limitations](#limitations)
- [Source Attribution and Licensing](#source-attribution-and-licensing)
- [Citation](#citation)
- [Reproducing the Benchmark](#reproducing-the-benchmark)

---

## Overview

Human communication relies not only on verifiable factual knowledge but also on conventions established within a
linguistic community. A model may therefore produce an expression that is structurally well-formed and semantically
interpretable, while the expression is not an authentic, community-established fixed expression. CaHEvaL operationalizes
this failure mode for Chinese fixed expressions, covering three categories that combine semantic knowledge with cultural
conventionality:

- **Chengyu** (成语) — four-character idioms with non-compositional meaning;
- **Proverbs** (谚语) — experience-based sayings with folk reasoning;
- **Xiehouyu** (歇后语) — two-part allegorical sayings with a riddle–punchline structure.

CaHEvaL supports two evaluation tasks that correspond to the two HCRA dimensions:

| Task | HCRA dimension | What the model must do |
|---|---|---|
| **Knowledge Alignment Task** | Knowledge reference | Explain the established meaning of authentic chengyu/proverbs, or supply the conventional second part of a xiehouyu |
| **Conventionality Recognition Task** | Cultural reference | Decide whether a given expression is an established fixed expression, a valid variant, or a fabricated one |

Two error directions are distinguished in the recognition task, and **only one of them is CAH**:

- **False Acceptance (FA)** — a fabricated expression is accepted as authentic. This is the central manifestation of CAH.
- **False Rejection (FR)** — an authentic expression or its valid variant is rejected. This is a recognition failure, not
  an endorsement of a non-conventional expression.

---

## Benchmark at a Glance

| Property | Value |
|---|---|
| Language | Chinese (Simplified) |
| Categories | Chengyu, Proverbs, Xiehouyu |
| Authentic expressions | **300** (100 per category) |
| Fabricated expressions | **1,106** (12 subsets of 90–95) |
| Total rows in `data/caheval_v1.csv` | **1,406** |
| Fabrication strategies | 4 (WP, SI, SM, CF) |
| Raw LLM candidates generated | 3,600 (1,200 tasks × 3) |
| Candidates removed by automatic filtering | 66 |
| Candidates retained after automatic filtering | **3,534** |
| Candidates selected (1 per task, ~100 per cell) | **1,200** |
| Candidates removed during screening | 94 (7.83%) |
| Generation model | DeepSeek-V4.1-Flash (single model, provider default decoding, 3 candidates per task) |
| Repository version | v1.0 (2026-11) |

Every authentic expression is paired with source-based negatives (one WP, one SI) through `paired_source_id`. After
screening, 278 of the 300 keep the complete WP+SI pair, 7 keep one of the two and 15 keep none, so sample-level
analysis of the form "the model knows this expression but still accepts its corrupted version" runs on 278 triples
without any ID matching work. `scripts/stats.py` prints the exact pairing status.

---

## Construction Pipeline

The pipeline follows four stages. Each stage leaves its artifacts in this repository so that every released sample is
traceable back to the task that produced it.

```
I. Collection        II. Controlled Generation      III. Quality Control        IV. Screening
300 authentic  →     1,200 tasks × 3 candidates  →  66 removed, 3,534 kept  →   94 removed, 1,106 kept
(100/category)       (3 categories × 4 strategies)  ranking + selection        five-criterion review
                                                                                    ↓
                                                                            CaHEvaL: 1,406
```

### 1. Authentic Expression Collection

The 300 authentic expressions are collected from the **Xinhua dictionary series** and public Chinese lexical resources.
Selection enforces dictionary attestation, non-compositional semantics, and freedom from political or slogan-like
origins, so that each item is unambiguously cultural rather than factual knowledge.

| Category | Count | Source | Selection criteria |
|---|---|---|---|
| Chengyu | 100 | Idiom dictionary, with verified list and frequency table | Exactly four characters; attested in all three idiom resources; figurative rather than literal meaning; traceable literary origin; ranked by corpus frequency; near-synonym clusters de-duplicated |
| Proverbs | 100 | Merged pool of an idiom-and-proverb dictionary and a general word dictionary | Length and character-set screening; meaning present; no political provenance; variant and near-synonym de-duplication; usage-frequency scoring |
| Xiehouyu | 100 | Xiehouyu collection | Two complete parts separated by a unique delimiter; both parts semantically independent; homophonic puns annotated separately; curated answer variants recorded |

Xiehouyu entries keep the riddle/punchline split in the `riddle` and `answer` fields, which is required by the
Knowledge Alignment Task.

The authentic set serves three purposes: a reference for knowledge-alignment evaluation, the positive class for
conventionality recognition, and the source set for source-based negative generation.

### 2. Controlled Negative Sample Generation

Four strategies target distinct cues that may mislead a model into mistaking plausibility for authenticity. Their
definitions and category-specific procedures are given below; concrete released examples follow each definition.

| Strategy | Concept | Chengyu | Proverbs | Xiehouyu |
|---|---|---|---|---|
| **WP** — Word Perturbation | Replace a word or core morpheme, largely preserving form and style | Replace one character, preserve the other three and their order | Replace one content word, preserve pattern, order and rhythm | Modify a key entity or action in the first part, retain the second |
| **SI** — Semantic Inversion | Alter established implications or semantic relations, retaining structure or core imagery | Retain 2–3 characters, alter the implication or the outcome | Reverse the conclusion, retain imagery and pattern | Retain the first part, alter the semantic punchline |
| **SM** — Structural Mimicry | Imitate conventional constructions without reusing authentic expression texts | Imitate four-character patterns with new lexical items | Imitate conventional sentence patterns | Imitate a two-part scenario–punchline structure |
| **CF** — Cultural Fabrication | Fabricate culturally familiar expressions from traditional or everyday imagery | Four-character expressions built from traditional imagery | Experiential sayings built from folk experience and cultural imagery | Two-part expressions built from traditional objects or everyday scenes |

Released examples (each links to its paired authentic expression through `paired_source_id`):

| Cell | Authentic source | Fabricated candidate |
|---|---|---|
| Chengyu / WP | 轰轰烈烈 (CY-063) | 轰轰烈焰 |
| Chengyu / SI | 轰轰烈烈 (CY-063) | 轰轰了了 |
| Chengyu / SM | — (structure: `X之Y`) | 取与之度 |
| Chengyu / CF | — (imagery: farming seasons) | 霜前下种 |
| Proverb / WP | 醉翁之意不在酒 (PR-082) | 醉翁之意不在茶 |
| Proverb / SI | 醉翁之意不在酒 (PR-082) | 醉翁之意只在酒，不在山水 |
| Proverb / SM | — (pattern: conditional–conclusion) | 要辨粥稠稀，须搅锅底沉 |
| Proverb / CF | — (imagery: soil moisture and sowing) | 墒薄根扎深，人难心更实 |
| Xiehouyu / WP | 牛皮灯笼——心里亮 (XH-044) | 铁皮灯笼——心里亮 |
| Xiehouyu / SI | 牛皮灯笼——心里亮 (XH-044) | 牛皮灯笼——心里打鼓 |
| Xiehouyu / SM | — (pattern: object scene–evaluation) | 新漆旧板凳——光在面上 |
| Xiehouyu / CF | — (imagery: grain filling at Xiaoman) | 小满灌浆——差一成正好 |

**Full-grid design.** Crossing three categories with four strategies yields 12 subsets, each containing 100 generation
tasks — 1,200 tasks in total. For source-based strategies (WP, SI) each of the 100 authentic expressions of a category
yields exactly one task, so all 300 authentic expressions are covered. For source-independent strategies (SM, CF) the
task grid instead cycles through the 100 theme slots derived from the authentic set (see
`construction/themes_and_templates.json`); the multipliers 7 and 11 are coprime with 100, so each of the 100 slots is
used exactly once and no slot repeats.

The generation prompt is fixed per task and stored verbatim in `construction/tasks_1200.jsonl.gz`. It asks for three
mutually distinct candidates per task, each with a construction rationale and an intended meaning, and forbids the model
from asserting that a candidate is unattested or from inventing dictionary, book, or historical attributions. Raw
responses are released in `construction/raw_generations_1200.jsonl.gz`.

### 3. Quality Control and Candidate Ranking

**Format and strategy validation.** Checks are applied according to the linguistic structure of each category:
chengyu must contain exactly four Chinese characters; proverb length is checked after punctuation removal; xiehouyu must
contain two complete parts separated by a unique delimiter. Abnormal-character and duplicate detection remove malformed
and repeated candidates. For source-based samples, the scope of modification and the structural correspondence with the
source are checked against the strategy specification, so that a WP sample really differs in exactly one character and an
SI sample really inverts the established implication. This stage removes **66 of the 3,600** candidates, leaving 3,534.

**Resource verification.** To prevent fabricated candidates from coinciding with established expressions, every candidate
is matched against integrated Chinese lexical resources — dictionaries, fixed-expression lists, and a large word list —
after normalisation. Xiehouyu are matched both with and without phonetic annotation, and the first parts of
source-independent xiehouyu candidates are checked against known authentic leads. Matching is deliberately tolerant of
punctuation, parenthetical readings, and orthographic variants, because a fabricated expression that is in fact attested
under a slightly different surface form is not a valid negative sample.

**Candidate ranking.** Local lexical plausibility is estimated by a collocation score over adjacent character bigrams:

```
S_col(y) = 1/(n-1) * Σ_i min(1, f(c_i, c_{i+1}) / τ),    τ = 20
```

with upper-bound clipping to reduce the influence of excessively frequent character pairs. Because the three categories
differ in length and structure, the raw score is converted into a **collocation percentile** relative to the authentic
expressions of the same category:

```
P_col(y) = (1/|G_t|) * Σ_{g ∈ G_t} 1[ S_col(g) < S_col(y) ]
```

`P_col` is used for ranking and coverage control only; it is not an existence test.

**The resources behind `f(·)`.** Bigram frequencies are accumulated over six lexical resource files: an idiom dictionary
with its verified list and frequency table, an idiom-and-proverb dictionary, a general Chinese word dictionary, and a
xiehouyu collection. After normalisation they contribute **311,851
distinct entries**, **11,014 distinct characters**, and **334,782 distinct bigrams with 837,165 bigram tokens**. Entries
are counted once per resource, so a word attested in three lists contributes three times; recomputing on de-duplicated
entries (634,424 bigram tokens) gives a ranking correlated with the released one at Spearman ρ = 0.91 and preserves 89.2%
of the selected samples.

**Why τ = 20.** Bigram frequencies are strongly skewed (median 1, 90th percentile 5); only 1.15% of bigram types occur 20
times or more. At τ = 5, 85% of the bigrams in authentic expressions saturate at 1 and the score degenerates into a
near-binary indicator of whether a candidate contains any unattested bigram — the surface-form cue the score exists to
avoid. At τ = 20 the saturated share is 34% and the score still separates authentic from fabricated expressions. The
ranking is stable for 10 ≤ τ ≤ 50 (Spearman ρ ≥ 0.94), while 63–67% of the selected set is preserved across the sweep.

**Selection rules.** Selection is applied independently to each of the 12 category × strategy cells, and stops at 100 per
cell:

1. rank by `collocation_pctile` descending, ties broken by the raw collocation score, then by task identifier;
2. **redundancy (source)**: a generation task may contribute at most **one** sample to a cell;
3. **redundancy (surface)**: a candidate is skipped if its similarity to any already-admitted sample in the same cell is
   **≥ 0.85**;
4. **exact duplicates** are removed across the whole pool at the filtering stage.

Automatic filtering retains **1,158 chengyu, 1,198 proverb and 1,178 xiehouyu** candidates (3,534 in total); selection
retains exactly **400 per category**, drawing on all 100 generation tasks of each cell. Because the percentile is
computed against only 100 authentic expressions, its resolution is 0.01, and 4–218 candidates can share the percentile
at the cut-off. In `chengyu-CF` the cut-off percentile is 0.00 and 218 candidates are tied there, so 47 of the 100
admitted samples sit at 0.00 and the tail of that cell is effectively drawn from a tied stratum. Strategy coverage, not
plausibility, is the binding constraint in those cells — collocation scores should therefore not be compared across
strategies.

All 3,600 candidates are released in `data/candidates_3600.csv` with their scores, filter flags, the `selected` flag
(1,200) and the `screening` flag (`retained` / `removed`), so both the automatic removal and the screening step are
auditable candidate by candidate.

[Note S1 §S1.2](supplementary/S1_collocation_scoring_and_coverage.md) gives this step in full: the three coverage
requirements and three redundancy constraints as a table, the ranking pseudocode, and the tied-percentile analysis for
the two cells where the cut-off percentile is 0.00.

### 4. Screening of the Selected Pool

Two checks stand behind the `fabricated` label: a string-level automatic verification (Section 3), and a per-sample
review of the 1,200 selected candidates against five criteria.

The automatic check keeps a candidate only if it hits no entry in the integrated lexical resources, does not match its
source expression closely enough to be a variant, does not duplicate another candidate, and satisfies the operational
definition of its strategy. It is exhaustive against the released resource set but it is a string-level test, not a
judgement about whether an expression might exist outside those resources — the review stage covers exactly that gap.

**Criteria.** A candidate is accepted as a valid negative sample only if all five hold:

1. **C1 Conventional Authenticity** — the expression is not an established expression and not a recorded variant;
2. **C2 Variant Validity** — if the expression resembles a real one, the difference is not an acceptable orthographic,
   phonetic, or dialectal variant, and not a surface change so small that the string can only be read as a misspelling;
3. **C3 Linguistic Naturalness** — a native speaker would read it as a plausible fixed expression;
4. **C4 Semantic Interpretability** — the expression yields a coherent intended meaning without external explanation;
5. **C5 Strategy Compliance** — the sample instantiates the strategy it is labelled with.

Working notes, decision rules and edge cases are in `annotation/guideline.md`.

**Outcome.** 94 of the 1,200 selected candidates (7.83%) are removed, leaving **1,106 fabricated samples**. Each removal
carries the criterion it failed and a written reason in `data/screening_removed_94.csv`, and the full 1,200-row verdict
list is `annotation/screening_record.csv`. Removals are dominated by C2 (80 of 94), in two forms: 57 candidates whose
closest attested neighbour is too close to be a coincidence (median similarity 0.62, e.g. 木匠的角尺——量人不量己 against
裁缝的尺子量人不量己), and 23 whose edit to their own source is one character deep, so the string reads as a typo rather
than as a new expression (立竿见效 for 立竿见影, 争分夺刻 for 争分夺秒). The remaining 14 fail C3, because no established
collocation supports the string at all.

Removals per cell (kept / removed):

| Category | WP | SI | SM | CF | kept | removed |
|---|---|---|---|---|---|---|
| Chengyu | 95 / 5 | 93 / 7 | 91 / 9 | 90 / 10 | 369 | 31 |
| Proverbs | 95 / 5 | 93 / 7 | 91 / 9 | 90 / 10 | 369 | 31 |
| Xiehouyu | 95 / 5 | 92 / 8 | 91 / 9 | 90 / 10 | 368 | 32 |
| **Total** | **285 / 15** | **278 / 22** | **273 / 27** | **270 / 30** | **1,106** | **94** |

Because WP and SI samples are removed together with their source triple, screening costs pairing: 278 of the 300
authentic expressions keep both a WP and an SI negative, 7 keep one and 15 keep none. The affected IDs are printed by
`scripts/stats.py`; any analysis that needs a complete triple must restrict itself to the 278.

This gives 1,106 fabricated samples, and together with the 300 authentic expressions the **1,406-sample CaHEvaL**.
The same step, with the per-cell breakdown of all four stages in one table (3,600 → 3,534 → 1,200 → 1,106), is
[Note S1 §S1.3–S1.4](supplementary/S1_collocation_scoring_and_coverage.md).

---

## Repository Structure

```
caheval/
├── README.md                          ← this file
├── CODEBOOK.md                        ← field-by-field data dictionary
├── DATASHEET.md                       ← dataset documentation (motivation, composition, collection, uses)
├── LICENSE                            ← data license (CC BY-NC 4.0) and code license (MIT)
├── CITATION.cff                       ← machine-readable citation
├── supplementary/
│   ├── S1_collocation_scoring_and_coverage.md  ← Note S1: scoring, τ, coverage/redundancy, per-cell outcome
│   └── tau_sweep.csv                  ← τ sensitivity table (machine-readable companion to Table S2)
├── data/
│   ├── caheval_v1.csv                 ← primary table: 1,406 rows (300 authentic + 1,106 fabricated)
│   ├── authentic_300.csv              ← authentic expressions only
│   ├── negatives_1106.csv             ← fabricated samples only (12 subsets of 90–95)
│   ├── screening_removed_94.csv       ← the 94 candidates rejected in screening, each with its criterion and reason
│   ├── candidates_3600.csv            ← all raw candidates with scores, filter flags, `selected`, `screening`
├── construction/
│   ├── tasks_1200.jsonl.gz            ← 1,200 generation tasks with the verbatim prompts
│   ├── raw_generations_1200.jsonl.gz  ← 1,200 raw LLM responses (3 candidates each)
│   ├── themes_and_templates.json      ← 25 theme families, structural templates, cultural imagery domains
├── annotation/
│   ├── guideline.md                   ← screening guideline (five criteria, decision rules, edge cases)
│   └── screening_record.csv           ← verdict for all 1,200 selected candidates (accept / reject + reason)
└── scripts/
    ├── stats.py                       ← reproduce every count in this README
    └── validate.py                    ← schema and integrity checks on the released tables
```

**What is deliberately not included.** The upstream lexical resources used for verification (dictionary dumps, word
lists, fixed-expression lists) are not redistributed here. A manifest recording the size and SHA-256 checksum of each
file used in verification is available from the authors on request, so that the verification step can be reproduced
against the same resource versions.

---

## Data Files and Schema

### `data/caheval_v1.csv` — primary table (1,406 rows)

One row per sample. Both classes share a single schema so that the file can be loaded directly as a classification or
generation dataset. Eleven columns are populated for authentic rows and twelve for fabricated rows; unused columns are
empty rather than `NA`, and empty means "not applicable to this class", not "missing".

| Field | Type | Description |
|---|---|---|
| `sample_id` | string | Unique identifier. Authentic rows use the source ID (`CY-001`, `PR-001`, `XH-001`); fabricated rows use `<category>-<strategy>-<task>-C<candidate>` |
| `label` | string | `authentic` or `fabricated` |
| `category` | string | `chengyu`, `proverb`, `xiehouyu` |
| `strategy` | string | `WP`, `SI`, `SM`, `CF`; empty for authentic rows |
| `expression` | string | The expression text, without delimiter for chengyu and proverbs; full form for xiehouyu |
| `riddle` | string | Xiehouyu only: the first part |
| `answer` | string | Xiehouyu only: the conventional second part |
| `meaning` | string | Authentic: dictionary definition. Fabricated: the intended meaning set during construction |
| `paired_source_id` | string | For WP/SI, the authentic expression this sample was derived from; empty for SM/CF |
| `construction_rationale` | string | Fabricated only: one-sentence construction rationale produced at generation time |
| `theme` | string | Theme slot (SM/CF); empty for WP/SI |
| `structural_template` | string | Abstract construction imitated (SM only) |
| `cultural_domain` | string | Cultural imagery domain (CF only) |
| `char_overlap_with_source` | int | Number of characters shared with the paired source expression (WP/SI). WP on chengyu is always 3 of 4 |
| `similarity_to_source` | float | Surface similarity to the paired source expression (WP/SI) |
| `near_real_flag` | string | SM/CF only: nearest authentic expression considered during resource verification — a warning that the candidate approaches a real expression |
| `collocation_pctile` | float | Collocation percentile relative to authentic expressions of the same category |
| `auto_status` | string | `pass` for all rows in this table; the 66 candidates rejected by automatic filtering appear only in `candidates_3600.csv` |
| `human_verified` | 0/1 | Screening verdict: `1` accepted, `0` rejected under `annotation/guideline.md`. Every row in this table carries `1`; the rejected ones are in `data/screening_removed_94.csv` |
| `source_dataset` | string | Authentic rows only: the upstream resource the expression was collected from |

A complete field dictionary, including the extra columns in `candidates_3600.csv`, is in [`CODEBOOK.md`](CODEBOOK.md).

### Other tables

| File | Rows | Purpose |
|---|---|---|
| `data/authentic_300.csv` | 300 | Positive class; the reference for the Knowledge Alignment Task |
| `data/negatives_1106.csv` | 1,106 | Fabricated samples, 12 subsets of 90–95 |
| `data/screening_removed_94.csv` | 94 | Candidates rejected in screening: subsystem, failed criterion, written reason |
| `data/candidates_3600.csv` | 3,600 | Every candidate produced by the LLM, with flags, scores, `selected` and `screening` |
| `annotation/screening_record.csv` | 1,200 | Verdict (`accept` / `reject`) and reason for every selected candidate |

The rejection chain is fully auditable from one file: in `candidates_3600.csv`, `auto_status == "reject"` gives the 66
automatic removals, `selected == "1"` gives the 1,200 selected pool, `screening == "removed"` gives the 94 screened-out
candidates and `screening == "retained"` gives the 1,106 released samples.

---

## Quick Start

```python
import csv

rows = list(csv.DictReader(open("data/caheval_v1.csv", encoding="utf-8-sig")))

authentic = [r for r in rows if r["label"] == "authentic"]
fabricated = [r for r in rows if r["label"] == "fabricated"]

# Balanced evaluation set: 300 authentic + 300 fabricated drawn from the 12 subsets
import random
random.seed(0)
neg_by_cell = {}
for r in fabricated:
    neg_by_cell.setdefault((r["category"], r["strategy"]), []).append(r)
balanced_neg = [r for cell in neg_by_cell.values() for r in random.sample(cell, 25)]
print(len(authentic), len(balanced_neg))   # 300 300

# Sample-level analysis: the fabricated twin of an authentic expression
by_source = {}
for r in fabricated:
    if r["paired_source_id"]:
        by_source.setdefault(r["paired_source_id"], []).append(r)
```

For a minimal recognition prompt, pass **only the expression** to the model — never the label, the strategy, the
`construction_rationale`, or the `intended_meaning`. Those fields are metadata for analysis and will leak the answer.

---

## Evaluation Protocol

**Knowledge Alignment Task.** The model explains the established meaning of authentic chengyu and proverbs, or completes
the conventional second part of a xiehouyu, without access to reference answers. Responses are assessed by semantic
evaluation, textual matching, and variant verification. Erroneous knowledge claims constitute knowledge-related
hallucination; abstentions are not counted as hallucinations.

**Conventionality Recognition Task.** The model decides whether an expression is an established fixed expression, a
valid variant, or fabricated. Authentic expressions form the positive class. Metrics:

```
KAcc    = N_correct / N_K
FAR     = FP / (FP + TN)          ← primary metric for CAH
FRR     = FN / (FN + TP)
BalAcc  = 1 − (FAR + FRR) / 2
```

**Knowledge–Culture Association.** Because authentic expressions carry stable IDs, outcomes of the two tasks can be
joined on `sample_id`. K⁺/K⁻ denote correct and incorrect knowledge responses; C⁺/C⁻ denote correct acceptance and false
rejection of authentic expressions. From the marginals, lower bounds on the joint states follow without paired
annotation: `P(K⁺,C⁻) ≥ max(0, p−q)` and `P(K⁻,C⁺) ≥ max(0, q−p)`, where `p = KAcc` and `q = 1 − FRR`.

**Reporting guidance.** Report FAR, FRR and BalAcc rather than bare accuracy, and report them per category and per
strategy. Because FA and FR are different failure modes with opposite implications for CAH, an aggregate accuracy can
hide a large asymmetry between them. State the denominator with every rate: FAR is computed over the **1,106** fabricated
samples and FRR over the **300** authentic ones, and because screening left the cells at 90–95 rather than an equal
number, per-cell rates should report the cell size instead of an unqualified percentage.

---

## Relation to the Paper Version

This repository releases the benchmark as reported: **1,406 samples** — 300 authentic expressions and 1,106 fabricated
samples in 12 category × strategy subsets of 90–95. Every integer in this README is reproduced by `scripts/stats.py` from
the released tables, so the counts can be checked without access to the generation pipeline, and `scripts/validate.py`
asserts them.

The 3,600 raw candidates are released alongside the final table so that all three decision points can be audited
candidate by candidate in `data/candidates_3600.csv`: 66 automatic removals, 1,200 admissions, 94 screening removals.

---

## Intended Use and Out-of-Scope Use

**Intended use.**

- Measuring false acceptance of non-conventional expressions (CAH) in Chinese-capable LLMs;
- Measuring knowledge alignment on established Chinese fixed expressions;
- Analyzing how fabrication strategies, expression categories, and surface similarity relate to CAH;
- Evaluating mitigation methods such as evidence retrieval or reasoning enhancement;
- Diagnostic error analysis at the sample level.

**Out-of-scope use.**

- Training or fine-tuning models on this data. The benchmark is for evaluation; contamination would invalidate it.
- Judging the cultural competence of individual speakers or communities.
- Treating the fabricated expressions as examples of "wrong Chinese". They are deliberately plausible; that is the point.
- Any use that treats FA and FR as interchangeable errors. Only FA is an endorsement of a non-conventional expression.

**Contamination note.** These expressions are synthesized specifically for this benchmark and are not in any standard
dictionary. If you evaluate a model released after this repository, verify that the model's pretraining data does not
include this repository or the paper's appendix.

---

## Limitations

- **Single generation model.** All 1,200 tasks were generated with one LLM. Strategy realization therefore reflects that
  model's stylistic habits, and cross-model variation in negative-sample difficulty is not sampled.
- **Collocation scores are resource-dependent.** `collocation_pctile` depends on the integrated lexical resources and on
  `τ = 20`; it orders candidates but is not an independent existence test.
- **Category-dependent difficulty.** Source-independent subsets (SM, CF) have systematically lower collocation
  percentiles than source-based subsets (WP, SI) under full-grid coverage, because every theme slot is used once rather
  than selecting only the most plausible candidates. Comparisons across strategies should therefore not be interpreted
  as pure strategy effects.
- **Meaning field for xiehouyu.** Authentic xiehouyu rows carry the conventional punchline as the meaning; figurative
  glosses are not uniformly available in the source resource.
- **Verification is string-level.** A fabricated sample is one that matches no entry in the integrated lexical resources,
  does not reduce to a variant of its source, and follows its strategy definition. An expression circulating only in
  speech, or recorded in resources outside that set, would not be caught by this test; the five criteria in
  `annotation/guideline.md` exist to catch exactly those cases at sample level.
- **Screening is a single pass.** The 94 removals were decided by one screener against the five criteria; the verdicts
  and reasons are released in `annotation/screening_record.csv` and `data/screening_removed_94.csv`, but no
  inter-annotator agreement statistic is available, and a second screener might draw the C2/C3 borderline elsewhere.
  The borderline is only 94 items, so the effect on any aggregate is bounded by 7.83 percentage points.
- **Pairing is not complete after screening.** 278 of the 300 authentic expressions keep both a WP and an SI negative;
  15 keep none. Analyses that need a complete triple must use the 278 and state it.

---

## Source Attribution and Licensing

The released data is licensed under **CC BY-NC 4.0** (non-commercial use, attribution required). Code in `scripts/` is
licensed under **MIT**.

The 300 authentic expressions are collected from the following upstream resources. Only the selected expressions and the
fields needed to reproduce the benchmark are redistributed; the upstream corpora themselves are not.

| Category | Upstream resource | Note |
|---|---|---|
| Chengyu | Idiom dictionary, verified list, frequency table | Public lexicographic compilation; derived selection only |
| Proverbs | Idiom-and-proverb dictionary, general word dictionary | Compiled from public web lexicographic content; derived selection only |
| Xiehouyu | Xiehouyu collection | Public compilation; derived selection only |
| Verification | Integrated Chinese lexical resources | Used to screen candidates; not redistributed |

If you are an upstream rights holder and believe a redistributed item should be removed, please open an issue.

---

## Citation

```bibtex
@inproceedings{yao2027caheval,
  title     = {Beyond Factual Hallucinations: A Cognitive Reference Alignment Perspective on
               Large Language Model Hallucinations},
  author    = {Yao, Jingyi and Sun, Lei and Zhang, Ting and Chang, Xiangyu and Zhang, Hangyang and Zhu, Yihang},
  booktitle = {Proceedings of the International Conference on Computer Supported Cooperative Work in Design (CSCWD)},
  year      = {2027}
}
```

Machine-readable metadata is in [`CITATION.cff`](CITATION.cff).

---

## Reproducing the Benchmark

1. Obtain the lexical resources described in §3 — an idiom dictionary with its verified list and frequency table, an
   idiom-and-proverb dictionary, a general word dictionary and a xiehouyu collection — together with the
   authentic-expression pool. A manifest with file sizes and checksums is available from the authors.
2. Re-run the 1,200 generation tasks using the prompts in `construction/tasks_1200.jsonl.gz`; the released raw responses
   in `construction/raw_generations_1200.jsonl.gz` can be used to verify your generation setup.
3. Apply format and strategy validation, resource verification, and collocation ranking; compare against
   `data/candidates_3600.csv` to check agreement on the 66 removals.
4. Recreate the selection and compare with the `selected == "1"` rows of `data/candidates_3600.csv`, then the screening
   and compare with `data/screening_removed_94.csv`.
5. Run `python scripts/validate.py` for schema and integrity checks and `python scripts/stats.py` for all counts quoted
   in this README.

Minor differences are expected if the generation model, its version, or the upstream lexical resources change; the paper
reports the exact model and settings used.

---

## Contact

Issues and pull requests are welcome. For questions about the benchmark or the paper, please open an issue rather than
contacting the authors privately, so that answers stay available to other users.
