#!/usr/bin/env python3
"""TD 3, Pair C: tipping point, uncertainty and decision re-read at the upper bound.

Reads the configuration table of Pair A/B (one line per configuration) and the
use-case parameters of td3/C-analysis/analysis-params.json, then prints every
figure of td3/C-analysis/analysis.md with its formula. No network call,
standard library only.

Usage, from the root of the repository:
    python td3/C-analysis/analysis.py              # default table and params
    python td3/C-analysis/analysis.py --table td3/A-costs/configuration-table.csv --params td3/C-analysis/analysis-params.json
    python td3/C-analysis/analysis.py --selftest   # checks against Lecture 3 and the TD 3 table

Formulas (TD 3 assignment, Step 2 and Step 3; Lecture 3, slides 30 to 35):
    total cost per question = calls per question + (wrong / n) x E + (no answer / n) x A
    tipping point           = the value of one moving number for which two totals are equal
    Wilson 95 % interval     = centre +/- half-width, z = 1.96
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
Z = 1.96
NA = "N/A"


# --------------------------------------------------------------------------
# Formulas
# --------------------------------------------------------------------------
def wilson(k: int, n: int, z: float = Z) -> tuple[float, float]:
    """95 % Wilson interval of a frequency k out of n."""
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def total_cost(calls_pq, wrong, no_answer, n, error_cost, abstention_cost):
    """Total cost per question; calls_pq is None when the cost of the calls is N/A."""
    errors = wrong / n * error_cost
    abstentions = no_answer / n * abstention_cost
    total = None if calls_pq is None else calls_pq + errors + abstentions
    return {"calls": calls_pq, "errors": errors, "abstentions": abstentions, "total": total}


def tipping_error_cost(x, y, n, abstention_cost):
    """E for which X and Y have the same total. None when both make the same number of errors."""
    if x["wrong"] == y["wrong"]:
        return None
    return ((y["calls"] - x["calls"]) + (y["no_answer"] - x["no_answer"]) / n * abstention_cost) \
        / ((x["wrong"] - y["wrong"]) / n)


def tipping_error_rate(x, y, n, error_cost, abstention_cost):
    """Error rate of X (other numbers fixed) for which X and Y have the same total."""
    other = y["calls"] + y["wrong"] / n * error_cost + y["no_answer"] / n * abstention_cost
    return (other - x["calls"] - x["no_answer"] / n * abstention_cost) / error_cost


def tipping_call_cost(x, y, n, error_cost, abstention_cost):
    """Extra cost of calls per question of Y over X for which the two totals are equal."""
    return (x["wrong"] - y["wrong"]) / n * error_cost + (x["no_answer"] - y["no_answer"]) / n * abstention_cost


# --------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------
def number(text):
    text = (text or "").strip()
    return None if text in ("", NA, "n/a", "NA") else float(text)


def load_table(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f"Configuration table not found: {path}\n"
                         "Pair A writes it; pass another path with --table.")
    with open(path, newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    table = {}
    for row in rows:
        n = int(row.get("questions_submitted") or 20)
        wrong, ok, no_answer = int(row["incorrect"]), int(row["correct"]), int(row["abstentions"])
        if ok + wrong + no_answer != n:
            raise SystemExit(f"{row['configuration']}: correct + incorrect + abstentions = "
                             f"{ok + wrong + no_answer}, not {n}")
        per_q = number(row.get("api_equivalent_per_question_usd_ex_tax"))
        if per_q is None and number(row.get("api_equivalent_usd_ex_tax")) is not None:
            per_q = number(row["api_equivalent_usd_ex_tax"]) / n   # divided by the questions asked
        table[row["configuration"]] = {"name": row["configuration"], "n": n, "correct": ok,
                                       "wrong": wrong, "no_answer": no_answer, "calls": per_q}
    return table


def load_params(path: Path) -> dict:
    params = json.loads(path.read_text(encoding="utf-8"))
    missing = [k for k in ("use_case", "error_cost_usd", "abstention_cost_usd", "config_x", "config_y")
               if params.get(k) in (None, "")]
    if missing:
        raise SystemExit(f"{path}: fill in {', '.join(missing)}")
    return params


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------
def usd(value, digits=6):
    return NA if value is None else f"{value:.{digits}f} USD"


def pct(value):
    return f"{100 * value:.1f} %"


def report(table: dict, params: dict) -> None:
    e, a = float(params["error_cost_usd"]), float(params["abstention_cost_usd"])
    names = list(dict.fromkeys([params["config_x"], params["config_y"]] + [c for c in params.get("other_configs", []) if c]))
    unknown = [c for c in names if c not in table]
    if unknown:
        raise SystemExit(f"configurations not in the table: {unknown}; available: {list(table)}")
    x, y = table[params["config_x"]], table[params["config_y"]]
    n = x["n"]

    print(f"## Use case: {params['use_case']}")
    print(f"E (cost of an error) = {e} USD ; A (cost of an abstention) = {a} USD ; n = {n} questions\n")

    print("## Total cost per question")
    print("| Configuration | Calls / question | Wrong | No answer | Errors part | Abstentions part | Total / question |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    totals = {}
    for name in names:
        c = table[name]
        t = total_cost(c["calls"], c["wrong"], c["no_answer"], n, e, a)
        totals[name] = t
        print(f"| {name} | {usd(c['calls'])} | {c['wrong']} of {n} | {c['no_answer']} of {n} | "
              f"{usd(t['errors'])} | {usd(t['abstentions'])} | {usd(t['total'])} |")
    print()

    print(f"## Tipping point: X = {x['name']}, Y = {y['name']}")
    if x["calls"] is None or y["calls"] is None:
        print("The cost of the calls of X or Y is N/A: no tipping point on the cost of the calls can be computed.")
        print("Choose two configurations whose cost per question is known.\n")
    else:
        e_star = tipping_error_cost(x, y, n, a)
        if e_star is None:
            print(f"X and Y make the same number of wrong answers ({x['wrong']} of {n}): "
                  "the cost of an error cannot change the decision. The moving number is the error rate of X.")
            p_star = tipping_error_rate(x, y, n, e, a)
            print(f"Equation: calls_X + p x E + no_answer_X/n x A = calls_Y + wrong_Y/n x E + no_answer_Y/n x A")
            print(f"  {x['calls']:.6f} + p x {e} + {x['no_answer']}/{n} x {a} = "
                  f"{y['calls']:.6f} + {y['wrong']}/{n} x {e} + {y['no_answer']}/{n} x {a}")
            print(f"  p* = {p_star:.6f} = {pct(p_star)} ({p_star * n:.2f} wrong answers out of {n})")
            print(f"Below {pct(p_star)} of wrong answers for X, X is cheaper; above, Y is cheaper.\n")
            params["_moving"], params["_threshold"] = "error_rate_x", p_star
        else:
            print("Equation: calls_X + wrong_X/n x E + no_answer_X/n x A = calls_Y + wrong_Y/n x E + no_answer_Y/n x A")
            print(f"  {x['calls']:.6f} + {x['wrong']}/{n} x E + {x['no_answer']}/{n} x {a} = "
                  f"{y['calls']:.6f} + {y['wrong']}/{n} x E + {y['no_answer']}/{n} x {a}")
            print(f"  E* = {e_star:.4f} USD per error")
            cheaper_low = x["name"] if x["wrong"] > y["wrong"] else y["name"]
            cheaper_high = y["name"] if cheaper_low == x["name"] else x["name"]
            side = "above" if e > e_star else "below"
            print(f"Below {e_star:.4f} USD per error, {cheaper_low} is cheaper; above, {cheaper_high} is cheaper.")
            print(f"Our use case ({e} USD per error) is {side} the tipping point.\n")
            params["_moving"], params["_threshold"] = "error_cost", e_star
        d_star = tipping_call_cost(x, y, n, e, a)
        gap = y["calls"] - x["calls"]
        print("Other moving number, the price of the calls: the totals are equal when "
              f"calls_Y - calls_X = {usd(d_star)} per question (now: {usd(gap)}).")
        if d_star <= 0:
            print("Y saves nothing on errors and abstentions here, so it is cheaper only if its calls cost "
                  f"at least {usd(-d_star)} less than X per question.\n")
        else:
            print(f"Y stays cheaper as long as its calls cost less than {usd(d_star)} more than X per question.\n")

    print("## Uncertainty (Wilson 95 %, n = 20)")
    print("| Configuration | Wrong | Observed rate | 95 % interval |")
    print("|---|---:|---:|---|")
    for name in names:
        c = table[name]
        lo, hi = wilson(c["wrong"], n)
        print(f"| {name} | {c['wrong']} of {n} | {pct(c['wrong'] / n)} | {pct(lo)} to {pct(hi)} |")
    print()

    decision = table[params.get("decision_config") or x["name"]]
    other = y if decision["name"] == x["name"] else x
    lo, hi = wilson(decision["wrong"], n)
    print(f"## Decision re-read at the upper bound: {decision['name']}")
    print(f"Upper bound of its wrong-answer rate: {pct(hi)} (observed {decision['wrong']} of {n}).")
    errors_up = hi * e
    total_up = None if decision["calls"] is None else decision["calls"] + errors_up + decision["no_answer"] / n * a
    other_total = totals[other["name"]]["total"]
    print(f"Errors part at the upper bound: {pct(hi)} x {e} = {usd(errors_up)} per question "
          f"(observed: {usd(totals[decision['name']]['errors'])}).")
    print(f"Total per question at the upper bound: {usd(total_up)} ; {other['name']} as measured: {usd(other_total)} "
          "(kept at its observed rate; its own interval is in the table above).")
    if total_up is not None and other_total is not None:
        verdict = "holds" if total_up <= other_total else "does NOT hold"
        print(f"At the upper bound, the recommendation of {decision['name']} {verdict}.")


# --------------------------------------------------------------------------
# Self-test
# --------------------------------------------------------------------------
def selftest() -> None:
    for k, lo, hi in [(0, 0.0, 16.1), (1, 0.9, 23.6), (2, 2.8, 30.1), (3, 5.2, 36.0)]:
        got = wilson(k, 20)
        assert (round(100 * got[0], 1), round(100 * got[1], 1)) == (lo, hi), (k, got)
    # Lecture 3, slide 33: 640 questions, B costs 0.00115 USD more, avoids 13 errors, adds 15 abstentions, A = 2 USD.
    x = {"calls": 0.000245, "wrong": 13, "no_answer": 0}
    y = {"calls": 0.001395, "wrong": 0, "no_answer": 15}
    assert round(tipping_error_cost(x, y, 640, 2.0), 2) == 2.36
    print("selftest OK: Wilson table of the assignment and tipping point of Lecture 3 (E* = 2.36 USD)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--table", type=Path, default=ROOT / "td3" / "A-costs" / "configuration-table.csv")
    parser.add_argument("--params", type=Path, default=ROOT / "td3" / "C-analysis" / "analysis-params.json")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        selftest()
        return
    report(load_table(args.table), load_params(args.params))


if __name__ == "__main__":
    sys.exit(main())
