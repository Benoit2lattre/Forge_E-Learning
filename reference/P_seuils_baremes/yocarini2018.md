---
cle: yocarini2018
reference: "Yocarini, I. E., Bouwmeester, S., Smeets, G. et Arends, L. R. (2018). Systematic comparison of decision accuracy of complex compensatory decision rules combining multiple tests in a higher education context. Educational Measurement: Issues and Practice, 37(3), 24-39."
doi: 10.1111/emip.12186
axe: [P8]
type_etude: simulation guidée par des données réelles (huit examens de première année, trois promotions), 15 règles de décision et 144 conditions
public: première année de licence de psychologie, université Érasme de Rotterdam (Pays-Bas)
lecture: texte complet, 09/12/2026
regles:
  - outil: DiagForge
    regle: "avant de fixer une règle de validation sur plusieurs notes (moyenne seule, moyenne avec note plancher, chaque cours exigé), estimer pour chaque variante la part d'étudiants refusés à tort et admis à tort, à partir de la fidélité des épreuves, de leurs corrélations et du nombre de rattrapages permis, et afficher les deux taux côte à côte"
    niveau: C
    transferabilite: moyenne
    note: "simulation en théorie classique des tests ; le comportement des étudiants est supposé le même sous toutes les règles"
  - outil: DiagForge
    regle: "signaler une compensation autorisée entre des cours dont les notes sont peu corrélées (corrélation de l'ordre de 0,1 à 0,3) : la décision y est moins exacte et la compensation y est discutable sur le fond"
    niveau: C
    transferabilite: moyenne
  - outil: DiagForge
    regle: "présenter tout relèvement de la note plancher dans une règle compensatoire comme un échange : moins d'admis à tort, davantage de refusés à tort"
    niveau: C
    transferabilite: forte
---

# Compensation, note plancher et exactitude des décisions (Yocarini et al., 2018)

Yocarini, I. E., Bouwmeester, S., Smeets, G. et Arends, L. R. (2018). Systematic comparison of decision accuracy of complex compensatory decision rules combining multiple tests in a higher education context. *Educational Measurement: Issues and Practice*, 37(3), 24-39. [DOI](https://doi.org/10.1111/emip.12186)

**En une phrase.** Dans une simulation calée sur les notes de trois promotions de première année, une règle compensatoire (moyenne exigée, note plancher basse) refuse moins d'étudiants à tort et en admet davantage à tort qu'une règle conjonctive (chaque cours exigé) ; quelle règle se trompe le moins dépend de la moyenne et du plancher exigés, de la fidélité des épreuves, de leurs corrélations et du nombre de rattrapages.

## La source

| | |
| --- | --- |
| **Équipe** | Département de psychologie et de sciences de l'éducation, université Érasme de Rotterdam ; travail de thèse de la première auteure. |
| **Nature** | Académique ; les auteurs évaluent la règle introduite dans leur propre établissement. |
| **Support** | *Educational Measurement: Issues and Practice* (Wiley, revue du National Council on Measurement in Education). |
| **Audience** | 11 citations (OpenAlex, 09/12/2026). |
| **Reproductibilité** | Bonne : procédure et code R en annexe B, données de simulation déposées sur l'Open Science Framework (p. 28). |

## Ce que fait l'étude

- **Données de départ** (p. 27, tableau 2) : huit examens en QCM (questionnaire à choix multiples) de 40 questions, promotions 2011 à 2013 (246, 245 et 330 étudiants), notes de 1 à 10.
- **Simulation** (p. 27-28) : notes vraies puis notes observées avec une erreur plus forte pour les notes vraies basses ; corrélation entre cours de 0,1 à 0,7 ; fidélité moyenne de 0,4, 0,6 ou 0,8 ; 8 ou 12 cours ; de 0 rattrapage à tous les cours rattrapables, avec un gain supposé de 0,5 point au rattrapage ; 500 jeux de 2 000 étudiants par condition.
- **Règles comparées** (tableau 3, p. 28) : moyenne exigée de 5,5, 6 ou 6,5 croisée avec une note plancher de 1 (compensation pure), 3, 4, 5 ou égale à la moyenne (règle conjonctive). La règle de l'établissement est « moyenne 6, plancher 4, deux rattrapages ».
- **Mesures** : part d'erreurs, taux de refusés à tort, taux d'admis à tort, valeur prédictive positive.

## Résultats

| Moyenne exigée | Plancher | Erreurs | Refusés à tort | Admis à tort |
| --- | --- | --- | --- | --- |
| 6 | 1 (compensation) | 0,14 | 0,03 | 0,55 |
| 6 | 4 (règle de l'établissement) | 0,18 | 0,12 | 0,41 |
| 6 | 6 (conjonctive) | 0,17 | 0,37 | 0,14 |

(tableau 4, p. 29 ; moyennes sur toutes les conditions)

- Plus le plancher est haut, plus le taux de refusés à tort augmente ; les règles conjonctives refusent le plus à tort et admettent le moins à tort (p. 29-30).
- Avec une moyenne exigée basse, la compensation se trompe le moins au total ; quand la moyenne exigée approche la moyenne des notes vraies, la règle conjonctive se trompe le moins (p. 30).
- Les écarts entre règles diminuent quand les cours sont plus corrélés ou les épreuves plus fidèles (p. 29).
- Les rattrapages réduisent les refusés à tort et augmentent les admis à tort, surtout pour les règles conjonctives (p. 30).
- Recommandations des auteurs (p. 30) : choisir la règle revient à arbitrer entre les deux erreurs ; moins de compensation pour les cours avancés ; compensation seulement au sein de groupes de cours corrélés.

## Avis critique

**Apport.** C'est la comparaison la plus proche d'un règlement d'école d'ingénieurs à blocs : elle chiffre l'échange entre les deux erreurs selon la moyenne et le plancher exigés, et montre que l'argument « la moyenne est plus fiable » ne vaut que pour des cours corrélés et des épreuves fidèles.

**Réserves**
1. **Importante** — Simulation : les étudiants ne changent pas de stratégie selon la règle (les auteurs le disent, p. 25 et 30), alors que la compensation modifie la façon de travailler.
2. **Importante** — Le taux d'admis à tort est rapporté aux étudiants dont la note vraie est insuffisante, peu nombreux : il varie beaucoup d'une condition à l'autre (écarts-types de 0,08 à 0,25, tableau 4).
3. **Mineure** — QCM de psychologie et échelle néerlandaise de 1 à 10 ; les valeurs chiffrées ne se transposent pas, les tendances si (les auteurs le précisent, p. 30).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| La compensation refuse moins à tort et admet davantage à tort qu'une règle conjonctive | B | Résultat constant de la simulation, conforme aux travaux antérieurs cités |
| Quelle règle se trompe le moins dépend de la moyenne exigée, de la fidélité, des corrélations et des rattrapages | C | Simulation sous hypothèses |

**Transférabilité** : moyenne : la structure (moyenne exigée, plancher, rattrapages) est celle des blocs d'une école d'ingénieurs ; les fidélités et corrélations sont à mesurer localement.

**Pour conclure, il faudrait** estimer la fidélité des examens et les corrélations entre cours d'un bloc à partir des notes réelles, puis refaire la simulation avec la règle locale (moyenne, plancher, rattrapages, compensation entre blocs).

## Pour Forge

- **DiagForge** : taux de refusés et d'admis à tort pour chaque variante de règle (niveau C).
- **DiagForge** : signalement d'une compensation entre cours peu corrélés (niveau C).
- **DiagForge** : relèvement du plancher présenté comme un échange entre les deux erreurs (niveau C).
- Renvois : [Möltner et al. (2015)](moltner2015.md) ; [Yocarini et al. (2019)](yocarini2019.md) ; [Arnold (2016)](arnold2016.md) ; [Brookhart et al. (2016)](brookhart2016.md) pour l'incertitude d'une note.
