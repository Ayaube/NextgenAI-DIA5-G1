# TD 3 - Step 3 (Pair C): tipping point, uncertainty and limits

Pair C: *names*. Data of the day received at 13:30 on 11/12/2026 (`td3/day-prices.csv`, `td3/traces-day-model.csv`). All figures below come from the configuration table of Pair A and B and are printed by one command, from the root of the repository:

```powershell
python td3/C-analysis/analysis.py            # reads td3/A-costs/configuration-table.csv and td3/C-analysis/analysis-params.json
python td3/C-analysis/analysis.py --selftest # checks the formulas against the assignment and Lecture 3
```

> Fill-in rule: every figure in this file is copied from the output of `python td3/C-analysis/analysis.py`. A figure with no trace line and no calculation does not count, and an inaccurate statement sets the element to zero.

## 0. Inputs

| Input | Value | Origin |
|---|---|---|
| Use case | *e.g. figure shown to the customer* | `td3/B-decision/decision.md` (Pair B) |
| Cost of an error, E | *… USD* | *where it comes from* |
| Cost of an abstention, A | *… USD* | *where it comes from* |
| Configuration table | `td3/A-costs/configuration-table.csv` | Pair A (costs), Pair B (outcomes) |
| Prices | `td3/day-prices.csv`, dated *…* | data of the day |

Formula used throughout (TD 3, Step 2):

```
total cost per question = cost of the calls per question + (wrong / 20) x E + (no answer / 20) x A
```

## 1. The tipping point (C3.1)

**The two configurations:** X = *…*, Y = *…* (lines *…* of the configuration table).

**The number that moves:** *the cost of an error E / the error rate of X / the price of the calls*.
*Why this number:* *(if X and Y make the same number of wrong answers, E cannot change the decision: say so and move the error rate of X instead)*.

**The equation, with the figures of our table:**

```
calls_X + wrong_X/20 x E + no_answer_X/20 x A  =  calls_Y + wrong_Y/20 x E + no_answer_Y/20 x A
…                                              =  …
```

**The value:** *E\* = … USD per error*, or *p\* = … %*.

**Each side:** below *…*, *X* is cheaper; above, *Y* is cheaper. **Our use case** (*E = … USD*) is *above / below* the tipping point, so the recommended configuration is *…*.

## 2. The uncertainty (C3.2 a and b)

The decision uses the frequency *"… of 20 wrong answers of configuration …"*. It is an observation of this batch of twenty questions, not the true rate.

| Configuration | Wrong | Observed rate | 95 % interval (Wilson) |
|---|---:|---:|---|
| *…* | *… of 20* | *… %* | *… % to … %* |

Wilson, with p the observed rate, n = 20, z = 1.96:

```
centre     = (p + z*z / (2*n)) / (1 + z*z / n)
half-width = z * sqrt(p*(1-p)/n + z*z / (4*n*n)) / (1 + z*z / n)
```

**The decision re-read at the upper bound:** at *… %* of wrong answers, the errors part of *…* is *… % x E = … USD* per question (observed: *… USD*). Its total becomes *… USD* per question, against *… USD* for *…*. **The recommendation *holds / does not hold*.** *What it means for the check to keep:* *…*

## 3. The limits (C3.2 c)

What our work does not cover:

1. **The twenty questions are neither independent nor drawn from real traffic.** They come from one shop database and four families written for the test bench, and several questions share the same filters (for example C02, C08 and C09 differ by one day). Twenty questions do not represent the requests of a real user.
2. **The reference values exist only on this test bench.** In production, a new question has no reference: the error rate cannot be measured the same way, and a check (quorum, deterministic check, sample reviewed by a person) has to replace it.
3. **The lines of the day model are replayed** (`nature = replay`): they keep the counters of the run that produced them, they are not a consumption of the day, and they were not produced with our account or our prompt run.
4. **Twenty questions give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum.** With 0 wrong answers out of 20, the true rate can still reach 16.1 % (about 3 / n). A quorum of models from the same family (GPT-OSS 120B and 20B) does not give independent votes.
5. **Costs:** a configuration with a model that has no paid route of the exact same model has an N/A cost and only a known subtotal. Prices are those of the day and change over time; models served under the same name change without notice.
6. *Other limit observed today: …*

## 4. Figures used on the third slide

Each figure of this file that appears on slide 3 is listed in `td3/C-analysis/slide3-sources.md`, with the command that prints it (`python td3/C-analysis/analysis.py`) and the lines of the configuration table that it uses.
