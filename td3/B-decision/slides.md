# TD 3 - Three slides (DIA5-G1)

Figures from `td3/A-costs/configuration-table.csv`, `td3/B-decision/outcomes.csv` and Pair C's `td3/C-analysis/analysis.md`. Every figure of slide 3 is traced in `td3/C-analysis/slide3-sources.md`.

---

## Slide 1 - Models compared, failure causes, price dates

| Model | Right of 20 | Failure cause | Day price (USD / M tokens, in / out) | Price date |
|---|---|---|---|---|
| gpt-oss-120b | 20 | none | 0.33 / 0.71 (updated) | 2026-12-02 |
| gpt-oss-20b | 19 | C02 returns 0 (age filter keeps no row) | 0.17 / 0.36 (updated) | 2026-12-02 |
| qwen3.8-27b | 15 | 3 wrong values, 2 access failures (HTTP 429) | 0.80 / 4.00 (unchanged) | 2026-12-02 |
| north-mini-code | 14 | 5 wrong values, 1 invalid SQL | N/A (no paid route) | 2026-10-14 |
| dots-3-note-preview | 14 | 5 wrong values, 1 invalid SQL | N/A (no paid route) | 2026-10-14 |
| ling-3.0-flash-sante (day model) | 18 | C18 and C19 wrong (combined filters) | N/A (no endpoint) | 2026-12-02 |

All 18 wrong or invalid cells are on questions with an age filter (F2, F2b, F4): `td1/traces-td1.csv`, `td3/traces-day-model.csv`, `td1/questions-td1.json`. Qwen's 2 HTTP 429 are refused accesses, not model errors.

Real spend 0 USD on every route (free plans, replayed lines). API-equivalent cost in a separate column.

---

## Slide 2 - Quorum decisions with and without the day model

| | TD2 quorum (120b, north, qwen) | Day quorum (120b, 20b, ling) |
|---|---|---|
| Right | 19 of 20 | 20 of 20 |
| Wrong consensus | 0 of 20 | 0 of 20 |
| Abstentions | 1 of 20 (C17) | 0 of 20 |

- C17: only 120b is right in the TD2 panel, so no majority. The day model is right on C17 and gives the second vote.
- The day model's errors (C18, C19) are outvoted by 120b and 20b.
- Wrong consensus seen in TD 2 (C11 demo, two models agreeing on a wrong age value): a quorum is not a proof. Abstention is not a detected error, it is a question sent to a person.
- Our batch has no wrong consensus in either quorum. On DEMO-SQL-C11 (historical replay), 20B and Cohere both returned 0 instead of 446,690 cents, so a 2-of-3 vote with both keeps 0: only the independent reference (Python on the source CSVs) detects it, not the vote.

---

## Slide 3 - Recommendation for a figure shown to a customer

- **Configuration:** quorum 2 of 3 (gpt-oss-120b, gpt-oss-20b, day model), 20 of 20 right, 0 wrong, 0 abstentions.
- **Error cost:** 200 USD per wrong figure, 2 USD per abstention (Lecture 3 example values).
- **Check:** read-only re-execution of the agreed SQL, integer cents, agreement to the cent, otherwise abstain; weekly random sample checked by a person.
- **Cost per question, two columns:** API-equivalent N/A (day model unpriced), known subtotal 0.0006 USD; real spend 0 USD.
- **Tipping points** (`td3/C-analysis/analysis.md`, section 1): gpt-oss-20b alone against the routing rule, E\* = 0.0023 USD per error, so at 200 USD the routing rule is cheaper. Routing rule against the quorum: the quorum pays off if it avoids one more error every ~710,000 questions (lower bound, the quorum's cost is N/A).
- **95% interval** (`td3/C-analysis/analysis.md`, section 2): quorum 0 wrong of 20, Wilson interval 0 % to 16.1 %. At the upper bound, errors cost 32.23 USD per question; 20 questions cannot prove a rate below 1 in 710,000, so the check stays.
- **Limits:** 20 non-independent questions, reference only on this bench, replayed lines, no general error rate.
- **If gpt-oss-120b is withdrawn:** 17 of 20 right, 3 abstentions, +0.30 USD per question.
