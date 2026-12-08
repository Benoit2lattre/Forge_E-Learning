# Lecture critique d'articles de pédagogie

**État : existe.** Utilisé pour écrire les 197 fiches de lecture de la {doc}`bibliographie <../reference/README>`. Le skill est public et fonctionne seul, sans le dépôt : source dans `skills/critique-pedagogie/`, installation plus bas.

## Utilité

Lire en texte complet un article de recherche en éducation (exemples résolus, rétroaction, QCM, multimédia, vidéo, parcours, conception de cours, IA générative, accessibilité…) et en tirer une fiche de lecture en français : ce que l'étude montre vraiment, avec quelle solidité, et ce que cela change pour les cours et les outils de l'enseignant.

Le skill demande d'abord le public de l'enseignant (pour juger la transférabilité) et ses outils, fonction par fonction : les règles de la fiche visent une fonction (quiz, capsule, parcours…) et citent son outil quand il est connu. Dans un dépôt Forge, les outils sont ceux de Forge et la fiche rejoint la bibliographie du dépôt.

## Entrées et sorties

| Entrées | Sorties |
| --- | --- |
| un article (PDF ou texte complet), sa référence (DOI), le public et les outils de l'enseignant | une fiche en Markdown : en-tête YAML (référence, type d'étude, public, règles avec fonction ou outil, niveau de preuve A à D et transférabilité), résumé en une phrase, méthode, résultats chiffrés avec pages, lecture critique graduée (majeure, importante, mineure), règles pour ses outils ; dans un dépôt Forge, `reference/<axe>/<clé>.md` |

La méthode (plan de la fiche, grille de lecture critique, échelle des niveaux de preuve) est décrite dans {doc}`../reference/fiches_methode` ; le skill en contient une copie, avec une fiche publiée comme modèle et un script de contrôle de la fiche.

## Installation

Le skill est un dossier : `SKILL.md`, `references/` (méthode des fiches, fonctions et outils, fiche d'exemple) et `scripts/verifier_fiche.py`.

- **Claude (web, application de bureau)** : récupérer le dossier `skills/critique-pedagogie/` du [dépôt](https://github.com/Benoit2lattre/Forge_E-Learning) (bouton « Code », puis « Download ZIP »), compresser ce dossier seul en `critique-pedagogie.zip` (le dossier en tête de l'archive), puis l'ajouter dans les réglages de personnalisation de Claude, rubrique des skills (« Upload a skill »). L'exécution de code et la création de fichiers doivent être activées. Marche à suivre à jour : [Use Skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).
- **Claude Code** : copier le dossier dans `~/.claude/skills/` (pour tous les projets) ou dans `.claude/skills/` d'un projet.

Première demande, par exemple : joindre le PDF d'un article et écrire « Fais la fiche de lecture de cet article. Mon public : M1 de mécanique, en ligne. Mes outils : Moodle (tests) et H5P. »

## Limites

- Le skill lit ce qu'on lui donne : un article inaccessible en texte complet n'a pas de fiche.
- Les chiffres repris doivent être vérifiés sur l'article (page citée) ; les calculs refaits sont signalés « [calcul] ».
- Le niveau de preuve et la transférabilité sont des jugements : l'enseignant les relit.
- La synthèse de plusieurs fiches ne dit que ce que les fiches soutiennent.
