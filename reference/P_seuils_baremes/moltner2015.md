---
cle: moltner2015
reference: "Möltner, A., Tımbıl, S. et Jünger, J. (2015). The reliability of the pass/fail decision for assessments comprised of multiple components. GMS Zeitschrift für Medizinische Ausbildung, 32(4), Doc42."
doi: 10.3205/zma000984
axe: [P8]
type_etude: analyse d'un cas réel par modèle (méthode de Douglas et Mislevy, simulation de Monte-Carlo)
public: étudiants en médecine, université de Heidelberg ; trois épreuves d'un même module (147 étudiants)
lecture: "texte complet, version anglaise, 09/12/2026 (pagination « N/21 » du document)"
regles:
  - outil: DiagForge
    regle: "pour une validation qui exige de réussir séparément plusieurs épreuves, estimer l'exactitude et la constance de la décision globale, et non seulement la fidélité de chaque épreuve : avec peu d'échecs, des épreuves fidèles donnent une décision globale peu fiable"
    niveau: C
    transferabilite: moyenne
  - outil: DiagForge
    regle: "afficher l'effet des rattrapages sur la part d'étudiants sous le niveau requis qui finissent par valider : chaque nouvelle tentative augmente les admis à tort"
    niveau: C
    transferabilite: moyenne
    note: "estimation sous l'hypothèse d'un niveau inchangé entre les tentatives"
---

# Fiabilité de la décision quand plusieurs épreuves doivent être réussies (Möltner et al., 2015)

Möltner, A., Tımbıl, S. et Jünger, J. (2015). The reliability of the pass/fail decision for assessments comprised of multiple components. *GMS Zeitschrift für Medizinische Ausbildung*, 32(4), Doc42. [DOI](https://doi.org/10.3205/zma000984)

**En une phrase.** Pour un module de médecine qui exige de réussir séparément deux écrits et un examen clinique, chacun fidèle (plus de 0,75), la décision globale reste peu fiable (kappa de 0,47 à 0,49), et avec deux rattrapages par épreuve, un peu plus de la moitié des étudiants sous le niveau requis finissent par valider.

## La source

| | |
| --- | --- |
| **Équipe** | Centre de compétences pour les examens en médecine, université de Heidelberg. |
| **Nature** | Académique ; évaluation d'un module de la faculté des auteurs. |
| **Support** | *GMS Zeitschrift für Medizinische Ausbildung* (revue en libre accès de l'association allemande d'enseignement médical, article bilingue). |
| **Audience** | 10 citations (OpenAlex, 09/12/2026). |
| **Reproductibilité** | Moyenne : méthode publiée (Douglas et Mislevy, 2010), données agrégées (tableau 2) ; notes individuelles non publiées. |

## Ce que fait l'étude

- **Module** (p. 5-6) : médecine interne, médecine générale et biochimie clinique ; deux écrits et un examen clinique à stations, à réussir chacun ; deux reprises possibles par épreuve ; 147 étudiants ayant passé les trois épreuves.
- **Méthode** (p. 6) : on suppose une distribution normale conjointe des scores (après transformation) ; on en déduit les notes vraies, les étudiants « au niveau » et « sous le niveau », puis la part de décisions justes (exactitude) et la concordance avec une épreuve équivalente (constance), mesurées par le kappa de Cohen.

## Résultats

- **Épreuves seules** (p. 6, 8) : taux d'échec faibles (1 à 5 étudiants) ; environ un tiers des étudiants sous le niveau réussissent chaque épreuve ; 60 à 65 % des étudiants refusés réussiraient une épreuve équivalente (kappa de constance de 0,33 à 0,41).
- **Les trois épreuves exigées** (p. 6, 8) : 2,3 % des étudiants sont sous le niveau ; 17 % d'entre eux valident ; 3,5 % des étudiants au niveau échouent ; kappa d'exactitude 0,49, de constance 0,47.
- **Avec deux reprises par épreuve** (tableau 7, p. 8) : 53 % des étudiants sous le niveau valident finalement ; les étudiants au niveau qui échouent ne sont plus que 0,23 %.
- **Explication** (p. 8-9) : quand les échecs sont rares, la plupart des étudiants sous le niveau sont près du seuil ; un peu de chance suffit, et une très forte fidélité serait nécessaire.

## Avis critique

**Apport.** L'article montre sur un cas réel que la fiabilité d'une décision ne se lit pas sur celle des épreuves, et que les rattrapages déplacent fortement l'équilibre vers les admis à tort.

**Réserves**
1. **Importante** — Le modèle suppose une distribution normale conjointe et un niveau inchangé entre tentatives ; en réalité les étudiants travaillent pour le rattrapage (les auteurs le disent, p. 6).
2. **Importante** — Taux d'échec très faibles, typiques de la médecine ; avec 20 à 30 % d'échecs, les chiffres seraient différents.
3. **Mineure** — Un seul module, une session.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Des épreuves fidèles peuvent donner une décision globale peu fiable quand les échecs sont rares | B | Propriété statistique, illustrée sur un cas |
| Les rattrapages multiplient les admis à tort | C | Modèle sous hypothèse d'un niveau inchangé |

**Transférabilité** : moyenne : la logique (plusieurs épreuves exigées, rattrapages) est celle des cours et blocs d'une école ; les taux d'échec y sont plus élevés.

**Pour conclure, il faudrait** appliquer la méthode aux notes d'un bloc d'école d'ingénieurs (épreuves, plancher, compensation, rattrapage) et comparer les taux d'erreur estimés aux décisions du jury.

## Pour Forge

- **DiagForge** : exactitude et constance de la décision globale (niveau C).
- **DiagForge** : effet des rattrapages sur les admis à tort (niveau C).
- Renvois : [Yocarini et al. (2018)](yocarini2018.md) ; [Tavakol et Doody (2015)](tavakol2015.md) pour l'erreur type ; [Brookhart et al. (2016)](brookhart2016.md).
