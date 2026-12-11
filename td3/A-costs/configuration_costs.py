"""Calcule les deux tableaux du TD 3 avec les prix distribués en séance."""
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
TD3 = HERE.parent
NA = "N/A"
# Columns of the TD 3 assignment (Step 1), in this order; the working fields of costs() are not written.
COLUMNS = ["configuration", "panel", "threshold", "nature", "questions_submitted", "attempts", "retries",
           "access_failures", "known_usage_attempts", "costed_attempts", "coverage", "input_tokens", "output_tokens",
           "api_equivalent_usd_ex_tax", "known_subtotal_usd_ex_tax", "api_equivalent_per_question_usd_ex_tax",
           "actual_spend_usd_ex_tax", "actual_spend_evidence", "correct", "incorrect", "abstentions",
           "price_date", "price_source", "rates_usd_per_million", "trace_file", "limitations"]


def spend_evidence(rows):
    """Proof of the real spend, per kind of call actually present on the line."""
    proofs = []
    groq = [r for r in rows if r["provider"] == "groq" and r.get("nature") != "withdrawal"]
    if groq:
        proofs.append(f"{len(groq)} Groq calls, cost_native empty: Groq Free plan with no payment method "
                      "(td1/guide-environnement-etudiant-en.md lines 42-43; td2/C-routing/regle-routage.md)")
    openrouter = [r for r in rows if r["provider"] == "openrouter" and r.get("nature") == "real"]
    if openrouter:
        proofs.append(f"{len(openrouter)} OpenRouter :free calls, cost_native = 0 in td1/traces-td1.csv "
                      "(provider.max_price = 0)")
    replay = [r for r in rows if r.get("nature") == "replay"]
    if replay:
        proofs.append(f"{len(replay)} replayed day-model lines, cost_native = 0 in td3/traces-day-model.csv: "
                      "counters of the run that produced them, not a consumption of the day")
    refused = [r for r in rows if r.get("nature") == "withdrawal"]
    if refused:
        proofs.append(f"{len(refused)} calls refused before any answer, HTTP 404 (td3/modified-case-en.md): cost 0")
    return "; ".join(proofs)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def costs(rows, prices):
    known_costs, spend = [], []
    counters = {field: [] for field in ("tokens_prompt", "tokens_completion")}
    for row in rows:
        for field, counts in counters.items():
            if row[field] != "":
                counts.append(int(row[field]))
        model = row["model_requested"]
        price = prices[row["provider"], model]
        if row["http_status"] in {"401", "404", "429"} and not row["tokens_completion"]:
            known_costs.append(Decimal(0))
        elif price["status"] != "not_documented" and all(row[field] != "" for field in counters):
            rates = (Decimal(price[key]) for key in ("input_usd_per_million", "output_usd_per_million"))
            known_costs.append(sum(int(row[f]) * p for f, p in zip(counters, rates)) / 10**6)
        if row["cost_native"] != "":
            spend.append(Decimal(row["cost_native"]))
        elif row["provider"] == "groq" and row["date_utc"].startswith("2026-10-21"):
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
        price_source="td3/day-prices.csv",
    )
    return result


def summarize(name, panels, cells, reference, prices, withdrawn=False, fallbacks=None):
    rows = []
    outcomes = Counter()
    members = 0
    for case, panel in panels.items():
        votes = Counter()
        members += len(panel)
        for model in panel:
            if withdrawn and model == LARGE:
                rows.append(dict(model_requested=LARGE, provider="groq", nature="withdrawal",
                                 http_status="404", tokens_prompt="", tokens_completion="", cost_native="0"))
                if fallbacks is None:
                    continue
                model = fallbacks[case]
                members += 1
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
                  attempts=len(rows), retries=len(rows) - members,
                  access_failures=sum(not r["http_status"] or int(r["http_status"]) >= 400 for r in rows),
                  known_usage_attempts=sum(r["tokens_prompt"] != "" and r["tokens_completion"] != "" for r in rows))
    result.update({k: outcomes[k] for k in ("correct", "abstentions", "incorrect")})
    result.update(costs(rows, prices))
    routes = sorted({(r["provider"], r["model_requested"]) for r in rows})
    tariffs = [prices[key] for key in routes]
    measured = result["known_usage_attempts"]
    priced = sum(bool(r["tokens_prompt"] and r["tokens_completion"]) and
                 prices[r["provider"], r["model_requested"]]["status"] != "not_documented" for r in rows)
    replay = sum(r["nature"] == "replay" for r in rows)
    result.update(panel=" | ".join(model for _, model in routes),
                  threshold={"quorum_2of3": "2/3", "quorum_day": "2/3", "quorum_3of5": "3/5"}.get(name, "1/1"),
                  nature="replay" if replay == len(rows) else "real + replay" if replay else "real",
                  costed_attempts=priced, coverage=f"{priced}/{measured}" if measured else NA,
                  input_tokens=result["tokens_prompt_known_subtotal"], output_tokens=result["tokens_completion_known_subtotal"],
                  # N/A, never 0, when no call of the line can be costed (refused calls cost 0 and count as costed)
                  known_subtotal_usd_ex_tax=result["api_known_subtotal_usd"],
                  actual_spend_usd_ex_tax=result["real_spend_usd_ex_tax"],
                  actual_spend_evidence=spend_evidence(rows),
                  price_date=" | ".join(p["price_date"] for p in tariffs),
                  rates_usd_per_million=" | ".join(p["input_usd_per_million"]+"/"+p["output_usd_per_million"] for p in tariffs),
                  trace_file=" | ".join(path for present,path in [(replay<len(rows),"td1/traces-td1.csv"),(replay>0,"td3/traces-day-model.csv")] if present),
                  limitations="20 questions; " + ("simulated withdrawal of gpt-oss-120b, HTTP 404 per "
                                                  "td3/modified-case-en.md; " if withdrawn and any(
                                                      r.get("nature") == "withdrawal" for r in rows) else "") +
                              ("unpriced model" if priced < measured else "dated prices"))
    result["price_source"] = " | ".join(p["price_source"] for p in tariffs)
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
    day_rows = read_csv(TD3 / "traces-day-model.csv")
    day_model, = {r["model_requested"] for r in day_rows}
    if len(day_rows) != len(reference) or {r["case_id"] for r in day_rows} != reference.keys():
        raise ValueError("Le replay doit couvrir une fois chacune des questions de référence.")
    for row in day_rows:
        if row["nature"] != "replay" or int(row["reference"]) != reference[row["case_id"]]:
            raise ValueError(f"Replay incohérent pour {row['case_id']}")
        cells[row["case_id"], day_model].append(row)
    prices = {(r["provider"], r["model_id"]): r for r in read_csv(TD3 / "day-prices.csv")}
    configs = {model: (model,) for model in (SMALL, LARGE, COHERE, QWEN, DOTS, day_model)}
    configs.update(quorum_2of3=(LARGE, COHERE, QWEN), quorum_day=(LARGE, SMALL, day_model), quorum_3of5=MODELS)
    routing = {q["id"]: (SMALL if q["type"] in {"period", "product list"} else LARGE,)
               for q in questions}
    fallbacks = {q["id"]: SMALL if "+" in q["type"] else QWEN for q in questions}
    for withdrawn, path in [(False, HERE / "configuration-table.csv"),
                            (True, TD3 / "modified-case-table.csv")]:
        table = [summarize(name, {q["id"]: panel for q in questions}, cells, reference, prices, withdrawn)
                 for name, panel in configs.items()]
        table.append(summarize("routing_dashboard", routing, cells, reference, prices, withdrawn, fallbacks))
        order = [SMALL, LARGE, day_model, "quorum_2of3", "quorum_day", "routing_dashboard", COHERE, QWEN, DOTS, "quorum_3of5"]
        table.sort(key=lambda row: order.index(row["configuration"]))
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=COLUMNS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(table)


if __name__ == "__main__":
    main()
