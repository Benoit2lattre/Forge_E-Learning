---
cle: grugeon2023
reference: "Grugeon-Allys, B., Chenevotot-Quentin, F., & Pilet, J. (2023). Apports de modèles didactiques pour concevoir des parcours adaptatifs dans un environnement numérique. Recherches en didactique des mathématiques, 43(3), 283-323."
doi: ""
axe: [K3, J2]
type_etude: "article de conception (modèles didactiques de deux environnements, Pépite et MindMath), sans données d'usage ni d'apprentissage"
public: "élèves de collège et de seconde (12 à 16 ans), algèbre élémentaire et géométrie plane"
lecture: "texte complet, 02/12/2026 (PDF du site de la revue, 41 pages)"
regles:
  - outil: DiagForge
    regle: "coder chaque réponse d'un test diagnostique sur plusieurs critères (validité, usage des notations, passage d'une représentation à l'autre, type de raisonnement, calcul) plutôt qu'en juste ou faux, puis résumer l'étudiant par un mode dominant par domaine"
    niveau: D
    transferabilite: moyenne
    note: "test Pépite : 10 tâches, 27 items, profil en trois modes (calcul, usage, traduction) ; seuils fixés a priori avec des enseignants ; fiabilité du codage non rapportée"
  - outil: DiagForge
    regle: "après un test diagnostique, regrouper automatiquement les étudiants de profils proches et proposer à l'enseignant un parcours d'exercices par groupe, qu'il garde la main pour organiser"
    niveau: D
    transferabilite: forte
    note: "fonction de Pépite utilisée par des enseignants jusqu'en 2019 ; effet non évalué dans l'article"
  - outil: ExoForge
    regle: "décliner un même test ou une même fiche à plusieurs niveaux en gardant les mêmes types de tâches et en changeant les valeurs des variables (structure de l'expression, grandeurs, nombre de lettres, transformations demandées)"
    niveau: D
    transferabilite: forte
    note: "trois versions du test Pépite générées ainsi pour trois niveaux"
---

# Modèles didactiques pour des parcours adaptatifs : Pépite et MindMath (Grugeon-Allys et al., 2023)

Grugeon-Allys, B., Chenevotot-Quentin, F., & Pilet, J. (2023). Apports de modèles didactiques pour concevoir des parcours adaptatifs dans un environnement numérique. *Recherches en didactique des mathématiques*, 43(3), 283-323.

**En une phrase.** Trois didacticiennes des mathématiques présentent les modèles du savoir, de l'apprenant et des tâches qui fondent deux environnements de diagnostic et de parcours d'exercices en algèbre et en géométrie au collège : Pépite (test diagnostique, profils, groupes et parcours proposés à l'enseignant) et MindMath (parcours adaptatifs automatiques), et montrent que l'approche se transpose de l'algèbre à la géométrie.

## La source

| | |
| --- | --- |
| **Équipe** | Laboratoire de didactique André Revuz (Paris-Est Créteil, Lille) ; trente ans de travaux sur Pépite, en collaboration avec des informaticiens (LIP6). |
| **Nature** | Académique ; projets Pépite et MindMath (avec des entreprises pour le second) ; les autrices décrivent leurs propres modèles. |
| **Support** | *Recherches en didactique des mathématiques* (La Pensée sauvage), revue de référence du domaine ; PDF en accès libre sur le site de la revue. |
| **Audience** | 1 citation (OpenAlex, 02/12/2026). |
| **Reproductibilité** | Moyenne : critères de codage (tableau 2), variables de tâches (tableau 1) et algorithme du mode « usage de l'algèbre » (annexe) publiés ; aucune donnée d'élèves. |

**Référence.** Le plan de téléchargement indiquait Grugeon, Chenevotot et Pilet, p. 285-325 ; le PDF donne Grugeon-Allys, Chenevotot-Quentin et Pilet, p. 283-323. Une communication plus courte de même titre (EMF 2025) a sa propre fiche : [grugeonallys2025](grugeonallys2025.md).

## Ce que fait l'étude

- **Situation** (p. 285-292) : Pépite (diagnostic en algèbre, profils, groupes, parcours papier proposés à l'enseignant, diffusé jusqu'en 2019 sur LaboMep puis WIMS) et MindMath (parcours adaptatifs et rétroactions automatiques, algèbre et géométrie) ; comparaison avec d'autres environnements (Cartographie des savoirs, Smart Enseigno, Aplusix, GeoGebraTUTOR, QED-Tutrix) ; trois questions : quels modèles, quelle granularité du profil, quelle transférabilité.
- **Exemple fondateur** (p. 292-294) : tâche « produire une expression de l'aire d'un rectangle » ; réponses 5x² (concaténation arithmétique) et x + 2 × x + 3 (parenthèses absentes) interprétées comme deux rapports différents à l'algèbre.
- **Modèles** (p. 294-300) : savoir décrit en praxéologies emboîtées (modèle praxéologique de référence) ; apprenant décrit par un mode de justification (conforme, en construction, ancien) par praxéologie locale ; tâches décrites par des variables.
- **Pépite** (p. 300-307) : test de 10 tâches et 27 items, trois versions générées pour trois niveaux (tableau 1) ; codage multicritère de chaque réponse (tableau 2) ; profil (calcul, usage, traduction) calculé avec des seuils fixés avec des enseignants ; groupes de profils proches et parcours par groupe.
- **MindMath** (p. 307-315) : générateurs de types de tâches et variables, parcours ancien → pivot → cible, transposition à la géométrie (construction de figures).

## Résultats

Aucun résultat empirique : l'article décrit les modèles et revendique leur cohérence, leur calculabilité et leur transférabilité de l'algèbre à la géométrie (p. 315-317). Les autrices précisent ne traiter ni du développement informatique, ni des usages, ni d'expérimentations.

## Avis critique

**Apport.** Version complète et documentée de ce que la communication EMF résume : on y trouve le test diagnostique de Pépite, le codage multicritère des réponses, les profils et surtout la proposition de **groupes de profils** remis à l'enseignant, qui garde l'organisation de la différenciation. C'est une piste concrète pour DiagForge, compatible avec la décision de la 0.4 de ne pas adapter automatiquement les parcours.

**Points forts**
- Modèles publiés en détail (tableaux, annexe).
- Positionnement honnête par rapport aux environnements voisins.
- Choix de granularité argumenté (un mode par domaine, pas une étiquette par item).

**Réserves**
1. **Majeure** — Aucune donnée : ni la fiabilité du codage des réponses (accord entre codeurs ou entre l'algorithme et un enseignant), ni l'effet des groupes et parcours sur l'apprentissage.
2. **Importante** — Les seuils du calcul de profil sont fixés « a priori » avec des enseignants ; leur pertinence n'est pas vérifiée.
3. **Importante** — Collège ; la transposition à l'algèbre et à la mécanique du supérieur suppose de reconstruire les modes de justification de chaque domaine.
4. **Mineure** — Erreurs de pagination et de noms d'autrices dans le plan de téléchargement (voir plus haut).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Un codage multicritère des réponses donne un profil exploitable | D | Modèle et exemples, pas de mesure de fiabilité |
| Regrouper les élèves par profil aide l'enseignant à différencier | D | Usage décrit, non évalué |
| Les modèles se transposent d'un domaine à l'autre | D | Démontré sur la géométrie par construction, pas par des résultats |

**Transférabilité** : moyenne. La démarche (types de tâches, variables, codage multicritère, groupes) se transpose ; les catégories d'erreurs sont propres à l'algèbre du collège.

**Pour conclure, il faudrait** coder avec deux enseignants les réponses d'une promotion à un test diagnostique de prérequis de mécanique (calcul vectoriel, dérivées), mesurer leur accord, puis vérifier si des groupes formés à partir de ces codes diffèrent dans la suite du cours.

## Pour Forge

- **DiagForge** : codage multicritère et profil par domaine ; groupes de profils proposés à l'enseignant (niveau D) ; rejoint le rôle de diagnostic des prérequis décidé pour la trame (décisions g) et la lecture des quiz d'ouverture.
- **ExoForge** : versions d'un même test par niveau en changeant les variables (niveau D) ; voir [grugeonallys2025](grugeonallys2025.md).
- Parcours : axe K ([scheiter2007](scheiter2007.md)) ; sur la même équipe : `lesnescuisiniez2019` (P2).
