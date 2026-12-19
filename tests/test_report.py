"""test_report.py: every report format carries the required sections and no personal details."""

import io
from datetime import date

from docx import Document

from engine.loader import load_rules
from engine.report import (CHECKLIST, HUMAN_REVIEW_STATEMENT, build_report, to_docx,
                           to_markdown, to_pdf)
from engine.scorer import run_check

TEXT = ("We want a digital native. Native English speaker required. "
        "Email jordan@example.org with questions -- or **call** 973-555-0142. "
        "\u201cCurly quotes\u201d and em dashes \u2014 should print fine.")


def make_report(checked=None):
    result = run_check(TEXT, load_rules(), "hiring", affects_person=True)
    return build_report(result, {"audience": "Job applicants", "visibility": "Public",
                                 "affects_person": True},
                        reviewer="Hiring manager", notes="Rewrote the age line.",
                        checked=checked, today=date(2026, 12, 19))


def test_markdown_has_every_required_section():
    md = to_markdown(make_report(checked=[True, False, True, False, False, True]))
    for section in ["## Summary", "## Dignity Score", "## Top fixes", "## All flags",
                    "## Readability", "### Checklist", "### Reviewer notes",
                    "## Methodology and limitations", "## Human-review statement"]:
        assert section in md, section
    assert HUMAN_REVIEW_STATEMENT in md
    assert "FAIR-AGE-001" in md and "Rewrote the age line." in md
    assert md.count("- [x]") == 3 and md.count("- [ ]") == 3
    assert "December 19, 2026" in md


def test_word_report_opens_and_matches():
    doc = Document(io.BytesIO(to_docx(make_report())))
    text = "\n".join(p.text for p in doc.paragraphs)
    assert HUMAN_REVIEW_STATEMENT in text
    assert all(item in text for item in CHECKLIST)
    assert "FAIR-NAT-001" in text


def test_pdf_report_is_a_valid_pdf():
    data = to_pdf(make_report())
    assert data[:5] == b"%PDF-" and len(data) > 5000


def test_no_personal_details_in_any_format():
    report = make_report()
    md = to_markdown(report)
    word = "\n".join(p.text for p in Document(io.BytesIO(to_docx(report))).paragraphs)
    for secret in ["jordan@example.org", "555-0142"]:
        assert secret not in md and secret not in word


def test_clean_text_report():
    result = run_check("Thank you for applying. We will reply within five business days.",
                       load_rules(), "hiring")
    report = build_report(result, {})
    assert "No flags found" in to_markdown(report)
    assert to_pdf(report)[:5] == b"%PDF-"
    assert to_docx(report)
