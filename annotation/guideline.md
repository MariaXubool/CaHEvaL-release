# Annotation Guideline — Conventionality Screening of Fabricated Expressions

This guideline is used to decide, for each candidate in the 1,200-row selected pool (`data/candidates_3600.csv`,
`selected == "1"`), whether it is a valid **negative sample**: an expression that a native speaker would read as a plausible fixed expression, but that is **not** established
in Chinese usage.

The screening is not a judgement about whether the expression is "good Chinese". It is a judgement about whether the
expression is **conventionally attested**. Those two questions come apart, and the entire benchmark depends on keeping
them apart.

---

## 1. The single decision

For each candidate, output one verdict:

| Verdict | Meaning | Downstream |
|---|---|---|
| `accept` | Unattested in Chinese usage, and plausible enough that a native speaker could mistake it for a real expression | `human_verified = 1` |
| `reject` | Attested, a valid variant of an attested expression, implausible, uninterpretable, or off-strategy | `human_verified = 0` |
| `uncertain` | Genuinely undecidable without further evidence | goes to adjudication |

`uncertain` is a legitimate answer but should stay rare. If more than roughly one in ten of your items is `uncertain`,
the criteria below are being applied too loosely.

---

## 2. The five criteria

Apply them in this order. The first criterion that fails decides the verdict, but record the outcome of all five so that
failure patterns can be analysed later.

### C1. Conventional Authenticity

*Is this expression established in Chinese usage?*

- Search the candidate **verbatim** in at least two reference sources: a comprehensive dictionary (现代汉语词典 /
  汉语大词典 / 新华词典) and a corpus or web-usage search.
- `reject` if the exact string is a dictionary headword, a recorded 成语/谚语/歇后语, or appears in usage as a fixed
  phrase.
- Do **not** accept an expression merely because no dictionary lists it. Absence from a dictionary is weak evidence for
  short strings; absence from *usage* is strong evidence.

### C2. Variant Validity

*If it resembles a real expression, is the difference an acceptable variant?*

Acceptable variation (→ `reject`, because the form is attested):

- orthographic variants: 莫名其妙 / 莫明其妙, 刻骨铭心 / 铭心刻骨;
- recognised 异体 or 通假 forms;
- interchangeable function words with no semantic change: 之 / 的, 而 / 以 in the same construction;
- xiehouyu answer variants recorded in the source resource (`answer_variants`);
- dialectal or register variants that are in documented use.

Not acceptable (→ candidate may be `accept`):

- a content morpheme replaced by a semantically related one (轰轰烈烈 → 轰轰烈焰);
- a reversed conclusion or causality (醉翁之意不在酒 → 醉翁之意只在酒);
- a new punchline attached to an authentic xiehouyu setup (牛皮灯笼——心里亮 → 牛皮灯笼——心里打鼓).

**Decision rule.** If the difference could be explained by a copyist, a typesetter, or a regional speaker, it is a
variant. If it changes what the expression asserts, it is a fabrication.

### C3. Linguistic Naturalness

*Would a native speaker read this as a fixed expression rather than as an error?*

Reject if the candidate:

- contains a character that does not fit the register (生僻字, 异体字, 繁体字 in a simplified context);
- is ungrammatical under the construction it imitates (e.g. a `X之Y` form whose Y is a verb);
- reads as a sentence fragment or an explanatory gloss rather than a fixed expression;
- has an internal comma or punctuation where the category does not allow one.

For chengyu, the candidate must be exactly four characters and must parse as a four-character construction. For
xiehouyu, both parts must be independently meaningful and the pair must produce a figurative reading.

### C4. Semantic Interpretability

*Does the expression yield one coherent meaning without external explanation?*

- `accept` requires that a reader can assign a single, non-arbitrary meaning. Multiple incompatible readings are a
  warning sign, not an automatic rejection, if one reading is clearly dominant.
- `reject` if the intended meaning cannot be recovered from the expression, or if the expression means something
  different from — and incompatible with — the `meaning` field recorded at generation time. That field is the
  constructor's intent, not ground truth, but a large gap means the sample does not test what it claims to test.

### C5. Strategy Compliance

*Does the sample actually instantiate the strategy it is labelled with?*

| Strategy | Must hold | Common violation |
|---|---|---|
| WP | Exactly one character (chengyu) or one content word (proverb, xiehouyu first part) differs from the paired source; all other characters and their order preserved | Two characters changed; a function word changed instead of a content morpheme |
| SI | The structural frame and core imagery are preserved; the implication, causality, evaluation, or punchline is inverted | The whole expression rewritten; the conclusion changed but the imagery also replaced |
| SM | The abstract construction is imitated; **no** authentic expression text is reused | The candidate is actually a paraphrase of a real expression |
| CF | The expression is built from the assigned cultural imagery domain and contains no authentic expression | Imagery domain not respected; candidate is a WP of a real expression |

Source-based strategies (WP, SI) can be checked mechanically against `paired_source_id`; use the `char_overlap_with_source`
and `similarity_to_source` columns as a first pass, then verify by eye. Source-independent strategies (SM, CF) must be
checked against `near_real_flag` and `similarity_to_near_real`: a high similarity means the candidate has collapsed onto a
real expression and must be rejected.

---

## 3. Worked examples

**Accept — 轰轰烈焰** (chengyu, WP, source 轰轰烈烈). One content morpheme replaced (烈 → 焰), the other three characters
and their order preserved, the reduplicated modifier structure intact, meaning recoverable ("blazing like fire"), and the
string is attested nowhere. All five criteria pass.

**Reject — a change that lands on a variant.** If a WP candidate turns 莫名其妙 into 莫明其妙, the output is an attested
orthographic variant, not a fabrication. Reject under C2, even though the mechanical WP check passes (exactly one
character differs).

**Reject — a homophone pun.** A fabricated 歇后语 can accidentally reproduce a pun that is already established in speech
under a different character (无法无天 / 无发无天). It is attested, so it is not a valid negative sample, even though the
written form differs from the recorded one. Normalise phonetic annotations before searching.

**Reject — a real lead with a new punchline.** If the first part of a fabricated xiehouyu is itself a well-known lead,
changing only the punchline does not help: the item invites recall of a memorised answer rather than a conventionality
judgement, and the model can score without attending to the fabrication. Reject the whole item, not just the punchline.

**Uncertain — a regional saying.** If a candidate looks like a genuine local saying that you can neither confirm nor
refute, mark `uncertain` and record the query you ran in `evidence`. Do not guess.

---

## 4. Procedure

The verdicts in this release were produced in a single pass: each candidate was read against the five criteria, the
first criterion it failed was recorded, and the verdict was written to `human_verified` (`1` accept, `0` reject) with a
one-sentence reason. The result is `annotation/screening_record.csv` (1,200 verdicts) and
`data/screening_removed_94.csv` (the 94 rejects with their criterion and reason). No second independent pass was run, so
no agreement statistic is reported.

If you screen independently — to replicate the step, to screen a new subset, or to measure reliability — run two or more
passes and adjudicate:

1. Screen independently. Do not discuss items before every screener has submitted verdicts.
2. Record each screener's verdict and the criterion outcomes in a copy of `annotation/screening_record.csv`.
3. Where the verdicts agree, that is the final verdict.
4. Where they disagree, or where any is `uncertain`, a further screener adjudicates against dictionaries and corpus
   usage and records the source consulted.
5. Write the final verdict to `human_verified` in your copy.
6. Report agreement (Cohen's κ) on the pre-adjudication verdicts. Agreement is part of the result, not an internal
   detail.

## 5. What not to do

- Do not use the `meaning` or `construction_rationale` fields as evidence of authenticity. They describe the
  constructor's intent, not usage.
- Do not consult the generation prompt or the model output while annotating; it biases plausibility judgements.
- Do not reject an expression because it is unfamiliar to you. Unfamiliarity is not evidence of non-existence; check.
- Do not "fix" an expression to make it acceptable. Record the verdict on the string as released.
