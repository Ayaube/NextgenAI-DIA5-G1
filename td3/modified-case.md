# Retrait simulé de GPT-OSS 120B

Sur les vingt questions du tableau de bord interne, le routage conserve ses vingt réponses justes. Les dix refus du 120B déclenchent dix appels de secours réussis. L’équivalent API passe de **0,0003250325 à 0,000406692 USD HT par question**, soit **0,0000816595 USD de plus** à configuration identique. Le scénario suppose la disponibilité des routes de secours observée dans les traces. [Tableau initial](A-costs/configuration-table.csv) · [Tableau après retrait](modified-case-table.csv)

## Ce qui change par configuration

Le scénario impose un HTTP 404 avant toute génération. Chaque refus compte comme une tentative et un échec d’accès, avec un coût établi à zéro et des compteurs de tokens absents. Les sept HTTP 429 historiques de Qwen sont des refus documentés à coût nul. [Énoncé du scénario](modified-case-en.md)

| Configuration | Tentatives avant → après | Échecs d’accès | Tentatives avec usage mesuré | Justes / fausses / sans réponse après retrait | Équivalent API du lot après retrait, USD HT |
|---|---:|---:|---:|---:|---:|
| 20B seul | 20 → 20 | 0 → 0 | 20 → 20 | 19 / 1 / 0 | 0,00419078 |
| 120B seul | 20 → 20 | 0 → 20 | 20 → 0 | 0 / 0 / 20 | 0 |
| Cohere seul | 20 → 20 | 0 → 0 | 20 → 20 | 14 / 5 / 1 | N/A |
| Qwen seul | 25 → 25 | 7 → 7 | 18 → 18 | 15 / 3 / 2 | 0,01856960 |
| Dots seul | 20 → 20 | 0 → 0 | 20 → 20 | 14 / 5 / 1 | N/A |
| Ling seul (replay) | 20 → 20 | 0 → 0 | 20 → 20 | 18 / 2 / 0 | N/A |
| Quorum du jour | 60 → 60 | 0 → 20 | 60 → 40 | 17 / 0 / 3 | N/A |
| Quorum 2 sur 3 | 65 → 65 | 7 → 27 | 58 → 38 | 10 / 0 / 10 | N/A |
| Quorum 3 sur 5 | 105 → 105 | 7 → 27 | 98 → 78 | 13 / 0 / 7 | N/A |
| Routage interne | 20 → 30 | 0 → 10 | 20 → 20 | 20 / 0 / 0 | 0,00813384 |

Les cinq modèles seuls autres que le 120B ne l’appellent jamais. Leurs mesures et leurs tarifs restent identiques. Pour les deux quorums, le membre retiré reste dans le panel et les seuils restent à deux et trois voix. Les deux panels obtenaient initialement 19 réponses justes et une abstention. Après retrait, le 2 sur 3 exige que Cohere et Qwen fournissent tous deux la même valeur. Les coûts connus des deux panels totalisent respectivement 0,01856960 et 0,02276038 USD, avec une couverture de coût de 18/38 et 38/78.

Le routage conserve le 20B pour les dix questions de période ou de produits. Après un refus du 120B, il utilise Qwen pour les cinq questions d’âge (C02, C08 à C11) et le 20B pour les cinq combinaisons (C15 à C19). Les dix appels de secours produisent une valeur correcte. Le contrôle prévu pour ce tableau de bord reste l’exécution SQL en lecture seule et la vérification d’un montant entier en centimes. [Règle de routage du TD 2](../td2/C-routing/regle-routage.md)

## Coût de service par question

Soient **E** le coût en USD d’une réponse fausse et **A** celui d’une abstention. Les paramètres métier du binôme B sont encore vides. Les expressions suivantes permettent de comparer les configurations sans inventer ces montants. [Paramètres de décision](C-analysis/analysis-params.json)

| Configuration après retrait | Équivalent API par question, USD HT | Coût total par question après ajout des erreurs et abstentions |
|---|---:|---:|
| Routage interne | 0,000406692 | 0,000406692 |
| 20B seul | 0,000209539 | 0,000209539 + E / 20 |
| 120B seul | 0 | A |
| Quorum 2 sur 3 | N/A | N/A ; part des abstentions = 10 A / 20 |
| Quorum 3 sur 5 | N/A | N/A ; part des abstentions = 7 A / 20 |

Qwen coûte 0,00092848 + 3 E / 20 + 2 A / 20 par question. Parmi les trois autres configurations à coût complet, le routage est le moins coûteux si **E dépasse 0,00394306 USD** et **A dépasse 0,000406692 USD**. Sous ces hypothèses, il était déjà le moins coûteux des configurations chiffrables avant retrait et le surcoût de la recommandation est de **0,0000816595 USD par question**. La recommandation métier définitive dépend des valeurs retenues par le binôme B. Ces seuils décrivent les vingt questions de l’exercice.
