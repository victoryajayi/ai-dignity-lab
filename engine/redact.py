"""
redact.py: removes personal details from text before anything is checked,
shown, or exported (brief, section 5.3).

Runs on ingest. Replacements are lowercase words in brackets, such as
[email removed], so the acronym rule never mistakes them for acronyms.
"""

import re

# Each entry: (what it is, pattern, replacement). Order matters: the
# 9-digit ID pattern runs before phone numbers so an ID is not half-matched.
PATTERNS = [
    ("email",
     re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b"),
     "[email removed]"),
    ("id number",
     re.compile(r"\b\d{3}-\d{2}-\d{4}\b|\b\d{9}\b"),
     "[id number removed]"),
    ("phone",
     re.compile(r"(?<!\w)(?:\+?1[\s.-]?)?(?:\(\d{3}\)|\d{3})[\s.-]?\d{3}[\s.-]?\d{4}\b"),
     "[phone removed]"),
    ("street address",
     re.compile(
         r"\b\d{1,5}\s+(?:[A-Z][a-z]+\s){1,3}"
         r"(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct|Way|Place|Pl)\b\.?"
     ),
     "[address removed]"),
]


def redact(text):
    """
    Return (clean_text, counts). counts says how many of each kind were
    removed, for example {"email": 1, "phone": 2}, so the app can tell the
    user what it hid without showing it.
    """
    counts = {}
    for name, pattern, replacement in PATTERNS:
        text, n = pattern.subn(replacement, text)
        if n:
            counts[name] = n
    return text, counts
