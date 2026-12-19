"""
Single Check page (brief, section 3): guided survey, paste text, then the
Dignity Score, top fixes, flags with Rule Cards, and the readability panel.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # find common.py

from common import (HUMAN_REVIEW_STATEMENT, PRIVACY_NOTICE, SEVERITY_LABEL,  # noqa: E402
                    get_rules, page_setup)

import streamlit as st  # noqa: E402

from engine.report import CHECKLIST, build_report, to_docx, to_markdown, to_pdf  # noqa: E402
from engine.scorer import CONTENT_TYPES, run_check  # noqa: E402

MAX_WORDS = 5000

page_setup("Single Check")
st.title("Check a piece of text")
st.info(PRIVACY_NOTICE)

# ---------------------------------------------------------------- survey
st.header("Step 1: Tell us about this text")
st.caption("Your answers set the reading target and how strictly the text is scored.")

AUDIENCES = ["Job applicants", "Customers", "Parents or families", "Students",
             "Staff or volunteers", "The general public", "Other"]
PURPOSES = list(CONTENT_TYPES)  # keys, shown with their labels

col1, col2 = st.columns(2)
with col1:
    audience = st.selectbox("1. Who is the audience?", AUDIENCES)
    purpose = st.selectbox(
        "2. What is the text for?", PURPOSES,
        format_func=lambda key: CONTENT_TYPES[key]["label"],
    )
    affects = st.radio(
        "3. Does this text affect a decision about a person?",
        ["No", "Yes"], horizontal=True,
        help="For example hiring, discipline, credit, housing, benefits, or services.",
    )
with col2:
    default_target = CONTENT_TYPES[purpose]["target"]
    level_options = ["default", 6, 8, 10, 12]
    level = st.selectbox(
        "4. What reading level does the audience need?", level_options,
        format_func=lambda v: f"Use the default for this kind of text (grade {default_target})"
        if v == "default" else f"Grade {v}",
    )
    visibility = st.radio("5. Is this text public or internal?", ["Public", "Internal"],
                          horizontal=True)

# ---------------------------------------------------------------- input
st.header("Step 2: Paste the text")
text = st.text_area(
    "Text to check", height=240,
    placeholder="Paste an AI-written job posting, customer reply, parent letter, or lesson here.",
    help=f"Up to {MAX_WORDS:,} words. English only in this version.",
)

if st.button("Check text", type="primary"):
    word_count = len(text.split())
    if not text.strip():
        st.warning("Please paste some text first.")
        st.session_state.pop("result", None)
    elif word_count > MAX_WORDS:
        st.warning(f"This text has {word_count:,} words. Please check {MAX_WORDS:,} words "
                   "or fewer at a time, for example one section at a time.")
        st.session_state.pop("result", None)
    else:
        st.session_state["result"] = run_check(
            text, get_rules(), purpose,
            affects_person=(affects == "Yes"),
            reading_target=None if level == "default" else level,
        )
        st.session_state["survey"] = {"audience": audience, "visibility": visibility,
                                      "affects_person": affects == "Yes"}

result = st.session_state.get("result")
if not result:
    st.stop()

# ---------------------------------------------------------------- results
score = result["score"]
settings = result["settings"]
flags = result["flags"]
stats = result["readability"]

st.header("Results")

if result["redacted"]:
    removed = ", ".join(f"{n} {kind}{'s' if n > 1 else ''}" for kind, n in result["redacted"].items())
    st.info(f"For privacy, we removed {removed} before checking.")

st.subheader(f"Dignity Score: {score['overall']} out of 100")
st.markdown(f"**Verdict: {score['verdict']}**")
c1, c2, c3 = st.columns(3)
c1.metric("Fairness", score["lenses"]["fairness"])
c2.metric("Respect", score["lenses"]["respect"])
c3.metric("Access", score["lenses"]["access"])
st.caption(
    f"Scored as {CONTENT_TYPES[settings['content_type']]['label'].lower()}, with a stakes "
    f"multiplier of {settings['stakes']} and a reading target of grade {settings['target']}. "
    "See the About page for the formula."
)

st.subheader("Top fixes")
if not result["top_fixes"]:
    st.success("No flags found. A person should still read the text before it is sent.")
else:
    for number, fix in enumerate(result["top_fixes"], start=1):
        found = ", ".join(f'"{e}"' for e in fix["examples"])
        times = f" ({fix['count']} times)" if fix["count"] > 1 else ""
        st.markdown(
            f"{number}. **{SEVERITY_LABEL[fix['severity']]} severity:** {found}{times}  \n"
            f"   Try: {fix['suggestion']}"
        )

st.subheader(f"All flags ({len(flags)})")
for flag in flags:
    label = (f"{SEVERITY_LABEL[flag.severity]} · {flag.lens.title()} · "
             f"\"{flag.matched_text}\" · {flag.rule_id}")
    with st.expander(label):
        st.markdown(f"**In this sentence:** {flag.sentence}")
        st.markdown(f"**Category:** {flag.category}")
        st.markdown(f"**Why it matters:** {flag.why}")
        st.markdown(f"**Who is affected:** {flag.who_is_affected}")
        st.markdown(f"**Try instead:** {flag.suggestion}")
        if flag.limitations:
            st.markdown(f"**Check this yourself:** {flag.limitations}")
        st.markdown(f"**Source:** [{flag.source_title}]({flag.source_url})")

st.subheader("Readability")
r1, r2, r3 = st.columns(3)
r1.metric("Reading grade", stats["grade"],
          help=f"Flesch-Kincaid grade level. Target for this text: grade {settings['target']}.")
r2.metric("Reading ease", stats["reading_ease"],
          help="Flesch reading ease, 0 to 100. Higher is easier. 60 or above is plain English.")
r3.metric("Average sentence length", f"{stats['avg_sentence_length']} words")
r4, r5, r6 = st.columns(3)
r4.metric("Sentences over 25 words", stats["long_sentences"])
r5.metric("Text in capitals", f"{stats['caps_share']}%")
r6.metric("Unexplained acronyms", len(stats["unexpanded_acronyms"]),
          help=", ".join(stats["unexpanded_acronyms"]) or None)
if score["reading_penalty"]:
    st.caption(f"The reading grade is above the target, so {score['reading_penalty']} points "
               "were taken off the overall and Access scores.")

# ---------------------------------------------------------------- review + report
st.header("Step 3: Review and download the report")
st.write("A person makes the final call. Work through the checklist, add your notes, "
         "and download a report to keep with the text.")

reviewer = st.text_input("Reviewer name or role (optional)",
                         placeholder="For example: Hiring manager")
st.markdown("**Human review checklist**")
checked = [st.checkbox(item, key=f"check_{i}") for i, item in enumerate(CHECKLIST)]
notes = st.text_area("Reviewer notes (optional)", height=120,
                     placeholder="What you changed, what you kept, and why.")

report = build_report(result, st.session_state.get("survey", {}),
                      reviewer=reviewer, notes=notes, checked=checked)
d1, d2, d3 = st.columns(3)
d1.download_button("Download PDF", data=to_pdf(report),
                   file_name="ai-dignity-lab-report.pdf", mime="application/pdf")
d2.download_button("Download Word", data=to_docx(report),
                   file_name="ai-dignity-lab-report.docx",
                   mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
d3.download_button("Download Markdown", data=to_markdown(report).encode("utf-8"),
                   file_name="ai-dignity-lab-report.md", mime="text/markdown")
st.caption("The report is built in your browser session and not saved anywhere.")

st.divider()
st.caption(HUMAN_REVIEW_STATEMENT)
