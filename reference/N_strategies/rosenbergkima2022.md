---
cle: rosenbergkima2022
reference: "Rosenberg-Kima, R. B., Merrill, M. D., Baylor, A. L., & Johnson, T. E. (2022). Explicit instruction in the context of whole-tasks: the effectiveness of the task-centered instructional strategy in computer science education. Educational Technology Research and Development, 70(5), 1627-1655."
doi: 10.1007/s11423-022-10143-7
axe: [N1, N3]
type_etude: essai randomisé individuel en laboratoire, deux conditions (tâche entière contre tâches partielles), une séance d'une heure
public: 65 étudiants en sciences de l'éducation d'une université du sud-est des États-Unis (80 % de femmes), sans expérience de programmation ; apprentissage de Flash ActionScript
lecture: texte complet, 26/11/2026
regles:
  - outil: skill de conception
    regle: "structurer un chapitre autour d'une progression de deux ou trois tâches complètes de difficulté croissante, chacune mobilisant toutes les notions du chapitre, plutôt qu'une notion par section suivie d'un projet final"
    niveau: C
    transferabilite: moyenne
    note: "une séance d'une heure, débutants complets, 64 analysés ; d = 1,06 en transfert proche et 1,00 en transfert éloigné, test immédiat"
  - outil: CapsuleForge
    regle: "présenter la tâche complète avant l'exposé qui donne les outils pour la résoudre (tâche montrée, puis explication, puis résolution), et non les objectifs abstraits"
    niveau: C
    transferabilite: moyenne
    note: "contenu explicatif identique dans les deux conditions ; seuls le contexte et l'ordre changent"
  - outil: CapsuleForge
    regle: "prévenir l'étudiant que les premières tâches complètes paraîtront plus lourdes et plus longues, l'effort se réduisant ensuite"
    niveau: C
    transferabilite: moyenne
    note: "charge déclarée plus forte aux modules 1-2 (d ≈ 0,5-0,6), plus faible au module 3 (d = 1,02) ; temps total égal"
  - outil: DiagForge
    regle: "dans un essai CapsuleForge tâche entière contre parties, mesurer la confiance à chaque module en plus du score"
    niveau: D
    transferabilite: forte
    note: "médiation partielle par la confiance et la charge, test de Sobel unilatéral"
---

# Enseigner dans le contexte de tâches complètes (Rosenberg-Kima et al., 2022)

Rosenberg-Kima, R. B., Merrill, M. D., Baylor, A. L., & Johnson, T. E. (2022). Explicit instruction in the context of whole-tasks: the effectiveness of the task-centered instructional strategy in computer science education. *Educational Technology Research and Development*, 70(5), 1627-1655. [DOI](https://doi.org/10.1007/s11423-022-10143-7)

**En une phrase.** À contenu explicatif identique, présenter d'abord trois tâches de programmation complètes de difficulté croissante (stratégie centrée sur la tâche de Merrill) plutôt que des objectifs et une notion par module améliore le test final immédiat de débutants, surtout en transfert (d = 1,06 proche, 1,00 éloigné), en une séance d'une heure.

## La source

| | |
| --- | --- |
| **Équipe** | Technion (Israël) pour la première auteure ; M. D. Merrill (Utah State, auteur de la stratégie testée), A. L. Baylor et T. E. Johnson (Florida State University, où l'étude a été approuvée). |
| **Nature** | Académique ; financement National Science Foundation (subvention HRD-0429647, p. 1650) ; pas de conflit d'intérêts déclaré, mais l'auteur de la stratégie est coauteur de son évaluation. |
| **Support** | *Educational Technology Research and Development* (Springer, AECT). |
| **Audience** | 16 citations (OpenAlex, 26/11/2026). |
| **Reproductibilité** | Faible à moyenne : conditions décrites et illustrées (figures 2-3, p. 1636), barèmes et tests non publiés, données non ouvertes, logiciel (Flash) disparu. La démarche se refait sur un autre contenu ; les chiffres se vérifient sur le tableau 1 (p. 1641). |

## Ce que fait l'étude

- **Participants** (p. 1635) : 65 volontaires (rémunérés 15 $ et crédités), aucun programmeur ; 64 apparaissent dans le tableau 1 (31 contre 33), l'écart n'est pas expliqué [décompte].
- **Matériel** (p. 1635-1637) : unité en ligne d'environ 60 min sur Flash ActionScript, trois modules de trois sous-modules, suivie en salle informatique sous surveillance.
  - Tâche entière : trois tâches complètes présentées d'emblée, chacune mêlant les trois notions (frise temporelle, variables, boutons) ; explication donnée dans le contexte de la tâche, puis réalisation.
  - Tâches partielles : objectifs en tête de module, une notion par module, tâche partielle en fin de module.
  - Contenu explicatif identique ; changent le contexte, l'ordre (entrelacé contre groupé) et la tâche de fin de module.
- **Mesures** (p. 1637-1639) : score des tâches de module (non comparables entre conditions) ; post-test de 15 min identique, immédiat : éléments de code (programmer une application proche), transfert proche et transfert éloigné (expliquer par écrit comment réaliser une application nouvelle), notés sur 10 par un correcteur unique en aveugle ; effort mental (échelle de Paas en 9 points) ; temps ; confiance (1 item par sous-module) ; anxiété informatique (CARS, avant et après) ; motivation (IMMS, questionnaire de motivation envers le support, de Keller).

## Résultats

Tableau 1 (p. 1641), notes sur 10, moyennes (écarts-types) :

| Mesure | Parties (n = 31) | Tâche entière (n = 33) | p | d |
| --- | --- | --- | --- | --- |
| Post-test, éléments de code | 7,51 (2,87) | 8,96 (2,01) | 0,023 | 0,58 |
| Post-test, transfert proche | 6,27 (1,99) | 8,26 (1,73) | < 0,0001 | 1,06 |
| Post-test, transfert éloigné | 5,79 (2,35) | 7,90 (1,84) | < 0,001 | 1,00 |
| Effort mental, module 1 | 4,30 | 4,95 | 0,039 | 0,53 |
| Effort mental, module 3 | 5,95 | 4,62 | < 0,0001 | 1,02 |
| Temps, module 1 (min) | 19,7 | 30,7 | < 0,0001 | 1,09 |
| Temps, module 3 (min) | 35,8 | 17,9 | < 0,0001 | 2,09 |
| Confiance, module 3 (sur 5) | 3,32 | 4,09 | 0,003 | 0,79 |

- Temps total sur l'unité : pas de différence (p = 0,49, p. 1643) ; post-test : ni l'effort ni la confiance ni le temps ne diffèrent.
- Anxiété après l'unité plus faible en tâche entière, à anxiété initiale égale (p = 0,025, p. 1644) ; IMMS : pertinence (d = 0,53) et confiance (d = 0,50) plus élevées, attention et satisfaction non (p. 1645).
- Médiation (Baron et Kenny puis Sobel, tableau 2, p. 1647) : la confiance (IMMS et module 3) et l'effort au module 3 sont des médiateurs partiels de l'effet sur le transfert.

## Avis critique

**Apport.** Un des rares essais randomisés qui isole l'idée centrale de Merrill et de 4C/ID : même explication, mais donnée dans le contexte d'une tâche complète annoncée d'emblée. L'effet sur le transfert est grand et le temps total ne change pas. Le profil « plus lourd au début, plus léger ensuite » est utile pour prévenir les étudiants.

**Points forts**
- Tirage au sort individuel ; contenu explicatif identique ; temps total égal.
- Post-test identique, corrigé en aveugle, avec trois niveaux de transfert.
- Mesures répétées de l'effort et de la confiance, qui montrent la dynamique module par module.

**Réserves**
1. **Majeure** — Une seule séance d'une heure en laboratoire, post-test immédiat de 15 min, aucun test différé : rien ne dit que l'avantage tient au-delà de la séance (limite reconnue p. 1650).
2. **Majeure** — Plusieurs choses changent à la fois : contexte des explications (tâche contre objectifs), pratique entrelacée contre groupée, tâches de fin de module différentes. L'effet ne peut pas être attribué à la seule « tâche entière » ; l'entrelacement seul produit des effets de transfert connus.
3. **Majeure** — Auteur de la stratégie parmi les auteurs de l'évaluation ; correcteur unique pour des réponses rédigées (le barème est dit « sans subjectivité », p. 1637), sans accord inter-juges mesuré sur l'échantillon.
4. **Importante** — Public éloigné (étudiants en éducation, 80 % de femmes, débutants complets) ; l'inversion d'expertise peut annuler l'effet chez des étudiants qui connaissent déjà une partie des notions (limite reconnue p. 1650).
5. **Importante** — Incohérences de rapport : un participant manque sans explication (65 contre 64) ; « F(6,55) = 55,00, p = 0,005 » pour la confiance (p. 1644) et « F(1,63) = 0,58, p = 0,025 » pour l'anxiété (p. 1644) ne sont pas compatibles avec les p annoncés [calcul : F(1,63) = 0,58 donne p ≈ 0,45] ; probables coquilles, mais elles empêchent de vérifier.
6. **Mineure** — Sobel en unilatéral (tableau 2) ; la méthode de Baron et Kenny est aujourd'hui remplacée par l'estimation par rééchantillonnage. Le transfert est mesuré par une explication écrite, pas par un programme.
7. **Mineure** — Logiciel et subvention (2004) suggèrent des données recueillies bien avant 2022 ; la date de recueil n'est pas donnée.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Tâche entière > parties en transfert immédiat chez des débutants | C | Un essai randomisé, une séance, variables confondues, auteur-évaluateur |
| L'effort est plus fort au début puis plus faible | C | Mesure déclarative, un seul essai |
| La confiance explique une partie de l'effet | D | Médiation corrélationnelle, Sobel unilatéral |
| Le temps total n'augmente pas | C | Mesure directe, une seule unité |

**Transférabilité** : moyenne. Le mécanisme (montrer la tâche complète avant l'exposé, progression de tâches) se transpose à un chapitre de mécanique ; la valeur de l'effet (d ≈ 1) vient de débutants complets en une heure et ne se transpose pas à des L3–M2 qui ont déjà des bases.

**Pour conclure, il faudrait** tirer au sort, sur un chapitre de mécanique des structures dans CapsuleForge, une version « trois problèmes complets de difficulté croissante, explication dans le contexte de chaque problème » contre une version « une notion par section, problème final », à temps égal, avec un test de transfert au TD suivant et en contrôlant l'entrelacement (même ordre des exercices dans les deux versions).

## Pour Forge

- **Skill de conception** : progression de tâches complètes comme colonne vertébrale du chapitre (niveau C).
- **CapsuleForge** : la tâche est montrée avant l'explication (niveau C) ; avertir que le début paraît plus lourd (niveau C).
- **DiagForge** : mesurer la confiance par module dans un essai de ce type (niveau D).
- Cadre théorique : [Merrill (2002)](merrill2002.md) ; même idée de tâche entière dans [4C/ID](frerejean2019.md) et sa méta-analyse [Costa et al. (2021)](costa2021.md). Ici l'explication précède la résolution ; l'ordre inverse est discuté par [Sinha et Kapur (2021)](sinha2021.md).
