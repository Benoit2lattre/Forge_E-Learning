---
cle: muratet2022
reference: "Muratet, M., Yessad, A., & Carron, T. (2022). How to assist designers to model learning games with Petri nets? In FDG '22: Proceedings of the 17th International Conference on the Foundations of Digital Games (10 p.). ACM."
doi: 10.1145/3555858.3555937
axe: [J4]
type_etude: rapport de conception (actes de conférence) d'un langage dédié et d'un module Unity qui assemblent des réseaux de Petri à partir de petits patrons, avec une étude de cas descriptive (un développeur, un jeu)
public: un développeur de jeu (non expert des réseaux de Petri) modélisant les 17 énigmes d'un jeu d'évasion pédagogique (E-LearningScape, sur la pédagogie, l'accessibilité ou l'informatique) ; pas d'enseignants ni d'apprenants dans l'étude
lecture: texte complet (version auteur HAL), 25/11/2026
regles:
  - outil: TrameForge
    regle: "faire déclarer les conditions d'accès sous forme simple (« l'élément X requiert Y ET Z », « Y OU Z ») et générer automatiquement le modèle formel qui sert à la vérification ; ne jamais demander de dessiner ce modèle"
    niveau: D
    transferabilite: moyenne
    note: "un seul développeur, un seul jeu ; il a préféré corriger par les conditions plutôt que dans le modèle généré"
  - outil: CapsuleForge
    regle: "construire le modèle de parcours à partir d'un petit catalogue de patrons réutilisables (élément à faire une fois, question juste ou fausse, choix exclusif, compteur)"
    niveau: D
    transferabilite: moyenne
    note: "8 patrons ont suffi pour 23 réseaux (297 places, 231 transitions)"
  - outil: TrameForge
    regle: "découper le modèle en un graphe d'enchaînement des sections et un graphe par section, pour que la vérification reste calculable et lisible"
    niveau: D
    transferabilite: forte
    note: "le jeu entier en un seul réseau était trop long à analyser et trop difficile à contrôler pour le développeur"
  - outil: TrameForge
    regle: "garder une simulation pas à pas du parcours généré en plus des contrôles automatiques"
    niveau: D
    transferabilite: forte
    note: "le développeur a contrôlé ses modèles par simulation ; une erreur de modélisation est restée dans un exemple publié"
---

# Aider les concepteurs à modéliser un jeu pédagogique par réseaux de Petri (Muratet et al., 2022)

Muratet, M., Yessad, A., & Carron, T. (2022). How to assist designers to model learning games with Petri nets? In *FDG '22: Proceedings of the 17th International Conference on the Foundations of Digital Games* (10 p.). ACM. [DOI](https://doi.org/10.1145/3555858.3555937) ; version auteur : [hal-03710508](https://hal.science/hal-03710508)

**En une phrase.** Au lieu de dessiner un réseau de Petri complet, le concepteur associe de petits réseaux types (« activable », « à faire une fois », « question »…) aux objets du jeu et déclare des liens entre eux (« requiert au moins », « requiert moins de », « consomme », « produit », combinés par ET et OU) ; un module Unity assemble le réseau complet, que l'on contrôle ensuite par simulation dans un éditeur classique (Tina) ; un développeur a ainsi modélisé les 17 énigmes d'un jeu d'évasion pédagogique en 23 réseaux construits à partir de 8 patrons.

La version lue (dépôt HAL) n'a pas de numéros de page : les renvois se font aux sections (« § 5.2 »).

## La source

| | |
| --- | --- |
| **Équipe** | LIP6 (Sorbonne Université, CNRS), équipe MOCAH (dépôts GitHub « Mocahteam »), avec l'INSHEA et l'université Savoie Mont Blanc ; travaux sur les réseaux de Petri pour l'analyse des traces de jeux sérieux depuis 2010 (Yessad et al., 2010 ; Muratet et al., 2016). |
| **Nature** | Académique ; les auteurs évaluent leur propre outil sur un jeu de leur équipe ; financement non déclaré ; pas de déclaration de conflit d'intérêts. |
| **Support** | Actes de la conférence *Foundations of Digital Games* 2022 (ACM), article de 10 pages ; relecture de conférence. |
| **Audience** | 7 citations (OpenAlex, 25/11/2026). |
| **Reproductibilité** | Bonne pour les artefacts : module de suivi (projet FYFY), jeu et réseaux complets au format PNML publiés sur GitHub (§ 4.2, § 5.1, non ouverts pendant la lecture) ; l'étude de cas elle-même n'est qu'un récit. La démarche se refait ; il n'y a pas de mesure à vérifier. |

## Ce que fait l'étude

- **Contexte** (§ 1) : un cadre antérieur des auteurs compare les actions d'un joueur à un réseau de Petri filtré par les solutions d'un expert, pour produire des retours adaptés. Construire à la main le réseau complet du jeu demande de maîtriser le formalisme et peut atteindre plusieurs centaines de places et transitions.
- **Formalisme** (§ 2) : places (états des objets), transitions (actions du joueur), arcs pondérés, arcs inhibiteurs ; le graphe de couverture permet de répondre à « la fin est-elle encore atteignable ? » et « le joueur est-il bloqué ? ».
- **Contribution** (§ 4) : un catalogue de petits réseaux génériques (activable, ramassable, compteur d'activations, choix exclusif, action unique…) ; un langage dédié où un lien relie une action d'un objet à un état d'un autre objet par un verbe (REQUIRE AT LEAST, REQUIRE LESS THAN, GET, PRODUCE) et un poids, les liens étant combinés par une expression ET / OU ; l'outil traduit ces expressions en arcs et duplique l'action pour chaque branche OU (fig. 6). Exemple : une porte gelée qui s'ouvre si la chaudière est allumée ET la clé en main (fig. 7).
- **Étude de cas** (§ 5) : E-LearningScape, jeu d'évasion numérique open source (équipes de 2 à 5 joueurs, 17 énigmes, plus de 40 objets) ; le développeur du jeu, qui maîtrise Unity et connaît le principe des réseaux de Petri sans en être expert, modélise les énigmes avec le module et l'éditeur Tina.

## Résultats

| Élément | Résultat | Section |
| --- | --- | --- |
| Taille du modèle | 23 réseaux complets, 297 places, 231 transitions, 558 arcs | § 5.1 |
| Patrons utilisés | 8 petits réseaux : 4 du catalogue (activable, compteur d'activations, choix exclusif, action unique) et 4 créés par le développeur dans Tina (activable avec compteur, réponse à une question, place seule, transition seule) | § 5.1, fig. 10 |
| Découpage | un réseau par énigme (deux pour 5 énigmes) et un « super-réseau » qui enchaîne les énigmes ; le jeu en un seul réseau aurait demandé un graphe de couverture trop long à calculer et un modèle trop difficile à contrôler | § 5.1-5.2 |
| Façon de travailler | aller-retour entre le module Unity (construction) et Tina (visualisation, simulation) ; les incohérences sont corrigées dans les liens ET / OU, pas dans le réseau généré | § 5.2 |
| Erreur relevée par les auteurs | dans le mécanisme de validation des quatre dernières énigmes, une condition manque (le choix d'un champ peut se rouvrir après une bonne réponse) ; sans effet ici car l'énigme validée est enregistrée dans le super-réseau | § 5.2, fig. 13 |
| Limites de l'outil | objets créés en cours de partie ; contraintes d'intervalle (état compris entre deux valeurs) | § 5.2 |

- Les auteurs concluent que l'outil « aide » le développeur à construire le réseau, l'éditeur classique restant utile pour visualiser, vérifier et valider (§ 6). L'efficacité des retours aux joueurs n'est pas encore évaluée.

## Avis critique

**Apport.** L'article montre une façon concrète de rendre un modèle vérifiable accessible à quelqu'un qui ne maîtrise pas le formalisme : on déclare des conditions avec un petit vocabulaire (requiert, consomme, produit, ET, OU), l'outil génère le modèle formel, et on découpe ce modèle en niveaux (enchaînement des blocs, puis contenu de chaque bloc). C'est exactement la position de TrameForge vis-à-vis du YAML de CapsuleForge et de la vérification de parcours.

**Points forts**
- Langage petit et défini précisément (grammaire des expressions, traduction de chaque verbe en type d'arc).
- Cas réel de taille non triviale, avec chiffres de taille et artefacts publiés.
- Les auteurs montrent eux-mêmes une erreur restée dans un modèle et les limites de leur langage.

**Réserves**
1. **Majeure** — L'hypothèse (patrons et langage dédié aident à modéliser) n'est pas testée : un seul utilisateur, développeur du jeu et proche de l'équipe, aucune mesure (temps, erreurs, difficultés), aucune comparaison avec une construction directe dans Tina. Le résultat est une preuve de faisabilité.
2. **Importante** — Les utilisateurs visés sont des développeurs de jeux, pas des enseignants ; le langage demande encore de choisir des transitions et des places dans de petits réseaux, et l'éditeur de réseaux reste nécessaire pour contrôler le résultat.
3. **Importante** — L'erreur relevée en § 5.2 montre qu'une modélisation par conditions locales peut rester fausse sans que l'outil le signale : la génération automatique ne dispense pas de vérifier le modèle obtenu.
4. **Mineure** — Actes de conférence, relecture plus légère qu'une revue ; l'ordre des auteurs dans le fichier .bib de l'axe (Muratet, Carron, Yessad) diffère de celui de l'article (Muratet, Yessad, Carron).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Un petit catalogue de patrons suffit à modéliser un jeu de 17 énigmes | D | Un seul cas, décrit par les auteurs |
| Déclarer des conditions ET / OU est plus facile que dessiner le réseau | D | Préférence d'un seul développeur, non mesurée |
| Découper le modèle en niveaux le rend calculable et contrôlable | D | Constat sur un cas ; cohérent avec la théorie de la vérification |

**Transférabilité** : moyenne. Un scénario de capsule (sections, prérequis, annexes, questions) est beaucoup plus simple qu'un jeu d'évasion, ce qui joue en faveur de l'approche ; mais les utilisateurs de Forge sont des enseignants, et aucun n'a été observé ici.

**Pour conclure, il faudrait** faire déclarer à quelques collègues les conditions d'accès d'une capsule à branchements (sections, prérequis, annexes) avec des phrases « requiert … ET / OU … », générer le graphe, lancer la vérification de parcours, et compter les erreurs de parcours introduites, détectées et corrigées, en comparaison avec une écriture directe du YAML.

## Pour Forge

- **TrameForge** : conditions d'accès déclarées en langage simple (« requiert », ET, OU) et modèle de vérification généré automatiquement (niveau D) ; découpage en graphe des sections et graphes internes (niveau D) ; simulation pas à pas en plus de la vérification automatique (niveau D).
- **CapsuleForge** : petit catalogue de patrons pour les éléments du YAML (section à faire une fois, question juste ou fausse, choix exclusif entre parcours, compteur de tentatives) (niveau D).
- Les propriétés à vérifier sur le modèle généré sont celles de [van der Aalst et al. (2011)](vanderaalst2011.md) : pouvoir toujours terminer, terminer proprement, aucun élément mort ; les arcs inhibiteurs utilisés ici sont un ajout au modèle de base, du même ordre que la priorité qui, d'après cette fiche, peut rendre la vérification générale impossible : raison de plus pour garder un langage de scénario simple. À lire avec [Yessad et al. (2013)](yessad2013.md) : décrire chaque activité par ses prérequis et ses acquis, et classer les propriétés à vérifier (toujours vrai, atteignable, d'ordre).
