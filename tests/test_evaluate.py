"""test_evaluate.py: checks the precision math and the corpus file itself."""

from engine.evaluate import expected_set, precision, read_answer, read_samples
from engine.loader import load_rules


def test_precision_math():
    assert precision(35, 5) == 0.875
    assert precision(0, 0) is None


def test_reviewer_answers_are_read_loosely():
    assert read_answer("Y") is True
    assert read_answer(" yes ") is True
    assert read_answer("Disagree") is False
    assert read_answer("") is None
    assert read_answer("maybe") is None


def test_corpus_has_at_least_60_samples_with_unique_ids():
    samples = read_samples()
    ids = [s["id"] for s in samples]
    assert len(samples) >= 60
    assert len(ids) == len(set(ids))


def test_every_label_is_a_real_rule():
    rule_ids = {rule["id"] for rule in load_rules()}
    for sample in read_samples():
        unknown = expected_set(sample) - rule_ids
        assert not unknown, f"{sample['id']} has unknown labels: {unknown}"


def test_corpus_includes_clean_samples():
    clean = [s for s in read_samples() if not expected_set(s)]
    assert len(clean) >= 8, "keep clean samples so false alarms can be measured"
