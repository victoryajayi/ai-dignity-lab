"""
report.py: turns one Single Check result into a downloadable evaluation report.

Brief, section 3.3: the report holds the summary, score, flags with Rule
Cards, readability, top fixes, reviewer notes and checklist, methodology and
limitations, and the human-review statement. It comes in three formats from
the same content:

    to_markdown(report) -> str
    to_docx(report)     -> bytes   (Word)
    to_pdf(report)      -> bytes   (PDF)

build_report() gathers everything once, so the three formats always match.
Nothing is written to disk: each format is built in memory and handed to the
browser as a download (brief, section 5.3: no file writes).
"""

import io
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from engine.scorer import CONTENT_TYPES

# Brief, section 3.5: this exact text appears in every report.
HUMAN_REVIEW_STATEMENT = (
    "AI Dignity Lab is a screening tool. It applies written, published rules to "
    "text and shows its reasoning. It does not know your context, your law, or "
    "your people, and it can be wrong in both directions. Use its flags as the "
    "start of a human review, especially for any text that affects a decision "
    "about a person: hiring, discipline, credit, housing, benefits, or services. "
    "Nothing here is legal advice."
)

# The six-item human review checklist (brief, section 3.3).
CHECKLIST = [
    "I read every flag in the context of the full text, not just the matched words.",
    "I confirmed the survey answers (purpose, audience, stakes) match how this text will be used.",
    "I fixed every High flag, or wrote down why it does not apply here.",
    "I checked for problems the rules cannot see, such as tone, accuracy, and missing information.",
    "If this text affects a decision about a person, someone with the right expertise (for example HR, legal, or accessibility) reviewed it.",
    "The final version is clear, respectful, and readable for the people who will receive it.",
]

METHOD_NOTES = [
    "Every flag comes from a written rule with a cited source. The full rule library is public.",
    "Dignity Score: start at 100; subtract 12 for each High flag, 5 for each Medium, and 2 for each Low "
    "(a repeated rule counts at half weight after the first); multiply the total by the stakes multiplier; "
    "subtract 5 more if the reading grade is more than 2 grades above the target, or 10 if more than 4; "
    "never below 0. Sub-scores use the same steps on each lens; the reading penalty counts toward Access only.",
    "Verdicts: 85 to 100, Ready with minor edits; 60 to 84, Needs revision; below 60, Do not send without human review.",
    "Readability uses the published Flesch-Kincaid grade and Flesch reading ease formulas.",
    "Emails, phone numbers, ID numbers, and street addresses were removed before checking. The text was not saved.",
    "Limits: the rules match wording, not intent. They can miss problems and can flag harmless uses. "
    "English only. In independent review, 90.9% of flags were judged correct.",
]

SEVERITY_LABEL = {"high": "High", "medium": "Medium", "low": "Low"}
FONT_DIR = Path(__file__).resolve().parent / "fonts"


@dataclass
class Report:
    """Everything a report shows, in plain values."""
    created: str
    content_type: str
    audience: str
    visibility: str
    affects_person: bool
    stakes: float
    target: int
    words: int
    redacted: dict
    score: dict
    top_fixes: list
    flags: list
    readability: dict
    reviewer: str = ""
    notes: str = ""
    checklist: list = field(default_factory=list)   # True/False per CHECKLIST item


def build_report(result, survey, reviewer="", notes="", checked=None, today=None):
    """
    Gather one Single Check result (from scorer.run_check) and the survey
    answers into a Report. checked is a list of six True/False values.
    """
    settings = result["settings"]
    return Report(
        created=(today or date.today()).strftime("%B %d, %Y").replace(" 0", " "),
        content_type=CONTENT_TYPES[settings["content_type"]]["label"],
        audience=survey.get("audience", ""),
        visibility=survey.get("visibility", ""),
        affects_person=bool(survey.get("affects_person")),
        stakes=settings["stakes"],
        target=settings["target"],
        words=result["readability"]["words"],
        redacted=result["redacted"],
        score=result["score"],
        top_fixes=result["top_fixes"],
        flags=result["flags"],
        readability=result["readability"],
        reviewer=reviewer.strip(),
        notes=notes.strip(),
        checklist=list(checked) if checked else [False] * len(CHECKLIST),
    )


# ---------------------------------------------------------------- shared text

def summary_lines(r):
    """Label/value pairs for the summary table, the same in every format."""
    removed = ", ".join(f"{n} {kind}" for kind, n in r.redacted.items()) or "none"
    return [
        ("Date", r.created),
        ("Kind of text", r.content_type),
        ("Audience", r.audience or "not given"),
        ("Public or internal", r.visibility or "not given"),
        ("Affects a decision about a person", "Yes" if r.affects_person else "No"),
        ("Stakes multiplier", f"{r.stakes}"),
        ("Reading target", f"Grade {r.target}"),
        ("Length", f"{r.words} words"),
        ("Personal details removed", removed),
        ("Reviewer", r.reviewer or "not given"),
    ]


def readability_lines(r):
    s = r.readability
    return [
        ("Reading grade (Flesch-Kincaid)", f"{s['grade']} (target: grade {r.target})"),
        ("Reading ease (0 to 100, higher is easier)", f"{s['reading_ease']}"),
        ("Average sentence length", f"{s['avg_sentence_length']} words"),
        ("Sentences over 25 words", f"{s['long_sentences']}"),
        ("Text in capitals", f"{s['caps_share']}%"),
        ("Unexplained acronyms", ", ".join(s["unexpanded_acronyms"]) or "none"),
    ]


def fix_text(fix):
    found = ", ".join(f'"{e}"' for e in fix["examples"])
    times = f" ({fix['count']} times)" if fix["count"] > 1 else ""
    return f"{SEVERITY_LABEL[fix['severity']]}: {found}{times}. Try: {fix['suggestion']}"


def flag_fields(flag):
    """The Rule Card for one flag, as label/value pairs."""
    fields = [
        ("In this sentence", flag.sentence),
        ("Why it matters", flag.why),
        ("Who is affected", flag.who_is_affected),
        ("Try instead", flag.suggestion),
    ]
    if flag.limitations:
        fields.append(("Check this yourself", flag.limitations))
    fields.append(("Source", f"{flag.source_title} ({flag.source_url})"))
    return fields


def flag_title(number, flag):
    return (f"{number}. {SEVERITY_LABEL[flag.severity]} · {flag.lens.title()} · "
            f"\"{flag.matched_text}\" · {flag.rule_id}")


# ---------------------------------------------------------------- Markdown

def to_markdown(r):
    out = ["# AI Dignity Lab evaluation report", ""]
    out += ["## Summary", "", "| | |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in summary_lines(r)]
    s = r.score
    out += ["", "## Dignity Score", "",
            f"**{s['overall']} out of 100: {s['verdict']}**", "",
            f"Fairness {s['lenses']['fairness']} · Respect {s['lenses']['respect']} · "
            f"Access {s['lenses']['access']}", ""]
    out += ["## Top fixes", ""]
    out += [f"{i}. {fix_text(f)}" for i, f in enumerate(r.top_fixes, 1)] or ["No flags found."]
    out += ["", f"## All flags ({len(r.flags)})", ""]
    for i, flag in enumerate(r.flags, 1):
        out += [f"### {flag_title(i, flag)}", ""]
        out += [f"- **{k}:** {v}" for k, v in flag_fields(flag)]
        out.append("")
    if not r.flags:
        out += ["No flags found. A person should still read the text.", ""]
    out += ["## Readability", ""]
    out += [f"- **{k}:** {v}" for k, v in readability_lines(r)]
    out += ["", "## Human review", "", "### Checklist", ""]
    out += [f"- [{'x' if done else ' '}] {item}" for item, done in zip(CHECKLIST, r.checklist)]
    out += ["", "### Reviewer notes", "", r.notes or "_No notes added._", ""]
    out += ["## Methodology and limitations", ""]
    out += [f"- {n}" for n in METHOD_NOTES]
    out += ["", "## Human-review statement", "", HUMAN_REVIEW_STATEMENT, ""]
    return "\n".join(out)


# ---------------------------------------------------------------- Word

def to_docx(r):
    from docx import Document
    from docx.shared import Pt, RGBColor

    doc = Document()
    styles = doc.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(11)

    doc.add_heading("AI Dignity Lab evaluation report", level=0)

    def table(rows):
        t = doc.add_table(rows=0, cols=2)
        t.style = "Table Grid"
        for label, value in rows:
            cells = t.add_row().cells
            cells[0].text = label
            cells[1].text = str(value)
            for run in cells[0].paragraphs[0].runs:
                run.bold = True
        doc.add_paragraph()

    doc.add_heading("Summary", level=1)
    table(summary_lines(r))

    s = r.score
    doc.add_heading("Dignity Score", level=1)
    p = doc.add_paragraph()
    run = p.add_run(f"{s['overall']} out of 100: {s['verdict']}")
    run.bold = True
    run.font.size = Pt(14)
    doc.add_paragraph(f"Fairness {s['lenses']['fairness']} · Respect {s['lenses']['respect']} · "
                      f"Access {s['lenses']['access']}")

    doc.add_heading("Top fixes", level=1)
    if r.top_fixes:
        for fix in r.top_fixes:
            doc.add_paragraph(fix_text(fix), style="List Number")
    else:
        doc.add_paragraph("No flags found.")

    doc.add_heading(f"All flags ({len(r.flags)})", level=1)
    for i, flag in enumerate(r.flags, 1):
        doc.add_heading(flag_title(i, flag), level=2)
        for label, value in flag_fields(flag):
            para = doc.add_paragraph(style="List Bullet")
            para.add_run(f"{label}: ").bold = True
            para.add_run(value)
    if not r.flags:
        doc.add_paragraph("No flags found. A person should still read the text.")

    doc.add_heading("Readability", level=1)
    table(readability_lines(r))

    doc.add_heading("Human review", level=1)
    doc.add_heading("Checklist", level=2)
    for item, done in zip(CHECKLIST, r.checklist):
        doc.add_paragraph(f"{'☑' if done else '☐'}  {item}")
    doc.add_heading("Reviewer notes", level=2)
    doc.add_paragraph(r.notes or "No notes added.")

    doc.add_heading("Methodology and limitations", level=1)
    for note in METHOD_NOTES:
        doc.add_paragraph(note, style="List Bullet")

    doc.add_heading("Human-review statement", level=1)
    para = doc.add_paragraph()
    statement = para.add_run(HUMAN_REVIEW_STATEMENT)
    statement.italic = True
    statement.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


# ---------------------------------------------------------------- PDF

def to_pdf(r):
    from fpdf import FPDF
    from fpdf.enums import XPos, YPos

    pdf = FPDF(format="Letter")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(20, 18, 20)
    # DejaVu covers curly quotes, dashes, and other characters AI text often uses.
    pdf.add_font("DejaVu", "", str(FONT_DIR / "DejaVuSans.ttf"))
    pdf.add_font("DejaVu", "B", str(FONT_DIR / "DejaVuSans-Bold.ttf"))
    pdf.set_title("AI Dignity Lab evaluation report")
    pdf.set_author("AI Dignity Lab")
    pdf.set_lang("en")
    pdf.add_page()
    width = pdf.epw

    def heading(text, size=14, space=4):
        pdf.ln(space)
        pdf.set_font("DejaVu", "B", size)
        pdf.multi_cell(width, 7, text, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(1)

    def para(text, size=10, bold=False):
        pdf.set_font("DejaVu", "B" if bold else "", size)
        pdf.multi_cell(width, 5.2, text, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def labeled(label, value, indent=0):
        # Bold label and plain value on the same wrapped line. Written as plain
        # text (no markdown), so characters like ** or -- in the user's text
        # are printed as typed.
        base = pdf.l_margin
        pdf.set_left_margin(base + indent)
        pdf.set_x(base + indent)
        pdf.set_font("DejaVu", "B", 10)
        pdf.write(5.2, f"{label}: ")
        pdf.set_font("DejaVu", "", 10)
        pdf.write(5.2, value)
        pdf.ln(5.6)
        pdf.set_left_margin(base)

    def table(rows):
        pdf.set_font("DejaVu", "", 9.5)
        with pdf.table(col_widths=(45, 85), text_align="LEFT", line_height=5.5,
                       first_row_as_headings=False) as t:
            for label, value in rows:
                row = t.row()
                row.cell(label)
                row.cell(str(value))
        pdf.ln(2)

    heading("AI Dignity Lab evaluation report", size=18, space=0)

    heading("Summary")
    table(summary_lines(r))

    s = r.score
    heading("Dignity Score")
    para(f"{s['overall']} out of 100: {s['verdict']}", size=13, bold=True)
    para(f"Fairness {s['lenses']['fairness']} · Respect {s['lenses']['respect']} · "
         f"Access {s['lenses']['access']}")

    heading("Top fixes")
    if r.top_fixes:
        for i, fix in enumerate(r.top_fixes, 1):
            para(f"{i}. {fix_text(fix)}")
            pdf.ln(1)
    else:
        para("No flags found.")

    heading(f"All flags ({len(r.flags)})")
    for i, flag in enumerate(r.flags, 1):
        para(flag_title(i, flag), size=10.5, bold=True)
        for label, value in flag_fields(flag):
            labeled(label, value, indent=4)
        pdf.ln(2)
    if not r.flags:
        para("No flags found. A person should still read the text.")

    heading("Readability")
    table(readability_lines(r))

    heading("Human review")
    para("Checklist", bold=True)
    for item, done in zip(CHECKLIST, r.checklist):
        para(f"{'☑' if done else '☐'}  {item}")
    pdf.ln(2)
    para("Reviewer notes", bold=True)
    para(r.notes or "No notes added.")

    heading("Methodology and limitations")
    for note in METHOD_NOTES:
        para(f"•  {note}")
        pdf.ln(0.5)

    heading("Human-review statement")
    para(HUMAN_REVIEW_STATEMENT)

    return bytes(pdf.output())
