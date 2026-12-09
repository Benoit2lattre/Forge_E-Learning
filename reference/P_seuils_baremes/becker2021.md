---
cle: becker2021
reference: "Becker, B., van Rijn, P., Molenaar, D. et Debeer, D. (2022). Item order and speededness: Implications for test fairness in higher educational high-stakes testing. Assessment & Evaluation in Higher Education, 47(7), 1030-1042."
doi: 10.1080/02602938.2021.1991273
axe: [P6]
type_etude: analyse de données réelles (test de raisonnement quantitatif, 401 candidats) et simulation fondée sur deux examens universitaires (527 étudiants)
public: candidats volontaires à un test de raisonnement quantitatif ; étudiants de 1re année de psychologie (Pays-Bas)
lecture: texte complet, 09/12/2026 (publié en ligne en 2021, numéro de 2022)
regles:
  - outil: QuizForge
    regle: "dans un test Moodle chronométré dont l'ordre des questions est tiré au hasard, garder en fin de test, dans le même ordre pour tous, environ un quart des questions, en y plaçant les plus longues à traiter"
    niveau: C
    transferabilite: forte
    note: "simulation fondée sur des QCM ; l'heuristique du quart est une recommandation des auteurs (p. 1039)"
  - outil: DiagForge
    regle: "pour un test Moodle chronométré, repérer la contrainte de temps : part des copies qui n'atteignent pas la fin, et écart de réussite entre le début et la fin du test chez les étudiants qui utilisent presque tout le temps"
    niveau: C
    transferabilite: forte
---

# Ordre des questions et manque de temps : un risque d'iniquité (Becker et al., 2021)

Becker, B., van Rijn, P., Molenaar, D. et Debeer, D. (2022). Item order and speededness: Implications for test fairness in higher educational high-stakes testing. *Assessment & Evaluation in Higher Education*, 47(7), 1030-1042. [DOI](https://doi.org/10.1080/02602938.2021.1991273)

**En une phrase.** Quand un examen est un peu court en temps et que l'ordre des questions varie d'une copie à l'autre, l'étudiant lent perd plus ou moins de points selon que les questions qu'il n'atteint pas sont faciles ou difficiles ; fixer en fin d'examen les mêmes questions longues pour tous réduit presque entièrement cet écart.

## La source

| | |
| --- | --- |
| **Équipe** | Université Humboldt de Berlin (Becker), ETS Global à Amsterdam (van Rijn), université d'Amsterdam (Molenaar), KU Leuven (Debeer) ; psychométrie. |
| **Nature** | Académique et organisme de tests ; pas de conflit déclaré (p. 1040). |
| **Support** | *Assessment & Evaluation in Higher Education* (Taylor & Francis). |
| **Audience** | 15 citations (OpenAlex, 09/12/2026). |
| **Reproductibilité** | Bonne : code R de la simulation et compléments en ligne (OSF) ; données de l'exemple non publiques. |

## Ce que fait l'étude

- **Cadre** (p. 1032-1035) : modèle conjoint de la réussite (Rasch) et du temps de réponse (lognormal) ; un étudiant pressé omet, accélère en se trompant davantage, ou n'atteint pas la fin ; dans tous les cas, des points perdus.
- **Exemple réel** (p. 1035-1036) : 20 QCM en 35 minutes, ordre aléatoire, 401 candidats.
- **Simulation** (p. 1036-1037) : pour les sept candidats les plus lents, scores selon quatre ordres extrêmes (court-long, long-court, facile-difficile, difficile-facile).
- **Simulation fondée sur deux examens** (p. 1037-1038) : 40 questions en 40 minutes, deux formes ; 0, 5 ou 10 questions fixées en fin, choisies au hasard ou parmi les plus longues ; 1000 répétitions.

## Résultats

- **Exemple réel** (p. 1035) : 5 % des candidats n'atteignent pas la fin ; 31,7 % utilisent plus de 30 minutes ; chez eux, les 15 premières questions sont mieux réussies que les 5 dernières (écart de 6,4 points de pourcentage, p = 0,009), pas chez les autres.
- **Ordres extrêmes** (tableau 2, p. 1037) : un même candidat obtient de 3 à 8 sur 20 selon l'ordre ; écart moyen supérieur à 2,5 points pour les sept candidats sur 100 répétitions (p. 1036).
- **Questions fixées en fin** (tableau 3, p. 1038) : écart moyen entre formes de 0,90 point sans mesure, 0,19 avec les 10 questions les plus longues fixées en fin ; le nombre de questions fixées compte plus que la qualité de la prévision de leur durée.
- **Recommandation** (p. 1039) : fixer environ le quart final ; une seule question très longue peut suffire si elle occupe à elle seule un quart du temps.

## Avis critique

**Apport.** L'article relie deux pratiques courantes, l'ordre aléatoire des questions contre la fraude et la limite de temps commune, et montre comment elles peuvent ensemble rendre deux formes du même test inégales. La parade proposée est simple à appliquer dans un quiz Moodle.

**Réserves**
1. **Importante** — Les écarts chiffrés viennent de simulations sous un modèle (vitesse constante) ; les ordres extrêmes du tableau 2 sont choisis pour être les plus inéquitables possible.
2. **Importante** — QCM uniquement ; pour un écrit à exercices longs dans un ordre fixe, le problème se pose autrement (place de l'exercice le plus long).
3. **Mineure** — L'exemple réel porte sur des volontaires dont l'épreuve ne comptait pas.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Sous contrainte de temps, l'ordre des questions change le score des étudiants lents | C | Données réelles et simulations cohérentes |
| Fixer les questions longues en fin supprime presque tout l'écart | C | Simulation seulement |

**Transférabilité** : forte pour les quiz Moodle chronométrés à ordre aléatoire ; moyenne pour l'écrit.

**Pour conclure, il faudrait** comparer, sur un quiz Moodle chronométré, la réussite aux questions selon leur position chez les étudiants qui finissent tard, avant et après avoir fixé en fin les questions les plus longues.

## Pour Forge

- **QuizForge** : quart final fixe, questions les plus longues en fin (niveau C).
- **DiagForge** : repérage de la contrainte de temps dans les tests Moodle (niveau C).
- Renvois : [Lu et Sireci (2007)](lu2007.md).
