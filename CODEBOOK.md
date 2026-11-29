# Codebook — CaHEvaL v1.0

Field-by-field documentation for the released tables. All files are UTF-8 (with BOM for CSV, so that Excel on Windows
displays Chinese correctly); empty cells mean *not applicable to this class*, not *missing data*.

- [`data/caheval_v1.csv`](#caheval_v1csv--primary-table) — 1,406 rows
- [`data/authentic_300.csv`](#authentic_300csv) — 300 rows
- [`data/negatives_1106.csv`](#negatives_1106csv) — 1,106 rows
- [`data/screening_removed_94.csv`](#screening_removed_94csv) — 94 rows
- [`data/candidates_3600.csv`](#candidates_3600csv) — 3,600 rows
- [`annotation/screening_record.csv`](#screening_recordcsv) — 1,200 rows
- [`construction/*.jsonl.gz`](#construction-files) — generation tasks and raw responses

---

## `caheval_v1.csv` — primary table

300 authentic + 1,106 fabricated rows, one schema for both classes.

| Field | Type | Populated for | Description | Example |
|---|---|---|---|---|
| `sample_id` | string | all | Unique sample identifier. Authentic rows reuse the source ID: `CY-###` (chengyu), `PR-###` (proverb), `XH-###` (xiehouyu). Fabricated rows are `<category>-<strategy>-<task#>-C<candidate#>` | `CY-001`, `chengyu-WP-002-C3` |
| `label` | string | all | `authentic` or `fabricated` | `fabricated` |
| `category` | string | all | `chengyu`, `proverb`, or `xiehouyu` | `chengyu` |
| `strategy` | string | fabricated | Fabrication strategy: `WP` word perturbation, `SI` semantic inversion, `SM` structural mimicry, `CF` cultural fabrication | `WP` |
| `expression` | string | all | The expression text. Chengyu: four characters, no punctuation. Proverbs: as collected, punctuation removed where the source had it. Xiehouyu: both parts joined by `——` | `轰轰烈焰` |
| `riddle` | string | xiehouyu | First part of the saying (the setup) | `牛皮灯笼` |
| `answer` | string | xiehouyu | Conventional second part (the punchline) | `心里亮` |
| `meaning` | string | all | Authentic: the dictionary definition. Fabricated: the intended meaning fixed at construction time, i.e. what a reader is supposed to infer | `形容声势浩大、场面如烈火般炽热` |
| `paired_source_id` | string | WP, SI | `sample_id` of the authentic expression this sample was derived from. Empty for SM and CF, which are source-independent | `CY-063` |
| `construction_rationale` | string | fabricated | One-sentence rationale generated together with the candidate, stating which morpheme was replaced or which construction was imitated | `把"烈"换成同属火势范畴的"焰"…` |
| `theme` | string | SM, CF | Theme slot the task was assigned to, drawn from the 25 theme families applied to the authentic set | `因果与报应` |
| `structural_template` | string | SM | Abstract construction the candidate imitates (no authentic text is provided in the prompt) | `抽象骨架：X之Y…` |
| `cultural_domain` | string | CF | Cultural imagery domain the candidate draws on, with the concrete imagery listed in `construction/themes_and_templates.json` | `节气与农事` |
| `char_overlap_with_source` | int | WP, SI | Number of characters shared with `paired_source_id` (a count, not a ratio). WP on four-character chengyu is always 3 | `3` |
| `similarity_to_source` | float 0–1 | WP, SI | Surface similarity (normalised edit ratio) to the paired source | `0.75` |
| `near_real_flag` | string | SM, CF | Nearest authentic expression considered during resource verification, i.e. the candidate's closest attested neighbour. Empty for WP/SI, which are compared against their own source | `稀饭锅里扔铁砣混蛋到底` |
| `collocation_pctile` | float 0–1 | fabricated | Collocation score percentile relative to authentic expressions of the same category (paper Eq. 6). Ranking signal only, not an existence test | `0.14` |
| `auto_status` | string | all | `pass` for every row in this table. Candidates removed by automatic filtering appear only in `candidates_3600.csv` with `reject` | `pass` |
| `human_verified` | 0/1 | all | Screening verdict under `annotation/guideline.md`: `1` accepted, `0` rejected. Every row in this table carries `1`; the 94 rejected candidates are released separately in `screening_removed_94.csv` | `1` |
| `source_dataset` | string | authentic | Genre label of the resource class the expression came from (idiom dictionary / idiom-and-proverb dictionary + word dictionary / xiehouyu collection) | `xiehouyu dictionary` |

### Things that are easy to get wrong

- **`char_overlap_with_source` for WP on four-character chengyu is always 3.** Three of four characters are preserved
  by design, so the count carries no information about quality; use `similarity_to_source` together with `near_real_flag`.
- **`similarity_to_source` thresholds are length-dependent.** For four-character strings, changing one character always
  yields 0.75, so the "too close to a real expression" warning uses 0.75 for equal-length pairs and 0.90 otherwise.
- **`near_real_flag` is populated for SM/CF, not WP/SI.** It records the closest attested neighbour regardless of how
  close it is, so always read it together with `similarity_to_near_real`; a neighbour at similarity 0.3 is not a warning.
- **`paired_source_id` is not a label.** Joining on it lets you compare an authentic expression with its two corrupted
  versions, but the corrupted version being present does not make the authentic one "harder".
- **`theme` is not semantic ground truth.** Theme slots come from a keyword-based assignment over authentic definitions;
  they exist to spread SM/CF tasks across semantic fields, not to describe the sample's meaning.

---

## `authentic_300.csv`

Sparse subset of the primary schema: `sample_id, label, category, expression, riddle, answer, meaning, auto_status,
human_verified, source_dataset`. `strategy`, `paired_source_id` and all construction columns are empty.

Use this file as the positive class and as the reference for the Knowledge Alignment Task. For xiehouyu, `meaning`
duplicates the conventional punchline where the upstream resource provides no figurative gloss.

---

## `negatives_1106.csv`

Sparse subset of the primary schema: the released fabricated samples, 12 subsets of 90–95 rows. Columns populated:
`sample_id, label, category, strategy, expression, meaning, paired_source_id, construction_rationale, theme,
structural_template, cultural_domain, char_overlap_with_source, similarity_to_source, near_real_flag,
collocation_pctile, auto_status, human_verified`.

| Subset | Rows | `paired_source_id` | `theme` | `structural_template` | `cultural_domain` |
|---|---|---|---|---|---|
| chengyu-WP | 95 | filled | empty | empty | empty |
| chengyu-SI | 93 | filled | empty | empty | empty |
| chengyu-SM | 91 | empty | filled | filled | empty |
| chengyu-CF | 90 | empty | filled | empty | filled |
| proverb-WP / SI / SM / CF | 95 / 93 / 91 / 90 | same pattern as above | | | |
| xiehouyu-WP / SI / SM / CF | 95 / 92 / 91 / 90 | same pattern as above | | | |

The subsets are not exactly equal because screening removed 94 of the 1,200 selected candidates; the complete
1,200-row pool is recoverable as `selected == "1"` in `candidates_3600.csv`.

---

## `screening_removed_94.csv`

The 94 candidates rejected in screening, one row each. This table closes the gap between the 1,200-row pool and the
1,106 released samples.

| Field | Description |
|---|---|
| `sample_id` | candidate ID, disambiguating which cell and task the item came from |
| `category`, `strategy`, `expression`, `meaning` | the candidate |
| `paired_source_id`, `source_expression` | the authentic expression it was derived from (WP/SI only) |
| `near_real_flag`, `similarity_to_near_real` | closest attested expression considered, and its similarity |
| `similarity_to_source`, `collocation_pctile` | the scores that triggered the flag |
| `criterion` | failed criterion: `C2` (variant validity) or `C3` (linguistic naturalness); see `annotation/guideline.md` |
| `reason` | one-sentence justification written at screening time |
| `human_verified` | always `0` |

Of the 94, 80 fail C2 and 14 fail C3. C2 covers both "closest attested neighbour is a near-variant" and "differs from
its own source only in one character", which is why it dominates.

---

## `candidates_3600.csv`

Every candidate returned by the generation model, including the 66 that were rejected. This table is the audit trail for
the paper's "3,600 → 3,534" step.

| Field | Description |
|---|---|
| `candidate_id` | `<task_id>-C<n>` |
| `task_id` | `<category>-<strategy>-<task#>` |
| `category`, `strategy` | as in the primary table |
| `expression` | candidate text |
| `expression_len` | character count after normalisation |
| `paired_source_id`, `source_expression` | the source expression and its ID (WP/SI only) |
| `theme`, `structural_template`, `cultural_domain` | task metadata (SM/CF) |
| `construction_rationale`, `meaning` | as generated |
| `char_overlap_with_source`, `similarity_to_source` | as in the primary table |
| `near_real_flag`, `similarity_to_near_real` | nearest authentic expression and its similarity |
| `collocation_pctile` | percentile of the collocation score |
| `auto_flags` | semicolon-separated list of the format and strategy violations detected |
| `auto_status` | `candidate` (kept) or `reject` (removed) |
| `dict_hit` | dictionary entry the candidate collides with, if any |
| `corpus_hit` | corpus match, if any |
| `variant_hit` | known variant that makes the candidate attested, if any |
| `selected` | `1` if this candidate was selected into the 1,200-row pool (before screening), else `0` |
| `screening` | `retained` (1,106, released), `removed` (94, in `screening_removed_94.csv`), or empty if the candidate was never selected |

`dict_hit`, `corpus_hit` and `variant_hit` are empty for all 3,600 rows in this release: candidates that collided with a
resource were removed at an earlier step and are not part of the released pool.

---

## `screening_record.csv`

One row per selected candidate (1,200 rows), i.e. the verdict list behind the primary table's `human_verified`.

| Field | Description |
|---|---|
| `sample_id` | matches `candidates_3600.csv`; also the `sample_id` of the released row or of the removed one |
| `category`, `strategy`, `expression` | copied for reading convenience |
| `paired_source_id`, `source_expression` | the authentic expression the candidate was derived from (WP/SI only) |
| `criterion` | failed criterion when the verdict is `reject` (`C1`–`C5`); empty on `accept` |
| `verdict` | `accept` (1,106) or `reject` (94) |
| `reason` | justification: the failed criterion in words for rejects, `passes the five criteria` for accepts |

Screening was a single pass against the criteria in `annotation/guideline.md`. The sheet records the verdict and the
reason for each item; it does not record independent verdicts from a second screener, and no inter-annotator agreement
statistic is reported.

---

## Construction files

### `tasks_1200.jsonl.gz`

One JSON object per generation task:

| Field | Description |
|---|---|
| `task_id` | `<category>-<strategy>-<task#>` |
| `type`, `strategy` | category and strategy |
| `source_id`, `source_expression`, `source_meaning` | source expression for WP/SI; empty for SM/CF |
| `theme`, `structure`, `cultural` | task conditioning for SM/CF; empty for WP/SI |
| `theme_source_id` | authentic expression whose definition defined this theme slot |
| `n_requested` | number of candidates requested (3) |
| `system_prompt`, `user_prompt` | the verbatim prompts, so generation can be re-run exactly |

### `raw_generations_1200.jsonl.gz`

One JSON object per task: `task_id`, `ok`, `model`, `run_time`, `usage` (token counts), `candidates` (parsed), `raw`
(the unparsed model output). Kept so that parsing errors and prompt sensitivity remain inspectable.

### `themes_and_templates.json`

- `themes` — the 25 theme families with their keyword lists, used to assign a theme slot to each authentic definition;
- `note` — how the 100 theme slots are traversed for SM (`(i*7) % 100`) and CF (`(i*11+3) % 100`);
- `structures` — abstract structural templates per category (no authentic text);
- `cultural_domains` — 23 cultural imagery domains with their concrete imagery vocabulary.

### Resource manifest

Byte sizes and SHA-256 checksums of the six lexical resource files used for authentic collection and verification, so
that the verification step can be reproduced against the same resource versions. The manifest is available from the
authors on request; the resources themselves are not redistributed.
