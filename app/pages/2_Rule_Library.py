"""Rule Library page: every rule, what it looks for, and its source."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # find common.py

from common import REPO_URL, SEVERITY_LABEL, get_rules, page_setup  # noqa: E402

import streamlit as st  # noqa: E402

page_setup("Rule Library")
st.title("Rule Library")
st.write(
    "Every flag comes from one of these written rules. Each rule names what it "
    "looks for, why it matters, who it affects, what to say instead, and its source. "
    f"The rules are open: read the files or suggest a change on [GitHub]({REPO_URL})."
)

rules = get_rules()

col1, col2, col3 = st.columns([1, 1, 2])
lenses = col1.multiselect("Lens", ["fairness", "respect", "access"],
                          default=["fairness", "respect", "access"], format_func=str.title)
severities = col2.multiselect("Severity", ["high", "medium", "low"],
                              default=["high", "medium", "low"], format_func=str.title)
search = col3.text_input("Search", placeholder="For example: age, wheelchair, click here")

def matches(rule):
    if rule["lens"] not in lenses or rule["severity"] not in severities:
        return False
    if not search:
        return True
    haystack = " ".join([rule["id"], rule["category"], rule["why"],
                         " ".join(map(str, rule.get("patterns", [])))]).lower()
    return search.lower() in haystack

shown = sorted((r for r in rules if matches(r)), key=lambda r: r["id"])
st.caption(f"Showing {len(shown)} of {len(rules)} rules.")

for rule in shown:
    label = f"{rule['id']} · {rule['lens'].title()} · {rule['category']} · {SEVERITY_LABEL[rule['severity']]}"
    with st.expander(label):
        st.markdown(f"**Why it matters:** {' '.join(rule['why'].split())}")
        st.markdown(f"**Who is affected:** {rule['who_is_affected']}")
        st.markdown(f"**Try instead:** {' '.join(rule['suggestion'].split())}")
        if rule.get("limitations"):
            st.markdown(f"**Limits:** {' '.join(rule['limitations'].split())}")
        applies = ", ".join(rule["applies_to"]).replace("_", " ")
        st.markdown(f"**Checks:** {applies}")
        if rule["match_type"] == "phrase":
            st.markdown("**Looks for:** " + ", ".join(f'"{p}"' for p in rule["patterns"]))
        elif rule["match_type"] == "metric":
            st.markdown(f"**Looks for:** a measured pattern ({rule['metric'].replace('_', ' ')})")
        else:
            st.markdown("**Looks for:** a pattern. Examples it flags: "
                        + "; ".join(f'"{e}"' for e in rule["examples"]["should_flag"][:2] if len(e) < 120))
        st.markdown(f"**Source:** [{rule['source_title']}]({rule['source_url']})")
