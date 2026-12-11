# Review C: Pair B rechecks Pair C's tipping points

- **Reviewers (Pair B):** Sharusan RASAKARAN, Hechmi CHEMLI
- **Reviewed file:** `td3/C-analysis/analysis.md`, section 1 (tipping points) and section 3 (modified case), version of commit `716416a`.
- **Inputs used for the recheck:** `td3/A-costs/configuration-table.csv` (column `api_equivalent_usd_ex_tax` and `known_subtotal_usd_ex_tax`), `td3/B-decision/outcomes.csv`, E = 200 USD and A = 2 USD (`td3/B-decision/decision.md`, section 3). We recomputed by hand, without running `analysis.py`, then compared with its output.

## What was recomputed

| Figure | Pair C | Our recomputation | Result |
|---|---|---|---|
| Calls per question, gpt-oss-20b | 0.000210 USD | 0.00419078 / 20 = 0.000209539 USD | same |
| Calls per question, routing rule | 0.000325 USD | 0.00650065 / 20 = 0.0003250325 USD | same |
| Tipping point E* (20b against routing) | 0.0023 USD per error | 0.000209539 + 1/20 x E = 0.0003250325, so E* = 20 x 0.0001154935 = 0.00230987 USD | same |
| Known calls per question, day quorum | 0.0006068125 USD | 0.01213625 / 20 = 0.0006068125 USD | same |
| Tipping point p* (routing against day quorum) | 1.409e-6, one error every 709,774 questions | (0.0006068125 - 0.0003250325) / 200 = 1.4089e-6, 1 / p* = 709,774 | same |
| Wilson 95 %, 0 of 20 | 0.0 % to 16.1 % | 0 % to 16.11 % | same |
| Wilson 95 %, 1 of 20 | 0.9 % to 23.6 % | 0.89 % to 23.61 % | same |
| Wilson 95 %, 2 of 20 | 2.8 % to 30.1 % | 2.79 % to 30.10 % | same |
| Modified case, E* | 0.0039 USD per error | 20 x (0.000406692 - 0.000209539) = 0.00394306 USD | same |
| Modified case, p* | 0.15 %, one error every 667 questions | (0.000209539 + 3/20 x 2 - 0.000406692) / 200 = 0.001499, 1 / p* = 667 | same |

`python td3/C-analysis/analysis.py --selftest` also passes (Wilson table of the assignment and E* = 2.36 USD of Lecture 3).

## What was found

1. **All recomputed figures match.** The choice of the moving number is correct: 20b and the routing rule make a different number of wrong answers (1 of 20 against 0 of 20), so E can move the decision; the routing rule and the day quorum both make 0 of 20, so E cannot, and Pair C moves the error rate instead, as the assignment asks.
2. **"Lower bound" is correctly stated.** The day quorum's calls use the known subtotal (40 of 60 calls priced), so its true call cost is higher and p* is a lower bound.
3. **Wording to fix, section 1.2, "Each side".** The sentence "if the routing rule is wrong less than about once every 710,000 questions *more often than the quorum*" is hard to read. Suggested wording: "if the true error rate of the routing rule is below p* (about one error every 710,000 questions), the routing rule is cheaper; above, the quorum is cheaper. This assumes the quorum's own rate is its observed 0 of 20, which is not proven either: p* is in fact the gap between the two rates."
4. **No inaccurate statement found** in sections 1 and 3.

## What was fixed

- Point 3 sent to Pair C, **fixed by Pair C**: `td3/C-analysis/analysis.md`, section 1.2, "Each side" now uses the suggested wording (true error rate of the routing rule below p\*, p\* as the gap between the two rates).
- Nothing else to fix.
