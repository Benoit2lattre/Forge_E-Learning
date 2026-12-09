---
cle: botturi2006
reference: "Botturi, L. (2006). E2ML: A visual language for the design of instruction. Educational Technology Research and Development, 54(3), 265-293."
doi: 10.1007/s11423-006-8807-x
axe: [J1, J4]
type_etude: article conceptuel (définition d'un langage visuel de conception, illustrée sur un cours) ; résumé d'une évaluation antérieure par 12 concepteurs (focus groups et entretiens), publiée ailleurs
public: concepteurs pédagogiques et équipes de projets e-learning du supérieur ; exemple d'un cours de communication institutionnelle en 3e année
lecture: texte complet, 25/11/2026
regles:
  - outil: TrameForge
    regle: "décrire chaque élément par une fiche à champs fixes : type (apprentissage ou accompagnement), rôles, prérequis, résultat attendu, ce qui entre et ce qui sort, objectifs visés (par leur étiquette), lieu ou outil"
    niveau: D
    transferabilite: forte
    note: "proposé par l'auteur, non testé ; rejoint les champs fixes préférés chez Zalavra et al. (2022)"
  - outil: TrameForge
    regle: "tenir une table des objectifs (étiquette, énoncé, mode d'évaluation, importance) et signaler tout objectif qu'aucun élément ne vise et toute case vide"
    niveau: D
    transferabilite: forte
    note: "les cases vides servent de rappel des décisions à prendre (p. 270) ; utilité perçue par 12 concepteurs pour garder la cohérence objectifs-activités"
  - outil: CapsuleForge
    regle: "séparer les dépendances entre éléments (prérequis, production réutilisée) de l'ordre de parcours, et vérifier avant export que tout prérequis déclaré précède l'élément dans chaque parcours"
    niveau: D
    transferabilite: forte
    note: "l'auteur pose la règle (p. 281-282) sans la faire vérifier par un programme"
  - outil: CapsuleForge
    regle: "limiter les branchements du langage de scénario à une liste courte et nommée (condition, option, au moins X parmi N, parallèle, ordre libre), chacun refermé par une jonction explicite"
    niveau: D
    transferabilite: forte
    note: "à croiser avec van der Aalst et al. (2011) : chaque type ajouté complique la vérification"
  - outil: TrameForge
    regle: "marquer les éléments facultatifs par un signe visuel unique (bordure pointillée) sans changer leur forme"
    niveau: D
    transferabilite: forte
---

# E2ML, un langage visuel pour concevoir un enseignement (Botturi, 2006)

Botturi, L. (2006). E2ML: A visual language for the design of instruction. *Educational Technology Research and Development*, 54(3), 265-293. [DOI](https://doi.org/10.1007/s11423-006-8807-x)

**En une phrase.** L'article définit E2ML, un langage visuel qui décrit un cours en trois ensembles de documents (table des objectifs, fiches d'action, vues d'ensemble en dépendances et en flux d'activités) pour faciliter la communication dans une équipe de conception ; il n'apporte pas de données propres : l'évaluation citée (12 concepteurs, avis après une présentation) est publiée ailleurs.

## La source

| | |
| --- | --- |
| **Équipe** | Un auteur, laboratoires NewMinE et eLab de l'université de Lugano (Suisse) ; conception pédagogique pour le Swiss Virtual Campus (p. 287, 290). |
| **Nature** | Académique ; pas de financement ni de conflit d'intérêts déclarés ; l'auteur présente et évalue son propre langage (évaluation dans Botturi, 2005, non lu). |
| **Support** | *Educational Technology Research and Development* (AECT, Springer). |
| **Audience** | 66 citations (OpenAlex, 25/11/2026). |
| **Reproductibilité** | Sans objet pour la partie conceptuelle : le langage est entièrement décrit (tableaux 1 et 3, légendes des figures 5 et 6), on peut le réutiliser. L'évaluation n'est résumée qu'en un paragraphe, sans instrument ni chiffres : elle ne se vérifie pas ici. |

## Ce que propose l'article

- **Problème** (p. 266-267) : la conception de cours se fait en équipes pluridisciplinaires ; le cahier des charges est un texte libre ; la qualité se contrôle tard ; après diffusion, il ne reste que les supports, ce qui complique la reprise. L'auteur demande une description standard, un contrôle partiel dès la conception et une documentation pour la réutilisation.
- **Objectifs** (p. 269-272) : table des objectifs (étiquette, énoncé du point de vue de l'apprenant, public, demandeur, approche, évaluation, importance sur 5 ; tableaux 1 et 2) et cartographie visuelle (taxonomie de Bloom révisée, matrice de Merrill). Les cases vides rappellent les décisions à prendre ; la table donne une vue de cohérence (p. 270).
- **Fiches d'action** (p. 273-277) : l'action est l'unité minimale ; elle a un type (apprentissage ou accompagnement), des rôles, un état initial (prérequis, préconditions, entrées), un état final (résultats attendus, effets de bord, productions), une procédure, un lieu, des outils, et des renvois aux objectifs (avec des valeurs prédéfinies : prérequis, transfert, évaluation, information, motivation ; tableau 3). Les actions facultatives ont une bordure pointillée (p. 276-277).
- **Vues d'ensemble** (p. 277-282) :
  - *dépendances*, analogues à un PERT (diagramme de planification des tâches) : prérequis d'apprentissage, production réutilisée, inclusion ; actions groupées en « pistes » (cours, activités en ligne, discussions) ;
  - *flux d'activités*, analogue à un organigramme, sur une grille de temps éventuelle, avec cinq branchements : condition (IF), option (OPTION), sélection (AT LEAST X [MAX Y]), parallèle (ALL) et ordre libre (boîte à coins arrondis), et une seule jonction générique (disque plein).
  - Le flux doit respecter les dépendances (p. 281-282).
- **Sources** (p. 282-283) : organigrammes, PERT, motifs de flux de workflow (Kiepuszewski, ter Hofstede et van der Aalst, 2002), UML (langage de modélisation unifié), ingénierie des exigences.
- **Coût annoncé** (p. 287-288) : deux jours de formation pour un concepteur expérimenté, environ le double pour un novice ; croquis à main levée en réunion puis environ une heure de mise au propre ; une à deux heures par unité pour une version numérique. Une version avancée, conforme à IMS LD, se traduirait en XML (p. 288).

## Résultats

- **Évaluation citée** (Botturi, 2005, résumée p. 283-284) : 12 concepteurs de cours d'universités canadiennes et américaines, focus groups et entretiens après une présentation et des études de cas. Tous jugent E2ML potentiellement utile, surtout pour garder la cohérence entre objectifs et activités (« ils discutent les objectifs puis les oublient dans la planification ») ; confiance moyenne pour suivre l'avancement ; confiance faible pour produire les supports, jugé « trop haut niveau ».
- Aucune mesure d'usage, de temps ou de qualité n'est rapportée.

## Avis critique

**Apport.** Un langage complet et bien défini, dont plusieurs choix se transposent directement à TrameForge : fiche d'élément à champs fixes, renvoi explicite aux objectifs, séparation entre dépendances et ordre de parcours, liste fermée de branchements nommés avec jonction. L'article relie lui-même le flux d'activités aux motifs de workflow, ce qui fait le pont avec la vérification des parcours (J4).

**Points forts**
- Définitions précises (tableaux 1 et 3) et exemple complet sur un cours réel.
- Idée vérifiable : un flux d'activités doit respecter le graphe de dépendances.
- Coûts d'apprentissage et d'usage annoncés, même sans données.

**Réserves**
1. **Majeure** — Aucune preuve dans l'article : l'évaluation est résumée en un paragraphe, sans questions posées ni chiffres, et ne porte que sur des avis après une présentation, pas sur un usage.
2. **Importante** — L'auteur est seul à concevoir, illustrer et évaluer son langage.
3. **Importante** — Un seul exemple (un cours de communication institutionnelle) ; les coûts annoncés viennent de « l'expérience » sans relevé (p. 287).
4. **Mineure** — Incohérence p. 279-280 : le texte invite à noter la dépendance entre « Discussion 1 et Lecture 2 », puis explique que « Lecture 2 dépend du résultat de Discussion 2 ».

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Un langage visuel améliore la communication et la cohérence de la conception | D | Avis de 12 concepteurs après présentation, résumés sans données |
| Le flux d'activités doit respecter les dépendances | D | Règle de conception posée, ni vérifiée ni testée |
| Deux jours suffisent pour qu'un concepteur expérimenté maîtrise E2ML | D | Expérience de l'auteur, sans relevé |

**Transférabilité** : forte pour la structure du langage (indépendante de la discipline) ; faible pour l'usage en équipe, Forge visant un enseignant seul.

**Pour conclure, il faudrait** suivre la proposition de l'auteur (p. 289) : donner à un collègue deux capsules à reprendre, l'une avec ses seuls fichiers, l'autre avec son scénario dans l'éditeur, et mesurer le temps et les erreurs de reprise.

## Pour Forge

- **TrameForge** : fiche d'élément à champs fixes (niveau D) ; table des objectifs qui signale objectifs orphelins et cases vides (niveau D) ; facultatif marqué par une bordure pointillée (niveau D).
- **CapsuleForge** : dépendances distinctes de l'ordre, vérifiées avant export (niveau D) ; branchements en liste courte avec jonction explicite (niveau D). Le YAML des capsules n'a aujourd'hui ni sélection « au moins X parmi N » ni parallèle : les ajouter compliquerait la vérification ([van der Aalst et al., 2011](vanderaalst2011.md)).
- E2ML est l'un des trois langages notés par [Figl et al. (2010)](figl2010.md) ; ses fiches d'action rejoignent les champs fixes de [Zalavra et al. (2022)](zalavra2022.md).
