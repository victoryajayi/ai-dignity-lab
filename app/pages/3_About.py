"""About page: privacy notice, human-review statement, scoring, testing, credit."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # find common.py

from common import (HUMAN_REVIEW_STATEMENT, PRIVACY_NOTICE, REPO_URL,  # noqa: E402
                    get_rules, page_setup)

import streamlit as st  # noqa: E402

page_setup("About")
st.title("About AI Dignity Lab")

st.header("A screening tool, not a judge")
st.write(HUMAN_REVIEW_STATEMENT)

st.header("Privacy")
st.write(PRIVACY_NOTICE.replace("**Privacy:** ", ""))
st.write("The app has no database and keeps no logs. When you close the page, your "
         "text is gone.")

st.header("How the Dignity Score works")
st.markdown(
    "1. Start at 100.\n"
    "2. Subtract 12 points for each High flag, 5 for each Medium, and 2 for each Low. "
    "A rule counts in full the first time it fires and at half weight after that.\n"
    "3. Multiply the points taken off by the stakes multiplier for this kind of text.\n"
    "4. Subtract 5 more if the reading grade is more than two grades above the "
    "target, or 10 if it is more than four grades above.\n"
    "5. The score never goes below 0. The Fairness, Respect, and Access sub-scores "
    "use the same steps on each lens alone. The reading-grade penalty counts toward "
    "Access only. Because the overall score counts every flag from all three "
    "lenses, it can be lower than each sub-score."
)
st.markdown(
    "| Kind of text | Reading target | Stakes multiplier |\n"
    "|---|---|---|\n"
    "| Hiring and employment | Grade 10 | 1.5 |\n"
    "| Decisions about services, benefits, discipline, housing, or credit | Grade 8 | 1.5 |\n"
    "| Educational content and parent communications | Grade 8 | 1.2 |\n"
    "| Customer service responses | Grade 8 | 1.0 |\n"
    "| General communications | Grade 10 | 1.0 |\n\n"
    "Any text that affects a decision about a person is scored with a multiplier of "
    "at least 1.5."
)
st.markdown(
    "**85 to 100:** Ready with minor edits.  \n"
    "**60 to 84:** Needs revision.  \n"
    "**Below 60:** Do not send without human review."
)

st.header("How it was tested")
rules = get_rules()
st.write(
    f"The library has {len(rules)} rules, each with examples that must and must not "
    "be flagged, checked by automated tests. The rules were run on 60 labeled sample "
    "texts, and an independent reviewer judged 44 flags across 30 of them. The "
    "reviewer agreed with 40, a precision of **90.9%**."
)
st.markdown(f"Read the full [methodology]({REPO_URL}/blob/main/docs/methodology.md).")

st.header("What it does not do")
st.markdown(
    "- It does not give legal advice or make legal decisions.\n"
    "- It does not use machine learning. Every flag traces to a written rule with a source.\n"
    "- It checks English text only in this version.\n"
    "- It does not check images, audio, or video."
)

st.header("Credits")
st.write(
    "AI Dignity Lab is created and owned by Victory Ajayi. It was developed in "
    "collaboration with the Chicago Education Advocacy Cooperative (ChiEAC) through "
    "the ChiEAC Fellowship. The code and rule library are open source under the MIT license."
)
st.markdown(f"[View the code on GitHub]({REPO_URL})")
