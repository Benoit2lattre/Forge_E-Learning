---
cle: stathakarou2018
reference: "Stathakarou, N., Scully, M. L., Kononowicz, A. A., Henningsohn, L., Zary, N., & McGrath, C. (2018). MOOC Learners' Engagement with Two Variants of Virtual Patients: A Randomised Trial. Education Sciences, 8(2), 44."
doi: 10.3390/educsci8020044
axe: [K1]
type_etude: essai randomisé individuel (test A/B de la plateforme edX) dans un MOOC, mesure par traces (achèvement d'un patient virtuel), sans mesure d'apprentissage
public: 378 participants d'un MOOC d'introduction à l'urologie (Karolinska Institutet, edX, 2015) ; public ouvert (172 pays, âge médian 30 ans), formation non rapportée
lecture: texte complet, 25/11/2026
regles:
  - outil: ExoForge
    regle: "pour un exercice de décision à embranchements fait en autonomie, proposer d'abord une version linéaire (questions à choix avec retour correctif), et réserver l'embranchement à un second passage ou à un exercice facultatif"
    niveau: D
    transferabilite: moyenne
    note: "suggestion des auteurs (p. 7), non testée ; l'abandon plus fréquent de la version à embranchements est observé (niveau C)"
  - outil: DiagForge
    regle: "pour un exercice ou un parcours à embranchements, mesurer l'abandon en distinguant : ouvert sans commencer, commencé sans finir, fini en ligne droite, fini avec retours en arrière, et le nombre de tentatives"
    niveau: C
    transferabilite: forte
    note: "typologie en huit motifs (fig. 2, tableau 1, p. 5) ; 54 des 71 abandons n'ont jamais commencé le cas [décompte]"
  - outil: CapsuleForge
    regle: "dans un parcours à embranchements, garder l'historique des choix et permettre de revenir à une étape précédente"
    niveau: D
    transferabilite: moyenne
    note: "62 des 307 participants qui finissent reviennent en arrière [décompte] ; usage observé, effet non mesuré"
---

# Patient virtuel à embranchements ou linéaire dans un MOOC : qui abandonne ? (Stathakarou et al., 2018)

Stathakarou, N., Scully, M. L., Kononowicz, A. A., Henningsohn, L., Zary, N., & McGrath, C. (2018). MOOC Learners' Engagement with Two Variants of Virtual Patients: A Randomised Trial. *Education Sciences*, 8(2), 44. [DOI](https://doi.org/10.3390/educsci8020044)

**En une phrase.** Dans un MOOC d'urologie, 378 participants tirés au sort ont reçu le même cas clinique soit en version à embranchements (on choisit et on voit les conséquences), soit en version linéaire où les embranchements sont remplacés par des QCM avec retour correctif ; parmi ceux qui ont commencé le cas, 16 sur 165 abandonnent la version à embranchements contre 1 sur 159 la version linéaire (p = 0,000253), sans aucune mesure de ce qui a été appris.

## La source

| | |
| --- | --- |
| **Équipe** | Karolinska Institutet (Stockholm, département LIME et chirurgie urologique), université technologique de Nanyang (Singapour), université Jagellonne (Cracovie), université de Stockholm ; équipe qui développe et étudie les patients virtuels (OpenLabyrinth) et leur intégration dans les MOOC depuis 2014. |
| **Nature** | Académique ; financement non rapporté ; pas de conflit d'intérêts déclaré (p. 7). Les auteurs ont conçu le MOOC et le patient virtuel qu'ils évaluent. |
| **Support** | *Education Sciences* (MDPI), libre accès ; reçu le 6 mars, accepté le 27 mars 2018. |
| **Audience** | 14 citations (OpenAlex, 25/11/2026). |
| **Reproductibilité** | Moyenne : tirage, plateforme, mesure et test décrits (p. 3-4), extrait des deux graphes (fig. 1) ; cas complet, données et effectifs par groupe au tirage non publiés. La démarche se refait ; le test du tableau 2 se recalcule. |

## Ce que fait l'étude

- **Contexte** (p. 2-3) : MOOC « Introduction to Urology » sur edX, cinq semaines à l'automne 2015 ; 4 925 inscrits, 1 349 connectés la semaine 2, 378 ont ouvert le patient virtuel (p. 4).
- **Deux versions** (p. 3, fig. 1) : même patiente (hématurie, cancer de la vessie), même fin unique. VP1 : nombreux points d'embranchement, on choisit une option et on voit la suite qui en découle (retour intrinsèque) ; le graphe contient des boucles. VP2 : le chemin principal de VP1, où chaque embranchement est remplacé par un QCM avec retour correctif immédiat. Dans les deux, on peut consulter l'historique et revenir en arrière.
- **Achèvement** (p. 3) : un code à quatre chiffres donné au dernier nœud, à saisir dans edX, rapporte des crédits ; l'activité n'est pas obligatoire.
- **Tirage** (p. 4) : test A/B d'edX, participants en aveugle, forum désactivé dans cette section.
- **Analyse** (p. 4) : typologie des parcours à partir des traces (abandon ou achèvement, nombre de tentatives, commencé ou non, parcours linéaire ou avec retours) ; khi-deux sur l'abandon, en excluant ceux qui n'ont jamais commencé le cas.

## Résultats

| Motif (tableau 1, p. 5) | 1 tentative | Plus d'une tentative |
| --- | --- | --- |
| Abandon sans commencer | 51 | 3 |
| Abandon après avoir commencé | 14 | 3 |
| Fini en ligne droite | 209 | 36 |
| Fini avec retours en arrière | 46 | 16 |

| Abandon parmi ceux qui ont commencé (tableau 2, p. 6) | Oui | Non | Taux |
| --- | --- | --- | --- |
| VP1, à embranchements | 16 | 149 | 9,7 % [calcul] |
| VP2, linéaire avec QCM | 1 | 158 | 0,6 % [calcul] |

- Khi-deux : p = 0,000253 (p. 6). 307 participants sur 378 finissent le cas (81 %) ; 76 % des abandons n'ont jamais commencé (p. 6).
- Les 54 participants qui n'ont jamais commencé (51 + 3 [décompte]) sont exclus du test ; leur répartition entre les deux versions n'est pas donnée.
- Aucune mesure de connaissances, de raisonnement clinique, de temps passé ni de satisfaction n'est rapportée.

## Avis critique

**Apport.** C'est l'un des rares essais randomisés qui comparent un parcours à embranchements et sa version linéaire dans un cours en ligne suivi en autonomie, à grande échelle. Il donne un signal clair sur l'abandon de l'activité (environ 10 % contre moins de 1 %) et une typologie simple des parcours par traces, directement réutilisable dans DiagForge.

**Points forts**
- Tirage au sort individuel par la plateforme, en aveugle, dans un vrai cours.
- Même contenu de départ : VP2 est construit à partir du chemin principal de VP1.
- Typologie des comportements (tentatives, retours en arrière) qui sépare l'abandon avant et après le début.

**Réserves**
1. **Majeure** — Plusieurs variables changent en même temps : l'embranchement, mais aussi la nature du retour (conséquence intrinsèque contre correction immédiate), la longueur (VP1 a plus de nœuds et des boucles, fig. 1) et donc le temps nécessaire. Les auteurs attribuent la différence aux seuls embranchements (p. 6), puis parlent de cas « qui demandent moins de temps » (résumé, p. 1) ou « moins d'effort » (p. 6) sans avoir mesuré ni l'un ni l'autre.
2. **Majeure** — Aucune mesure d'apprentissage : on ne sait pas si ceux qui finissent la version à embranchements apprennent plus ou moins. L'abandon d'une activité facultative n'est pas l'abandon du MOOC, ce que les auteurs reconnaissent (p. 7).
3. **Importante** — Effectifs au tirage non donnés et exclusion des 54 participants qui n'ont pas commencé sans répartition par groupe ; résultat porté par 17 abandons au total. Un seul cas clinique (p. 7) ; motivation et formation des participants non recueillies.
4. **Mineure** — Public ouvert et hétérogène (étudiants, professionnels, patients), loin d'une promotion inscrite et notée.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Dans un MOOC, la version à embranchements est plus souvent abandonnée que la version linéaire avec QCM | C | Un essai randomisé, mais variables confondues (retour, longueur) et peu d'événements |
| L'embranchement en lui-même cause l'abandon | D | Non isolé du type de retour et de la longueur |
| Commencer par des cas linéaires avant les cas à embranchements aide les novices | D | Suggestion des auteurs, non testée |

**Transférabilité** : moyenne. Activité facultative, en autonomie, en ligne : proche des exercices de décision ExoForge ; mais public ouvert de MOOC en santé, et seule la participation est mesurée.

**Pour conclure, il faudrait** proposer, sur un exercice de choix de méthode en mécanique (par exemple choisir l'isolement ou le théorème à appliquer), une version à embranchements et une version linéaire de même longueur et avec le même retour correctif, tirées au sort, et mesurer l'abandon, le temps et un test différé.

## Pour Forge

- **ExoForge** : version linéaire d'abord, embranchements ensuite ou en facultatif (niveau D, appuyé sur un abandon observé de niveau C).
- **DiagForge** : typologie des parcours par traces, abandon avant et après le début, retours en arrière, tentatives (niveau C).
- **CapsuleForge** : historique des choix et retour en arrière dans un parcours à embranchements (niveau D).
- Concorde avec [Lacey et al. (2024)](lacey2024.md) : les embranchements n'apportent pas de gain démontré et posent des problèmes d'usage ; à confronter à Poulton et al. (2014, cité p. 6, non lu), où le patient virtuel à embranchements remplaçait un cas papier en apprentissage par problèmes.
