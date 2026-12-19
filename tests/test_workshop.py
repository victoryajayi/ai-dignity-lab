"""test_workshop.py: the workshop's before-and-after examples stay accurate."""

from pathlib import Path

import pytest
import yaml

from engine.loader import load_rules
from engine.matchers import check_text

EXAMPLES = yaml.safe_load(
    (Path(__file__).resolve().parent.parent / "workshop" / "before_after.yaml").read_text())
RULES = load_rules()


def test_there_are_ten_examples():
    assert len(EXAMPLES) == 10


@pytest.mark.parametrize("ex", EXAMPLES, ids=[e["id"] for e in EXAMPLES])
def test_before_is_flagged_and_after_is_clean(ex):
    before = {f.rule_id for f in check_text(ex["before"], RULES, ex["content_type"])}
    after = check_text(ex["after"], RULES, ex["content_type"])
    assert set(ex["flags_before"]) <= before
    assert not after, [f.rule_id for f in after]
