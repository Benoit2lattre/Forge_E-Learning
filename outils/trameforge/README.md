# TrameForge — trame d'un cours

TrameForge construit un cours au sens large à partir d'un **fonds** (tout ce que l'enseignant peut enseigner) : il aide à prendre du recul sur la séquence pédagogique et sur la séquence de création, puis à organiser capsules, exercices et quiz. Il en est à ses débuts : import d'une carte du fonds et lecture.

## Les fichiers

Dans `data/cours/<cours>/trame/` (à côté de `cours.yaml`) :

- `fonds.yaml` — notions (une par section de la source), modules (prérequis, « un rappel suffit pour », approches et variantes), objectifs (identifiants `obj-xx.yy` des banques de questions, origine : fonds ou version) ;
- `cadres.yaml` — ce que chaque école impose (séances, volumes, HANP, crédits, cours d'avant et d'après) ;
- `versions/<id>.yaml` — ce qu'une version fait de chaque notion et de chaque module : un des huit statuts (cours, TD, autonomie programmée, autonomie libre exigible ou non, survolé, évoqué, impasse), les exceptions (« sauf »), l'approche ou la variante retenue ;
- `import_signalements.yaml` — ce que l'import n'a pas su lire.

S'y ajoutent deux sortes de fichiers **écrits à la main**, que l'import ne touche jamais :

- `exercices.yaml` — les exercices du fonds (de TD, d'examen, de rattrapage, d'oral, de fin de chapitre de la source : `type`) : source, questions, ce qu'ils **requièrent** du cours (module `mNN` ou objectif `obj-NN.MM`), ce que leur énoncé **fournit** lui-même (une formule donnée, un rappel écrit : ça ne compte pas comme prérequis), les objectifs travaillés ;
- `complements/<version>.yaml` — ce qu'une version ajoute à sa colonne de la carte : des exceptions au grain de l'objectif (`m07: {obj-07.01: évoqué}`), ses **limites** connues (affichées en tête de l'onglet), le rôle et l'exigibilité de ses exercices (entraînement par défaut ; révision, rappel écrit, approfondissement hors programme), et ses **séances**. Chaque séance range ses exercices en deux : le **socle** (les points de passage obligatoires) et le **réservoir** (le reste, choisi selon le groupe ; tout le réservoir peut devenir un exercice SCORM). Le partage entre séance et autonomie n'est pas dans la trame : il change d'un groupe à l'autre.

Une **version dérivée** est aussi écrite à la main, dans `versions/<id>.yaml` : `derive_de` nomme sa version de départ, dont elle reprend les statuts, les séances, les rôles et les limites sans les recopier. Elle n'écrit que ce qu'elle ajoute : ses **ressources** (`sorte` : rappel fait en TD à écrire proprement, déclinaison d'une notion survolée selon les trois regards, approfondissement, déjà prêt ; objectifs portés, séance, moment, manque comblé, état), ses exercices **en autonomie** par séance (`conseille`, `au_choix`) et ses **quiz**. Elle peut aussi **changer des statuts** (`changements` : `type: statut`, `cible` une notion ou une liste, `de`, `vers`, `raison`) ; `vers: null` retire la notion. Le statut des modules s'en déduit avec la même règle que l'import (`scripts/trameforge/statuts.py`). Si `de` ne correspond pas à la version de départ, le changement est appliqué et signalé. Une version importée peut dire de quelle version elle vient (`vient_de` dans ses compléments) : ses changements sont alors calculés, et seules leurs `raisons` s'écrivent à la main. Un texte qui contient une virgule se met entre guillemets.

Une version ne recopie rien du fonds : elle en cite les notions, modules et objectifs par leur identifiant.

## Importer une carte du fonds

La carte du fonds est un classeur Excel (onglets Carte du fonds, Modules, Objectifs, Cadres, Trame …, Sous-sections). L'import est ponctuel : il lit le classeur une fois et ne remplace pas une trame existante sans `--remplacer`.

```
python scripts/trameforge/import_carte.py data/cours/<cours>/<carte>.xlsx [--remplacer]
```

## Voir la trame

Écran **Cours** de l'atelier, bouton **Trame du cours** (page à part, en lecture) :

- **Une version** — les modules de la version rangés selon leurs prérequis, colorés par statut (une couleur par famille, rayé = non exigible). À gauche, ce qui est pris ailleurs : vu dans le cours précédent (en entier ou en partie) ou absent. Flèches : la couleur dit l'état (gris traité, rouge manquant), le trait dit ce que la version fournit du prérequis (plein : le module entier ; tirets : un sous-module d'approche ou de variante ; pointillés : un simple rappel, seulement si le module n'est pas traité en entier). Un module en impasse n'exige rien. Survoler un module montre ses liens et son détail.
- **Toutes les versions** — modules en lignes, versions en colonnes ; deux en-têtes cliqués donnent ce qui change de l'une à l'autre.
- **Séances et exercices** — pour une version qui a ses compléments : chaque séance avec son socle et son réservoir, le rôle de chaque exercice, ce qu'il requiert et ce que son énoncé fournit. Un exercice est en rouge s'il demande ce que la version ne traite pas et qu'aucun énoncé d'une séance précédente ne fournit. En dessous, **hors séance**, le réservoir des sujets (examens, rattrapages, oraux) que la version ne place dans aucune séance, avec ce qui leur manquerait dans cette version. En tête, les objectifs exigibles des modules en cours, en TD ou en autonomie exigible qu'aucun exercice placé ne travaille. Pour une version dérivée : ce qu'elle ajoute, et ce qu'elle propose en autonomie sous chaque séance. Le réservoir se range par type de sujet, par module principal (le plus avancé de ceux qu'il requiert) ou par source (année, tome et chapitre) ; on peut n'afficher que ce qui est utilisable ou que ce qui manque, chercher un mot, et chaque groupe se replie.
- **Compléter le fonds** — les notions sans module, les approches et variantes qui attendent leurs sous-sections, les signalements de l'import.

**Exporter en Excel** écrit `trame/export_trame.xlsx` (modules × versions, notions × versions, objectifs, approches et variantes, séances et exercices, ressources, changements, cadres, signalements) pour relire hors de l'atelier ou partager. Ce fichier n'est pas relu par l'import.

Commande : `python scripts/trameforge/trame.py <cours> [--exporter]`.
