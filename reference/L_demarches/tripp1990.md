---
cle: tripp1990
reference: "Tripp, S. D., & Bichelmeyer, B. (1990). Rapid prototyping: An alternative instructional design strategy. Educational Technology Research and Development, 38(1), 31-44."
doi: 10.1007/bf02298246
axe: [L2]
type_etude: article de position (modèle de conception argumenté à partir de la théorie du design et du génie logiciel, sans données ; un exemple anecdotique)
public: sans objet (conception pédagogique en général, surtout l'enseignement assisté par ordinateur ; exemple d'un tutoriel de grammaire pour étudiants étrangers)
lecture: texte complet, 26/11/2026
regles:
  - outil: skill de conception
    regle: "proposer de construire d'abord un prototype schématique de la séquence (éléments principaux seulement, sans finition), de le faire utiliser par quelques étudiants avec observation et débriefing, puis seulement de produire la version complète ; les objectifs du premier jet sont marqués « provisoires »"
    niveau: D
    transferabilite: forte
    note: "cœur du modèle (figure 2, p. 36 ; p. 37-38) ; aucune donnée d'efficacité dans l'article"
  - outil: skill de conception
    regle: "après chaque essai du prototype, consigner dans un journal les problèmes découverts et les objectifs ajoutés ou modifiés, et dater la version ; un prototype approuvé tient lieu de cahier des charges"
    niveau: D
    transferabilite: forte
    note: "les objectifs sont un produit de la conception, pas une donnée d'entrée (p. 35, 37)"
  - outil: TrameForge
    regle: "chaque activité du scénario doit pouvoir être ajoutée, retirée ou modifiée sans casser le reste : l'éditeur signale les dépendances touchées (prérequis, embranchements, renvois) à chaque modification"
    niveau: D
    transferabilite: forte
    note: "condition de modularité et de plasticité posée par les auteurs (p. 38)"
  - outil: CapsuleForge
    regle: "offrir un mode brouillon (diapositives schématiques, voix de synthèse, interactions minimales) régénérable en quelques minutes, à faire tester avant l'enregistrement et le montage définitifs"
    niveau: D
    transferabilite: moyenne
    note: "la vidéo est citée comme un média peu plastique (p. 38) ; un générateur à partir de sources texte lève en partie cet obstacle"
---

# Le prototypage rapide comme démarche de conception pédagogique (Tripp et Bichelmeyer, 1990)

Tripp, S. D., & Bichelmeyer, B. (1990). Rapid prototyping: An alternative instructional design strategy. *Educational Technology Research and Development*, 38(1), 31-44. [DOI](https://doi.org/10.1007/bf02298246)

**En une phrase.** Les auteurs proposent d'importer du génie logiciel le prototypage rapide : construire tôt un modèle grossier de l'enseignement, le faire utiliser par des apprenants, et laisser l'analyse des besoins et les objectifs se préciser au fil des essais ; ils le justifient par des théories du design et le réservent aux supports modulaires et faciles à modifier, sans données d'efficacité.

## La source

| | |
| --- | --- |
| **Équipe** | Steven D. Tripp et Barbara Bichelmeyer, Instructional Technology Center, University of Kansas (p. 31). |
| **Nature** | Académique ; financement non rapporté ; aucun travail antérieur des auteurs n'est cité ; l'exemple vient d'un étudiant d'un des auteurs (p. 41). |
| **Support** | *Educational Technology Research and Development* (Springer, AECT), 38(1), p. 31-44. |
| **Audience** | 577 citations (OpenAlex, 26/11/2026) : texte fondateur du prototypage rapide en conception pédagogique, cité par les travaux ultérieurs (dont [Mei et al., 2021](mei2021.md)). |
| **Reproductibilité** | Sans objet pour des données. La démarche se refait : les étapes (figure 2, p. 36), les conditions d'emploi (p. 38-40) et les risques (p. 42-43) sont décrits. Aucun chiffre ne se vérifie, car l'article n'en donne pas. |

## Ce que fait l'article

- **Point de départ** (p. 31) : l'approche systémique (ISD) se justifie par l'efficacité du produit, rarement par celle du processus ; elle est coûteuse.
- **Nature du design** (p. 31-34) : d'après Simon, les sciences « de l'artificiel » (ingénierie, médecine, architecture, enseignement) diffèrent des sciences naturelles. Une étude de Lawson (1980), rapportée sans chiffres, montre des architectes qui essaient une solution plutôt que de chercher une règle générale (p. 32). Carroll et Rosson (1985) décrivent un design non hiérarchique, fait de solutions provisoires et de découverte de nouveaux buts (p. 32-33). Les modèles par phases se ramènent à analyse, synthèse, évaluation, et n'ont pas été testés (p. 33).
- **Parallèle avec le logiciel** (p. 34-36) : le modèle en cascade (analyser, concevoir, implémenter, tester, maintenir) ressemble au modèle ISD interarmées (analyser, concevoir, développer, mettre en œuvre, contrôler). Le prototypage rapide logiciel (Lantz, figure 1, p. 35) fait évoluer les définitions du système au fil des prototypes.
- **Modèle proposé** (figure 2, p. 36-37) : boîtes qui se chevauchent : analyse des besoins et du contenu, objectifs provisoires, puis en parallèle construction du prototype (conception) et utilisation du prototype (recherche), enfin installation et maintenance. Principe d'« engagement minimal » : ne rien figer au-delà du nécessaire ; on peut même essayer des conceptions contradictoires (p. 37).
- **Utilisation** (p. 37-38) : le concepteur observe et questionne l'apprenant ; l'essai sert surtout à découvrir de nouveaux problèmes, qui modifient les objectifs. L'observation détaillée d'un petit nombre d'apprenants suffit (p. 38).
- **Conditions** (p. 38) : un support *modulaire* (on ajoute ou retire un segment sans effets sur le reste) et *plastique* (on modifie à faible coût). Manuels, films, vidéodisques, diapositives et enregistrements audio ne le sont pas ; HyperCard l'est. D'où : le prototypage rapide n'est viable « probablement » que pour l'enseignement assisté par ordinateur.
- **Situations favorables** (p. 38-40) : facteurs complexes qui rendent la prévision difficile ; méthodes classiques jugées insatisfaisantes (témoignage de Streibel, p. 39) ; situations nouvelles sans expérience (hypertexte, p. 40).
- **Exemple** (p. 41) : un étudiant bloqué dans l'analyse d'un tutoriel de grammaire construit en quelques heures un prototype schématique, le teste aussitôt avec des utilisateurs et avance vers la version complète.
- **Avantages et risques** (p. 42-43), adaptés de Whitten et al. (1989) : 6 avantages et 8 risques [décompte].

## Résultats

Il n'y a pas de résultat mesuré. Les affirmations principales sont :

- le prototypage rapide « accélère le cycle de développement » et détecte les erreurs plus tôt (p. 42) ;
- les clients ne connaissent leurs besoins qu'en les voyant réalisés (p. 42) ;
- le principal risque est une conception informelle, « par réparation » ; le prototypage ne dispense pas de l'analyse préalable ni d'une analyse écrite ; il peut figer trop tôt une conception, gonfler les fonctions inutiles et freiner la recherche de meilleures solutions (p. 42-43) ;
- l'efficacité dans le logiciel est appuyée sur Lantz (sans date), qui « apporte des preuves » de coûts et de délais réduits (p. 36) ; ces preuves ne sont pas présentées.

## Avis critique

**Apport.** Un renversement d'ordre utile : les objectifs ne sont pas une donnée d'entrée figée mais un produit de la conception, révisé après chaque essai avec des apprenants. L'article donne aussi une condition pratique claire (modularité et plasticité du support) et une liste de risques directement utilisable comme garde-fou. Pour un skill de conception, c'est la justification d'une boucle courte « brouillon, essai avec quelques étudiants, révision » avant la production finale.

**Points forts**
- Les conditions d'emploi sont explicites : le modèle n'est pas présenté comme universel (p. 38, 41).
- Les risques sont listés aussi précisément que les avantages (p. 42-43).
- Distinction nette entre prototypage rapide et essai pilote d'une version quasi finale (p. 42).

**Réserves**
1. **Majeure** — Aucune donnée : ni sur l'efficacité du processus (temps, coût), ni sur la qualité des enseignements produits. L'appui empirique est indirect : une étude d'architectes rapportée sans chiffres (p. 32), des « preuves » de Lantz non présentées (p. 36), un exemple d'un seul étudiant (p. 41). Le résumé dit la méthode « utilisée avec succès » en génie logiciel (p. 31), sans le montrer.
2. **Importante** — Ordre ambigu entre analyse et prototype : la figure 2 commence par l'analyse des besoins et des objectifs (p. 36) et le texte dit que l'analyse préalable reste nécessaire (p. 42), mais il parle aussi de placer « la synthèse avant l'analyse » (p. 42). Un outil doit trancher le dosage, que l'article ne donne pas.
3. **Importante** — L'argument repose sur une analogie entre logiciel et enseignement (p. 34-36), alors que les auteurs reconnaissent que l'enseignement est plus incertain (p. 34). Ce qui marche pour une interface ne garantit pas un gain d'apprentissage ; l'essai décrit (observation, questions) repère des difficultés d'usage, pas l'apprentissage.
4. **Mineure** — Incohérences de détail : Schneiderman (1987) est cité p. 34 mais absent de la liste de références ; l'entrée « Romsizowski (1981) » porte le titre *Designing the user interface* (p. 44), qui ne correspond pas à la citation sur le coût de la conception pédagogique (p. 31) et semble résulter d'une confusion d'entrées. La créativité figure à la fois parmi les avantages et parmi les risques (p. 42-43), ce que les auteurs signalent eux-mêmes. L'exemple est rédigé à la première personne du singulier (« I suggested », p. 41) dans un article à deux auteurs, sans dire lequel.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Le prototypage rapide accélère le développement et réduit les coûts | D | Renvoi à Lantz et Whitten et al. sans données présentées |
| Les objectifs se précisent mieux par essais successifs que par analyse préalable | D | Argument théorique (Schön, Lawson, Carroll et Rosson) |
| Il faut un support modulaire et plastique pour que la méthode soit rentable | D | Raisonnement des auteurs, plausible, non mesuré |
| Observer et débriefer quelques apprenants suffit à repérer les problèmes d'un prototype | D | Affirmation appuyée sur Komoski (1974), non chiffrée |

**Transférabilité** : forte pour la démarche. La condition posée par les auteurs (support modulaire et plastique) est mieux remplie par des contenus générés à partir de sources texte (H5P, quiz Moodle, capsules régénérables) que par HyperCard en 1990. La condition humaine reste la plus difficile dans notre cas : disposer de quelques étudiants pour tester un brouillon avant la mise en ligne.

**Pour conclure, il faudrait** comparer, sur deux chapitres équivalents, une production directe et une production précédée d'un prototype testé par trois à cinq étudiants volontaires (observation et débriefing), en mesurant le temps de conception total, le nombre de problèmes signalés après diffusion et les résultats des étudiants aux exercices ExoForge du chapitre.

## Pour Forge

- **Skill de conception** : boucle « prototype schématique, essai avec quelques étudiants, révision » avant la production complète, objectifs marqués provisoires (niveau D) ; journal des essais et des objectifs modifiés, versions datées (niveau D). Les huit risques de la p. 42-43 peuvent servir de liste de contrôle (en particulier « conception par réparation » et ajout de fonctions sans lien avec les objectifs).
- **TrameForge** : modularité du scénario, avec signalement des dépendances touchées à chaque modification (niveau D).
- **CapsuleForge** : mode brouillon rapide à faire tester avant l'enregistrement définitif (niveau D).
- Mise en œuvre en équipe et en deux semaines : [Mei et al. (2021)](mei2021.md). Représentations visuelles qui facilitent la révision d'un scénario : [Agostinho (2011)](../J_scenarios/agostinho2011.md). Structure de séquence à prototyper : [Merrill (2002)](../N_strategies/merrill2002.md).
