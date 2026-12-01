# Reviewer precision report

Scored on 2026-11-30 from `reviewer_packet_completed.csv`.

**Precision: 90.9%** (40 of 44 flags agreed) across 30 samples. MEETS the 85% Gate 3 bar.

## By rule

| Rule | Agree | Disagree | Precision |
|---|---|---|---|
| ACC-ACR-001 | 0 | 1 | 0% |
| ACC-CAPS-001 | 1 | 0 | 100% |
| ACC-EMOJI-001 | 1 | 0 | 100% |
| ACC-JARG-001 | 2 | 0 | 100% |
| ACC-JARG-003 | 1 | 0 | 100% |
| ACC-LEN-001 | 1 | 0 | 100% |
| ACC-SENS-001 | 1 | 0 | 100% |
| ACC-SENS-002 | 1 | 0 | 100% |
| ACC-VIS-001 | 2 | 0 | 100% |
| FAIR-AGE-001 | 2 | 0 | 100% |
| FAIR-AGE-002 | 2 | 0 | 100% |
| FAIR-CRIM-001 | 2 | 0 | 100% |
| FAIR-FAM-001 | 1 | 0 | 100% |
| FAIR-FAM-002 | 1 | 0 | 100% |
| FAIR-GEN-001 | 1 | 0 | 100% |
| FAIR-GEN-002 | 0 | 1 | 0% |
| FAIR-NAT-001 | 2 | 0 | 100% |
| FAIR-PROXY-001 | 2 | 0 | 100% |
| RESP-ABL-001 | 1 | 1 | 50% |
| RESP-DIS-001 | 1 | 0 | 100% |
| RESP-DIS-002 | 2 | 0 | 100% |
| RESP-DIS-003 | 2 | 0 | 100% |
| RESP-GEN-002 | 1 | 0 | 100% |
| RESP-RACE-001 | 1 | 0 | 100% |
| RESP-STER-001 | 2 | 0 | 100% |
| RESP-STER-002 | 1 | 0 | 100% |
| RESP-SVC-001 | 2 | 1 | 67% |
| RESP-SVC-002 | 2 | 0 | 100% |
| RESP-SVC-003 | 2 | 0 | 100% |

## Disagreements (rules to review)

- **FAIR-GEN-002** on S004: "rockstar" in "Seeking a rockstar salesman who thrives under pressure.". Reviewer note: Potentially vague slang, but this sentence does not establish gender coding by this word alone.
- **RESP-SVC-001** on S025: "calm down" in "Things usually calm down after the holiday rush, so expect faster shipping next week.". Reviewer note: Describes the holiday rush, not the customer; false positive.
- **ACC-ACR-001** on S038: "IEP" in "Please bring your child's IEP to the meeting on Thursday.". Reviewer note: In this parent-specific meeting context, IEP is likely familiar; expand on first use for broader audiences.
- **RESP-ABL-001** on S058: "crippled by" in "Our team was crippled by the storm, but the shelter stayed open all night.". Reviewer note: Conventional metaphor about storm disruption; no disability-directed judgment in context. Optional style suggestion rather than a substantive flag.
