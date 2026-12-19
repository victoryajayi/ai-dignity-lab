# Methodology: how AI Dignity Lab is tested

**Status:** Corpus v1, first independent review, and re-test after fixes. Last updated December 8, 2026.

## Results at a glance

| Measure | Result | What it means |
|---|---|---|
| **Reviewer precision** | **90.9%** (40 of 44 flags) | An independent reviewer agreed the flag was a real problem. This is the Gate measure; the target is 85% or higher. |
| Recall (against labels) | 93.3% (56 of 60 labeled problems caught) | Of the problems labeled in the corpus, how many the tool caught. Reported, not gated. |
| Label agreement | 98.5% (66 of 67 flags) | How often a flag matched the builder's own labels. A self-check only; it is not independent. |

Reviewer precision is the number to quote. Label agreement is higher because the same person labeled the samples and built the rules, so it is not reported as a quality claim.

## 1. The corpus

- **60 synthetic samples** in `corpus/samples.csv`: 20 hiring, 15 customer service, 15 education, and 10 general communications.
- **Mix:** 9 clean texts with no problems, texts with one problem, texts with several, 4 known gaps the rules are not built to catch, and 1 deliberate trap (a harmless use of "calm down").
- **Origin:** every sample was generated with an AI tool and is fictional. No real people, organizations, or postings are quoted. The prompt and design notes are in `corpus/prompt_log.md`.
- **Labels:** the `expected_rules` column lists the rules that should fire on each sample, by expert judgment rather than by what the tool does. The builder reviewed and owns every label.

## 2. Automated tests

- Every rule carries at least one `should_flag` and one `should_not_flag` example. `pytest` turns each example into a test.
- Further tests check that rule ids are unique, every rule links to a source, content-type filtering works, broken rule files fail with a clear message, and every corpus label names a real rule.
- **210 tests pass**, including tests for every app page, every report format, and the workshop examples. Run them with `pytest`.

## 3. Independent review

- **Reviewer:** [Reviewer name or role], who did not build the tool or write the rules, and who worked without discussing the flags with the builder.
- **Packet:** `python -m engine.evaluate packet` selected 30 flagged samples, spread across all four content types, producing 44 flags.
- **Task:** for each flag, the reviewer read the sentence, the matched words, and the tool's reason, then marked **Y** (a real problem a careful writer should fix) or **N** (the tool is wrong here), with an optional note.
- **Scoring:** `python -m engine.evaluate score` counted the answers. Precision = agreed flags ÷ all flags = 40 ÷ 44 = 90.9%. The full report is in `corpus/precision_report.md`, and the reviewer's file is `corpus/reviewer_packet_completed.csv`.
- **Integrity check:** the reviewer correctly marked the planted trap (flag 19) as a false positive, which shows the flags were judged one by one.
- Reviewer answers were recorded as given. None were changed and the score was not recalculated after edits to the rules.

## 4. Disagreements and responses

| Flag | Rule | Reviewer's reason | Type | Response |
|---|---|---|---|---|
| 4 | FAIR-GEN-002 ("rockstar") | The word alone does not establish gender coding. | Rule claim too strong | Reword the rule's "why" to describe vague, exclusionary slang, and lower severity from medium to low. |
| 19 | RESP-SVC-001 ("calm down") | Describes the holiday rush, not the customer. | False positive | Narrow the pattern so it matches only "calm down" aimed at the reader, such as "please calm down" or "you need to calm down". |
| 28 | ACC-ACR-001 ("IEP") | Parents attending an IEP meeting likely know the term. | Judgment call | Keep the rule. Expand its limitations note to say that audiences who already know a term can add it to the ignore list. |
| 43 | RESP-ABL-001 ("crippled by") | A conventional storm metaphor; an optional style note rather than a real problem. | Judgment call | Keep the rule at low severity. Add a limitations note that this is a style suggestion. |

Changes made in response will be re-tested and reported separately, as **re-tested precision**, so the independent number above stays the measured one.

### Re-tested after the fixes (December 8, 2026)

The four responses above were applied. Re-scoring the reviewer's own Y and N
answers against the flags the updated rules now raise:

- Flag 19 ("calm down" about the holiday rush) no longer fires.
- The other 43 flags still fire, and the reviewer agreed with 40 of them.
- **Re-tested precision: 93.0%** (40 of 43). This reuses the November
  judgments, so it is not a new independent measurement. The independent
  figure stays 90.9% until the next review round.
- Label agreement on the full corpus is now 100% (66 of 66 flags), with
  recall unchanged at 93.3%.

### Useful "Y, but" notes

Several agreed flags came with context worth keeping. These go into the rules' `limitations` fields:

- **"Recent graduates" (flag 2):** encouragement alone is not exclusion.
- **"Clean-shaven" (flag 12):** may be justified by safety requirements, so consider accommodations rather than removing the requirement.
- **"Immigrants are always..." (flag 42):** attributed to a speaker, so check framing and context.
- **"As shown below" (flags 33 and 34):** surrounding text or alt text may resolve it.

## 5. Known limits

- **Pattern matching cannot read intent.** The tool flags wording, not meaning. Every Rule Card says a person makes the final call.
- **Known gaps** (labeled but not caught): "lift 50 pounds" (S002), "young and hungry" (S013), a childcare question in an interview (S018), and "Ladies," as a greeting (S034). These are candidates for new rules.
- **One reviewer, 30 samples.** This is a small first measurement. The plan is 100 samples by Week 5, with the review repeated.
- **Synthetic samples** may be cleaner or more obvious than real AI output. Real, already-public examples will be added with citations.

## 6. How AI was used

Claude (Anthropic) drafted the rule files, engine code, tests, synthetic corpus samples, and evaluation script. Victory Ajayi reviewed every rule and its sources, owns the corpus labels, ran and checked all tests, and directed the design. The independent review was done by a person, not an AI, so the precision number does not depend on the tool that helped write the rules.

## 7. Reproduce these numbers

    pytest
    python -m engine.evaluate run
    python -m engine.evaluate score corpus/reviewer_packet_completed.csv
