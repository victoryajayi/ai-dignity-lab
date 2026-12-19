"""test_app.py: every page loads, and the Single Check page handles real input."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

REPO = Path(__file__).resolve().parent.parent

DEMO = (Path(__file__).resolve().parent.parent / "corpus" / "demo_job_posting.txt").read_text(encoding="utf-8")


def run_page(path):
    app = AppTest.from_file(str(REPO / path), default_timeout=30)
    app.run()
    assert not app.exception, app.exception
    return app


def test_every_page_loads():
    for path in ["app/Home.py", "app/pages/1_Single_Check.py",
                 "app/pages/2_Rule_Library.py", "app/pages/3_About.py"]:
        run_page(path)


def test_single_check_scores_the_demo_posting():
    app = run_page("app/pages/1_Single_Check.py")
    app.selectbox[1].set_value("hiring")
    app.text_area[0].input(DEMO)
    app.button[0].click().run()
    assert not app.exception
    headings = [h.value for h in app.subheader]
    assert any(h.startswith("Dignity Score:") for h in headings)
    # One Rule Card per flag. 11, not 12: the "calm down" rule does not apply to hiring.
    assert len(app.expander) == 11


def test_single_check_warns_on_empty_text():
    app = run_page("app/pages/1_Single_Check.py")
    app.button[0].click().run()
    assert app.warning and "paste some text" in app.warning[0].value


def test_single_check_redacts_before_showing():
    app = run_page("app/pages/1_Single_Check.py")
    app.text_area[0].input("Email jordan@example.org. Click here to apply.")
    app.button[0].click().run()
    shown = " ".join(str(e.value) for e in app.markdown) + " ".join(str(i.value) for i in app.info)
    assert "jordan@example.org" not in shown
    assert "removed 1 email" in shown


def test_rule_library_search():
    app = run_page("app/pages/2_Rule_Library.py")
    app.text_input[0].input("wheelchair").run()
    assert 1 <= len(app.expander) < 40


def test_single_check_offers_three_report_downloads():
    app = run_page("app/pages/1_Single_Check.py")
    app.text_area[0].input(DEMO)
    app.button[0].click().run()
    assert not app.exception
    assert len(app.checkbox) == 6
    labels = [b.proto.label for b in app.get("download_button")]
    assert labels == ["Download PDF", "Download Word", "Download Markdown"]
