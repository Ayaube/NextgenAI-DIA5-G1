"""TD 3 - Step 2 (Pair B): right / wrong / no-answer counts per configuration.

Offline replay of the recorded traces, no network call.
Run from the repository root:

    python td3/B-decision/step2_outcomes.py                                   # before 13:30, without the day model
    python td3/B-decision/step2_outcomes.py --day td3/traces-day-model.csv    # once the day file is copied into td3/

Writes td3/B-decision/outcomes.csv (one row per configuration, right + wrong + no_answer = 20)
and td3/B-decision/outcomes-detail.csv (one row per question and configuration).

Scoring rules (TD 3 assignment, Step 2):
- a single model is right when its value equals the reference, wrong when it returns
  another value, and no-answer when it returns no value (sql_invalid, not_executed);
- a quorum is right when k votes agree on the reference value, wrong when k votes agree
  on another value (wrong consensus), and abstains otherwise;
- the routing rule (td2/C-routing/regle-routage.md, internal-dashboard column) sends each
  family to its first model and is scored like that single model.
The reference is only used after the decision, never to choose the value.
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
TRACES_TD1 = ROOT / "td1" / "traces-td1.csv"
REFERENCE = ROOT / "td1" / "reference-td1.csv"

M120 = ("groq", "openai/gpt-oss-120b")
M20 = ("groq", "openai/gpt-oss-20b")
QWEN = ("groq", "qwen/qwen3.8-27b")
NORTH = ("openrouter", "cohere/north-mini-code:free")
DOTS = ("openrouter", "dots-studio/dots-3-note-preview:free")

# Routing rule of TD 2 (regle-routage.md, section 3, "First model called")
FAMILY = {
    **{c: "F1" for c in ["C01", "C04", "C05", "C06", "C07", "C20"]},
    **{c: "F2" for c in ["C02", "C08", "C09", "C11"]},
    "C10": "F2b",
    **{c: "F3" for c in ["C03", "C12", "C13", "C14"]},
    **{c: "F4" for c in ["C15", "C16", "C17", "C18", "C19"]},
}
FIRST_MODEL = {"F1": M20, "F2": M120, "F2b": M120, "F3": M20, "F4": M120}


def load_last_attempts(path):
    """Last attempt per (provider, model_requested, case_id); replayed lines keep their counters."""
    last = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["provider"], row["model_requested"], row["case_id"])
            if key not in last or row["date_utc"] >= last[key]["date_utc"]:
                last[key] = row
    return last


def value_of(row):
    """Integer cents if the model returned an executed value, else None."""
    if row is None or row["verdict"] not in ("correct", "incorrect"):
        return None
    v = (row.get("value") or "").strip()
    return int(float(v)) if v != "" else None


def vote_k_sur_n(values, k):
    """Same contract as td2/A-quorum vote_k_sur_n: members without a value stay in n."""
    n = len(values)
    if not n // 2 < k <= n:
        raise ValueError("k must be a strict majority")
    counts = {}
    for v in values:
        if v is not None:
            counts[v] = counts.get(v, 0) + 1
    for v, c in counts.items():
        if c >= k:
            return v
    return None


def outcome(value, ref):
    if value is None:
        return "no_answer"
    return "right" if value == ref else "wrong"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", help="traces-day-model.csv of the day (copied into td3/)")
    args = ap.parse_args()

    refs = {}
    with open(REFERENCE, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            refs[row["case_id"]] = int(row["revenue_cents"])
    cases = sorted(refs)

    last = load_last_attempts(TRACES_TD1)
    day = None
    if args.day:
        day_last = load_last_attempts(args.day)
        models = {(p, m) for (p, m, _) in day_last}
        if len(models) != 1:
            raise SystemExit(f"Expected one day model, found {models}")
        day = models.pop()
        last.update(day_last)

    def val(model, case):
        return value_of(last.get((model[0], model[1], case)))

    configs = {
        "1. gpt-oss-20b alone": lambda c: val(M20, c),
        "2. gpt-oss-120b alone": lambda c: val(M120, c),
        "4. TD2 quorum 2 of 3 (120b, north, qwen)": lambda c: vote_k_sur_n([val(m, c) for m in (M120, NORTH, QWEN)], 2),
        "6. TD2 routing rule (first model per family)": lambda c: val(FIRST_MODEL[FAMILY[c]], c),
        "opt. quorum 3 of 5 (five TD1 models)": lambda c: vote_k_sur_n([val(m, c) for m in (M120, M20, NORTH, QWEN, DOTS)], 3),
    }
    if day:
        configs["3. day model alone"] = lambda c: val(day, c)
        configs["5. day quorum 2 of 3 (120b, 20b, day model)"] = lambda c: vote_k_sur_n([val(m, c) for m in (M120, M20, day)], 2)

    summary, detail = [], []
    for name in sorted(configs):
        counts = {"right": 0, "wrong": 0, "no_answer": 0}
        for c in cases:
            v = configs[name](c)
            o = outcome(v, refs[c])
            counts[o] += 1
            detail.append({"configuration": name, "case_id": c, "value": "" if v is None else v,
                           "reference": refs[c], "outcome": o})
        assert sum(counts.values()) == len(cases) == 20
        summary.append({"configuration": name, **counts, "total": 20})

    out = OUT
    with open(out / "outcomes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["configuration", "right", "wrong", "no_answer", "total"])
        w.writeheader(); w.writerows(summary)
    with open(out / "outcomes-detail.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["configuration", "case_id", "value", "reference", "outcome"])
        w.writeheader(); w.writerows(detail)

    for s in summary:
        print(f"{s['configuration']:<50} right {s['right']:>2} of 20 | wrong {s['wrong']:>2} of 20 | no answer {s['no_answer']:>2} of 20")
    for d in detail:
        if d["outcome"] != "right":
            print(f"  {d['configuration']} {d['case_id']}: {d['outcome']} (value {d['value'] if d['value'] != '' else '-'}, reference {d['reference']})")


if __name__ == "__main__":
    main()
