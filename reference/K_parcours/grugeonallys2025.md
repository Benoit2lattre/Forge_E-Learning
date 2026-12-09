---
cle: grugeonallys2025
reference: "Grugeon-Allys, B., Lesnes, E., Jolivet, S., & Vandebrouck, F. (2025). Apports de modèles didactiques pour concevoir des parcours adaptatifs dans un environnement numérique. Colloque Espace mathématique francophone (EMF 2025), Montréal, 855-864. HAL hal-05426323."
doi: ""
axe: [K3, J2]
type_etude: "article de conception (modèles didactiques d'une plateforme d'exercices adaptative), sans données d'élèves"
public: "élèves de collège (grades 7 à 9), algèbre et géométrie ; plateforme MindMath"
lecture: "texte complet, 02/12/2026"
regles:
  - outil: ExoForge
    regle: "décrire chaque famille d'exercices par un type de tâche (verbe d'action et objet) et des variables explicites : variables qui changent la technique attendue et variables qui changent la complexité ; un tirage ne fait varier que les valeurs à l'intérieur d'une famille"
    niveau: D
    transferabilite: forte
    note: "générateurs de types de tâches et variables de tâches (VtP, VtC) de MindMath ; modèle de conception, effet non mesuré"
  - outil: TrameForge
    regle: "pour un parcours, partir des tâches cibles de l'objectif, puis prévoir des tâches d'entrée résolubles avec l'ancienne technique et des tâches « pivot » qui obligent à passer à la technique visée"
    niveau: D
    transferabilite: moyenne
  - outil: DiagForge
    regle: "classer les réponses d'un étudiant non seulement juste ou faux mais selon la technique et la justification employées (ancienne, en construction, attendue), par domaine de savoir, pour en tirer un profil"
    niveau: D
    transferabilite: moyenne
    note: "modes de justification ; demande une analyse des réponses rédigées, difficile à automatiser hors QCM"
---

# Des modèles didactiques pour des parcours d'exercices adaptatifs (Grugeon-Allys et al., 2025)

Grugeon-Allys, B., Lesnes, E., Jolivet, S., & Vandebrouck, F. (2025). Apports de modèles didactiques pour concevoir des parcours adaptatifs dans un environnement numérique. *Colloque Espace mathématique francophone (EMF 2025)*, Montréal, 855-864. [HAL](https://hal.science/hal-05426323)

**En une phrase.** Des didacticiens des mathématiques décrivent les quatre modèles (du savoir, de l'élève, des tâches, des parcours) qui organisent les exercices et les rétroactions de la plateforme MindMath en algèbre et en géométrie au collège, en s'appuyant sur la théorie anthropologique du didactique.

## La source

| | |
| --- | --- |
| **Équipe** | Didactique des mathématiques (LDAR, Paris-Est Créteil, Rouen, Paris Cité ; Université de Genève), lignée du logiciel de diagnostic Pépite. |
| **Nature** | Projet MindMath, associant chercheurs et entreprises ; les auteurs décrivent leurs propres modèles. |
| **Support** | Actes du colloque EMF 2025 (10 pages), déposés sur HAL. |
| **Audience** | Non indexé sous ce titre et cette date dans OpenAlex (02/12/2026). |
| **Reproductibilité** | Moyenne pour les modèles (cadres nommés, exemples de générateurs et de familles de tâches) ; sans objet pour les résultats, absents. |

**Attention à la référence.** Le plan de téléchargement associait ce titre à l'article de *Recherches en didactique des mathématiques* (43(3), 283-323, 2023, Grugeon-Allys, Chenevotot-Quentin et Pilet). La communication EMF 2025 ci-dessus, d'autres auteurs, en est une version courte centrée sur MindMath : elle est lue ici sous la clé `grugeonallys2025`. L'article de 2023 a sa propre fiche : [grugeon2023](grugeon2023.md).

## Ce que fait l'étude

- **Savoir** (§ II.1, p. 856-857) : modèle praxéologique de référence par domaine ; en algèbre, deux praxéologies régionales (expressions, équations), chacune en quatre praxéologies locales (modélisation, représentation, preuve, calcul).
- **Élève** (§ II.2, p. 857-858) : « besoins d'apprentissage » = écart entre l'activité de l'élève et l'attendu ; pour chaque praxéologie locale, un mode de justification ancien, en construction ou attendu (tableau 1) ; le profil de l'élève est le quadruplet de ces modes (tableau 2, trois réponses d'élèves à une preuve de programme de calcul).
- **Tâches** (§ IV.1, p. 859-860) : générateur de types de tâches = [verbe d'action, objet ; variables] (cadre T4TEL) ; ajout de variables de tâches qui fixent la portée de la technique (VtP) et la complexité (VtC) ; une famille de tâches = un jeu de valeurs, les tâches d'une famille ne différant que par le tirage aléatoire.
- **Parcours** (§ IV.2, p. 860) : tâches cibles fixées par le programme ; avant elles, selon le mode de l'élève, tâches résolubles par l'ancienne technique puis tâches « pivot » ; après, tâches plus complexes pour l'élève déjà au mode attendu.
- **Géométrie** (§ V, p. 860-861) : même démarche pour la construction de figures (critères : type de construction, outils, raisonnement, validation, propriétés, structure déductive).
- **Perspectives** (§ VI, p. 862-863) : modèles coûteux et non entièrement prescriptifs ; combinaison d'une IA symbolique (modèles didactiques pour initialiser) et d'une IA apprenante pour décider des rétroactions.

## Résultats

Aucun résultat empirique : l'article présente des modèles et des exemples. Les auteurs affirment la « pertinence de l'approche » (§ VI) sans données d'usage ni d'apprentissage.

## Avis critique

**Apport.** Une formalisation précise de ce qu'ExoForge fait déjà de façon informelle : une famille d'exercices tirés au hasard, décrite par un type de tâche et des variables. La distinction entre variables qui changent la technique et variables qui changent la complexité est directement utilisable pour décrire les tirages d'ExoForge et la progression d'une fiche. Le « mode de justification » donne un modèle d'erreur plus riche que juste ou faux.

**Points forts**
- Cadres théoriques nommés et exemples concrets (équations du premier degré, triangles).
- Articulation explicite entre programme, savoir, élève, tâche et parcours.
- Limites reconnues (coût, simplification, non-prescription).

**Réserves**
1. **Majeure** — Pas de données : ni l'exactitude du classement des élèves en modes de justification, ni l'effet des parcours ne sont rapportés.
2. **Importante** — Le classement d'une réponse rédigée en mode de justification demande une analyse fine, que la plateforme fait sur des tâches très cadrées ; la transposition à des réponses ouvertes en mécanique n'est pas évidente.
3. **Importante** — Public de collège ; l'inversion d'expertise rend incertaine la transposition des parcours à des étudiants de L3.
4. **Mineure** — Erreur de référence dans le plan de téléchargement (voir plus haut).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Les variables de tâches permettent de générer des familles d'exercices homogènes | D | Modèle de conception, non évalué |
| Des parcours ancien → pivot → cible conviennent aux élèves au mode ancien | D | Hypothèse didactique, non testée ici |
| Les modes de justification décrivent l'état de l'élève | D | Exemples illustratifs (3 élèves) |

**Transférabilité** : moyenne. Le vocabulaire (type de tâche, variables, famille) se transpose bien aux exercices de mécanique ; les modes de justification dépendent de la discipline et sont à reconstruire.

**Pour conclure, il faudrait** décrire une fiche ExoForge réelle (par exemple calcul de contraintes dans une poutre) en familles de tâches avec leurs variables, puis vérifier sur les réponses d'une promotion que les familles ont bien des taux de réussite homogènes.

## Pour Forge

- **ExoForge** : types de tâches et variables explicites pour les tirages (niveau D).
- **TrameForge** : parcours ancien → pivot → cible, rejoint le parcours décidé pour la 0.4 (prérequis déclarés, saut après test réussi) sans adaptation calculée.
- **DiagForge** : profil par mode de justification (niveau D) ; voir aussi les erreurs types de l'axe C et `lesnescuisiniez2019` (P2, même équipe).
- Parcours adaptatifs : axe K ([scheiter2007](scheiter2007.md)).
