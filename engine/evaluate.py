"""
evaluate.py: tests the rules against the labeled corpus and measures precision.

Three commands, run from the repo folder:

    python -m engine.evaluate run
        Runs every sample in corpus/samples.csv and compares the flags with
        your labels (expected_rules). Shows hits, misses, and extra flags.
        Saves corpus/results.csv.

    python -m engine.evaluate packet
        Builds corpus/reviewer_packet.csv: every flag from 30 samples, with an
        empty 'agree' column for your second reviewer to fill in.

    python -m engine.evaluate score corpus/reviewer_packet_completed.csv
        Reads the reviewer's answers and calculates precision.
        Saves corpus/precision_report.md.

Two different numbers come out of this file:
- Label agreement (from 'run') compares the tool with YOUR labels.
- Reviewer precision (from 'score') compares the tool with an independent
  person. Reviewer precision is the Gate number in the brief.
"""

import argparse
import csv
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

from engine.loader import load_rules
from engine.matchers import check_text

REPO = Path(__file__).resolve().parent.parent
CORPUS = REPO / "corpus" / "samples.csv"
RESULTS = REPO / "corpus" / "results.csv"
PACKET = REPO / "corpus" / "reviewer_packet.csv"
REPORT = REPO / "corpus" / "precision_report.md"

PACKET_FIELDS = ["flag_no", "sample_id", "content_type", "rule_id", "matched_text",
                 "sentence", "why", "agree", "note"]


def read_samples(path=CORPUS):
    """Load the corpus as a list of dicts."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def expected_set(sample):
    """The labeled rule ids for a sample, as a set. Labels are separated by ';'."""
    return {r.strip() for r in sample["expected_rules"].split(";") if r.strip()}


def run_corpus(samples, rules):
    """Run every sample. Return one result per sample with its flags."""
    results = []
    for sample in samples:
        flags = check_text(sample["text"], rules, content_type=sample["content_type"])
        results.append({"sample": sample, "flags": flags})
    return results


def precision(agree, disagree):
    """Share of flags judged correct. Returns None when there is nothing to judge."""
    total = agree + disagree
    return None if total == 0 else agree / total


# ---------- run ----------

def cmd_run(rules):
    samples = read_samples()
    results = run_corpus(samples, rules)

    correct_flags = extra_flags = caught = missed = 0
    rows = []
    print(f"\nRunning {len(samples)} samples against {len(rules)} rules\n")

    for result in results:
        sample = result["sample"]
        expected = expected_set(sample)
        fired = {f.rule_id for f in result["flags"]}

        hits = expected & fired
        misses = expected - fired
        extras = fired - expected

        correct_flags += sum(1 for f in result["flags"] if f.rule_id in expected)
        extra_flags += sum(1 for f in result["flags"] if f.rule_id not in expected)
        caught += len(hits)
        missed += len(misses)

        if misses or extras:
            print(f"{sample['id']} ({sample['content_type']})")
            if misses:
                print(f"   Missed (labeled, not flagged): {', '.join(sorted(misses))}")
            if extras:
                print(f"   Extra (flagged, not labeled):  {', '.join(sorted(extras))}")

        rows.append({
            "id": sample["id"],
            "content_type": sample["content_type"],
            "expected_rules": ";".join(sorted(expected)),
            "fired_rules": ";".join(sorted(fired)),
            "missed": ";".join(sorted(misses)),
            "extra": ";".join(sorted(extras)),
        })

    with open(RESULTS, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    label_precision = precision(correct_flags, extra_flags)
    recall = caught / (caught + missed) if caught + missed else None
    print("\nAgainst your labels (not the Gate number):")
    print(f"   Flags: {correct_flags + extra_flags}  "
          f"(matching a label {correct_flags}, extra {extra_flags})")
    if label_precision is not None:
        print(f"   Label agreement: {label_precision:.1%}")
    if recall is not None:
        print(f"   Recall: {recall:.1%}  ({caught} of {caught + missed} labeled problems caught)")
    print(f"\nSaved per-sample results to {RESULTS.relative_to(REPO)}\n")


# ---------- packet ----------

def pick_samples(results, how_many):
    """
    Pick samples that have at least one flag, spread across content types
    by taking one from each type in turn.
    """
    by_type = defaultdict(list)
    for result in results:
        if result["flags"]:
            by_type[result["sample"]["content_type"]].append(result)

    picked = []
    while len(picked) < how_many and any(by_type.values()):
        for content_type in sorted(by_type):
            if by_type[content_type] and len(picked) < how_many:
                picked.append(by_type[content_type].pop(0))
    return sorted(picked, key=lambda r: r["sample"]["id"])


def cmd_packet(rules, how_many):
    results = run_corpus(read_samples(), rules)
    picked = pick_samples(results, how_many)

    rows = []
    for result in picked:
        for flag in result["flags"]:
            rows.append({
                "flag_no": len(rows) + 1,
                "sample_id": result["sample"]["id"],
                "content_type": result["sample"]["content_type"],
                "rule_id": flag.rule_id,
                "matched_text": flag.matched_text,
                "sentence": flag.sentence,
                "why": flag.why,
                "agree": "",
                "note": "",
            })

    with open(PACKET, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=PACKET_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nReviewer packet: {len(picked)} samples, {len(rows)} flags")
    print(f"Saved to {PACKET.relative_to(REPO)}")
    print("Send it with corpus/reviewer_instructions.md.\n")


# ---------- score ----------

def read_answer(value):
    """Turn the reviewer's answer into True (agree), False (disagree), or None."""
    value = (value or "").strip().lower()
    if value in {"y", "yes", "agree", "a"}:
        return True
    if value in {"n", "no", "disagree", "d"}:
        return False
    return None


def cmd_score(path):
    path = Path(path)
    if not path.is_file():
        sys.exit(f"File not found: {path}")
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows or "agree" not in rows[0]:
        sys.exit("This file has no 'agree' column. Is it the reviewer packet?")

    blank = [r["flag_no"] for r in rows if read_answer(r["agree"]) is None]
    if blank:
        sys.exit(f"These flags have no Y or N answer yet: {', '.join(blank)}")

    agree = sum(1 for r in rows if read_answer(r["agree"]))
    disagree = len(rows) - agree
    overall = precision(agree, disagree)

    per_rule = defaultdict(lambda: [0, 0])          # rule -> [agree, disagree]
    per_sample = defaultdict(lambda: [0, 0])
    for r in rows:
        slot = 0 if read_answer(r["agree"]) else 1
        per_rule[r["rule_id"]][slot] += 1
        per_sample[r["sample_id"]][slot] += 1

    samples_reviewed = len(per_sample)
    gate = "MEETS" if overall >= 0.85 else "BELOW"

    lines = [
        "# Reviewer precision report",
        "",
        f"Scored on {date.today().isoformat()} from `{path.name}`.",
        "",
        f"**Precision: {overall:.1%}** ({agree} of {len(rows)} flags agreed) "
        f"across {samples_reviewed} samples. {gate} the 85% Gate 3 bar.",
        "",
        "## By rule",
        "",
        "| Rule | Agree | Disagree | Precision |",
        "|---|---|---|---|",
    ]
    for rule_id in sorted(per_rule):
        a, d = per_rule[rule_id]
        lines.append(f"| {rule_id} | {a} | {d} | {precision(a, d):.0%} |")

    disagreements = [r for r in rows if not read_answer(r["agree"])]
    if disagreements:
        lines += ["", "## Disagreements (rules to review)", ""]
        for r in disagreements:
            note = f" Reviewer note: {r['note']}" if r.get("note") else ""
            lines.append(f"- **{r['rule_id']}** on {r['sample_id']}: "
                         f"\"{r['matched_text']}\" in \"{r['sentence']}\".{note}")

    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Record agreement per sample in the corpus, for example "2/3".
    samples = read_samples()
    for sample in samples:
        if sample["id"] in per_sample:
            a, d = per_sample[sample["id"]]
            sample["reviewer_agreed"] = f"{a}/{a + d}"
    with open(CORPUS, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(samples[0].keys()))
        writer.writeheader()
        writer.writerows(samples)

    print(f"\nReviewer precision: {overall:.1%}  ({agree} of {len(rows)} flags, "
          f"{samples_reviewed} samples)  {gate} the 85% bar")
    print(f"Report saved to {REPORT.relative_to(REPO)}")
    print("reviewer_agreed column updated in corpus/samples.csv\n")


def main():
    parser = argparse.ArgumentParser(description="Evaluate AI Dignity Lab rules on the corpus.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("run", help="compare flags with your labels")
    packet = sub.add_parser("packet", help="build the reviewer packet")
    packet.add_argument("--samples", type=int, default=30, help="how many samples (default 30)")
    score = sub.add_parser("score", help="score a completed reviewer packet")
    score.add_argument("file", help="the completed packet CSV")
    args = parser.parse_args()

    if args.command == "score":
        cmd_score(args.file)
        return
    rules = load_rules()
    if args.command == "run":
        cmd_run(rules)
    else:
        cmd_packet(rules, args.samples)


if __name__ == "__main__":
    main()
