# Review du groupe B (décision), par le groupe A

- **Relecteurs :** groupe A (Aurélien GUILLOUT--LACOMBLEZ, Maxence TESSIER).
- **Date :** 11/12/2026.
- **Version examinée :** branche `main`, commit `7ae2ebe46d016d5fa2d8623c02e1726af90fffe5`.
- **Périmètre :** `td3/B-decision/decision.md`, `slides.md`, `step2_outcomes.py`, `outcomes.csv`, `outcomes-detail.csv` et `slide3-sources-pairB.md`.
- **Reviews prises en compte :** [review-A.md](https://github.com/Ayaube/NextgenAI-DIA5-G1/blob/7ae2ebe46d016d5fa2d8623c02e1726af90fffe5/td3/A-costs/review-A.md), réalisée par C sur A, et [review-C.md](https://github.com/Ayaube/NextgenAI-DIA5-G1/blob/7ae2ebe46d016d5fa2d8623c02e1726af90fffe5/td3/C-analysis/review-C.md), réalisée par B sur C.

## Ce qui a été recalculé

### 1. Résultats des configurations

Recalcul indépendant à partir de `td1/traces-td1.csv`, `td1/reference-td1.csv` et `td3/traces-day-model.csv`, sans exécuter `step2_outcomes.py`. La dernière tentative est retenue pour chaque modèle et question. Les votes sont calculés avant comparaison à la référence ; une absence de valeur ne réduit pas le seuil du quorum.

| Configuration | Justes / fausses / sans réponse recalculées | Questions non justes | Comparaison avec B |
|---|---|---|---|
| GPT-OSS 20B seul | 19 / 1 / 0 | C02 fausse | Conforme |
| GPT-OSS 120B seul | 20 / 0 / 0 | Aucune | Conforme |
| Modèle du jour, Ling | 18 / 2 / 0 | C18 et C19 fausses | Conforme |
| Quorum TD2, 2 sur 3 | 19 / 0 / 1 | C17 : abstention | Conforme |
| Quorum du jour, 2 sur 3 | 20 / 0 / 0 | Aucune | Conforme |
| Routage TD2 | 20 / 0 / 0 | Aucune | Conforme |
| Quorum optionnel, 3 sur 5 | 19 / 0 / 1 | C17 : abstention | Conforme |

Les **140 lignes** de `outcomes-detail.csv` concordent avec le recalcul, pour la valeur retournée et la catégorie du résultat. Le quorum du jour corrige bien les erreurs individuelles de 20B sur C02 et de Ling sur C18 et C19.

### 2. Coûts utilisés dans la décision

Recalcul depuis les montants du tableau A avec les hypothèses de B : **E = 200 USD par erreur**, **A = 2 USD par abstention**.

`Coût par question = coût des appels / 20 + (erreurs / 20) × E + (abstentions / 20) × A`.

| Configuration | Calcul, en USD par question | Résultat |
|---|---|---|
| 20B seul | 0,00419078 / 20 + 200 / 20 | 10,000209539 |
| 120B seul | 0,00794547 / 20 | 0,0003972735 |
| Routage | 0,00650065 / 20 | 0,0003250325 |
| Quorum TD2 | Sous-total 0,02651507 / 20 + 2 / 20 | Total N/A ; au moins 0,1013257535 |
| Quorum du jour | Sous-total 0,01213625 / 20 | Total N/A ; au moins 0,0006068125 |
| Ling seul | Appels N/A + 2 × 200 / 20 | Total N/A ; au moins 20 |

Les arrondis du tableau de la section 4 de `decision.md` sont corrects. Les coûts incomplets restent bien **N/A**, avec des sous-totaux explicitement présentés comme des bornes inférieures. La dépense réelle est distinguée du coût API équivalent.

### 3. Seuil et cas modifié

- Le seuil entre 20B et le routage vaut `20 × (0,0003250325 − 0,000209539) = 0,00230987 USD par erreur`, conformément à la review C.
- Entre routage et quorum du jour, `(0,0006068125 − 0,0003250325) / 200 = 1,4089 × 10⁻⁶`. Ce seuil porte sur **l'écart des taux d'erreur** et constitue une borne inférieure, car Ling n'est pas tarifé. Il ne prouve pas que le quorum réduit effectivement le taux d'erreur de cette quantité.
- Dans le tableau du cas modifié, le quorum du jour a 3 abstentions : `3 / 20 × 2 = 0,30 USD` par question. Son sous-total d'appels vaut `0,00419078 / 20 = 0,000209539 USD`, soit un total incomplet d'au moins **0,300209539 USD**. Cette vérification porte sur les calculs à partir du tableau modifié de A ; elle ne constitue pas une nouvelle exécution du scénario.

## Constats et corrections demandées

| Nº | Constat | Importance | Correction proposée |
|---|---|---|---|
| 1 | Section 6 de `decision.md` : le sous-total d'appels du quorum après retrait est annoncé à **0,0003 USD**. Le calcul donne **0,000209539 USD**, soit **0,0002 USD** à quatre décimales. | À corriger | Remplacer 0,0003 par 0,000209539, ou 0,0002 avec le même arrondi que le tableau. |
| 2 | La slide 3 annonce « +0,30 USD par question » sans préciser qu'il s'agit du poste abstentions. Le coût des appels 120B disparaît également. | À préciser | Écrire « +0,30 USD par question en coût d'abstention ». À coût de Ling inchangé, la variation nette est `0,30 − 0,00794547 / 20 = 0,2996027265 USD`. Le total absolu reste N/A. |
| 3 | Le quorum est recommandé alors que le routage et 120B obtiennent aussi 20/20 et coûtent moins que son seul sous-total connu. L'importance de E ne suffit pas à départager trois configurations ayant toutes zéro erreur observée. | Important | Présenter le choix du quorum comme une précaution fondée sur une hypothèse de réduction des erreurs, et non comme un optimum économique démontré. Comparer aussi l'option « routage + contrôle indépendant », puisque B évoque lui-même la possibilité d'un contrôle déterministe. Chiffrer ou déclarer inconnus les coûts de contrôle et de revue humaine. |
| 4 | Réexécuter le SQL en lecture seule et vérifier des centimes entiers contrôle l'exécution et le format, mais ne détecte pas nécessairement un mauvais filtre métier partagé par deux modèles. | Important | Distinguer ce contrôle technique d'une validation sémantique indépendante. Le cas C11 de la slide 2 illustre justement le besoin d'une référence indépendante. Le contrôle humain hebdomadaire est un audit par échantillon, pas une validation de chaque chiffre avant affichage. |
| 5 | La phrase « the only independent family » assimile une famille de modèles différente à une indépendance des erreurs. Les limites reconnaissent pourtant le risque de corrélation. | À préciser | Écrire « seule autre famille du panel ; l'indépendance des erreurs n'est pas démontrée ». Conserver les réserves sur les vingt questions et les replays. |
| 6 | `slides.md` renvoie à `td3/C-analysis/slide3-sources.md`, absent de l'arbre examiné. Le fichier provisoire B existe, mais référence `td3/decision.md` au lieu de `td3/B-decision/decision.md`. | À corriger | Corriger les chemins et finaliser le fichier commun de sources avec les chiffres de B et C ; utiliser entre-temps le fichier provisoire existant. |

## Prise en compte des autres reviews

La **review A** signale des preuves de gratuité mal attribuées et des colonnes contradictoires dans le tableau de coûts. Ces problèmes relèvent du tableau A : B doit reprendre les preuves corrigées par fournisseur et conserver la distinction entre replay, dépense réelle et coût API équivalent. Un tarif inconnu ne doit pas devenir un coût nul.

La **review C** confirme les seuils et demande de clarifier l'écart de taux d'erreur entre routage et quorum. Cette clarification doit aussi apparaître dans l'argumentaire de B et sur la slide 3. Les résultats identiques sur vingt questions ne démontrent pas la supériorité du quorum en production.

## Ce qui a été corrigé

| Nº | État | Correction |
|---|---|---|
| 1 | Corrigé | `decision.md`, section 6 : « drops from 0.0006068125 to 0.000209539 USD per question » (commit `e031466`). |
| 2 | Corrigé | Slide 3 : « +$0.30/q in abstention cost » (commit `5d46d5f`). La variation nette exacte, +0,2996027265 USD par question, est donnée et expliquée dans `td3/modified-case.md`, section 3 (commit `e031466`). |
| 3 | Partiellement traité | La slide 3 et `td3/C-analysis/analysis.md` (sections 1.2 et 2) argumentent le choix par un chiffre : le quorum est rentable s'il évite une erreur de plus sur ~710 000 questions, et 0 erreur sur 20 ne prouve pas un taux aussi bas. `analysis.md` dit explicitement que l'intervalle ne sépare pas le quorum du routage. L'option « routage + contrôle indépendant » n'est ni mesurée ni chiffrée : elle reste ouverte. |
| 4 | Corrigé | `decision.md`, section 5 : un paragraphe distingue le contrôle technique (exécution en lecture seule, montant bien formé) de la validation sémantique, cite DEMO-SQL-C11 et présente l'échantillon humain comme un audit par sondage. |
| 5 | Corrigé | `decision.md`, section 5 : « The day model is the only other family in this panel; the independence of its errors is not demonstrated. » |
| 6 | Corrigé | `td3/C-analysis/slide3-sources.md` existe, avec le chemin exact `td3/B-decision/decision.md`, et `slide3_figures.py` recalcule chaque chiffre de la slide 3 (commit `e031466`). Le fichier a été renommé `review-B.md` pour correspondre à `td3/README.md`. |

**Avis du groupe A :** les résultats et les calculs principaux sont cohérents. La décision est exploitable sous réserve de corriger l'arrondi du cas modifié, de compléter les liens de preuve et de mieux distinguer précaution, contrôle technique et avantage économique démontré.
