# AtelierForge — glossaire du cours (`glossaire.yaml`)

Le **glossaire** d'un cours donne, pour chaque notion, sa traduction retenue : « contrainte » se traduit *stress*, jamais *constraint* ; « ligne » d'une matrice se traduit *row*. Les relecteurs de traduction de CapsuleForge, d'ExoForge et de QuizForge le lisent : sous chaque traduction, ils montrent les termes du glossaire présents dans le texte d'origine et signalent un **écart** quand la traduction ne suit pas le glossaire. Un écart n'est pas une faute : on y répond, et ceux qui méritent une mise à jour du glossaire se révisent dans l'écran Cours de l'atelier.

Statut : lu par `scripts/commun/glossaire.py`, utilisé par les trois relecteurs de traduction et par l'écran Cours. Un glossaire par cours, en français et en anglais pour l'instant. Le glossaire n'est jamais imposé à un moteur de traduction : il sert à relire.

## Fichiers

```text
data/cours/<cours>/
├── glossaire.yaml            # le glossaire (écrit à la main ou par la révision)
├── glossaire_ecarts.yaml     # réponses données aux écarts dans les relecteurs (écrit par les outils)
└── _sauvegardes/             # copie du glossaire avant chaque modification faite par la révision
```

Un relecteur trouve le glossaire par le cours qui contient le fichier relu (chapitre, fiche d'exercice, classeur : sources du cours, voir [Format d'un cours](FORMAT_cours.md)). Sans glossaire, ou dans la langue d'origine, le relecteur n'affiche rien de plus.

## `glossaire.yaml`

```yaml
format: forge-glossaire/1
langues: [fr, en]
termes:
  - {id: contrainte, fr: [contrainte], en: [stress], interdit: [constraint], domaine: meca, source: usage, relu: true,
     note: "constraint seulement dans une expression qui a son entrée (optimisation sous contraintes…)"}
  - {id: optimisation-sous-contraintes, fr: [optimisation sous contraintes, minimisation sous contraintes],
     en: [constrained optimization, constrained minimization], domaine: math, source: révision, relu: true}
  - {id: ligne, fr: [ligne], en: [row], domaine: math, source: usage, relu: true, note: "d'une matrice"}
  - {id: produit-scalaire, fr: [produit scalaire], en: [dot product, single contraction], domaine: math, source: usage, relu: true,
     note: "dot product côté math ; côté mécanique, le même produit est la single contraction"}
  - {id: point-deux-points, fr: ["point (·)", "deux-points (:)"], en: [dot, double dot], controle: non, domaine: meca, relu: true}
```

Une entrée est une **notion**, pas un mot : une ligne par entrée, de préférence, pour garder le fichier lisible.

| Clé | Contenu |
| --- | --- |
| `id` | identifiant fixe : les écarts le citent. Ne pas le changer une fois des écarts enregistrés |
| `fr` | formes cherchées dans le texte d'origine (liste) |
| `en` | traductions admises (liste), toutes valables, quel que soit le domaine |
| `interdit` | formes à refuser dans la traduction (facultatif) |
| `controle` | `non` : l'entrée est gardée (pour mémoire, pour une page de termes à venir) mais jamais cherchée, parce que le mot est trop courant (« point ») ou qu'il s'agit d'une règle d'expression plutôt que d'un terme |
| `domaine` | `math`, `meca`, `phy` ou `commun` ; sert à classer, pas à choisir la traduction |
| `source` | d'où vient le choix : un glossaire de référence, `usage`, `lexique` (règles d'expression du cours), `enseignant`, `révision` (ajouté depuis l'écran Cours) |
| `note` | conseil affiché au relecteur (survol du terme) |
| `relu` | l'enseignant a validé l'entrée |

## Ce que cherchent les relecteurs

- **Formes françaises** : sans tenir compte des majuscules ; le pluriel est reconnu sur chaque mot (« valeurs propres » pour « valeur propre ») ; le féminin aussi (« contractée » pour « contracté », « matérielle » pour « matériel », « première » pour « premier ») : une entrée s'écrit donc au masculin singulier ; l'élision aussi (« l'indice ») ; un trait d'union vaut une espace. Les verbes ne sont pas conjugués : on liste les formes voulues (« tient en une ligne », « tenir en une ligne »).
- **Traductions admises** : sans tenir compte des majuscules, pluriel reconnu (*matrix* ne donne pas *matrices* : l'écrire). Un terme répété doit être traduit **chaque fois** : deux « repère » dans le texte d'origine demandent deux formes admises dans la traduction (*frame*, *reference frame*…).
- **Formes interdites** : cherchées telles quelles, sans pluriel automatique.
- **Ignorés** : les formules (`$…$`), les expressions de tirage `{=…}` et les balises (`<1>`, `<b>`).
- **L'expression la plus longue l'emporte.** Dans « l'optimisation sous contraintes », si l'expression a son entrée, l'entrée « contrainte » ne s'applique pas à ce passage : *constrained optimization* est juste. Une forme interdite qui fait partie d'une traduction admise d'un autre terme du texte ne compte pas non plus.

Un **écart** est signalé quand la traduction a moins de formes admises que le texte d'origine n'a de fois le terme, ou quand elle contient une forme interdite. Pour un terme répété, l'étiquette donne le compte (« repère → frame 1/2 ») : l'écart reste tant que tout n'est pas traduit. Si l'anglais remplace une répétition par un pronom (*it*), répondre « Normal ici ». Un texte encore vide ne donne pas d'écart.

## Répondre à un écart (relecteurs)

Sous la traduction, une ligne « Glossaire » montre les termes trouvés (« contrainte → stress », ✓ si la traduction le suit, en orange en cas d'écart). Chaque écart propose :

![Relecteur de traduction d'une capsule : sous la traduction, la ligne « Glossaire » montre les termes trouvés (✓ quand la traduction les suit) ; l'écart « contrainte » attend une réponse, ⚑ le signale dans la liste](../../_static/captures/capsuleforge/relecteur_glossaire.png)

- **Normal ici** : l'écart est accepté pour ce texte ; il ne compte pas pour le glossaire. La réponse vaut tant que le texte d'origine et sa traduction ne changent pas ;
- **À revoir pour le glossaire** : l'écart est gardé, avec son contexte, jusqu'à la révision dans l'écran Cours, même si le texte change ensuite ;
- **Annuler** : retire la réponse donnée.

Dans la liste de gauche, ⚑ marque un texte qui a un écart sans réponse. Corriger la traduction fait disparaître l'écart de lui-même.

## `glossaire_ecarts.yaml`

Écrit par les relecteurs et la révision, à ne pas modifier à la main.

| Clé | Contenu |
| --- | --- |
| `id` | identifiant de l'écart (outil, fichier, texte, terme) |
| `terme` | `id` de l'entrée du glossaire |
| `decision` | `normal`, `a_revoir`, ou `classe` (revu dans l'écran Cours) |
| `outil`, `fichier`, `cle` | où se trouve le texte : `capsule`, `exercice` ou `quiz`, fichier relu, clé du texte |
| `fr`, `en` | le texte d'origine et sa traduction au moment de la réponse |
| `empreinte` | empreinte du texte et de sa traduction (une réponse « normal » ne vaut plus s'ils changent) |
| `date` | date de la réponse |
| `suite`, `classe_le` | pour un écart classé : ce qui en a été fait, et quand |

## Réviser le glossaire (écran Cours)

La carte **Glossaire** de l'écran Cours donne le nombre d'entrées et les écarts mis « à revoir pour le glossaire ». Pour chacun : l'entrée concernée (formes, traductions admises, interdits, note), le texte d'origine et sa traduction, l'outil, le fichier et la date. On prépare un choix :

![Carte « Glossaire » de l'écran Cours : deux écarts à revoir, avec leur texte d'origine et sa traduction ; une entrée à créer et un « rien à changer », retenus, en attente d'« Appliquer les choix retenus »](../../_static/captures/atelier/glossaire.png)

- **Rien à changer au glossaire** (raison facultative) ;
- **Créer une entrée** : une expression qui a sa propre traduction (formes françaises et traductions séparées par une virgule ou un point-virgule, domaine, note). L'expression doit être sans ambiguïté : une entrée « une ligne » → *one line* s'appliquerait aussi à « une ligne de la matrice » ; préférer « tient en une ligne » ;
- **Ajouter une traduction admise** à l'entrée : elle vaudra **partout**. À réserver à une traduction juste dans tous les contextes : ajouter *line* à « ligne » supprimerait le contrôle des lignes de matrice ;
- **Ajouter une note** à l'entrée ;
- **Ajouter une forme interdite** à l'entrée.

« Retenir ce choix » fige le choix préparé (le décocher pour y revenir). Rien n'est écrit avant **« Appliquer les choix retenus »** : seuls les écarts retenus sont traités, puis classés et retirés de la carte ; les autres restent tels quels, avec ce qui y a été préparé. Un choix refusé (une valeur vide) reste affiché avec sa raison.

Le glossaire est modifié **à l'endroit voulu**, sans être réécrit : commentaires et mise en page sont gardés. Le fichier modifié est relu avant d'être écrit ; si le résultat n'est pas celui attendu, rien n'est écrit. Une copie de l'ancien glossaire est faite dans `_sauvegardes/`. Les relecteurs voient tout de suite le glossaire modifié.
