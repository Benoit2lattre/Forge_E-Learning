---
cle: celik2016
reference: "Celik, D., & Magoulas, G. D. (2016). A review, timeline, and categorization of learning design tools. In D. K. W. Chiu et al. (Eds.), Advances in Web-Based Learning – ICWL 2016 (Lecture Notes in Computer Science, vol. 10013, pp. 3-13). Springer."
doi: 10.1007/978-3-319-47440-3_1
axe: [J2]
type_etude: revue descriptive (inventaire) de 29 outils de conception de scénarios, grille de 12 dimensions, sans méthode de recherche rapportée ; acte de conférence
public: outils destinés aux enseignants (tous niveaux) ; pas de participants
lecture: texte complet (épreuve d'auteur, dépôt Birkbeck, pages 1-11), 25/11/2026
regles:
  - outil: TrameForge
    regle: "importer et exporter le scénario dans un format texte ouvert et documenté (le YAML de CapsuleForge), et déployer vers Moodle (SCORM, H5P) sans ressaisie"
    niveau: D
    transferabilite: forte
    note: "11 outils sur 27 décrits déploient vers Moodle, 2 vers SCORM [décompte] ; inventaire, pas une preuve d'effet"
  - outil: DiagForge
    regle: "prévoir dès la conception le retour des traces des étudiants vers le scénario : c'est la fonction la plus rare des outils recensés"
    niveau: D
    transferabilite: forte
    note: "8 outils sur 27 décrits ont une entrée « learning analytics », un seul (LAMS) suit la progression des étudiants [décompte]"
---

# Inventaire et classement des outils de conception de scénarios (Celik et Magoulas, 2016)

Celik, D., & Magoulas, G. D. (2016). A review, timeline, and categorization of learning design tools. In *Advances in Web-Based Learning – ICWL 2016* (LNCS 10013, pp. 3-13). Springer. [DOI](https://doi.org/10.1007/978-3-319-47440-3_1)

**En une phrase.** Les auteurs décrivent 29 outils de conception de scénarios (2003-2015) selon une grille de 12 dimensions (portée, date, public, import-export, déploiement sur plateforme, langage, modèle d'activité et de flux, traces d'apprentissage, forme logicielle, interface, prérequis techniques) et les classent en cinq catégories, dont 18 outils d'auteur et de partage ; l'article ne dit pas comment les outils ont été trouvés et ne compare pas leur usage.

Le PDF lu est l'épreuve d'auteur déposée à Birkbeck (pages 1 à 11) ; la version publiée occupe les pages 3 à 13. Les pages citées sont celles de l'épreuve.

## La source

| | |
| --- | --- |
| **Équipe** | Knowledge Lab, Birkbeck College (université de Londres), informatique ; G. Magoulas est coauteur du Learning Designer, l'un des outils recensés (référence 3). |
| **Nature** | Académique ; pas de financement ni de conflit d'intérêts déclarés. |
| **Support** | Actes de la conférence ICWL 2016 (*Lecture Notes in Computer Science*, Springer) ; relecture d'acte. |
| **Audience** | 39 citations (OpenAlex, 25/11/2026). |
| **Reproductibilité** | Faible : ni bases interrogées, ni mots-clés, ni critères d'inclusion ; la source de chaque case des tableaux n'est pas donnée, et « N/A » ne distingue pas « absent » de « inconnu ». Le classement ne se vérifie pas sans refaire tout le relevé. |

## Ce que fait l'étude

- **Grille** (tableau 1, p. 3) : reprise du cadre de Britain (2007), avec deux ajouts : traces d'apprentissage (*learning analytics*) et import, export et déploiement sur plateforme. Trois sections : propriétés générales (5 dimensions), conception (4), technique (3).
- **Catégories** (p. 3) : celles de Persico et Pozzi (2015), plus une : outils d'auteur et de partage ; outils de réflexion et planificateurs pédagogiques ; dépôts ; outils de diffusion ; planificateurs d'évaluation et traces.
- **Relevé** : tableaux 2 et 3 (outils d'auteur, p. 5-6), 4 (Map My Programme, p. 7), 5 (planificateurs, p. 7), 6 (GLUE!PS, p. 8), 7 (dépôts, p. 9) ; frise chronologique (figure 2, p. 4).

## Résultats

| Catégorie (figure 1, p. 4) | Outils | Exemples |
| --- | --- | --- |
| Auteur et partage | 18 | LAMS, eXeLearning, ILDE, Learning Designer, WebCollage, CADMOS, ScenEdit, CompendiumLD, Reload |
| Réflexion et planificateurs | 6 | Pedagogical Pattern Collector, PHOEBE, LdShake, OpenScenario, LAMS Activity Planner, PPM |
| Dépôts | 3 | Cloudworks, HEART, LDTool |
| Diffusion | 1 | GLUE!PS |
| Évaluation et traces | 1 | Map My Programme |

- **Langages** : IMS LD domine chez les outils d'auteur (tableaux 2 et 3) ; les autres utilisent du texte, des graphes, des patrons ou des cartes mentales.
- **Déploiement** : 11 outils sur les 27 décrits déploient vers Moodle, cible la plus fréquente ; 2 seulement vers SCORM (ILDE et eXeLearning) (tableaux 2, 3, 5 et 6) [décompte].
- **Traces d'apprentissage** : 8 outils sur les 27 décrits dans les tableaux ont une entrée autre que « N/A », souvent sans rapport avec les étudiants (relecture par les pairs, réflexion sur l'évaluation) ; seul LAMS « suit la progression d'un étudiant » (tableau 3, p. 6) [décompte].
- **Conclusion des auteurs** (p. 9) : ILDE est l'outil le plus récent et intègre les autres plutôt que d'en créer un de plus ; il faudrait comparer les pratiques des enseignants avec ces outils sur un même sujet, analyser leurs fondements pédagogiques et leur ergonomie.

## Avis critique

**Apport.** Une carte des outils existants et une grille de description réutilisable pour situer Forge : un outil d'auteur, à langage textuel (YAML), qui déploie vers Moodle (SCORM, H5P) et qui pourrait relier traces et scénario, fonction presque absente ailleurs.

**Points forts**
- Grille explicite, appliquée de façon homogène à chaque outil.
- Frise et catégories qui donnent une vue d'ensemble rapide du domaine.

**Réserves**
1. **Majeure** — Aucune méthode de recherche ni critère d'inclusion : on ne sait pas si l'inventaire est complet ni comment les cases ont été remplies (documentation, essai de l'outil ?).
2. **Importante** — Incohérences internes : la conclusion parle de 29 outils « toujours en fonctionnement » (p. 9) alors que 6 sont marqués « Not available » dans les tableaux (GLO Maker, DialogPLUS, MOT+, PHOEBE, OpenScenario, HEART) [décompte] ; les tableaux 2 et 3 décrivent 16 des 18 outils d'auteur (LAMS v2 et ScenEdit manquent) [décompte] ; plusieurs dates diffèrent entre la frise et les tableaux (MOT+ 2004 contre 2008, DialogPLUS 2008 contre 2006, PHOEBE 2008 contre 2006, LDTool 2006 contre 2008).
3. **Importante** — Ni usage ni évaluation : la revue décrit des fonctions annoncées, sans données sur l'adoption, l'ergonomie ou l'effet sur les cours.
4. **Mineure** — Épreuve d'auteur avec questions de l'éditeur non résolues (AQ1 à AQ3) ; un coauteur a codéveloppé un outil recensé.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Les outils de conception sont nombreux et hétérogènes, sans langage commun | C | Inventaire concordant avec Dagnino et al. (2018), mais non systématique |
| Les traces d'apprentissage sont presque absentes des outils | D | Décompte sur des tableaux non vérifiables, à la date de 2016 |

**Transférabilité** : moyenne. Inventaire daté (2016) ; plusieurs outils ont disparu depuis ; utile pour se situer, pas pour décider d'une règle de conception.

**Pour conclure, il faudrait** suivre la première piste des auteurs : faire construire la même capsule à quelques collègues dans deux outils (par exemple l'éditeur de Forge et eXeLearning) et comparer temps, erreurs et satisfaction.

## Pour Forge

- **TrameForge** : format texte ouvert en import et export, déploiement Moodle (SCORM, H5P) sans ressaisie (niveau D).
- **DiagForge** : relier les traces au scénario, fonction rare chez les outils recensés (niveau D) ; voir l'argument de [Dalziel et al. (2016)](dalziel2016.md).
- Outils à regarder pour Forge : eXeLearning (export SCORM, HTML5) et ILDE (intégration d'outils) ; ScenEdit, cité ici sans être décrit, est la référence francophone (Emin et al., 2010, priorité 3).
- À lire avec [Dagnino et al. (2018)](dagnino2018.md), qui recense ce que les enseignants attendent de ces outils.
