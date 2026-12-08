"""Home page: what the tool is, the privacy notice, and where to start."""

from common import HUMAN_REVIEW_STATEMENT, PRIVACY_NOTICE, get_rules, page_setup

import streamlit as st

page_setup("Home")

st.title("AI Dignity Lab")
st.markdown(
    "A free, plain-language checker that tells you whether an AI-written job "
    "posting, customer reply, parent letter, or lesson talks down to someone, "
    "leaves someone out, or is hard to read, and shows exactly why, with a cited "
    "source and a better way to say it."
)

st.info(PRIVACY_NOTICE)

st.page_link("pages/1_Single_Check.py", label="Check a piece of text", icon="✏️")

st.header("Three lenses")
rules = get_rules()
counts = {lens: sum(1 for r in rules if r["lens"] == lens) for lens in ("fairness", "respect", "access")}
col1, col2, col3 = st.columns(3)
with col1:
    st.subheader("Fairness")
    st.write("Language that excludes or screens people out by age, disability, "
             "family status, national origin, or a stand-in for one.")
    st.caption(f"{counts['fairness']} rules")
with col2:
    st.subheader("Respect")
    st.write("Stereotypes, condescension, and outdated or dehumanizing terms.")
    st.caption(f"{counts['respect']} rules")
with col3:
    st.subheader("Access")
    st.write("Barriers to reading or using the text, especially with "
             "assistive technology.")
    st.caption(f"{counts['access']} rules")

st.page_link("pages/2_Rule_Library.py", label="Browse every rule and its source", icon="📚")

st.header("A person makes the final call")
st.write(HUMAN_REVIEW_STATEMENT)
st.page_link("pages/3_About.py", label="How it works and how it was tested", icon="ℹ️")
