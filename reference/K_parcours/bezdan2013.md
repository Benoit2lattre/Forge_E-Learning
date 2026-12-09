---
cle: bezdan2013
reference: "Bezdan, E., Kester, L., & Kirschner, P. A. (2013). The influence of node sequence and extraneous load induced by graphical overviews on hypertext learning. Computers in Human Behavior, 29(3), 870-880."
doi: 10.1016/j.chb.2012.12.016
axe: [K2]
type_etude: essai randomisé individuel en laboratoire, plan 2 × 2 (vue d'ensemble cliquable ou non × navigation restreinte ou libre), une séance d'une heure au plus
public: 73 étudiants de 3e année de licence en sciences de l'éducation (université de Gand), cours d'initiation à la gestion de projet (planning, chemin critique) en 15 pages
lecture: texte complet (version prépublication du dépôt de l'Open Universiteit, 41 pages), 25/11/2026
regles:
  - outil: CapsuleForge
    regle: "donner une vue d'ensemble (plan hiérarchique des sections) consultable à tout moment, mais ne pas obliger à repasser par le plan entre deux sections"
    niveau: D
    transferabilite: moyenne
    note: "plan obligatoire et navigation restreinte : test 1 = 7,94 sur 10 contre 9,12 avec plan obligatoire et navigation libre (d ≈ 0,89 [calcul]) ; effet absent au test 2, écarté par les auteurs"
  - outil: CapsuleForge
    regle: "pour guider l'ordre de lecture, mettre en bas de chaque section des liens vers les sections voisines dans la hiérarchie (parente, suivantes) plutôt que vers toutes les sections"
    niveau: C
    transferabilite: moyenne
    note: "la restriction aux sections voisines rend l'ordre de lecture plus proche de l'ordre de référence (effet principal, p. 21-22 du manuscrit) ; effet sur la compréhension non établi"
  - outil: DiagForge
    regle: "mesurer la cohérence d'un parcours de lecture par la distance d'édition (Levenshtein) entre l'ordre des premières visites et l'ordre de référence du scénario"
    niveau: C
    transferabilite: forte
    note: "méthode décrite p. 17-19 du manuscrit ; mesure de processus, pas d'apprentissage"
---

# Vue d'ensemble cliquable ou non, navigation restreinte ou libre (Bezdan et al., 2013)

Bezdan, E., Kester, L., & Kirschner, P. A. (2013). The influence of node sequence and extraneous load induced by graphical overviews on hypertext learning. *Computers in Human Behavior*, 29(3), 870-880. [DOI](https://doi.org/10.1016/j.chb.2012.12.016)

*Lu dans la version prépublication déposée par l'Open Universiteit ; les pages citées sont celles du manuscrit (« ms. »), pas celles de la revue.*

**En une phrase.** Avec un hypertexte de 15 pages organisé par un plan hiérarchique, 73 étudiants ont été répartis entre un plan cliquable qu'il faut rouvrir entre deux pages ou un plan simplement consultable, et une navigation limitée aux pages voisines ou libre ; la restriction et le plan cliquable rendent l'ordre de lecture plus cohérent, mais la compréhension au premier test est la plus basse quand on cumule plan obligatoire et restriction (7,94 sur 10 contre environ 9,1 pour les meilleures conditions), et le second test ne montre aucune différence.

## La source

| | |
| --- | --- |
| **Équipe** | Centre for Learning Sciences and Technologies, Open Universiteit (Pays-Bas) : Kirschner et Kester, auteurs reconnus sur la charge cognitive et la conception pédagogique. |
| **Nature** | Académique ; financement non rapporté ; participants volontaires rémunérés par un bon de 10 € (ms. p. 12). Pas de déclaration d'intérêts dans la prépublication. |
| **Support** | *Computers in Human Behavior* (Elsevier). |
| **Audience** | 32 citations (OpenAlex, 25/11/2026). |
| **Reproductibilité** | Moyenne : conditions, mesures, calcul de cohérence et exemple de question décrits (ms. p. 12-19) ; matériel complet, tests et données non publiés ; effectifs par condition non donnés. La démarche se refait ; les moyennes du tableau 2 se lisent, les tests ne se recalculent pas. |

## Ce que fait l'étude

- **Matériel** (ms. p. 12-15) : cours d'initiation à la gestion de projet, 15 pages (environ 3 300 mots), du général (procédure de planification) au précis (calcul de marge par la méthode du chemin critique). Un plan hiérarchique identique dans les quatre conditions.
- **Quatre conditions** (ms. p. 13-15) : plan **cliquable** (on n'accède aux pages que par le plan, qu'il faut rouvrir entre deux pages) ou **statique** (le plan s'ouvre à la demande, on navigue par des liens en bas de page) ; navigation **restreinte** (seulement vers la page parente et les pages filles de la dernière page lue) ou **libre**. En statique restreint, les liens de bas de page reproduisent exactement le plan ; en statique libre, chaque page renvoie à toutes les autres.
- **Mesures** (ms. p. 15-19) : traces (temps, ouvertures du plan, ouvertures de pages, ordre de lecture) ; cohérence = distance de Levenshtein entre l'ordre des premières visites et un ordre de référence (de haut en bas puis de gauche à droite), plus la distance est faible plus la lecture est cohérente ; effort mental déclaré toutes les 5 minutes (échelle de 9 points) ; deux QCM de 10 questions jugés équivalents (fidélité moitié-moitié 0,59), qui exigent de relier une page à des pages plus générales.
- **Déroulement** (ms. p. 16-17) : tirage au sort individuel ; un des deux QCM en prétest ; tutoriel de navigation ; une heure au plus, sans notes ; puis les deux QCM en post-test.
- **Analyse** (ms. p. 17-19) : ANOVA 2 × 2 ; exclusion des participants ayant lu moins de 10 pages et d'un participant aberrant (ms. p. 19).

## Résultats

| Moyenne (écart-type), tableau 2 (ms. p. 37) | Cliquable restreint | Cliquable libre | Statique restreint | Statique libre |
| --- | --- | --- | --- | --- |
| Ouvertures du plan (racine carrée) | 6,25 (1,08) | 5,05 (0,69) | 3,40 (0,89) | 3,42 (1,03) |
| Distance à l'ordre de référence (plus bas = plus cohérent) | 1,11 (0,90) | 1,80 (0,91) | 1,50 (1,30) | 2,74 (0,93) |
| Post-test 1 (sur 10) | 7,94 (1,60) | 9,12 (0,99) | 9,05 (1,36) | 8,26 (1,45) |
| Post-test 2 (sur 10) | 8,06 (1,71) | 7,76 (1,89) | 8,40 (1,14) | 8,37 (1,12) |

- Prétest et temps passé : pas de différence entre groupes (ms. p. 20).
- Cohérence : meilleure avec le plan cliquable (F(1, 69) = 7,85, p = 0,009) et avec la restriction (F(1, 69) = 17,32, p < 0,001), sans interaction (ms. p. 21-22).
- Post-test 1 : interaction significative (F(1, 69) = 10,47, p = 0,002, ηp² = 0,13) ; cliquable restreint plus bas que cliquable libre (p = 0,009) et que statique restreint (p = 0,012) (ms. p. 23-24). Écart cliquable libre contre cliquable restreint : d ≈ 0,89 ; statique restreint contre statique libre : d ≈ 0,56 [calcul, écart-type commun supposant des groupes égaux].
- Post-test 2 : aucune différence (ms. p. 24) ; les auteurs l'écartent de la discussion (moins de temps et d'effort sur ce test, familiarité supposée, ms. p. 25).
- Effort mental pendant l'étude : augmente avec le temps (p = 0,012), plus nettement dans les conditions cliquable restreint et statique libre, sans interaction significative (ms. p. 22-23, fig. 5).

## Avis critique

**Apport.** L'étude distingue deux effets d'une vue d'ensemble qu'on confond souvent : elle guide l'ordre de lecture (plus de cohérence), mais l'obligation d'y repasser sans cesse, combinée à une restriction, peut gêner. Pour CapsuleForge, elle suggère un plan toujours disponible mais facultatif, et des liens de section à section qui suivent la hiérarchie. Elle fournit aussi une mesure simple de cohérence de parcours, réutilisable dans DiagForge.

**Points forts**
- Plan factoriel qui sépare le type de plan et la restriction ; même contenu et même plan partout.
- Mesures de processus (ordre de lecture, ouvertures du plan) en plus de la compréhension.
- Questions de compréhension qui exigent de relier des pages entre elles.

**Réserves**
1. **Majeure** — Le résultat sur la compréhension repose sur un seul des deux tests : le second, présenté comme équivalent, ne montre rien et est écarté après coup (ms. p. 25). De plus, l'un des deux tests avait servi de prétest, sans que l'on sache lequel ni s'il a été alterné ; les participants revoyaient donc un test déjà passé.
2. **Importante** — Effets plafonds (moyennes de 7,9 à 9,1 sur 10) et fidélité faible (0,59) ; effectifs par condition non donnés (environ 18 par groupe si les 73 sont répartis également [calcul]).
3. **Importante** — Exclusions incohérentes : le texte annonce six exclusions, en détaille cinq, puis une septième (ms. p. 19), alors que les degrés de liberté (F(1, 69), t(72)) correspondent à 73 participants analysés. Une différence à p = 0,053 est dite significative (ms. p. 23).
4. **Importante** — Le mécanisme avancé (usage redondant du plan qui charge la mémoire) n'est pas démontré : l'effort mental ne diffère pas significativement entre conditions.
5. **Mineure** — La discussion contredit le tableau 2 : elle dit la condition cliquable libre moins cohérente que la statique libre (1,80 contre 2,74, donc plus cohérente) et associe la condition statique libre à une compréhension élevée (8,26, avant-dernière) (ms. p. 25-26).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Restreindre la navigation aux pages voisines rend l'ordre de lecture plus cohérent | C | Effet principal net, un seul essai en laboratoire |
| Un plan qu'il faut rouvrir entre chaque page, combiné à une restriction, nuit à la compréhension | D | Un test sur deux, l'autre nul et écarté ; plafond ; incohérences d'effectifs |
| Un ordre de lecture plus cohérent ne suffit pas à mieux comprendre | D | Interprétation des auteurs, fondée sur le même test |

**Transférabilité** : moyenne. Contenu technique proche du nôtre (planification, chemin critique), étudiants de L3 ; mais étudiants en sciences de l'éducation, une seule séance d'une heure, hypertexte de 15 pages et non capsule vidéo.

**Pour conclure, il faudrait** comparer, sur une capsule CapsuleForge en lecture détaillée, un plan des sections toujours visible mais facultatif et un plan par lequel il faut repasser entre deux sections, avec un test différé de transfert et la distance de Levenshtein à l'ordre prévu calculée par DiagForge.

## Pour Forge

- **CapsuleForge** : plan consultable à tout moment, jamais passage obligé (niveau D) ; liens de bas de section vers les sections voisines dans la hiérarchie (niveau C pour l'ordre de lecture).
- **DiagForge** : cohérence de parcours par distance de Levenshtein à l'ordre de référence (niveau C, mesure de processus).
- Concorde avec [Amadieu et al. (2010)](amadieu2010.md) (structure hiérarchique pour les novices) et nuance l'idée qu'une navigation plus guidée est toujours meilleure ; à rapprocher des formes de contrôle de [Landers et Reddock (2016)](landers2016.md), où la liberté d'ordre est neutre.
