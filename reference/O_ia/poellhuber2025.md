---
cle: poellhuber2025
reference: "Poellhuber, B., Desmarais, M., & Ronzon, F. (2025). Développement et validation d'un assistant pédagogique intelligent pour les personnes enseignantes. Environnements informatiques pour l'apprentissage humain (EIAH 2025)."
doi: ""
axe: [O1, O2, M1]
type_etude: "rapport de conception (recherche orientée par la conception), deux séries de tests utilisateurs qualitatifs (pensée à voix haute, questionnaire TAM, entretien)"
public: "enseignants débutants et conseillers pédagogiques d'une université québécoise : 4 à 6 personnes puis 4 nouveaux enseignants"
lecture: "texte complet, 02/12/2026"
regles:
  - outil: skill de conception
    regle: "organiser le dialogue en deux temps : analyse du cours (contexte, contraintes, besoins et caractéristiques des étudiants) aboutissant aux objectifs, puis tableau d'alignement objectifs × contenus × méthodes × évaluations"
    niveau: D
    transferabilite: forte
    note: "architecture de l'assistant LAVIA, jugée utile par des enseignants débutants ; aucun effet mesuré sur les cours produits"
  - outil: TrameForge
    regle: "afficher le tableau d'alignement en entier et le rendre directement modifiable, plutôt que de le faire construire par échanges successifs"
    niveau: D
    transferabilite: forte
    note: "principale difficulté d'usage relevée au premier test"
  - outil: skill de conception
    regle: "adapter le guidage à l'expérience de l'enseignant : complet pour un débutant qui conçoit seul, allégé (ou sautable) pour un enseignant expérimenté ou un cours déjà structuré"
    niveau: D
    transferabilite: moyenne
    note: "utilité perçue moindre chez les enseignants expérimentés et pour des plans déjà développés (observation qualitative)"
---

# Un assistant d'IA pour rédiger objectifs et tableau d'alignement (Poellhuber et al., 2025)

Poellhuber, B., Desmarais, M., & Ronzon, F. (2025). Développement et validation d'un assistant pédagogique intelligent pour les personnes enseignantes. *Environnements informatiques pour l'apprentissage humain (EIAH 2025)*.

**En une phrase.** Une équipe de l'Université de Montréal et de Polytechnique Montréal décrit un assistant fondé sur l'IA générative qui guide un enseignant débutant de l'analyse de son cours jusqu'aux objectifs et au tableau d'alignement, et rapporte deux petites séries de tests utilisateurs où l'outil est jugé utile pour structurer sa réflexion.

## La source

| | |
| --- | --- |
| **Équipe** | Technopédagogie (Université de Montréal) et informatique (Polytechnique Montréal) ; projet LAVIA. |
| **Nature** | Académique ; les auteurs évaluent leur propre prototype ; financement non précisé. |
| **Support** | Article court des actes EIAH 2025 (6 pages). |
| **Audience** | Aucune citation (OpenAlex, 02/12/2026). |
| **Reproductibilité** | Faible : consignes du modèle, modèle utilisé et grilles d'entretien non publiés ; échelle des scores TAM non précisée. |

L'article n'a pas de pagination lisible ; les renvois sont faits aux sections et tableaux.

## Ce que fait l'étude

- **Assistant** (§ 3) : deux étapes ; analyse du cours (contexte, contraintes, besoins et caractéristiques des étudiants) jusqu'aux objectifs ; puis tableau d'alignement servant de base au plan de cours ; hébergé sur une infrastructure canadienne ; « éthique par la conception ».
- **Méthode** (§ 3) : conception centrée utilisateur ; séances de 90 min à distance : utilisation avec pensée à voix haute, questionnaire (échelles TAM2 (modèle d'acceptation des technologies, version 2) et TAM3 (version 3)), entretien ; analyse qualitative.
- **Tests** : une première série auprès d'enseignants et de conseillers pédagogiques, puis une deuxième version testée par 4 nouveaux enseignants.

## Résultats

- Tableau 1 (première version, 4 cas) : utilité 2,50 à 2,75 ; plaisir 2,50 à 3,75 ; facilité 2,33 à 3,67.
- Tableau 3 (deuxième version, 4 enseignants débutants) : utilité 2,00 à 2,75 ; plaisir 3,50 à 5,00 ; facilité 3,33 à 5,00.
- Moyennes [calcul] : utilité 2,63 puis 2,44 ; facilité 2,75 puis 4,17 ; plaisir 3,00 puis 4,38.
- Qualitatif : l'assistant aide à structurer et formuler, suscite la réflexion, « comme un collègue » ; difficulté à voir et modifier le tableau d'alignement entier ; lenteur ; moins utile pour des enseignants expérimentés et des plans déjà développés.

## Avis critique

**Apport.** C'est exactement le chemin du skill de conception décidé pour Forge (cadre, public, objectifs, alignement), essayé par une équipe d'ingénierie pédagogique. Les retours d'usage sont précieux pour l'interface : voir et modifier le tableau entier, adapter le guidage à l'expérience.

**Points forts**
- Démarche en deux étapes clairement décrite et alignée sur la pratique des conseillers pédagogiques.
- Itération réelle : une deuxième version corrige les défauts relevés.
- Limites reconnues par les auteurs (petit nombre, qualitatif).

**Réserves**
1. **Majeure** — La conclusion « amélioration de l'utilité perçue » n'est pas soutenue par les tableaux : l'utilité moyenne baisse légèrement (2,63 puis 2,44 [calcul]) ; seules la facilité et le plaisir augmentent. Groupes différents, quatre personnes chacun.
2. **Majeure** — Aucune évaluation des productions : on ne sait pas si les objectifs et tableaux produits sont meilleurs, ni s'ils sont justes.
3. **Importante** — Effectifs incohérents : 5 puis 4 personnes dans le résumé, 6 puis 4 dans la méthode, 4 colonnes dans le tableau 1, dont le titre désigne aussi des conseillers pédagogiques (CP) : « 5 enseignants ou CP ».
4. **Mineure** — Échelle des scores TAM (modèle d'acceptation des technologies) non indiquée ; modèle de langage et consignes non décrits.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| L'assistant est perçu comme utile par des enseignants débutants | D | 4 personnes, qualitatif, prototype des auteurs |
| La deuxième version est plus facile à utiliser | D | 4 contre 4 personnes différentes, moyennes seules |
| L'utilité perçue diminue avec l'expérience | D | Observation qualitative |

**Transférabilité** : forte pour la démarche (universitaire, objectifs, alignement), moyenne pour le public (enseignants débutants, pas forcément scientifiques).

**Pour conclure, il faudrait** faire relire, par deux conseillers pédagogiques sans savoir lesquels viennent de l'outil, des tableaux d'alignement produits avec et sans le skill de conception pour un même cours de mécanique.

## Pour Forge

- **skill de conception** : analyse puis objectifs puis alignement (niveau D) ; guidage modulé selon l'expérience (niveau D). Les garde-fous décidés pour la 0.4 (gabarit, plusieurs tirages, grille de relecture) répondent à la réserve 2 ([grossmann2025](grossmann2025.md), [kolagar2025](../M_alignment/kolagar2025.md)).
- **TrameForge** : tableau d'alignement entier, visible et modifiable (niveau D) ; voir aussi [reynolds2016](../L_demarches/reynolds2016.md) et [wang2012](../M_alignment/wang2012.md).
- Inversion d'expertise : même idée chez les concepteurs ([luo2024](luo2024.md)).
