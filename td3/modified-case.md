# TD 3 - Step 5: the modified case of the day

**The fact that changes** (`td3/modified-case-en.md`): the provider withdrew `openai/gpt-oss-120b`. Every call to this model is refused before any answer: **HTTP 404**, no value, no token counter, cost 0. The prices of the day and the other models do not change. No network call: everything is recomputed from the stored traces.

**What we keep** (assignment, Step 5): the same use case, **a revenue figure shown to a customer**, the same cost of an error **E = 200 USD** and of an abstention **A = 2 USD** (`td3/B-decision/decision.md`, section 3, course example values of Lecture 3). Quorums keep their panel and their threshold (n = 3, k = 2): the withdrawn member stays in n and does not vote. The routing rule keeps its text and applies its own fallback (`td2/C-routing/regle-routage.md`, column "If the first model is unavailable").

Commands, from the root of the repository:

```powershell
python td3/A-costs/configuration_costs.py                                   # rebuilds td3/A-costs/configuration-table.csv and td3/modified-case-table.csv
python td3/C-analysis/analysis.py --table td3/modified-case-table.csv       # total cost per question, tipping points, interval
python td3/C-analysis/slide3_figures.py                                     # day quorum after the withdrawal, recomputed from the raw traces
```

## 1. The new table

The second table is [`td3/modified-case-table.csv`](modified-case-table.csv), with the same columns as the first one ([`td3/A-costs/configuration-table.csv`](A-costs/configuration-table.csv), kept as it was at the commit of 15:30). Both are produced by `td3/A-costs/configuration_costs.py` (Pair A). Line numbers below are those of the CSV files.

| Line | Configuration | Attempts (before → after) | Access failures | Known usage | Coverage after | Right / wrong / no answer after | API equivalent of the batch after (USD) |
|---|---|---:|---:|---:|---:|---:|---:|
| 2 | gpt-oss-20b alone | 20 → 20 | 0 → 0 | 20 → 20 | 20/20 | 19 / 1 / 0 | 0.00419078 |
| 3 | gpt-oss-120b alone | 20 → 20 | 0 → **20** (HTTP 404) | 20 → 0 | N/A (no call with usage) | **0 / 0 / 20** | 0 |
| 4 | day model alone (Ling, replay) | 20 → 20 | 0 → 0 | 20 → 20 | 0/20 | 18 / 2 / 0 | N/A |
| 5 | TD 2 quorum 2 of 3 (120b, Cohere, Qwen) | 65 → 65 | 7 → **27** | 58 → 38 | 18/38 | **10 / 0 / 10** | N/A (known 0.0185696) |
| 6 | day quorum 2 of 3 (120b, 20b, Ling) | 60 → 60 | 0 → **20** | 60 → 40 | 20/40 | **17 / 0 / 3** | N/A (known 0.00419078) |
| 7 | routing rule | 20 → **30** | 0 → **10** | 20 → 20 | 20/20 | 20 / 0 / 0 | **0.00813384** |
| 8 to 10 | Cohere, Qwen, Dots alone | unchanged | unchanged | unchanged | unchanged | 14/5/1, 15/3/2, 14/5/1 | N/A, 0.0185696, N/A |
| 11 | 3-of-5 quorum | 105 → 105 | 7 → 27 | 98 → 78 | 38/78 | 13 / 0 / 7 | N/A (known 0.02276038) |

On each line, right + wrong + no answer = 20; the refused calls are in `attempts` and `access_failures`, not in `known_usage_attempts`. We recomputed the outcomes of the two quorums independently (`td3/A-costs/review-A.md`, point 5) and the day quorum again from the raw traces (`slide3_figures.py`): 17 / 0 / 3.

## 2. The new decision

Total cost per question = cost of the calls per question + (wrong / 20) x E + (no answer / 20) x A, with E = 200 USD and A = 2 USD (printed by `python td3/C-analysis/analysis.py --table td3/modified-case-table.csv`).

| Configuration (after the withdrawal) | Calls per question (USD) | Wrong | No answer | Errors + abstentions part (USD) | Total per question (USD) |
|---|---:|---:|---:|---:|---:|
| routing rule | 0.000406692 | 0 of 20 | 0 of 20 | 0 | **0.000406692** |
| day quorum 2 of 3 | N/A (known 0.000209539) | 0 of 20 | 3 of 20 | 3/20 x 2 = 0.30 | **N/A, at least 0.300209539** |
| 3-of-5 quorum | N/A (known 0.001138019) | 0 of 20 | 7 of 20 | 7/20 x 2 = 0.70 | N/A, at least 0.701138019 |
| TD 2 quorum 2 of 3 | N/A (known 0.00092848) | 0 of 20 | 10 of 20 | 10/20 x 2 = 1.00 | N/A, at least 1.00092848 |
| gpt-oss-120b alone | 0 (20 refused calls) | 0 of 20 | 20 of 20 | 20/20 x 2 = 2.00 | 2.000000 |
| gpt-oss-20b alone | 0.000209539 | 1 of 20 | 0 of 20 | 1/20 x 200 = 10.00 | 10.000209539 |
| day model alone | N/A | 2 of 20 | 0 of 20 | 2/20 x 200 = 20.00 | N/A, at least 20.00 |

For a configuration whose cost of calls is N/A, the errors and abstentions part is written and the total is N/A ("at least" uses the known subtotal, a lower bound).

**Recommendation: we keep the day quorum 2 of 3 (gpt-oss-120b, gpt-oss-20b, day model), with the same deterministic check.**

- **Check** (unchanged, `td3/B-decision/decision.md`, section 5): the agreed SQL is re-executed in the read-only sandbox (`td1/sandbox_sqlite.py`), the result must be an integer number of cents, and the two agreeing values must be equal to the cent; without agreement the system abstains and a person computes the figure; a random weekly sample is checked by a person.
- **Why not the routing rule, the cheapest line (0.000406692 USD, 20 of 20)?** Each figure still rests on one model, and a figure shown to a customer needs a quorum or a deterministic check, for the fallback model too. The routing rule's fallbacks (Qwen for F2 and F2b, gpt-oss-20b for F4) are single models with no second opinion.
- **The figures:** the day quorum still gives **0 wrong figures out of 20**; with 120b refused, gpt-oss-20b and the day model must agree, which fails on C02 (gpt-oss-20b wrong) and on C18 and C19 (day model wrong): **3 abstentions**, each handled by a person. The tipping point on the error rate moves from one error every ~710,000 questions to **p\* = 0.15 %, one error every 667 questions** (lower bound; `td3/C-analysis/analysis.md`, section 3): the routing rule would have to be wrong less than once every 667 questions to be cheaper, and with 0 of 20 observed its upper bound is still 16.1 %, about 107 times p\*. Twenty questions cannot show that, so the recommendation holds.
- **What would do better** (not measured here): replace the withdrawn member by `qwen/qwen3.8-27b` (4/4 on F2 in TD 1). This is a new panel and would need its own measurement.

## 3. The difference explained

**Line by line** (the six required lines):

| Line | What changes | Why |
|---|---|---|
| 2, gpt-oss-20b alone | **nothing** | it never calls gpt-oss-120b: same 20 calls, same tokens, same prices, same 19 / 1 / 0 |
| 3, gpt-oss-120b alone | 20 access failures, 0 calls with usage, coverage N/A, cost 0, **0 / 0 / 20**; total per question 0.000397 → **2.00 USD** | every call is refused before any answer (HTTP 404): no value, no token counter, cost 0; each question becomes an abstention |
| 4, day model alone | **nothing** | it never calls gpt-oss-120b; its replayed lines keep their counters |
| 5, TD 2 quorum | failures 7 → 27, known usage 58 → 38, coverage 38/58 → 18/38, **19 / 0 / 1 → 10 / 0 / 10** | the 20 refused calls of 120b stay in n and do not vote; Cohere and Qwen must agree, which fails on C02, C08 to C11, C15, C16, C18, C19 (9 new abstentions, plus C17 already) |
| 6, day quorum | failures 0 → 20, known usage 60 → 40, coverage 40/60 → 20/40, **20 / 0 / 0 → 17 / 0 / 3** | gpt-oss-20b and the day model must agree; they disagree on C02, C18 and C19 |
| 7, routing rule | attempts 20 → 30, 10 access failures, cost per question 0.0003250325 → **0.000406692** (+0.0000816595), still 20 / 0 / 0 | the 10 questions routed to 120b (F2, F2b, F4) are refused, then sent to the fallback of the rule: Qwen for C02, C08 to C11 and gpt-oss-20b for C15 to C19; the refused call and the fallback call are both counted, and the 10 fallback calls are right |

The lines 8 to 10 (Cohere, Qwen, Dots alone) do not call gpt-oss-120b and do not change. The 3-of-5 quorum loses the 20 calls of 120b: 19 / 0 / 1 → 13 / 0 / 7.

**Does the recommendation change?** No: the day quorum stays the recommended configuration, with the same check. What changes is its cost: abstentions instead of nothing.

**What the withdrawal costs per question for our use case** (total of the new recommendation less total of the first recommendation, same configuration):

```
errors part         0/20 x 200 - 0/20 x 200            =  0
abstentions part    3/20 x 2   - 0/20 x 2              = +0.30 USD
calls               the 20 calls of 120b now cost 0;   = -0.0003972735 USD   (0.00794547 / 20)
                    the 20b and day-model calls are the same calls as before
cost of the withdrawal                                 = +0.2996027265 USD per question
```

Both totals are N/A (the day model has no price), but **the difference is exact**: the calls of the day model are identical before and after, so their unknown cost cancels out. The withdrawal costs about **0.30 USD per question**, almost entirely in abstentions handled by a person. This figure holds for this batch of twenty questions only (limits in `td3/C-analysis/analysis.md`, section 4).
