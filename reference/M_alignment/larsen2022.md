---
cle: larsen2022
reference: "Larsen, T. M., Endo, B. H., Yee, A. T., Do, T., & Lo, S. M. (2022). Probing internal assumptions of the revised Bloom's taxonomy. CBE—Life Sciences Education, 21(4), ar66, 1-12."
doi: 10.1187/cbe.20-08-0170
axe: [M2, M5]
type_etude: "étude descriptive d'un corpus (analyse de contenu) : 940 questions d'évaluation codées par consensus sur les deux dimensions de la taxonomie révisée ; test exact de Fisher, analyse des correspondances, indice d'équitabilité de Shannon pour les mots de consigne ; pas d'étudiants ni de mesure d'apprentissage"
public: "questions de biologie de premier cycle : 834 issues de 12 cours (8 sous-disciplines, 16 enseignants, 2011-2015) d'une université privée de recherche du Midwest américain, plus 51 questions publiées de l'AP Biology et 55 du MCAT"
lecture: texte complet, 26/11/2026 (matériel supplémentaire non consulté)
regles:
  - outil: QuizForge
    regle: "ne jamais déduire le niveau de Bloom d'une question de son verbe ou de son mot interrogatif ; toute étiquette proposée automatiquement (liste de verbes ou LLM) est marquée « à valider » et l'enseignant la confirme au vu de la question entière"
    niveau: C
    transferabilite: moyenne
    note: "les cinq mots de consigne les plus fréquents couvrent chacun au moins cinq des six processus (tableau 3, p. 9) ; deviner le processus par le mot donne 48 % de bonnes réponses contre 46 % en répondant toujours « comprendre » [calcul] ; biologie, une université"
  - outil: ExoForge
    regle: "même règle pour les exercices : l'étiquette de processus tient compte de ce qui a été vu en cours (un exercice déjà corrigé en TD relève de « se souvenir »), et l'enseignant peut indiquer ce contexte"
    niveau: D
    transferabilite: forte
    note: "limite reconnue par les auteurs (p. 4 et 9), non mesurée"
  - outil: QuizForge
    regle: "étiqueter chaque question sur les deux dimensions (type de connaissance et processus), avec plusieurs cases possibles, plutôt que par un seul niveau de Bloom"
    niveau: D
    transferabilite: forte
    note: "recommandation des auteurs (p. 10), non testée"
  - outil: DiagForge
    regle: "n'utiliser les étiquettes de Bloom que pour des profils agrégés (répartition des questions d'un quiz ou d'un chapitre), jamais pour classer un étudiant ou une question isolée, et afficher que l'étiquetage est approximatif"
    niveau: C
    transferabilite: moyenne
    note: "accord initial entre trois codeurs formés κ = 0,68 (connaissance) et 0,70 (processus) sur 159 questions (p. 5) ; 36 % des questions codées par une seule personne"
---

# Bloom révisée : dimensions liées, verbes peu fiables (Larsen et al., 2022)

Larsen, T. M., Endo, B. H., Yee, A. T., Do, T., & Lo, S. M. (2022). Probing internal assumptions of the revised Bloom's taxonomy. *CBE—Life Sciences Education*, 21(4), ar66, 1-12. [DOI](https://doi.org/10.1187/cbe.20-08-0170)

**En une phrase.** Sur 940 questions d'évaluation de biologie codées par consensus, le type de connaissance et le processus cognitif sont associés (trois couples dominent : factuel-se souvenir, conceptuel-comprendre à créer, procédural-appliquer), et les mots de consigne (« which », « what », « describe », « explain »…) se répartissent sur presque tous les processus : le verbe ne suffit pas à classer une question.

## La source

| | |
| --- | --- |
| **Équipe** | Biologie cellulaire et programme d'enseignement des sciences, University of California San Diego ; biologie et génie chimique, Northwestern University. Deux codeurs étaient étudiants de premier cycle, une doctorante en recherche en éducation biologique ; S. M. Lo, enseignant-chercheur en biologie et en didactique (p. 4). |
| **Nature** | Académique ; financements HHMI (Northwestern) et NSF DUE-1821724, aides internes (p. 10). Questions fournies par des enseignants volontaires (p. 10). |
| **Support** | *CBE—Life Sciences Education* (American Society for Cell Biology), accès ouvert CC BY-NC-SA. Soumis le 2/9/2020, accepté le 13/7/2022. Le PDF porte la mention « DOI:10.1187/cbe.20-08-0170-CORRECTION » (p. 1) : la version lue est la version corrigée du 1/12/2022. |
| **Audience** | 88 citations (OpenAlex, 26/11/2026). |
| **Reproductibilité** | Moyenne : grille de codage décrite avec exemples (figures 2 et 3, p. 5-8) ; tableau de contingence en supplément (S1, non consulté) ; questions des cours non publiées ; logiciel JMP. La démarche se refait sur un autre corpus ; le tableau 3 se vérifie et contient une erreur (voir réserves). |

## Ce que fait l'étude

- **Questions de recherche** (p. 3) : les deux dimensions de la taxonomie révisée sont-elles indépendantes ? Les verbes des questions peuvent-ils servir d'indicateur du processus cognitif ?
- **Corpus** (p. 3-4, figure 1) : 834 questions de cours (55 % premier cycle initial, 34 % avancé ; examens 44 %, quiz 30 %, révisions 10 %, devoirs 5 %). Une première analyse montrant trop de questions « se souvenir » et « comprendre », 106 questions d'examens standardisés ont été ajoutées (51 de l'AP (*Advanced Placement*) Biology, 55 du MCAT (examen d'entrée en médecine aux États-Unis)), soit 11 % du total [calcul : 106/940 = 11,3 %].
- **Codage** (p. 4) : formation sur des questions écrites par l'équipe ; lots d'environ 50 questions codés indépendamment (une catégorie de connaissance et une de processus par question), puis consensus. Seule l'information de la question est prise en compte, pas le contexte du cours (p. 4).
- **Grille** (p. 5-8) : factuel = éléments isolés, conceptuel = relations entre faits ; « comprendre » = une seule relation (niveau uni-structurel de SOLO), « analyser » = plusieurs relations reliées en un tout (niveau relationnel), « créer » = niveau abstrait étendu (figure 3, p. 7). « Appliquer » se divise en exécuter (tâche familière) et mettre en œuvre (tâche nouvelle, choix de méthode, p. 7).
- **Fiabilité** (p. 5) : 159 questions (17 %) codées par les trois codeurs, 442 (47 %) par deux, 339 (36 %) par un seul [calcul : somme 940, conforme].
- **Analyses** (p. 5) : test exact de Fisher sur le tableau connaissance × processus ; analyse des correspondances puis classification hiérarchique ; pour les mots de consigne, relevés par deux personnes avec consensus, 771 questions (169 sans consigne explicite exclues, 18 %), et indice d'équitabilité de Shannon J′ = H′/ln S, où S est le nombre de processus observés pour le mot (0 = un mot, un processus ; 1 = répartition uniforme).

## Résultats

- **Accord inter-codeurs** (p. 5) : κ de Fleiss initial = 0,68 (connaissance) et 0,70 (processus), « accord substantiel » selon Landis et Koch.
- **Répartition** (p. 8, figure 4A) : factuel 38 %, conceptuel 49 %, procédural 13 %, métacognitif 0 (aucune question, p. 6) ; se souvenir 44 %, comprendre 37 %, les quatre autres processus 19 % [calcul]. Couples les plus fréquents : factuel-se souvenir 28 %, conceptuel-comprendre 23 %. Près des trois quarts des questions factuelles demandent de se souvenir [calcul : 28/38 = 74 %, conforme].
- **Indépendance** (p. 8) : test de Fisher p < 0,0001 ; deux axes c1 et c2 (61,5 % et 38,5 % de l'inertie) ; trois groupes : factuel-se souvenir ; conceptuel avec comprendre, analyser, évaluer, créer ; procédural-appliquer (figure 4B).
- **Mots de consigne** (tableau 3, p. 9) :

| Mot | n | Se souvenir | Comprendre | Appliquer | Analyser | Évaluer | Créer | J′ publié |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| which | 197 | 85 | 91 | 2 | 8 | 11 | 0 | 0,66 |
| what | 163 | 55 | 62 | 25 | 14 | 7 | 0 | 0,85 |
| describe | 59 | 30 | 20 | 1 | 4 | 1 | 3 | 0,66 |
| how | 47 | 9 | 30 | 5 | 2 | 1 | 0 | 0,66 |
| explain | 38 | 6 | 27 | 0 | 1 | 3 | 1 | 0,58 |
| name | 27 | 13 | 14 | 0 | 0 | 0 | 0 | 1,00 |
| draw | 18 | 0 | 14 | 2 | 0 | 0 | 2 | 0,62 |
| identify | 9 | 3 | 5 | 0 | 0 | 0 | 1 | 0,58 |

  57 % des questions utilisent un mot interrogatif plutôt qu'un verbe d'action (p. 8). Chacun des cinq mots les plus fréquents couvre au moins cinq processus (p. 8) [décompte : conforme].

## Avis critique

**Apport.** Un travail qui teste, sur un grand corpus réel, l'idée qu'un verbe indique un niveau de Bloom. Le résultat répond directement à la question de l'axe : un étiquetage automatique fondé sur les verbes n'est pas fiable, et même des codeurs formés ne s'accordent qu'à κ ≈ 0,70 avant discussion. Un recalcul sur le tableau 3 le confirme : deviner le processus d'après le mot (en prenant sa catégorie la plus fréquente) donne 240 bonnes réponses sur 504, soit 48 %, contre 230 sur 504, soit 46 %, en répondant toujours « comprendre » [calcul : cinq mots du tableau 3A].

**Points forts**
- Corpus réel et varié : 940 questions, 12 cours, 16 enseignants, plusieurs formats d'évaluation.
- Grille de codage explicite et illustrée, avec une règle opérationnelle pour séparer comprendre et analyser (nombre de relations, inspiré de SOLO).
- Accord inter-codeurs rapporté et limites discutées par les auteurs (contexte du cours, une seule étiquette par question, p. 9-10).

**Réserves**
1. **Majeure** — Le test d'« indépendance » porte sur la fréquence des couples dans un corpus de questions, alors que la taxonomie affirme une indépendance conceptuelle (toutes les cases sont possibles). Une association observée peut venir des habitudes des auteurs de questions (les auteurs le disent, p. 9), des définitions de la grille (« appliquer » = utiliser une méthode, « procédural » = connaissance des méthodes, p. 7-8) et du codage à une seule étiquette (p. 10). Avec 940 questions, p < 0,0001 ne dit rien de la force du lien ; aucune taille d'effet (V de Cramér) n'est donnée. Les deux axes qui « expliquent » 100 % de l'inertie sont une conséquence mécanique : avec trois types de connaissance observés, l'analyse des correspondances a au plus deux dimensions [calcul : min(3, 6) − 1 = 2].
2. **Importante** — L'indice J′ est descriptif, sans test ni seuil, et dépend du nombre de processus observés : « name », réparti sur deux processus seulement (se souvenir et comprendre), obtient 1,00 ; normalisé sur les six processus, il vaudrait 0,39 [calcul]. Valeur incohérente : pour « identify » (3, 5, 0, 0, 0, 1), J′ = 0,85 et non 0,58 [calcul : H′ = 0,94, ln 3 = 1,10] ; les sept autres valeurs se retrouvent. Certains mots restent assez typés : « explain » à 71 % et « draw » à 78 % vers comprendre [calcul]. La conclusion tient, mais par l'argument de prédiction plus que par J′.
3. **Importante** — Fiabilité partielle : κ « initial » mesuré sur 17 % du corpus ; 36 % des questions codées par une seule personne ; aucun accord mesuré après stabilisation de la grille ; codeurs étudiants ; contexte du cours ignoré (un exercice vu en TD change de catégorie, p. 4). Les sous-catégories n'ont pas été soumises au consensus (p. 4).
4. **Mineure** — Échantillon modifié après une analyse préliminaire (ajout de 106 questions standardisées pour rééquilibrer, p. 4), ce qui change les marges du tableau analysé ; une seule université et une seule discipline. Les auteurs notent qu'un cours de mathématiques aurait plus de questions « appliquer » (p. 9).
5. **Mineure** — Renvoi erroné : la répartition connaissance × processus est attribuée au « tableau 3 » (p. 8), qui ne contient que les mots de consigne ; les données sont dans le tableau S1 du supplément (p. 5).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Le mot de consigne ne permet pas de deviner le processus cognitif | C | Un corpus, une discipline ; confirmé par recalcul sur le tableau 3 |
| Des codeurs formés s'accordent modérément (κ ≈ 0,70) | C | Mesure sur 159 questions, avant consensus, une équipe |
| Les deux dimensions sont liées dans les questions réelles | C | Association nette mais non chiffrée, en partie due à la grille |
| Coder les deux dimensions évite des erreurs de classement | D | Recommandation non testée |

**Transférabilité** : moyenne. Le mécanisme (un verbe ne fixe pas le processus, le contexte compte) se transpose à nos questions de mécanique et de mathématiques ; les proportions de biologie (44 % de rappel) non. En français, « calculer », « déterminer », « justifier » devraient être testés de la même façon.

**Pour conclure, il faudrait** faire coder indépendamment par deux enseignants une centaine de questions QuizForge et ExoForge sur les deux dimensions, mesurer κ, puis comparer à l'étiquette déduite d'une liste de verbes et à celle proposée par un LLM ; si l'accord enseignant-LLM atteint l'accord entre enseignants, l'étiquette automatique peut servir de proposition.

## Pour Forge

- **QuizForge** : pas d'étiquette de Bloom déduite du verbe ; toute proposition automatique est validée par l'enseignant (niveau C) ; étiquette sur les deux dimensions (niveau D).
- **ExoForge** : l'étiquette tient compte de ce qui a été vu en cours (niveau D).
- **DiagForge** : étiquettes utilisées seulement en profil agrégé (niveau C).
- Réponse à la question de l'axe : étiqueter est utile pour voir la répartition d'un quiz et vérifier l'alignement ([Krathwohl, 2002](krathwohl2002.md) ; [Biggs, 1996](biggs1996.md)), mais l'étiquette d'une question isolée reste un jugement (κ ≈ 0,70 entre codeurs formés, avant discussion), pas une mesure. La règle de [Biggs (1996)](biggs1996.md) sur le verbe des objectifs reste valable pour écrire un objectif, pas pour classer une question.
- Génération de QCM par IA et qualité des items : [Riehm et al. (2026)](../O_ia/riehm2026.md).
