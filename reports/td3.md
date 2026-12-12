# TD 3 : quantifier et décider

Sous-groupe DIA5-G1, séance du 11 décembre 2026.

Ce rapport repose sur les traces réelles du TD 1 ([td1/traces-td1.csv](../td1/traces-td1.csv)), notre référence ([td1/reference-td1.csv](../td1/reference-td1.csv)) et les données du jour reçues à 13:30 : les prix ([td3/day-prices.csv](../td3/day-prices.csv)), les traces d'un sixième modèle ([td3/traces-day-model.csv](../td3/traces-day-model.csv)) et le cas modifié ([td3/modified-case-en.md](../td3/modified-case-en.md)). **Aucun nouvel appel à un fournisseur n'a été fait.** Les lignes rejouées et les exemples historiques sont signalés là où ils apparaissent.

L'emplacement de chaque livrable est donné dans [td3/README.md](../td3/README.md), avec les commandes qui reconstruisent tous les résultats depuis la racine du dépôt.

## Ce qui a été fait

| Étape | Binôme | Livrable | État |
|---|---|---|---|
| 1. Tableau des configurations aux prix du jour | A | [td3/A-costs/configuration-table.csv](../td3/A-costs/configuration-table.csv), script [configuration_costs.py](../td3/A-costs/configuration_costs.py), calcul d'un appel à la main dans [td3/README.md](../td3/README.md) | fait |
| 2. Résultats et décision | B | [td3/B-decision/decision.md](../td3/B-decision/decision.md), [outcomes.csv](../td3/B-decision/outcomes.csv), script [step2_outcomes.py](../td3/B-decision/step2_outcomes.py) | fait |
| 3. Analyse : points de bascule, incertitude, limites | C | [td3/C-analysis/analysis.md](../td3/C-analysis/analysis.md), script [analysis.py](../td3/C-analysis/analysis.py) | fait |
| Trois slides | B, puis C | [présentation (anglais)](<../td3/TD3 – Trustworthy Generative AI _ Presentation template.pptx>), [version française](<../td3/TD3 – IA générative de confiance _ Présentation (FR).pptx>), texte dans [slides.md](../td3/B-decision/slides.md) | fait |
| 4. Relectures croisées | tous | [review-A.md](../td3/A-costs/review-A.md) (C relit A), [review-B.md](../td3/B-decision/review-B.md) (A relit B), [review-C.md](../td3/C-analysis/review-C.md) (B relit C) | fait |
| 5. Cas modifié : retrait de gpt-oss-120b | A, B, C | [td3/modified-case.md](../td3/modified-case.md), [td3/modified-case-table.csv](../td3/modified-case-table.csv) | fait |
| 6. Chiffres de la slide 3 reliés à leurs preuves | C | [td3/C-analysis/slide3-sources.md](../td3/C-analysis/slide3-sources.md), script [slide3_figures.py](../td3/C-analysis/slide3_figures.py) | fait ; la vérification de trois liens par un autre binôme reste à écrire |

Les prompts n'ont pas changé depuis le TD 1.

## Étape 1 : le tableau des configurations

Dix configurations, dont les six demandées. Prix du jour : gpt-oss-120b 0,33 / 0,71 et gpt-oss-20b 0,17 / 0,36 USD par million de tokens (Groq Developer, 2 décembre 2026, mis à jour) ; qwen3.8-27b 0,80 / 4,00 (inchangé) ; aucun prix pour Cohere, Dots et le modèle du jour.

| Configuration | Justes / fausses / sans réponse | Couverture | Équivalent API par question (USD) | Dépense réelle |
|---|---:|---:|---:|---:|
| gpt-oss-20b seul | 19 / 1 / 0 | 20/20 | 0,000209539 | 0 |
| gpt-oss-120b seul | 20 / 0 / 0 | 20/20 | 0,0003972735 | 0 |
| modèle du jour seul (Ling, rejoué) | 18 / 2 / 0 | 0/20 | N/A | 0 |
| quorum 2 sur 3 du TD 2 (120b, Cohere, Qwen) | 19 / 0 / 1 | 38/58 | N/A (sous-total connu 0,02651507 sur le lot) | 0 |
| quorum 2 sur 3 du jour (120b, 20b, Ling) | 20 / 0 / 0 | 40/60 | N/A (sous-total connu 0,01213625 sur le lot) | 0 |
| règle de routage du TD 2 | 20 / 0 / 0 | 20/20 | 0,0003250325 | 0 |

Le tableau complet ajoute Cohere, Qwen, Dots seuls et le quorum 3 sur 5. Le calcul d'un appel fait à la main (gpt-oss-120b sur C01 : 638 tokens en entrée et 101 en sortie, soit 0,00028225 USD) est dans [td3/README.md](../td3/README.md). La dépense réelle et l'équivalent API sont dans deux colonnes séparées et ne s'additionnent jamais. Chaque ligne cite la preuve de sa dépense réelle : plan Groq Free, `cost_native = 0` des routes OpenRouter `:free`, lignes rejouées du modèle du jour, ou refus HTTP 404.

## Étape 2 : résultats et décision

**Cas d'usage :** un chiffre d'affaires montré à un client. **Coût d'une erreur : 200 USD. Coût d'une abstention : 2 USD**, une personne calculant le chiffre à la main. Ce sont les valeurs d'exemple du cours 3, pas des coûts mesurés.

Le coût total par question est calculé pour six configurations dans [decision.md](../td3/B-decision/decision.md), section 4. gpt-oss-20b seul coûte **10,0002 USD par question** à cause de sa seule erreur, contre 0,000325 USD pour le routage : une erreur pèse environ 30 000 fois le prix des appels.

**Recommandation : le quorum 2 sur 3 du jour (gpt-oss-120b, gpt-oss-20b, modèle du jour), avec une vérification.** Le SQL retenu est réexécuté en lecture seule, le résultat doit être un montant entier en centimes, et les deux valeurs d'accord doivent être égales au centime ; sinon le système s'abstient et une personne répond. Un échantillon est vérifié chaque semaine par une personne. Sur ce lot, le quorum a écarté trois erreurs de modèles seuls : C02 de gpt-oss-20b, C18 et C19 du modèle du jour.

Le routage et gpt-oss-120b ont aussi 20 sur 20 et coûtent moins cher. Ils ne sont pas retenus seuls pour ce cas d'usage, car chacune de leurs réponses repose sur un seul modèle, alors qu'un chiffre montré au client exige un quorum ou une vérification déterministe. Le routage reste la configuration retenue pour un tableau de bord interne.

## Étape 3 : l'analyse

- **Premier point de bascule** (gpt-oss-20b seul contre le routage, le coût d'une erreur varie) : **E\* = 0,0023 USD par erreur**. Au-dessus, le routage est moins cher. Notre cas d'usage, à 200 USD, est environ 87 000 fois au-dessus.
- **Second point de bascule** (routage contre quorum du jour) : les deux font 0 erreur sur 20, donc le coût d'une erreur ne peut pas les départager. On fait varier l'écart de taux d'erreur : **le quorum est rentable s'il évite une erreur de plus toutes les ~710 000 questions**. C'est une borne basse, car le coût du quorum n'est connu qu'en partie.
- **Incertitude :** 0 erreur sur 20 donne un **intervalle de Wilson à 95 % de 0 à 16,1 %**. À la borne haute, les erreurs coûteraient 32,23 USD par question. Vingt questions ne peuvent pas prouver un taux d'erreur inférieur à une erreur sur 710 000, d'où le maintien du quorum et de la vérification. L'intervalle ne sépare pas le quorum du routage : les deux ont 0 sur 20.

Chaque chiffre est imprimé par `python td3/C-analysis/analysis.py`. `--selftest` vérifie les formules sur la table de Wilson de l'énoncé et sur l'exemple du cours 3 (E\* = 2,36 USD).

## Étape 5 : le cas modifié

Le fournisseur retire gpt-oss-120b : chaque appel est refusé avant toute réponse (HTTP 404, coût 0). Le nouveau tableau est dans [modified-case-table.csv](../td3/modified-case-table.csv). On garde le même cas d'usage, E et A.

- gpt-oss-20b, le modèle du jour, Cohere, Qwen et Dots seuls ne changent pas : ils n'appellent jamais gpt-oss-120b.
- gpt-oss-120b seul passe à 0 / 0 / 20, soit 2,00 USD par question en abstentions.
- Le quorum du TD 2 passe de 19 / 0 / 1 à 10 / 0 / 10, et le quorum du jour de 20 / 0 / 0 à **17 / 0 / 3** (C02, C18, C19).
- Le routage garde 20 / 0 / 0 grâce à ses modèles de repli, mais passe à 30 tentatives et à 0,000406692 USD par question.

**La recommandation ne change pas.** Le retrait coûte exactement **+0,2996 USD par question** : +0,30 USD d'abstentions, −0,0004 USD d'appels à gpt-oss-120b devenus gratuits. Le coût inconnu du modèle du jour s'annule, puisque ses appels sont les mêmes avant et après. Le point de bascule sur le taux d'erreur passe à une erreur toutes les 667 questions.

## Étape 6 : chaque chiffre de la slide 3 relié à sa preuve

[slide3-sources.md](../td3/C-analysis/slide3-sources.md) donne une ligne par chiffre de la slide 3, avec sa valeur, le fichier et la ligne qui le prouvent, et la commande qui l'imprime. Le coût de gpt-oss-120b remonte aux tokens de ses 20 lignes de trace et à la ligne de prix datée. Le script [slide3_figures.py](../td3/C-analysis/slide3_figures.py) recalcule tous les chiffres de la slide directement depuis les traces, les références et les prix, sans lire les tableaux des binômes A et B, et retrouve chaque valeur affichée.

## Ce qui a fonctionné

- **La reproductibilité :** depuis une copie propre de `main`, les commandes de [td3/README.md](../td3/README.md) reconstruisent le tableau, les résultats et l'analyse à l'identique.
- **Des chiffres recalculés indépendamment par un autre binôme.** Le binôme C a recalculé tout le tableau du binôme A avec son propre script. Le binôme B a recalculé les points de bascule du binôme C à la main. Le binôme A a recalculé les 140 lignes de résultats du binôme B. Tous les chiffres principaux concordent.
- **Des données du jour intégrées rapidement :** premier tableau à 14:38, commit de 15:30 poussé, relectures entre 15:07 et 15:50.

## Ce qui a échoué ou a dû être corrigé

Les relectures ont trouvé des erreurs réelles, toutes corrigées avant le dernier commit. Le détail de chaque correction est dans la section « fixed » de chaque fichier de relecture.

- **Une preuve de dépense réelle inexacte dans le tableau A :** la même preuve, « Groq Free », était écrite sur toutes les lignes, y compris celles d'OpenRouter et du modèle rejoué. Un sous-total valait 0 au lieu de N/A sur les lignes sans prix. Corrigé dans le script ; aucun chiffre n'a changé ([review-A.md](../td3/A-costs/review-A.md)).
- **Une première version de `modified-case.md` incohérente avec la décision :** elle raisonnait sur un tableau de bord interne et affirmait que les paramètres métier étaient vides. Elle a été réécrite avec le cas d'usage, E et A retenus ([modified-case.md](../td3/modified-case.md)).
- **Un arrondi faux dans `decision.md`** (« 0.0003 » au lieu de 0,000209539) et un chemin de preuve inexistant (`td3/decision.md`), corrigés ([review-B.md](../td3/B-decision/review-B.md)).
- **Une recommandation d'abord peu argumentée sur la slide 3** (« economic robustness unproven ») : elle s'appuie maintenant sur le second point de bascule.
- **Encore ouvert :**
  - la signature, par un membre du binôme A ou B, de la vérification des trois liens de [slide3-sources.md](../td3/C-analysis/slide3-sources.md), dont les trois liens ont été suivis et retrouvés ;
  - la version du pack écrite dans [td3/README.md](../td3/README.md), à confirmer (relecture A, constat 5) ;
  - l'option « routage avec un contrôle indépendant », suggérée par la relecture du binôme B (constat 3), qui n'a été ni mesurée ni chiffrée.

## Causes : faits observés et hypothèses

**Faits observés dans les traces :**
- **Les 18 cellules fausses ou invalides, tous modèles confondus, portent sur des questions avec un filtre d'âge** (familles F2, F2b et combinaisons).
- Les deux absences de réponse de Qwen sur C16 et C18 sont des refus HTTP 429, pas des erreurs du modèle.
- Le quorum du jour s'abstient sur C02, C18 et C19 sans gpt-oss-120b, parce que gpt-oss-20b et le modèle du jour y proposent des valeurs différentes.

**Hypothèses, non démontrées sur ce lot :**
- La convention d'âge révolu, calculée au mois et au jour, est la cause dominante des erreurs. Les requêtes fausses analysées au TD 1 et au TD 2 testent l'âge d'un seul côté ou par simple différence d'années.
- Le quorum réduit le taux d'erreur par rapport à un modèle seul. Sur ce lot, il a écarté trois erreurs, mais vingt questions ne permettent pas de mesurer cette réduction.

## Exemples rejoués ou historiques

- Les **20 lignes du modèle du jour** (`inclusionai/ling-3.0-flash-sante:free`) sont **rejouées** (`nature = replay`). Elles gardent les compteurs de l'exécution qui les a produites et ne sont pas une consommation de la séance.
- **DEMO-SQL-C11**, cité sur la slide 2, est un cas **historique** fourni par l'énoncé du TD 2 : deux modèles d'accord sur 0 au lieu de 446 690 centimes. Notre lot ne contient aucun faux consensus.
- Le retrait de gpt-oss-120b est un **scénario simulé** à partir des traces, sans appel réseau.

## Limites

- Vingt questions, non indépendantes (C02, C08 et C09 ne diffèrent que d'un jour) et non tirées d'un trafic réel.
- Les valeurs de référence n'existent que sur ce banc d'essai. En production, une nouvelle question n'a pas de référence.
- Aucun taux d'erreur général, aucun classement permanent des modèles et aucune borne d'erreur garantie par un quorum.
- gpt-oss-120b et gpt-oss-20b sont de la même famille : leurs votes ne sont pas indépendants.
- E = 200 USD et A = 2 USD sont des valeurs d'exemple, pas des coûts mesurés. Le coût des contrôles et de la relecture humaine n'est pas chiffré.
- La vérification retenue est technique : elle ne détecte pas deux modèles qui partagent le même mauvais filtre.

## Contributions

- **Binôme A (coûts) : Aurélien GUILLOUT--LACOMBLEZ, Maxence TESSIER.** Tableau des configurations, cas modifié, relecture du binôme B.
- **Binôme B (résultats et décision) : Sharusan RASAKARAN, Hechmi CHEMLI.** Résultats par configuration, décision, contenu des trois slides, relecture du binôme C.
- **Binôme C (analyse) : Aurélien ROCHE, Jérémie LEROY-DUBIEF.** Points de bascule, incertitude, limites, relecture du binôme A, fichier des preuves de la slide 3, mise en page finale des slides et version française.

Les scripts et les textes ont été préparés avec l'aide d'assistants d'IA (dont Claude pour le binôme C), puis exécutés et vérifiés par recalcul indépendant. Chaque chiffre de la décision et de la slide 3 est relié à une ligne de trace ou à une commande du dépôt.

## Suite

- Faire signer la vérification des trois liens de [slide3-sources.md](../td3/C-analysis/slide3-sources.md) par un membre du binôme A ou B.
- Mesurer l'option « routage avec un contrôle indépendant », par exemple un recalcul indépendant de la référence, et chiffrer le coût d'une relecture humaine.
- Remplacer le membre retiré du quorum par qwen3.8-27b (4 sur 4 sur F2 au TD 1) et mesurer ce nouveau panel.
- Pour un usage réel, remplacer les 20 questions par un échantillon tiré du trafic et suivre le taux de désaccord du quorum, le taux d'abstention et un échantillon vérifié chaque semaine.
