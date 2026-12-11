# TD 3 - Quantifying and deciding

Session of 11/12/2026, pack `2026-12-10-students-6`. The TD 3 puts a cost on each configuration and chooses the one that a named use case justifies, from the TD 1 and TD 2 traces, the prices of the day and the traces of the day model. No new network call.

The session report is in [reports/td3.md](../reports/td3.md).

## Where each file is

The repository uses one folder per pair. This table maps the files required by the assignment (Step 4) to their location.

| Required by the assignment | Location | Pair |
|---|---|---|
| `td3/day-prices.csv`, `td3/traces-day-model.csv` (and its `.jsonl` copy), `td3/modified-case-en.md` | `td3/` *(to copy as received at 13:30)* | all |
| the configuration table and the file that computes it | [A-costs/](A-costs/) | A |
| `td3/decision.md` and the three slides | [B-decision/](B-decision/) | B |
| `td3/analysis.md` | [C-analysis/analysis.md](C-analysis/analysis.md) | C |
| `td3/review-A.md`, `td3/review-B.md`, `td3/review-C.md` | `A-costs/review-A.md`, `B-decision/review-B.md`, `C-analysis/review-C.md` | reviewing pair |
| `td3/modified-case.md` and its table (Step 5) | *to do after 15:30* | A, B |
| `td3/slide3-sources.md` (Step 6) | `C-analysis/slide3-sources.md` *(to do after 15:30)* | C |

## Commands, from the root of the repository

```powershell
# Configuration table (Pair A)
# to complete: the exact command that rebuilds the table

# Analysis: tipping point, Wilson interval, decision re-read at the upper bound (Pair C)
python td3/C-analysis/analysis.py
python td3/C-analysis/analysis.py --selftest
```

## Calculation of one call, done by hand

*To complete by Pair A*: the question, the model, the input and output tokens of the trace line (file and question), the two prices of the day with their date and source, the result.

```
cost = (input tokens x input price + output tokens x output price) / 1,000,000
     = ( … x … + … x … ) / 1,000,000 = … USD
```
