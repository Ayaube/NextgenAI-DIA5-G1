# TD 3 — Combien coûte chaque configuration sur les 20 questions ?

Le binôme A reconstitue huit configurations à partir des appels enregistrés au TD 1. Le routage pour un tableau de bord interne répond correctement aux vingt questions pour un équivalent API de **0,00422130 USD HT**. GPT-OSS 120B seul obtient le même résultat pour **0,00506310 USD HT**. Ces estimations utilisent les prix historiques du kit. [Tableau complet](configuration-table.csv)

## Reproduire le tableau

Depuis la racine du dépôt, avec Python 3 et sa bibliothèque standard, exécuter la commande suivante. Le script régénère le CSV sans appel réseau. [Code du calcul](configuration_costs.py)

```powershell
python td3/A-costs/configuration_costs.py
```

## Résultats

Chaque ligne représente une manière de traiter **les mêmes vingt questions**. La couverture indique combien d’appels disposent à la fois des deux compteurs de tokens et du prix du modèle exact. Les dépenses réelles des appels d’origine valent 0 USD pour les huit lignes. Ces scénarios réutilisent les mêmes traces et leurs coûts ne s’additionnent pas.

| Configuration | Appels (relances incluses) | Justes | Abstentions | Fausses | Couverture | Équivalent API du lot, USD HT |
|---|---:|---:|---:|---:|---:|---:|
| GPT-OSS 20B | 20 | 19 | 0 | 1 | 20/20 | 0,00263805 |
| GPT-OSS 120B | 20 | 20 | 0 | 0 | 20/20 | 0,00506310 |
| Cohere North Mini Code | 20 | 14 | 1 | 5 | 0/20 | N/A |
| Qwen 3.8 27B | 25 | 15 | 2 | 3 | 18/25 | N/A |
| Dots 3 Note Preview | 20 | 14 | 1 | 5 | 0/20 | N/A |
| Quorum 2 sur 3 | 65 | 19 | 1 | 0 | 38/65 | N/A |
| Quorum 3 sur 5 | 105 | 19 | 1 | 0 | 58/105 | N/A |
| Routage du tableau de bord | 20 | 20 | 0 | 0 | 20/20 | 0,00422130 |

GPT-OSS 20B est le modèle seul le moins cher parmi les totaux mesurables. Il réussit les dix questions de période ou de liste de produits, mais répond 0 à C02 pour une référence de 590 320 centimes. Le routage lui confie ces dix questions et utilise le 120B pour les dix autres. Il économise ainsi **16,6 %** du coût du 120B seul sur ce lot. Les deux quorums s’abstiennent sur C17 faute de majorité. [Règle par famille](../../td2/C-routing/regle-routage.md) · [Votes par question](../../td2/A-quorum/comparaison-quorums.csv)

## Comment lire et vérifier le calcul

1. **Compter les appels.** Les 105 lignes réelles couvrent 100 couples modèle-question. Chaque ligne compte une fois, y compris les cinq relances de Qwen. Pour le résultat, seule la dernière tentative de chaque couple compte. [Traces du TD 1](../../td1/traces-td1.csv)
2. **Évaluer la réponse rendue.** Le panel 2 sur 3 réunit 120B, Cohere et Qwen. Le 3 sur 5 ajoute 20B et Dots. Seuls les résultats numériques exécutés votent, zéro compris. Une majorité stricte rend sa valeur, comparée ensuite à la référence. Une absence de valeur rendue compte comme abstention, y compris pour un modèle seul dont le SQL échoue. [Références](../../td1/reference-td1.csv)
3. **Calculer l’équivalent API.** Pour chaque appel, multiplier les tokens d’entrée et de sortie par leurs tarifs respectifs, additionner et diviser par un million. Le raisonnement est inclus dans la sortie. Le barème Groq Developer du 5 octobre 2026 est de 0,075 / 0,30 pour 20B, 0,15 / 0,60 pour 120B et 0,80 / 4,00 pour Qwen, en USD HT par million. Le kit du 14 octobre ne documente aucun tarif payant du modèle exact pour Cohere ou Dots. Le coût par question divise le total complet par les vingt demandes. [Méthode et sources tarifaires](../../td1/methode-cout-en.md) · [Exemple C01 calculé à la main](../README.md)
4. **Préserver les inconnues.** Sept tentatives Qwen en HTTP 429 ont des compteurs vides. Les 18 appels mesurés représentent 0,01856960 USD. Le CSV conserve les sous-totaux connus dans des colonnes distinctes et indique `N/A` pour tout total incomplet. Les quorums cumulent ces compteurs manquants et des prix inconnus.
5. **Établir la dépense réelle.** Le script prend le coût natif lorsqu’il est renseigné. Pour les appels Groq du 21 octobre 2026, il utilise le plan Free consigné au TD 2. Les champs natifs vides restent intacts dans les traces. [Routes utilisées et plans](../../td2/C-routing/regle-routage.md)

## Données de séance et revue

Pour finaliser le rendu au barème du 11 décembre, il reste à intégrer `day-prices.csv`, les traces rejouées du modèle du jour et le gabarit `configuration-comparison-en.csv`. Les huit lignes actuelles décrivent les configurations historiques. Le cas modifié nécessite aussi l’énoncé distribué en séance. La revue indépendante d’une ligne de coût revient au binôme C.
