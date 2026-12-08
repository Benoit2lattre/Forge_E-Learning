---
name: critique-pedagogie
description: Lecture critique d'un article de recherche en éducation (exemples résolus, rétroaction, QCM, multimédia, vidéo, parcours, conception de cours, IA, accessibilité) et fiche de lecture en français — ce que l'étude montre vraiment, avec quel niveau de preuve, et ce que cela change pour les cours et les outils de l'enseignant. À utiliser quand l'enseignant donne un article (PDF) et demande ce qu'il vaut, une fiche de lecture, ou s'il peut s'appuyer sur un résultat.
---

# Lecture critique d'un article de recherche en éducation

Destinataire : un enseignant du supérieur qui veut savoir si un résultat de recherche tient, et ce qu'il peut en faire pour ses cours. Le livrable est une **fiche de lecture** en français : ce que l'étude montre, avec quelle solidité, à quelles conditions, et quelles règles de conception on peut en tirer.

Le skill fonctionne seul. Il s'accorde avec le skill de revue de littérature `lit-review-pedagogie`, qui prépare la liste des articles à lire ; et, dans un dépôt Forge E-Learning, il écrit les fiches au format de la bibliographie du dépôt.

**Déclencheurs** : « que vaut cet article ? », « fais la fiche de lecture de… », « peut-on s'appuyer sur ce résultat pour… ». Pas pour chercher des articles (revue de littérature), ni pour un article d'une autre discipline que l'éducation.

Fichiers joints au skill :
- `references/fiches_methode.md` : plan d'une fiche, grille de lecture critique, échelle des niveaux de preuve A à D, en-tête attendu ;
- `references/fonctions_outils.md` : les fonctions de conception auxquelles se rattachent les règles, et les outils qui les remplissent ;
- `references/exemple_fiche.md` : une fiche complète, à prendre comme modèle de ton et de précision ;
- `scripts/verifier_fiche.py` : contrôle de l'en-tête et de la forme d'une fiche.

## Avant de lire : le contexte de l'enseignant

Une seule série de questions, si l'enseignant ne l'a pas déjà dit :

1. **Son public** : niveau (licence, master, école d'ingénieurs…), discipline, modalité (présentiel, hybride, en ligne en autonomie). Il sert à juger la transférabilité. Par défaut, celui de la bibliographie Forge : L3 à M2, mécanique et mathématiques, travail en ligne en autonomie.
2. **Ses outils** : ceux qu'il utilise pour chaque fonction de `references/fonctions_outils.md` (par exemple Moodle, H5P, un outil de vidéo). Les règles de la fiche visent une fonction et citent son outil quand il est connu. Dans un dépôt Forge, les outils sont ceux de Forge.
3. **Où ranger la fiche** : un dossier de son choix ; dans un dépôt Forge, `reference/<axe>/<clé>.md`.

## Principes

1. Constructif : dire d'abord ce que l'article apporte ; toute étude a des limites.
2. Précis : chaque chiffre et chaque réserve renvoie à une page, un tableau ou une section de l'article. Pour une revue à numéro d'article (« Page 12 of 33 »), utiliser ces numéros ; sans pagination lisible, citer les sections (« § 5.2 ») et le dire une fois.
3. Proportionné : la gravité d'une réserve dépend de son effet sur la conclusion principale.
4. Même exigence pour tous les résultats, qu'ils arrangent ou non ce que l'enseignant espère.
5. « Non rapporté » n'est pas « non fait ».
6. Séparer ce qui est mesuré de ce que les auteurs en concluent.

## Intégrité

- Ne critiquer que ce qui a été **lu dans le texte complet** pendant la session. Sans texte complet, pas de fiche : le dire, et ne pas reconstruire l'article d'après son résumé.
- Les tableaux sont souvent des images : afficher la page (par exemple `pdftoppm -f N -l N -r 110 -png`) et la lire avant de citer un chiffre. Un PDF scanné (aucun texte extrait) se lit page par page en image, et la fiche le signale dans le champ `lecture`.
- Tout chiffre recalculé (d de Cohen à partir des moyennes et écarts-types, p bilatéral à partir d'un test unilatéral, intervalle de prédiction g ± 1,96 √τ²) est marqué « [calcul] » avec ses données ; tout décompte fait à la lecture d'un tableau, « [décompte] ».
- Nombre de citations et support : relevés pendant la session (par exemple `https://api.openalex.org/works/doi:<doi>`), avec la date, jamais de mémoire.
- Vérifier la cohérence interne : effectifs annoncés et utilisés, échelle annoncée et moyennes, nombres répétés dans deux passages.
- Une revue narrative a une fiche plus courte (reproductibilité « sans objet ») ; signaler l'absence de méthode de sélection et la part d'études des auteurs eux-mêmes.

## Déroulé

### 1. Préparer

Référence complète, DOI, sujet. Extraire le texte (`pdftotext`, avec `-layout` pour un tableau ; `pdfinfo` pour le nombre de pages), ou lire le PDF directement si l'assistant le peut. Lire tout le texte utile : méthode, résultats, discussion, limites, déclarations de financement et de conflits d'intérêts.

### 2. La source (cinq lignes)

Équipe (laboratoires, discipline, antériorité) · Nature (académique, financement, auteurs qui évaluent leur propre dispositif ou incluent leurs propres études) · Support (revue, éditeur, actes) · Audience (citations datées) · Reproductibilité (bonne, moyenne, faible : matériel et tests publiés, données ouvertes, logiciel accessible, protocole assez décrit pour être refait), avec une phrase « la démarche se refait ; les chiffres se vérifient (ou non) ».

### 3. Type d'étude et affirmation principale

Type : essai randomisé (individuel ou par classe), quasi-expérimental, méta-analyse, revue systématique ou narrative, étude corrélationnelle ou d'usage (traces, questionnaires), rapport de conception, retour d'expérience, prépublication. Affirmation principale en une phrase, et force du verbe des auteurs.

### 4. Grille commune

La grille de `references/fiches_methode.md` : la bonne mesure ? une comparaison équitable ? généralisable ? quelle incertitude ? reproductible ?

### 5. Points de vigilance par type d'étude

- **Essai randomisé** : tirage individuel ou par classe (analyse au bon niveau ?) ; même temps de pratique ; test différé ; effectif après abandons ; prétest ; effet plafond (part d'étudiants à la note maximale).
- **Méta-analyse** : critères d'inclusion (tirage au sort exigé ?) ; nature des groupes témoins ; hétérogénéité (I², τ², intervalle de prédiction) ; les modérateurs comparent des études, ils ne prouvent pas une cause ; biais de publication (le N de sécurité ne suffit pas) ; part des études proches du public de l'enseignant (décompte dans le tableau des études).
- **Étude d'usage, tableau de bord** : comparer utilisateurs et non-utilisateurs confond l'outil et la motivation ; la participation n'est pas l'apprentissage.
- **Vidéo, multimédia** : une seule séance en laboratoire, durée totale différente selon les conditions, contrôle du rythme.
- **Conception de cours, modèle, outil** : distinguer la preuve d'usage (les enseignants savent s'en servir) de la preuve d'apprentissage (les étudiants apprennent mieux) ; auteurs juges de leur propre outil.
- **IA générative** : modèle et date de l'essai (les résultats vieillissent vite) ; variabilité d'un tirage à l'autre ; qui a jugé la qualité, et avec quel accord.
- **Accessibilité** : très petits effectifs ; distinguer la preuve technique de la preuve d'apprentissage.
- **Prépublication, actes** : relecture légère ; chercher la version publiée.

### 6. Raisonnements fautifs fréquents

| Raisonnement | Pourquoi c'est fautif |
| --- | --- |
| Effet en laboratoire en une séance, donc effet sur un semestre | Durée et contexte non testés |
| Effet chez des collégiens, donc chez des étudiants de master | Inversion d'expertise possible |
| Les modérateurs d'une méta-analyse disent quoi faire | Comparaison entre études, non causale |
| Pas de différence significative, donc pas d'effet | Avec de petits effectifs, c'est une absence de preuve |
| Les utilisateurs de l'outil réussissent mieux, donc l'outil aide | Sélection des plus motivés |
| Significatif en unilatéral | Recalculer en bilatéral et le dire |

### 7. Niveau de preuve et transférabilité

L'échelle A à D et ses règles d'ajustement sont dans `references/fiches_methode.md`. La **transférabilité** (forte, moyenne, faible) se juge à part, pour le public de l'enseignant : un mécanisme peut se transposer alors que la valeur chiffrée ne se transpose pas.

### 8. La fiche

En français, Markdown, au plan de `references/fiches_methode.md`, sur le modèle de `references/exemple_fiche.md` :

1. En-tête YAML : `cle`, `reference`, `doi`, `axe` (ou sujet), `type_etude`, `public`, `lecture` (texte complet, date), `regles` (liste de `outil`, `regle`, `niveau`, `transferabilite`, `note` facultative). Une règle est une consigne de conception vérifiable, pas un résumé. Le champ `outil` porte la fonction (« Quiz », « Capsule ») ou l'outil de l'enseignant quand il est connu (« Moodle — test », dans un dépôt Forge « QuizForge »).
2. Titre court « Sujet (Auteur et al., année) », référence complète et lien DOI.
3. En une phrase.
4. La source (tableau de l'étape 2).
5. Ce que fait l'étude : public, dispositif, conditions comparées, mesures.
6. Résultats : chiffres avec leur page ; un tableau s'il y a plusieurs groupes.
7. Avis critique : apport ; points forts (deux à quatre) ; réserves numérotées commençant par **Majeure**, **Importante** ou **Mineure**, classées par gravité ; tableau affirmation · niveau · raison ; transférabilité ; « Pour conclure, il faudrait » : de préférence un essai que l'enseignant peut mener avec ses propres outils.
8. Pour vos outils (« Pour Forge » dans un dépôt Forge) : les règles, fonction par fonction, avec leur niveau ; renvois aux autres fiches.

Ton factuel, phrases courtes, pas d'adjectif de jugement sur les auteurs, typographie française (espace insécable avant ; : ! ? et à l'intérieur des guillemets). La fiche ne nomme ni l'enseignant, ni son établissement, ni ses cours si elle doit être partagée.

**Terminologie française** : *intelligent tutoring system* → « système tutoriel intelligent » ou « tuteur intelligent », jamais « tuteur » seul (qui désigne une personne) ; *worked example* → « exemple résolu » ; *fading* → « estompage » ; *self-explanation prompt* → « invite d'auto-explication » ; *expertise reversal* → « inversion d'expertise » ; *scaffolding* → « étayage » ; *learner control* → « contrôle par l'apprenant » ; *flipped classroom* → « classe inversée » ; *design-based research* → « recherche orientée par la conception ».

### 9. Contrôles avant de rendre

- Relire chaque numéro de page contre le texte de l'article.
- `python3 scripts/verifier_fiche.py <fiche>` : en-tête lisible, champs présents, règles complètes, réserves graduées, renvois aux pages ; avertissement pour un sigle non développé à sa première apparition (ni défini dans le lexique, s'il y en a un).
- Dans un dépôt Forge : dans la page d'axe `reference/<axe>/README.md`, remplacer « à lire » par le lien vers la fiche et corriger l'apport s'il contredit la fiche ; lancer `python3 scripts/commun/verifier_depot.py`.
- Ne rien commiter : l'enseignant relit et commite lui-même.

## Synthèse de plusieurs fiches

Quand plusieurs fiches portent sur la même question (un axe de bibliographie, un chapitre de cours), la synthèse ne dit que ce que les fiches soutiennent : quelques constats numérotés, chacun avec ses fiches et son niveau de preuve ; « Confirmé », « Précisé », « Nuancé » pour l'apport d'une fiche à un constat ; un tableau des règles (règle · fonction ou outil · niveau · fiches) ; ce qui reste ouvert, avec l'essai qui y répondrait.
