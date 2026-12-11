# TD 3 - Step 3 (Pair C): tipping point, uncertainty and limits

Pair C: *Aurélien ROCHE Jérémie LEROY-DUBIEF*. Data of the day received on 11/12/2026 (`td3/day-prices.csv`, prices of 2026-12-02; `td3/traces-day-model.csv`, day model `inclusionai/ling-3.0-flash-sante:free`, replay). Every figure below is printed by one command, from the root of the repository:

```powershell
python td3/C-analysis/analysis.py                                         # first table: td3/A-costs/configuration-table.csv
python td3/C-analysis/analysis.py --table td3/modified-case-table.csv     # modified case: gpt-oss-120b withdrawn
python td3/C-analysis/analysis.py --selftest                              # formulas checked against the assignment and Lecture 3
```

The use case and the two costs are read from `td3/C-analysis/analysis-params.json`.

## 0. Inputs

| Input | Value | Origin |
|---|---|---|
| Use case | revenue figure shown to a customer | `td3/B-decision/decision.md`, section 3 (Pair B) |
| Cost of an error, E | 200 USD | course example value of Lecture 3, taken by Pair B. Not a measured cost |
| Cost of an abstention, A | 2 USD | course example value of Lecture 3 (a person computes the figure), taken by Pair B. Not a measured cost |
| Configuration table | `td3/A-costs/configuration-table.csv` | Pair A (costs, recomputed by Pair C in `td3/A-costs/review-A.md`), Pair B (outcomes) |
| Recommended configuration | `quorum_day`: 2-of-3 quorum gpt-oss-120b, gpt-oss-20b, day model, with a deterministic check | `td3/B-decision/decision.md`, section 5 |

```
total cost per question = cost of the calls per question + (wrong / 20) x E + (no answer / 20) x A
```

| Configuration | Calls / question (USD) | Wrong | No answer | Total per question (USD) |
|---|---:|---:|---:|---:|
| openai/gpt-oss-20b | 0.000210 | 1 of 20 | 0 of 20 | 10.000210 |
| routing_dashboard | 0.000325 | 0 of 20 | 0 of 20 | 0.000325 |
| openai/gpt-oss-120b | 0.000397 | 0 of 20 | 0 of 20 | 0.000397 |
| quorum_day | N/A (known subtotal 0.000607) | 0 of 20 | 0 of 20 | N/A, at least 0.000607 |
| quorum_2of3 (TD 2) | N/A (known subtotal 0.001326) | 0 of 20 | 1 of 20 | N/A, at least 0.101326 |
| day model alone | N/A | 2 of 20 | 0 of 20 | N/A, at least 20.000000 |

## 1. The tipping points (C3.1)

### 1.1 The cost of an error: gpt-oss-20b alone against the routing rule

**Why these two:** they are the two cheapest configurations whose cost of calls is fully known (coverage 20/20) and they do **not** make the same number of wrong answers (1 of 20 against 0 of 20), so the cost of an error E can move the decision. The recommended `quorum_day` has a cost of calls N/A (the day model has no price): it is treated in 1.2.

**The number that moves:** the cost of an error, E. The other figures stay fixed (A = 2 USD).

```
calls_20b + 1/20 x E + 0/20 x A  =  calls_routing + 0/20 x E + 0/20 x A
0.000209539 + E / 20             =  0.0003250325
E* = 20 x (0.0003250325 - 0.000209539) = 0.0023 USD per error
```

**Each side:** below 0.0023 USD per error, gpt-oss-20b alone is cheaper; above, the routing rule is cheaper. **Our use case (200 USD per error) is about 87,000 times above the tipping point**: the cost of the calls does not drive the decision, the errors do. Any configuration with a wrong answer in this batch is ruled out for a customer figure.

### 1.2 The error rate: the routing rule against the recommended quorum

**Why this number:** the routing rule and `quorum_day` both make 0 wrong answers out of 20, so the cost of an error cannot change the decision between them (the assignment: "choose another number that moves, and say why"). The number that moves is the **true error rate p of the routing rule**, everything else fixed.

```
calls_routing + p x E + 0/20 x A  =  calls_quorum_day + 0/20 x E + 0/20 x A
0.0003250325 + p x 200            =  0.0006068125
p* = (0.0006068125 - 0.0003250325) / 200 = 1.409e-6, one wrong answer every 709,774 questions
```

The calls of `quorum_day` use its **known subtotal** (40 priced calls out of 60; the 20 calls of the day model have no price), which is a lower bound of their cost: **p\* is therefore a lower bound too.**

**Each side:** if the true error rate of the routing rule is below p\* (about one error every 710,000 questions), the routing rule is cheaper; above, the quorum is cheaper. This takes the quorum's own rate at its observed 0 of 20, which is not proven either: p\* is in fact the gap between the two rates (wording fixed after `td3/C-analysis/review-C.md`, point 3). Twenty questions cannot show a rate that low (section 2: the upper bound of 0 of 20 is 16.1 %). For our use case, the quorum is the configuration that the figures support.

## 2. The uncertainty (C3.2 a and b)

The decision uses the frequency **"0 of 20 wrong answers"** of `quorum_day` (and of the routing rule it is compared with). It is an observation of this batch of twenty questions, not the true rate.

| Configuration | Wrong | Observed rate | 95 % interval (Wilson) |
|---|---:|---:|---|
| quorum_day | 0 of 20 | 0.0 % | 0.0 % to 16.1 % |
| routing_dashboard | 0 of 20 | 0.0 % | 0.0 % to 16.1 % |
| openai/gpt-oss-120b | 0 of 20 | 0.0 % | 0.0 % to 16.1 % |
| openai/gpt-oss-20b | 1 of 20 | 5.0 % | 0.9 % to 23.6 % |
| day model alone | 2 of 20 | 10.0 % | 2.8 % to 30.1 % |

Wilson, with p the observed rate, n = 20, z = 1.96: `centre = (p + z²/2n) / (1 + z²/n)`, `half-width = z √(p(1-p)/n + z²/4n²) / (1 + z²/n)`. For 0 of 20: upper bound = 0.19208 / 1.19208 = 16.1 %.

**The decision re-read at the upper bound.** Each configuration is read at the upper bound of its own wrong-answer rate:

| Configuration | Upper bound | Errors part at the upper bound | Total per question at the upper bound |
|---|---:|---:|---:|
| quorum_day | 16.1 % | 16.1 % x 200 = 32.23 USD | N/A, at least 32.23 USD |
| routing_dashboard | 16.1 % | 32.23 USD | 32.23 USD |
| openai/gpt-oss-120b | 16.1 % | 32.23 USD | 32.23 USD |
| openai/gpt-oss-20b | 23.6 % | 47.23 USD | 47.23 USD |

At the upper bound, the errors would cost up to **32.23 USD per question**, about 53,000 times the known cost of the calls of the quorum (0.000607 USD). Two conclusions:
- **The recommendation of a configuration with a check holds:** at the upper bound, the cost of the errors dominates everything, so a single model with no check is not defensible for a customer figure.
- **The interval does not separate the quorum from the routing rule:** both observed 0 of 20, so both have the same upper bound. The twenty questions do not prove that the quorum has a lower true error rate. What the batch does show is that the quorum outvoted three single-model errors (C02 of gpt-oss-20b, C18 and C19 of the day model, `td3/B-decision/outcomes-detail.csv`), and section 1.2 shows that the quorum pays for itself as soon as it avoids one more error every ~710,000 questions. This is why the **deterministic check** of Pair B (re-execution in the read-only sandbox, values equal to the cent, abstention otherwise, weekly human sample) is kept with the quorum.

## 3. The modified case: gpt-oss-120b withdrawn (HTTP 404)

Same use case, E and A; table `td3/modified-case-table.csv`.

| Configuration | Wrong | No answer | Total per question (USD) |
|---|---:|---:|---:|
| routing_dashboard (fallbacks qwen for F2/F2b, 20b for F4) | 0 of 20 | 0 of 20 | 0.000407 |
| quorum_day (120b refused, 20b and day model must agree) | 0 of 20 | 3 of 20 | N/A, at least 0.300210 |
| openai/gpt-oss-120b | 0 of 20 | 20 of 20 | 2.000000 |
| openai/gpt-oss-20b | 1 of 20 | 0 of 20 | 10.000210 |

- **Tipping point on E (20b against routing):** E\* = 20 x (0.000406692 - 0.000209539) = **0.0039 USD per error** (was 0.0023). The routing rule costs more because 10 calls are refused and sent again to a fallback; the use case at 200 USD stays far above.
- **Tipping point on the error rate (routing against quorum_day):** `0.000406692 + p x 200 = 0.000209539 + 3/20 x 2` gives **p\* = 0.15 %, one wrong answer every 667 questions** (lower bound, same reason as above). The withdrawal makes the quorum abstain on C02, C18 and C19 (0.30 USD per question), so the routing rule now has to be wrong more than once every 667 questions for the quorum to pay off. With 0 of 20 observed, the upper bound of the routing rule is still 16.1 %, about 107 times p\*: twenty questions cannot show that the routing rule is below p\*, so the recommendation of the quorum with its check holds.
- **What the withdrawal costs for our use case** (as computed by Pair B): the quorum gains 3 abstentions, 3/20 x 2 = **0.30 USD per question**.

## 4. The limits (C3.2 c)

What our work does not cover:

1. **The twenty questions are neither independent nor drawn from real traffic.** They come from one shop database and four families written for the test bench, and several questions share the same filters (for example C02, C08 and C09 differ by one day around a birthday). They do not represent the requests of real users.
2. **The reference values exist only on this test bench.** In production, a new question has no reference: the error rate cannot be measured the same way, and a check (quorum, deterministic re-execution, sample reviewed by a person) has to replace it.
3. **The lines of the day model are replayed** (`nature = replay`): they keep the counters of the run that produced them, they are not a consumption of the day, and they did not come from our accounts.
4. **Twenty questions give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum.** With 0 wrong answers out of 20, the true rate can still reach 16.1 % (about 3 / n). The tipping points of section 1 hold for this batch only.
5. **The quorum of the day is not three independent votes:** gpt-oss-120b and gpt-oss-20b belong to the same family and may be wrong together; the day model is the only other family.
6. **Costs:** the day model, Cohere and Dots have no paid route of the exact same model, so every configuration that calls them has a cost N/A and only a known subtotal (a lower bound). The prices are those of 2026-12-02 and change over time; a model served under the same name can change without notice.
7. **E = 200 USD and A = 2 USD are course example values**, not costs measured in a business. Section 1.1 shows that the decision does not depend on their exact value as long as an error costs more than 0.0023 USD.

## 5. Figures used on the third slide

Each figure of this file that appears on slide 3 is listed in `td3/C-analysis/slide3-sources.md`, with the command that prints it and the lines of the configuration table that it uses.
