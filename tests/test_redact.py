"""test_redact.py: personal details are removed before anything is shown."""

from engine.redact import redact

FAKE = (
    "Contact Jordan at jordan.lee@example.org or (973) 555-0142. "
    "Her ID is 123-45-6789 and she lives at 42 Maple Street. "
    "Backup number: 973.555.0199, account 987654321."
)


def test_fake_personal_details_are_removed():
    clean, counts = redact(FAKE)
    for secret in ["jordan.lee@example.org", "555-0142", "123-45-6789",
                   "42 Maple Street", "555.0199", "987654321"]:
        assert secret not in clean, secret
    assert counts == {"email": 1, "id number": 2, "phone": 2, "street address": 1}


def test_ordinary_text_is_untouched():
    text = "Shifts start at 9 a.m. and pay is $18 per hour for 40 hours."
    assert redact(text) == (text, {})


def test_placeholders_are_not_flagged_as_acronyms():
    from engine.loader import load_rules
    from engine.matchers import check_text
    clean, _ = redact("Email jordan@example.org for details.")
    flags = check_text(clean, load_rules())
    assert not [f for f in flags if f.rule_id == "ACC-ACR-001"]
