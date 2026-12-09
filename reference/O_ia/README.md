# Axe O — IA générative et conception pédagogique

Question pour le skill de conception d'un cours : que peut-on confier à un modèle de langage quand on prépare un chapitre (plan de séance, activités, exercices, [QCM](../lexique.md#qcm) (question à choix multiple), vidéos), avec quelle organisation, et avec quels garde-fous ?

## Vue d'ensemble

Cet axe réunit des études très récentes (2023-2026) de trois types. Les premières évaluent des productions générées : plans de séance, QCM, aides à la résolution, vidéos. Les deuxièmes décrivent comment les concepteurs et les enseignants utilisent ces outils et ce qu'ils en craignent. Les troisièmes conçoivent et testent un outil d'aide à la préparation.

Elles concernent d'abord le skill de conception (génération guidée par un gabarit, relecture), puis QuizForge et ExoForge (QCM et solutions générés), CapsuleForge (vidéo générée) et DiagForge (essais à mener).

Les preuves sont fragiles : modèles qui changent tous les six mois, études d'artefacts sans élèves, publics de volontaires en ligne, notations par des experts peu concordants. Deux constats reviennent pourtant d'une étude à l'autre : la qualité dépend fortement de la structure de la génération, et une part importante des sorties est fausse ou hors sujet sans relecture.

La littérature francophone, aussi récente (2024-2026), décrit des outils très proches du skill de conception : un assistant qui mène de l'analyse du cours aux objectifs puis au tableau d'alignement ([Poëllhuber et al., 2025](poellhuber2025.md)), des agents qui critiquent une séquence selon un gabarit ([Dhyne et Plumat, 2025](dhyne2025.md)), un outil de scénarisation assisté par recherche documentaire (Reyes-Consuelo et al., 2025). Elle apporte aussi le seul retour d'expérience lu en école d'ingénieurs, sur l'usage de l'IA par les étudiants dans un projet de traitement du signal ([Grivel et Steffanutto, 2025](grivel2025.md)). Les preuves y sont encore plus minces : retours d'expérience et tests d'usage sur quatre à huit personnes.

## Historique du domaine

**2023 : premiers essais avec ChatGPT.** Les premières études comparent des plans, des aides ou des vidéos générés à leurs équivalents humains ([Pardos et Bhandari, 2024](pardos2024.md) ; [Netland et al., 2024](netland2024.md)) et sondent les concepteurs ([Luo et al., 2024](luo2024.md)).

**2024 : génération structurée et outils dédiés.** Des consignes phase par phase et des outils à gabarit pédagogique apparaissent ([Hu et al., 2024](hu2024.md) ; [Fan et al., 2024](fan2024.md)).

**2025-2026 : variabilité, comparaisons et synthèses.** On mesure la variabilité d'un tirage à l'autre ([Großmann et al., 2025](grossmann2025.md)), on compare les modèles ([Meixner et al., 2026](meixner2026.md)), on synthétise la qualité des QCM générés ([Riehm et al., 2026](riehm2026.md)) et les modes de co-conception ([Wang et al., 2026](wang2026b.md)), et on décrit les profils d'attitude des concepteurs ([Yang et Stefaniak, 2025](yang2025.md)). En français, des universités publient leurs recommandations pour concevoir les évaluations à l'heure de l'IA (Carton et Ghyselen, 2024) ; des assistants de conception sont prototypés et testés auprès d'enseignants débutants ([Poëllhuber et al., 2025](poellhuber2025.md) ; [Dhyne et Plumat, 2025](dhyne2025.md)) ; la rétroaction générée est recensée (Tremblay et al., 2025) ; un cadre d'intégration critique est proposé pour le supérieur (Decamps et Zanichelli, 2026).

## O1 — Plans de séance générés

Un outil qui structure la génération par les événements de [Gagné](../lexique.md#gagne), avec des actions préréglées par phase, donne de meilleurs plans et moins de charge qu'une conversation libre ([Fan et al., 2024](fan2024.md), niveau C). Des consignes phase par phase avec format, exemples et listes de choix rapprochent les plans de ceux d'enseignants expérimentés ([Hu et al., 2024](hu2024.md), niveau C). Mais la qualité varie énormément d'un tirage à l'autre et les conceptions des élèves sont presque ignorées ([Großmann et al., 2025](grossmann2025.md), niveau B pour la variabilité) ; le choix du modèle compte peu ([Meixner et al., 2026](meixner2026.md), niveau D). En français, un assistant guide l'enseignant débutant de l'analyse de son cours (contexte, contraintes, étudiants) aux objectifs, puis au tableau d'alignement objectifs × contenus × méthodes × évaluations ; quatre utilisateurs le jugent utile pour structurer leur réflexion et demandent à voir et modifier le tableau entier ([Poëllhuber et al., 2025](poellhuber2025.md), niveau D). Trois agents GPT repèrent les niveaux de [Bloom](../lexique.md#bloom) et les phases d'une séquence (contextualisation, décontextualisation, recontextualisation) dans des préparations de stagiaires : le repérage des phases est partiellement concordant avec un expert, la « validation » de l'étiquetage de Bloom ne porte que sur des répartitions globales et repose sur un test mal interprété ([Dhyne et Plumat, 2025](dhyne2025.md), niveau C). CO3PEDIA associe [IA générative](../lexique.md#ia-generative) et recherche documentaire pour la scénarisation collaborative (Reyes-Consuelo et al., 2025, résumé seulement).

## O2 — Concepteurs et enseignants face à l'IA

L'IA sert surtout en amont (idées, objectifs, premiers jets) et peu en mise en œuvre et en évaluation ([Luo et al., 2024](luo2024.md)) ; la majorité des concepteurs est méfiante sur la fiabilité et la dépendance ([Yang et Stefaniak, 2025](yang2025.md)) ; dans les études de co-conception, l'IA est le plus souvent une génératrice de brouillons repris par l'enseignant ([Wang et al., 2026](wang2026b.md)). Niveau C pour l'ensemble (déclaratif). Une autoformation guidée de 45 concepteurs en activité décrit trois phases d'appropriation : curiosité, perte de confiance, recomposition (Naffi et Montufar, 2025) ; le cadre ARIA propose d'analyser, repenser, intégrer et accompagner (Decamps et Zanichelli, 2026).

## O3 — Évaluations générées

Les QCM de GPT-4 sont jugés comparables aux QCM humains par des experts, mais environ un quart des QCM générés sont inexacts et les items sont plutôt faciles et peu discriminants ([Riehm et al., 2026](riehm2026.md), certitude très faible). Environ un tiers des solutions générées en mathématiques de premier cycle sont fausses ; une fois vérifiées, elles aident autant que des aides humaines ([Pardos et Bhandari, 2024](pardos2024.md), niveau B pour le taux d'erreur, niveau C pour l'efficacité). Côté francophone, un groupe universitaire donne recommandations et exemples pour concevoir les évaluations quand l'IA est disponible (Carton et Ghyselen, 2024), et une recension examine la rétroaction générée sur des productions étudiantes (Tremblay et al., 2025).

## O4 — Vidéos générées

Une vidéo de trois minutes avec avatar et script générés donne le même score immédiat qu'une vidéo tournée, un peu moins d'appréciation, et un temps de production divisé par quatre à six ([Netland et al., 2024](netland2024.md), niveau C).

## O5 — Fiabilité et limites en sciences

Erreurs de calcul et de réponse dans un tiers des solutions, réduites par l'auto-cohérence ([Pardos et Bhandari, 2024](pardos2024.md)) ; confusions conceptuelles et justifications qui contredisent le plan ([Großmann et al., 2025](grossmann2025.md)) ; difficulté à rester dans le programme ([Hu et al., 2024](hu2024.md)) ; références inventées ([Meixner et al., 2026](meixner2026.md), [Yang et Stefaniak, 2025](yang2025.md)). Dans un projet de traitement du signal de bac + 4, ChatGPT se trompe sur des notions où les cours eux-mêmes emploient des abus de langage ; les enseignants autorisent l'outil à condition que les étudiants documentent leurs échanges, et ajoutent un test Moodle individuel tiré au sort par thème ([Grivel et Steffanutto, 2025](grivel2025.md), niveau C pour l'erreur du modèle, niveau D pour le dispositif).

## Ce que disent les fiches

Synthèse tirée de 13 fiches de priorité 1 : 10 sur la littérature anglophone, 3 sur la littérature francophone. Elle ne dit que ce que ces fiches soutiennent ; le niveau de preuve suit l'échelle de [fiches_methode.md](../fiches_methode.md).

**1. Générer à l'intérieur d'un cadre.** Un gabarit pédagogique explicite (Gagné, [Merrill](../lexique.md#merrill), chaîne de problèmes), une requête par phase, des actions préréglées et les métadonnées du cours injectées dans chaque requête améliorent nettement les plans ([Fan et al., 2024](fan2024.md), [Hu et al., 2024](hu2024.md), niveau C). C'est l'architecture à retenir pour le skill de conception. **Confirmé** en français : un dialogue en deux temps, analyse du cours puis tableau d'alignement, est jugé utile par des enseignants débutants, à condition de voir et de modifier le tableau entier ([Poëllhuber et al., 2025](poellhuber2025.md), niveau D) ; une critique selon un gabarit signale une phase absente, le plus souvent celle du transfert ([Dhyne et Plumat, 2025](dhyne2025.md), niveau D).

**2. Un tirage n'est pas un plan.** La qualité varie fortement d'un tirage à l'autre ([Großmann et al., 2025](grossmann2025.md), niveau B) : générer plusieurs versions ou faire passer une critique automatique, puis une grille de relecture remplie par l'enseignant.

**3. Vérifier tout ce qui sera montré aux étudiants.** Un quart à un tiers des QCM et solutions générés sont faux ([Riehm et al., 2026](riehm2026.md), niveau C ; [Pardos et Bhandari, 2024](pardos2024.md), niveau B) ; l'auto-cohérence et une double résolution réduisent l'erreur, la relecture par l'enseignant reste obligatoire, et les QCM doivent être pilotés (difficulté, discrimination) avant un usage noté. **Nuancé** : un étiquetage de Bloom par un modèle, « validé » sur des répartitions globales, ne prouve rien question par question ([Dhyne et Plumat, 2025](dhyne2025.md), niveau C) ; d'où, avec l'axe M, le choix de ne pas étiqueter par niveau de Bloom dans Forge ([page de l'axe M](../M_alignment/README.md), « Pas d'étiquetage de Bloom dans Forge »).

**4. Ce que le modèle fait mal : les étudiants.** Conceptions erronées, difficultés prévisibles, différenciation et adéquation au niveau sont les points faibles constants ([Großmann et al., 2025](grossmann2025.md), [Hu et al., 2024](hu2024.md), [Fan et al., 2024](fan2024.md), niveau C) : c'est là que l'enseignant doit intervenir, et là que les fiches des axes A à D (erreurs fréquentes, rétroaction) peuvent nourrir les consignes.

**5. Positionner l'outil comme premier jet, avec l'enseignant aux commandes.** C'est l'usage réel des concepteurs et ce qui répond à leur méfiance ([Luo et al., 2024](luo2024.md), [Yang et Stefaniak, 2025](yang2025.md), [Wang et al., 2026](wang2026b.md), niveau C) : transparence sur ce qui est généré, consignes visibles et modifiables, pas de données sensibles envoyées. **Précisé** : l'utilité perçue diminue avec l'expérience de l'enseignant ; le guidage doit être complet pour un débutant, allégé pour un cours déjà structuré ([Poëllhuber et al., 2025](poellhuber2025.md), niveau D).

**6. Médias générés : utiles pour l'introduction, à évaluer pour le reste.** Vidéo avec avatar : même apprentissage immédiat sur des notions simples, gain de temps important ([Netland et al., 2024](netland2024.md), niveau C) ; rien encore sur les démonstrations et les calculs.

**7. Quand les étudiants utilisent l'IA : cadrer plutôt qu'interdire.** Soumettre soi-même l'énoncé à un modèle pour voir ce qu'un étudiant obtiendrait, autoriser l'outil à condition de documenter les échanges, et garder une évaluation individuelle courte ([Grivel et Steffanutto, 2025](grivel2025.md), niveau D). C'est le seul retour d'expérience lu en école d'ingénieurs, dans un domaine voisin de la mécanique numérique ; il ne mesure rien.

## Règles pour le skill de conception, TrameForge, CapsuleForge, QuizForge, ExoForge et DiagForge

| Règle | Outil | Niveau | Fiches |
| --- | --- | --- | --- |
| Faire générer le plan de séance à l'intérieur d'un gabarit pédagogique explicite (phases de Gagné ou de Merrill), section par section, plutôt que par une conversation libre | skill de conception | C | fan2024 |
| Proposer pour chaque phase des boutons d'action préréglés (exemple détaillé, QCM, sujet de discussion, définition) et garder une saisie libre en complément | skill de conception | C | fan2024 |
| Injecter dans chaque requête le cours, le chapitre, le niveau des étudiants, les objectifs et les prérequis déjà vus ; faire vérifier par l'enseignant l'adéquation au niveau | skill de conception | C | fan2024 |
| Ne jamais présenter un plan généré comme fini : afficher une grille de relecture (alignement objectif-activités-évaluation, conceptions des étudiants, difficultés prévues) que l'enseignant remplit avant d'utiliser le plan | skill de conception | C | grossmann2025 |
| Générer plusieurs versions d'une même séance et les faire comparer par l'enseignant (ou par une passe de critique automatique) plutôt que de garder le premier tirage | skill de conception | C | grossmann2025 |
| Vérifier en particulier que les activités générées servent bien l'objectif annoncé (ici une compétence de démarche) et pas seulement le contenu : le modèle produit des justifications convaincantes qui contredisent son propre plan | skill de conception | C | grossmann2025 |
| Construire chaque phase de la séance par une requête distincte qui reçoit le contenu de la phase précédente, un format de sortie, un exemple et une liste de méthodes ou d'activités possibles parmi lesquelles le modèle choisit | skill de conception | C | hu2024 |
| Organiser les exercices d'une séance générée en chaîne de problèmes sur une même situation (introduction, explication, variante, approfondissement) plutôt qu'en exercices isolés | skill de conception | C | hu2024 |
| Faire contrôler par l'enseignant le périmètre et la difficulté des questions générées : le modèle tend à sortir du programme et à produire des variantes plus difficiles que celles du manuel | skill de conception | C | hu2024 |
| Positionner l'outil comme un partenaire de démarrage (idées, premier jet d'objectifs, de plans, de grilles d'évaluation) et prévoir explicitement l'étape de reprise par l'enseignant | skill de conception | C | luo2024 |
| Ne pas faire du choix du modèle de langage un réglage important du skill : soigner plutôt la consigne (contexte, prérequis, matériel, durée, format) et la relecture | skill de conception | C | meixner2026 |
| Ne jamais reprendre telles quelles les références bibliographiques proposées par le modèle : vérifier leur existence (DOI, catalogue) avant de les citer | skill de conception | C | meixner2026 |
| Concevoir le skill comme un générateur de premiers jets que l'enseignant édite, avec un mode « partenaire » optionnel (dialogue itératif sur une tâche), plutôt que comme un automate qui produit le cours | skill de conception | C | wang2026b |
| Prévoir une vérification de l'alignement de chaque tâche générée avec les objectifs du programme et le niveau des étudiants | skill de conception | C | wang2026b |
| Prévoir que la majorité des enseignants abordera l'outil avec méfiance (fiabilité, biais, dépendance) : montrer les sources et la part générée, et laisser le contrôle final à l'enseignant | skill de conception | C | yang2025 |
| Concentrer les fonctions du skill sur la production de premiers jets (plans, activités, questions, scénarios) et l'aide à la rédaction, qui sont les usages déclarés majoritaires | skill de conception | C | yang2025 |
| Ne jamais insérer de référence bibliographique produite par le modèle sans vérification d'existence | skill de conception | C | yang2025 |
| Ne pas utiliser un modèle de langage pour étiqueter les activités ou les questions par niveau de Bloom, ni pour en conclure à la conformité d'un cours (pas d'étiquetage de Bloom dans Forge, voir l'axe M) | skill de conception | C | dhyne2025 |
| Rendre visibles et modifiables les consignes envoyées au modèle et la liste des phases retenues pour la séance | skill de conception | D | fan2024 |
| Permettre de travailler sans envoyer de données sensibles (notes, copies, documents internes) au modèle, et le dire à l'utilisateur | skill de conception | D | luo2024 |
| Fournir des consignes préparées pour les tâches de conception courantes, pour ne pas exiger de l'enseignant une compétence de rédaction de consignes | skill de conception | D | luo2024 |
| Ancrer explicitement chaque génération dans un cadre de conception nommé (modèle de séquence, alignement) et expliquer à l'enseignant pourquoi une proposition est faite | skill de conception | D | wang2026b |
| Une critique automatique d'une séquence selon un gabarit peut signaler une phase absente ou faible, notamment le transfert ; l'enseignant juge le fond | skill de conception | D | dhyne2025 |
| Organiser le dialogue en deux temps : analyse du cours (contexte, contraintes, étudiants) jusqu'aux objectifs, puis tableau d'alignement objectifs × contenus × méthodes × évaluations | skill de conception | D | poellhuber2025 |
| Adapter le guidage à l'expérience de l'enseignant : complet pour un débutant qui conçoit seul, allégé ou sautable pour un enseignant expérimenté ou un cours déjà structuré | skill de conception | D | poellhuber2025 |
| Si l'IA est autorisée, demander aux étudiants de joindre leurs requêtes et les réponses obtenues, avec un court retour sur leur démarche | skill de conception | D | grivel2025 |
| Dans un gabarit de séquence, vérifier qu'une activité de réinvestissement dans une situation nouvelle (transfert) est prévue en fin de séquence | TrameForge | D | dhyne2025 |
| Afficher le tableau d'alignement en entier et le rendre directement modifiable, plutôt que de le faire construire par échanges successifs | TrameForge | D | poellhuber2025 |
| Une vidéo courte avec avatar et script générés, relue par l'enseignant, peut remplacer une vidéo tournée pour un contenu d'introduction : même apprentissage immédiat, appréciation un peu moindre | CapsuleForge | C | netland2024 |
| Garder la relecture par l'enseignant du script et des images générés (hallucinations, images hors sujet), qui reste incluse dans les 3 à 4 h de production d'une vidéo générée | CapsuleForge | C | netland2024 |
| Faire relire chaque QCM généré par un enseignant du domaine (exactitude de la clé, énoncé, distracteurs) avant toute utilisation : environ un quart des QCM générés sont jugés incorrects | QuizForge | C | riehm2026 |
| Piloter les QCM générés sur un petit groupe et contrôler indices de difficulté et de discrimination avant de les mettre dans une évaluation notée | QuizForge | C | riehm2026 |
| Faire générer les QCM à partir du support du cours fourni (polycopié, capsule) plutôt que des connaissances générales du modèle | QuizForge | D | riehm2026 |
| Quand l'IA est autorisée dans un projet, ajouter une évaluation individuelle courte et surveillée (quiz Moodle à questions tirées au sort par thème, ou oral de 10 min) | QuizForge | D | grivel2025 |
| En début d'année, un quiz non noté sur les résultats incontournables des cours précédents, corrigé aussitôt, pour que l'étudiant se situe et que l'équipe sache quoi reprendre | QuizForge | D | grivel2025 |
| Ne jamais servir à l'étudiant une correction générée non vérifiée : avant mise en ligne, faire vérifier chaque solution (par l'enseignant ou par une résolution indépendante) et écarter les exercices dont la solution générée est fausse | ExoForge | B | pardos2024 |
| Générer plusieurs solutions pour chaque exercice et retenir la réponse majoritaire (auto-cohérence), puis la faire relire | ExoForge | C | pardos2024 |
| Une solution rédigée générée puis vérifiée peut servir d'aide au même titre qu'une aide écrite par un tuteur | ExoForge | C | pardos2024 |
| Avant de donner un énoncé de projet ou d'exercice, le soumettre soi-même à un modèle de langage pour voir ce qu'un étudiant obtiendrait et repérer les notions où il se trompe | ExoForge | D | grivel2025 |
| Dans un essai vidéo générée contre vidéo tournée, mesurer l'apprentissage avec plusieurs questions par vidéo et un test différé, en plus de l'appréciation | DiagForge | D | netland2024 |

Ces règles sont reprises sous forme lisible par un programme dans l'en-tête de chaque fiche (champ `regles`). 40 règles : 1 de niveau B, 24 de niveau C, 15 de niveau D.

## Ce qui reste ouvert

- **Aucun essai avec des étudiants sur un cours entier conçu avec l'IA** : toutes les études portent sur des artefacts notés par des experts, une séance ou une vidéo de quelques minutes.
- **Modèles périmés** : la plupart des mesures portent sur GPT-3.5 ou GPT-4 (2023-2024) ; les taux d'erreur actuels en mécanique (figures, unités, calculs longs) sont inconnus.
- **Grilles de qualité peu fiables** : accords entre experts faibles à moyens ([Meixner et al., 2026](meixner2026.md), [Großmann et al., 2025](grossmann2025.md)) ; il faut une grille courte et testée pour le skill de conception.
- **Supérieur scientifique peu représenté** : écoles primaires et secondaires, sciences humaines, adultes en ligne ; presque rien en L3-M2 d'ingénierie.
- **Vidéo générée** : rien sur les démonstrations, les calculs au tableau ou les vidéos longues.
- **Essais faisables dans Forge** : taux d'erreur des solutions générées sur un lot d'exercices ExoForge de mécanique, avec et sans auto-cohérence ; comparaison tirée au sort, sur un chapitre, d'un plan généré avec gabarit puis relu contre un plan écrit par l'enseignant.
- **Assistants de conception francophones** : testés sur quatre à huit personnes ([Poëllhuber et al., 2025](poellhuber2025.md)) ou « validés » par un test mal interprété ([Dhyne et Plumat, 2025](dhyne2025.md)) ; aucun ne mesure la qualité des cours produits ni ce qu'apprennent les étudiants.
- **IA autorisée en projet** : l'effet du test individuel ajouté et de la documentation des échanges n'est pas mesuré ([Grivel et Steffanutto, 2025](grivel2025.md)).

## Références

Références complètes : [`../forge.bib`](../forge.bib). La colonne « Fiche » donne le lien quand la fiche est écrite.

| Réf. (forge.bib) | Sous-axe | Apport | Priorité | Fiche |
| --- | --- | --- | --- | --- |
| `fan2024` — Fan et al. (2024) | O1 | LessonPlanner, structuré par les événements de Gagné, contre ChatGPT libre (12 enseignants novices) : meilleurs plans, moins de charge | 1 | [fiche](fan2024.md) |
| `grossmann2025` — Großmann et al. (2025) | O1 | 60 plans d'enseignement d'investigation générés : qualité très variable d'un tirage à l'autre (22 sous 50 %), conceptions des élèves presque ignorées | 1 | [fiche](grossmann2025.md) |
| `hu2024` — Hu et al. (2024) | O1 | plans générés par GPT-4 avec consignes phase par phase : proches de ceux d'enseignants expérimentés, faibles sur le programme et l'interdisciplinaire | 1 | [fiche](hu2024.md) |
| `meixner2026` — Meixner et al. (2026) | O1 | trois modèles notés par des experts sur 28 critères : plans « acceptables », sans différence entre modèles | 1 | [fiche](meixner2026.md) |
| `dhyne2025` — Dhyne et Plumat (2025) | O1, M1 | en français : trois agents GPT pour concevoir et critiquer des séquences de sciences ; repérage des phases partiel, « validation » de l'étiquetage de Bloom mal interprétée | 1 | [fiche](dhyne2025.md) |
| `poellhuber2025` — Poëllhuber et al. (2025) | O1, O2, M1 | en français : assistant qui mène de l'analyse du cours aux objectifs et au tableau d'alignement ; jugé utile par quatre enseignants débutants | 1 | [fiche](poellhuber2025.md) |
| `hu2025` — Hu et al. (2025) | O1 | boucle de simulation d'enseignement (classe simulée, réflexion, révision) qui rapproche les plans générés de ceux d'experts | 2 | à lire |
| `lee2024` — Lee et Zhai (2024) | O1 | plans de futurs enseignants intégrant ChatGPT, notés avec une grille GenAI-TPACK | 2 | à lire |
| `malik2025` — Malik et al. (2025) | O1 | consigne inspirée d'experts et matériel du programme : activités d'entrée générées mieux notées que celles d'enseignants experts | 2 | à lire |
| `reyesconsuelo2025` — Reyes-Consuelo et al. (2025) | O1, J2 | en français : CO3PEDIA, outil auteur avec IA générative et recherche documentaire pour la scénarisation collaborative (résumé de communication) | 2 | à lire |
| `rutecka2025` — Rutecka et al. (2025) | O1 | quatre modèles génèrent un cursus et des syllabus : des consignes plus détaillées donnent des résultats moins exacts | 2 | à lire |
| `sridhar2023` — Sridhar et al. (2023) | O1 | 127 objectifs générés par GPT-4 pour un cours d'IA : verbes et niveaux de Bloom selon le type de module (prépublication) | 2 | à lire |
| `wang2026c` — Wang et al. (2026) | O1 | TeachCraft : trois décisions que les leçons générées manquent (rôle de chaque élément, fondations d'abord, synthèse) | 2 | à lire |
| `zhang2025` — Zhang et al. (2025) | O1 | EduPlanner : système multi-agents (évaluateur, optimiseur, analyste des questions) et grille d'évaluation des plans en cinq dimensions | 2 | à lire |
| `baytak2024` — Baytak (2024) | O1 | analyse de contenu des plans de séance produits par ChatGPT et Gemini | 3 | à lire |
| `brott2026` — Brott (2026) | O1 | qualité de plans de séance de chimie générés par consigne | 3 | à lire |
| `cooper2024` — Cooper (2024) | O1 | des enseignants de musique reconnaissent-ils les plans générés, et comment les notent-ils ? | 3 | à lire |
| `dornburg2024` — Dornburg et Davin (2024) | O1 | plans de séance de langue générés : tendances et variabilité | 3 | à lire |
| `peikos2025` — Peikos et Stavrou (2025) | O1 | ChatGPT pour préparer des séances de sciences, au regard des connaissances didactiques | 3 | à lire |
| `powell2024` — Powell et Courchesne (2024) | O1 | opportunités et risques de ChatGPT pour préparer des séances de sciences au primaire | 3 | à lire |
| `so2026` — So et al. (2026) | O1 | chaîne d'optimisation pour générer des notes de cours | 3 | à lire |
| `zheng2025` — Zheng et al. (2025) | O1 | modèles de langage enrichis de connaissances pour générer des plans de séance | 3 | à lire |
| `luo2024` — Luo et al. (2024) | O2 | enquête (70) et entretiens (13) de concepteurs : l'IA sert surtout en amont (idées, objectifs, premiers jets) | 1 | [fiche](luo2024.md) |
| `wang2026b` — Wang et al. (2026) | O2 | revue de 28 études de co-conception enseignant-IA : l'IA surtout génératrice de brouillons repris par l'enseignant | 1 | [fiche](wang2026b.md) |
| `yang2025` — Yang et Stefaniak (2025) | O2 | 19 concepteurs en activité : trois profils (pessimiste, optimiste, méfiant), méfiance sur la fiabilité et la dépendance | 1 | [fiche](yang2025.md) |
| `cao2026` — Cao et al. (2026) | O2 | 28 enseignants co-développent des tâches avec l'IA pendant trois semaines : quatre difficultés d'interaction et leurs causes | 2 | à lire |
| `choi2024b` — Choi et al. (2024) | O2 | forces et faiblesses de ChatGPT pour produire une carte de cours ; là où l'expertise du concepteur reste nécessaire | 2 | à lire |
| `decamps2026` — Decamps et Zanichelli (2026) | O2 | en français : cadre ARIA d'intégration critique de l'IA générative dans le supérieur (analyser, repenser, intégrer, accompagner) | 2 | à lire |
| `kumar2024` — Kumar et al. (2024) | O2 | 15 concepteurs du supérieur : leur rôle dans l'intégration de l'IA et le soutien demandé par les enseignants | 2 | à lire |
| `naffi2025` — Naffi et Montufar (2025) | O2 | en français : autoformation de 45 concepteurs à l'IA générative ; appropriation en trois phases (curiosité, perte de confiance, recomposition) | 2 | à lire |
| `tran2024` — Tran et al. (2024) | O2 | 19 enseignants et 3 spécialistes : l'effet de ChatGPT sur un cours dépend du niveau de Bloom des objectifs | 2 | à lire |
| `agostini2026` — Agostini et al. (2026) | O2 | ChatGPT dans la préparation collaborative de séances (méthodes mixtes) | 3 | à lire |
| `chai2025` — Chai et al. (2025) | O2 | IA générative et conception de systèmes d'enseignement | 3 | à lire |
| `dennison2026` — Varuvel Dennison et al. (2026) | O2 | collaboration enseignant-IA pour choisir et adapter des plans de séance | 3 | à lire |
| `ellis2025` — Ellis et al. (2025) | O2 | expériences d'enseignants qui enseignent avec l'IA générative | 3 | à lire |
| `fang2026b` — Fang et al. (2026) | O2 | formes de collaboration humain-IA chez de futurs enseignants en conception pédagogique | 3 | à lire |
| `kozan2025` — Kozan et al. (2025) | O2 | intégration de l'IA générative dans le travail des concepteurs | 3 | à lire |
| `lachheb2026` — Lachheb et al. (2026) | O2 | premières réactions de professionnels de la conception à ChatGPT | 3 | à lire |
| `li2024b` — Li et al. (2024) | O2 | futur enseignant accompagné par un enseignant ou par une machine : effets comparés | 3 | à lire |
| `mcneill2024` — McNeill (2024) | O2 | instantané de l'IA générative dans la conception pédagogique | 3 | à lire |
| `pritts2026` — Pritts (2026) | O2 | conception de cours assistée par l'IA dans le supérieur en ligne | 3 | à lire |
| `ravi2025` — Ravi et al. (2025) | O2 | outils à base de modèles de langage coconçus avec des enseignants pour l'apprentissage par projet | 3 | à lire |
| `suresh2025` — Suresh et al. (2025) | O2 | IA générative pour construire un cours en ligne en sciences biomédicales | 3 | à lire |
| `zhu2025` — Zhu (2025) | O2 | perceptions d'étudiants concepteurs qui utilisent ChatGPT | 3 | à lire |
| `riehm2026` — Riehm et al. (2026) | O3 | méta-analyse en réseau (santé) : QCM générés jugés comparables aux QCM humains, environ un quart inexacts ; certitude très faible | 1 | [fiche](riehm2026.md) |
| `carton2024` — Carton et Ghyselen (2024) | O3 | en français : recommandations et exemples d'un groupe universitaire pour concevoir les évaluations à l'heure de l'IA générative | 2 | à lire |
| `chan2024` — Chan et al. (2024) | O3 | génération de questions de sciences par raisonnement pas à pas : exactitude de la réponse et des étapes intermédiaires | 2 | à lire |
| `geisler2026` — Geisler et Kortemeyer (2026) | O3 | 543 exercices de physique générés à la demande : contrôles de qualité automatiques et préférences des étudiants | 2 | à lire |
| `isley2025` — Isley et al. (2025) | O3 | boucle de critique et de révision des questions d'examen, testée par théorie de réponse à l'item dans 91 classes (prépublication) | 2 | à lire |
| `kuchemann2024` — Küchemann et al. (2024) | O3 | questions conceptuelles de cinématique générées par ChatGPT contre le Force Concept Inventory (172 étudiants) | 2 | à lire |
| `tremblay2025` — Tremblay et al. (2025) | O3 | en français : examen de la portée des usages de l'IA générative pour la rétroaction sur les productions étudiantes | 2 | à lire |
| `bhandari2024` — Bhandari et al. (2024) | O3 | propriétés psychométriques des questions générées par ChatGPT | 3 | à lire |
| `laupichler2023` — Laupichler et al. (2023) | O3 | questions d'examen médical générées par ChatGPT et humaines comparées | 3 | à lire |
| `law2025` — Law et al. (2025) | O3 | QCM générés et humains en formation médicale (cohorte) | 3 | à lire |
| `omopekunola2026` — Oluoke Omopekunola (2026) | O3 | génération automatique d'items en sciences par modèles de langage : historique et état | 3 | à lire |
| `witsken2025` — Witsken et al. (2025) | O3 | questions écrites avec l'aide de modèles de langage : résultats et perceptions | 3 | à lire |
| `netland2024` — Netland et al. (2024) | O4 | vidéo de trois minutes avec avatar et script générés : même score immédiat, un peu moins appréciée, production quatre à six fois plus rapide | 1 | [fiche](netland2024.md) |
| `arkunkocadere2024` — Arkün-Kocadere et Çağlar Özhan (2024) | O4 | enseignant généré par l'IA dans des vidéos de cours (108 étudiants) : moins d'engagement, même performance | 2 | à lire |
| `hai2026` — Hai et al. (2026) | O4 | revue rapide de 15 études sur les vidéos de cours générées par l'IA | 2 | à lire |
| `leiker2023` — Leiker et al. (2023) | O4 | vidéos d'apprentissage avec présentateur synthétique | 3 | à lire |
| `pellas2025` — Pellas (2025) | O4 | vidéos générées par l'IA dans l'apprentissage par problèmes en sciences | 3 | à lire |
| `polat2024` — Polat et al. (2024) | O4 | avatars humains ou humanoïdes dans les vidéos de cours | 3 | à lire |
| `reichert2026` — Reichert et al. (2026) | O4 | vidéos explicatives avec avatar ou présentateur humain : apprentissage et expérience | 3 | à lire |
| `tomlinson2026` — Tomlinson et al. (2026) | O4 | les étudiants préfèrent des vidéos générées personnalisées | 3 | à lire |
| `pardos2024` — Pardos et Bhandari (2024) | O5 | essai randomisé (274) : aides générées aussi efficaces que celles de tuteurs, mais 32 % fausses avant auto-cohérence | 1 | [fiche](pardos2024.md) |
| `grivel2025` — Grivel et Steffanutto (2025) | O5, O2 | en français : ChatGPT autorisé et documenté dans un projet de traitement du signal (bac + 4), test individuel ajouté ; sans mesure | 1 | [fiche](grivel2025.md) |
| `apostolakis2026` — Apostolakis et al. (2026) | O5 | banc d'essai sur des problèmes de treillis (statique) : exactitude des solutions et complaisance quand l'étudiant doute d'un travail juste | 2 | à lire |
| `polverini2024` — Polverini et Gregorcic (2024) | O5 | fonctionnement des modèles de langage et effet des consignes sur des tâches conceptuelles de physique | 2 | à lire |
| `wang2024` — Wang et al. (2024) | O5 | 27 articles : possibilités et cinq difficultés de l'IA générative en éducation, dont les erreurs de réponse | 2 | à lire |
| `feng2025` — Feng et al. (2025) | O5 | banc d'essai de résolution de problèmes de physique de niveau universitaire | 3 | à lire |
| `giannakos2024` — Giannakos et al. (2024) | O5 | promesses et difficultés de l'IA générative en éducation | 3 | à lire |
| `gupta2025` — Gupta et al. (2025) | O5 | au-delà de la réponse finale : évaluer les modèles comme tuteurs de mathématiques | 3 | à lire |
| `lee2025` — Lee et Palmer (2025) | O5 | revue de l'ingénierie des consignes dans le supérieur | 3 | à lire |
| `mcdonald2025` — McDonald et al. (2025) | O5 | IA générative dans le supérieur : analyse des politiques d'établissements | 3 | à lire |
| `qian2025` — Qian (2025) | O5 | revue des usages pédagogiques de l'IA générative dans le supérieur | 3 | à lire |
| `srivatsa2025` — Srivatsa et al. (2025) | O5 | les modèles ne repèrent pas les erreurs de calcul, même avec la solution sous les yeux | 3 | à lire |
| `zhang2025b` — Zhang et al. (2025) | O5 | revue des hallucinations des modèles de langage | 3 | à lire |
