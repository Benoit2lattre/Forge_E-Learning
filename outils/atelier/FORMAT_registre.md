# AtelierForge — versions et registre (`registre.yaml`, `version.yaml`)

Une conversion de quiz faite pour un cours, ou la construction d'un exercice ou d'une capsule, devient une **version** : elle est rangée dans l'édition (ou dans le cours pour un extrait commun à plusieurs déclinaisons), sous un nom explicite, et **n'est jamais écrasée**. Le **registre** de l'édition suit chaque version jusqu'au bilan. Ainsi, on sait toujours quel fichier a été déposé dans Moodle et à quel test se rapporte un bilan.

Statut : écrit par `scripts/commun/registre.py`, rempli par QuizForge (`convertir --cours`), ExoForge (`build.py --cours`), CapsuleForge (`construire --cours`), DiagForge (bilan) et l'atelier (écran « Registre »).

## Dossiers

```text
data/cours/<cours>/<déclinaison>/<année>/
├── registre.yaml
├── quiz/<classeur>/S03_v2/          # S03 si un plan de séance est demandé ; v2 : numéro par classeur
│   ├── <classeur>_S03_v2_moodle.xml (et _EN, _FR…), GIFT, _banque.yaml, _plan.md, _rapport.txt
│   └── version.yaml
├── exercices/<id>/v2/
│   ├── <id>_v2_scorm12.zip
│   ├── <id>_en_v2_scorm12.zip       # version traduite, une par langue de la fiche
│   └── version.yaml
└── capsules/<capsule>/v1/
    ├── <capsule>_<déclinaison>_<année>_v1_scorm2004.zip   # un par partie avec --scorm parties
    └── version.yaml
```

Reconvertir (ou reconstruire) sans changer le classeur ni les réglages (la fiche, ses médias, le profil ; la capsule, ses médias, son habillage) ne crée pas de version : le journal indique « identique à la version … ». Sans cours choisi, rien ne change : QuizForge réécrit `<classeur>_QuizForge/`.

**Une version ne change que si ce que reçoivent les étudiants change.** Pour un exercice et une capsule, la construction est comparée, après coup, à la dernière version rangée : contenu des paquets SCORM fichier par fichier, versions traduites comprises, et PDF. Ne comptent pas : les fins de ligne (construction sous Windows ou ailleurs), le numéro de version écrit dans les noms et les identifiants du paquet, les dates et l'identifiant interne d'un PDF. Si le contenu est le même, rien n'est rangé (« identique à la version … ») : une retouche des outils ou une traduction réenregistrée sans changement ne crée pas de version. La construction est alors retenue sur la version existante (clé `empreintes` du registre) : pour une capsule, longue à construire, la fois suivante n'est même pas refaite, et le paquet numéroté pour rien est retiré de `dist/`. Une traduction changée, en revanche, donne une version (paquets traduits rangés avec la version d'origine).

## `version.yaml`

| Clé | Contenu |
| --- | --- |
| `id`, `version`, `date` | `modele_QuizForge/v1`, numéro, date de la conversion |
| `classeur` ou `source` | fichier converti (classeur) ou fiche construite (exercice) |
| `empreinte_classeur`, `empreinte` | empreintes du fichier et de l'ensemble fichier + réglages (sert à reconnaître une reconversion identique) |
| `reglages` | profil, catégorie, nom, tags, séance, effectif, formats… tels qu'appliqués |
| `fichiers` | fichiers produits |
| `questions` | nom et catégorie de chaque question (quiz) : sert à DiagForge pour reconnaître la version d'un test |

## `registre.yaml`

Une ligne par version (la plus récente en dernier) :

| Clé | Contenu |
| --- | --- |
| `id`, `genre`, `version`, `dossier` | identifiant, `quiz`, `exercice` ou `capsule`, numéro, dossier de la version |
| `etat` | `convertie` (« construit » pour un exercice), `importee` (dans Moodle), `passee` (par les étudiants), `bilan`, `abandonnee` |
| `dates` | date de chaque état atteint |
| `test_moodle`, `remarques` | nom du test dans Moodle, notes libres |
| `empreinte`, `empreintes` | empreinte de la construction qui a produit la version ; empreintes des constructions suivantes qui ont donné le même contenu (pour ne pas les refaire) |
| `bilans` | bilans DiagForge rattachés (classeur et fiche du professeur) |
| `utilisee_par` | pour un extrait commun (registre du cours) : éditions qui l'utilisent (`ecole1-meca/2026`) |

L'atelier change l'état, le test Moodle, les remarques et « utilisée par » (bouton **Registre** dans Questions, Exercices et l'écran Cours). DiagForge, au bilan, compare les noms des questions de l'export XML de Moodle aux versions des registres : il écrit la version reconnue dans un onglet « Version » du classeur de bilan (avec les questions absentes ou en plus) et inscrit le bilan au registre, état « bilan fait ».

## Exemple : l'édition de démonstration

Le registre de l'édition 2026 de la déclinaison « ecole1-meca » du cours de démonstration : une ligne par version de quiz, d'exercice ou de capsule construite pour cette édition, avec son état (convertie, importée dans Moodle…), ses dates et ses remarques. C'est ce que montre et modifie le bouton **Registre** de l'atelier. Le fichier est repris tel quel dans le site (il ne s'affiche pas sur la page du dépôt).

```{literalinclude} ../../donnees/cours/traction/ecole1-meca/2026/registre.yaml
:language: yaml
```
