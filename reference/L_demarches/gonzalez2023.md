---
cle: gonzalez2023
reference: "González, J., Martínez, L., Aguas, R., De La Hoz, J., & Sánchez, H. (2023). Redesign and implementation of the electromagnetism course for engineering students using the backward design methodology. Sustainability, 15(16), 12152."
doi: 10.3390/su151612152
axe: [L3]
type_etude: étude de cas d'un cours reconçu selon le backward design ; prétest et post-test sur un seul groupe sans groupe témoin (gain de Hake), plus comparaison graphique des notes à un « examen traditionnel » et à l'examen reconçu, sans test statistique
public: étudiants d'ingénierie d'une université colombienne, cours de physique générale de premier cycle (électromagnétisme) ; 94 étudiants annoncés, 59 dans les tableaux ; semestre touché par la COVID-19 (année non précisée)
lecture: texte complet, 26/11/2026
regles:
  - outil: skill de conception
    regle: "imposer l'ordre du backward design : acquis visés, puis preuves acceptables, puis activités ; présenter une matrice acquis × preuves × activités × ressources et signaler tout acquis sans preuve d'évaluation et toute activité rattachée à aucun acquis"
    niveau: D
    transferabilite: forte
    note: "démarche décrite et appliquée (p. 3-6, tableau 2) ; son effet n'est pas isolé dans l'article"
  - outil: QuizForge
    regle: "pour mesurer l'effet d'une refonte, faire passer le même test (ou une forme parallèle) en début et en fin de cours, chaque question étiquetée par acquis ou compétence, et apparier les réponses par étudiant"
    niveau: D
    transferabilite: forte
    note: "règle de méthode tirée des incohérences de l'article (effectifs, pourcentages par compétence)"
  - outil: DiagForge
    regle: "calculer le gain normalisé de Hake à partir des seuls étudiants présents aux deux tests, afficher l'effectif, les pourcentages de départ et d'arrivée et la formule appliquée, et ne jamais qualifier une différence de significative sans test"
    niveau: D
    transferabilite: forte
    note: "l'article applique la formule avec le taux d'échec du post-test (21 %) à la place du taux de réussite du prétest (30 %) (p. 9-10)"
  - outil: ExoForge
    regle: "structurer une activité sur simulation comme une fiche de TP : compétence visée, question-problème, simulation, observation, calculs, résultats, analyse"
    niveau: D
    transferabilite: forte
    note: "structure des guides de laboratoire virtuel (p. 8) ; effet propre non mesuré"
---

# Le backward design appliqué à un cours d'électromagnétisme en école d'ingénieurs (González et al., 2023)

González, J., Martínez, L., Aguas, R., De La Hoz, J., & Sánchez, H. (2023). Redesign and implementation of the electromagnetism course for engineering students using the backward design methodology. *Sustainability*, 15(16), 12152. [DOI](https://doi.org/10.3390/su151612152)

La revue numérote par article : les pages citées sont celles du PDF (« x of 14 »).

**En une phrase.** Une équipe reconçoit un cours d'électromagnétisme pour ingénieurs selon les trois étapes du backward design (acquis, preuves, activités), avec laboratoires virtuels, expériences à la maison et examens par compétences, et annonce un gain de Hake de 0,73 entre un prétest et un post-test ; sans groupe témoin et avec plusieurs incohérences de chiffres, le résultat n'établit pas l'effet de la démarche.

## La source

| | |
| --- | --- |
| **Équipe** | Cinq auteurs de la faculté des sciences de l'éducation de l'Universidad del Magdalena (Colombie) (p. 1) ; travaux antérieurs des mêmes auteurs sur les laboratoires virtuels d'électromagnétisme (actes 2019, références de l'article). |
| **Nature** | Académique ; financé par l'université (p. 12) ; les auteurs évaluent leur propre cours et des laboratoires virtuels qu'ils ont développés (p. 5, 10). Comité d'éthique « non applicable », consentement recueilli, pas de conflit d'intérêts déclaré (p. 12). |
| **Support** | *Sustainability* (MDPI), revue pluridisciplinaire en accès ouvert ; article rattaché à l'objectif de développement durable 4 (p. 1). |
| **Audience** | 10 citations (OpenAlex, 26/11/2026). |
| **Reproductibilité** | Faible : données « non applicable » (p. 12), test de 15 questions non publié, grilles d'évaluation non fournies ; seuls les totaux par question sont donnés (tableaux 3 et 4, p. 10). La démarche de conception se refait ; les chiffres ne se vérifient pas et ceux qui se recalculent ne concordent pas. |

## Ce que fait l'étude

- **Motif** (p. 2) : notes basses en électromagnétisme en génie électrique.
- **Démarche** (p. 3-4, figure 1) : trois étapes de Wiggins et McTighe : acquis visés, preuves acceptables, expériences d'apprentissage ; trois compétences visées : argumenter, interpréter, proposer (p. 5).
- **Étape 1** (p. 5) : quatre acquis (expliquer les lois de l'électrostatique et de la magnétostatique, formuler des hypothèses sur l'effet des champs, proposer des solutions à des problèmes d'ingénierie, analyser un TP avec un rapport au format IEEE).
- **Étape 2** (p. 5-6) : rapports de TP au format IEEE, essais sur les forums, vidéos d'expériences faites à la maison, examens écrits par compétences évalués par grille, tests de conceptualisation.
- **Étape 3** (tableau 2, p. 6) : séminaires de groupe, expériences courtes, ateliers, cartes conceptuelles, guides de TP et de dépannage ; huit chapitres (loi de Gauss à l'énergie magnétique) ; laboratoires virtuels maison (Unity) et PhET.
- **Mise en œuvre** (p. 7-9) : passage aux laboratoires virtuels sans enseignant au milieu du semestre (COVID-19) ; guides de TP virtuel structurés (p. 8) ; expériences courtes (ballon collé au plafond, figure 5) ; questions inspirées de PISA (enquête internationale de l'OCDE sur les acquis des élèves) et des épreuves nationales, QCM à réponse unique ; grilles d'après Villa et Poblete (figure 6, p. 9).
- **Mesure** (p. 9) : test de 15 questions issues de l'épreuve nationale, au début et à la fin du cours ; « 94 étudiants » au test d'entrée ; gain de Hake h = (post − pré)/(100 − pré).

## Résultats

| Mesure | Valeur rapportée | Vérification |
| --- | --- | --- |
| Prétest, tableau 3 (p. 10) | 266 bonnes réponses sur 885, 30 % | 59 réponses par question, soit 59 étudiants et non 94 [calcul] |
| Post-test, tableau 4 (p. 10) | 703 bonnes réponses, 79 % | la somme des colonnes donne 701 ; question 15 : 50 + 7 = 57 réponses [calcul] |
| Gain de Hake (p. 9) | (79 − 21)/(100 − 21) = 0,73 | 21 % est le taux d'erreur du post-test ; avec le prétest à 30 % : (79 − 30)/(100 − 30) = 0,70 [calcul] |
| Qualification du gain | « élevé » si h > 0,7 (p. 9) ; « moyen » (p. 10) ; « significativement supérieur aux modèles conventionnels » (résumé, p. 1) | aucun test statistique, aucun groupe témoin |
| Prétest par compétence, figure 7a (p. 10) | environ 70 % (interpréter), 50 % (argumenter), 58 % (proposer) de bonnes réponses, à la lecture du graphique | incompatible avec 30 % au tableau 3 |
| Post-test par compétence, figure 7b (p. 10) | environ 78 à 82 % ; « plus de 78 % » (p. 9) | cohérent avec le tableau 4 |
| Examen traditionnel contre examen reconçu, figure 8 (p. 11) | notes centrées vers 20-30 contre 70-90 sur 100 | 84 et 81 étudiants [décompte] ; groupes, années et contenu des deux examens non précisés ; une barre au-delà de 100 |

- Durée : « un an » pour mener l'étude (p. 10).
- Perception des étudiants : annoncée comme troisième objectif (p. 1) et conclue « très favorable » (p. 11-12), mais aucune donnée n'est présentée.

## Avis critique

**Apport.** Un exemple complet et concret de backward design dans une matière de physique pour ingénieurs : liste d'acquis formulés avec des verbes d'action, preuves associées, matrice acquis × activités × contenus × ressources (tableau 2), guides de TP virtuels. C'est un bon cas d'illustration pour le skill de conception ; ce n'est pas une preuve d'efficacité.

**Points forts**
- Les trois étapes sont appliquées dans l'ordre et donnent des produits visibles (listes p. 5-6, tableau 2).
- Totaux par question publiés, ce qui permet de recalculer et de repérer les erreurs.
- Évaluation alignée sur les compétences visées (examens et rapports notés par grille).

**Réserves**
1. **Majeure** — Pas de groupe témoin : le gain prétest/post-test d'un seul groupe mêle l'effet du cours (quel qu'il soit), de la maturation et de la familiarité avec le test. La comparaison à l'« examen traditionnel » (figure 8) porte sur deux examens différents, des groupes non décrits et sans test ; la phrase « significativement supérieur » (p. 1) n'est appuyée par aucune statistique.
2. **Majeure** — Incohérences de chiffres : 94 étudiants annoncés contre 59 dans les tableaux, 84 et 81 dans la figure 8 ; total du post-test faux (701 et non 703) et question 15 à 57 réponses ; gain calculé avec le taux d'erreur du post-test ; prétest à 30 % au tableau 3 contre 50 à 70 % par compétence à la figure 7a ; gain dit « élevé » par le critère, « moyen » dans le texte.
3. **Importante** — Intervention composite : backward design, laboratoires virtuels, expériences à la maison, forums, grilles et passage à distance pendant la COVID-19 changent ensemble ; l'effet du backward design n'est pas séparable. Les auteurs attribuent d'ailleurs le progrès surtout aux laboratoires virtuels (p. 10).
4. **Importante** — Objectif non traité : la perception des étudiants est annoncée et conclue sans aucune donnée (p. 1, 11-12).
5. **Mineure** — Test de 15 QCM non publié, sans indication de forme parallèle ; année et effectif du cours non précisés ; affirmation de nouveauté (« pas encore appliqué en physique pour ingénieurs », p. 2) non étayée.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Le cours reconçu selon le backward design améliore les acquis | D | Un groupe, pas de témoin, chiffres incohérents, intervention composite |
| Le gain de Hake est de 0,73 | D | Formule mal appliquée ; 0,70 recalculé sur les tableaux, effectif incertain |
| Les étudiants perçoivent favorablement la démarche | D | Aucune donnée rapportée |
| Le backward design se décline en produits concrets pour un cours d'ingénierie | C | Description détaillée d'un cas (p. 5-6) |

**Transférabilité** : forte pour la démarche (public d'ingénieurs, matière de physique proche de la mécanique, activités sur simulation) ; nulle pour la valeur chiffrée.

**Pour conclure, il faudrait** comparer deux promotions du même cours, avant et après refonte, sur le même test de positionnement et le même examen final, avec réponses appariées par étudiant (QuizForge), effectifs complets, gain de Hake individuel moyen et intervalle de confiance ; idéalement, ne changer que la démarche de conception (mêmes simulations dans les deux versions).

## Pour Forge

- **Skill de conception** : ordre acquis → preuves → activités et matrice de contrôle de l'alignement (niveau D).
- **QuizForge** : même test au début et à la fin, questions étiquetées par compétence, réponses appariées (niveau D).
- **DiagForge** : gain de Hake calculé sur les présents aux deux tests, avec effectif et formule affichés (niveau D).
- **ExoForge** : fiche de TP sur simulation (niveau D).
- Pratique réelle des enseignants, qui partent des objectifs sans modèle formel : [Baldwin et al. (2018)](baldwin2018.md) ; enseignement par problèmes et classe inversée en ingénierie : [Lo et Hew (2019)](../N_strategies/lo2019.md) ; tâche complète et alignement : [Merrill (2002)](../N_strategies/merrill2002.md).
