---
name: lit-review-pedagogie
description: Revue de littérature en éducation et conception pédagogique (scénarios de cours, parcours, démarches, alignement, modèles de séquence, vidéo, quiz, rétroaction, IA générative) pour un enseignant du supérieur — guide de lecture, plan de téléchargement priorisé, .bib et .ris, page de synthèse en français, et au besoin une comparaison d'outils. À utiliser quand l'enseignant demande ce que dit la recherche sur une question de conception de cours, veut préparer une bibliographie, ou compléter un axe de la bibliographie Forge E-Learning.
---

# Revue de littérature en conception pédagogique

Destinataire : un enseignant du supérieur qui veut savoir, vite et sans se tromper, ce que la recherche dit d'une question de conception : comment représenter un scénario de cours, quelles libertés de parcours donner, quelle démarche suivre, comment aligner objectifs et évaluations, quelle séquence proposer, comment construire une vidéo ou un quiz, que confier à une IA générative.

Le livrable sert à **entrer dans un champ** : quoi lire d'abord, qui suivre, où sont les trous, et **ce que chaque résultat change pour ses cours et ses outils**. La lecture des textes complets et les fiches de lecture se font ensuite avec le skill compagnon `critique-pedagogie`.

Le skill fonctionne seul, dans un dossier vide. Dans un dépôt Forge E-Learning, il complète en plus la bibliographie du dépôt (voir « Dans un dépôt Forge »).

**Déclencheurs** : « fais une revue sur… », « que dit la recherche sur les scénarios à embranchements, la classe inversée, l'alignement… », « prépare-moi une bibliographie sur… », « complète l'axe K de la bibliographie Forge ». Pas pour une simple liste d'articles (une recherche directe suffit), ni pour lire un article en détail (`critique-pedagogie`).

Fichiers joints au skill :

- `references/fonctions_outils.md` : les sept fonctions de conception, des outils courants pour chacune, l'outil Forge correspondant, l'état de Forge et la grille de comparaison des outils ;
- `references/axes_conception.md` : les six axes de la bibliographie Forge sur la conception de cours (J à O), comme exemple de découpage et réserve de termes ; glossaire français-anglais ; repères ;
- `references/page_synthese.md` : plan et squelette de la page de synthèse d'un axe, règles des textes partagés ;
- `references/exemple_page_axe.md` : une page de synthèse publiée, comme modèle ;
- `references/fiches_methode.md` : méthode des fiches de lecture et échelle des niveaux de preuve A à D (la même que dans `critique-pedagogie`) ;
- `scripts/verifier_bib.py`, `scripts/bib_vers_ris.py`, `scripts/renommer_cles.py`, `scripts/fusionner_bib.py` : contrôle, conversion, renommage des clés et fusion des fichiers `.bib`, en Python 3 sans bibliothèque à installer.

## Phase 0 — Le contexte de l'enseignant

Une seule série de questions, en ne demandant que ce qui manque :

1. **La question** : sujet ou axe, et ce que l'enseignant veut en faire (concevoir un cours, choisir un outil, écrire un article, former des collègues).
2. **Son public** : niveau, discipline, modalité (présentiel, hybride, en ligne en autonomie). Il oriente les requêtes et le jugement de transférabilité.
3. **Ses outils, fonction par fonction** : pour chaque fonction de `references/fonctions_outils.md` (scénario du cours, parcours, capsule, quiz, exercices, restitution, aide à la conception), l'outil qu'il utilise, ou « aucun ». L'inventaire tient en un tableau Fonction · Outil · Remarque, repris dans le guide.
4. **Ce qu'il a déjà** : une bibliographie (`.bib`, export d'un gestionnaire de références) pour éviter les doublons, et le dossier où ranger les livrables.
5. **Ses moyens de recherche** : moteur de recherche académique connecté à l'assistant, gestionnaire de références, accès aux revues de son établissement.
6. **La profondeur** : rapide (5 recherches), standard (10), approfondie (20) ; et le budget pour les articles payants.

Sans réponse : public du supérieur scientifique en ligne, profondeur standard, budget de 10 articles, fichiers `.bib` et `.ris` dans un dossier `revue_<sujet>/` créé dans le dossier courant.

## Passe d'outils (facultative)

Quand l'enseignant n'a pas d'outil pour une fonction qu'il veut couvrir, ou demande lequel choisir, proposer une passe d'outils avant ou après la revue. Elle est distincte de la bibliographie et livrée dans une note datée `outils_<date>.md`.

1. Partir des fonctions sans outil de l'inventaire.
2. Pour chacune, trois à cinq outils candidats, dont Forge E-Learning si la fonction est couverte (`references/fonctions_outils.md`). Chercher les informations **pendant la session**, sur les sites et la documentation officiels (et, pour Forge, le README du dépôt public), jamais de mémoire. Une information introuvable s'écrit « non trouvé ».
3. Un tableau par fonction, **la même grille pour tous** : fonctions couvertes, prix et licence, système, maturité (versions, essais publiés, communauté), export vers Moodle ou la plateforme de l'enseignant, effort de prise en main. Les limites de Forge (version, outils pas encore essayés, installation, export manquant) s'écrivent comme celles des autres.
4. Une ligne « ce que la recherche en dit » quand un résultat de la revue porte sur ce type d'outil (par exemple le contrôle par l'apprenant dans une vidéo interactive).
5. Pas de recommandation imposée : ce que chaque choix implique pour le public et le temps de l'enseignant. Il choisit.

## Règles communes

- Tout ce que produit l'assistant est un **brouillon** : l'enseignant relit, choisit et décide.
- Ne citer que des articles **effectivement renvoyés par les recherches de la session**. Tout apport tiré de la mémoire du modèle est signalé « [hors recherche — connaissance du modèle] » et exclu des comptages, du plan et du `.bib`.
- Le guide repose sur les **résumés** : le dire en tête (« d'après les résumés renvoyés le <date> »). Les niveaux de preuve A à D ne s'attribuent qu'à la lecture du texte complet, jamais dans la revue.
- DOI : celui renvoyé par le moteur de recherche, sinon Crossref (titre très proche, même année, premier auteur présent), **jamais deviné**.
- Trois compteurs tenus à jour : recherches faites, articles distincts reçus, articles retenus. Une recherche maigre est signalée, jamais complétée en silence.
- **Réglages personnels** (accès institutionnel, compte d'un gestionnaire de références, clés d'API) : donnés par l'enseignant pendant la session, jamais écrits dans un livrable partagé ni dans un fichier du dossier de travail. Une clé passe par une variable d'environnement, le temps d'une commande.

## Outils de recherche

| Besoin | Sans compte | Si disponible |
| --- | --- | --- |
| Trouver les articles | OpenAlex, ERIC, Semantic Scholar ; HAL pour le français | un moteur académique connecté à l'assistant, par exemple Consensus (version gratuite à nombre de recherches limité, abonnement pour un usage régulier), plus précis sur la sélection |
| Vérifier les métadonnées | Crossref (DOI, auteurs, pages), OpenAlex (libre accès, citations) | — |
| Texte complet | lien DOI et version en libre accès (OpenAlex, HAL) | accès institutionnel de l'enseignant |
| Références | fichiers `.bib` et `.ris` à importer | gestionnaire de références (import direct, clé de citation dans le champ Extra de Zotero) |

Sans moteur dédié, la couverture d'OpenAlex et d'ERIC est plus bruitée : la sélection repose davantage sur l'enseignant, à qui l'on montre aussi les candidats écartés. Avec une version gratuite limitée, réserver le moteur aux recherches ciblées de la phase 3 et faire la reconnaissance avec OpenAlex.

## Spécificités de la littérature en conception pédagogique

1. **Beaucoup de prescriptif, peu d'expérimental.** ADDIE, Gagné, Merrill, les langages de *learning design* sont des cadres normatifs. Chaque article retenu reçoit un **type de preuve** :
   - `E-learn` : effet mesuré sur l'apprentissage (essai, quasi-expérimental, méta-analyse) ;
   - `E-use` : étude d'usage d'un outil ou d'une méthode de conception (temps, adoption, qualité perçue par les enseignants) ;
   - `Model` : cadre, modèle ou notation proposé sans test, ou avec une illustration ;
   - `Review` : revue systématique ou narrative, méta-analyse ;
   - `Case` : retour d'expérience d'un cours.

   Le guide distingue toujours la preuve d'usage (les enseignants savent s'en servir) de la preuve d'apprentissage (les étudiants apprennent mieux).
2. **Littérature grise et outils.** Sites institutionnels, spécifications (IMS Learning Design, SCORM, xAPI, H5P), documentation d'outils : jamais dans le `.bib` ni le plan de téléchargement. Ils vont dans une note de veille datée, avec une ligne « ce qu'on peut en tirer pour ses outils », et servent de réserve de vocabulaire pour les requêtes.
3. **Deux langues, un seul axe.** « Ingénierie pédagogique », « scénarisation », « approche-programme » ont une littérature francophone mal indexée (HAL, revues francophones). Chaque axe comporte **au moins une recherche en français**, et les références francophones retenues sont **intégrées à l'axe** comme les autres (même guide, même tableau, apport commençant par « en français : »), pas rangées à part.
4. **Public.** Viser le public de l'enseignant. Un résultat d'un autre niveau (primaire, secondaire, formation professionnelle) n'est gardé que s'il porte sur la méthode de conception elle-même ; le public est toujours noté.
5. **IA générative.** Années récentes seulement (2023 et après) ; noter le modèle et la date de chaque essai.

`references/axes_conception.md` donne un découpage complet en six axes, avec leurs termes de départ : s'en servir comme point de départ ou comme exemple pour découper un autre sujet.

## Déroulé

### Phase 1 — Reconnaissance

Une recherche large par axe (50 à 100 résultats si l'axe est neuf). Repérer les sous-champs, le vocabulaire réel, les oppositions (prescriptif ou empirique, outil ou méthode, enseignant concepteur ou apprenant). Lire les sources grises fournies par l'enseignant.

### Phase 2 — Cadre et sous-thèmes

| Composante | Question |
| --- | --- |
| **Public et contexte** | Quel niveau, quelle discipline, quelle modalité, qui conçoit ? |
| **Dispositif** | Quel objet : cours, séquence, capsule, scénario à embranchements, parcours, quiz ? |
| **Méthode** | Quelle démarche, notation, outil ou modèle de stratégie ? |
| **Preuve** | `E-learn`, `E-use`, `Model`, `Review`, `Case` ? |
| **Transfert** | Qu'est-ce qui devient une règle de conception pour une fonction, et donc pour un outil de l'enseignant ? |

Point d'étape avec l'enseignant (sauf s'il a demandé d'enchaîner) : trois ou quatre phrases, sous-thèmes retenus, profondeur, budget.

### Phase 3 — Recherches ciblées

Profondeur standard (10 recherches par axe) : une par sous-thème (environ 5), deux orientées « revue », une récente (quatre dernières années), une en français, une qui suit l'article le plus cité (citations ou références). Repérer au passage les articles qui reviennent, les équipes, les outils ou notations disponibles, les études avec de vrais enseignants concepteurs et celles proches du public de l'enseignant. Tenir un journal : date, outil, requête, filtres, nombre de résultats, nombre retenus.

### Phase 4 — Accès et priorités

Compléter les DOI (Crossref) et le libre accès (OpenAlex). La **priorité est un ordre de lecture** :

- **P1** : lire le texte complet d'abord ;
- **P2** : ensuite, au besoin ;
- **P3** : le résumé suffit pour l'instant (une fiche pourra venir plus tard).

Une P1 inaccessible (hors abonnement, thèse non diffusée, ouvrage papier) reste P1, et le guide dit pourquoi. Les articles payants de priorité 1 et 2 tiennent dans le budget. Pour chaque P1 et P2, une ligne « ce qu'il faut tirer du texte complet », tournée vers une fonction ou un outil.

### Phase 5 — Le guide

Un guide par axe, en anglais par défaut (la littérature l'est), en français si l'enseignant le demande ; un document (Markdown, Word ou l'outil de documents de l'assistant), écrit section par section :

1. vue d'ensemble (avec l'avertissement « d'après les résumés ») ;
2. plan de téléchargement (P1 et P2, avec accès) ;
3. par où commencer (trois à cinq lectures) ;
4. historique du domaine ;
5. guide par sous-axe ;
6. conséquences pour les outils de l'enseignant : résultat, type de preuve, fonction, outil de l'inventaire, règle candidate ; ce sont des pistes, pas encore des règles ;
7. outils et littérature grise ;
8. équipes à suivre ;
9. questions ouvertes ;
10. références ;
11. journal des recherches.

### Phase 6 — Fichiers

- **`.bib`** :
  - clé = nom du premier auteur en minuscules, sans accent ni espace mais **avec sa particule** (`vanmerrienboer2018`), puis l'année ; en cas de collision (dans le fichier ou avec la bibliographie existante de l'enseignant), la première clé reste sans lettre et les suivantes prennent `b`, `c`… (jamais `a`) ; une clé déjà prise garde son nom ;
  - `keywords = {axis:K2, priority:1, review:<sujet>, evidence:<type>}`, plus `src:<hal|web|manual>` pour une référence trouvée hors du moteur principal ;
  - le champ `note` porte les informations de travail (accès, source du DOI) : rien dedans ne doit être indispensable, il disparaît à la fusion ;
  - en-tête de commentaire (`%`) : sources et dates des recherches, origine des auteurs (Crossref ou moteur) ;
  - contrôle : `python3 scripts/verifier_bib.py revue.bib --contre <bibliographie existante>.bib`.
- **`.ris`** : `python3 scripts/bib_vers_ris.py revue.bib`, toujours régénéré depuis le `.bib`, jamais écrit à part ; les mots-clés deviennent des étiquettes du gestionnaire de références.
- **Plan de téléchargement** : un tableau (CSV UTF-8 avec BOM, séparateur `;`, lisible dans un tableur) `rang;priorité;clé;premier_auteur;année;titre;revue;sous_axe;preuve;accès;libre_accès;à_tirer;doi;url_doi;url_libre_accès;téléchargé`. Il reste personnel si l'enseignant y ajoute ses liens d'accès institutionnel.
- **Page de synthèse** en brouillon, au format de `references/page_synthese.md` : vue d'ensemble, historique, sous-axes, références avec « à lire » ; elle se complète au fil des fiches.
- **Note de veille** (littérature grise) et, s'il y a eu une passe d'outils, la note `outils_<date>.md`.

Tout reste dans le dossier de travail jusqu'à ce que l'enseignant ait relu.

Proposer ensuite : les fiches de lecture des P1 avec `critique-pedagogie`, une passe complémentaire (sous-thème maigre, littérature francophone), puis la page de synthèse.

## Après les fiches : la page de synthèse

Quand les fiches d'un axe sont écrites, compléter la page de synthèse (`references/page_synthese.md`, modèle dans `references/exemple_page_axe.md`) : « Ce que disent les fiches », tableau des règles par fonction ou par outil, ce qui reste ouvert, colonne Fiche à jour. Elle ne dit que ce que les fiches soutiennent ; le guide reste la carte du champ, la page de synthèse dit ce qui a été lu et ce qu'on en tire.

Pour fusionner la bibliographie de la revue dans celle de l'enseignant :

1. sauvegarder les fichiers ;
2. `python3 scripts/renommer_cles.py revue.bib --reference existant.bib --dans <dossier de la revue>` (à blanc), puis avec `--appliquer` ; reporter les renommages dans le gestionnaire de références ;
3. `python3 scripts/fusionner_bib.py existant.bib revue.bib -o fusion.bib` ; relire, puis remplacer l'ancienne bibliographie ;
4. `python3 scripts/verifier_bib.py fusion.bib`.

## Textes partagés

Guide, page de synthèse et `.bib` peuvent être partagés avec des collègues ou publiés : règles de `references/page_synthese.md` (« l'enseignant », aucun nom de personne ou d'établissement réel, aucun lien d'accès institutionnel, typographie française).

## Dans un dépôt Forge E-Learning

Le dépôt se reconnaît à `reference/forge.bib` et `reference/fiches_methode.md`. Le skill y suit en plus ces règles :

- **Cadrage** : lire `reference/README.md`, `reference/forge.bib` et les bibliographies en préparation pour éviter doublons et collisions de clés ; les outils sont ceux de Forge (TrameForge, CapsuleForge, QuizForge, ExoForge, DiagForge, skill de conception) ; le public par défaut est celui de la bibliographie (L3 à M2, mécanique et mathématiques, travail en ligne en autonomie).
- **Axes** : J à O pour la conception de cours (`references/axes_conception.md`), A à I pour les autres sujets (voir `reference/README.md`) ; un nouvel axe prend la lettre suivante.
- **Mots-clés** : `Forge_E-Learning` en tête de `keywords`.
- **Travail** : tout reste dans un dossier de travail non publié (`_brouillons/`) jusqu'à ce que l'enseignant ait relu les fiches de l'axe ; ses corrections passent par l'assistant, sans modification simultanée des mêmes fichiers.
- **Promotion d'un axe relu** :
  1. sauvegarder pages, fiches et `.bib` de l'axe ;
  2. relire les textes publics (noms d'outils Forge, « l'enseignant », pas de nom réel ni d'accès institutionnel), puis recherche de contrôle ;
  3. clés : `renommer_cles.py` contre `reference/forge.bib`, à blanc puis appliqué, et dans le gestionnaire de références ;
  4. `fusionner_bib.py reference/forge.bib <axe>.bib -o <sortie>.bib`, en-tête complété avec `--entete` (axe, dates des recherches) ; contrôle ; remplacement de `reference/forge.bib` ;
  5. fiches et page d'axe dans `reference/<axe>/` ; guide, PDF et plan de téléchargement dans `data/reference/` (non suivi) ; liens relatifs corrigés ;
  6. mettre à jour `reference/README.md` (axes, comptes) et `reference/fiches_methode.md` (outils), lancer `python3 scripts/commun/verifier_depot.py`, puis proposer à l'enseignant des commits séparés « Bibliographie : … ». Rien n'est commité sans lui.
