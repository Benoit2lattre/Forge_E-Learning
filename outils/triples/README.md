# Les triplés : trois personnages pour donner trois voix à un cours

Mathis, Mériem et Phil sont trois personnages récurrents, créés pour le cours de mécanique des milieux continus (MMC). Chacun porte une façon de comprendre la matière :

- **Mathis**, côté math : il choisit une base et calcule ;
- **Mériem**, côté mécanique : elle écrit l'objet sans base, avec une règle de calcul unique ;
- **Phil**, côté physique : Phil donne le sens, choisit le repère et veille à la cohérence des unités.

Ce dossier décrit le dispositif pour d'autres enseignants : l'idée pédagogique, les règles de dessin retenues, la façon de s'en servir dans un cours, et le générateur qui fabrique les avatars dans les couleurs de chaque établissement.


Code : [`scripts/triples/`](../../scripts/triples/). Exemple complet : [`exemple_mmc/`](exemple_mmc/) (livret, page Moodle). Démonstration interactive : [`demo.html`](demo.html), à ouvrir dans un navigateur.

## L'idée pédagogique

Une notion de mécanique se lit de plusieurs façons : un tableau de nombres dans une base, un objet écrit sans base avec ses règles, un phénomène qu'on mesure. Les trois lectures sont justes, et c'est le passage de l'une à l'autre qui fait comprendre. Les étudiants, eux, arrivent avec un point de départ : plutôt calculateurs, plutôt praticiens, plutôt curieux du réel.

Les triplés donnent un visage à ces points de départ :

- **un regard par personnage.** Chaque triplé ne dit que ce que son regard lui permet de dire, avec ses forces et ses limites (Mathis « s'arrête » à l'ordre 2, là où les tableaux s'arrêtent ; Mériem a besoin de Mathis pour sortir un nombre ; Phil, des deux autres pour calculer) ;
- **aucun n'a raison seul.** Le cours les fait se compléter, et propose une démarche commune : regarder l'objet comme Phil, l'écrire comme Mériem, calculer comme Mathis ;
- **un personnage auquel s'identifier.** « Vous ressemblez sûrement à l'un d'eux. Trouvez celui qui vous parle et servez-vous des autres quand ils vous aident. » Le but n'est pas de maîtriser les trois regards : faire cours pour tous, c'est parler à tous.

Les **attitudes** (douze visages : bienvenue, j'explique, je réfléchis, ça coince, attention piège, eurêka…) ne décrivent pas le personnage : elles signalent ce qui se passe dans le cours à cet endroit (une question à chercher, un piège, un lien à retenir). Elles vont donc aux trois triplés, et l'étudiant apprend à les lire comme un code : voir [Le langage des visages](exemple_mmc/livret_triples.pdf).

C'est un choix de conception, éprouvé dans un premier module : il n'est pas encore évalué auprès des étudiants.

## Les règles de dessin

Le dessin cherche à ce que chaque étudiant puisse se reconnaître dans un personnage, sans stéréotype de genre ni d'origine :

- **un même visage pour les trois** : une tête ronde, sans cheveux, faite de pièces interchangeables (sourcils, yeux, bouche) ;
- **l'identité hors du visage** : un couvre-chef, un buste et un objet tenu par personnage (Mathis : casquette à l'envers, t-shirt marqué π, compas ; Mériem : casque antibruit, chemise à engrenage, clé plate ; Phil : lunettes de protection relevées, blouse, erlenmeyer). Un attribut ne doit pas pouvoir se lire comme une chevelure ;
- **le genre porté par le prénom seul** ; Phil (Philippe ou Philomène ?) a un genre qui n'est jamais dit, et les textes n'emploient aucun pronom pour Phil ;
- **trois teintes d'une même couleur par avatar**, plus le blanc : changer d'établissement revient à changer trois valeurs ; chaque triplé garde sa couleur sur tous les supports ;
- **lisible en trait seul** (noir et blanc), pour l'impression.

## Dans un cours : l'exemple de la MMC

| Support | Usage des triplés | Fichier |
|---|---|---|
| Capsule interactive (CapsuleForge) | bustes sur la diapositive de présentation, une tête devant chaque réplique, attitude choisie selon ce que dit la réplique | avatars générés dans les données du cours ; le lecteur lit les SVG |
| Version écrite | un livret : pourquoi trois voix, leur histoire, une fiche par triplé avec ses vraies répliques, trois regards sur un même exemple, le langage des visages | [`exemple_mmc/livret_triples.pdf`](exemple_mmc/livret_triples.pdf) |
| Moodle | une page courte : les trois cartes, la démarche, les visages | [`exemple_mmc/moodle/`](exemple_mmc/moodle/) |
| Moodle, activité | « Qui dit quoi ? » : des répliques du cours à attribuer au bon triplé (H5P) | généré par `paquet_h5p.py` |
| Moodle, quiz à mi-parcours | « Plutôt Mathis, Mériem ou Phil ? » : 7 situations, sans note ; l'étudiant voit son profil, puis le mot du prof (SCORM) | [`exemple_mmc/quiz/`](exemple_mmc/quiz/) |
| Pour la promotion | l'analyse du quiz : la diversité de la promotion dans un triangle, situation par situation, le mot du prof | généré par `analyse_quiz.py` |

Quelques règles tirées de ce premier module :

- une réplique est courte, entre guillemets, et dit une seule chose ;
- pas d'avatar dans les entêtes de colonnes (« Mathis · côté math ») : la colonne suffit ;
- dans un petit exemple, ne pas employer le même nombre pour deux notions (trois triplés, deux bases), et éviter les cas particuliers trompeurs ;
- les répliques d'un module se répondent : la question posée au début par un triplé trouve sa réponse plus loin.

## Le générateur

`scripts/triples/triples.py` : Python 3.9 ou plus récent, bibliothèque standard seulement (le PNG et le PDF demandent en plus le paquet `cairosvg`).

```
python scripts/triples/triples.py liste
python scripts/triples/triples.py avatar mathis eureka
python scripts/triples/triples.py avatar meriem --code S2-Y3-B4 --jeu tmc --teinte violet -o meriem_bravo.svg
python scripts/triples/triples.py avatar phil pause --tete --taille 120
python scripts/triples/triples.py lot --profil profils/Autre/BD_Green_ColorScheme.tex -o avatars
python scripts/triples/triples.py lot --tete --pdf --profil profils/Autre/BD_Green_ColorScheme.tex -o avatars_tetes
python scripts/triples/triples.py demo
```

- `avatar` écrit un SVG (par défaut `<triplé>_<attitude>.svg`) ; `neutre` donne un visage sans attributs ;
- `lot` écrit les 36 avatars (3 triplés × 12 attitudes) dans un dossier ;
- `demo` régénère [`demo.html`](demo.html) : à relancer après toute modification des pièces ou des données ;
- `--tete` : tête seule ; `--png`, `--pdf` : écrivent aussi un PNG ou un PDF (pour LaTeX).

Depuis Python :

```python
from triples import composer_svg
svg = composer_svg("phil", attitude="sceptique", jeu="tmc", teinte="bleu", buste=False, taille=160)
```

Les outils de Forge (CapsuleForge, ExoForge) n'importent pas le générateur : ils lisent les SVG produits pour le cours.

### Les pièces

Un avatar empile, du fond vers l'avant : le buste (`pieces/<triplé>/buste.svg`), la tête (`tete.svg`), les sourcils (`sourcils/S0` à `S5`), les yeux (`yeux/Y1` à `Y6`), la bouche (`bouche/B1` à `B7`), le couvre-chef (`<triplé>/coiffe.svg`) et l'objet tenu (`<triplé>/accessoire.svg`).

| Sourcils | Yeux | Bouche |
|---|---|---|
| S0 aucun | Y1 ouverts | B1 sourire |
| S1 neutres | Y2 de côté | B2 neutre |
| S2 levés | Y3 brillants | B3 « o » |
| S3 froncés | Y4 écarquillés | B4 rire |
| S4 inquiets | Y5 rieurs | B5 parle |
| S5 sceptique | Y6 fermés | B6 moue |
| | | B7 triste |

Une expression s'écrit `S1-Y1-B1` ; les douze attitudes sont dans `donnees/attitudes.json` (nom, code, usage). Pour en ajouter une : une ligne dans ce fichier, puis `triples.py demo`.

Toutes les pièces sont dessinées sur un carré de 240 × 240 avec six couleurs de référence, que le générateur remplace :

| Rôle | Référence | Remplacée par |
|---|---|---|
| trait | `#3A5A78` | contours et traits du visage |
| demi | `#A8C4D6` | demi-teinte : π, verres, liquide, chemise |
| fond | `#E4EDF2` | tête, t-shirt |
| plein | `#3A5A79` | aplats (casquette, coques) : le trait, ou blanc en trait seul |
| detail | `#E4EDF3` | coutures sur un aplat : le fond, ou le trait en trait seul |
| blanc | `#FFFFFF` | yeux, blouse, col : jamais remplacé |

Pour retoucher une pièce (Inkscape, éditeur de texte), garder ces six valeurs exactes, le carré de 240 et le groupe `<g id="piece">`.

### Les couleurs

| Jeu | Option | Effet |
|---|---|---|
| Une couleur par triplé | `--jeu triples` (défaut) | chaque triplé dans la couleur de son rôle |
| Couleur principale | `--jeu tmc --teinte vert\|bleu\|violet` | les trois dans la couleur du thème : seuls les attributs les distinguent |
| Trait seul | `--jeu trait` | noir et blanc |

`--profil <jeu de couleurs .tex>` lit un profil de Forge : les rôles `roleMath`, `roleMeca`, `rolePhy` (déclarés dans chaque jeu, voir [style/](../../style/README.md)), ou `roleMC` en `tmc` ; la demi-teinte et le fond sont déduits du trait. `--couleur "#2B4F4A"` impose une couleur de trait.

### Dans PowerPoint

Insertion › Images › le SVG : il reste net à toute taille. Pour changer de profil, régénérer l'avatar plutôt que de le recolorer à la main.

### Pour Moodle

```
python scripts/triples/page_moodle.py --avatars <dossier des avatars> --profil <jeu .tex> -o <sortie>
```

écrit une page courte (3 cartes, démarche, planche des visages). Deux façons de la déposer, essayées sur Moodle : coller `page_moodle_integree.html` dans une ressource **Page** (éditeur › Outils › Code source), ou déposer `apercu.html` comme ressource **Fichier**. `page_moodle.py` demande `cairosvg` et attend des avatars en buste et en tête (sous-dossiers `buste/` et `tete/` de `lot`).

`paquet_h5p.py` construit l'activité H5P « Fais connaissance avec les triplés » ; il embarque les bibliothèques H5P dont il a besoin, pour s'importer sur un Moodle qui ne les a pas encore. Elles sont prises dans des clones des dépôts github.com/h5p, chacun placé sur le commit ci-dessous : des versions compatibles avec un cœur H5P 1.24 et qui n'ont pas besoin d'être compilées. Si Moodle a déjà une version plus récente (même version majeure.mineure), il garde la sienne. L'activité n'a pas encore été essayée sur Moodle.

```
python scripts/triples/paquet_h5p.py --avatars <dossier des avatars> --images <sortie de page_moodle.py>/images --profil <jeu .tex> --bibliotheques <dossier des clones> -o triples_accueil.h5p
```

| Dépôt github.com/h5p | Bibliothèque | Commit |
|---|---|---|
| h5p-column | H5P.Column 1.18.0 | bd48351 |
| h5p-advanced-text | H5P.AdvancedText 1.1.21 | 7cae91b |
| h5p-image | H5P.Image 1.1.28 | 1caf584 |
| h5p-single-choice-set | H5P.SingleChoiceSet 1.11.46 | d54e764 |
| h5p-question | H5P.Question 1.5.20 | 521ef6c |
| h5p-joubel-ui | H5P.JoubelUI 1.3.43 | c535126 |
| h5p-transition | H5P.Transition 1.0.4 | 5b5d056 |
| h5p-font-icons | H5P.FontIcons 1.0.6 | 8328f15 |
| font-awesome | FontAwesome 4.5.6 | 49f5762 |
| h5p-editor-vertical-tabs | H5PEditor.VerticalTabs 1.3.16 | 20df230 |
| h5p-editor-range-list | H5PEditor.RangeList 1.0.13 | d1e1118 |
| h5p-editor-table-list | H5PEditor.TableList 1.0.4 | 6c92ab9 |
| h5p-editor-show-when | H5PEditor.ShowWhen 1.0.9 | 9367873 |
| h5p-editor-single-choice-set-textual-editor | H5PEditor.SingleChoiceSetTextualEditor 1.0.10 | c32ebb9 |


### Le quiz de profil et l'analyse pour la promotion

Le texte du quiz (situations, conseils, mot du prof, invitation à poser des questions) est dans `scripts/triples/donnees/quiz_profil.json`, la seule source pour le quiz et pour l'analyse. Pour un autre cours, réécrivez les situations : chacune propose une réponse par triplé, toutes justes. Gardez un nombre impair de situations, différent de 3.

```
python scripts/triples/quiz_scorm.py --avatars <avatars> --profil profils/Autre/BD_Green_ColorScheme.tex -o quiz_triples_scorm.zip
```

écrit un paquet SCORM 1.2 (avec `--apercu <dossier>`, aussi la page dépliée, à ouvrir dans un navigateur ; rien n'y est enregistré). Dans Moodle : ajouter une activité **SCORM** et déposer le zip. Le paquet n'envoie aucune note : masquez l'activité dans le carnet de notes. Pour que l'étudiant puisse revenir voir son profil, laissez plusieurs tentatives possibles ; l'analyse ne garde que la dernière.

Le résultat suit une règle simple, la même dans le quiz et dans l'analyse : 4 réponses ou plus pour un triplé donnent « plutôt X » ; deux triplés à 3, « entre X et Y » ; 3-2-2, « plutôt X, mais les trois regards vous sont familiers ».

Moodle enregistre les 7 réponses (`q1` à `q7` : `mathis`, `meriem` ou `phil`) et le profil (`profil` : `mathis2-meriem4-phil1`). Pour l'analyse : dans l'activité, **Rapports › Interactions**, afficher les réponses des étudiants, puis télécharger en Excel ou en CSV (pas le rapport de base ni « Objets d'apprentissage », qui n'ont pas les réponses). Ensuite :

```
python scripts/triples/analyse_quiz.py export.xlsx --avatars <avatars> --profil profils/Autre/BD_Green_ColorScheme.tex -o analyse_promo.html --promo "2026-2027"
```

La page ne contient aucun nom. Relisez-la, puis déposez-la comme ressource **Fichier** (ou collez-la dans une **Page**). En dessous de 5 étudiants, le script prévient : un profil pourrait se reconnaître. Ces deux scripts n'utilisent que la bibliothèque standard de Python. L'exemple d'analyse dans `exemple_mmc/quiz/` est fait sur des données fictives.

## Créer vos propres personnages

Le dispositif n'est pas propre à la MMC : un cours de statistique, d'électronique ou de chimie peut avoir ses propres regards. Pour d'autres personnages :

1. choisir les regards (deux à quatre) et, pour chacun, ce qu'il apporte et où il bute : c'est ce qui fera les répliques ;
2. dessiner pour chacun un buste, un couvre-chef et un objet tenu (`pieces/<nom>/`), avec les couleurs de référence, en vérifiant qu'aucun attribut ne se lit comme une chevelure ;
3. décrire chaque personnage dans `donnees/triples.json` et sa couleur dans `donnees/jeux_couleurs.json`, puis l'ajouter à `TRIPLES` et `ROLES` en tête de `triples.py` ;
4. déclarer son rôle de couleur dans les jeux de couleurs des profils.

Les visages (sourcils, yeux, bouches) et les douze attitudes se réutilisent tels quels.

## Licence

Code (`scripts/triples/`) : GPL v3, comme le reste de Forge ([LICENSE](../../LICENSE)). Pièces, personnages, livret et pages d'exemple : CC BY-NC-SA 4.0 ([LICENSE-contenus](../../LICENSE-contenus)).
