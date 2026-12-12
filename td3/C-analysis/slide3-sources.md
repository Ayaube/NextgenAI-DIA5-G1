# Slide 3 - each figure and its evidence

Pair C: Aurélien ROCHE, Jérémie LEROY-DUBIEF.

Slide 3 of `td3/TD3 – Trustworthy Generative AI _ Presentation template.pptx` (English) and of `td3/TD3 – IA générative de confiance _ Présentation (FR).pptx` (same figures). One line per figure. All commands run from the root of the repository, with no network call.

**One command prints every figure of the slide, recomputed independently from the raw traces, references and prices** (it does not read the tables of Pairs A and B):

```powershell
python td3/C-analysis/slide3_figures.py
```

Other commands used below: `python td3/A-costs/configuration_costs.py` (rebuilds the configuration table), `python td3/B-decision/step2_outcomes.py --day td3/traces-day-model.csv` (outcomes), `python td3/C-analysis/analysis.py` (tipping points and interval).

Common inputs: traces `td1/traces-td1.csv` (TD 1, real) and `td3/traces-day-model.csv` (day model, replay); references `td1/reference-td1.csv`; question types `td1/questions-td1.json`; prices `td3/day-prices.csv` (line 2: gpt-oss-120b 0.33 / 0.71 USD per M, line 3: gpt-oss-20b 0.17 / 0.36, both Groq Developer, 2026-12-02, https://console.groq.com/docs/models; lines 5 to 7: Cohere, Dots and the day model, N/A).

## Subtitle

| Figure on the slide | Value, unit | Evidence | Inputs |
|---|---|---|---|
| Error cost | $200 per wrong figure | `td3/B-decision/decision.md`, line 36 (section 3) | assumption: course example value of Lecture 3, not a measured cost |
| Abstention cost | $2 per abstention | `td3/B-decision/decision.md`, line 37 (section 3) | assumption: course example value of Lecture 3 |

## Table

| Figure on the slide | Value, unit | Evidence | Inputs |
|---|---|---|---|
| Day quorum, right answers | 20/20 (0 wrong, 0 abstentions) | `td3/B-decision/outcomes.csv`, line 6; `td3/A-costs/configuration-table.csv`, line 6 (`quorum_day`); printed by `slide3_figures.py` | last attempt of gpt-oss-120b and gpt-oss-20b on C01 to C20 in `td1/traces-td1.csv`, day model C01 to C20 in `td3/traces-day-model.csv`, vote k = 2 of n = 3 |
| Day quorum, API equivalent | N/A; known $0.00060681 per question | `td3/A-costs/configuration-table.csv`, line 6: `api_equivalent_usd_ex_tax` = N/A, `known_subtotal_usd_ex_tax` = 0.01213625, coverage 40/60; 0.01213625 / 20 = 0.0006068125 | the 40 priced calls: gpt-oss-120b (C01 to C20) at `day-prices.csv` line 2 and gpt-oss-20b (C01 to C20) at line 3; the 20 day-model calls have no price (`day-prices.csv` line 7) |
| Day quorum, total cost | N/A (≥ $0.00061) per question | `td3/C-analysis/analysis.md`, section 0 table; printed by `slide3_figures.py` ("total N/A, at least 0.0006068125") | known calls 0.0006068125 + 0/20 x 200 + 0/20 x 2 |
| GPT-OSS 20B, right answers | 19/20 (1 wrong: C02) | `td3/A-costs/configuration-table.csv`, line 2; `td3/B-decision/outcomes-detail.csv`, gpt-oss-20b, C02 | `td1/traces-td1.csv`, gpt-oss-20b, C02: value 0, reference 590320 |
| GPT-OSS 20B, API equivalent | $0.000209539 per question | `td3/A-costs/configuration-table.csv`, line 2, `api_equivalent_per_question_usd_ex_tax` | 20 calls of gpt-oss-20b in `td1/traces-td1.csv`, 12,814 input and 5,590 output tokens, `day-prices.csv` line 3: (12814 x 0.17 + 5590 x 0.36) / 1,000,000 / 20 |
| GPT-OSS 20B, total cost | $10.000209539 per question | printed by `slide3_figures.py` and `analysis.py` | 0.000209539 + 1/20 x 200 + 0/20 x 2 |
| GPT-OSS 120B, right answers | 20/20 | `td3/A-costs/configuration-table.csv`, line 3 | last attempt of gpt-oss-120b on C01 to C20 in `td1/traces-td1.csv` |
| **GPT-OSS 120B, API equivalent (cost traced back to the tokens)** | **$0.0003972735 per question** | `td3/A-costs/configuration-table.csv`, line 3; printed by `slide3_figures.py` ("GPT-OSS 120B cost from the tokens") | **the 20 lines of gpt-oss-120b in `td1/traces-td1.csv` (C01 to C20): 12,814 input and 5,235 output tokens (reasoning tokens already inside the output); price line 2 of `td3/day-prices.csv`, 0.33 / 0.71 USD per M, dated 2026-12-02: (12814 x 0.33 + 5235 x 0.71) / 1,000,000 = 0.00794547 USD, / 20 = 0.0003972735.** One call by hand (C01: 638 input, 101 output tokens = 0.00028225 USD) is in `td3/README.md` |
| GPT-OSS 120B, total cost | $0.0003972735 per question | printed by `slide3_figures.py` | 0.0003972735 + 0/20 x 200 + 0/20 x 2 |
| Routing, right answers | 20/20 | `td3/A-costs/configuration-table.csv`, line 7 (`routing_dashboard`) | rule `td2/C-routing/regle-routage.md`: gpt-oss-20b for period and product-list questions (C01, C03 to C07, C12 to C14, C20), gpt-oss-120b for the others |
| Routing, API equivalent | $0.0003250325 per question | `td3/A-costs/configuration-table.csv`, line 7 | 10 calls of gpt-oss-20b and 10 of gpt-oss-120b in `td1/traces-td1.csv` (12,814 input, 5,247 output tokens), `day-prices.csv` lines 2 and 3: 0.00650065 / 20 |
| Routing, total cost | $0.0003250325 per question | printed by `slide3_figures.py` | 0.0003250325 + 0/20 x 200 + 0/20 x 2 |
| Real spend, four lines | $0 per question | `cost_native` = 0 on the 40 OpenRouter lines of `td1/traces-td1.csv` and on the 20 lines of `td3/traces-day-model.csv`; the 65 Groq lines have an empty `cost_native`, and every Groq call used the Groq Free plan with no payment method (`td1/guide-environnement-etudiant-en.md`, lines 42 to 43; `td2/C-routing/regle-routage.md`, lines 41 to 43, "Groq Free, 0") | kept in a separate column, never added to the API equivalent |

## Boxes

| Figure on the slide | Value, unit | Evidence | Inputs |
|---|---|---|---|
| Outvoted single-model errors | 3 (C02, C18, C19) | printed by `slide3_figures.py` ("Single-model errors outvoted"); `td3/B-decision/outcomes-detail.csv`, rows of the day model and of gpt-oss-20b for C02, C18, C19 | C02: gpt-oss-20b returns 0, reference 590320; C18: day model 25290, reference 62480; C19: day model 0, reference 1990 |
| Tipping point E\* (20B vs routing) | $0.0023 per error (0.00230987) | `td3/C-analysis/analysis.md`, line 47 (section 1.1); `python td3/C-analysis/analysis.py`; `slide3_figures.py` | 20 x (0.0003250325 - 0.000209539), table lines 2 and 7 |
| Tipping point p\* (routing vs quorum) | 1 more error per ~710,000 questions (lower bound) | `td3/C-analysis/analysis.md`, line 59 (section 1.2); `python td3/C-analysis/analysis.py`; `slide3_figures.py` (709,774) | (0.0006068125 - 0.0003250325) / 200 = 1.409e-6; the quorum uses its known subtotal, so p\* is a lower bound |
| Day quorum, wrong answers | 0 wrong / 20 | `td3/B-decision/outcomes.csv`, line 6 | same inputs as "Day quorum, right answers" |
| 95 % Wilson interval | 0–16.1% | `td3/C-analysis/analysis.md`, section 2 (line 78 for the formula); `python td3/C-analysis/analysis.py --selftest` checks it against the table of the assignment | 0 of 20, n = 20, z = 1.96: upper bound 0.19208 / 1.19208 = 0.1611 |
| Errors at the upper bound | $32.23 per question | `td3/C-analysis/analysis.md`, line 84; `slide3_figures.py` | 0.1611 x 200 |
| "20 questions cannot prove a rate below 1 in 710,000" | 16.1 % against 1 / 709,774 | `td3/C-analysis/analysis.md`, sections 1.2 and 2 | upper bound 16.1 % is far above p\* |
| Limits | 20 dependent test questions, no real traffic, replayed traces, no guaranteed accuracy | `td3/C-analysis/analysis.md`, lines 112 to 115 (section 4, limits 1, 3 and 4) | - |
| Withdrawal of 120B, day quorum | 17/20, 3 abstentions | `td3/modified-case-table.csv`, line 6 (`quorum_day`); `slide3_figures.py` (abstentions C02, C18, C19) | gpt-oss-120b refused (HTTP 404, `td3/modified-case-en.md`); gpt-oss-20b and the day model must agree |
| Withdrawal of 120B, cost | +$0.30 per question in abstention cost | `td3/modified-case.md`, section 3; `slide3_figures.py` | 3/20 x 2 |

## Check of three links (Step 6)

Three links followed on 12/12/2026, from the root of the repository:

| Figure on slide 3 | Value shown | Link followed | Value found | Result |
|---|---|---|---|---|
| GPT-OSS 120B, API equivalent | $0.0003972735 | `td3/A-costs/configuration-table.csv`, line 3, column `api_equivalent_per_question_usd_ex_tax` | 0.0003972735 | found |
| Tipping point E\* | $0.0023 per error | `td3/C-analysis/analysis.md`, line 47 | "E* = 20 x (0.0003250325 - 0.000209539) = 0.0023 USD per error" | found |
| Day quorum, right answers | 20/20 | `td3/B-decision/outcomes.csv`, line 6 | "5. day quorum 2 of 3 (120b, 20b, day model)", right 20, wrong 0, no answer 0 | found |

**Checked by (member of Pair A or Pair B):** *to sign: name, pair, date.* The assignment requires that a member of another pair than Pair C follows these links before the commit.
