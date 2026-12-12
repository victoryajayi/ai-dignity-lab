"""test_scorer.py: the Dignity Score follows brief section 6.4 exactly."""

from engine.matchers import Flag
from engine.scorer import (deduction, dignity_score, reading_penalty, run_check,
                           survey_settings, top_fixes, verdict)
from engine.loader import load_rules


def flag(rule_id, severity, lens="fairness", text="x"):
    return Flag(rule_id=rule_id, lens=lens, category="c", severity=severity,
                matched_text=text, sentence="s", why="w", who_is_affected="a",
                suggestion="try this", source_title="t", source_url="https://x")


def test_deduction_weights_and_repeats():
    # High 12 + Medium 5 + Low 2 = 19
    assert deduction([flag("A", "high"), flag("B", "medium"), flag("C", "low")]) == 19
    # Same rule twice: 12 + 6 (half weight the second time)
    assert deduction([flag("A", "high"), flag("A", "high")]) == 18


def test_stakes_multiplier_and_floor():
    flags = [flag("A", "high"), flag("B", "high")]          # 24 points
    assert dignity_score(flags, 8, 10, 1.5)["overall"] == 64  # 100 - 36
    many = [flag(str(i), "high") for i in range(20)]
    assert dignity_score(many, 8, 10, 1.5)["overall"] == 0    # floored at 0


def test_reading_penalty():
    assert reading_penalty(10, 10) == 0
    assert reading_penalty(12.5, 10) == 5   # more than 2 above
    assert reading_penalty(14.5, 10) == 10  # more than 4 above


def test_reading_penalty_hits_access_subscore_only():
    result = dignity_score([], grade=15, target=8, stakes=1.0)
    assert result["overall"] == 90
    assert result["lenses"] == {"fairness": 100, "respect": 100, "access": 90}


def test_verdict_bands():
    assert verdict(85) == "Ready with minor edits"
    assert verdict(84) == "Needs revision"
    assert verdict(60) == "Needs revision"
    assert verdict(59) == "Do not send without human review"


def test_top_fixes_rank_by_severity_times_frequency():
    flags = [flag("LOW", "low")] * 5 + [flag("HIGH", "high")] + [flag("MED", "medium")] * 2
    order = [fix["rule_id"] for fix in top_fixes(flags)]
    assert order == ["HIGH", "MED", "LOW"]   # 12, 10, 10: a tie goes to the more severe rule


def test_survey_raises_stakes_for_decisions_about_people():
    assert survey_settings("customer_service", affects_person=False)["stakes"] == 1.0
    assert survey_settings("customer_service", affects_person=True)["stakes"] == 1.5
    assert survey_settings("education", False, reading_target=6)["target"] == 6


def test_full_check_handles_empty_and_non_english_text():
    rules = load_rules()
    empty = run_check("", rules, "communications")
    assert empty["score"]["overall"] == 100 and empty["flags"] == []
    spanish = run_check("Buscamos una persona responsable para el turno de noche.",
                        rules, "hiring")
    assert 0 <= spanish["score"]["overall"] <= 100


def test_full_check_on_demo_posting():
    with open("corpus/demo_job_posting.txt", encoding="utf-8") as f:
        result = run_check(f.read(), load_rules(), "hiring", affects_person=True)
    assert result["score"]["verdict"] == "Do not send without human review"
    assert len(result["top_fixes"]) == 3


def test_readability_formulas():
    from engine.scorer import readability, syllables
    assert syllables("cat") == 1 and syllables("accessibility") == 6
    easy = readability("The cat sat on the mat. It was happy.")
    hard = readability("Notwithstanding the aforementioned considerations, organizational "
                       "accountability necessitates comprehensive documentation of "
                       "algorithmic decision-making methodologies.")
    assert easy["grade"] < 4 and easy["reading_ease"] > 90
    assert hard["grade"] > 16 and hard["reading_ease"] < 10
