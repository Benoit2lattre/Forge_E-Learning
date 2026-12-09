---
cle: kolagar2025
reference: "Kolagar, Z., Zalkow, F., & Zarcone, A. (2025). Investigating methods for mapping learning objectives to Bloom's revised taxonomy in course descriptions for higher education. In Proceedings of the 20th Workshop on Innovative Use of NLP for Building Educational Applications (BEA 2025), 415-445. Association for Computational Linguistics."
doi: 10.18653/v1/2025.bea-1.32
axe: [M5, M2]
type_etude: "évaluation technique de classifieurs : 35 objectifs de cours annotés par 5 experts (référence = niveau retenu par au moins 3), comparés à 4 méthodes sans LLM et 8 variantes de consignes GPT-4 (F1 pondéré), plus analyses de cohérence et de biais du modèle ; pas d'étudiants"
public: "35 sections « objectifs » de descriptions de cours d'universités allemandes (25 licence, 10 master ; 11 disciplines, surtout sciences humaines et sociales ; aucune en mécanique ni en mathématiques), traduites en anglais"
lecture: texte complet avec annexes, 26/11/2026
regles:
  - outil: skill de conception
    regle: "le niveau de Bloom proposé par le modèle pour un objectif est affiché comme une suggestion, avec la phrase qui le justifie, et validé par l'enseignant ; un objectif dont le niveau change entre deux formulations de la consigne est signalé"
    niveau: C
    transferabilite: forte
    note: "meilleur F1 pondéré 0,69 contre un accord entre experts α = 0,76 (p. 418, 420) ; étiquettes identiques sur les cinq formulations pour 23 à 76 % des objectifs selon la condition (tableau 5 p. 441)"
  - outil: skill de conception
    regle: "avant tout classement, découper un objectif composite en objectifs d'un seul verbe d'action observable et d'un seul niveau, et demander à l'enseignant de réécrire ceux qui décrivent le déroulé du cours plutôt qu'une compétence finale"
    niveau: D
    transferabilite: forte
    note: "les objectifs à plusieurs niveaux divisent les experts (p. 418, figure 5 p. 429) ; recommandation des auteurs (p. 423), non testée"
  - outil: skill de conception
    regle: "ne pas classer les objectifs par simple liste de verbes (expression régulière) ; une liste de verbes sert seulement à repérer les verbes vagues ou absents"
    niveau: C
    transferabilite: forte
    note: "F1 pondéré 0,45 à 0,54 pour les méthodes à base de verbes (tableau 2 p. 420) ; un même verbe figure à plusieurs niveaux (tableau 3 p. 426)"
  - outil: TrameForge
    regle: "à la vérification d'une séquence, comparer le niveau déclaré de chaque objectif et celui des activités et questions qui l'évaluent, et signaler l'écart comme un avertissement non bloquant, jamais comme une erreur"
    niveau: D
    transferabilite: moyenne
    note: "règle d'usage déduite de la fiabilité mesurée (F1 au plus 0,69 sur 35 objectifs) ; aucun test de cette vérification dans l'article"
---

# Classer automatiquement les objectifs d'un cours selon Bloom (Kolagar et al., 2025)

Kolagar, Z., Zalkow, F., & Zarcone, A. (2025). Investigating methods for mapping learning objectives to Bloom's revised taxonomy in course descriptions for higher education. In *Proceedings of the 20th Workshop on Innovative Use of NLP for Building Educational Applications (BEA 2025)*, 415-445. ACL. [DOI](https://doi.org/10.18653/v1/2025.bea-1.32)

**En une phrase.** Sur 35 objectifs de cours annotés par cinq experts, GPT-4 retrouve les niveaux de Bloom mieux que des méthodes à base de verbes (F1 pondéré 0,60 à 0,69 contre 0,45 à 0,54), mais il attribue beaucoup plus de niveaux que les experts, surtout « créer », et ses étiquettes changent avec la formulation de la consigne, ce que le résumé présente comme une absence de sensibilité.

## La source

| | |
| --- | --- |
| **Équipe** | Technische Hochschule Augsburg et Fraunhofer IIS (Erlangen) ; traitement automatique des langues et linguistique informatique. |
| **Nature** | Académique ; financement non rapporté ; les cinq experts sont des collègues de l'une des institutions, bénévoles (p. 423). |
| **Support** | Actes de l'atelier BEA 2025 (ACL), accès ouvert ; 31 pages dont 20 d'annexes. |
| **Audience** | 6 citations (OpenAlex, 26/11/2026). |
| **Reproductibilité** | Moyenne : consignes publiées (figures 6 à 10, p. 432-436) et consigne des experts (figure 3, p. 427) ; jeu de données annoncé (note 1, p. 417) mais introuvable par une recherche GitHub le 26/11/2026 ; version de GPT-4 non précisée ; mode de calcul du F1 non décrit. La démarche se refait ; les chiffres ne se vérifient pas sans les données. |

## Ce que fait l'étude

- **Données** (§ 4.1, tableau 1, p. 417) : 35 sections d'objectifs, 25 de licence et 10 de master, 11 disciplines (théorie littéraire 6, psychologie, gérontologie, changement climatique, microéconomie et linguistique 4 chacune, etc.) ; parties allemandes traduites par DeepL puis relues.
- **Annotation** (§ 4.2, p. 417-418) : cinq experts en pédagogie du supérieur cochent tous les niveaux pertinents ; référence = niveaux cochés par au moins trois ; α de Krippendorff = 0,76 (présence/absence niveau par niveau). Selon l'expert, « créer » est coché 2 à 11 fois et « appliquer » 13 à 28 fois (figure 4, p. 428).
- **Sans LLM** (§ 5.1, p. 418-419) : expression régulière et correspondance approchée sur une liste de verbes, analyse syntaxique spaCy, similarité Sentence-BERT avec les définitions des niveaux. Les 35 objectifs sont découpés en 159 segments, classés puis réunis par objectif.
- **Avec LLM** (§ 5.2, p. 419-420) : GPT-4, température 0 ; choix multiple avec justification dans trois ordres (A séparé, B justification puis choix, C choix puis justification) et cinq formulations des définitions ; comparaison par paires (4 770 paires) ; meilleur-pire sur triplets (3 180) ; oui/non avec seuil de confiance de 90 % ; note de 1 à 5 avec définitions courtes ou longues.

## Résultats

- **F1 pondéré** (tableau 2, p. 420) :

| Méthode | F1 |
| --- | --- |
| Expression régulière / correspondance approchée | 0,52 / 0,54 |
| spaCy / similarité sémantique | 0,45 / 0,50 |
| Choix multiple A / B / C | 0,67 / 0,68 / 0,68 |
| Paires / meilleur-pire | 0,60 / 0,69 |
| Oui-non / note courte / note longue | 0,66 / 0,66 / 0,68 |

- **Répartition** (figure 2 p. 418, figure 13 p. 440, p. 420) : la référence compte « créer » pour 3 objectifs sur 35, les méthodes LLM en moyenne 29 ; elles attribuent « comprendre », « appliquer » et « analyser » à presque tous les objectifs [lecture des figures]. La référence compte environ 125 étiquettes, soit 3,6 niveaux par objectif [décompte sur la figure 2].
- **Cohérence** (p. 421, tableau 5 p. 441) : similarité des justifications entre formulations 0,92 ; mais étiquettes identiques sur les cinq formulations pour 23 % (A), 46 % (B) et 76 % (C) des objectifs, au moins trois sur cinq pour 92 à 98 %.
- **Biais** (p. 421) : paires inversées concordantes à 86,79 % (κ = 0,84), pas de biais de position (153 contre 154, p = 0,95) ; classements par paires et par triplets sans lien (Spearman 0,169, p = 0,75).
- **Par niveau** (tableaux 6 et 9, p. 443-444) : cohérence interne (α de Cronbach) 0,84 pour « analyser », 0,20 pour « créer » et 0,21 pour « se souvenir » ; taux de réponses binaires correctes de 57 % (« comprendre ») à 16 % (« se souvenir »).

## Avis critique

**Apport.** Seule étude de notre corpus qui confronte, sur des objectifs réels du supérieur, un LLM, des listes de verbes et des experts. Réponse à la question « un LLM peut-il classer les objectifs d'un cours par niveau de Bloom ? » : le LLM fait mieux qu'une liste de verbes, pas assez bien pour classer seul, et les experts divergent eux-mêmes sur les objectifs composites.

**Points forts**
- Référence construite par cinq experts, avec accord rapporté.
- Plusieurs formats de tâche et des tests explicites de biais.
- Consignes publiées en annexe.

**Réserves**
1. **Majeure** — Le F1 pondéré récompense le surétiquetage : la réunion des segments fait attribuer à presque chaque objectif presque tous les niveaux. Sous l'hypothèse d'un F1 pondéré calculé niveau par niveau, une méthode triviale qui coche les six niveaux pour tout objectif obtiendrait environ 0,82, au-dessus de toutes les méthodes [calcul sur les effectifs lus sur la figure 2]. Sans cette référence triviale, ni précision ni rappel, le F1 de 0,69 ne mesure pas une capacité à classer.
2. **Majeure** — Le résumé annonce l'absence de « sensibilité notable à la structure de la consigne » (p. 415) et le texte une influence « minimale » des formulations (p. 421), mais le tableau 5 (p. 441) montre que 24 à 77 % des objectifs changent d'étiquette selon la formulation [calcul : 1 − 0,76 et 1 − 0,23], et sa légende dit le biais de justification « supporté par les données ». La cohérence est mesurée sur la similarité des justifications, pas des étiquettes.
3. **Importante** — 35 objectifs, un modèle de version non précisée, un tirage, aucun intervalle de confiance ni test entre méthodes ; les écarts entre variantes LLM (0,60 à 0,69) ne sont pas interprétables.
4. **Importante** — Incohérences d'annexe : au tableau 3 (p. 426), les colonnes « évaluer » et « créer » sont inversées et la colonne « analyser » reprend pour l'essentiel les verbes d'« appliquer » ; si les méthodes à base de verbes ont utilisé cette liste, la comparaison les désavantage. « Créer » sort au plus 13 fois au choix multiple (figure 14, p. 441) mais pour environ 33 objectifs à la figure 13 (p. 440). La discussion parle d'une confiance plus basse pour « créer » et « analyser » (p. 422), alors que le tableau 10 (p. 444) les place au-dessus de « comprendre » ; la légende du tableau 9 range « comprendre » parmi les niveaux supérieurs.
5. **Mineure** — Sciences humaines, textes traduits, objectifs souvent rédigés comme un déroulé (p. 418) : les objectifs d'ingénierie ne sont pas testés.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| GPT-4 classe mieux que des listes de verbes | C | 35 objectifs, un modèle, métrique favorable au surétiquetage |
| Le LLM surattribue les niveaux élevés, surtout « créer » | C | Écart net (29 contre 3), un jeu de données |
| Le classement LLM est stable selon la consigne | D | Contredit par le tableau 5 de l'article |
| Les objectifs composites gênent experts et modèles | C | Accord α = 0,76, exemples qualitatifs |

**Transférabilité** : moyenne. L'usage comme suggestion relue se transpose au skill de conception ; les chiffres, obtenus sur 35 objectifs de sciences humaines avec GPT-4, ne se transposent pas aux objectifs de mécanique.

**Pour conclure, il faudrait** faire annoter par deux ou trois enseignants les objectifs de quelques cours de mécanique et de mathématiques réécrits à un verbe et un niveau, comparer au classement du skill de conception sur plusieurs tirages, et rapporter l'exactitude par niveau, la matrice de confusion et la stabilité, avec une référence triviale.

## Pour Forge

- **Skill de conception** : niveau proposé par le modèle affiché comme suggestion et validé, objectifs instables signalés (niveau C) ; objectifs composites découpés et réécrits avant classement (niveau D) ; pas de classement par liste de verbes (niveau C).
- **TrameForge** : écart entre niveau de l'objectif et niveau des activités signalé en avertissement (niveau D).
- Génération de questions à un niveau donné : [Scaria et al. (2024)](scaria2024.md). Objectifs à verbe d'action : [Wang et al. (2012)](wang2012.md) ; alignement constructif : [Biggs (1996)](biggs1996.md). Variabilité des sorties : [Großmann et al. (2025)](../O_ia/grossmann2025.md).
