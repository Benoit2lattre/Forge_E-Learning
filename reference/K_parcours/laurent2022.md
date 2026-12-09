---
cle: laurent2022
reference: "Laurent, M., Monnier, S., Huguenin, A., Monaco, P.-B., & Jaccard, D. (2022). Design principles for serious games authoring tool. International Journal of Serious Games, 9(4), 63-87."
doi: 10.17083/ijsg.v9i4.458
axe: [K4]
type_etude: rapport de conception (recherche pragmatique) ; dix principes mis en œuvre dans l'outil libre des auteurs (WEGAS), puis observation qualitative de 12 cas d'usage (2012-2020), sans mesure d'utilisabilité
public: "équipes de conception de jeux sérieux (informaticiens, enseignants et experts non informaticiens : juristes, infirmières, médecins, gestionnaires), formateurs et environ 22 700 joueurs, étudiants et participants à des formations"
lecture: texte complet, 25/11/2026
regles:
  - outil: TrameForge
    regle: "séparer le modèle (types d'éléments, logique, réservé à qui programme), le scénario (contenu rempli par l'enseignant) et la session diffusée, avec une vue restreinte par rôle"
    niveau: C
    transferabilite: moyenne
    note: "observé dans 12 cas par les auteurs de l'outil ; un membre de l'équipe WEGAS dans chaque équipe de modélisation ; aucune mesure d'utilisabilité"
  - outil: TrameForge
    regle: "fournir des composants composites paramétrables et réutilisables (question, dialogue, machine à états) plutôt que des blocs élémentaires seuls"
    niveau: D
    transferabilite: forte
    note: "réutilisation observée d'un jeu à l'autre (tableau 2, p. 80) ; gain de coût supposé, non mesuré (p. 83)"
  - outil: TrameForge
    regle: "aperçu jouable toujours à jour, état des variables visible et modifiable pendant le test, recherche de toutes les occurrences d'une variable"
    niveau: D
    transferabilite: forte
  - outil: CapsuleForge
    regle: "diffuser une copie figée et versionnée du scénario, pour qu'une correction ultérieure ne modifie pas une session en cours ; prévoir un export JSON"
    niveau: D
    transferabilite: forte
    note: "principe P10 (p. 71, 76), sans évaluation"
---

# Principes de conception d'un outil auteur de jeux sérieux (Laurent et al., 2022)

Laurent, M., Monnier, S., Huguenin, A., Monaco, P.-B., & Jaccard, D. (2022). Design principles for serious games authoring tool. *International Journal of Serious Games*, 9(4), 63-87. [DOI](https://doi.org/10.17083/ijsg.v9i4.458)

**En une phrase.** Dix principes (indépendance vis-à-vis de la plateforme, tout le cycle de vie, collaboration, composants de base, composants composites, vues par rôle, aide à l'édition, réutilisation, composants génériques tirés de l'usage, robustesse en production) ont été mis en œuvre dans l'outil des auteurs, WEGAS, puis observés dans 12 jeux développés depuis 2012 : des enseignants et experts non informaticiens ont pu écrire des scénarios dans des vues simplifiées, mais aucune mesure d'utilisabilité n'a été faite.

## La source

| | |
| --- | --- |
| **Équipe** | Media Engineering Institute, Haute école spécialisée de Suisse occidentale (HES-SO) ; l'équipe développe WEGAS et a conduit les jeux décrits (références 33 à 42, le plus souvent avec D. Jaccard). |
| **Nature** | Académique ; projet co.LAB, Fonds national suisse, PNR 77 (p. 83) ; aucun conflit d'intérêts déclaré ; les auteurs évaluent leur propre outil. |
| **Support** | *International Journal of Serious Games* (Serious Games Society), accès ouvert. |
| **Audience** | 16 citations (OpenAlex, 25/11/2026). |
| **Reproductibilité** | Moyenne pour l'outil (WEGAS est libre, p. 71), faible pour l'évaluation : observations qualitatives des auteurs, interprétations « confirmées par au moins deux autres auteurs » (p. 67), sans grille ni données publiées. L'évaluation ne se refait pas ; les principes se vérifient sur l'outil. |

## Ce que fait l'étude

- **Question** (p. 66) : quels principes pour un outil auteur à la fois puissant (C1 : variété de jeux et de domaines), utilisable (C2 : par des profils variés, sur tout le cycle de vie) et à composants réutilisables (C3) ?
- **Méthode** (p. 66-67) : paradigme pragmatique ; catégorisation des utilisateurs ; principes tirés de la littérature et des besoins ; hypothèses H1 (les principes peuvent coexister dans un outil) et H2 (l'outil aura C1, C2 et C3) ; test par la réalisation de l'outil et par des cas d'usage choisis pour leur variété, leur équipe mixte et leur usage réel en formation.
- **Rôles** (p. 67-69, figure 1) : modélisateur (structure, logique, code ; jours ou semaines de prise en main), scénariste (contenu et logique narrative ; de quelques heures à quelques jours), formateur (sessions, tableau de bord ; quelques heures au plus), joueur.
- **Cas d'usage** (tableau 1, p. 77) : 12 jeux de 2012 à 2020 (gestion de projet, scène de crime, pensée informatique, tests psychologiques, évaluation clinique, droit des sociétés, soins en oncologie, énergie, chasse au trésor mobile, triage aux urgences, ingénierie des médias, droits des patients) ; 1 à 5 modélisateurs, 2 à 10 scénaristes, 1 à 50 formateurs, 100 à 15 000 joueurs par jeu (22 680 au total [décompte]).

## Résultats

- **Mise en œuvre** (p. 71-76) : accès par rôle, avec un espace par rôle ; édition simultanée avec aperçu commun et messagerie ; composants de base (données, affichage, logique) avec une portée joueur, équipe ou partie ; composants composites (vignette de patient, liste de questions, machine à états) ; vues restreintes pour les scénaristes (figures 7 et 10) et pour les traducteurs (figure 11) ; aperçu jouable avec état des variables modifiable ; recherche de toutes les occurrences d'une variable ; versions intermédiaires, export PDF et JSON ; copie automatique du scénario à la création d'une session.
- **Usage** (p. 77-80) : genres variés, dont des « récits et histoires à embranchements » ; dans tous les cas, des scénaristes sans compétence informatique (juristes, infirmières, gestionnaires) ont saisi le contenu dans des vues simplifiées ; certains ont ensuite créé seuls de nouveaux scénarios après une brève instruction (p. 82) ; composants réutilisés d'un jeu à l'autre (tableau 2, p. 80).
- **Constat inattendu** (p. 82) : les mêmes composants servent à la puissance (modèles de jeu), à l'utilisabilité (vues des scénaristes) et à la réutilisation (tableaux de bord), au lieu de s'opposer.

## Avis critique

**Apport.** L'article donne une architecture claire pour un éditeur partagé entre qui programme et des enseignants qui écrivent : séparer modèle, scénario et session, et construire les vues simplifiées avec les mêmes composants que le reste. C'est la situation de TrameForge, où l'outil définit les types d'éléments et l'enseignant remplit le contenu.

**Points forts**
- Douze cas réels sur près de dix ans, avec des publics et des disciplines variés.
- Principes précis et vérifiables sur un outil libre.
- Limites énoncées clairement (p. 83).

**Réserves**
1. **Majeure** — Aucune mesure : ni utilisabilité (pas d'échelle SUS (*System Usability Scale*) ni de tâches chronométrées), ni coût, ni temps de développement ; les auteurs le disent (p. 83). « Utilisable » et « réutilisable » reposent sur des observations des auteurs.
2. **Majeure** — Les auteurs évaluent leur propre outil, et un membre de l'équipe WEGAS faisait partie de chaque équipe de modélisation (p. 83) : on ne sait pas si un autre établissement pourrait créer des modèles sans eux.
3. **Importante** — Les cas d'usage sont décrits après coup (2012-2020) alors que les principes sont présentés comme des hypothèses à tester ; les principes ont pu être tirés de ces cas plutôt que testés par eux.
4. **Mineure** — Les nombres d'utilisateurs sont dits approximatifs (p. 76) ; dans H2, C1 est qualifié d'« utilisable » et C2 de « puissant » (p. 67), à l'inverse des définitions de la p. 66.
5. **Mineure** — Rien sur l'apprentissage des joueurs : l'article porte sur l'outil, pas sur l'effet des jeux.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Les dix principes peuvent coexister dans un même outil | C | Montré par une réalisation (WEGAS) |
| Des vues restreintes permettent à des non-informaticiens d'écrire le contenu | C | Observé dans 12 cas, par les auteurs, sans mesure |
| Puissance et utilisabilité ne s'opposent pas si l'on sépare les rôles | D | Interprétation, sans comparaison avec un autre outil |
| La réutilisation de composants réduit les coûts | D | Supposé, non mesuré (p. 83) |

**Transférabilité** : moyenne. Jeux sérieux complets (simulations, jeu en équipe) plutôt que capsules de cours ; mais le partage des rôles entre qui programme et qui écrit le contenu est celui de Forge.

**Pour conclure, il faudrait** faire réaliser à quelques collègues de mécanique, sans aide, un petit scénario à embranchements dans TrameForge (vue enseignant), en mesurant temps, erreurs et score SUS, contre la même tâche dans ActivePresenter ou H5P Branching Scenario.

## Pour Forge

- **TrameForge** : séparation modèle / scénario / session et vue restreinte par rôle (niveau C) ; composants composites paramétrables, dont une machine à états pour les embranchements (niveau D) ; aperçu jouable à jour, état des variables visible, recherche des occurrences d'une variable (niveau D).
- **CapsuleForge** (diffusion) : copie figée et versionnée du scénario pour chaque diffusion, export JSON (niveau D).
- Voir [Dagnino et al. (2018)](../J_scenarios/dagnino2018.md) (partir d'un scénario existant, aller-retour entre scénario et diffusion) et le sous-axe K4 de la [page d'axe](README.md).
