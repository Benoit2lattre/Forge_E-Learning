---
cle: weinert2024
reference: "Weinert, T., Benner, D., Dickhaut, E., Janson, A., Schöbel, S., & Leimeister, J. M. (2024). Engaging Students through Interactive Learning Videos in Higher Education: Developing a Creation Process and Design Patterns for Interactive Learning Videos. Communications of the Association for Information Systems, 55, 475-506."
doi: 10.17705/1cais.05519
axe: [J5]
type_etude: recherche orientée par la conception (design science, deux cycles) ; revue de littérature (27 articles), questionnaire ouvert (87 étudiants) et comparaison avant-après sans groupe témoin (26 étudiants)
public: étudiants de licence et master en informatique de gestion (université de Kassel), classe inversée ; ateliers avec 5 étudiants ingénieurs, 5 concepteurs et chercheurs, 6 enseignants
lecture: texte complet avec annexes, 25/11/2026
regles:
  - outil: CapsuleForge
    regle: "distinguer interactions obligatoires (la vidéo s'arrête) et facultatives (l'étudiant clique), et les afficher différemment dans le scénario"
    niveau: D
    transferabilite: forte
    note: "patron DP5 (p. 485, 503) ; non testé isolément"
  - outil: CapsuleForge
    regle: "avertir à l'export quand deux interactions obligatoires sont à moins de 3 minutes l'une de l'autre, sans bloquer"
    niveau: D
    transferabilite: moyenne
    note: "règle empirique reprise de Wachtler et Ebner (2015), non testée ici, et formulée de trois façons différentes dans l'article (une par 10 min, écart de 3 min, une par 3 min)"
  - outil: CapsuleForge
    regle: "vérification avant diffusion : interactions prévues au storyboard toutes présentes, bonnes réponses justes, repères temporels pointant sur le bon segment, liens valides"
    niveau: D
    transferabilite: forte
    note: "patron DP6 « vue d'ensemble » (p. 485, 504) ; liste de contrôle d'expérience"
  - outil: TrameForge
    regle: "dans le storyboard, prévoir pour chaque interaction le texte de l'orateur avant et après, et le temps laissé pour répondre"
    niveau: D
    transferabilite: forte
    note: "patron DP4 (p. 502)"
  - outil: QuizForge
    regle: "questions courtes en cours de vidéo, test plus long à la fin, écran récapitulatif des résultats"
    niveau: D
    transferabilite: forte
    note: "bonnes pratiques du patron DP5 (p. 484-485) ; l'effet des questions dans la vidéo est établi ailleurs (ploetzner2022, niveau B)"
---

# Un processus et des patrons pour créer des vidéos interactives (Weinert et al., 2024)

Weinert, T., Benner, D., Dickhaut, E., Janson, A., Schöbel, S., & Leimeister, J. M. (2024). Engaging Students through Interactive Learning Videos in Higher Education: Developing a Creation Process and Design Patterns for Interactive Learning Videos. *Communications of the Association for Information Systems*, 55, 475-506. [DOI](https://doi.org/10.17705/1CAIS.05519)

**En une phrase.** Les auteurs construisent en deux cycles un processus de création de vidéos interactives en quatre phases (préparation, production, post-production, décision) accompagné de six patrons de conception (remue-méninges, traitement, logigramme, storyboard, interactivité, vue d'ensemble) ; les vidéos ainsi produites sont appréciées par 87 étudiants, et chez 26 autres la satisfaction déclarée envers le processus d'apprentissage passe de 3,67 à 4,62 sur 7 (d = 0,57) par rapport aux vidéos habituelles du cours, sans groupe témoin ni résultat d'apprentissage publié.

## La source

| | |
| --- | --- |
| **Équipe** | Systèmes d'information, université de Kassel (Leimeister), université de Saint-Gall, université d'Osnabrück ; équipe de recherche orientée par la conception, travaux antérieurs sur les vidéos d'apprentissage (Weinert et al., 2020). |
| **Nature** | Académique ; financement de la fondation Innovation in der Hochschule (projet « Universität Kassel digital », p. 492) ; les auteurs conçoivent le processus, produisent les vidéos et les évaluent dans leur propre cours. |
| **Support** | *Communications of the Association for Information Systems* (AIS), rubrique éducation ; deux révisions (p. 475). |
| **Audience** | 18 citations (OpenAlex, 25/11/2026). |
| **Reproductibilité** | Moyenne : patrons complets en annexe D (p. 499-504), chaîne de recherche et bases de la revue (p. 480, annexe B) ; vidéos, questionnaires et données non publiés. La démarche se refait ; les chiffres du tableau 2 se vérifient partiellement (d = t / √n). |

## Ce que fait l'étude

- **Exigences** (p. 479-480) : questionnaire ouvert à 103 étudiants sur des vidéos existantes ; atelier avec 5 étudiants ingénieurs ; revue de littérature (8 bases, 1 581 notices, 27 articles retenus, annexe B) ; analyse de 11 outils du marché, dont H5P et Camtasia (annexe A, p. 496) ; neuf exigences (annexe C, p. 498), par exemple expliquer les interactions et donner les objectifs au début, placer une question après chaque partie importante, contrôle des acquis à la fin, permettre de sauter dans la vidéo.
- **Processus** (fig. 3, p. 481-482) : préparation (identifier le potentiel de la vidéo, concevoir le contenu, relier, planifier), production (tourner, relire, réviser), post-production (intégrer les interactions, relire), décision (vue d'ensemble, publier ou recommencer) ; les enseignements s'ajoutent au répertoire de patrons.
- **Patrons** (p. 484-485, annexe D) : chacun a un nom, une phase, un but, les problèmes en cas d'oubli, des exigences avec leurs facteurs d'influence, et une solution en étapes. DP1 remue-méninges avec un canevas (public, prérequis, objectif, ce qu'il faut montrer, dire, écrire, répéter) ; DP2 information principale et secondaire, choix et placement grossier des interactions ; DP3 logigramme des interactions ; DP4 storyboard (texte de l'orateur avant et après chaque interaction, temps de réponse) ; DP5 interactivité ; DP6 vue d'ensemble (comparer le produit au storyboard, vérifier réponses, repères temporels et liens, faire relire par quelqu'un d'extérieur).
- **Cycle 1** (p. 486-488) : six vidéos d'environ 6 minutes (BPMN, apprentissage automatique) avec un test obligatoire après chaque information principale, des tests facultatifs et un test final ; questions ouvertes à 87 étudiants.
- **Cycle 2** (p. 488-489) : atelier avec 6 enseignants sans expérience de la vidéo sur la phase de préparation ; une vidéo interactive de 58 minutes puis une étude de cas d'environ 120 minutes ; questionnaire avant (sur les vidéos habituelles du cours) et après (sur les nouvelles) chez 26 étudiants : satisfaction envers le processus d'apprentissage (7 points), motivation ARCS (5 points), charge cognitive.

## Résultats

| Mesure (tableau 2, p. 489) | Avant | Après | Test |
| --- | --- | --- | --- |
| Satisfaction envers le processus d'apprentissage (sur 7) | 3,67 (1,30) | 4,62 (1,13) | t(25) = −2,90 ; p = 0,008 ; d = 0,57 |
| ARCS attention (sur 5) | 2,82 (0,83) | 3,13 (0,93) | p = 0,215 |
| ARCS pertinence | 2,91 (0,81) | 3,46 (0,80) | t(25) = −2,75 ; p = 0,011 ; d = 0,54 |
| ARCS confiance | 2,71 (0,81) | 3,14 (0,76) | p = 0,052 ; d = 0,40 |
| ARCS satisfaction | 2,41 (1,05) | 2,78 (1,38) | p = 0,289 |

- Le d rapporté correspond à t / √n, soit 2,898 / √26 ≈ 0,57 [calcul] : c'est un d de différences appariées, pas un d entre groupes.
- Cycle 1 (p. 487) : quiz appréciés (« on était plus attentif »), mais tâches jugées plus exigeantes et longues ; certains trouvent la structure confuse (tâches non alignées sur le contenu, questions trop faciles, p. 488). Dans la discussion (p. 490), les interactions semblent plus gênantes dans les vidéos courtes que dans la longue.
- Le résultat d'apprentissage est annoncé « ambigu » dans la figure 2 (p. 479) et la charge cognitive est mesurée (p. 488), mais ni l'un ni l'autre n'est rapporté.

## Avis critique

**Apport.** L'article donne un processus de création et des patrons concrets, directement transposables à la chaîne PowerPoint, ActivePresenter ou H5P de l'auteur de Forge : storyboard qui prévoit le texte de l'orateur autour de chaque interaction, distinction interactions obligatoires et facultatives, contrôle final du produit contre le storyboard. C'est un cahier des charges pour l'étape « Concevoir » de Forge et pour la vérification avant export ; ce n'est pas une preuve d'efficacité.

**Points forts**
- Patrons complets et publiés, avec leurs problèmes et leurs solutions.
- Ancrage dans un vrai cours du supérieur, deux cycles successifs.
- Les auteurs reconnaissent que le processus n'est évalué qu'indirectement, par les vidéos produites (p. 491).

**Réserves**
1. **Majeure** — La comparaison avant-après n'a pas de groupe témoin : l'avant note les vidéos habituelles du cours, l'après une nouvelle vidéo associée à une nouvelle tâche ; la nouveauté, le contenu et la tâche changent en même temps que la conception. Les gains sont des jugements déclarés, pas des acquis.
2. **Majeure** — L'efficacité du processus n'est pas testée : aucune comparaison avec des vidéos faites sans le processus, et les vidéos sont produites par l'équipe des auteurs. Le résultat d'apprentissage et la charge cognitive, mesurés, ne sont pas publiés.
3. **Importante** — La règle d'espacement varie selon les pages : « une seule interaction obligatoire toutes les 10 minutes » (p. 484 et 485), « au plus une interaction en trois minutes » (p. 501), « pas plus d'un test obligatoire par 10 minutes et 3 minutes d'écart » (p. 503) ; et le cycle 1 place un test obligatoire après chaque information principale dans des vidéos de 6 minutes (p. 487). La règle vient d'une autre étude (Wachtler et Ebner, 2015) et n'est pas testée ici.
4. **Mineure** — Effectifs successifs (103, 87, 26) sans lien expliqué ; le texte parle d'un « troisième cycle » (p. 489) pour une démarche en deux cycles ; moyennes ARCS basses (2,4 à 3,5 sur 5) non commentées.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Les vidéos faites avec le processus augmentent la satisfaction déclarée | C | Avant-après sans témoin, 26 étudiants, variables confondues |
| Le processus et les patrons aident les concepteurs | D | Évalué indirectement ; ateliers sans mesure |
| Une interaction obligatoire au plus toutes les 10 minutes, 3 minutes d'écart | D | Règle reprise, non testée, incohérente dans l'article |
| Les vidéos interactives produites améliorent l'apprentissage | D | Annoncé, résultats non publiés |

**Transférabilité** : forte pour le processus et les patrons (supérieur, vidéos de cours en classe inversée, outils de type H5P) ; faible pour les chiffres, qui ne portent ni sur l'apprentissage ni sur notre discipline.

**Pour conclure, il faudrait** tirer au sort, sur une même capsule CapsuleForge, une version avec une question obligatoire après chaque partie et une version avec les mêmes questions regroupées en fin de vidéo, à durée égale, et comparer un test différé au TD suivant et le taux d'abandon de la vidéo.

## Pour Forge

- **CapsuleForge** : interactions obligatoires et facultatives distinguées (niveau D) ; avertissement d'espacement à l'export, sans blocage (niveau D) ; vérification avant diffusion contre le storyboard (niveau D, rejoint la vérification de parcours de [van der Aalst et al., 2011](vanderaalst2011.md)).
- **TrameForge** : texte de l'orateur avant et après chaque interaction, temps de réponse prévu (niveau D).
- **QuizForge** : questions courtes dans la vidéo, test final plus long, écran de résultats (niveau D ; l'effet des questions dans la vidéo est établi par [Ploetzner, 2022](../K_parcours/ploetzner2022.md), niveau B).
- Prolonge le processus en trois phases de [Cattaneo et al. (2018)](cattaneo2018.md) en ajoutant une phase de décision et des patrons ; voir aussi Feurstein (2026), non accessible.
