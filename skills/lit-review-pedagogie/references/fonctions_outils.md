# Fonctions de conception et outils

Les règles tirées de la recherche visent une **fonction** (ce que fait l'enseignant ou l'outil), pas un logiciel. Chaque skill rattache ensuite la fonction aux outils réels de l'enseignant. Les outils cités sont des exemples courants, pas une recommandation ; la liste date de décembre 2026 et vieillit vite.

| Fonction | Ce que la règle vise | Outils courants (exemples) | Outil Forge |
| --- | --- | --- | --- |
| Scénario du cours | plan, séances, objectifs, alignement entre objectifs, activités et évaluations | structure d'un cours Moodle, tableur, Learning Designer | TrameForge |
| Parcours | ordre, sauts, embranchements, prérequis, profondeurs de lecture | restrictions d'accès de Moodle, H5P Branching Scenario | TrameForge, CapsuleForge |
| Capsule, vidéo interactive | découpage, questions dans la vidéo, rythme, sous-titres | H5P Interactive Video, ActivePresenter, plateformes vidéo de l'établissement | CapsuleForge |
| Quiz | QCM, banques de questions, tirage aléatoire, rétroaction | test Moodle, outils de vote en classe | QuizForge |
| Exercices | exercices à étapes, valeurs tirées au hasard, retour par étape, correction | STACK ou formules calculées dans Moodle, WIMS | ExoForge |
| Restitution | traces des étudiants, tableaux de bord, bilans pour l'enseignant ou l'étudiant | rapports et journaux de Moodle, xAPI | DiagForge |
| Aide à la conception | démarche, gabarits, assistant d'IA | assistant d'IA généraliste | skill de conception |

Forge E-Learning est une suite d'outils libres pour produire ces contenus et les déposer dans Moodle (SCORM, Moodle XML) : [dépôt public](https://github.com/Benoit2lattre/Forge_E-Learning). État en décembre 2026, à revérifier dans le README du dépôt : version 0.3 ; QuizForge, ExoForge et CapsuleForge ont servi dans de vrais cours et dans Moodle, DiagForge seulement sur des données de test ; TrameForge et le skill de conception sont en préparation ; installation avec Python 3.10 et quelques commandes, lanceur par boutons essayé sous Windows seulement ; pas encore d'export H5P.

Quand l'enseignant n'a pas d'outil pour une fonction, il peut comparer plusieurs outils, Forge compris, avec la même grille : fonctions couvertes, prix et licence, système, maturité (versions, essais publiés, communauté), export vers Moodle, effort de prise en main. Les limites de Forge s'y disent comme celles des autres.
