---
cle: metsamuuronen2025
reference: "Metsämuuronen, J. (2025). Dimension-corrected discrimination index. Behaviormetrika, 53(1), 163-203."
doi: 10.1007/s41237-025-00279-0
axe: [P4]
type_etude: étude de méthode sur données simulées et réelles (comparaison d'indices de discrimination)
public: tests à questions binaires et à plusieurs niveaux de score
lecture: texte complet, 09/12/2026
regles:
  - outil: DiagForge
    regle: "pour la discrimination d'un élément noté à plusieurs niveaux (0, 50 ou 100 %), préférer une corrélation entre l'élément et le reste de la note à l'indice « haut-bas » ; si l'indice haut-bas est affiché, comparer les 20 % meilleures et les 20 % moins bonnes copies et ne pas comparer directement des éléments à nombres de niveaux différents"
    niveau: C
    transferabilite: moyenne
    note: "l'indice haut-bas sous-estime la discrimination des éléments à plusieurs niveaux ; la correction proposée n'est validée qu'entre 20 et 80 % de réussite"
---

# Un indice de discrimination corrigé pour les questions à plusieurs niveaux (Metsämuuronen, 2025)

Metsämuuronen, J. (2025). Dimension-corrected discrimination index. *Behaviormetrika*, 53(1), 163-203. [DOI](https://doi.org/10.1007/s41237-025-00279-0)

**En une phrase.** L'indice de discrimination « haut-bas » (différence de réussite entre les meilleures et les moins bonnes copies) sous-estime la discrimination, surtout pour les questions notées à plusieurs niveaux ; l'auteur propose de prendre les 20 % extrêmes plutôt que 27 % et d'ajouter une correction selon le nombre de niveaux de la question.

## La source

| | |
| --- | --- |
| **Équipe** | Metsämuuronen, psychométricien (centre d'évaluation de l'éducation de Finlande), auteur de nombreux travaux sur les indices de discrimination. |
| **Nature** | Académique ; auteur seul, prolongement de ses propres indices. |
| **Support** | *Behaviormetrika* (Springer, libre accès). |
| **Audience** | 5 citations (OpenAlex, 09/12/2026). |
| **Reproductibilité** | Bonne : formules publiées, jeux de données décrits. |

## Ce que fait l'étude

- **Indice étudié** (p. 164-165) : différence des proportions de réussite entre le groupe haut et le groupe bas, classiquement les 27 % extrêmes.
- **Comparaison** (§ 3-4) : avec des indices de référence (corrélations polychorique et polysériale, coefficients de type Goodman-Kruskal), sur un jeu d'entraînement et des jeux externes, pour des questions de 2 à plus de 7 niveaux.

## Résultats

- L'indice haut-bas reste à peu près constant quand le nombre de niveaux augmente, alors que les indices de référence s'approchent de 1 : il sous-estime la discrimination des questions à plusieurs niveaux (§ 4.1, tableau 2, p. 175).
- Pour les questions binaires, l'indice calculé sur les 20 % extrêmes est plus proche des indices de référence que celui sur 27 % (résumé, p. 163).
- Correction proposée : ajouter 0,146 × ln(R − 1) à l'indice sur 20 %, R étant le nombre de niveaux ; valable pour une réussite entre 20 et 80 % et jusqu'à 7 ou 8 niveaux (résumé).
- Sur les jeux externes, la correction est moins satisfaisante pour les questions à plusieurs niveaux (discussion).

## Avis critique

**Apport.** Pour un fichier de correction noté 0, 50 ou 100 % élément par élément, l'article avertit qu'un indice haut-bas calculé comme pour un questionnaire à choix multiples (QCM) rend les éléments à plusieurs niveaux artificiellement peu discriminants.

**Réserves**
1. **Importante** — Indices de référence choisis par l'auteur, qui en est souvent l'auteur ; pas de critère externe.
2. **Importante** — Résultats moins nets sur les jeux externes que sur le jeu d'entraînement.
3. **Mineure** — Échelles de type Likert et questions de tests, pas des barèmes d'écrits.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| L'indice haut-bas sous-estime la discrimination des questions à plusieurs niveaux | C | Comparaison systématique, un seul auteur |
| La correction logarithmique rapproche l'indice des références | C | Validée sur jeu d'entraînement, moins sur jeux externes |

**Transférabilité** : moyenne : la mise en garde vaut pour les éléments 0/50/100 % ; la formule de correction reste à vérifier sur des écrits.

**Pour conclure, il faudrait** calculer, sur des fichiers de correction réels, l'indice haut-bas et la corrélation élément-reste pour chaque élément, et regarder si les éléments signalés comme peu discriminants sont les mêmes.

## Pour Forge

- **DiagForge** : choix de l'indice de discrimination pour les éléments à plusieurs niveaux (niveau C).
- Renvois : [Tavakol et al. (2023)](tavakol2023.md) ; [Chiavaroli et al. (2024)](chiavaroli2024.md) ; [Tavakol et Doody (2015)](tavakol2015.md).
