# Corpus prompt log

Where every sample in `samples.csv` came from. The brief (section 8) requires
this so anyone can check how the test data was made.

## S001 to S060: synthetic samples, batch 1

- **Generated:** November 15, 2026
- **Tool:** Claude (Anthropic), in a chat with Victory Ajayi
- **Real examples:** none. Every sample is invented. No real people,
  organizations, or postings are quoted.

**Prompt (summary):** "Write 60 short sample texts for testing an
inclusive-language and accessibility checker: 20 hiring texts (job postings,
interview questions, rejection emails), 15 customer service replies, 15
educational texts (parent letters, lesson text, student notes), and 10 general
communications. Include clean texts with no problems, texts with one problem,
and texts with several. Include some problems the current rules are not built
to catch, and some harmless phrases that look like problems, so the test can
measure misses and false alarms."

**Design notes:**

| Group | Ids | Purpose |
|---|---|---|
| Clean texts | S003, S011, S015, S022, S030, S037, S042, S050, S057 | Measure false alarms. S042 uses "blind" and "Deaf" respectfully. |
| Known gaps | S002, S013, S018, S034 | Real problems no rule catches yet ("lift 50 pounds", "young and hungry", a childcare interview question, "Ladies,"). These measure recall honestly. |
| Trap | S025 | "Calm down" describing the holiday rush, not a person. |
| Everything else | | One or more problems each rule is built to catch. |

**Labels:** `expected_rules` lists the rules that *should* fire, by expert
judgment, not by what the tool does. Victory reviews and owns every label.

## Next batches (to reach 100 by Week 5)

Log each new batch here with its date, tool, prompt, and any public source.
Add real, already-public examples (such as a published job posting) only with
a citation.

| Batch | Ids | Date | Tool or source | Prompt or citation |
|---|---|---|---|---|
| 2 | S061 to | | | |
