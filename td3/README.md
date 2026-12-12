# TD 3 - Quantifying and deciding

Session of 11/12/2026. Pack versions read (the course site is updated in place): `2026-12-10-students-6` before the session; `2026-12-11-students-7` when Pair A read it during the session; `2026-12-11-students-8`, published later on 11/12/2026, which is the version now shown on the TD 3 assignment page. The TD 3 puts a cost on each configuration and chooses the one that a named use case justifies, from the TD 1 and TD 2 traces, the prices of the day and the traces of the day model. No new network call.

The session report is in [reports/td3.md](../reports/td3.md).

## Where each file is

The repository uses one folder per pair. This table maps the files required by the assignment (Step 4) to their location.

| Required by the assignment | Location | Pair |
|---|---|---|
| `td3/day-prices.csv`, `td3/traces-day-model.csv` (and its `.jsonl` copy), `td3/modified-case-en.md` | `td3/` | all |
| the configuration table and the file that computes it | [A-costs/](A-costs/) | A |
| `td3/decision.md` and the three slides | [B-decision/](B-decision/) | B |
| `td3/analysis.md` | [C-analysis/analysis.md](C-analysis/analysis.md) | C |
| `td3/review-A.md`, `td3/review-B.md`, `td3/review-C.md` | [A-costs/review-A.md](A-costs/review-A.md) (C reviews A), [B-decision/review-B.md](B-decision/review-B.md) (A reviews B), [C-analysis/review-C.md](C-analysis/review-C.md) (B reviews C) | reviewing pair |
| `td3/modified-case.md` and its table (Step 5) | [Analyse du retrait](modified-case.md) et [tableau recalculé](modified-case-table.csv) | A, B |
| `td3/slide3-sources.md` (Step 6) | [C-analysis/slide3-sources.md](C-analysis/slide3-sources.md), figures recomputed by [C-analysis/slide3_figures.py](C-analysis/slide3_figures.py) | C |

## Commands, from the root of the repository

```powershell
# Configuration table (Pair A)
python td3/A-costs/configuration_costs.py

# Analysis: tipping point, Wilson interval, decision re-read at the upper bound (Pair C)
python td3/C-analysis/analysis.py
python td3/C-analysis/analysis.py --selftest
python td3/C-analysis/analysis.py --table td3/modified-case-table.csv

# Every figure of slide 3, recomputed from the raw traces, references and prices (Step 6)
python td3/C-analysis/slide3_figures.py
```

## Calculation of one call, done by hand

Pour C01 (chiffre d’affaires HT des commandes du 1er mars inclus au 1er juin exclu), la trace Groq de GPT-OSS 120B du 21 octobre à 13:45:15 UTC indique 638 tokens d’entrée et 101 de sortie. Les 19 tokens de raisonnement sont inclus dans la sortie. Le barème Groq Developer du 2 décembre 2026 donne 0,33 USD HT par million de tokens en entrée et 0,71 en sortie. [Trace C01](../td1/trace_A.csv) · [Tarifs distribués le 11 décembre](day-prices.csv)

```
cost = (input tokens x input price + output tokens x output price) / 1,000,000
     = (638 x 0.33 + 101 x 0.71) / 1,000,000 = 0.00028225 USD HT
```

Le compte Groq Free utilisé pour cet appel donne une dépense réelle de 0 USD. Le tableau initial couvre dix configurations, dont le replay du modèle Ling. Le second tableau applique le retrait simulé du 120B aux mêmes vingt questions. [Méthode et résultats du binôme A](A-costs/README.md)
