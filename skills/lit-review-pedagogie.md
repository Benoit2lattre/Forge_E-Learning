# Revue de littérature en conception pédagogique

**État : existe.** Utilisé pour préparer les axes J à O de la {doc}`bibliographie <../reference/README>` (conception des cours). Le skill est public et fonctionne seul, sans le dépôt : source dans `skills/lit-review-pedagogie/`, installation plus bas.

## Utilité

Faire le point sur ce que la recherche dit d'une question de conception de cours (représenter un scénario, choisir un parcours, suivre une démarche, aligner objectifs et évaluations, choisir une séquence, construire une vidéo ou un quiz, utiliser une IA générative) et en tirer, pour chaque résultat, ce qu'il change pour les cours et les outils de l'enseignant. Le skill prépare la lecture : il ne la remplace pas. Les fiches de lecture se font ensuite avec la {doc}`lecture critique <critique-pedagogie>`.

Le skill commence par demander à l'enseignant son public et ses outils, fonction par fonction (scénario du cours, parcours, capsule, quiz, exercices, restitution, aide à la conception). S'il n'a pas d'outil pour une fonction, il propose une passe d'outils : une comparaison datée de quelques outils, Forge compris, avec la même grille pour tous et les limites de chacun.

## Entrées et sorties

| Entrées | Sorties |
| --- | --- |
| une question ou un axe, le public et les outils de l'enseignant, la profondeur voulue, un budget de téléchargement, sa bibliographie existante (`.bib`) pour éviter les doublons | un guide de lecture par axe (historique, sous-axes, conséquences pour ses outils, questions ouvertes), un plan de téléchargement par priorité, un `.bib` et un `.ris` pour un gestionnaire de références, une page de synthèse en français ; au besoin une comparaison d'outils |

Chaque référence reçoit un type de preuve (effet sur l'apprentissage, étude d'usage, modèle, revue, retour d'expérience) et une priorité de lecture. Les références francophones, souvent mal indexées, sont cherchées à chaque axe et intégrées à l'axe comme les autres. Quatre scripts Python, sans bibliothèque à installer, contrôlent le `.bib`, le convertissent en `.ris`, renomment les clés en collision et fusionnent la revue dans une bibliographie existante.

Dans un dépôt Forge, le skill suit en plus les conventions de la bibliographie du dépôt (`forge.bib`, pages d'axe, promotion d'un axe relu).

## Installation

Le skill est un dossier : `SKILL.md`, `references/` (fonctions et outils, axes de la bibliographie, plan de la page de synthèse, une page publiée en exemple, méthode des fiches) et `scripts/`.

- **Claude (web, application de bureau)** : récupérer le dossier `skills/lit-review-pedagogie/` du [dépôt](https://github.com/Benoit2lattre/Forge_E-Learning) (bouton « Code », puis « Download ZIP »), compresser ce dossier seul en `lit-review-pedagogie.zip` (le dossier en tête de l'archive), puis l'ajouter dans les réglages de personnalisation de Claude, rubrique des skills (« Upload a skill »). L'exécution de code et la création de fichiers doivent être activées. Marche à suivre à jour : [Use Skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).
- **Claude Code** : copier le dossier dans `~/.claude/skills/` (pour tous les projets) ou dans `.claude/skills/` d'un projet.
- **Recherche** : le skill fonctionne avec les bases ouvertes (OpenAlex, ERIC, Crossref, HAL). Un moteur académique connecté à l'assistant, comme Consensus (version gratuite à nombre de recherches limité, abonnement pour un usage régulier), rend la sélection plus précise.

Première demande, par exemple : « Que dit la recherche sur les vidéos à embranchements pour des étudiants de licence en autonomie ? Mes outils : Moodle et H5P. »

## Limites

- Le guide repose sur les résumés des articles : les niveaux de preuve ne s'attribuent qu'à la lecture du texte complet.
- Aucun PDF n'est redistribué (droits) ; le texte complet passe par le libre accès ou par l'accès de l'enseignant, qui n'apparaît dans aucun livrable partagé.
- Sans moteur dédié, les bases ouvertes sont plus bruitées et la sélection repose davantage sur l'enseignant.
- La littérature en conception pédagogique est surtout prescriptive : beaucoup de modèles et de retours d'expérience, peu d'études qui mesurent l'apprentissage. Le guide le dit axe par axe.
- La comparaison d'outils est datée et vieillit vite ; elle décrit, elle ne choisit pas.
- Comme pour tous les skills Forge, ce que produit l'assistant est un brouillon que l'enseignant relit.
