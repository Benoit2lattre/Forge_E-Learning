---
cle: simmons2020
reference: "Simmons, A. B. et Heckler, A. F. (2020). Grades, grade component weighting, and demographic disparities in introductory physics. Physical Review Physics Education Research, 16(2), 020125."
doi: 10.1103/PhysRevPhysEducRes.16.020125
axe: [P5]
type_etude: étude rétrospective de notes (plus de 20 000 étudiants) et simulation de pondérations alternatives
public: étudiants de physique d'introduction (algèbre et calcul différentiel), grande université publique américaine
lecture: "texte complet, 09/12/2026 (article sans pagination lisible dans le texte extrait : sections et tableaux cités)"
regles:
  - outil: DiagForge
    regle: "quand l'enseignant envisage de changer le poids de l'examen par rapport aux autres composantes (devoirs, travaux pratiques, quiz), comparer les pondérations à moyenne égale (seuils réajustés) et afficher les copies qui changent de catégorie (échec, réussite, mention) : un petit changement de moyenne peut déplacer fortement la part d'échecs"
    niveau: C
    transferabilite: moyenne
---

# Pondération des composantes de la note et écarts entre groupes (Simmons et Heckler, 2020)

Simmons, A. B. et Heckler, A. F. (2020). Grades, grade component weighting, and demographic disparities in introductory physics. *Physical Review Physics Education Research*, 16(2), 020125. [DOI](https://doi.org/10.1103/PhysRevPhysEducRes.16.020125)

**En une phrase.** Dans des cours de physique d'introduction, les étudiantes et les étudiants de groupes sous-représentés réussissent relativement mieux les composantes hors examen qu'aux examens ; ramener le poids des examens de 70 % à 50 % change peu la moyenne mais réduit fortement, et de façon inégale, la part de notes d'échec.

## La source

| | |
| --- | --- |
| **Équipe** | Département de physique de l'université d'État de l'Ohio (recherche en enseignement de la physique). |
| **Nature** | Académique ; données de l'établissement. |
| **Support** | *Physical Review Physics Education Research* (APS, libre accès). |
| **Audience** | 44 citations (OpenAlex, 09/12/2026). |
| **Reproductibilité** | Faible : données d'étudiants non publiées ; modèles de pondération décrits (tableaux V et VI). |

## Ce que fait l'étude

- **Étude 1** : notes de plus de 20 000 étudiants, mises en relation avec le score au test d'entrée (ACT), le sexe, l'appartenance à un groupe sous-représenté, la première génération, la nationalité et l'âge.
- **Étude 2** : notes par composante (examens, devoirs, laboratoires, quiz) ; quatre modèles : pondération réelle (examens 70 %), examens à 50 % avec seuils de lettres réajustés pour garder la même moyenne, même pondération avec moyenne relevée, examens à 50 % sans réajustement (tableaux V et VI).

## Résultats

- Les écarts de note entre groupes, sauf entre sexes, sont de 0,3 à 0,4 écart-type et diminuent sans disparaître quand on tient compte du test d'entrée (discussion, § A).
- Les étudiantes obtiennent de meilleurs scores hors examen et de moins bons aux examens ; les écarts liés aux groupes sous-représentés sont plus faibles hors examen.
- Les composantes d'examen sont corrélées au test d'entrée, pas les autres.
- **Pondération** (tableau VII, figures 4 et 5) : à moyenne égale, la part de notes D ou F baisse d'environ 25 % (en relatif) pour les étudiantes contre 2 % pour les étudiants dans le cours d'algèbre ; sans réajustement, jusqu'à 42 % contre 26 %. Les étudiants étrangers, meilleurs aux examens, y perdent.

## Avis critique

**Apport.** L'étude montre qu'un choix de pondération, souvent fait par habitude, déplace la part d'échecs bien plus que la moyenne, et pas de la même façon pour tous. DiagForge n'a pas de données démographiques, mais peut montrer les copies qui changent de catégorie.

**Réserves**
1. **Importante** — Simulation après coup : les étudiants auraient peut-être travaillé autrement avec d'autres poids.
2. **Importante** — Notation à lettres américaine, avec des composantes hors examen (devoirs, quiz) souvent proches du maximum.
3. **Mineure** — Les variations relatives de la part de D et F portent parfois sur de petits nombres.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Le poids des examens change la part d'échecs bien plus que la moyenne | B | Grand effectif, calcul direct |
| Ce changement touche les groupes de façon inégale | C | Une université, simulation |

**Transférabilité** : moyenne : la structure examen plus contrôle continu existe aussi en école d'ingénieurs.

**Pour conclure, il faudrait** simuler sur les fichiers de notes d'un cours deux ou trois pondérations examen/contrôle continu, à moyenne égale, et compter les copies qui changent de catégorie.

## Pour Forge

- **DiagForge** : comparaison des pondérations à moyenne égale et copies qui changent de catégorie (niveau C).
- Renvois : [Kane et Case (2004)](kane2004.md) pour le poids nominal et le poids effectif ; [Young et al. (2026)](young2026.md) pour l'agrégation de plusieurs examens.
