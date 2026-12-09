---
cle: morenolopez2022
reference: "Moreno-López, R. et Hope, D. (2022). Can borderline regression method be used to standard set OSCEs in small cohorts? European Journal of Dental Education, 26(4), 686-691."
doi: 10.1111/eje.12747
axe: [P3]
type_etude: analyse rétrospective de neuf examens cliniques à stations (trois années, trois promotions), comparaison avec Angoff, simulation par rééchantillonnage
public: étudiants en chirurgie dentaire de 2e à 4e années, université d'Aberdeen (promotions d'environ 20 étudiants)
lecture: texte complet, 09/12/2026
regles:
  - outil: DiagForge
    regle: "si l'enseignant a donné un avis global sur chaque copie (échelle de 3 à 5 degrés), proposer le seuil par régression des notes sur l'avis global (note prédite pour le degré « limite »), et ne le proposer que si l'avis utilise au moins quatre degrés et explique au moins la moitié de la variance des notes"
    niveau: C
    transferabilite: moyenne
    note: "conditions tirées des stations stables de l'étude (p. 689) ; avis global donné station par station par un examinateur, pas sur une copie écrite entière"
---

# La régression sur les candidats limites avec de petites promotions (Moreno-López et Hope, 2022)

Moreno-López, R. et Hope, D. (2022). Can borderline regression method be used to standard set OSCEs in small cohorts? *European Journal of Dental Education*, 26(4), 686-691. [DOI](https://doi.org/10.1111/eje.12747)

**En une phrase.** Dans des examens cliniques passés par une vingtaine d'étudiants, le seuil obtenu en régressant les notes de la grille sur l'avis global de l'examinateur est stable d'une année sur l'autre et proche du seuil d'Angoff pour les stations où l'avis global est bien utilisé, mais erratique quand l'examinateur n'emploie que deux ou trois degrés de son échelle.

## La source

| | |
| --- | --- |
| **Équipe** | Institut de chirurgie dentaire d'Aberdeen et centre d'enseignement médical d'Édimbourg. |
| **Nature** | Académique ; financement de l'université d'Aberdeen ; étude de la méthode envisagée pour l'établissement des auteurs. |
| **Support** | *European Journal of Dental Education* (Wiley). |
| **Audience** | 14 citations (OpenAlex, 09/12/2026). |
| **Reproductibilité** | Moyenne : formules et critères décrits (p. 688-689), résultats par examen (tableau 1, p. 690) ; données non publiées. |

## Ce que fait l'étude

- **Examens** (p. 687) : examens cliniques de 10 à 13 stations sur 25 points, avec une grille de points et un avis global en cinq degrés (insuffisant, limite, satisfaisant, très satisfaisant, excellent), de 2017 à 2019.
- **Méthode** (p. 687-688) : régression des notes de la grille sur l'avis global ; le seuil est la note prédite pour le degré « limite ».
- **Contrôles** (p. 688-689) : part de variance expliquée (R² supérieur à 0,5 souhaité), linéarité, nombre de degrés utilisés (au moins quatre) ; comparaison avec Angoff ; simulation de promotions de 20, 150 et 1000 étudiants par rééchantillonnage.

## Résultats

- **Stabilité** (p. 689) : pour les stations bien notées (au moins quatre degrés utilisés, R² supérieur à 0,5), le seuil varie d'environ un point d'une année sur l'autre ; les autres stations se comportent de façon erratique.
- **Comparaison avec Angoff** (tableau 1, p. 690) : écarts de −3,7 à +0,7 points sur le total pour six examens sur neuf ; jusqu'à −23,7 et −33,4 quand des stations sont mal notées.
- **Rééchantillonnage** (p. 690) : erreurs bien plus fortes pour les petites promotions et les stations de faible qualité ; faibles pour les stations de bonne qualité.
- Les auteurs expliquent les grands écarts par un usage restreint de l'échelle globale et par des avis globaux en contradiction avec la grille (p. 690).

## Avis critique

**Apport.** La méthode transforme un avis global, que l'enseignant forme de toute façon, en seuil calculé ; l'étude donne des critères simples pour savoir quand ce seuil est fiable avec une vingtaine de copies.

**Réserves**
1. **Importante** — Effectifs non donnés précisément (la simulation « petite » utilise 20 étudiants, présentés comme équivalents aux promotions réelles, p. 689) ; pas de test statistique de la comparaison.
2. **Importante** — Examens cliniques à stations, chaque station notée par son examinateur ; pour un écrit, l'avis global porterait sur la copie entière.
3. **Mineure** — L'avis global n'est pas indépendant de la grille : l'examinateur remplit les deux.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| La régression sur les candidats limites donne un seuil stable avec ~20 étudiants si l'avis global est bien utilisé | C | Une école, neuf examens, simulation |
| Les écarts viennent surtout d'un usage restreint de l'échelle globale | C | Explication des auteurs, cohérente avec les données |

**Transférabilité** : moyenne : effectif proche, format d'épreuve différent.

**Pour conclure, il faudrait** recueillir un avis global en cinq degrés sur chaque copie d'un écrit, calculer le seuil par régression, et vérifier les deux conditions (au moins quatre degrés utilisés, R² supérieur à 0,5) sur deux ou trois examens.

## Pour Forge

- **DiagForge** : seuil par régression sur l'avis global, sous conditions (niveau C).
- Renvois : [Downing et al. (2006)](downing2006.md) pour le groupe limite ; [Norcini (2003)](norcini2003.md) pour les groupes contrastés ; [Vaheoja (2022)](vaheoja2022.md).
