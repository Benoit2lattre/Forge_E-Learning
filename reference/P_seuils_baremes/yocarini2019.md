---
cle: yocarini2019
reference: "Yocarini, I. E., Bouwmeester, S., Smeets, G. et Arends, L. R. (2019). Allowing course compensation in higher education: a latent class regression analysis to evaluate performance on a follow-up course. Assessment & Evaluation in Higher Education, 45(5), 728-740."
doi: 10.1080/02602938.2019.1693494
axe: [P8]
type_etude: étude rétrospective (régression en classes latentes) sur deux licences, avec réplication
public: étudiants de psychologie (1 077, promotions 2011-2015) et de droit (1 120, promotions 2012-2015) d'une université néerlandaise
lecture: texte complet, 09/12/2026
regles:
  - outil: DiagForge
    regle: "signaler les étudiants qui valident par compensation un cours prérequis d'un cours de l'année suivante alors que leur moyenne est juste au-dessus du seuil et qu'ils ont plusieurs compensations ou rattrapages : c'est le groupe dont la note au cours suivant est en moyenne insuffisante"
    niveau: C
    transferabilite: moyenne
  - outil: DiagForge
    regle: "dans une règle de compensation, permettre de déclarer non compensables les cours prérequis d'un cours de l'année suivante, et afficher l'effet de ce choix sur les validations"
    niveau: D
    transferabilite: moyenne
    note: "recommandation des auteurs, non testée"
---

# Compenser un cours prérequis : qui en pâtit l'année suivante ? (Yocarini et al., 2019)

Yocarini, I. E., Bouwmeester, S., Smeets, G. et Arends, L. R. (2019). Allowing course compensation in higher education: a latent class regression analysis to evaluate performance on a follow-up course. *Assessment & Evaluation in Higher Education*, 45(5), 728-740. [DOI](https://doi.org/10.1080/02602938.2019.1693494)

**En une phrase.** Parmi les étudiants admis en deuxième année, ceux qui ont une moyenne de première année juste suffisante et beaucoup de compensations et de rattrapages (un quart des étudiants de psychologie) obtiennent en moyenne une note insuffisante au cours de deuxième année qui prolonge un cours qu'ils ont souvent compensé ; pour les autres groupes, la compensation ne semble pas nuire.

## La source

| | |
| --- | --- |
| **Équipe** | Même équipe que [Yocarini et al. (2018)](yocarini2018.md), université Érasme de Rotterdam et université de Leyde. |
| **Nature** | Académique ; règle de l'établissement des auteurs. |
| **Support** | *Assessment & Evaluation in Higher Education* (Taylor & Francis, libre accès). |
| **Audience** | 5 citations (OpenAlex, 09/12/2026). |
| **Reproductibilité** | Faible : données de l'université non publiées ; modèle décrit. |

## Ce que fait l'étude

- **Règles** (p. 731) : psychologie, moyenne de 6 exigée sur huit cours, plancher de 4, deux rattrapages ; droit, moyenne de 6, plancher de 4,5, deux rattrapages.
- **Couples de cours** : Statistique I puis Statistique II en psychologie ; introduction au droit constitutionnel et administratif puis droit constitutionnel en droit.
- **Modèle** (p. 732-734) : classes latentes d'étudiants formées sur la moyenne de première année, sa dispersion, le nombre de cours compensés et de rattrapages ; régression de la note du cours de deuxième année sur celle du cours prérequis, par classe.
- Seuls les étudiants admis en deuxième année sont inclus.

## Résultats

| Classe (psychologie) | Part | Moyenne 1re année | Compensations | Rattrapages | Cours prérequis | Cours suivant |
| --- | --- | --- | --- | --- | --- | --- |
| Faible | 23 % | 6,20 | 2,9 | 1,4 | 5,64 | 4,98 |
| Moyenne | 56 % | 6,69 | 1,6 | 0,2 | 6,35 | 6,68 |
| Forte | 21 % | 7,61 | 0,6 | 0,1 | 7,32 | 8,47 |

(tableau 4, p. 735)

- La note au cours prérequis prédit celle du cours suivant ; la pente ne diffère pas significativement entre classes (p. 735).
- La classe faible a une note moyenne insuffisante au cours suivant ; la même structure en trois classes se retrouve en droit (tableau 7, p. 738).
- Les auteurs suggèrent de ne pas autoriser la compensation pour les cours prérequis jugés essentiels (p. 738-739).

## Avis critique

**Apport.** L'étude montre que l'effet d'une règle de compensation n'est pas le même pour tous : le risque se concentre sur les étudiants admis de justesse qui ont beaucoup compensé, ce qui donne un critère de signalement simple.

**Réserves**
1. **Majeure** — Pas de comparaison avec une règle conjonctive : on ne sait pas si ces étudiants auraient mieux réussi le cours suivant en devant rattraper (voir [Arnold, 2016](arnold2016.md)).
2. **Importante** — Les classes reflètent surtout le niveau général ; la note faible au cours suivant peut tenir au niveau plutôt qu'à la compensation.
3. **Mineure** — Un seul couple de cours par licence.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Les étudiants admis de justesse avec beaucoup de compensations réussissent mal le cours suivant | C | Deux licences, étude observationnelle |
| La compensation en est la cause | D | Pas de groupe de comparaison |

**Transférabilité** : moyenne : les cours enchaînés d'une année sur l'autre (mécanique, mathématiques) sont fréquents en école d'ingénieurs.

**Pour conclure, il faudrait** relier, pour un couple de cours enchaînés d'une école, la note au cours suivant au mode de validation du cours prérequis (réussite, compensation, rattrapage), à moyenne de première année égale.

## Pour Forge

- **DiagForge** : signalement des étudiants admis de justesse ayant compensé un cours prérequis (niveau C).
- **DiagForge** : cours prérequis déclarés non compensables (niveau D).
- Renvois : [Yocarini et al. (2018)](yocarini2018.md) ; [Arnold (2016)](arnold2016.md).
