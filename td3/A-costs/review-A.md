# Review of Pair A (configuration table), by Pair C

Reviewers: Pair C (Aurélien ROCHE, Jérémie LEROY-DUBIEF). Date: 11/12/2026. Reviewed version: branch `Td-2-Auré-Maxence-Partie-A`, commit `21a7a50` ("Maj 2 Partie A").

## What we recomputed

1. **One cost line, by hand, from the trace.** `openai/gpt-oss-120b` on C01, `td1/traces-td1.csv` (Groq, 2026-10-21 13:45:15 UTC): 638 input tokens, 101 output tokens (19 reasoning tokens already inside the 101). Price of the day, `td3/day-prices.csv`, Groq Developer, 2026-12-02: 0.33 / 0.71 USD per million.
   `(638 x 0.33 + 101 x 0.71) / 1,000,000 = (210.54 + 71.71) / 1,000,000 = 0.00028225 USD`, the same value as the hand calculation in `td3/README.md`. ✅
2. **The whole table, with an independent script** (ours, not `configuration_costs.py`), from `td1/traces-td1.csv`, `td3/traces-day-model.csv`, `td1/reference-td1.csv` and `td3/day-prices.csv`. Our script takes the last attempt per model and question for the outcomes, counts a call as refused when it has no token counter, and votes with a strict majority.

| Line | Right / wrong / no answer | Attempts / refused / known usage / costed | Input / output tokens | Known subtotal (USD) | Per question (USD) | Match |
|---|---|---|---|---|---|---|
| gpt-oss-20b alone | 19 / 1 / 0 | 20 / 0 / 20 / 20 | 12,814 / 5,590 | 0.00419078 | 0.000209539 | ✅ |
| gpt-oss-120b alone | 20 / 0 / 0 | 20 / 0 / 20 / 20 | 12,814 / 5,235 | 0.00794547 | 0.0003972735 | ✅ |
| day model (Ling) alone | 18 / 2 / 0 | 20 / 0 / 20 / 0 | 12,958 / 2,527 | - | N/A | ✅ |
| 2-of-3 quorum of TD 2 | 19 / 0 / 1 | 65 / 7 (HTTP 429, Qwen) / 58 / 38 | 35,340 / 10,412 | 0.02651507 | N/A | ✅ |
| 2-of-3 quorum of the day | 20 / 0 / 0 | 60 / 0 / 60 / 40 | 38,586 / 13,352 | 0.01213625 | N/A | ✅ |
| routing rule | 20 / 0 / 0 | 20 / 0 / 20 / 20 | 12,814 / 5,247 | 0.00650065 | 0.0003250325 | ✅ |
| 3-of-5 quorum | 19 / 0 / 1 | 105 / 7 / 98 / 58 | 60,012 / 19,625 | 0.03070585 | N/A | ✅ |

3. **The routing line follows the written rule.** In the code, period and product-list questions go to gpt-oss-20b and the others to gpt-oss-120b. This matches `td2/C-routing/regle-routage.md` (F1 and F3 → 20B; F2, F2b and F4 → 120B). In the modified case, the fallbacks of the code (F2 and F2b → Qwen, F4 → 20B) also match the "If unavailable" column of the rule. ✅
4. **Rebuilt from a clean checkout** of `21a7a50` (git worktree): `python td3/A-costs/configuration_costs.py` regenerates `td3/A-costs/configuration-table.csv` and `td3/modified-case-table.csv` **identical byte for byte** to the committed files. ✅
5. **Modified table (withdrawal of 120B), outcomes of the two quorums recomputed:** TD 2 quorum without 120B = 10 / 0 / 10; quorum of the day without 120B = 17 / 0 / 3. Both match `td3/modified-case-table.csv`. ✅

## What we found

| # | Finding | Severity | Fix asked |
|---|---|---|---|
| 1 | `actual_spend_evidence` holds the same text on every line: "Groq Free 2026-10-21: td2/C-routing/regle-routage.md". That text is wrong for the OpenRouter lines (Cohere, Dots) and for the day model, whose lines are a **replay** and not a consumption of the day. An inaccurate statement sets the element to zero. | **to fix** | Per line: Groq Free plan for Groq models; OpenRouter `:free` route with `provider.max_price = 0` for Cohere and Dots; for Ling, `nature = replay`, `cost_native = 0` read in `td3/traces-day-model.csv`, counters of the run that produced it. |
| 2 | The old columns are still next to the new ones and contradict them: on the quorum lines, `tokens_prompt = N/A` but `input_tokens = 35340`, and `api_known_subtotal_usd = N/A` but `known_subtotal_usd_ex_tax = 0` on the Ling, Cohere and Dots lines. | to fix | Keep only the columns of the assignment (`attempts`, `access_failures`, `known_usage_attempts`, `costed_attempts`, `input_tokens`, `output_tokens`, `known_subtotal_usd_ex_tax`…), or align the old ones. |
| 3 | `known_subtotal_usd_ex_tax = 0` on lines with **0 costed calls** (Ling, Cohere, Dots). The assignment says "Never write 0 in place of N/A: zero is a measurement". | to fix | Write `N/A` (coverage 0/20 already says why). |
| 4 | Modified table, `gpt-oss-120b` line: cost 0 and coverage N/A. This is correct (refused calls cost 0), but the proof is the HTTP status. | to check | Write `HTTP 404, modified case of the day (td3/modified-case-en.md)` in `limitations` or in the evidence column. |
| 5 | `td3/README.md` says pack `2026-12-11-students-7`, while the assignment we received says `2026-12-10-students-6`. | to check | Write the pack version shown on the files of the day. |

## What was fixed

Fixes made in `td3/A-costs/configuration_costs.py`, then both tables regenerated with `python td3/A-costs/configuration_costs.py`. We checked the regenerated files against the previous ones: **no figure changed** (attempts, failures, tokens, costs, coverages and outcomes are identical); only the columns below changed.

| # | Fixed | What changed |
|---|---|---|
| 1 | ✅ | `actual_spend_evidence` is now built per line from the calls it contains: Groq calls (empty `cost_native`, Groq Free plan with no payment method, `td1/guide-environnement-etudiant-en.md` lines 42-43), OpenRouter `:free` calls (`cost_native = 0` in `td1/traces-td1.csv`), replayed day-model lines (`cost_native = 0` in `td3/traces-day-model.csv`, not a consumption of the day), refused calls (HTTP 404, cost 0). |
| 2 | ✅ | The CSV files keep only the columns of the assignment (Step 1); the old duplicated columns (`calls`, `tokens_prompt`, `api_known_subtotal_usd`, `real_spend_*`…) are no longer written. `td3/A-costs/README.md` updated accordingly. |
| 3 | ✅ | `known_subtotal_usd_ex_tax` is `N/A` on the lines with no costed call (day model, Cohere, Dots), instead of 0. It stays 0 on the withdrawn gpt-oss-120b line of the modified table, where the 20 refused calls are costed at 0 with their HTTP status as proof. |
| 4 | ✅ | Modified table: `limitations` now says "simulated withdrawal of gpt-oss-120b, HTTP 404 per td3/modified-case-en.md" and `actual_spend_evidence` lists the refused calls. |
| 5 | ✅ | Checked on the course site: the TD 3 assignment page now shows `2026-12-11-students-8`, published on 11/12/2026 after Pair A had read `students-7`. The site is updated in place, so `td3/README.md` and `reports/td3.md` now list the three versions in order (students-6 before the session, students-7 read by Pair A during it, students-8 published later that day) instead of a single version. |

Downstream checks after the fix: `python td3/C-analysis/analysis.py --selftest` passes, and `analysis.py` (both tables) and `slide3_figures.py` print the same figures as before.
