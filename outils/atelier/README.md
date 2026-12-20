# AtelierForge

<p><img src="../../_static/identite/bandeaux/atelierforge_bandeau_jour.png#gh-light-mode-only" alt="AtelierForge" class="only-light" width="100%"><img src="../../_static/identite/bandeaux/atelierforge_bandeau_nuit.png#gh-dark-mode-only" alt="AtelierForge" class="only-dark" width="100%"></p>

AtelierForge lance toute la suite Forge depuis une page du navigateur, par boutons et listes : rien à taper, ni commande ni chemin. Il ne refait aucun calcul : chaque bouton lance la commande de l'outil (QuizForge, ExoForge, CapsuleForge, DiagForge), et son journal s'affiche en bas de la page.

Statut : version 0.6, essayée sous Windows sur les cours de l'auteur. Les commandes restent utilisables seules (voir le mode d'emploi de chaque outil).

## Lancer et fermer

Double-clic sur `Forge.bat`, à la racine du dépôt : une fenêtre de commande s'ouvre (la laisser ouverte) et la page s'affiche dans le navigateur. Pour fermer : bouton « Quitter », ou fermer l'onglet (l'atelier s'arrête quelques secondes après, sauf si une tâche tourne encore : il attend sa fin).

Sans le fichier `.bat` : `python scripts/forge/forge.py` (options `--port`, `--sans-navigateur`).

![L'accueil de l'atelier : les quatre outils et l'état de l'ordinateur](../../_static/captures/atelier/accueil.png)

L'**accueil** montre l'état de l'ordinateur : Python, les modules utiles (et ce que chacun permet), PowerPoint, les voix de synthèse téléchargées. Un élément facultatif absent n'empêche que ce qu'il sert à faire.

Les écrans suivent l'ordre des outils, du plus simple au plus complet, après l'écran Cours : Questions, Exercices, Capsules (qui utilise les deux premiers), Bilans (qui analyse les trois autres), puis Réglages. Le **panneau des tâches**, en bas, est commun à tous les écrans : chaque tâche lancée y garde son journal, son état, sa durée, un bouton « Arrêter » tant qu'elle tourne et, à la fin, les boutons utiles (essayer l'exercice, ouvrir le lecteur, la fiche du professeur, montrer le paquet SCORM…). Toutes les tâches sont aussi notées dans `data/_atelier/journal.jsonl`.

« Montrer » ouvre l'explorateur sur un fichier ; « Ouvrir » ouvre un fichier avec son programme (Excel, navigateur). La fenêtre est mise au premier plan ; le bouton reste grisé quelques secondes, pour ne pas en ouvrir plusieurs. Les fichiers se choisissent par « Parcourir… », qui ouvre le dialogue de fichiers de Windows (il peut s'ouvrir derrière le navigateur).

## Cours

Un **cours** regroupe ce qui sert pour lui dans les quatre outils (classeurs, fiches d'exercices, capsules, diaporamas, dossiers d'exports) **sans rien déplacer** : il désigne des dossiers et des fichiers. Il a des **déclinaisons** (le cours dans une école : campus, parcours, niveau, codes de l'enseignement et du bloc d'enseignements, langue) et chaque déclinaison des **éditions** (une année : promo, groupes et campus de chacun). Tout tient dans un fichier, `data/cours/<nom>/cours.yaml`, que l'écran Cours remplit par formulaire.

![L'écran Cours : fiche du cours de démonstration, documents et sources](../../_static/captures/atelier/cours.png)

Le sélecteur **Cours**, en haut de la page, choisit un cours (et une édition) : les écrans Questions, Exercices, Capsules et Bilans n'affichent alors que ce qui lui appartient, et ce qu'on y crée (nouvelle capsule, nouveau classeur) lui est ajouté. « Tous les cours » montre tout ; « Sans cours » montre ce qu'aucun cours ne désigne.

L'écran **Cours** montre la fiche du cours choisi (titre, domaine, langues, étiquettes Moodle, description, objectifs, compétences, catalogue d'erreurs types, cours dont il est dérivé, cours qu'il inclut comme séances), ses documents (syllabus, plan, fiche de compétences : ouverts d'un clic), ses sources, ses déclinaisons et leurs éditions.

- **Nouveau cours…** : un titre et un nom court (`mef`, `stat` : il sert de nom de dossier, d'où sa brièveté, à cause de la longueur des chemins sous Windows). « Chercher dans data/ » propose les dossiers et fichiers qui portent ce nom ; on coche ce qui convient. Pour partir de rien, l'arborescence standard crée `documents/` (un syllabus et une fiche de compétences à remplir), `diaporamas/`, `questions/`, `exercices/` et `capsules/` sous `data/cours/<nom>/`.
- **Nouvelle déclinaison…** : l'école (profil d'établissement, ou une autre), ses campus, le parcours, la formation, le niveau, la modalité (FISE, FISA, FISEA, FC pour un diplôme d'ingénieur) et le numéro RNCP, puis les codes de l'enseignement et du bloc, sous les noms de l'école (« Module » et « UE », par exemple) ; quand le profil donne le gabarit des codes, on saisit les abrégés (`MEC`, `TR`) et l'atelier écrit les codes (`MEC-L3`, `MEC-L3-TR`). Les **variantes** des capsules (`ecole1, aero` pour la déclinaison, `2026` en plus pour l'édition) disent pour quel public elles sont construites : ce qui ne vaut que pour lui (un renvoi au reste du cursus, une phrase « chez notre partenaire industriel ») n'apparaît que là. Tout ce que l'atelier propose vient du profil de l'école (voir [Formations, codes et promotions](../../profils/README.md#formations-codes-et-promotions)). Puis les langues d'enseignement (une déclinaison peut être bilingue : ses groupes français et anglais restent ensemble). « Modifier la déclinaison… » change tout sauf le nom court ; une déclinaison sans édition se supprime.
- **Nouvelle édition…** : l'année, la promo (proposée d'après le gabarit du profil : P2029 pour un L3 de 2026-2027 suivi d'un master) et les groupes avec leur campus et, pour une déclinaison bilingue, leur langue (`Aero1:Nord:fr, Aero3:Sud:en`) ; « Modifier » change la promo et les groupes ; une nouvelle édition reprend la précédente (séances décalées d'un an) et reçoit ses propres dossiers `exports/` et `bilans/`. Chaque déclinaison a son édition « en cours » (la dernière créée, ou celle choisie par « En cours ») : deux parcours donnés la même année ont chacun la leur.
- **À ranger…** liste les classeurs, fiches, capsules et dossiers d'exports qu'aucun cours ne désigne ; « Ranger » les ajoute au cours choisi.

**Ce que l'édition choisie apporte aux autres écrans** : le profil de l'école proposé d'office (Questions, Exercices, Bilans) ; dans « Convertir… », les étiquettes du cours et les codes de l'enseignement et du bloc ajoutés aux tags, la catégorie Moodle et l'effectif de l'édition, et la prochaine séance proposée pour le plan du quiz (avec sa date et son titre dans le plan) ; dans Bilans, le dossier des exports de l'édition (un dossier par test : le bilan s'écrit à côté) ; sur l'accueil, le cours choisi et sa prochaine séance. Les séances (« n ; date ; titre », une par ligne) et l'effectif se donnent dans « Modifier » de l'édition.

**Versions et registre.** Avec un cours choisi, chaque « Convertir… » produit une version rangée dans l'édition (`quiz/<classeur>/S03_v2/`, fichiers au nom explicite), chaque « Construire » d'un exercice range son paquet SCORM (`exercices/<id>/v2/`), et chaque « Construire » d'une capsule la range habillée pour l'édition (`capsules/<capsule>/v1/`) ; rien n'est écrasé, et refaire sans rien changer ne crée pas de version. Les écrans Questions et Exercices montrent la dernière version et son état (« Paquet SCORM » montre alors celui de la dernière version) ; « Registre » (dans Questions, ou pour chaque édition dans l'écran Cours) liste les versions : état (convertie, importée dans Moodle, passée, bilan fait, abandonnée), nom du test Moodle, remarques, fiche du bilan, dossier. Une version faite au niveau du cours (extrait commun) se rattache aux éditions qui l'utilisent. Le bilan DiagForge reconnaît la version du test d'après ses questions et s'inscrit au registre. Les commandes reçoivent `--cours cours:déclinaison/édition` ; ce qu'on choisit dans un formulaire l'emporte.

![Le registre d'une édition : la version d'un quiz, son état et le test Moodle](../../_static/captures/atelier/registre.png)

**Cours de démonstration.** `donnees/cours/traction/` est un cours fictif complet, sans aucune donnée réelle : une déclinaison bilingue pour l'école fictive Ecole1 (campus Nord et Sud), une édition 2026 avec trois groupes et trois séances, des sources publiées (classeur modèle, exercice `premier_exercice`, exports `donnees/diagforge/promotion_groupes`) et un registre avec une version de quiz. Choisissez-le en haut de la page pour essayer l'écran Cours et le registre.

En ligne de commande : `python scripts/forge/cours.py liste`, `montrer <nom>`, `verifier [<nom>]`, `proposer <nom>`. Formats : [cours.yaml](FORMAT_cours.md), [registre.yaml et version.yaml](FORMAT_registre.md), [glossaire.yaml](FORMAT_glossaire.md).

### Trame du cours

Le bouton **Trame du cours** ouvre, dans un onglet à part, la trame du cours en lecture (fonds, cadres, versions) si elle a été importée : voir `outils/trameforge/README.md`.

### Traduire le cours

Certains textes n'appartiennent ni à une capsule, ni à une question, ni à un exercice : le titre du cours, sa description, ses objectifs, et les textes de ses éditions (mentions, pied de page). Et une traduction change les mots, jamais les adresses : un lien vers Wikipédia en français reste en français. Pour chaque langue du cours (fiche du cours, champ « Langues »), le bouton « Traduire le cours (EN) » ouvre un relecteur : les textes du cours, puis chaque lien trouvé dans ses capsules, questions et exercices, avec les textes qui le portent. Pour une page Wikipédia, l'outil propose la page équivalente donnée par Wikipédia (lien entre langues de l'article ; une section n'est pas reprise : vérifiez). Une adresse laissée vide reste la même.

La traduction s'écrit dans `data/cours/<cours>/traductions/<langue>.yaml` et vaut pour tous les outils, à leur prochaine construction : couverture du PDF, accueil et crédits du lecteur, champ `{cours}` des diapositives traduites, liens des capsules (volet « Texte », zones cliquables sur l'image, PDF), des questions (versions traduites et bilingues de QuizForge) et des exercices (version traduite d'ExoForge). Les noms propres (école, enseignant, code) restent tels quels. En ligne de commande : `python scripts/forge/traduire_cours.py <cours> --langue en`.

### Glossaire du cours

Le **glossaire** du cours (`data/cours/<cours>/glossaire.yaml`) donne la traduction retenue de chaque notion : « contrainte » → *stress*, jamais *constraint*. Les relecteurs de traduction des capsules, des exercices et des questions le lisent : sous chaque traduction, la ligne « Glossaire » montre les termes trouvés et signale un **écart** quand la traduction ne le suit pas. On y répond dans le relecteur : « Normal ici » (accepté pour ce texte, ne compte pas) ou « À revoir pour le glossaire ».

La carte **Glossaire** de l'écran Cours réunit les écarts « à revoir », avec le texte d'origine et sa traduction. Pour chacun, on prépare un choix (rien à changer, créer une entrée pour une expression qui a sa propre traduction, ajouter une traduction admise, une note ou une forme interdite), on coche « Retenir ce choix », puis « Appliquer les choix retenus » met à jour le glossaire et classe ces écarts ; les autres restent à l'écran tels qu'on les a préparés. Le glossaire est modifié sur place (mise en page gardée), après une copie dans `_sauvegardes/`. Format, règles de recherche et révision : [glossaire.yaml](FORMAT_glossaire.md).

![Carte « Glossaire » de l'écran Cours : deux écarts à revoir, avec leur texte d'origine et sa traduction ; une entrée à créer et un « rien à changer », retenus, en attente d'« Appliquer les choix retenus »](../../_static/captures/atelier/glossaire.png)

## Questions (QuizForge)

![L'écran Questions : classeurs, validation et conversion pour Moodle](../../_static/captures/atelier/questions.png)

Les classeurs de `data/quizforge`, ceux ajoutés par « Autre classeur… » et les classeurs d'exemple. Pour chacun : Ouvrir dans Excel, Valider (points d'écriture à vérifier, score au hasard ; rien n'est écrit), Convertir… (catégorie Moodle, nom, tags, Moodle XML ou GIFT, réparation des textes, plan du quiz d'une séance avec l'effectif de la promotion), Sorties. « Nouveau classeur… » crée un classeur à partir du modèle (avec exemples ou vide) et l'ouvre dans Excel ; « Réunir un classeur et sa traduction… » écrit un classeur bilingue.

## Exercices (ExoForge)

![L'écran Exercices : fiches, construction, essai](../../_static/captures/atelier/exercices.png)

Les fiches des exemples et de `data/exoforge`. Construire (avec le profil de la fiche ou un autre) produit l'exercice et son paquet SCORM 1.2 ; Essayer l'ouvre avec des valeurs fixes, Valeurs tirées avec de nouvelles valeurs à chaque ouverture ; « fiche modifiée depuis » signale une construction en retard.

## Capsules (CapsuleForge)

![L'écran Capsules : état de la capsule section par section et les cinq étapes de la préparation](../../_static/captures/atelier/capsules.png)

On choisit la capsule ; son résumé (parties, sections, durée, langues, remarques de vérification) et cinq étapes s'affichent :

1. **Sources** : reprendre chaque diaporama de la capsule (avec PowerPoint pour les images, ou sans), en entier ou seulement quelques diapositives (champ « Diapositives » : `4`, `6-12`, `3,5,9` ou `3;5;9`, numéros actuels du diaporama ; le texte relu, les objets ajoutés et les instants réglés sont gardés) ; « Changer de fichier… » fait passer la capsule à une autre version du même diaporama (copie enregistrée sous un autre nom puis modifiée : chaque diapositive y est retrouvée par son identifiant) — l'atelier le retrouve dans `data/capsuleforge` ou dans le dossier `e_learning` voisin du dépôt, sinon on le désigne une fois ; importer une vidéo ; filmer l'écran.
2. **Texte dit** : transcrire, puis relire phrase par phrase avec le son et l'image (l'écran de relecture s'ouvre dans un onglet).
3. **Traduction** : langue et moteur (Argos hors ligne, DeepL). **Traduire** remplit, en arrière-plan, les textes encore vides (nouveaux ou modifiés) des sections cochées, ou de tout le chapitre ; il annonce d'abord combien de textes et de caractères il traduira, et ceux qui restent vides hors de cette portée. Il travaille par lots : arrêté, il reprend où il s'était arrêté. **Relire la traduction** ouvre le relecteur à tout moment, limité aux sections cochées ; **Importer dans la capsule** recopie les traductions dans le chapitre.
4. **Voix de synthèse** : la carte part de la **voix de la capsule** dans la langue choisie (notée dans le chapitre) et montre les voix mêlées s'il y en a plusieurs. **Faire la voix** annonce d'abord combien de pas seront refaits et pourquoi (pas encore de voix, voix changée, texte changé), avec un avertissement si la voix de la capsule change ou si des sections cochées prendront une autre voix que le reste ; « rien à refaire » ne lance rien. Seule une génération sur tout le chapitre change la voix de la capsule. « Arrêter » ne laisse rien de faux : la génération reprend où elle s'était arrêtée. **Voix précédente** remet chaque pas sur la voix qu'il avait avant le dernier passage (si son texte n'a pas changé) ; recommencer rétablit la voix actuelle.
5. **Construire** : vérifier, construire le lecteur avec ou sans paquets SCORM (une capsule, une par partie, ou les deux ; SCORM 1.2 conseillé pour Moodle). La case « recopier le texte des diapositives » (cochée par défaut, retenue pour la capsule) règle le volet « Texte » du lecteur ; décochée, il ne montre que le texte dit. Avec un cours choisi en haut de la page, la capsule est habillée pour l'édition (charte et logo de l'école, écran d'accueil, pied de page, crédits, filigrane si l'édition le demande) et rangée comme version ; « Registre » en donne les versions (voir « Habiller la capsule pour une édition » dans le [mode d'emploi de CapsuleForge](../capsuleforge/README.md)). Les PDF cochés dans la carte 6 sont refaits et joints aux paquets.
6. **PDF** : à partir du lecteur construit, sans le reconstruire, un document à imprimer (diapositives seules, avec le texte dit, le texte des diapositives ou les deux ; place pour les notes en marge ou dessous ; langue au choix). Chaque réglage donne sa version, au nom explicite, que « Montrer » ouvre ; la case « dans le paquet » la joint aux paquets SCORM à la prochaine construction (une par langue), et le bouton « PDF » du lecteur ouvre celle de la langue des sous-titres. « Refaire » n'apparaît que si le contenu du lecteur a changé depuis le PDF (une reconstruction à l'identique ne le périme pas).

Le tableau des sections, sous les étapes, donne l'état de chacune : diapositives reprises, images, texte dit, relu, texte et voix par langue, questions. Cocher des sections limite la transcription, la traduction, sa relecture et la voix à celles-ci.

« Ouvrir le lecteur » ouvre le lecteur construit le plus récemment, capsule seule ou édition d'un cours (la date et l'édition sont affichées à côté) ; le menu « autres lecteurs… » ouvre les autres.

### Organiser la capsule

![Organiser la capsule : à gauche les diaporamas et leurs diapositives, à droite le plan ; une diapositive d'un second diaporama, placée dans B-S1, est « à reprendre »](../../_static/captures/atelier/organiser.png)

Le bouton **Organiser la capsule** (écran Capsules) ouvre, dans un onglet, les sources et le plan de la capsule. L'ordre de la capsule est celui du plan ; les diaporamas servent de réservoir, et une section peut prendre des diapositives dans plusieurs d'entre eux.

- **À gauche, les sources** : chaque diaporama et ses diapositives (vignette si elle est déjà reprise, sinon titre et début des notes), marquées « dans B-S2 », « hors du plan » ou « nouvelle ». **Ajouter un diaporama…** en fait une nouvelle source ; **Retirer cette source** l'enlève quand il ne fournit plus aucune diapositive au plan (le fichier n'est pas touché). La ligne **À reprendre** donne, prêts à copier, les numéros des diapositives placées dans le plan mais pas encore reprises, à coller dans le champ « Diapositives » de la carte Sources.
- **En haut du plan, le schéma** (repliable) : le fil des parties numérotées 1, 2, 3 et de leurs sections (2.1, 2.2…), et sous chaque section ce qu'elle appelle, un carré pour un exercice (pratique), un losange pour un approfondissement, avec leur repère (2a, 2b… dans l'ordre de passage, la lettre de travail de la partie entre crochets). On choisit la lecture (Vue d'ensemble, détaillée, immersive) : le schéma estompe ce qu'elle ne montre pas, numérote l'ordre de passage et donne sa durée, ou « durée à venir » et le nombre d'éléments sans durée. Il signale un exercice ou un approfondissement appelé nulle part ou par plusieurs sections, une partie sans section. Cliquer une section y mène dans le plan. Le schéma suit chaque modification, avant même « Enregistrer » ; les repères ne sont jamais écrits. Couleurs : rôles `etage_*` du profil ([style/](../../style/README.md)). En ligne de commande : `python scripts/commun/plan_chapitre.py <dossier de la capsule>`.
- **À droite, le plan** : parties et sections, titre modifiable, durée pour information. On fait glisser une diapositive, on la choisit à gauche puis « insérer avant » ou « Insérer ici », on la déplace avec ◀ ▶ ou « vers la section… », on la retire du plan. **✂ nouvelle section ici** commence une section à la diapositive où le propos change (la coupe se décide sur le contenu, la durée n'est qu'une information) ; **Réunir avec la suivante** et **Nouvelle section** complètent. Une nouvelle section reçoit l'identifiant libre suivant (`s09`) et un tirage de questions de fin de section sur l'étiquette `cap-mxx-s09`.
- **Parties et approfondissements** : « vers la partie… » envoie une section à la fin d'une autre partie ; « → approfondissement » fait d'une section un approfondissement (une partie annexe, que l'étudiant ouvre quand il veut, ou que le parcours intègre) : on donne son titre et la section qui l'appelle (la précédente par défaut). Sous chaque section, « appeler ici un approfondissement ou un exercice… » (un exercice déjà appelé ailleurs peut être déplacé ici), « déplacer vers… » et « ne plus appeler » règlent d'où chacun est appelé. Quand une diapositive marquée « À vous » change de section et que sa section d'origine appelle un exercice, la page propose de déplacer l'appel avec elle ; l'en-tête de l'approfondissement dit par quelles sections il l'est. Un approfondissement vide se supprime (ses appels avec lui).
- **Questions et exercices** de fin de section : chaque tirage montre combien de questions il trouve dans la banque (en orange s'il y en a moins que de tirées) et lesquelles ; tirages et exercices se déplacent un par un vers une autre section. Quand une section appelle plusieurs exercices ou approfondissements, ▲ ▼ changent l'ordre dans lequel elle les appelle (l'ordre de passage du schéma suit).
- **État de chaque diapositive du plan** : « à reprendre » (pas encore de pas), « sans texte » (reprise, sans commentaire dans PowerPoint), « à relire » (pas encore cochée « Relu » dans la relecture).
- **Enregistrer** n'écrit que `chapitre.yaml` (l'ancien est copié dans `sauvegardes/`) ; les pas gardent images, voix, réglages et traductions. L'onglet peut rester ouvert pendant une reprise : au retour, le plan est relu s'il n'y a pas de modification en cours ; sinon, l'enregistrement est refusé tant qu'on n'a pas rechargé (« Annuler les modifications »). **Fermer** ferme l'onglet.

**Nouvelle capsule…** part d'un diaporama (plan proposé : une partie par section PowerPoint, des sections de quelques minutes d'après le minutage, titrées par leur première diapositive ; la reprise du diaporama peut s'enchaîner), d'une manipulation enregistrée dans un logiciel (chaque clic et chaque saisie deviennent un pas, avec une image ; pas de son : la voix se met ensuite sur les pas, ou on filme l'écran), d'un projet ActivePresenter, ou de rien (pour une vidéo ou un film d'écran ensuite). Une capsule écrite pour l'ancien lecteur se met à jour d'un bouton ; elle garde l'accès à l'ancien éditeur.

![Filmer l'écran : le panneau d'enregistrement](../../_static/captures/atelier/filmer.png)

**Filmer l'écran…** demande l'écran, le micro, la caméra (médaillon) et la section, puis filme après un compte à rebours de 3 s. Le panneau d'enregistrement donne Pause ou Reprendre et Fin ; dans n'importe quelle fenêtre, Ctrl+Maj+P et Ctrl+Maj+F font de même. À la fin, la vidéo est importée dans la section, découpée en pas aux silences. Le bouton **Tester** à côté du micro l'écoute 4 s et dit si la voix est assez forte (sinon : rapprocher le micro ou monter son volume dans Windows ; une voix faible est de toute façon relevée à l'import). Pendant un enregistrement (film ou manipulation), un panneau donne les boutons Pause ou Reprendre, Fin et, pour une manipulation, Nouvelle étape (les clics faits pour revenir à l'atelier ne deviennent pas des pas) ; « Arrêter » termine aussi l'enregistrement en le gardant, un second « Arrêter » abandonne tout. Si une caméra a été filmée, la carte « 5. Construire » propose la place (ou « pas de caméo »), la taille et la forme du médaillon (caméo) ; l'élève peut le masquer dans le lecteur.

## Bilans (DiagForge)

![L'écran Bilans : dossiers d'exports Moodle et bilan](../../_static/captures/atelier/bilans.png)

Les dossiers d'exports Moodle de `data/diagforge` et les exemples. « Faire le bilan… » reprend l'export XML des questions et la liste des étudiants trouvés dans le dossier (ou choisis), et accepte d'autres exports du même test ; la tentative retenue, le profil et « sans images » se règlent dans la barre de l'écran. À la fin, la fiche du professeur s'ouvre ; le classeur d'analyse est à côté.

## Réglages et apparence

L'écran Réglages garde dans `data/_atelier/reglages.json` : l'apparence (jour, nuit ou comme Windows ; aussi par le bouton ☾ / ☀ en haut de la page), le profil d'établissement proposé d'office, les classeurs ajoutés et les chemins des diaporamas retrouvés. Chaque classeur et chaque diaporama a son bouton « Oublier », et un chemin qui n'existe plus sur cet ordinateur est marqué « introuvable ».

Les écrans ouverts dans un autre onglet (relecteurs de traduction des capsules, des exercices, des questions et du cours) prennent l'apparence de l'atelier au moment où il les ouvre ; chacun a aussi son bouton ◐ pour changer d'apparence, choix gardé pour la fois suivante.

![L'apparence nuit](../../_static/captures/atelier/capsules_nuit.png)

## Sécurité

Le serveur n'écoute que sur cet ordinateur (127.0.0.1, port 8770 ou le suivant libre), refuse les requêtes venues d'un autre site et demande un jeton tiré au lancement. Il ne lance que des actions connues, avec des options vérifiées : jamais une ligne de commande libre. Code : [`scripts/forge/`](https://github.com/Benoit2lattre/Forge_E-Learning/tree/main/scripts/forge).
