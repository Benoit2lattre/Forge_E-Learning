---
cle: pagano2026
reference: "Pagano, A., Mehrvarz, M., McLaren, B. M., Marengo, A., & Santamato, V. (2026). Efficiency and effectiveness of adaptive learning paths: evidence from a large-scale study. Interactive Technology and Smart Education, 23(4), 581-608."
doi: 10.1108/itse-12-2025-0370
axe: [K3, K2]
type_etude: essai randomisé individuel, stratifié par année et sexe (1 032 + 1 032 élèves), parcours adaptatif débloqué par prétest contre parcours complet imposé, sept modules ECDL/ICDL sur Moodle ; analyses de structure (AFC, modèle multigroupe, classes) sur les seuls élèves ayant réussi
public: 2 064 élèves de 4e et 5e année de lycées techniques italiens (secondaire supérieur), certification bureautique et informatique en ligne
lecture: texte complet, 25/11/2026
regles:
  - outil: CapsuleForge
    regle: "permettre de sauter une section après un test de positionnement réussi (seuil explicite), présenté comme un gain de temps, sans en attendre un gain d'apprentissage"
    niveau: C
    transferabilite: moyenne
    note: "environ la moitié du contenu masqué (durée prévue, non mesurée) ; réussite au premier essai 72,4 % contre 73,9 % en moyenne sur sept modules"
  - outil: CapsuleForge
    regle: "dans une section procédurale (calcul, méthode), ne pas supprimer les exercices d'application sur la seule foi d'un QCM réussi : garder au moins une série d'entraînement même quand le cours est sauté"
    niveau: C
    transferabilite: moyenne
    note: "traitement de texte et tableur : réussite 67,4 % contre 77,6 % et 62,8 % contre 70,2 % au détriment du parcours adaptatif ; l'explication par le manque de pratique est une interprétation des auteurs (niveau D)"
  - outil: QuizForge
    regle: "tirer le test de positionnement d'un autre lot d'items que le test de fin de section"
    niveau: D
    transferabilite: forte
    note: "ici prétest et post-test viennent du même lot : le saut et le bilan peuvent mesurer la mémoire des questions"
  - outil: DiagForge
    regle: "dans un essai de parcours, mesurer le temps réellement passé (traces) dans les deux groupes, rapporter écarts-types, tailles d'effet et abandons"
    niveau: B
    transferabilite: forte
    note: "ici le temps « économisé » est la durée prévue des leçons masquées et le groupe témoin n'a pas de temps mesuré : le gain d'efficience est acquis par construction"
  - outil: DiagForge
    regle: "repérer les étudiants faibles sur plusieurs chapitres et leur proposer un autre soutien : le saut de sections ne les aide pas"
    niveau: D
    transferabilite: moyenne
    note: "classe de 422 élèves faibles, mêlant les deux conditions, parmi les seuls élèves ayant tout réussi ; à relier au DiagForge"
---

# Parcours adaptatif débloqué par prétest, à grande échelle (Pagano et al., 2026)

Pagano, A., Mehrvarz, M., McLaren, B. M., Marengo, A., & Santamato, V. (2026). Efficiency and effectiveness of adaptive learning paths: evidence from a large-scale study. *Interactive Technology and Smart Education*, 23(4), 581-608. [DOI](https://doi.org/10.1108/itse-12-2025-0370)

**En une phrase.** Sur 2 064 lycéens tirés au sort entre un parcours Moodle où un prétest masque les leçons déjà maîtrisées et le parcours complet imposé, dans sept modules de certification bureautique, le parcours adaptatif retire environ la moitié de la durée prévue (calculée, non mesurée) avec une réussite au premier essai presque égale en moyenne (72,4 % contre 73,9 %), mais il fait moins bien dans les deux modules les plus procéduraux (traitement de texte, tableur) et mieux dans un seul (Computer Essentials).

## La source

| | |
| --- | --- |
| **Équipe** | Informatique, université de Bari ; Human-Computer Interaction Institute, Carnegie Mellon (B. M. McLaren, systèmes tutoriels intelligents) ; sciences agronomiques et ingénierie, université de Foggia. Pagano et Marengo avaient simulé le même dispositif sur un module ECDL (Pagano et Marengo, 2021, cité p. 586). |
| **Nature** | Académique ; financement non rapporté ; aucun conflit d'intérêts déclaré (p. 581) ; les auteurs évaluent un greffon Moodle qu'ils ont conçu ; ChatGPT utilisé pour la relecture linguistique (p. 604). |
| **Support** | *Interactive Technology and Smart Education* (Emerald), accès ouvert CC BY ; reçu en décembre 2025, accepté en avril 2026. |
| **Audience** | 2 citations (OpenAlex, 25/11/2026). |
| **Reproductibilité** | Faible : le principe (prétest, verrouillage d'activités Moodle) est décrit (p. 587-588, 592), mais ni le greffon, ni les items, ni les seuils de déblocage, ni les données ne sont publiés ; aucun écart-type. La démarche se refait dans Moodle ; seuls les totaux de temps se vérifient (tableaux 3 et 4). |

## Ce que fait l'étude

- **Public et tirage** (p. 589, tableau 1 p. 590) : toute la cohorte du programme ECDL de lycées techniques d'une ville moyenne d'Italie, 2 064 élèves de 4e et 5e année ; tirage au sort individuel stratifié par année et par sexe, 1 032 élèves par groupe. Pas de calcul d'effectif préalable. Participation dite volontaire.
- **Conditions** (p. 592, figure 1 p. 593) : les deux groupes passent un prétest. Groupe adaptatif : seules les leçons liées aux compétences non acquises restent ouvertes ; en cas d'échec au post-test, nouveau parcours limité à ce qui reste à acquérir. Groupe témoin : tout le parcours ; en cas d'échec, tout le parcours à refaire. Le saut est décidé par le système, pas choisi par l'élève.
- **Contenu** (tableau 2, p. 591) : 7 modules, 40 sections, 107 leçons ; 240 min prévues par module, 28 h au total.
- **Mesures** (p. 589-591) : efficience = temps économisé, temps suivi, sujets sautés ; efficacité = réussite au premier essai (seuil 75 %) et score au post-test, premier essai seulement. QCM à cinq choix, 26 à 34 items par module ; prétest et post-test tirés du même lot d'items, ordre mélangé ; pas d'analyse de fidélité (p. 591-592).
- **Analyses de structure** (p. 590-592) : indice composite P = √(S² + R²), avec S le score normé et R = 0,5 × part du temps économisé ; analyse factorielle confirmatoire (AFC) à un facteur, modèle multigroupe, classes (TwoStep), sur les seuls élèves ayant réussi les sept modules.

## Résultats

| Module | Sujets sautés (moyenne) | Réussite au 1er essai, adaptatif / complet (%) | p | Score moyen, adaptatif / complet | p |
| --- | --- | --- | --- | --- | --- |
| Computer Essentials | 9,41 | 71,41 / 67,64 | 0,050 | 25,41 / 24,74 | 0,013 |
| Online Essentials | 8,13 | 76,84 / 75,19 | 0,354 | 26,32 / 26,27 | 0,832 |
| Traitement de texte | 6,55 | 67,44 / 77,62 | < 0,00001 | 20,53 / 21,46 | < 0,00001 |
| Tableur | 6,62 | 62,79 / 70,16 | 0,0002 | 23,17 / 24,57 | < 0,00001 |
| Présentation | 6,99 | 72,00 / 68,99 | 0,113 | 20,81 / 20,56 | 0,256 |
| Sécurité informatique | 8,26 | 79,07 / 81,88 | 0,089 | 24,70 / 24,97 | 0,217 |
| Collaboration en ligne | 5,38 | 76,94 / 75,68 | 0,477 | 20,65 / 20,55 | 0,618 |
| Moyenne | — | 72,36 / 73,88 | — | — | — |

Sources : tableau 3 (p. 594), tableau 5 (p. 597), tableau 6 (p. 598) ; tests Z bilatéraux.

- **Temps** (tableaux 3 et 4, p. 594-595) : 13 800 h économisées sur 28 896 h prévues (47,76 %), soit de 1,65 à 2,21 h par élève et par module. Dans chaque module, temps économisé + temps suivi = 247 680 min = 1 032 × 240 min [calcul] : le « temps » est la durée prévue des leçons ouvertes, pas un temps mesuré.
- **Figure 5** (p. 596, groupe adaptatif) : à la lecture du nuage, les scores les plus bas (5 à 12 sur 30) vont avec 25 à 65 % de la durée prévue et les scores de 25 à 30 avec 75 à 100 % ; environ 200 points pour 1 032 élèves, sans explication.
- **Classes** (p. 598) : 819 élèves (presque tous du groupe adaptatif) et 803 (surtout du groupe témoin) à indices élevés ; 422 élèves faibles, des deux groupes ; 2 044 élèves au total [décompte], tous parmi ceux qui ont fini par réussir.
- **Structure** (p. 599-600) : un facteur commun acceptable (indices d'ajustement SRMR (résidu quadratique moyen standardisé) = 0,016 ; RMSEA (erreur quadratique moyenne d'approximation) = 0,055), mais des poids de modules différents entre groupes (p < 0,001).

## Avis critique

**Apport.** C'est le plus grand essai randomisé lu sur l'axe pour le dispositif « sauter ce qu'un test montre déjà maîtrisé », très proche de ce que CapsuleForge peut faire. Il sépare le temps et l'apprentissage et montre qu'un gain de temps n'est pas un gain d'apprentissage : en moyenne la réussite est inchangée, mais elle baisse dans les modules où il faut s'exercer.

**Points forts**
- Tirage au sort individuel, stratifié, sur une cohorte entière, en conditions réelles et non en laboratoire.
- Sept modules avec la même règle : la variation d'un module à l'autre est informative.
- Les auteurs ne concluent pas à une efficacité supérieure et signalent leurs limites (p. 603-604), y compris le biais de l'indice composite.
- Analyse au premier essai, qui neutralise la différence de remédiation entre les groupes.

**Réserves**
1. **Majeure** — Le gain d'efficience est acquis par construction : le temps « suivi » est la durée prévue des leçons ouvertes (la somme temps économisé + temps suivi vaut exactement 1 032 × 240 min dans chaque module [calcul]) et le groupe témoin n'a pas de temps mesuré. On sait combien de contenu a été masqué, pas combien de temps les élèves ont réellement travaillé. La phrase « atteindre le même niveau en nettement moins de temps » (p. 596) n'est pas mesurée.
2. **Majeure** — Effectifs analysés, abandons et dispersion ne sont pas rapportés : ni écarts-types, ni tailles d'effet, ni nombre d'élèves par module au premier essai. Les écarts de score ne se lisent qu'en points sur 30 : +0,67 en Computer Essentials, −0,93 en traitement de texte, −1,40 en tableur [calcul].
3. **Importante** — Sept modules, deux mesures, tests Z sans correction : avec un seuil de 0,05/7 ≈ 0,007 [calcul], l'avantage du parcours adaptatif en Computer Essentials (p = 0,013 en score, 0,050 en réussite) disparaît ; les désavantages en traitement de texte et en tableur restent.
4. **Importante** — Prétest et post-test tirés du même lot d'items (p. 591, 594) : le saut repose sur la reconnaissance de questions que l'élève retrouve au test final. L'explication des auteurs (les modules procéduraux demandent de la pratique, p. 602) est plausible mais non testée.
5. **Importante** — La figure 5 (p. 596) montre que, dans le groupe adaptatif, les élèves à qui il restait le moins de leçons ont les scores les plus bas, ce qui va contre la lecture des auteurs (« beaucoup obtiennent de bons scores avec bien moins de temps ») ; le nombre de points ne correspond pas à l'effectif.
6. **Mineure** — L'échelle des scores (sur 30, figure 5) ne correspond pas aux 26 à 34 items des tests ; plusieurs moyennes sont sous le seuil de 75 % (22,5 sur 30 [calcul]) alors que 67 à 77 % des élèves le franchissent, ce qui suppose une forte queue basse ou une autre échelle.
7. **Mineure** — Les analyses de structure (indice, AFC, classes) portent sur les élèves ayant tout réussi et sur un indice qui intègre le temps économisé, donc favorable au groupe adaptatif ; les auteurs le disent (p. 591, 598).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Masquer les leçons réussies au prétest retire environ la moitié du contenu à suivre | B | Essai randomisé, 1 032 élèves par groupe ; durée prévue, non mesurée |
| La réussite moyenne au premier essai reste à peu près la même | C | Écart de 1,5 point, sans effectifs par module ni tailles d'effet |
| Le parcours adaptatif réussit moins bien dans les modules procéduraux (traitement de texte, tableur) | C | Deux modules, p < 0,001, résiste à une correction pour sept tests ; sans tailles d'effet |
| Ce recul vient du manque de pratique | D | Interprétation des auteurs |
| Un sous-groupe faible ne profite d'aucune des deux conditions | D | Classes sur les seuls élèves ayant réussi, indice construit |

**Transférabilité** : moyenne pour le mécanisme, faible pour les chiffres. Lycéens, certification bureautique évaluée par QCM de reconnaissance, cours découpé en leçons peu dépendantes les unes des autres. En mécanique et en mathématiques, les sections s'enchaînent et l'essentiel est procédural, ce qui ressemble plutôt aux modules où le parcours adaptatif fait moins bien.

**Pour conclure, il faudrait** tirer au sort, sur un chapitre CapsuleForge, le saut de section après un test de positionnement (items différents du test final) et le parcours complet, en mesurant le temps réel par les traces, avec un test différé fait d'exercices de calcul et en rapportant écarts-types et abandons ; une troisième branche où l'on saute le cours mais pas les exercices dirait si le recul vient de la pratique supprimée.

## Pour Forge

- **CapsuleForge** : saut d'une section débloqué par un test réussi, présenté comme un gain de temps (niveau C) ; dans les sections procédurales, garder une série d'exercices même quand le cours est sauté (niveau C pour le constat, D pour le mécanisme).
- **QuizForge** : test de positionnement tiré d'un autre lot d'items que le test de fin (niveau D).
- **DiagForge** : temps réel mesuré dans les deux groupes, écarts-types, tailles d'effet et abandons rapportés (niveau B) ; repérer les étudiants faibles sur plusieurs chapitres (niveau D), à relier au DiagForge.
- Voir [Landers et Reddock (2016)](landers2016.md), pour qui pouvoir sauter du contenu est la liberté la plus favorable, en comparaison entre études : ici, un saut imposé par le prétest, et non choisi, garde la réussite moyenne mais pas dans les modules procéduraux. Voir aussi [Karich et al. (2014)](karich2014.md) et [Rahayu et al. (2024)](rahayu2024.md).
