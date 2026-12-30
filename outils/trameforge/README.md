# TrameForge — trame d'un cours

TrameForge construit un cours au sens large à partir d'un **fonds** (tout ce que l'enseignant peut enseigner) : il aide à prendre du recul sur la séquence pédagogique et sur la séquence de création, puis à organiser capsules, exercices et quiz. Pour commencer par une question (« je veux réduire un cours », « je veux préparer un module »), voir la [prise en main](PRISE_EN_MAIN.md).

## Les fichiers

Ils sont dans `data/cours/<cours>/trame/` (à côté de `cours.yaml`) et **font foi**, d'où que viennent les informations : premier classeur, page « Trame du cours » ou modification à la main. L'outil ne dépend pas de leur origine, et un export Excel n'est jamais relu.

- `fonds.yaml` — tout ce qui peut être enseigné : sources, parties du cours, introduction générale (module 0), notions (une par section de la source, ou ajoutées en `H.x`), modules (prérequis, « un rappel suffit pour », approches et variantes) avec leurs objectifs (`obj-xx.yy`), objectifs encore sans module, numéros retirés (jamais redonnés) ;
- `cadres.yaml` — ce que chaque école impose (séances, volumes, HANP, crédits, cours d'avant et d'après). `programme` décrit les séances une par une quand elles diffèrent, `evaluations` les évaluations et leur temps. Charge = heures programmées + travail personnel estimé + devoirs et projets ; `hanp_officielles_h`, le travail personnel déclaré, est la part annoncée et ne s'ajoute pas ; se modifie dans la page ou à la main ;
- `versions/<id>.yaml` — une version : son cadre, sa **façon de faire**, le statut de chaque module et de chaque notion, avec ses exceptions (`sauf`), les heures prévues par module (`temps`), et l'**historique** daté des décisions ;
- `exercices.yaml` — les exercices du fonds (de TD, d'examen, de rattrapage, d'oral, de fin de chapitre de la source : `type`) : source, questions, ce qu'ils **requièrent** du cours (module `mNN` ou objectif `obj-NN.MM`), ce que leur énoncé **fournit** lui-même (une formule donnée, un rappel écrit : ça ne compte pas comme prérequis), les objectifs travaillés.

Il y a huit **statuts** : cours magistral, TD, autonomie programmée, autonomie libre exigible, autonomie libre non exigible, survolé, évoqué, impasse. Un statut inconnu, écrit à la main, est refusé avec le nom du fichier. L'ancien nom « cours » d'un vieux classeur est lu comme « cours magistral ».

Un statut s'écrit aussi comme les réponses à **quatre questions**, dans `statut` ou dans `sauf` :

```yaml
statut:
  profondeur: travaillé          # travaillé, survolé, évoqué, impasse
  cours magistral: autonomie programmée   # présentiel, autonomie programmée, autonomie libre, rien
  travaux dirigés: présentiel
  exigible: oui
```

Une question absente est affichée « à compléter ». Un ancien statut en un mot reste lu : il donne les réponses qu'il contient, sans inventer les autres. Le statut court (couleurs, jauges, contrôles) est déduit des réponses. `fil_historique` dit sous quelle forme la version présente le fil historique.

Le statut d'une notion se lit **dans un module** : c'est l'exception écrite dans le `sauf` de ce module, sinon le statut du module. Une même section peut donc être en cours magistral dans un module et en complément dans un autre. La liste `notions` d'une version ne sert qu'aux modules dont le statut n'a pas été décidé (`decide: true`) et aux notions sans module ; une sous-section (`V.3.5`) y suit sa section, sauf si elle y a sa propre ligne.

La **façon de faire** (`facon`) vaut « traditionnelle », « semi-autonome » ou « classe inversée ». La page signale les statuts qui la contredisent : un cours magistral dans une classe inversée, une autonomie programmée dans une version traditionnelle. Elle ne les corrige pas.

Une version peut aussi porter, écrits à la main : ses **limites** connues (affichées en tête de l'onglet), le rôle et l'exigibilité de ses exercices (entraînement par défaut ; révision, rappel écrit, approfondissement hors programme), les objectifs d'un cours précédent à rappeler (`a_rappeler` : `objectif`, `quand`) et ses **séances**. Chaque séance range ses exercices en deux : le **socle** (les points de passage obligatoires) et le **réservoir** (le reste, choisi selon le groupe ; tout le réservoir peut devenir un exercice SCORM). Le partage entre séance et autonomie n'est pas dans la trame : il change d'un groupe à l'autre.

Une **version dérivée** nomme sa version de départ (`derive_de`) et en reprend les statuts, les séances, les rôles et les limites sans les recopier. Elle n'écrit que ce qu'elle ajoute : ses **ressources** (`sorte` : rappel fait en TD à écrire proprement, déclinaison d'une notion survolée selon les trois regards, approfondissement, déjà prêt ; objectifs portés, séance, moment, manque comblé, état), ses exercices **en autonomie** par séance (`conseille`, `au_choix`), ses **quiz**, et ce qu'elle **change** (`changements` : `type: statut`, `cible` une notion, un module, un objectif ou une liste, `de`, `vers`, `raison`) ; `vers: null` retire la notion. Le statut des modules s'en déduit (`scripts/trameforge/statuts.py`). Si `de` ne correspond pas à la version de départ, le changement est appliqué et signalé. Dans une version dérivée écrite à la main, la page ajoute ses décisions à la fin du fichier, sous un repère, sans réécrire ce qui précède. Une version complète peut dire de quelle version elle vient (`vient_de`) : ses changements sont alors calculés, et seules leurs `raisons` s'écrivent à la main. Un texte qui contient une virgule se met entre guillemets.

Un dernier fichier écrit à la main, facultatif, sert au contrôle de couverture : `elements.yaml` découpe chaque objectif en **éléments** (« valeurs propres », « invariants »…), avec les mots qui les signalent dans une capsule. Sans lui, les mots de l'énoncé servent d'indices.

La partie `parties` du fonds, facultative, range les modules dans « Toutes les versions » ; un module qui n'est dans aucune partie apparaît sous « Autres modules ».

Une version ne recopie rien du fonds : elle en cite les notions, modules et objectifs par leur identifiant.

## Nourrir une version avec une autre

Dans le fichier d'une version, la partie `reemploi` range par séance les ressources produites pour une autre version : `seance`, `sorte`, `titre`, `objectifs`, `usage` (tel quel, à adapter, à écrire, hors programme), `adaptation` ou `pourquoi`, `ou` (fichier). L'onglet « Séances et exercices » les affiche, et l'export Excel a une feuille « Réemploi ». Le classement est un jugement de l'enseignant ; la page signale seulement ce que les statuts contredisent (une ressource dite « tel quel » pour un objectif en impasse) et les objectifs au programme que rien ne sert. `traite` liste les objectifs traités dont le module n'a pas de statut dans la version.

## Démarrer un cours

La page **Trame du cours** propose deux départs. Le premier est une **trame vide** : elle demande le nom de la première version et son cadre, écrit `fonds.yaml`, `cadres.yaml` et `versions/<id>.yaml`, puis tout se remplit dans « Compléter le fonds » (notions, modules et objectifs, cadres et versions) et « Préparer un choix » (statuts). Les deux départs donnent les mêmes fichiers.

Le second est un classeur Excel, utile si la carte du cours existe déjà ; il ne sert **qu'une fois**. Deux gestes : créer le classeur modèle (cinq onglets : mode d'emploi, cadres, modules, objectifs, carte du fonds facultative ; listes de choix pour les statuts), puis l'importer. L'import refuse un cours qui a déjà une trame : ensuite, tout se fait dans la page ou dans les fichiers. En ligne de commande :

```
python scripts/trameforge/modele_carte.py data/cours/<cours>/<classeur>.xlsx
python scripts/trameforge/import_carte.py data/cours/<cours>/<classeur>.xlsx
```

## Voir la trame

Écran **Cours** de l'atelier, bouton **Trame du cours** (page à part ; elle n'écrit que sur demande, et garde dans `trame/sauvegardes/` une copie du fichier qu'elle change) :

- **Une version** — les modules de la version rangés selon leurs prérequis, colorés par statut (une couleur par famille, rayé = non exigible). À gauche, ce qui est pris ailleurs : vu dans le cours précédent (en entier ou en partie) ou absent. Flèches : la couleur dit l'état (gris traité, rouge manquant), le trait dit ce que la version fournit du prérequis (plein : le module entier ; tirets : un sous-module d'approche ou de variante ; pointillés : un simple rappel, seulement si le module n'est pas traité en entier). Un module en impasse n'exige rien. Survoler un module montre ses liens et son détail.
  En tête : la façon de faire, les statuts qui la contredisent, et l'historique des décisions. « Annuler » retire la dernière décision et remet le fichier comme avant.
  « Le temps, module par module » compare les heures prévues au volume du cadre.
  « Comparer à » choisit une autre version : la page liste ce qui change, puis **ce que chaque choix entraîne** : qui s'appuie sur le module (dans la version, puis dans les cours suivants), les exercices que le choix écarte, les cours plus développés où puiser, les remarques du fonds. Des faits, pas un verdict.
- **Toutes les versions** — modules en lignes, versions en colonnes ; deux en-têtes cliqués donnent ce qui change de l'une à l'autre.
- **Séances et exercices** — pour une version qui a ses séances : chaque séance avec son socle et son réservoir, le rôle de chaque exercice, ce qu'il requiert et ce que son énoncé fournit. Un exercice est en rouge s'il demande ce que la version ne traite pas et qu'aucun énoncé d'une séance précédente ne fournit. En dessous, **hors séance**, le réservoir des sujets (examens, rattrapages, oraux) que la version ne place dans aucune séance, avec ce qui leur manquerait dans cette version. En tête, les objectifs exigibles des modules en cours magistral, en TD ou en autonomie exigible qu'aucun exercice placé ne travaille. Pour une version dérivée : ce qu'elle ajoute, et ce qu'elle propose en autonomie sous chaque séance. Le réservoir se range par type de sujet, par module principal (le plus avancé de ceux qu'il requiert) ou par source (année, tome et chapitre) ; on peut n'afficher que ce qui est utilisable ou que ce qui manque, chercher un mot, et chaque groupe se replie.
- **Préparer un choix** — partir d'une version, prendre un cadre (volume, séances), changer le statut de modules et voir aussitôt les conséquences. Cinq questions guident chaque choix : qui en a besoin ? est-ce exigible ? combien de temps cela libère-t-il ? est-ce possible en autonomie ? sinon, quelle raison pour l'impasse ? Une liste range aussi les modules traités du moins au plus coûteux à retirer. L'essai reste dans le navigateur ; « Enregistrer comme version » écrit une nouvelle version, dérivée de celle de départ. **Toutes les versions se modifient**, quelle que soit leur origine : bouton « Modifier cette version » de l'onglet « Une version » ; chaque enregistrement s'ajoute à l'historique de la version. Un ajout peut prendre du temps (temps rendu négatif). Un module entraîné par un autre, parce qu'ils partagent une notion, a son propre temps rendu, compté dans le total. Ajouter un module n'ajoute pas ceux qui partagent seulement une notion avec lui : la page les propose. Un module qui partage ses notions avec un autre déjà choisi peut recevoir un statut à lui. « Ce qui manque à cette version » liste les prérequis que ni la version ni un cours précédent ne donnent.
- **Produire et contrôler** — pour les modules qu'une version traite : capsule, questions, exercices et fiche déjà faits, et la **couverture** des objectifs, élément par élément. *Manque* : rien n'en parle. *À regarder* : l'élément n'est cité qu'en passant, ou aucune question ni aucun exercice ne le travaille. *Indice* : point moins sûr (le contrôle n'a que les mots de l'énoncé) ou moins important (section sans question). Il cherche des mots, il ne juge pas si c'est bien enseigné. **Préparer**, au bout de chaque ligne, propose des fichiers de départ d'après les objectifs que retient la version : une capsule (introduction, une section par objectif, conclusion ; le non exigible en approfondissement), un classeur de questions déjà titrées et étiquetées, un exercice à compléter avec, en tête, les sujets du fonds à adapter. La page montre d'abord ce qui serait écrit ; si le module a déjà une capsule ou un classeur, il est laissé tel quel. Un squelette compte comme « à remplir », pas comme un contenu. Les dossiers créés sont ajoutés aux sources du cours (`cours.yaml`) ; tant qu'un fichier de départ n'est pas complété, il compte « à remplir ». « Préparer » écrit le départ d'une capsule, d'un classeur de questions et d'autant d'exercices que voulu par objectif ; on peut y revenir pour en ajouter. Ces fichiers appartiennent au cours : toutes les versions qui traitent le module les voient. Avant la création, on ordonne et on renomme les sections ; ensuite, « Préparer » montre le vrai plan de la capsule, qui se change dans « Organiser la capsule ». Chaque exercice existant est listé sous les objectifs qu'il travaille et se place à la fin d'une section. Ses objectifs se cochent dans la page ; ils s'écrivent en tête de sa fiche (`# Objectifs travaillés : obj-01.02, obj-01.03`), le reste de la fiche ne change pas. Placer ou relier un exercice s'enregistre sur le moment. Le plan montre, sous chaque section, ce qu'elle appelle, dans l'ordre de la lecture immersive. Tant que la capsule et ses questions sont vides, « Refaire ce plan » les remplace (copie gardée dans `trame/sauvegardes/`). Le numéro interne d'une section (`s03`) ne sert qu'à relier la section à ses questions : il ne donne pas l'ordre, et les étudiants ne le voient pas.
- **Compléter le fonds** — travailler sur le fonds sans choisir de version, en quatre parties :
  - *Objectifs* : tous les objectifs, avec leurs colonnes (noyau ou complément, exigible, source, variante, approche). En créer (avec ou sans module), les reformuler, les rattacher à un module, voir ce que chaque version en fait. Un objectif sans module porte un numéro provisoire `obj-ar.xx`, attribué tout seul ; il prend celui de son module en le rejoignant. Un numéro déjà cité par une question, une capsule ou une fiche ne change pas : la page dit où il est cité.
  - *Modules* : en créer ou en modifier, avec leurs prérequis pris dans la liste et leurs objectifs. Un nouveau module n'entre dans aucune version tant que tu ne l'y mets pas. Un *module à faire* n'a qu'un nom : on y range déjà des objectifs et des notions, qui le suivent quand on le crée.
  - *Notions* : dire quels modules couvrent une notion et de quelles sources elle vient ; en créer (`H.x`, hors de la source principale). Rouge : le module manque. Bleu : hors module, par choix. Le fil historique compte comme un module. Le statut des modules se recalcule dans chaque version.
  - *Approches et variantes* : module par module, ou dans l'autre sens, une approche et les modules qui la proposent.

  Le **module 0** est l'introduction générale. Chaque version la donne à part, en tête du cours, ou au début d'un autre module, dont elle prend alors le statut. Elle ne compte pas dans la numérotation vue par les étudiants. Son statut se règle ici, comme pour tout module ajouté dans la page, ou dans « Préparer un choix » ; sa place, seulement ici. Pour les autres modules, le bouton « Préparer un choix » de chaque version ouvre l'essai devant ce module.

  Tout s'écrit dans `trame/fonds.yaml`.

**Exporter en Excel** écrit `trame/export_trame.xlsx` (modules × versions, notions × versions, objectifs, approches et variantes, séances et exercices, ressources, changements, choix à examiner, cadres, signalements) pour relire hors de l'atelier ou partager. C'est une **photo** : elle porte sa date, et l'outil ne la relit jamais.

Commandes : `python scripts/trameforge/trame.py <cours> [--exporter]` ; `python scripts/trameforge/couverture.py <cours> [<module>] [--chapitre <fichier>]` ; `python scripts/trameforge/squelettes.py <cours> <module> [--version <id>] [--exercice <objectif>]… [--refaire] [--ecrire]`.
