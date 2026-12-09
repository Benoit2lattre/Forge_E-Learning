---
cle: sinha2021
reference: "Sinha, T., & Kapur, M. (2021). When problem solving followed by instruction works: Evidence for productive failure. Review of Educational Research, 91(5), 761-798."
doi: 10.3102/00346543211019105
axe: [N5]
type_etude: méta-analyse à trois niveaux de 166 comparaisons (53 études, 45 articles) entre « résolution de problème puis enseignement » (PS-I) et « enseignement puis résolution » (I-PS), avec méta-régressions sur des critères de fidélité à l'échec productif
public: 166 comparaisons ; 75 au collège et lycée (6e à 10e année), 61 en licence, 25 à l'école primaire ; mathématiques (45 %) et physique (22 %, dont vitesse moyenne, densité, chocs, électricité, mécanique) ; Amérique du Nord, Europe, Asie
lecture: texte complet, 26/11/2026
regles:
  - outil: CapsuleForge
    regle: "pour introduire un concept (pas une procédure), proposer en option une capsule qui commence par un problème ouvert à tenter avant l'explication, puis une explication qui reprend et compare les solutions tentées"
    niveau: C
    transferabilite: moyenne
    note: "g = 0,36 [0,20 ; 0,51] en compréhension et transfert ; 0,25 [0,04 ; 0,47] dans les seules comparaisons randomisées ; licence 0,28"
  - outil: CapsuleForge
    regle: "ne pas attendre de gain de « problème d'abord » sur la maîtrise des procédures (calcul, méthode pas à pas) : garder l'exemple résolu d'abord pour ces objectifs"
    niveau: B
    transferabilite: forte
    note: "connaissances procédurales g = −0,03 [−0,20 ; 0,15], k = 51"
  - outil: CapsuleForge
    regle: "si l'on commence par un problème, l'explication qui suit doit s'appuyer sur les solutions des étudiants (erreurs fréquentes, comparaison avec la solution canonique) plutôt qu'un exposé indépendant"
    niveau: C
    transferabilite: moyenne
    note: "explication fondée sur les solutions des étudiants g = 0,56 contre 0,20 (p = 0,02) ; comparaison entre études, critères définis par les auteurs"
  - outil: ExoForge
    regle: "dans un exercice d'ouverture « problème d'abord », recueillir les tentatives (réponse libre ou choix de méthode) pour les réutiliser dans le retour"
    niveau: D
    transferabilite: moyenne
---

# Quand « problème d'abord, explication ensuite » fonctionne : l'échec productif (Sinha et Kapur, 2021)

Sinha, T., & Kapur, M. (2021). When problem solving followed by instruction works: Evidence for productive failure. *Review of Educational Research*, 91(5), 761-798. [DOI](https://doi.org/10.3102/00346543211019105)

**En une phrase.** Sur 166 comparaisons, faire chercher un problème nouveau avant l'explication plutôt qu'après améliore la compréhension conceptuelle et le transfert (g = 0,36 ; 0,25 dans les comparaisons randomisées), sans effet sur les procédures (g = −0,03), et l'avantage est plus net quand l'explication reprend les solutions des élèves ; il s'inverse chez les jeunes élèves.

## La source

| | |
| --- | --- |
| **Équipe** | ETH Zürich, chaire des sciences de l'apprentissage ; M. Kapur est l'auteur de la notion d'échec productif (2008) et T. Sinha son doctorant puis collaborateur. |
| **Nature** | Académique ; financement non rapporté dans le texte lu ; les auteurs évaluent leur propre approche, et plusieurs études de Kapur figurent parmi les comparaisons. |
| **Support** | *Review of Educational Research* (SAGE, AERA), revue de synthèse de premier rang. |
| **Audience** | 318 citations (OpenAlex, 26/11/2026). |
| **Reproductibilité** | Moyenne à bonne : critères, codage (κ > 0,7) et modèles décrits (p. 768-776) ; liste des comparaisons, tailles d'effet et codage en annexes en ligne (non lues) ; R et WEKA. La démarche se refait ; les chiffres se vérifient sur les tableaux 3 à 6, avec des incohérences (voir réserves). |

## Ce que fait l'étude

- **Recherche** (p. 768-769) : Google Scholar seulement, articles citant au moins un des cinq articles fondateurs de Kapur sur l'échec productif (1 212 articles au 26/06/2019) ; critères : comparaison expérimentale ou quasi-expérimentale PS-I contre I-PS, mesure de compréhension conceptuelle ou de transfert ; 45 articles, 53 études, 166 comparaisons.
- **Codage** (p. 771-775) : sept critères de fidélité à l'échec productif (problème à solutions multiples, preuve que les élèves en génèrent plusieurs, attrait affectif du problème, travail en groupe, explication qui s'appuie sur les solutions des élèves, climat de la phase de recherche, explication dialoguée ou magistrale) ; caractéristiques des élèves (niveau, région, prétest) et de l'intervention (plan, durée, discipline, résultat mesuré).
- **Analyse** (p. 771-776) : modèle à trois niveaux (participants, études, articles), g de Hedges ; sous-groupes ; méta-régression sur un score de fidélité ; régression pas à pas et inférence multimodèle pour classer les critères ; biais de publication par entonnoir, Egger et p-curve.

## Résultats

- Compréhension conceptuelle et transfert (p. 776-777) : g = 0,36 [0,20 ; 0,51], I² = 42 % ; procédures (k = 51) : g = −0,03 [−0,20 ; 0,15].
- Critères de fidélité (tableau 3, p. 777) : explication fondée sur les solutions des élèves 0,56 contre 0,20 (p = 0,02) ; travail en groupe 0,49 contre 0,19 (p = 0,04) ; plusieurs solutions générées 0,47 contre 0,16 (p = 0,05) ; explication dialoguée 0,55 contre 0,24 (p = 0,05). Le score global de fidélité prédit l'effet.
- Élèves (tableau 4, p. 778) : primaire −0,09 ; collège-lycée 0,50 ; licence 0,28 ; Asie 0,64 contre Europe 0,19 et Amérique du Nord 0,24.
- Intervention (tableau 5, p. 779) : quasi-expériences 0,46, expériences randomisées 0,25 [0,04 ; 0,47] (différence non significative) ; quelques heures 0,32, quelques jours 0,41 ; compétences générales (stratégie de contrôle des variables, Rubik's cube) −0,17.
- Les quasi-expériences ont un score de fidélité bien plus élevé (77 % contre 32 %) et durent plus longtemps (p. 780-781).
- Biais de publication (p. 782-783) : Egger non significatif ; p-curve à droite ; « effet vrai » estimé à g = 0,87.

## Avis critique

**Apport.** La synthèse la plus complète sur l'ordre « problème d'abord » contre « explication d'abord ». Pour le skill de conception et CapsuleForge, elle donne une règle nuancée : pour un concept, commencer par un problème ouvert peut aider la compréhension et le transfert, à condition que l'explication reprenne les tentatives ; pour une procédure, l'exemple résolu d'abord reste le choix sûr.

**Points forts**
- Modèle à trois niveaux qui tient compte de la dépendance entre études d'un même article.
- Distinction nette entre procédures et compréhension, et entre comparaisons randomisées et quasi-expérimentales.
- Interactions examinées (durée × fidélité, plan × durée), qui montrent les confusions possibles.

**Réserves**
1. **Majeure** — Sélection : seules les études qui citent les articles de Kapur ont été cherchées, dans Google Scholar seulement ; les études « explication d'abord » qui ne s'inscrivent pas dans ce courant (par exemple sur l'exemple résolu) échappent à la recherche. Les auteurs évaluent leur propre approche.
2. **Majeure** — La fidélité à l'échec productif est confondue avec le plan d'étude : les quasi-expériences, où les conditions diffèrent par l'enseignant, les aides ou le support (p. 767), ont à la fois les scores de fidélité les plus élevés et les effets les plus grands. L'estimation la plus fiable est celle des comparaisons randomisées : g = 0,25.
3. **Importante** — L'« effet vrai » de 0,87 tiré de la p-curve (p. 782-783) n'est pas crédible comme estimation corrigée : il ne repose que sur les résultats significatifs et contredit l'estimation principale ; il ne faut pas le retenir.
4. **Importante** — Incohérences dans les tableaux : plusieurs effets sont hors de leur propre intervalle (licence 0,28 [−0,46 ; 0,24], conceptuel 0,33 [−0,30 ; 0,22], Europe 0,19 [−0,59 ; 0,15], tableaux 4 et 5) ; ces intervalles ne sont pas utilisables.
5. **Mineure** — Les critères de fidélité sont des comparaisons entre études et ne disent pas, à l'intérieur d'une même étude, ce que chaque critère apporte ; beaucoup d'interventions durent quelques heures.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Problème d'abord améliore un peu la compréhension et le transfert | B | Nombreuses comparaisons randomisées (g = 0,25) ; sélection orientée |
| Problème d'abord ne change rien aux procédures | B | k = 51, effet nul précis |
| L'explication doit reprendre les solutions des élèves | C | Comparaison entre études, confondue avec le plan |
| L'effet s'inverse chez les jeunes élèves | C | Sous-groupe, cohérent avec l'inversion d'expertise |
| L'effet vrai est de 0,87 | D | Méthode inadaptée |

**Transférabilité** : moyenne. Mathématiques et physique (dont de la mécanique), licence bien représentée (61 comparaisons) ; la plupart des dispositifs sont en classe, avec un enseignant qui reprend les solutions, ce qu'une capsule en autonomie doit remplacer par un retour automatique.

**Pour conclure, il faudrait** un essai dans CapsuleForge sur un concept de mécanique (par exemple la notion de moment ou de contrainte) : capsule « problème ouvert, puis vidéo qui commente les erreurs fréquentes collectées » contre « vidéo, puis même problème », à temps égal, tirage au sort individuel, test de transfert différé et test de procédure séparé.

## Pour Forge

- **CapsuleForge** : problème d'abord en option pour les concepts (niveau C) ; exemple résolu d'abord pour les procédures (niveau B) ; explication qui reprend les tentatives (niveau C).
- **ExoForge** : recueillir les tentatives de l'exercice d'ouverture (niveau D).
- Modèle « échouer, inverser, corriger, retour » : [Kapur et al. (2022)](kapur2022.md) ; position inverse (explication d'abord dans une tâche entière) : [Rosenberg-Kima et al. (2022)](rosenbergkima2022.md) ; APP : [Dochy et al. (2003)](dochy2003.md) ; voir aussi les fiches de l'axe D (exemples résolus, inversion d'expertise).
