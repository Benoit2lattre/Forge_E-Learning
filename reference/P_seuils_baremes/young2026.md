---
cle: young2026
reference: "Young, N. T., Matz, R. L., Bell, E. F. et Hayward, C. (2026). Exploring how reducing the weight of low exam scores impacts average grades and equity gaps. Physical Review Physics Education Research, 22(2), 020110."
doi: 10.1103/ym5f-hs2g
axe: [P5]
type_etude: simulation sur données réelles (environ 6 000 étudiants, six ans) de trois règles d'agrégation des examens partiels
public: étudiants de physique d'introduction, grande université de recherche américaine
lecture: "texte complet, 09/12/2026 (article sans pagination lisible dans le texte extrait : sections, tableaux et figures cités)"
regles:
  - outil: DiagForge
    regle: "quand un cours comporte plusieurs épreuves, simuler les règles d'agrégation que l'enseignant envisage (retirer la note la plus basse, la remplacer par l'examen final si celui-ci est meilleur, pondérer davantage la meilleure note) et afficher le gain moyen et sa répartition selon le niveau des étudiants"
    niveau: C
    transferabilite: moyenne
    note: "simulation à comportement inchangé ; aucune réduction des écarts entre groupes"
---

# Retirer la plus basse note d'examen : effets sur les notes (Young et al., 2026)

Young, N. T., Matz, R. L., Bell, E. F. et Hayward, C. (2026). Exploring how reducing the weight of low exam scores impacts average grades and equity gaps. *Physical Review Physics Education Research*, 22(2), 020110. [DOI](https://doi.org/10.1103/ym5f-hs2g)

**En une phrase.** Appliquées après coup aux notes de six ans de physique d'introduction, trois règles qui réduisent le poids de la plus basse note d'examen partiel relèvent la moyenne (de 4,5 points au moins pour la plus généreuse, retirer la note la plus basse), surtout pour les étudiants faibles, mais ne réduisent pas les écarts entre groupes.

## La source

| | |
| --- | --- |
| **Équipe** | Physique et astronomie (université de Géorgie), centre d'innovation pédagogique et institut de recherche sociale (université du Michigan). |
| **Nature** | Académique ; données de l'établissement. |
| **Support** | *Physical Review Physics Education Research* (APS, libre accès). |
| **Audience** | 1 citation (OpenAlex, 09/12/2026). |
| **Reproductibilité** | Moyenne : modèles décrits, données non publiées. |

## Ce que fait l'étude

- **Données** (tableau I) : environ 6 000 étudiants, quatre organisations d'épreuves (trois à cinq partiels, avec ou sans examen final).
- **Règles comparées** : moyenne simple des partiels ; retrait de la plus basse note ; remplacement de la plus basse par l'examen final s'il est meilleur ; poids croissants de la plus basse à la plus haute note.
- **Analyse** : modèle mixte du gain de note selon la règle, le sexe, le groupe et la note finale.

## Résultats

- 43 % des étudiants ont une note plus basse au partiel suivant, 22 % une note plus haute (§ résultats A).
- Retirer la plus basse note donne le gain le plus fort dans toutes les organisations, d'au moins 4,5 points ; les trois règles ont des effets de petite taille (d de Cohen supérieur à 0,2, tableau IV, figure 2).
- Les étudiants qui ont les notes finales les plus basses gagnent le plus.
- Aucun signe de réduction des écarts entre groupes ; un léger avantage pour les étudiants par rapport aux étudiantes (figure 4, conclusion).

## Avis critique

**Apport.** L'étude chiffre une pratique courante et montre que son principal effet est de relever les notes basses, non de corriger un écart entre groupes.

**Réserves**
1. **Importante** — Expérience de pensée : les étudiants changeraient sans doute leur préparation si une note pouvait être retirée (les auteurs le disent, § VI).
2. **Importante** — Notation à lettres américaine, examens partiels nombreux.
3. **Mineure** — Les écarts entre groupes sont mesurés sur des catégories administratives larges.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Retirer la plus basse note relève la moyenne, surtout pour les étudiants faibles | B | Grand effectif, calcul direct |
| Ces règles ne réduisent pas les écarts entre groupes | C | Une université, simulation |

**Transférabilité** : moyenne : la question se pose pour tout cours à plusieurs épreuves.

**Pour conclure, il faudrait** simuler ces règles sur les notes d'un cours à trois épreuves et compter les étudiants qui changent de statut, avant de choisir une règle annoncée en début de semestre.

## Pour Forge

- **DiagForge** : simulation des règles d'agrégation et répartition du gain (niveau C).
- Renvois : [Simmons et Heckler (2020)](simmons2020.md) ; [Kane et Case (2004)](kane2004.md).
