# TD 3 - Step 2 (Pair B): outcomes and decision

Session of 11/12/2026. Offline replay of recorded traces, no network call.

Rebuild from the repository root:

```bash
python td3/B-decision/step2_outcomes.py --day td3/traces-day-model.csv   # right / wrong / no answer per configuration
```

Outputs: `td3/B-decision/outcomes.csv` and `outcomes-detail.csv`. Call counts and API-equivalent costs come from Pair A's tables (`td3/A-costs/configuration-table.csv`, `td3/modified-case-table.csv`).

## 1. Scoring rules

- A single model is **right** when its value equals `reference-td1.csv`, **wrong** when it returns another value, **no answer** when it returns no value (`sql_invalid`, `not_executed`).
- A quorum 2 of 3 is right when 2 votes agree on the reference value, wrong when 2 votes agree on another value (wrong consensus), and **abstains** otherwise. A member without a value stays in n and does not vote. The reference is read only after the vote.
- The routing rule of TD 2 (`td2/C-routing/regle-routage.md`, column "First model called") is scored like the model it sends the question to: gpt-oss-20b for F1 and F3, gpt-oss-120b for F2, F2b and F4.
- The day model is `inclusionai/ling-3.0-flash-sante:free` (OpenRouter), scored from its 20 replayed lines in `td3/traces-day-model.csv`.

## 2. Outcomes (20 questions, last attempt per cell)

| Configuration | Right | Wrong | No answer | Non-right questions |
|---|---|---|---|---|
| 1. gpt-oss-20b alone | 19 of 20 | 1 of 20 | 0 of 20 | C02 wrong (0 instead of 590320) |
| 2. gpt-oss-120b alone | 20 of 20 | 0 of 20 | 0 of 20 | none |
| 3. day model alone | 18 of 20 | 2 of 20 | 0 of 20 | C18 wrong (25290 instead of 62480), C19 wrong (0 instead of 1990) |
| 4. TD2 quorum 2 of 3 (120b, north, qwen) | 19 of 20 | 0 of 20 | 1 of 20 | C17 abstention |
| 5. day quorum 2 of 3 (120b, 20b, day model) | 20 of 20 | 0 of 20 | 0 of 20 | none |
| 6. TD2 routing rule | 20 of 20 | 0 of 20 | 0 of 20 | none |

Adding the day model to the quorum removes the C17 abstention of the TD 2 quorum: the day model is right on C17 and agrees with gpt-oss-120b. Its two errors (C18, C19) are outvoted by gpt-oss-120b and gpt-oss-20b, which are both right there. The C02 error of gpt-oss-20b is outvoted by gpt-oss-120b and the day model.

## 3. Use case and cost assumptions

- **Use case: a revenue figure shown to a customer** (for example in a client report).
- **Cost of an error E = 200 USD**: a wrong figure seen by a customer (correction, apology, loss of trust). Source: example value of Lecture 3, slide "Deciding by use case".
- **Cost of an abstention A = 2 USD**: the figure is not shown automatically and a person computes it. Source: same slide of Lecture 3.
- Prices: day prices of 2026-12-02 (`td3/day-prices.csv`, file of the day). gpt-oss-120b 0.33 / 0.71 USD per M tokens, gpt-oss-20b 0.17 / 0.36, qwen3.8-27b 0.80 / 4.00. North, Dots and the day model have no documented paid route of the exact same model: N/A.
- Real spend is 0 USD for every configuration: all calls used Groq Free and OpenRouter `:free` routes (TD 1 traces), and the day lines are replays, not new consumption. It is kept in a separate column and never added to the API-equivalent cost.

## 4. Total cost per question

Total cost per question = call cost per question + (wrong / 20) x E + (no answer / 20) x A

| Configuration | Call cost per question (API-equivalent) | Coverage | Error + abstention cost | Total cost per question |
|---|---|---|---|---|
| 1. gpt-oss-20b alone | 0.00020954 USD | 20/20 | 1/20 x 200 = 10 USD | **10.0002 USD** |
| 2. gpt-oss-120b alone | 0.00039727 USD | 20/20 | 0 | **0.0004 USD** |
| 3. day model alone | N/A (no price) | 0/20 | 2/20 x 200 = 20 USD | **N/A, at least 20 USD** |
| 4. TD2 quorum 2 of 3 | N/A (north unpriced) | 38/58 | 1/20 x 2 = 0.10 USD | **N/A, at least 0.1013 USD** |
| 5. day quorum 2 of 3 | N/A (day model unpriced) | 40/60 | 0 | **N/A, at least 0.0006 USD** |
| 6. TD2 routing rule | 0.00032503 USD | 20/20 | 0 | **0.0003 USD** |

"At least" values use the known subtotal (priced calls only, `known_subtotal_usd_ex_tax` in `td3/A-costs/configuration-table.csv`). They are lower bounds, not the full cost. Call costs and coverages are those of Pair A (`td3/A-costs/configuration-table.csv`, columns `api_equivalent_per_question_usd_ex_tax` and `known_subtotal_usd_ex_tax`).

Hand check (one call): gpt-oss-120b on C01, 638 input and 101 output tokens, (638 x 0.33 + 101 x 0.71) / 1,000,000 = 0.00028225 USD.

## 5. Decision

**Recommended: configuration 5, quorum 2 of 3 (gpt-oss-120b, gpt-oss-20b, day model), with a deterministic check.**

- It is the only configuration with 20 of 20 right and no abstention **and** a second opinion on every figure. Configurations 2 and 6 also have 20 of 20 right, but each figure rests on a single model, and the assignment requires a quorum or a deterministic check for a figure shown to a customer.
- With E = 200 USD, the call cost is negligible next to the error cost: one wrong figure in 20 adds 10 USD per question, about 25,000 times the call cost of gpt-oss-120b. The decision is therefore driven by errors and abstentions, not by the price of the model.
- Zero errors on 20 questions does not prove a zero error rate (see Pair C, Wilson interval). The quorum is the protection against the errors this batch did not show: on this batch it already absorbs three single-model errors (C02 of 20b, C18 and C19 of the day model).
- Its exact call cost is N/A because the day model has no documented paid price. Known subtotal: 0.0006 USD per question for the 40 priced calls.

**Check:** before a figure is shown, the agreed SQL is re-executed in the read-only sandbox (`td1/sandbox_sqlite.py`, refuses any non-read query), the result must be an integer number of cents, and the two agreeing values must be equal to the cent. No agreement means abstention and a person computes the figure. Every week, a random sample of real questions is checked against a query written by a person, since no reference value exists in production.

This check is technical: it verifies that the SQL runs read-only and returns a well-formed amount. It does not validate the business meaning: two models sharing the same wrong filter would pass it, as in DEMO-SQL-C11 (slide 2). Only an independent reference detects such an error; the weekly human sample is an audit by sampling, not a validation of every figure before it is shown.

**Limit of the panel:** gpt-oss-120b and gpt-oss-20b are the same family and may share errors. The day model is the only other family in this panel; the independence of its errors is not demonstrated.

## 6. Modified case (gpt-oss-120b withdrawn, HTTP 404) - Pair B columns

Same use case, same E and A. Every call to gpt-oss-120b becomes a refused attempt (attempts and access_failures, zero tokens, zero cost). The quorum stays n = 3, k = 2. The routing rule applies its own fallback (`regle-routage.md`): F2 and F2b go to qwen3.8-27b, F4 goes to gpt-oss-20b; the refused call and the fallback call are both counted.

| Configuration | Right / wrong / no answer | Attempts (of which refused) | Call cost per question | Total cost per question | Change vs base |
|---|---|---|---|---|---|
| 1. gpt-oss-20b alone | 19 / 1 / 0 | 20 (0) | 0.00020954 USD | 10.0002 USD | none: does not use 120b |
| 2. gpt-oss-120b alone | 0 / 0 / 20 | 20 (20) | 0 USD (refused calls) | 2.0000 USD | every question becomes an abstention |
| 3. day model alone | 18 / 2 / 0 | 20 (0) | N/A | N/A, at least 20 USD | none: does not use 120b |
| 4. TD2 quorum 2 of 3 | 10 / 0 / 10 | 65 (27) | N/A | N/A, at least 1.0009 USD | north and qwen must both agree: 9 new abstentions (C02, C08 to C11, C15, C16, C18, C19, plus C17 already) |
| 5. day quorum 2 of 3 | 17 / 0 / 3 | 60 (20) | N/A | N/A, at least 0.3002 USD | 20b and day model must both agree: C02, C18, C19 become abstentions |
| 6. TD2 routing rule | 20 / 0 / 0 | 30 (10) | 0.00040669 USD | 0.0004 USD | 10 questions refused then sent to the fallback model, all right |

**Decision in the modified case:** keep configuration 5 with the same check. It stays without wrong figures (0 of 20) and the 3 abstentions are handled by a person. The withdrawal costs it 3/20 x 2 = **0.30 USD per question** in abstentions, while its known call cost drops from 0.0006068125 to 0.000209539 USD per question (the 120b calls are refused for free; see `td3/modified-case.md`, section 3). Routing (configuration 6) keeps 20 of 20 at 0.0004 USD per question, but each figure still rests on a single model, so it is not admissible alone for a customer figure. A better panel would replace the withdrawn member by qwen3.8-27b (4/4 on F2), which is a new configuration and is not measured here.

## 7. Limits

- 20 questions, not independent and not real traffic. Frequencies are "x of 20" on this batch only; no general error rate and no guaranteed quorum bound follows.
- Reference values exist only on this bench. In production, the weekly sample replaces them.
- The day model lines are replays (`nature = replay`): they keep the counters of the original run and are not live consumption.
- E = 200 USD and A = 2 USD are course example values, not measured costs.
