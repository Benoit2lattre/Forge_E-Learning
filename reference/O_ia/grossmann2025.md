---
cle: grossmann2025
reference: "Großmann, L., Koberstein-Schwarz, M., Krüger, D., & Krell, M. (2026). Lesson planning with ChatGPT for inquiry-based biology instruction – A(I) roll of the dice? International Journal of Science Education, 48(15), 2356-2375 (en ligne 2025)."
doi: 10.1080/09500693.2025.2567509
axe: [O1, O5]
type_etude: "étude exploratoire à méthodes mixtes d'artefacts générés : 60 plans de séance produits par ChatGPT-4o avec une même consigne (4 thèmes × 5 compétences × 3 tirages), notés avec une grille validée puis analysés qualitativement"
public: plans de séances de 45 min de biologie du secondaire (programme allemand) centrées sur la démarche scientifique ; pas d'élèves ni d'enseignants
lecture: texte complet, 26/11/2026
regles:
  - outil: skill de conception
    regle: "ne jamais présenter un plan généré comme fini : afficher une grille de relecture (alignement objectif-activités-évaluation, conceptions des étudiants, difficultés prévues) que l'enseignant remplit avant d'utiliser le plan"
    niveau: C
    transferabilite: forte
    note: "22 plans sur 60 sous 50 % du score maximal, 5 au-dessus de 75 % ; conceptions des élèves traitées dans 3 % des points possibles"
  - outil: skill de conception
    regle: "générer plusieurs versions d'une même séance et les faire comparer par l'enseignant (ou par une passe de critique automatique) plutôt que de garder le premier tirage"
    niveau: C
    transferabilite: forte
    note: "écarts jusqu'à 11-12 points sur 20 entre trois tirages de la même consigne"
  - outil: skill de conception
    regle: "vérifier en particulier que les activités générées servent bien l'objectif annoncé (ici une compétence de démarche) et pas seulement le contenu : le modèle produit des justifications convaincantes qui contredisent son propre plan"
    niveau: C
    transferabilite: moyenne
---

# Préparer une séance d'investigation avec ChatGPT : un coup de dés ? (Großmann et al., 2025)

Großmann, L., Koberstein-Schwarz, M., Krüger, D., & Krell, M. (2026). Lesson planning with ChatGPT for inquiry-based biology instruction – A(I) roll of the dice? *International Journal of Science Education*, 48(15), 2356-2375 (publié en ligne en 2025). [DOI](https://doi.org/10.1080/09500693.2025.2567509)

**En une phrase.** Avec une consigne soignée et identique, ChatGPT-4o produit des plans de séance de qualité très variable (de 1 à 17 points sur 20 ; écarts de 11 à 12 points entre trois tirages d'une même demande), bons sur l'exactitude et l'alignement des objectifs, faibles sur les conceptions des élèves et les difficultés prévisibles, et glissant souvent du travail sur la démarche scientifique vers le contenu.

## La source

| | |
| --- | --- |
| **Équipe** | Didactique de la biologie, Freie Universität Berlin (L. Großmann, D. Krüger) et IPN Kiel (M. Krell, M. Koberstein-Schwarz), spécialistes de la planification de séance et de la démarche d'investigation. |
| **Nature** | Académique ; financement non rapporté dans le texte lu ; la grille de notation est celle des auteurs (Großmann et Krüger, 2024). |
| **Support** | *International Journal of Science Education* (Taylor & Francis), accès ouvert. |
| **Audience** | 18 citations (OpenAlex, 26/11/2026). |
| **Reproductibilité** | Bonne : consigne complète publiée (tableau 1), grille et scores par critère (tableau 3) et par plan (tableau 4), exemples en annexe. La démarche se refait (avec un modèle qui a changé depuis) ; les chiffres se vérifient sur les tableaux. |

## Ce que fait l'étude

- **Consigne** (§ 3.1, tableau 1, p. 2360-2362) : rôle d'enseignant de biologie expérimenté ; cinq étapes suivant la conception à rebours (contexte et objectif opérationnel, déroulé, activités et fiches, justification, évaluation par un QCM et une question ouverte) ; sans exemple (zéro-shot), paramètres par défaut, en allemand.
- **Corpus** (§ 3.2, tableau 2) : 4 thèmes (cellule, génétique-évolution, biologie humaine, écologie) × 5 compétences du programme (microscope, observation, expérience, modélisation, nature des sciences) × 3 tirages sur des comptes et ordinateurs différents, mémoire désactivée ; 60 plans d'environ 10 pages.
- **Analyse** (§ 3.3) : grille de 10 critères notés 0-2 par deux coauteurs (accord κ = 0,77), puis analyse thématique.

## Résultats

- Critères (tableau 3, p. 2364), part des points possibles : exactitude 81 % ; indicateurs observables 79 % ; objectif aligné sur le programme 74 % ; ressources alignées sur l'objectif 59 % ; toutes les phases centrées sur la démarche 57 % ; difficultés anticipées 32 % ; conceptions des élèves 3 %.
- Scores totaux (tableau 4, p. 2365) : de 1 à 17 sur 20, moyenne 10,5 (3,7) ; 22 plans sous 50 %, 5 au-dessus de 75 % ; pas de différence significative entre thèmes ni entre compétences ; écarts de 11 à 12 points entre tirages d'une même combinaison (nature des sciences).
- Thèmes (§ 4.2) : confusion démarche / contenu (la sélection naturelle traitée comme « un modèle ») ; déroulé incohérent avec l'objectif (question de recherche donnée par l'enseignant, hypothèse formulée après l'expérience) alors que la justification affirme le contraire ; conceptions des élèves absentes ou superficielles ; choix dangereux (dissection de tissu humain au scalpel) ; mais aussi de bonnes idées (cahier de laboratoire, gabarits de question et d'hypothèse, expériences de pensée en évolution).

## Avis critique

**Apport.** La démonstration la plus nette de la variabilité d'un tirage à l'autre et du décalage entre une justification bien écrite et un déroulé qui ne la suit pas. Pour le skill de conception, cela impose une relecture structurée par l'enseignant et une génération multiple ou critiquée, plutôt que la confiance dans le premier tirage.

**Points forts**
- Plan factoriel simple (thème × compétence × tirage) qui mesure directement la variabilité.
- Grille validée, accord inter-juges élevé, consigne publiée.
- Analyse qualitative qui montre la nature des erreurs, au-delà des scores.

**Réserves**
1. **Importante** — Un seul modèle (ChatGPT-4o, version de 2024) et une seule consigne longue ; les auteurs notent eux-mêmes qu'une consigne plus courte, des exemples ou une température plus basse pourraient changer les résultats (§ 5.2).
2. **Importante** — Notation par les auteurs de la grille, sans comparaison avec des plans écrits par des enseignants ou des étudiants : on ne sait pas si 10,5 sur 20 est meilleur ou pire qu'un plan humain de débutant.
3. **Mineure** — Incohérences de rapport : κ = 0,67 dans le résumé contre 0,77 dans la méthode ; « médiane M = 10,68 (3,83) » dans le texte contre moyenne 10,48 (3,65) dans le tableau 4.
4. **Mineure** — Domaine particulier (démarche d'investigation en biologie du secondaire), où la confusion démarche / contenu est aussi la difficulté typique des enseignants débutants.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| La qualité varie fortement d'un tirage à l'autre | B | Mesure directe, plan factoriel, cohérent avec d'autres études |
| Le modèle néglige les conceptions des élèves et les difficultés | C | Une consigne, un modèle |
| Les justifications générées peuvent contredire le plan | C | Analyse qualitative d'exemples typiques |

**Transférabilité** : moyenne. La variabilité et la nécessité d'une relecture se transposent à la mécanique ; le contenu précis (démarche d'investigation) est propre à la biologie.

**Pour conclure, il faudrait** générer dix fois la même séance de mécanique avec le skill de conception, noter les plans avec une grille d'alignement (objectif, activités, évaluation) et comparer à des plans écrits par des enseignants débutants, puis tester l'effet d'une passe de critique automatique sur la variabilité.

## Pour Forge

- **Skill de conception** : grille de relecture obligatoire (niveau C) ; plusieurs versions ou critique automatique plutôt que le premier tirage (niveau C) ; vérifier que les activités servent l'objectif annoncé (niveau C).
- Outil à gabarit : [Fan et al. (2024)](fan2024.md) ; comparaison de modèles : [Meixner et al. (2026)](meixner2026.md) ; alignement objectif-évaluation : axe M.
