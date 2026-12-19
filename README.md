
# AI Dignity Lab

AI Dignity Lab is a free, plain-language checker that tells everyday people whether an AI-written job posting, customer reply, parent letter, or lesson talks down to someone, leaves someone out, or runs into the law, and shows exactly why, with a cited source and a better way to say it.

Built by Victory Ajayi as a ChiEAC Fellow with the Chicago Education Advocacy Cooperative.

**Status:** In development (Nov–Dec 2026)

License: MIT

## Run it on your computer

```
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app/Home.py
```

The app opens at http://localhost:8501 with four pages: Home, Single Check,
Rule Library, and About. Single Check ends with a human review checklist and
downloadable reports in PDF, Word, and Markdown.

## Workshop kit

The `workshop/` folder holds a 60-minute workshop, "Does Your AI Talk Down to
People?": a slide-by-slide deck outline, a participant worksheet with an answer
key, and ten tested before-and-after examples.

## Test it

```
pytest                                   # every rule, the scorer, redaction, and the app pages
python -m engine.cli corpus/demo_job_posting.txt --type hiring
python -m engine.evaluate run            # compare the rules with the labeled corpus
```

See [docs/methodology.md](docs/methodology.md) for how the rules were tested.

