#!/usr/bin/env python3
"""TD 3, Step 6: recompute every figure of slide 3 from the raw files.

Reads only the traces (td1/traces-td1.csv, td3/traces-day-model.csv), the
references (td1/reference-td1.csv), the question types (td1/questions-td1.json)
and the prices of the day (td3/day-prices.csv). It does not read the tables of
Pairs A and B, so it is an independent check of the figures shown on slide 3.
No network call, standard library only.

Usage, from the root of the repository:
    python td3/C-analysis/slide3_figures.py
"""
import csv
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
N, E, A, Z = 20, 200.0, 2.0, 1.96          # questions, cost of an error, cost of an abstention (td3/B-decision/decision.md)
M20, M120 = "openai/gpt-oss-20b", "openai/gpt-oss-120b"
LING = "inclusionai/ling-3.0-flash-sante:free"


def read(path):
    with open(ROOT / path, newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


rows = read("td1/traces-td1.csv") + read("td3/traces-day-model.csv")
def utc(text):
    moment = datetime.fromisoformat(text)
    return moment.astimezone(timezone.utc).replace(tzinfo=None) if moment.tzinfo else moment


rows.sort(key=lambda r: utc(r["date_utc"]))      # stable: file order breaks ties
reference = {r["case_id"]: int(r["revenue_cents"]) for r in read("td1/reference-td1.csv")}
types = {q["id"]: q["type"] for q in json.loads((ROOT / "td1/questions-td1.json").read_text(encoding="utf-8"))["questions"]}
prices = {r["model_id"]: r for r in read("td3/day-prices.csv")}
cases = sorted(reference)

last = {}
for r in rows:
    last[(r["model_requested"], r["case_id"])] = r


def value(model, case):
    """The value a model proposes on a question, or None (no answer)."""
    r = last[(model, case)]
    return int(r["value"]) if r["verdict"] in ("correct", "incorrect") and r["value"] != "" else None


def outcome(v, case):
    return "no answer" if v is None else "right" if v == reference[case] else "wrong"


def vote(models, case, k=2, withdrawn=()):
    """Strict majority k of n; a withdrawn or silent member stays in n and does not vote."""
    votes = Counter(v for m in models if m not in withdrawn and (v := value(m, case)) is not None)
    best = votes.most_common(1)
    return best[0][0] if best and best[0][1] >= k else None


def routed(case):
    """Routing rule of td2/C-routing/regle-routage.md, column "First model called"."""
    return M20 if types[case] in ("period", "product list") else M120


def call_cost(models_by_case):
    """API equivalent of every call (retries included) of the given model on each question."""
    total, missing = 0.0, 0
    for case, model in models_by_case:
        price = prices[model]
        for r in rows:
            if r["model_requested"] == model and r["case_id"] == case and r["tokens_prompt"] != "":
                if price["input_usd_per_million"] in ("N/A", ""):
                    missing += 1
                    continue
                total += (int(r["tokens_prompt"]) * float(price["input_usd_per_million"])
                          + int(r["tokens_completion"]) * float(price["output_usd_per_million"])) / 1_000_000
    return total / N, missing


def tally(values):
    c = Counter(outcome(v, case) for case, v in values)
    return c["right"], c["wrong"], c["no answer"]


def wilson_upper(k, n=N, z=Z):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre + half


configs = {
    "Day quorum": ([(c, vote([M120, M20, LING], c)) for c in cases], [(c, m) for c in cases for m in (M120, M20, LING)]),
    "GPT-OSS 20B": ([(c, value(M20, c)) for c in cases], [(c, M20) for c in cases]),
    "GPT-OSS 120B": ([(c, value(M120, c)) for c in cases], [(c, M120) for c in cases]),
    "Routing": ([(c, value(routed(c), c)) for c in cases], [(c, routed(c)) for c in cases]),
}

print("Slide 3 table (USD per question; E = 200, A = 2)")
calls = {}
for name, (values, used) in configs.items():
    right, wrong, none = tally(values)
    cost, missing = call_cost(used)
    calls[name] = cost
    errors = wrong / N * E + none / N * A
    if missing:
        print(f"  {name} ({right}/20): API equivalent N/A ({missing} unpriced calls), known {cost:.10f}; "
              f"total N/A, at least {cost + errors:.10f}; wrong {wrong} of 20, no answer {none} of 20")
    else:
        print(f"  {name} ({right}/20): API equivalent {cost:.10f}; total {cost + errors:.10f}; "
              f"wrong {wrong} of 20, no answer {none} of 20")

t120 = [r for r in rows if r["model_requested"] == M120 and r["tokens_prompt"] != ""]
tin, tout = sum(int(r["tokens_prompt"]) for r in t120), sum(int(r["tokens_completion"]) for r in t120)
p = prices[M120]
print(f"\nGPT-OSS 120B cost from the tokens: {len(t120)} calls of td1/traces-td1.csv, {tin} input and {tout} output tokens;"
      f" price {p['input_usd_per_million']} / {p['output_usd_per_million']} USD per M ({p['price_date']}, {p['price_source']})")
print(f"  ({tin} x {p['input_usd_per_million']} + {tout} x {p['output_usd_per_million']}) / 1,000,000 / 20 = "
      f"{(tin * float(p['input_usd_per_million']) + tout * float(p['output_usd_per_million'])) / 1e6 / N:.10f}")

single_errors = [(m.split("/")[-1], c) for c in cases for m in (M120, M20, LING) if outcome(value(m, c), c) == "wrong"]
print(f"\nSingle-model errors outvoted by the day quorum: {single_errors}")

e_star = (calls["Routing"] - calls["GPT-OSS 20B"]) / (1 / N)
p_star = (calls["Day quorum"] - calls["Routing"]) / E
print(f"Tipping point E* (20B vs routing): {e_star:.8f} USD per error")
print(f"Tipping point p* (routing vs day quorum, known calls of the quorum): {p_star:.4e}, "
      f"one error every {1 / p_star:,.0f} questions (lower bound)")

up = wilson_upper(0)
print(f"Wilson 95 % upper bound, 0 wrong of 20: {100 * up:.1f} %; errors at the upper bound: {up * E:.2f} USD per question")

mod = [(c, vote([M120, M20, LING], c, withdrawn=(M120,))) for c in cases]
right, wrong, none = tally(mod)
print(f"\nModified case (120B withdrawn), day quorum: {right}/20 right, {wrong} wrong, {none} abstentions "
      f"({[c for c, v in mod if v is None]}); abstention part {none}/20 x {A} = {none / N * A:.2f} USD per question")
