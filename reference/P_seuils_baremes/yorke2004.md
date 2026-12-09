---
cle: yorke2004
reference: "Yorke, M., Barnett, G., Evanson, P., Haines, C., Jenkins, D., Knight, P., Scurry, D., Stowell, M. et Woolf, H. (2004). Some effects of the award algorithm on honours degree classifications in UK higher education. Assessment & Evaluation in Higher Education, 29(4), 401-413."
doi: 10.1080/02602930310001689000
axe: [P8]
type_etude: simulation sur données réelles (notes de modules de deux universités) de variantes de la règle de calcul de la mention
public: étudiants de licence britanniques, deux universités (1 390 et 832 dossiers)
lecture: texte complet, 09/12/2026
regles:
  - outil: DiagForge
    regle: "quand l'enseignant ou l'école envisage une autre règle d'agrégation (retrait des plus mauvaises notes, poids différents entre semestres ou années), recalculer les résultats de chaque étudiant sous les deux règles et afficher la part et la liste des étudiants qui changent de catégorie, vers le haut et vers le bas"
    niveau: C
    transferabilite: moyenne
    note: "retirer 30 crédits sur 240 relève environ une mention sur six ; passer de 50/50 à 25/75 entre années en change environ une sur dix"
---

# La règle de calcul change la mention (Yorke et al., 2004)

Yorke, M., Barnett, G., Evanson, P., Haines, C., Jenkins, D., Knight, P., Scurry, D., Stowell, M. et Woolf, H. (2004). Some effects of the award algorithm on honours degree classifications in UK higher education. *Assessment & Evaluation in Higher Education*, 29(4), 401-413. [DOI](https://doi.org/10.1080/02602930310001689000)

**En une phrase.** En recalculant les mentions de licence de deux universités britanniques avec d'autres règles d'agrégation, ne pas compter les plus mauvais 30 crédits sur 240 relèverait environ une mention sur six, et faire passer le poids des deux dernières années de 50/50 à 25/75 changerait environ une mention sur dix.

## La source

| | |
| --- | --- |
| **Équipe** | Groupe de travail britannique sur l'évaluation et la classification des étudiants (SACWG), neuf auteurs de huit universités. |
| **Nature** | Académique ; groupe de responsables d'évaluation d'universités. |
| **Support** | *Assessment & Evaluation in Higher Education* (Taylor & Francis). |
| **Audience** | 21 citations (OpenAlex, 09/12/2026). |
| **Reproductibilité** | Moyenne : calculs simples décrits (p. 402-404) ; données des deux universités non publiées. |

## Ce que fait l'étude

- **Données** (p. 402) : université A, 1 390 étudiants, 16 modules de 15 crédits ; université B, 832 étudiants, 24 modules de 10 crédits ; notes en pourcentage ; mentions par tranches de 10 points (troisième classe, 2.2, 2.1, première classe).
- **Variantes** (p. 403-404) : retrait des plus mauvais modules (de 10 à 60 crédits) ; poids des deuxième et troisième années de 50/50 à 0/100.
- **Mesure** : nombre d'étudiants qui changent de mention ; pente du gain de moyenne par crédit retiré.

## Résultats

- **Retrait de modules** (tableaux 7a et 7b, p. 408) : retirer 30 crédits relève la mention de 17 % (A) et 16 % (B) des étudiants ; 60 crédits, de 35 % et 29 %. Le retrait ne peut que relever.
- **Poids des années** (tableaux 8a et 8b, p. 409) : de 50/50 à 25/75, 12 % (A) et 11 % (B) des étudiants changent de mention, trois à cinq fois plus souvent vers le haut que vers le bas ; de 50/50 à 0/100, 22 % et 20 %.
- **Qui gagne** (p. 407) : le gain dépend de la queue basse des notes de chaque étudiant ; la pente est très liée à l'écart-type de ses notes (corrélation 0,93 et 0,91).
- Les décisions des jurys (circonstances particulières) ne sont pas prises en compte (p. 403).

## Avis critique

**Apport.** L'étude chiffre l'effet d'un choix de règle souvent tenu pour technique : il change la catégorie d'un étudiant sur dix à un sur six, et favorise ceux dont les notes sont irrégulières. Le même calcul s'applique aux règles d'un bloc ou d'une année.

**Réserves**
1. **Importante** — Simulation sur des données produites sous une autre règle : les étudiants auraient pu travailler autrement.
2. **Importante** — Échelle britannique (mentions par tranches de 10 points) ; les proportions dépendent de la largeur des catégories et de la place des seuils.
3. **Mineure** — Deux universités, sans distinction entre deuxième et troisième années dans leurs règles d'origine.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| La règle d'agrégation change la catégorie d'une part notable des étudiants | B | Calcul direct, deux jeux de données concordants |
| Le gain va surtout aux étudiants aux notes irrégulières | C | Corrélation sur deux universités |

**Transférabilité** : moyenne : les règles d'école (moyenne pondérée, plancher, compensation) se recalculent de la même façon ; les ordres de grandeur dépendent des seuils.

**Pour conclure, il faudrait** recalculer, sur les notes d'une promotion, les décisions de passage sous deux ou trois variantes de la règle de l'école et compter les étudiants qui changent de décision.

## Pour Forge

- **DiagForge** : recalcul des décisions sous une autre règle d'agrégation et liste des étudiants qui changent de catégorie (niveau C).
- Renvois : [Young et al. (2026)](young2026.md) et [Simmons et Heckler (2020)](simmons2020.md) pour la même question au niveau d'un cours ; [Yocarini et al. (2018)](yocarini2018.md) ; [Stowell (2004)](stowell2004.md).
