# Slide 3 evidence, Pair B figures (to merge into td3/slide3-sources.md)

| Figure on slide 3 | Value and unit | Evidence | Inputs |
|---|---|---|---|
| Right answers, day quorum | 20 of 20 | `td3/B-decision/outcomes.csv`, row "5. day quorum"; command `python td3/B-decision/step2_outcomes.py --day td3/traces-day-model.csv` | `td1/traces-td1.csv` (120b, 20b lines C01-C20), `td3/traces-day-model.csv` C01-C20, `td1/reference-td1.csv` |
| Wrong answers, day quorum | 0 of 20 | same file and command | same inputs |
| Abstentions, day quorum | 0 of 20 | same file and command | same inputs |
| Error cost | 200 USD per wrong figure | `td3/decision.md` section 3 (Lecture 3, slide "Deciding by use case") | assumption |
| Abstention cost | 2 USD per abstention | `td3/decision.md` section 3 | assumption |
| API-equivalent cost per question | N/A (known subtotal 0.0006 USD) | `td3/A-costs/configuration-table.csv`, row `quorum_day`, columns `api_equivalent_usd_ex_tax` (N/A) and `known_subtotal_usd_ex_tax` (0.01213625 / 20); command `python td3/A-costs/configuration_costs.py` | 120b and 20b token lines in `td1/traces-td1.csv`, price lines 120b and 20b in `td3/day-prices.csv` |
| Real spend per question | 0 USD | `td3/decision.md` section 3 | free routes (Groq Free, OpenRouter `:free`), replayed day lines |
| Modified case, day quorum | 17 of 20 right, 3 abstentions, +0.30 USD per question | `td3/modified-case-table.csv`, row `quorum_day` (Pair A) | same inputs, 120b calls replaced by refused attempts |
