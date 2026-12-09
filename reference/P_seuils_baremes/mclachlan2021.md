---
cle: mclachlan2021
reference: "McLachlan, J. C., Robertson, K. A., Weller, B. et Sawdon, M. (2021). An inexpensive retrospective standard setting method based on item facilities. BMC Medical Education, 21, 7."
doi: 10.1186/s12909-020-02418-5
axe: [P2, P4]
type_etude: preuve de concept sur données réelles (une promotion pour l'ajustement, 26 examens pour la comparaison), comparaison rétrospective avec Angoff et Cohen
public: étudiants en médecine au Royaume-Uni (environ 100 par promotion), QCM à cinq options
lecture: texte complet, 08/12/2026
regles:
  - outil: DiagForge
    regle: "calculer pour chaque élément du barème son taux de réussite moyen (part des points obtenus) sur l'ensemble des copies ; c'est la donnée de base de tout repère tiré des éléments"
    niveau: B
    transferabilite: forte
    note: "mesure descriptive, sans hypothèse ; le niveau porte sur son utilité comme donnée d'entrée, pas sur la méthode de seuil"
  - outil: DiagForge
    regle: "proposer comme repère un seuil tiré des taux de réussite de tous les éléments (réussite attendue d'un étudiant limite par élément, pondérée par les poids du barème), présenté comme expérimental tant que la courbe n'est pas recalibrée sur des écrits sans hasard"
    niveau: D
    transferabilite: faible
    note: "constantes C = 12,3 et F = 0,021 ajustées sur des QCM à cinq options (réussite au hasard 20 %) ; pour une question ouverte, la courbe doit passer par 0"
---

# Un seuil tiré du taux de réussite de chaque question (McLachlan et al., 2021)

McLachlan, J. C., Robertson, K. A., Weller, B. et Sawdon, M. (2021). An inexpensive retrospective standard setting method based on item facilities. *BMC Medical Education*, 21, 7. [DOI](https://doi.org/10.1186/s12909-020-02418-5)

**En une phrase.** Sur une promotion d'étudiants en médecine, le taux de réussite des étudiants limites à une question suit à peu près une exponentielle du taux de réussite de toute la promotion (y ≈ 12,3 e^0,021x) ; en moyennant cette valeur sur toutes les questions, on obtient un seuil sans jury, dont le taux d'échec varie moins d'un examen à l'autre que ceux d'Angoff et de Cohen.

## La source

| | |
| --- | --- |
| **Équipe** | Écoles de médecine des universités de Central Lancashire et de Sunderland (Royaume-Uni). |
| **Nature** | Académique ; les auteurs proposent la méthode ; pas de conflit d'intérêts déclaré (p. 6). |
| **Support** | *BMC Medical Education* (Springer Nature), libre accès. |
| **Audience** | 10 citations (OpenAlex, 08/12/2026). |
| **Reproductibilité** | Moyenne : formule et démarche décrites (p. 3-5), données sur demande (p. 6) ; effectif exact non communiqué (p. 2), pas de chiffres par examen. La démarche se refait ; les chiffres ne se vérifient pas. |

## Ce que fait l'étude

- **Étudiants limites** (tableau 1, p. 3) : chaque étudiant reçoit des points selon sa position par rapport au seuil (fixé par Angoff) dans chacun des trois modules de l'année : 0,5 entre une et deux erreurs types de mesure au-dessus du seuil, 1 à moins d'une erreur type, 2 entre une et deux erreurs types au-dessous ; environ 43 % de la promotion a au moins un point (tableau 2).
- **Ajustement** (p. 3-4) : pour chaque question, taux de réussite des étudiants limites en fonction du taux de réussite de toute la promotion ; courbe exponentielle ajustée dans Excel, pour cinq définitions de l'étudiant limite (tableau 3).
- **Courbe standard** (p. 4) : y = 12,3 e^0,021x, choisie pour rejoindre la diagonale à 20 % (réussite au hasard d'un QCM à cinq options) et à 100 %.
- **Seuil** : moyenne de y sur toutes les questions.
- **Comparaison** (p. 3, 5) : 26 examens de QCM sur quatre ans ; taux d'échec avec Angoff (appliqué en pratique), Cohen (95e centile), Cohen modifié (90e centile) et la courbe exponentielle (calculés après coup).

## Résultats

- **Stabilité des constantes** (tableau 3, p. 4) : C entre 12,6 et 13,6, F entre 0,019 et 0,022 selon la définition de l'étudiant limite (23 à 43 % de la promotion).
- **Taux d'échec moyen sur 26 examens** (tableau 4, p. 5) : Angoff 15,1 % (écart-type 9,5), courbe exponentielle 14,1 % (5,8), Cohen 25,4 % (11,0), Cohen modifié 13,4 % (7,1).
- **Dépendance à la moyenne de l'examen** (figure 2, p. 6) : pour les quatre méthodes, le taux d'échec baisse quand la moyenne monte ; la pente est la plus faible avec la courbe exponentielle.
- **Sensibilité** (p. 5) : passer de 15 à 35 % d'étudiants limites ne change le taux de réussite de la promotion que de 3 points (modélisation).
- **Vérification** [calcul] : la courbe standard vaut 100,4 pour x = 100, 18,7 pour x = 20 et 35,1 pour x = 50 ; elle rejoint donc la diagonale vers 100 %, mais seulement à peu près vers 20 %.

## Avis critique

**Apport.** L'idée est simple : au lieu de s'appuyer sur une seule copie (Cohen), le seuil utilise le taux de réussite de toutes les questions. Il se calcule en quelques secondes dans un tableur, et le taux d'échec qui en résulte varie moins que celui des autres méthodes.

**Points forts**
- Utilise toutes les questions et toutes les copies.
- Constantes assez stables selon la définition de l'étudiant limite.
- Comparaison avec trois méthodes sur 26 examens réels.

**Réserves**
1. **Majeure** — Circularité partielle : les étudiants limites sont définis par le seuil d'Angoff des mêmes modules ; la version (e), qui exclut l'épreuve analysée, ne lève pas cette dépendance au seuil d'Angoff (p. 4).
2. **Majeure** — Une seule promotion d'une seule école pour ajuster la courbe ; les auteurs parlent de preuve de concept (p. 2).
3. **Importante** — Moins de variation du taux d'échec ne veut pas dire meilleure décision : aucun critère de validité extérieur.
4. **Importante** — Courbe propre aux QCM à cinq options (point d'appui à 20 %) : pour des questions ouvertes ou des éléments notés 0, 50 ou 100 %, la forme et les constantes sont à refaire.
5. **Mineure** — Effectif non communiqué, résultats agrégés seulement ; la courbe « standard » ne passe pas exactement par 20 % comme annoncé (voir le calcul ci-dessus).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Le taux de réussite des étudiants limites suit une fonction croissante convexe du taux de réussite de la promotion | C | Une promotion, ajustement empirique |
| Le seuil exponentiel donne des taux d'échec plus stables qu'Angoff et Cohen | C | 26 examens d'une école, calcul rétrospectif |
| La même courbe vaut pour d'autres écoles ou d'autres formats | D | Non testé |

**Transférabilité** : forte pour l'usage du taux de réussite par élément comme donnée d'entrée ; faible pour la formule, liée aux QCM à cinq options et à des promotions de médecine très sélectionnées.

**Pour conclure, il faudrait** refaire l'ajustement sur plusieurs années de fichiers de correction d'écrits (éléments notés 0, 50 ou 100 %), avec des étudiants limites définis par le jugement de l'enseignant et non par un seuil calculé, puis tester la courbe sur une année non utilisée pour l'ajuster.

## Pour Forge

- **DiagForge** : taux de réussite de chaque élément sur toutes les copies (niveau B).
- **DiagForge** : seuil « par éléments » proposé comme repère expérimental (niveau D).
- Renvois : [Cohen-Schotanus et van der Vleuten (2010)](cohenschotanus2010.md), méthode à une copie que les auteurs veulent remplacer ; [Kita et al. (2026)](kita2026.md) et [Tavakol et Doody (2015)](tavakol2015.md) pour l'analyse des éléments après l'épreuve.
