"""
common.py: shared setup for every page of the app.

Streamlit runs each page as its own script, so each page imports this file
first. It makes the engine importable, loads the rules once, and holds the
text that must appear the same way everywhere (brief, sections 3.5 and 5.3).
"""

import sys
from pathlib import Path

# Let the pages import the engine package from the repo root.
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import streamlit as st  # noqa: E402

from engine.loader import load_rules  # noqa: E402

REPO_URL = "https://github.com/victoryajayi/ai-dignity-lab"

PRIVACY_NOTICE = (
    "**Privacy:** your text is checked in this session only. Nothing is saved, "
    "logged, or sent anywhere. Emails, phone numbers, ID numbers, and street "
    "addresses are removed before anything is shown."
)

# Brief, section 3.5: use this exact text on the About page and in every report.
HUMAN_REVIEW_STATEMENT = (
    "AI Dignity Lab is a screening tool. It applies written, published rules to "
    "text and shows its reasoning. It does not know your context, your law, or "
    "your people, and it can be wrong in both directions. Use its flags as the "
    "start of a human review, especially for any text that affects a decision "
    "about a person: hiring, discipline, credit, housing, benefits, or services. "
    "Nothing here is legal advice."
)

SEVERITY_LABEL = {"high": "High", "medium": "Medium", "low": "Low"}


@st.cache_data
def get_rules():
    """Load the rule library once per app session."""
    return load_rules()


def page_setup(title):
    """Same page settings everywhere."""
    st.set_page_config(page_title=f"{title} | AI Dignity Lab", page_icon="⚖️", layout="wide")
