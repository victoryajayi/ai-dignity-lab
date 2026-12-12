"""
scorer.py: readability numbers, the Dignity Score, and the top three fixes.

Everything here follows the brief:
- Section 6.3: stakes multiplier and default reading target by content type
- Section 6.4: the Dignity Score formula and verdicts
- Section 3.3: readability panel contents and top fixes
"""

import re
from collections import Counter, defaultdict

import pyphen

from engine.matchers import ACRONYM, WORD, normalize, split_sentences

# Section 6.3: content type -> (default reading grade target, stakes multiplier)
CONTENT_TYPES = {
    "hiring":           {"label": "Hiring and employment",                    "target": 10, "stakes": 1.5},
    "decisions":        {"label": "Decisions about services, benefits, discipline, housing, or credit",
                         "target": 8, "stakes": 1.5},
    "education":        {"label": "Educational content and parent communications", "target": 8, "stakes": 1.2},
    "customer_service": {"label": "Customer service responses",               "target": 8, "stakes": 1.0},
    "communications":   {"label": "General communications",                   "target": 10, "stakes": 1.0},
}

# Section 6.4: points taken off per flag, by severity.
DEDUCTION = {"high": 12, "medium": 5, "low": 2}
LENSES = ["fairness", "respect", "access"]


# Syllable counting for the readability formulas. Pyphen hyphenates words with
# the same dictionaries LibreOffice uses; syllables = hyphenation points + 1.
_HYPHENATOR = pyphen.Pyphen(lang="en_US")


def syllables(word):
    """Count syllables in one word (at least 1)."""
    return len(_HYPHENATOR.positions(word.lower())) + 1


def readability(text, flags=None):
    """
    The readability panel (section 3.3).

    Flesch-Kincaid grade and Flesch reading ease use their published formulas:
      grade = 0.39 * (words / sentences) + 11.8 * (syllables / words) - 15.59
      ease  = 206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)
    They are written out here, instead of using the textstat package, so the
    app runs on any Python version without extra downloads.
    """
    text = normalize(text)
    sentences = split_sentences(text)
    words = WORD.findall(text)
    letters = [c for c in text if c.isalpha()]
    caps = [c for c in letters if c.isupper()]
    sentence_lengths = [len(WORD.findall(s)) for s in sentences]
    unexpanded = sorted({f.matched_text for f in (flags or []) if f.rule_id == "ACC-ACR-001"})

    if words and sentences:
        words_per_sentence = len(words) / len(sentences)
        syllables_per_word = sum(syllables(w) for w in words) / len(words)
        grade = 0.39 * words_per_sentence + 11.8 * syllables_per_word - 15.59
        ease = 206.835 - 1.015 * words_per_sentence - 84.6 * syllables_per_word
    else:
        grade = ease = 0.0

    return {
        "grade": max(0.0, round(grade, 1)),
        "reading_ease": round(ease, 1),
        "words": len(words),
        "sentences": len(sentences),
        "avg_sentence_length": round(sum(sentence_lengths) / len(sentence_lengths), 1) if sentences else 0.0,
        "long_sentences": sum(1 for n in sentence_lengths if n > 25),
        "caps_share": round(100 * len(caps) / len(letters), 1) if letters else 0.0,
        "unexpanded_acronyms": unexpanded,
    }


def reading_penalty(grade, target):
    """Section 6.4: 5 points if more than 2 grades above target, 10 if more than 4."""
    over = grade - target
    if over > 4:
        return 10
    if over > 2:
        return 5
    return 0


def deduction(flags):
    """
    Points off for a list of flags, before the stakes multiplier.
    A rule counts at full weight the first time it fires and half weight
    each time after that (section 6.4).
    """
    seen = Counter()
    total = 0.0
    for flag in flags:
        weight = 1.0 if seen[flag.rule_id] == 0 else 0.5
        total += DEDUCTION[flag.severity] * weight
        seen[flag.rule_id] += 1
    return total


def verdict(score):
    """Section 6.4 verdict bands."""
    if score >= 85:
        return "Ready with minor edits"
    if score >= 60:
        return "Needs revision"
    return "Do not send without human review"


def dignity_score(flags, grade, target, stakes):
    """
    Overall score and the three lens sub-scores.
    Sub-scores use the same arithmetic on each lens alone. The reading-grade
    penalty is an Access issue, so it applies to the overall score and the
    Access sub-score only.
    """
    penalty = reading_penalty(grade, target)

    def score_for(subset, add_reading):
        value = 100 - deduction(subset) * stakes - (penalty if add_reading else 0)
        return max(0, round(value))

    overall = score_for(flags, True)
    by_lens = {lens: score_for([f for f in flags if f.lens == lens], lens == "access")
               for lens in LENSES}
    return {
        "overall": overall,
        "verdict": verdict(overall),
        "lenses": by_lens,
        "reading_penalty": penalty,
        "stakes": stakes,
        "target": target,
    }


def top_fixes(flags, limit=3):
    """
    Section 3.3: the top fixes, ranked by severity weight times how often the
    rule fired. Returns one entry per rule.
    """
    groups = defaultdict(list)
    for flag in flags:
        groups[flag.rule_id].append(flag)
    ranked = sorted(
        groups.values(),
        key=lambda group: (DEDUCTION[group[0].severity] * len(group), DEDUCTION[group[0].severity]),
        reverse=True,
    )
    return [
        {
            "rule_id": group[0].rule_id,
            "severity": group[0].severity,
            "count": len(group),
            "examples": sorted({f.matched_text for f in group}),
            "suggestion": group[0].suggestion,
        }
        for group in ranked[:limit]
    ]


def survey_settings(purpose, affects_person, reading_target=None):
    """
    Turn the guided survey (section 3.1) into the settings the score needs.
    - purpose picks the content type.
    - A text that affects a decision about a person never gets a multiplier
      below 1.5, whatever its content type.
    - reading_target, when given, replaces the content type's default.
    """
    settings = CONTENT_TYPES[purpose]
    stakes = settings["stakes"]
    if affects_person:
        stakes = max(stakes, 1.5)
    return {
        "content_type": purpose,
        "stakes": stakes,
        "target": reading_target if reading_target is not None else settings["target"],
    }


def run_check(text, rules, purpose, affects_person=False, reading_target=None):
    """
    The full single check, in the order of brief section 5.2:
    redact -> run rules -> readability -> score -> top fixes.
    Returns everything the Single Check page shows.
    """
    from engine.matchers import check_text
    from engine.redact import redact

    clean, redacted = redact(text)
    settings = survey_settings(purpose, affects_person, reading_target)
    flags = check_text(clean, rules, content_type=settings["content_type"])
    stats = readability(clean, flags)
    score = dignity_score(flags, stats["grade"], settings["target"], settings["stakes"])
    return {
        "text": clean,
        "redacted": redacted,
        "settings": settings,
        "flags": flags,
        "readability": stats,
        "score": score,
        "top_fixes": top_fixes(flags),
    }
