---
cle: leppink2020
reference: "Leppink, J. (2020). In God we trust, all others bring data: A Bayesian approach to standard setting. Health Professions Education, 6(2), 291-299."
doi: 10.1016/j.hpe.2020.01.003
axe: [P3]
type_etude: proposition de méthode avec un exemple chiffré, sans comparaison empirique
public: examens de QCM en médecine, petites promotions
lecture: texte complet, 09/12/2026
regles:
  - outil: DiagForge
    regle: "pour une petite promotion, calculer les taux de réussite des éléments réutilisés en cumulant les copies des années précédentes et de l'année en cours, et en tirer un repère (par exemple une part fixée du taux de réussite moyen cumulé), présenté avec son intervalle"
    niveau: D
    transferabilite: moyenne
    note: "méthode bayésienne (loi bêta, part de 80 % de la médiane a posteriori) illustrée sur un exemple ; jamais comparée à d'autres méthodes"
  - outil: DiagForge
    regle: "garder, élément par élément, l'historique des taux de réussite d'une année sur l'autre, pour composer des épreuves de difficulté comparable et alimenter les repères"
    niveau: D
    transferabilite: forte
---

# Une méthode bayésienne de seuil pour les petites promotions (Leppink, 2020)

Leppink, J. (2020). In God we trust, all others bring data: A Bayesian approach to standard setting. *Health Professions Education*, 6(2), 291-299. [DOI](https://doi.org/10.1016/j.hpe.2020.01.003)

**En une phrase.** L'auteur propose de cumuler les réponses aux questions sur les promotions passées et la promotion en cours pour estimer, par mise à jour bayésienne, le taux de réussite attendu de l'épreuve, puis de fixer le seuil à 80 % de cette valeur ; la méthode vise les petites promotions et les écoles sans jury.

## La source

| | |
| --- | --- |
| **Équipe** | Leppink, méthodologiste, école de médecine de Hull York (Royaume-Uni). |
| **Nature** | Académique ; méthode proposée par l'auteur. |
| **Support** | *Health Professions Education* (Elsevier, libre accès). |
| **Audience** | 6 citations (OpenAlex, 09/12/2026). |
| **Reproductibilité** | Bonne : calculs entièrement décrits (p. 292-294), réalisables dans un logiciel libre (JASP). |

## Ce que fait l'étude

- **Principe** (p. 292-293) : chaque réponse à une question est un succès ou un échec ; en partant d'une loi a priori uniforme et en ajoutant les succès et échecs observés sur les promotions passées puis présente, on obtient une loi a posteriori du taux de réussite.
- **Correction** (p. 294) : les réponses d'un même étudiant ne sont pas indépendantes ; le nombre de succès et d'échecs est réduit selon une corrélation intraclasse supposée (0,10 dans l'exemple).
- **Seuil** (p. 294) : 80 % de la médiane a posteriori ; par exemple une médiane de 62,5 % donne un seuil de 50 %.
- **Discussion** (p. 295-298) : dix objections examinées (origine du 80 %, dépendance aux données passées, épreuves très difficiles), et pistes de recherche.

## Résultats

- Dans l'exemple, la médiane a posteriori change à peine selon la corrélation supposée (0, 0,10 ou 0,20), même avec de petites promotions, car les questions cumulent beaucoup de réponses (p. 297).
- Le 80 % est un choix de l'auteur, présenté comme un compromis entre échouer des étudiants suffisants et laisser passer des insuffisants (p. 294, 296).
- L'auteur recommande de composer chaque épreuve à partir des questions déjà utilisées pour en maîtriser la difficulté (p. 297-298).

## Avis critique

**Apport.** L'idée utile pour une petite promotion est de ne pas recalculer un repère sur 30 ou 40 copies seulement, mais d'utiliser l'historique des mêmes éléments ; elle rejoint le calibrage local de [Taylor (2011)](taylor2011.md).

**Réserves**
1. **Majeure** — Aucune comparaison avec d'autres méthodes ni critère de validité ; l'exemple illustre le calcul.
2. **Importante** — Le seuil est relatif à la réussite moyenne : une épreuve facile donne un seuil plus haut, ce que l'auteur assume (p. 297).
3. **Mineure** — questions à choix multiples (QCM) notées juste ou faux ; pour des éléments à 0, 50 ou 100 %, il faudrait un modèle adapté.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Cumuler les données passées stabilise l'estimation pour une petite promotion | C | Raisonnement statistique, illustré sur un exemple |
| 80 % de la médiane a posteriori donne un seuil adapté | D | Choix de l'auteur |

**Transférabilité** : moyenne : historique des éléments disponible si les barèmes sont réutilisés d'une année sur l'autre.

**Sous-axe** : la méthode est une méthode de seuil (P2), mais son objet est la petite promotion ; elle est rangée en P3 pour cette raison.

**Pour conclure, il faudrait** cumuler sur trois ou quatre ans les taux de réussite des éléments réutilisés d'un cours, comparer le repère obtenu au seuil retenu chaque année, et regarder sa stabilité.

## Pour Forge

- **DiagForge** : repère tiré des taux de réussite cumulés sur plusieurs années (niveau D).
- **DiagForge** : historique des taux de réussite par élément (niveau D).
- Renvois : [Taylor (2011)](taylor2011.md) ; [McLachlan et al. (2021)](mclachlan2021.md) ; [Vaheoja (2022)](vaheoja2022.md).
