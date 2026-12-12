# TD 3 — Combien coûte chaque configuration sur les 20 questions ?

Binôme A : Aurélien GUILLOUT--LACOMBLEZ, Maxence TESSIER.

Le binôme A reconstitue dix configurations à partir des appels du TD 1 et du replay fourni en séance. Le routage pour un tableau de bord interne répond correctement aux vingt questions pour un équivalent API de **0,00650065 USD HT**. GPT-OSS 120B seul obtient le même résultat pour **0,00794547 USD HT**. Ces estimations utilisent les prix du fichier distribué le 11 décembre. [Tableau complet](configuration-table.csv)

## Reproduire le tableau

Depuis la racine du dépôt, avec Python 3 et sa bibliothèque standard, exécuter la commande suivante. Le script régénère les deux CSV (tableau initial et scénario de retrait) sans appel réseau. [Code du calcul](configuration_costs.py)

```powershell
python td3/A-costs/configuration_costs.py
```

## Résultats

Chaque ligne représente une manière de traiter **les mêmes vingt questions**. La couverture indique combien d’appels disposent à la fois des deux compteurs de tokens et du prix du modèle exact. Les dépenses réelles des appels d’origine valent 0 USD pour les dix lignes. Ces scénarios réutilisent les mêmes traces et leurs coûts ne s’additionnent pas.

| Configuration | Appels (relances incluses) | Justes | Abstentions | Fausses | Couverture | Équivalent API du lot, USD HT |
|---|---:|---:|---:|---:|---:|---:|
| GPT-OSS 20B | 20 | 19 | 0 | 1 | 20/20 | 0,00419078 |
| GPT-OSS 120B | 20 | 20 | 0 | 0 | 20/20 | 0,00794547 |
| Cohere North Mini Code | 20 | 14 | 1 | 5 | 0/20 | N/A |
| Qwen 3.8 27B | 25 | 15 | 2 | 3 | 18/18 | 0,01856960 |
| Dots 3 Note Preview | 20 | 14 | 1 | 5 | 0/20 | N/A |
| Ling 3.0 Flash Santé (replay) | 20 | 18 | 0 | 2 | 0/20 | N/A |
| Quorum du jour | 60 | 20 | 0 | 0 | 40/60 | N/A |
| Quorum 2 sur 3 | 65 | 19 | 1 | 0 | 38/58 | N/A |
| Quorum 3 sur 5 | 105 | 19 | 1 | 0 | 58/98 | N/A |
| Routage du tableau de bord | 20 | 20 | 0 | 0 | 20/20 | 0,00650065 |

GPT-OSS 20B est le modèle seul le moins cher parmi les totaux mesurables. Il réussit les dix questions de période ou de liste de produits, mais répond 0 à C02 pour une référence de 590 320 centimes. Le routage lui confie ces dix questions et utilise le 120B pour les dix autres. Il économise ainsi **18,2 %** du coût du 120B seul sur ce lot. Les deux quorums du TD 2 s’abstiennent sur C17 faute de majorité. [Règle par famille](../../td2/C-routing/regle-routage.md) · [Votes par question](../../td2/A-quorum/comparaison-quorums.csv)

## Comment lire et vérifier le calcul

1. **Compter les appels.** Les 105 lignes réelles couvrent 100 couples modèle-question. Chaque ligne compte une fois, y compris les cinq relances de Qwen. Pour le résultat, seule la dernière tentative de chaque couple compte. [Traces du TD 1](../../td1/traces-td1.csv)
2. **Évaluer la réponse rendue.** Le panel 2 sur 3 réunit 120B, Cohere et Qwen. Le 3 sur 5 ajoute 20B et Dots. Seuls les résultats numériques exécutés votent, zéro compris. Une majorité stricte rend sa valeur, comparée ensuite à la référence. Une absence de valeur rendue compte comme abstention, y compris pour un modèle seul dont le SQL échoue. [Références](../../td1/reference-td1.csv)
3. **Calculer l’équivalent API.** Pour chaque appel, multiplier les tokens d’entrée et de sortie par leurs tarifs respectifs, additionner et diviser par un million. Le raisonnement est inclus dans la sortie. Le barème Groq Developer du 2 décembre 2026 est de 0,17 / 0,36 pour 20B, 0,33 / 0,71 pour 120B et 0,80 / 4,00 pour Qwen, en USD HT par million. Le kit du 14 octobre ne documente aucun tarif payant du modèle exact pour Cohere ou Dots. Le coût par question divise le total complet par les vingt demandes. [Tarifs, dates et sources par modèle](../day-prices.csv) · [Exemple C01 calculé à la main](../README.md)
4. **Préserver les inconnues.** Sept tentatives Qwen en HTTP 429 ont des compteurs vides. Les 18 appels mesurés représentent 0,01856960 USD. Le CSV conserve les sous-totaux connus dans des colonnes distinctes et indique `N/A` pour tout total incomplet. Les sept refus HTTP 429 coûtent zéro. Les modèles sans tarif rendent le total des quorums inconnu.
5. **Établir la dépense réelle.** Le script prend le coût natif lorsqu’il est renseigné. Pour les appels Groq du 21 octobre 2026, il utilise le plan Free consigné au TD 2. Les champs natifs vides restent intacts dans les traces. [Routes utilisées et plans](../../td2/C-routing/regle-routage.md)

## Données de séance et revue

Le modèle du jour, Ling 3.0 Flash Santé, a renvoyé 25 290 centimes sur C18 (référence 62 480) et 0 sur C19 (référence 1 990). Les vingt lignes de replay totalisent 12 958 tokens en entrée et 2 527 en sortie. Le prix du modèle exact est inconnu. La dépense native du pilote est de 0 USD et le replay ne consomme aucun token en séance. [Traces du jour](../traces-day-model.csv) · [Prix du jour](../day-prices.csv)

Le second tableau applique le retrait simulé du 120B. Les colonnes `known_usage_attempts` et `costed_attempts` distinguent les tentatives avec compteurs et celles dont le coût est établi ; les refus HTTP 404 comptent dans `attempts` et `access_failures`, à coût nul, et leur preuve figure dans `actual_spend_evidence` et `limitations`. Les deux CSV ne gardent que les colonnes de l’énoncé (étape 1). La revue indépendante d’une ligne de coût par le binôme C est dans [review-A.md](review-A.md). [Résultats du cas modifié](../modified-case.md)
