# Journal des versions

Chaque outil a son propre numéro de version (voir la page « État des outils » du site).

## Forge E-Learning 0.4 — en préparation (décembre 2026)

Premier essai réel de la traduction de bout en bout : un module d'un cours de mécanique des milieux continus traduit en anglais (capsule, questions, exercices), relu, déposé dans Moodle et joué dans les deux langues. Les défauts relevés ont été corrigés dans les outils, pour tous les cas, plutôt que dans ce module.

### TrameForge 0.2 — les fichiers de la trame font foi

- **Un seul jeu de fichiers** : `fonds.yaml` et `versions/<id>.yaml` contiennent toutes les données, qu'elles viennent du premier classeur, de la page ou d'une modification à la main. Les fichiers séparés (`ajouts.yaml`, `corrections.yaml`, `ouverture.yaml`, `parties.yaml`, `complements/`) disparaissent ; l'import ne sert qu'à démarrer un cours et refuse une trame existante.
- **Toute version se modifie dans la page**, avec un historique daté des décisions et leur annulation (`scripts/trameforge/decisions.py` ; `scripts/trameforge/fonds.py` remplace `ajouts.py`).
- **Façon de faire** de chaque version (traditionnelle, semi-autonome, classe inversée) : la page signale les statuts qui la contredisent.
- Le statut « cours » s'appelle « **cours magistral** » ; les anciens classeurs restent lus.
- **Le statut d'une notion se règle module par module** : une section traitée dans plusieurs modules peut avoir un statut différent dans chacun, et un module qui n'en cite que quelques sous-sections ne règle que celles-là. La page montre où une notion est répétée.
- **Quatre questions à la place du statut unique** : profondeur (travaillé, survolé, évoqué, impasse), cours magistral, travaux dirigés (en présentiel, en autonomie programmée, en autonomie libre, rien) et exigible. Les anciens statuts restent lus ; une réponse inconnue s'affiche « à compléter », elle n'est jamais devinée. Le statut court des jauges et des cases en est déduit.
- **Retrouver ce qui manque** : chaque « à compléter » mène droit à la liste à remplir, et « Préparer un choix » montre ce qui reste. La question « Évalué ou utilisé au bureau d'étude » disparaît : « Exigible » la remplace.
- **Un objectif se règle comme une notion**, dans « Préparer un choix » ; la page signale un objectif traité dont toute la source est en impasse, et un module en impasse dont une partie est traitée.
- **Fil historique** : sa forme se note pour chaque version (`fil_historique`).
- **Démarrer un cours sans Excel** : « Commencer une trame vide » écrit le premier cadre et la première version ; la page guide ensuite étape par étape. Les notions se créent d'après le sommaire de la source, les modules et leurs objectifs d'après une liste, d'un seul coup. Cadres et versions se créent et se modifient dans « Compléter le fonds » (`scripts/trameforge/cadres.py`). Un module dit aussi quelles notions, ou parties de notion, il couvre.
- **Écrire une liste sans surprise** : la page montre ce qui sera créé avant de l'écrire, signale un objectif sans module, et laisse tel quel ce qui existe déjà. Une saisie commencée est gardée dans le navigateur. Les notions se rangent dans les modules en une fois.
- **Séances une par une et évaluations** : un cadre peut décrire des séances différentes (`programme`) et ses évaluations (`evaluations` : sorte, nombre, durée, part de la note, où leur temps compte). Un devoir à la maison s'ajoute au travail personnel.
- **Temps par module** : chaque version garde les heures prévues par module (`temps`) et les compare au cadre.
- L'export Excel porte sa date : c'est une photo, jamais relue. Il a des feuilles « Quatre questions », « Séances et évaluations » et « Temps par module », nomme les modules et les objectifs, et liste ce qui reste à préciser (module sans objectif ou sans notion, temps qui contredit une réponse).
- **Chapitres de la source** : leur nom se garde (`chapitres`), depuis le sommaire collé ou « Nommer les chapitres ». Les objectifs se distinguent des notions dans la page.
- **Travail personnel déclaré** : il se saisit dans le cadre, à côté du travail personnel estimé. Il ne s'ajoute pas à la charge.

### TrameForge 0.1 — importer une carte du fonds, voir la trame

- **Import** ponctuel d'une carte du fonds (classeur) vers `data/cours/<cours>/trame/` : fonds (notions, modules, objectifs, approches et variantes), cadres, une version par colonne de cadre, signalements (`scripts/trameforge/import_carte.py`).
- **Trame du cours** (bouton de l'écran Cours, page en lecture) : une version en entier (graphe des prérequis, flèches selon l'état et ce que la version fournit), toutes les versions (modules × versions, comparaison de deux versions), compléter le fonds (tous les objectifs, modules, notions de la source, approches et variantes : à créer, modifier et rattacher sans choisir de version ; introduction générale en module 0, modules à faire).
- **Séances et exercices** : exercices du fonds (`trame/exercices.yaml` : ce qu'ils requièrent, ce que leur énoncé fournit) et compléments d'une version écrits à la main (`trame/complements/<version>.yaml` : exceptions au grain de l'objectif, rôle des exercices, séances avec leur socle et leur réservoir) ; nouvel onglet de la page et feuille de l'export Excel.
- **Version dérivée** (`derive_de`) : elle reprend les statuts et les séances de sa version de départ et n'ajoute que des ressources, des exercices en autonomie et des quiz. La page signale aussi les objectifs du cours qu'aucun exercice placé ne travaille. Elle peut aussi changer le statut de notions, avec une raison ; « Une version » et l'export Excel montrent ce qui change par rapport à la version de départ.
- **Examiner et préparer un choix** : comparer une version à n'importe quelle autre et voir ce que chaque choix entraîne (`scripts/trameforge/choix.py`) ; onglet « Préparer un choix » pour essayer des statuts dans un cadre donné et enregistrer le résultat comme version dérivée ; feuille « Choix à examiner » dans l'export ; une version enregistrée se rouvre pour être modifiée, les modules entraînés par un choix comptent dans le temps rendu, les prérequis manquants sont listés avant d'enregistrer.
- **Produire et contrôler** : ce qui existe pour chaque module d'une version, et contrôle de couverture entre les éléments des objectifs (`trame/elements.yaml`) et les sections, questions et exercices (`scripts/trameforge/couverture.py`). Né du module 1, où les invariants n'avaient pas de section.
- **Ajouter au fonds** un module ou un objectif né dans une version (`trame/ajouts.yaml`, `scripts/trameforge/ajouts.py`) : reçu par les versions qui en dérivent, proposé aux autres.
- **Modèle de carte** à remplir dans Excel pour démarrer la trame d'un autre cours (`scripts/trameforge/modele_carte.py`), créé et importé depuis la page « Trame du cours » d'un cours qui n'a pas encore de trame (`scripts/trameforge/depart.py`). Les parties du cours viennent du classeur ou de `trame/parties.yaml`.
- **Squelettes d'un module** (`scripts/trameforge/squelettes.py`, bouton « Préparer ») : capsule, classeur de questions et exercice à compléter, d'après les objectifs que retient une version, ajoutés aux sources du cours ; aucun fichier déjà rempli n'est modifié. Un exercice existant s'y place dans la capsule et s'y relie à un ou plusieurs objectifs. Prise en main par question d'enseignant : `outils/trameforge/PRISE_EN_MAIN.md`.
- **Nourrir une version** avec ce qui a été produit pour une autre (`scripts/trameforge/reemploi.py`, partie `reemploi` des compléments d'une version) : séance par séance, ce qui sert tel quel, ce qui est à adapter, à écrire ou hors programme ; signale un classement contredit par les statuts et les objectifs sans ressource ; feuille « Réemploi » de l'export.
- **Décider par-dessus la carte** : `changements` dans les compléments d'une version importée (module ou notion, nouveau statut, raison), et correction de son `cadre` ; un nouvel import ne les efface pas, les versions dérivées en héritent, la page les liste en tête de la version.
- **Corriger un lien de la carte** (`trame/corrections.yaml`) : un support associé à tort à une notion n'est plus proposé.
- **Introduction générale** : module 0 du cours, à part ou au début d'un autre module selon la version, sans décaler les numéros vus par les étudiants ; elle se règle aussi dans « Préparer un choix ».
- **Numéro provisoire** (`obj-ar.xx`) d'un objectif sans module : QuizForge signale une question qui porterait cette étiquette.
- **Exporter en Excel** la trame pour la relire ou la partager (`trame/export_trame.xlsx`).

### Atelier Forge 0.6 — organiser une capsule, annoncer avant de lancer

- **Organiser la capsule** (nouvel écran, bouton de l'écran Capsules) : à gauche les diaporamas de la capsule et leurs diapositives (vignette, « dans B-S2 », « hors du plan », « nouvelle »), à droite le plan. Ajouter ou retirer un diaporama ; insérer, déplacer (glisser, ◀ ▶, « vers la section… ») ou retirer une diapositive ; couper une section là où le propos change, réunir, créer ; titres modifiables, durée pour information. Questions de fin de section visibles (combien la banque en trouve, lesquelles), tirages et exercices déplacés un par un ; une section nouvelle reçoit un tirage sur `cap-mxx-<son identifiant>`. État de chaque diapositive (à reprendre, sans texte, à relire) et numéros à reprendre prêts à copier. Une section change de partie ou devient un approfondissement (partie annexe appelée depuis une section). Enregistrer n'écrit que `chapitre.yaml` ; l'onglet se relit seul au retour si le chapitre a changé (reprise, relecture) et refuse d'écraser un chapitre modifié entre-temps.
- **Schéma du plan** (en haut de « Organiser la capsule », repliable) : le fil (parties 1, 2, 3 ; sections 2.1…), ce que chaque section appelle (pratique en carré, approfondissement en losange, repères 2a, 2b… dans l'ordre de passage), la lecture choisie (ordre de passage, durée connue ou « à venir »), les appels manquants ou multiples ; recalculé à chaque modification. Calcul commun à tous les outils : `scripts/commun/plan_chapitre.py` (aussi en commande). Couleurs des étages par les rôles `etage_*` du profil.
- **Sources** : « Changer de fichier… » fait passer la capsule à une autre version du même diaporama ; le champ « Diapositives » accepte aussi `3;5;9`.
- **Traduction** : « Traduire » séparé de « Relire la traduction » ; il travaille dans les sections cochées (ou tout le chapitre), annonce le nombre de textes et de caractères avant de lancer, et reprend où il s'était arrêté. La relecture s'ouvre à tout moment, limitée aux sections cochées. Une phrase présente dans plusieurs textes (voix, bulle, titre) n'est traduite qu'une fois ; dans le relecteur, « ✓ Fait » la propose aux textes non relus qui la contiennent (point sable, « Rétablir l'ancienne »), et « Même texte ailleurs » montre côte à côte les autres traductions, avec celles qui diffèrent. Un texte relu ou retouché à la main n'est jamais modifié. Même principe dans les relecteurs d'exercices et de quiz (à « ✓ Relue »), formules comprises.
- **Voix** : la carte part de la voix de la capsule (et non plus d'un réglage de l'atelier), montre les voix mêlées, annonce avant de lancer combien de pas seront refaits et pourquoi, prévient si la voix de la capsule change ou si des sections prendront une autre voix ; « Voix précédente » ; « Arrêter » ne laisse rien de faux.
- **Lecteur et PDF** : « Ouvrir le lecteur » ouvre le lecteur construit le plus récemment (capsule seule ou édition), dit lequel et propose les autres ; un PDF n'est dit à refaire que si le contenu du lecteur a changé (empreinte notée à côté du PDF), plus d'après la date des fichiers.
- **Glossaire** : le féminin des formes françaises est reconnu comme le pluriel (« contracté » trouve « contractée ») ; une entrée s'écrit au masculin singulier. Un terme répété doit être traduit chaque fois : l'écart reste, avec son compte (« repère → frame 1/2 »), tant que ce n'est pas le cas.
- **Première traduction des exercices et des questions** : le relecteur d'une fiche ou d'un classeur a un bouton « Traduire les textes vides » (Argos, comme les capsules), par lots enregistrés un à un ; formules et expressions de tirage protégées, rien n'est marqué relu (`scripts/commun/pretraduire.py`).
- Corrigé : l'estimation de la durée d'une section plantait sur une bulle traduite (écran Capsules, construction).

### CapsuleForge 0.10 — diapositives suivies, plusieurs diaporamas, voix de la capsule

- **Diapositives suivies par leur identifiant PowerPoint** (`sid`, noté à la première reprise) : une diapositive déplacée, ou une diapositive voisine insérée ou supprimée, ne fait plus rien perdre ; le pas garde son nom (`d16`) pour toujours, une diapositive nouvelle reçoit un nom libre (`d16a`) ; le journal de reprise dit les diapositives renumérotées, retirées du plan et nouvelles. Commande `diaporama` : la capsule passe à une autre version de son diaporama.
- **Une section peut prendre ses diapositives dans plusieurs diaporamas** (`source.extraits`, dans l'ordre de la section) ; l'ordre de la capsule est celui du plan, le diaporama sert de réservoir ; `diaporamas` liste les sources de la capsule. L'ancienne forme est lue et convertie. La reprise d'un diaporama garde à leur place les pas venus des autres.
- **Traduction** : `traduire --sections` (le moteur et la relecture se limitent à ces parties ou sections) et `--estimer` (textes et caractères, sans rien écrire) ; le moteur travaille par lots et écrit après chaque lot.
- **Voix** : voix de la capsule par langue (`voix.<langue>`), changée seulement par une génération sur tout le chapitre ; chaque son nommé d'après son contenu (`<pas>.<langue>.<empreinte>.wav`) et chapitre réécrit après chaque pas (une génération arrêtée reprend où elle en était) ; voix précédente gardée et remise par `voix --revenir` ; vitesse notée dans chaque pas.
- La durée d'une section est recalculée comme à la reprise quand son plan change.
- **Pastilles du lecteur** : une forme et une couleur par étage (rond : fil ; carré arrondi : exercice ; losange arrondi : approfondissement ; rôles `etage_*` du profil), rangées dans l'ordre de passage avec un fond par partie du fil, coupé en flèche en fin de ligne ; repères du plan (1, 2.3, 2a) dans les pastilles, le plan et la barre de titre, à la place des lettres. Le plan intègre aussi l'exercice appelé par un approfondissement.
- **PDF dans l'ordre de la lecture immersive** : plan en tête avec liens internes ; repère et marque d'étage sur chaque section ; bandeau « Passer à » et lien de retour autour de chaque pratique ou approfondissement ; un exercice imprimé en énoncé avec un espace de réponse, au lieu d'une page vide.

### Traduction : capsules (CapsuleForge)

- **Mise en forme des diapositives traduites** : chaque passage dont le style visible (gras, italique, souligné, couleur, taille, lien) diffère du reste de son paragraphe est entouré d'une balise numérotée (« <1>Question éclair :</1> … ») que le traducteur place dans sa traduction ; à la construction, chaque passage retrouve son style. Indices, exposants et polices des symboles se déduisent du caractère, sans balise. Dans le relecteur, l'original montre chaque passage dans son style et les balises sont des boutons verrouillés (« ✓ Fait » refusé tant qu'une balise manque). Les balises ajoutées par une nouvelle lecture du diaporama sont posées d'elles-mêmes quand leur place est sûre.
- **Liens cliquables sur l'image** : à l'export, PowerPoint donne la place de chaque texte lié, ligne par ligne et pour chaque état de l'animation (`images/liens.json`) ; le lecteur et le PDF y posent une zone cliquable, aussi sur les diapositives traduites et habillées. L'ancre d'une adresse (`#section`) est gardée. Un lien n'est jamais recréé dans PowerPoint (seule son apparence est reprise).
- **Relecteur** : apparence sombre (bouton ◐, ou celle de l'atelier) ; termes du glossaire du cours et écarts sous chaque traduction.
- **Questions et exercices traduits dans leur outil** : une question déjà traduite dans son classeur QuizForge, ou un exercice dont la fiche a sa traduction ExoForge, prend cette traduction (la banque ou la fiche fait foi) ; une capsule lit directement le classeur QuizForge quand il est plus récent que sa banque, sans reconversion.
- **Traduction automatique** : le moteur choisi (Argos, DeepL) remplit les traductions vides (bouton « Traduire » depuis l'Atelier 0.6 ; à l'ouverture du relecteur auparavant) ; les formules et les symboles sont protégés du moteur ; une traduction est retrouvée par son texte dans tout le chapitre. Les indices et exposants de PowerPoint sont repris en caractères Unicode dans le texte des diapositives.
- **Voix de synthèse** : prononciation corrigée par une table à trois niveaux (toutes les capsules, le cours, la capsule) ; choix du locuteur d'une voix Piper (`modèle:locuteur`).

### Traduction : exercices (ExoForge)

- **Relecteur de traduction** (`traduire.py`, bouton de l'écran Exercices) : la fiche texte par texte, formules rendues et verrouillées, à côté de l'exercice réel résolu dans les deux langues ; la traduction vit à côté de la fiche (`<fiche>.en.yaml`), et `build.py --langue en` construit la version traduite, aussi depuis l'atelier.
- **Phrases fabriquées par le code de la fiche** (calculs, expressions `{=…}`, lignes de tableau) : repérées et traduites d'un bloc dans le relecteur, à l'étape qui les affiche, valeurs verrouillées et déplaçables ; une phrase non traduite est signalée à la construction.
- **Nombres décimaux selon la langue** : dans la version anglaise, les nombres mis en forme par le moteur et les valeurs sans mot écrites en dur (« √3/2 ≈ 0,866 ») s'écrivent avec un point ; la construction signale un texte qui écrit encore un nombre à la française, et un nombre mis en texte par le code sans `fmt` (`toFixed`), qui garderait un point décimal en français.
- **Recommencer l'exercice** : `conclusion.score` choisit le score envoyé à la plateforme quand on recommence dans la même tentative (meilleur passage par défaut, ou dernier) ; l'écran de fin donne le score retenu.
- **Questions (QuizForge)** : relecteur de traduction (`quizforge traduire`), une question par écran, formules rendues et verrouillées ; la traduction vit dans le classeur lui-même (colonnes « … EN » et « Relu EN »), et la conversion produit les versions anglaises pour Moodle.
- Relecteurs d'ExoForge et de QuizForge : page de fin quand tout est relu ; ouvrir un relecteur ne réécrit plus un fichier inchangé ; apparence de l'atelier ; termes du glossaire et écarts.

### Traduction : le cours (AtelierForge)

- **Traduire le cours** (écran Cours) : titre, description, objectifs et textes des éditions (mentions, pied de page), et l'adresse de chaque lien dans la langue (pour Wikipédia, la page équivalente est proposée). Appliqué par les trois outils : couverture du PDF, accueil du lecteur, champ `{cours}` des diapositives traduites, liens des capsules, des questions et des exercices.
- **Glossaire du cours** (`glossaire.yaml`, format `forge-glossaire/1`) : traduction retenue de chaque notion, formes interdites, l'expression la plus longue l'emporte. Les relecteurs des capsules, des exercices et des questions montrent les termes trouvés et signalent les écarts, auxquels on répond « Normal ici » ou « À revoir pour le glossaire » (`glossaire_ecarts.yaml`). La carte « Glossaire » de l'écran Cours révise les écarts à revoir : choix préparés et retenus un à un, puis appliqués en lot ; le glossaire est modifié sur place, mise en page gardée, après une copie. Page « Glossaire du cours ».
- Les relecteurs ouverts par l'atelier prennent son apparence (jour ou nuit).

### Versions rangées dans le cours

- **Une version ne change que si ce que reçoivent les étudiants change** : après la construction d'un exercice ou d'une capsule, le contenu des paquets (fichier par fichier, versions traduites comprises) et des PDF est comparé à la dernière version ; fins de ligne, numéro de version et dates du PDF ne comptent pas. Une retouche des outils ou une traduction réenregistrée à l'identique ne crée plus de version ; une capsule identique n'est même pas reconstruite la fois suivante, et le paquet numéroté pour rien est retiré de `dist/`.
- La version d'un exercice range aussi un paquet par langue traduite (`<id>_en_v2_scorm12.zip`) ; l'empreinte d'une capsule tient compte des traductions de ses fiches, de ses banques et classeurs de questions et de la traduction du cours ; celle d'un quiz, des liens traduits du cours qu'il contient.
- AtelierForge : le paquet SCORM d'un exercice est celui de la version d'origine (la version traduite a son bouton) ; l'état « classeur modifié depuis » d'un quiz se lit d'après sa dernière version rangée.

### Capsules (CapsuleForge)

- **Objets superposés à la diapositive** : image et bulle (`image`, `bulle`), pour les avatars des personnages d'un cours et les rappels.
- Formules LaTeX (`$…$`) affichées dans les questions et les rétroactions de fin de section.
- Texte des diapositives : les formules TikZ en sont extraites, les schémas TikZ restent en image ; le voile d'un spot cache ce qui est dessous, dans le lecteur et la relecture.
- AtelierForge : reprise de quelques diapositives seulement d'un diaporama.

### Questions (QuizForge)

- **Étiquettes réservées** : section (`mxx-syy`), objectif (`obj-xx.yy`) et question retenue pour la capsule de sa section (`cap-mxx-syy`), contrôlées par `valider` (étiquette mal écrite, capsule d'une autre section, question sans section ou sans objectif).
- **Fiche de relecture** : une page HTML écrite à chaque conversion, une carte par question rangée par section (commande `relire`).
- Une image possible dans l'intitulé de toute question ; contrôles des options insensibles aux formules.

### Exercices (ExoForge)

- Ordre des blocs de l'énoncé au choix (`ordre`) ; texte de conclusion affiché ; espaces insécables de la typographie française, aussi autour des formules.

### Profils, diaporamas et identité

- **Profil « Autre »** (jeu de couleurs à dominante verte et modèle PowerPoint à la mise en page différente, pour essayer le changement de style des diapositives d'un profil à l'autre ; Ecole1 et Delattre partagent le même modèle, aux couleurs près) ; rôles de couleur des personnages d'un cours (`roleMath`, `roleMeca`, `rolePhy`) dans les jeux de couleurs des profils.
- `typo_fr_pptx` : espaces insécables de la typographie française dans un diaporama `.pptx` ; commandes LaTeX des diapositives : bibliothèques TikZ des démonstrations guidées, tenseurs d'ordre 3 et 4.
- Identité visuelle de la 0.4 : bandeaux et logo de TrameForge, futur éditeur de scénario pédagogique.

### Bibliographie et skills

- **Bibliographie « Concevoir un cours »** : axes J à O (scénarios, parcours, démarches, alignement, stratégies, IA), 6 pages d'axe et 90 fiches ; axe P (seuil de réussite et barème après correction), 47 fiches ; `forge.bib` à 829 références, lexique régénéré ; seconde table des axes à l'accueil, présentée comme une étude préliminaire de l'étape « Concevoir ».
- **Skills publics** `critique-pedagogie` et `lit-review-pedagogie`, utilisables sans le dépôt.

## Forge E-Learning 0.3 — novembre 2026

### Atelier Forge 0.5 — cours et éditions (première étape)

- Écran Cours et sélecteur « Cours » en haut de la page : un cours (`data/cours/<nom>/cours.yaml`) désigne ses classeurs, fiches, capsules, diaporamas et dossiers d'exports sans les déplacer ; il a des déclinaisons (école, campus, parcours, niveau, codes, une ou plusieurs langues) et des éditions (année, promo, groupes avec leur campus et leur langue), modifiables dans l'écran. Le cours choisi limite les listes des écrans Questions, Exercices, Capsules et Bilans ; ce qu'on crée lui est ajouté. « Nouveau cours » à partir des dossiers qui portent son nom, ou de rien avec une arborescence standard (syllabus et fiche de compétences à remplir) ; nouvelle déclinaison, nouvelle édition (copie de la précédente) ; objets « à ranger ». Commande `python scripts/forge/cours.py liste | montrer | verifier | proposer`.
- CapsuleForge : `nouvelle` accepte un chemin (capsule créée dans le dossier `capsules/` d'un cours).
- Deuxième étape : l'édition choisie règle les outils. Option `--cours cours[:déclinaison[/édition]]` de QuizForge (`convertir`, `bilan`), ExoForge (`build.py`) et DiagForge : profil de l'école, catégorie Moodle, effectif, étiquettes du cours et codes de l'enseignement et du bloc, date et titre de la séance dans le plan du quiz ; les options données l'emportent. Dans l'atelier : profil proposé d'office, « Convertir… » prérempli (prochaine séance, effectif), dossier des exports de l'édition dans Bilans, cours choisi et prochaine séance sur l'accueil ; séances et effectif dans l'édition ; une édition en cours par déclinaison.
- Versions des conversions : avec `--cours`, chaque conversion QuizForge devient une version rangée dans l'édition (ou le cours pour un extrait commun), au nom explicite (`<classeur>_S03_v2_moodle.xml`), jamais écrasée, avec sa fiche `version.yaml` ; une reconversion identique n'écrit rien. Registre par édition (`registre.yaml`) : convertie, importée dans Moodle, passée, bilan fait, abandonnée ; écran « Registre » dans l'atelier. DiagForge reconnaît la version du test d'après les questions de l'export XML, l'écrit dans un onglet « Version » du bilan et inscrit le bilan au registre. ExoForge : avec `--cours`, le paquet SCORM est rangé de même comme version de l'édition (`exercices/<id>/v2/`), au registre. Les capsules suivront, une fois séparés le contenu et la signalétique d'une édition.
- Troisième étape : cours de démonstration `donnees/cours/traction/` (déclinaison bilingue pour l'école fictive Ecole1, édition 2026, registre avec une version de quiz) ; pages du site « Format d'un cours » (`cours.yaml`) et « Versions et registre » (`registre.yaml`, `version.yaml`) ; captures de l'écran Cours et du registre. Déclinaison : cours et catégorie Moodle saisis dans le formulaire. Profil d'établissement : clé facultative `campus` (Ecole1 : Nord, Sud). Rapports QuizForge sans chemin personnel (chemins relatifs au dépôt).
- Écran Réglages : chaque classeur ajouté et chaque diaporama retrouvé a son bouton « Oublier » ; un chemin qui n'existe plus est marqué « introuvable ».

### Atelier Forge 0.4 (nouveau)

- Une page dans le navigateur qui lance les outils Forge sans ligne de commande : double-clic sur `Forge.bat` à la racine du dépôt. Premier lot : état de l'ordinateur (modules, PowerPoint, voix) et écran Exercices (ExoForge : construire, essayer avec des valeurs fixes ou tirées, montrer le paquet SCORM, choisir une autre fiche par le dialogue de fichiers de Windows) ; journal des tâches en direct, arrêt d'une tâche, fermeture avec l'onglet. Les écrans suivent l'ordre des outils, du plus simple au plus complet (Questions, Exercices, Capsules, Bilans) ; 
- Écran Capsules (CapsuleForge) : état de chaque capsule section par section (diapositives reprises, images, texte dit, relu, traduction et voix par langue, questions, remarques de `verifier`) et toute la préparation par boutons : reprendre un diaporama (retrouvé seul dans e_learning ou par « Parcourir… »), importer une vidéo, transcrire, relire, traduire et relire la traduction, voix de synthèse, vérifier, construire avec paquets SCORM 1.2 ou 2004. Les écrans de relecture s'ouvrent dans un onglet. Une capsule écrite pour l'ancien lecteur se met à jour d'un bouton.
- « Montrer » et « Ouvrir » mettent l'explorateur, le classeur ou la fiche au premier plan (Windows les laissait derrière le navigateur, l'icône clignotant dans la barre des tâches) ; un deuxième clic pendant l'ouverture n'en ouvre plus un autre.
- Apparence jour ou nuit (bouton en haut de la page, ou comme Windows dans Réglages) ; logos et icônes suivent.
- « Autre classeur… » ajoute à la liste un classeur pris hors de data/quizforge (gardé, à retirer d'un bouton). Paquets SCORM listés par contenu (capsule entière, partie B…) et format, au lieu du nom de fichier.
- Écrans Questions (QuizForge : ouvrir dans Excel, valider, convertir pour Moodle avec plan de séance, nouveau classeur, réunir un classeur et sa traduction), Bilans (DiagForge : bilan d'un dossier d'exports Moodle, fiche du professeur ouverte à la fin) et Réglages (profil proposé d'office, chemins des diaporamas retrouvés) : toute la suite Forge se lance désormais depuis l'atelier.
- Filmer l'écran depuis l'atelier : écran, micro et caméra en listes, panneau d'enregistrement Pause / Reprendre / Fin, import dans la section à la fin. Nouvelle capsule aussi à partir d'une manipulation enregistrée dans un logiciel ou d'un projet ActivePresenter ; ancien éditeur accessible pour les capsules de l'ancien lecteur.
- Mode d'emploi de l'atelier avec captures (page « Atelier Forge » du site, en tête des outils).
- Filmer : bouton « Tester » du micro (niveau de la voix et conseil) ; réglage du caméo (place ou « pas de caméo », taille, forme) dans la carte « Construire » ; manipulation enregistrée avec les mêmes boutons que le film (Nouvelle étape, Pause, Fin), les clics faits dans l'atelier écartés des pas (marqués « ignorer », retirés du lecteur) ; « Arrêter » pendant un enregistrement le termine et le garde (un second clic abandonne) ; « Nouvelle capsule » d'après une manipulation : la liste des écrans est celle de l'ordinateur (elle en proposait toujours trois).
- « Nouvelle capsule… » : à partir d'un diaporama (plan proposé, reprise du diaporama enchaînée) ou vide (pour une vidéo).
- Mode d'emploi de CapsuleForge et page du fichier `chapitre.yaml` sans « format 1 / format 2 » : on parle de capsules (cours ou didacticiels) et de l'ancien lecteur.

### Site et dépôt

- Documentation (lot 6) : section « Une capsule, plusieurs écoles » dans le mode d'emploi de CapsuleForge (la chaîne de la capsule nue à l'édition, quatre captures : accueil habillé, volet « Texte », diapositive traduite, page du PDF ; carte « Construire » de l'atelier) ; « État des outils » et « Prochaines étapes » mis à jour ; exemples sans nom d'entreprise réelle. AtelierForge : l'état d'une capsule dont la narration est traduite avant toute voix ne provoque plus d'erreur. Lecteur : un bouton enfoncé reste lisible quand la souris est dessus.
- AtelierForge : un écran quitté pendant qu'il attendait le serveur n'ajoute plus ses éléments à l'écran suivant (passer vite de « Capsules » à « Bilans » faisait apparaître la capsule sous les bilans) ; un bouton qui réaffiche son écran après une action ne reprend plus la page si l'on en a changé.
- CapsuleForge (lot 6, étape 5 : PDF de la capsule) : `construire --pdf` écrit un PDF à partir du lecteur construit (couverture habillée, diapositives dans leur dernier état, texte dit et, à la demande, texte des diapositives avec formules, place pour les notes en marge ou dessous, langue au choix, pied de page et numéros de page), imprimé par Edge ou Chrome sans fenêtre (`imprimer.html` à côté du lecteur sinon). Le PDF est mis dans le paquet SCORM, ouvert par le bouton « PDF » du lecteur et rangé avec la version de l'édition. AtelierForge : options PDF de la carte « Construire ». Texte dit d'un pas sans son traduit dans le volet Texte.
- CapsuleForge (lot 6, étape 4 bis : diapositives traduites) : pour chaque autre langue du chapitre, les diapositives PowerPoint dont des textes sont traduits sont réexportées avec ces textes à la place des textes d'origine (paragraphes et cellules retrouvés par leur texte, mise en forme gardée), pour la capsule nue comme pour une édition (formes d'édition, champs, modèle de l'école) ; images en cache (`_editions/`), dans l'empreinte des versions ; le lecteur montre le fond et les apparitions traduits dans la langue des sous-titres. Sans PowerPoint et sans cache : images en langue source pour la capsule nue (signalé), arrêt pour une édition. Liens hypertextes des diapositives gardés : cliquables dans le volet « Texte » (source et traduction), laissés en place avec leur style sur les diapositives traduites. `traduire` ne demande plus les titres des trois parcours standard, traduits par le lecteur.
- CapsuleForge (lot 6, étape 3 bis : le texte des diapositives reste du texte) : `capsuleforge pptx` garde le texte de chaque diapositive dans le pas (`texte_diapo` : titres, paragraphes et niveaux, tableaux, équations IguanaTeX par leur code LaTeX, clic d'apparition, formes d'édition) ; `--sans-images` l'ajoute à une capsule déjà reprise. Volet « Texte » du lecteur : texte de chaque diapositive au fil des clics, équations en vraies formules (MathJax embarqué, macros du préambule et jeu de couleurs LaTeX de l'école), champs remplis et formes d'édition choisies pour l'édition, langue des sous-titres ; boutons A−, A+ et « Aéré » (lettres et mots espacés, police sans empattement courante, volet et sous-titres). Traduction : le texte des diapositives entre dans `traduire` (clés `diapo/…`, écran de relecture avec la diapositive) ; une nouvelle reprise garde les traductions des textes inchangés. Clé `latex` du chapitre (préambule des équations).
- CapsuleForge (lot 6, étape 4 : modèle de l'école) : clé `modele` (`.potx`) de l'habillage du profil ; à la construction d'une édition, PowerPoint applique ce modèle au diaporama ouvert (jamais enregistré) et réexporte toutes ses diapositives avec le thème, les polices, les couleurs et le masque de l'école, champs du masque remplis, pieds de page de l'auteur cachés. Chaque diapositive garde sa disposition (appariée par son nom, remise si PowerPoint en choisit une autre) ; une disposition absente du modèle ou un format différent sont signalés. Le modèle entre dans l'empreinte de la version et la clé du cache. Profil `Ecole1` : modèle fictif `modele_ecole1.potx`.
- CapsuleForge (lot 6, étape 3 : habillage dans PowerPoint) : formes d'édition nommées dans le volet Sélection (« cf édition » montrée dans toute édition, « cf édition ecole1 » pour ce public seulement, « cf nu » dans la capsule nue seulement) et champs `{cours}`, `{code}`, `{promo}`, `{annee}`, `{ecole}`, `{enseignant}`… écrits dans les diapositives. `capsuleforge pptx` exporte la capsule nue : formes d'édition cachées, champs vides (avec leur séparateur voisin ; une forme qui n'a plus que des séparateurs est cachée), formes du masque et pieds de page sans champ cachés, sauf `powerpoint: {masque: garder}` dans le chapitre. `construire --cours` refait par PowerPoint les seules diapositives habillées, pour l'école et les variantes de l'édition, avec les valeurs de l'édition ; le diaporama est retrouvé là où il a été repris (`source.chemin` de la section) ou par les réglages de l'atelier ; ces images sont gardées en cache (`_editions/`, refaites si le diaporama ou l'habillage change) ; sans PowerPoint et sans cache à jour, la construction s'arrête.
- CapsuleForge (lot 6, étape 2 : variantes) : partie, section, pas ou phrase réservés à une variante (`variantes`) ou retirés pour elle (`sauf`), phrase remplacée (`pour`, son `audio_pour`), image (`fond_pour`) et zones floutées par variante ; la capsule nue n'en garde rien. Une phrase retirée coupe son extrait de narration et de voix de synthèse, la suite est recalée. `construire --variante a,b`, ou avec `--cours` les variantes de la déclinaison et de l'édition (plusieurs actives ensemble : école, parcours, année). Bouton « Public » de chaque phrase dans l'écran de relecture. `verifier` signale les noms d'établissements restés dans la capsule nue (liste privée `data/capsuleforge/noms_a_eviter.txt`). AtelierForge : champ « Variantes des capsules » de la déclinaison et de l'édition.
- AtelierForge et CapsuleForge (lot 6, étape 1 : habillage des capsules) : `construire --cours` habille une capsule nue pour l'édition (charte et logo de l'école, écran d'accueil, pied de page, crédits en fin de parcours, filigrane sur les images si l'édition le demande, exercices ExoForge à la même charte, paquets au nom de l'édition) et la range comme version (`capsules/<capsule>/v1/`, `version.yaml`), inscrite au registre ; reconstruire sans changement ne crée pas de version. Clé `habillage` du profil d'établissement (Ecole1 : logo fictif) ; édition : `enseignant`, `filigrane`. Lecteur : format d'affichage fixe (`affichage`, 16:9 par défaut), images d'un autre format centrées sans déformation dans la couleur du cadre. Dans l'atelier : capsule construite pour le cours choisi, bouton « Registre » des capsules, champs Enseignant et Filigrane de l'édition.
- AtelierForge : formations, codes et promotions décrits par le profil d'établissement (clés facultatives `structure`, `campus` et `parcours` avec codes courts, `formations` avec niveaux, modalités FISE / FISA / FISEA / FC, RNCP et `suite`, `codes` (gabarits), `promo`) ; la déclinaison reçoit formation, modalité, RNCP et abrégés, l'atelier propose les codes (`MEC-L3-TR`) et la promo, `cours.py verifier` signale un code hors gabarit. Cours de démonstration : codes MEC-L3 et MEC-L3-TR.
- AtelierForge : vocabulaire générique dans les cours. Les codes d'une déclinaison s'appellent `enseignement` et `bloc` ; le profil d'établissement peut donner ses propres mots (`vocabulaire` : enseignement, bloc, parcours), que l'écran Cours affiche. Exemples de la documentation et cours de démonstration sans nom d'établissement réel.
- Identité visuelle : l'atelier s'appelle AtelierForge et a son logo et ses icônes (en-tête, onglet du navigateur, accueil) ; chaque mode d'emploi d'outil s'ouvre sur le bandeau de l'outil, jour et nuit (à la place de l'icône, dont les coins restaient blancs en mode nuit) ; bandeau de la famille Forge v0.3 (avec AtelierForge) sur l'accueil, où AtelierForge rejoint le tableau des outils.
- Captures du mode d'emploi d'AtelierForge refaites sur la version 0.5 (sélecteur « Cours », écran Cours) ; pages « État des outils » (section AtelierForge 0.5, caméo, versions et `--cours`) et « État de rédaction » mises à jour pour la 0.3.
- AtelierForge : un bilan fait sur le cours de démonstration (`donnees/cours/`) ne réécrit plus son registre publié ; les fiches d'exercices affichent leur cours et leur chapitre.
- Outils présentés partout dans l'ordre QuizForge, ExoForge, CapsuleForge (qui utilise les deux premiers), DiagForge (qui analyse les trois autres) : sommaire du site, accueil, état des outils, prochaines étapes, README.

### CapsuleForge 0.9

- Caméo : la webcam filmée avec `filmer --webcam` est montrée en médaillon dans le lecteur, calée sur la vidéo (bouton « Caméo », touche V pour la masquer) ; nouvelle commande `cameo` pour sa place (ou `aucune`), sa taille et sa forme (champ `cameo` du chapitre).
- `enregistrer` : un enregistrement interrompu (fenêtre fermée, tâche arrêtée) n'empêche plus de recommencer sous le même nom ; il est mis de côté dans `_interrompu_<date>/`. Commandes « etape », « pause », « fin » lues sur l'entrée (boutons de l'Atelier Forge).
- `filmer --tester-micro` : écoute le micro 4 s et donne le niveau de la voix avec un conseil ; à l'import, une voix trop faible est relevée vers −20 dBFS (au plus +30 dB, sans saturer).
- Correction : les vidéos d'écran (`filmer`, `video`) n'avaient que des images clés, d'où des fichiers dix à quarante fois trop lourds (une minute filmée : 100 Mo au lieu de 3 à 8 Mo) ; les vidéos déjà importées gardent leur taille (`video --remplacer` les allège, mais refait leurs pas : transcription et relecture à refaire).
- `filmer` : une ligne « pause » reçue sur l'entrée met en pause ou reprend, toute autre ligne termine (boutons de l'Atelier Forge ; Entrée termine toujours).
- Nouvelle commande `nouvelle` : crée une capsule (`data/capsuleforge/<nom>/chapitre.yaml`) vide, ou à partir d'un diaporama avec un plan proposé — une partie par section PowerPoint, des sections de quelques minutes d'après le minutage enregistré (`--decoupe auto --minutes 6`), une par diapositive ou une seule ; diapositives masquées laissées de côté ; rien n'est écrasé.
- Titres et notes des diapositives : un retour à la ligne dans un paragraphe (Maj+Entrée) donne une espace (« Tenue en Servicedes structures » devenait « Tenue en Service des structures »).
- Paquets SCORM 1.2 en plus de SCORM 2004 (`construire --scorm … --scorm-version 1.2`) ; le lecteur reconnaît seul la version de la plateforme.
- Traduction des questions QuizForge et des exercices ExoForge d'un chapitre (`traduire`, même fichier et même écran de relecture que les sous-titres) ; exercice traduit avec les boutons du moteur en anglais.
- Remarques de `verifier` affichées dans l'écran de relecture (encadré « À vérifier sur ce pas », « ⚠ » dans la liste des pas).
- Un seul serveur local (`serveur_local.py`) pour l'éditeur, la relecture et la relecture des traductions (sans changement visible).
- La reprise d'un diaporama (`pptx`) est dans `pptx_lire.reprendre` (sans changement visible).
- Raccourcis clavier et bips communs à `enregistrer` et `filmer` (`raccourcis.py`) ; bips joués par la sortie son de Windows (ils étaient muets sur beaucoup de portables).
- Une seule règle de découpage en phrases (`format_chapitre.decouper_phrases`) pour la relecture, la transcription et la voix de synthèse ; une diapositive sans enregistrement garde son gras dans les sous-titres.
- `filmer` vérifie la section avant de filmer (et non après) ; `--section` facultatif avec `--sans-import` ; message d'erreur avec la liste des parties.
- Réponses numériques des exercices arrondies dans les traces (0,66 au lieu de 0.6599999999999999) ; écran de départ d'une section mis à jour quand on change de langue.
- Correction : réponse numérique d'une question de fin de section écrite comme un calcul (« 5000/100 ») lue comme dans ExoForge (fractions, opérations, virgule, unité finale ignorée) ; elle n'était lue que jusqu'au premier signe (5000/100 était compté faux, 50/1 juste).
- Correction : le plan du lecteur n'affiche plus « Exercice : Exercice : … » quand le titre de la fiche ExoForge commence déjà par « Exercice : ».
- Mode d'emploi : captures du lecteur de chapitre (section, questions, exercice) et de l'écran de relecture, faites sur un chapitre de démonstration fictif.
- Correction : relancer `pptx` sur un chapitre effaçait les voix de synthèse des autres langues (champ `voix` des pas) ; elles sont gardées, comme la caméra, les gestes et les autres champs que la reprise ne produit pas.
- Code réorganisé sans changement de comportement : `format_chapitre.py`, `construire_chapitre.py` et `lecteur_chapitre.html` (anciennement `format2.py`, `construire2.py`, `lecteur2.html`) ; fonctions partagées rendues publiques (`ordonner`, `minsec`, `masquer`, `fiche_exoforge`, `trouver_section`) ; sons (`sons.py` : rééchantillonnage, écriture WAV) mis en commun.

### CapsuleForge 0.9 — relecture sans voix, vidéo insérée, PDF à part

- Relecture sans voix, étape R−1 : guide « Préparer son diaporama pour CapsuleForge » (six degrés de préparation, du diaporama brut au diaporama enregistré ; niveaux de la capsule dans PowerPoint ; parties et sections ; niveau des dispositions de titre déclaré dans le profil ; balises des notes `[clic]`, `[pause]`, `[note]` ; accroche, pause et débit par défaut) et cinq diaporamas d'exemple, un par degré (`outils/capsuleforge/exemples/diaporamas/`) ; le contrôle du dépôt accepte les `.pptx` des dossiers `exemples/` des outils.
- Relecture sans voix, étape R1 : un objet peut être accroché à une phrase du texte dit (`phrase`, `ancre`, `decalage_s`) au lieu d'un instant fixe ; son instant suit la voix (nouvelle voix de synthèse, autre langue), les phrases coupées ou fondues à la relecture et les pauses (`pause_s` d'une phrase). Réglages par chapitre (`calage` : décalage −0,4 s, pause 0,4 s, débit par langue) ; sans voix, instants estimés au débit. Commande `accrocher` et bouton « Accrocher aux phrases » de l'atelier pour les capsules existantes. Corrige les apparitions restées aux anciennes secondes après une nouvelle voix.
- Relecture sans voix, étape R4 : la reprise lit le scénario du diaporama. Sans enregistrement, les notes deviennent les phrases du texte dit, sans leurs balises ; chaque clic est accroché à sa balise `[clic]` (ou, sans balise, à la phrase de même rang), `[pause]` et `[pause 2 s]` donnent la pause après une phrase, `[note] … [/note]` reste à l'enseignant ; une nouvelle reprise met le texte à jour s'il n'a pas été retouché. « Nouvelle capsule » d'après un diaporama propose le plan de sa structure (diapositives de partie, sections PowerPoint, page de titre laissée de côté), avec les niveaux des dispositions du profil choisi. Diagnostic du degré de préparation à la création et à la reprise, et commande `diagnostic`. Équations natives de PowerPoint lues en LaTeX (volet « Texte », PDF) ; formes rangées dans un bloc de compatibilité (équations) prises en compte ; étiquettes d'une lettre posées sur un schéma écartées du texte de la diapositive.
- Relecture sans voix, étape R2 : l'écran de relecture montre et règle les accroches (phrase, début ou fin, décalage ; « ▣ accrocher… » au début d'une phrase), un champ « pause » par phrase, et lit un pas sans son à l'horloge muette (instants estimés au débit, marqués « ≈ », jamais écrits) ; couper ou fusionner une phrase garde les accroches, un objet coupé là où il tombait annonce le second morceau ; un spot, cadre ou pointeur ajouté dans une phrase lui est accroché. Les caches ne sont plus accrochés par `accrocher`.
- Relecture sans voix, étape R3 : la voix de synthèse rend la pause de chaque phrase (`pause_s`, sinon celle du chapitre) ; dans une autre langue, les pauses données sont rendues telles quelles et les autres silences suivent la voix d'origine ; changer une pause fait refaire la voix (les voix sans pause ne sont pas refaites). Les objets accrochés suivent les nouveaux instants.
- Relecture : chaque ligne de texte dit porte son numéro (L1, L2…) sous sa durée ; les accroches s'y réfèrent (« · L2 −0,4 s »).
- Vidéo insérée, étape V1 : à la reprise, une vidéo posée sur une diapositive est extraite du diaporama, recadrée comme dans PowerPoint, sans son, à la taille choisie (`fine` : 1,5 fois sa zone, par défaut ; `standard` ; `source` ; option `--video` et choix de l'atelier, retenus pour la capsule) ; elle devient un objet `video` du pas (place, apparition, départ, durée, première et dernière images, options boucle, plein écran, masquer, rembobiner). Le clic qui la lance n'est plus perdu : c'est une action, accrochable comme les autres. Le lecteur la jouera à l'étape V2.
- Vidéo insérée, étape V2 : le lecteur pose la vidéo à sa place sur la diapositive et la cale sur l'horloge du pas (lecture, pause, déplacement, vitesse, voix traduite) ; première image avant le départ, dernière après la lecture (première avec « rembobiner ») ; en boucle jusqu'à la fin du pas, en plein écran pendant la lecture, rien en dehors de la lecture avec « masquer » ; un clic sur la vidéo met en pause ou reprend.
- Vidéo insérée, étape V3 : la relecture montre chaque vidéo (« Vidéos insérées ») : son départ (une ligne avec début ou fin et décalage, une apparition, le début du pas, ou un instant), sa durée, ses options à cocher, sa barre sur la piste et sa marque dans le texte (« ▶ vidéo v20 part à 0:26,1 · L3 −0,4 s ») ; l'aperçu joue la vidéo à sa place, calée sur la lecture. Les serveurs locaux servent les vidéos `.mp4`.
- Vidéo insérée, étape V4 : le PDF pose sur la diapositive la dernière image de chaque vidéo, dans sa zone (la première avec « revenir au début ») ; rien avec « masquer » : l'image posée à sa place sur la diapositive tient la zone. Le lot vidéo est complet (la boucle est faite depuis V2).
- Fin du pas : c'est une action. Par défaut, le pas finit avec sa voix, prolongée jusqu'à la fin de ses vidéos insérées non bouclées (plus 0,5 s) : une vidéo n'est plus coupée par une voix plus courte. Réglable dans la relecture (ligne « Fin du pas » et repère déplaçable sur la piste) : après une vidéo, après une ligne, ou à un instant, avec un décalage (clé `fin` du pas) ; balise `[fin]` des notes à la reprise. Le lecteur et la relecture continuent le pas en silence après la voix.
- PDF détaché de la construction : commande `pdf` et carte « 6. PDF » de l'atelier, à partir du lecteur construit (gardé dans `lecteur.json`), sans le reconstruire. Chaque réglage (langue ; diapositives seules, texte dit, texte des diapositives ou les deux ; notes) donne sa version au nom explicite dans `pdf/`, jamais remplacée par un autre réglage, notée dans `_pdf.yaml` (hors empreinte de la capsule) ; « Montrer » et une case « dans le paquet » par version (une par langue). « Construire » ne fait plus le PDF de lui-même : il refait les versions cochées, les joint aux paquets et les note au registre de l'édition. Le bouton « PDF » du lecteur suit la langue des sous-titres. `construire --pdf` reste accepté (il coche la version). « Diapositives seules » vérifié : ni texte dit ni texte des diapositives.
- Édition habillée : après le modèle de l'école (ou la traduction des diapositives), la construction vérifie la mise en page de chaque diapositive et note au journal, avec « à vérifier », un texte qui déborde de sa zone ou de la diapositive, deux textes qui se chevauchent, un texte qui passe en partie sur une autre forme (fond, contour, image, tableau ; un texte posé tout entier sur une forme est voulu) ou sur une forme du modèle (logo, pied de page). Pour une diapositive traduite, seulement ce que la traduction ajoute à la langue source.

### ExoForge 0.8 (correction)

- Bouton « Écouter » : lecture dans la langue de la page (un exercice traduit est lu en anglais, et non plus avec une voix française) ; voix « naturelles » du navigateur choisies d'abord quand il en a (Edge, Chrome).

### DiagForge 0.6

- Code dans son propre dossier, `scripts/diagforge/` (`bilan.py`, `bilan_sorties.py`, `graphiques.py`, `tirage.py`, `outils/promotion_fictive.py`) ; nouvelle commande `python scripts/diagforge/diagforge.py <exports…>`, équivalente à `quizforge.py bilan` (toujours disponible, mêmes options).
- Noms explicites : `lire_banque_xml` (export XML Moodle), `completer_banque_yaml` (banques QuizForge), `cle_texte`.

### Code commun aux outils (sans changement de comportement)

- Couleur principale par défaut écrite une seule fois (`scripts/commun/charte.py`) pour QuizForge et DiagForge.
- QuizForge : `cle_question`, `lire_banque_yaml` (noms distincts de ceux de DiagForge) ; schéma de Wöhler sans code mort.
- ExoForge : lecture des `\input` / `\include` des fichiers LaTeX écrite une seule fois (`generique._fichiers_inclus`).
- CapsuleForge : `SeanceEditeur`, `SeanceRelecture`, `SeanceTraduction` (trois classes `Seance` auparavant).

## Forge E-Learning 0.2.1 — novembre 2026

Corrections sans changement de format :

- ExoForge : `build.py --help` affiche l'aide.
- DiagForge : le sous-titre de l'histogramme des notes indique la tentative retenue (première, dernière ou meilleure) ; aide de `bilan -t` précisée.
- CapsuleForge : aide de la commande et de `voix --moteur` à jour ; message de `verifier` sans renvoi bibliographique interne ; journal de compression vidéo corrigé quand le son vient d'un autre fichier ; aide de `filmer` exacte (noms des fichiers, `--micro NOM`).

## Forge E-Learning 0.2 — novembre 2026

Forge E-Learning 0.2 réunit quatre outils libres pour passer d'un cours existant à des activités Moodle : QuizForge (questions à partir d'un classeur Excel, avec contrôle de leur écriture), ExoForge (exercices guidés à données tirées, en HTML5 et SCORM), DiagForge (analyse des résultats et de la qualité des questions) et CapsuleForge, nouveau dans cette version : un diaporama narré devient un chapitre de cours interactif, sous-titré, traduit, avec questions et exercices, déposé dans Moodle en paquet SCORM. Les réglages s'appuient sur une bibliographie de 250 références et 197 fiches de lecture.

### QuizForge 0.9

- `valider` contrôle l'écriture des questions : rétroaction absente, clé nettement plus longue que les leurres, position de la clé, « toutes / aucune des réponses », termes absolus, négation non mise en évidence, vrai/faux déséquilibrés, options numériques hors ordre, énoncé sans consigne.
- Barème des QCM à réponses multiples : `negative`, `equilibree` (cocher toutes les cases rapporte 0), `zero` interdit en réponses multiples notées ; score au hasard et seuil de réussite par onglet.
- Questions numériques : erreurs types avec leur rétroaction, rétroaction générale fausse, indices (mode interactif à plusieurs essais).
- Codes d'erreur sur les leurres et les erreurs numériques, enregistrés dans la banque YAML.
- Colonne `Séance` et plan de quiz de séance (questions tirées, rappels des séances précédentes) ; bloc `quiz` des profils.
- Exemple « matrice rainflow » : signal et matrice redessinés.

### ExoForge 0.8

- Moteur générique : un même moteur joue toutes les fiches (étapes d'information, de choix et de valeur numérique, encadré permanent, données tirées et valeurs calculées).
- Graphiques dans l'encadré et dans les étapes (courbes, couleurs, épaisseurs, séries de points révélées), formules avec les couleurs de rôle.
- Nouveaux exercices d'exemple ; graphiques dans les questions.
- La licence de MathJax (`MATHJAX_LICENSE`) est copiée avec `mathjax.js` dans chaque exercice et chaque paquet SCORM.

### DiagForge 0.5

- Nouveau nom de l'analyse des résultats (anciennement « bilan »).
- Lecture des banques QuizForge : erreur type par réponse, onglet « Par erreur ».
- Analyse du tirage des questions : mode observé, équité entre étudiants, rétention.
- Seuils de lecture des indicateurs (discrimination, fiabilité, leurres non fonctionnels) tirés de la bibliographie.

### CapsuleForge 0.8 (0.2 à 0.7.1 dans l'historique de développement)

- Éditeur visuel et lecteurs des capsules de simulation logicielle (format 1).
- Format de chapitre (format 2) : parties, sections, pas, parcours ; reprise d'un diaporama PowerPoint narré ; transcription ; relecture du texte dit ; annotations dessinées dans PowerPoint.
- Lecteur de chapitre : parcours, jauges, badges, questions QuizForge en fin de section, exercices ExoForge.
- Paquets SCORM 2004 (chapitre ou partie) : avancement repris, note pondérée, interactions.
- Traduction (écran de relecture), sous-titres, voix de synthèse ; interface du lecteur traduite.
- Fusion des sources : import de vidéos (dont exports ActivePresenter), didacticiel dans le lecteur de chapitre, enregistrement d'écran, de micro et de webcam.

### Bibliographie

- Neuf axes (tests et rétroaction, QCM, analyse d'items, exemples guidés, multimédia, vidéo interactive, restitution, spécificités STEM, accessibilité) : 250 références, 197 fiches de lecture, 602 règles adressées aux outils avec leur niveau de preuve.

### Dépôt et site

- Site de documentation (Jupyter Book) : accueil, page « Pourquoi de tels outils ? », état des outils, modes d'emploi, bibliographie, skills, prochaines étapes, référence API ; modes jour et nuit.
- Docstrings du code mises au propre pour la référence API.
- Dossier `skills/` : description des skills d'aide autour de Forge.

## Forge E-Learning 0.1 — 7 novembre 2026 (étiquette `v0.1`)

- Dépôt Forge_E-Learning : migration du code de QuizForge, ExoForge et de l'analyse des résultats ; chemins communs ; identité visuelle (logos, icônes et bandeaux jour / nuit).
- Exemples QuizForge et ExoForge ; données d'exemple entièrement fictives (bac à sable Moodle, promotions générées).
- Style générique par rôles de couleur ; profils `Delattre` et `Ecole1`.
- Premiers modes d'emploi ; contrôle du dépôt avant commit (`scripts/commun/verifier_depot.py`).
