"""Reconstitue les configurations du TD 3 sur les traces et le barème du kit."""
import csv
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TD1 = ROOT / "td1"
LARGE = "openai/gpt-oss-120b"
SMALL = "openai/gpt-oss-20b"
QWEN = "qwen/qwen3.8-27b"
COHERE = "cohere/north-mini-code:free"
DOTS = "dots-studio/dots-3-note-preview:free"
MODELS = (LARGE, SMALL, COHERE, QWEN, DOTS)
# Groq Developer, USD HT par million, méthode du kit consultée le 05/10/2026.
PRICES = {LARGE: ("0.15", "0.60"), SMALL: ("0.075", "0.30"), QWEN: ("0.80", "4.00")}
NA = "N/A"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def costs(rows):
    known_costs, spend = [], []
    counters = {field: [] for field in ("tokens_prompt", "tokens_completion")}
    for row in rows:
        for field, counts in counters.items():
            if row[field] != "":
                counts.append(int(row[field]))
        model = row["model_requested"]
        if model in PRICES and all(row[field] != "" for field in counters):
            rates = map(Decimal, PRICES[model])
            known_costs.append(sum(int(row[f]) * p for f, p in zip(counters, rates)) / 10**6)
        if row["cost_native"] != "":
            spend.append(Decimal(row["cost_native"]))
        elif row["provider"] == "groq" and model in PRICES and row["date_utc"].startswith("2026-10-21"):
            # Plan Groq Free documenté pour cette campagne dans la règle du TD 2.
            spend.append(Decimal(0))
    result = {}
    for field, counts in counters.items():
        result[field] = sum(counts) if len(counts) == len(rows) else NA
        result[field + "_known_subtotal"] = sum(counts)
    subtotal = sum(known_costs, Decimal(0))
    result.update(
        api_equivalent_usd_ex_tax=subtotal if len(known_costs) == len(rows) else NA,
        api_known_calls=len(known_costs), api_known_subtotal_usd=subtotal if known_costs else NA,
        real_spend_usd_ex_tax=sum(spend) if len(spend) == len(rows) else NA,
        real_spend_known_calls=len(spend),
        price_source="td1/methode-cout-en.md (Groq 2026-10-05, OpenRouter 2026-10-14)",
    )
    return result


def summarize(name, panels, cells, reference):
    rows = []
    outcomes = Counter()
    members = 0
    for case, panel in panels.items():
        votes = Counter()
        members += len(panel)
        for model in panel:
            attempts = cells[case, model]
            if not attempts:
                raise ValueError(f"Trace manquante pour {case}, {model}")
            rows.extend(attempts)
            last = max(enumerate(attempts), key=lambda x: (x[1]["date_utc"], x[0]))[1]
            if last["verdict"] in {"correct", "incorrect"}:
                votes[int(last["value"])] += 1
        winner = next((v for v, count in votes.items() if count > len(panel) // 2), None)
        if winner is None:
            outcomes["abstentions"] += 1
        else:
            outcomes["correct" if winner == reference[case] else "incorrect"] += 1
    result = dict(configuration=name, questions_submitted=len(panels), calls=len(rows),
                  retries=len(rows) - members)
    result.update({k: outcomes[k] for k in ("correct", "abstentions", "incorrect")})
    result.update(costs(rows))
    total = result["api_equivalent_usd_ex_tax"]
    result["api_equivalent_per_question_usd_ex_tax"] = total / len(panels) if total != NA else NA
    return result


def main():
    questions = json.loads((TD1 / "questions-td1.json").read_text(encoding="utf-8"))["questions"]
    reference = {r["case_id"]: int(r["revenue_cents"]) for r in read_csv(TD1 / "reference-td1.csv")}
    cells = defaultdict(list)
    for row in read_csv(TD1 / "traces-td1.csv"):
        if row["nature"] == "real":
            cells[row["case_id"], row["model_requested"]].append(row)
    configs = {model: (model,) for model in MODELS}
    configs.update(quorum_2of3=(LARGE, COHERE, QWEN), quorum_3of5=MODELS)
    table = [summarize(name, {q["id"]: panel for q in questions}, cells, reference)
             for name, panel in configs.items()]
    routing = {q["id"]: (SMALL if q["type"] in {"period", "product list"} else LARGE,)
               for q in questions}
    table.append(summarize("routing_dashboard", routing, cells, reference))
    with (HERE / "configuration-table.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=table[0])
        writer.writeheader()
        writer.writerows(table)


if __name__ == "__main__":
    main()
