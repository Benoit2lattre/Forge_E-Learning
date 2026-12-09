---
cle: pardos2024
reference: "Pardos, Z. A., & Bhandari, S. (2024). ChatGPT-generated help produces learning gains equivalent to human tutor-authored help on mathematics skills. PLOS ONE, 19(5), e0304013."
doi: 10.1371/journal.pone.0304013
axe: [O3, O5]
type_etude: essai randomisé individuel en ligne (3 conditions d'aide × 4 thèmes), prétest et post-test identiques et immédiats, plus mesure du taux d'erreur des aides générées avec et sans « auto-cohérence »
public: 274 adultes américains recrutés sur MTurk (au moins le baccalauréat américain, âge médian 36-40 ans) ; algèbre élémentaire, intermédiaire, algèbre de premier cycle, probabilités (événements indépendants) ; problèmes sans figure
lecture: texte complet, 26/11/2026
regles:
  - outil: ExoForge
    regle: "ne jamais servir à l'étudiant une correction générée non vérifiée : avant mise en ligne, faire vérifier chaque solution (par l'enseignant ou par une résolution indépendante) et écarter les exercices dont la solution générée est fausse"
    niveau: B
    transferabilite: forte
    note: "32 % de solutions générées fausses (GPT-3.5, de 25 à 47 % selon le thème), toutes repérées par une relecture de 38 s en moyenne par aide"
  - outil: ExoForge
    regle: "générer plusieurs solutions pour chaque exercice et retenir la réponse majoritaire (auto-cohérence), puis la faire relire"
    niveau: C
    transferabilite: forte
    note: "erreur ramenée à 0-2 % en algèbre et 13 % en probabilités avec 10 tirages"
  - outil: ExoForge
    regle: "une solution rédigée générée puis vérifiée peut servir d'aide au même titre qu'une aide écrite par un tuteur"
    niveau: C
    transferabilite: moyenne
    note: "gain 17 % avec aides générées (vérifiées) contre 11,6 % avec aides humaines, différence non significative ; témoin sans aide 1,9 % ; adultes MTurk, session de 8 min"
---

# Des aides générées par ChatGPT aussi efficaces que celles de tuteurs humains en mathématiques (Pardos et Bhandari, 2024)

Pardos, Z. A., & Bhandari, S. (2024). ChatGPT-generated help produces learning gains equivalent to human tutor-authored help on mathematics skills. *PLOS ONE*, 19(5), e0304013. [DOI](https://doi.org/10.1371/journal.pone.0304013)

**En une phrase.** Des solutions rédigées par ChatGPT, utilisées comme aide dans un tuteur en ligne après élimination de celles qui étaient fausses (32 %), donnent un gain d'apprentissage comparable à celui des aides écrites par des tuteurs humains, et générer dix solutions puis garder la réponse majoritaire réduit fortement le taux d'erreur.

## La source

| | |
| --- | --- |
| **Équipe** | Berkeley School of Education (Z. A. Pardos, responsable du tuteur libre OATutor) et une étudiante en informatique. |
| **Nature** | Académique ; subventions internes de UC Berkeley ; les aides humaines comparées viennent du projet OATutor des auteurs. |
| **Support** | *PLOS ONE*, accès ouvert, relecture publiée. |
| **Audience** | 278 citations (OpenAlex, 26/11/2026). |
| **Reproductibilité** | Bonne : données ouvertes (figshare), problèmes et aides humaines sous licence libre (OATutor), consigne décrite ; version de ChatGPT datée (15 décembre 2022). La démarche se refait ; les chiffres se vérifient sur les tableaux 1 et 2. |

## Ce que fait l'étude

- **Problèmes** (p. 4) : un objectif par manuel OpenStax (équations par addition et soustraction, équations linéaires, trouver une équation de droite, événements indépendants et incompatibles) ; au moins 8 problèmes sans figure.
- **Aides** (p. 5-8) : aides humaines OATutor (indices et sous-questions écrits par des étudiants tuteurs, relus) ; aides ChatGPT = réponse brute au texte du problème (solution rédigée complète), vérifiée par la seconde autrice ; problèmes à aide fausse écartés ; vérification indépendante par six étudiants (Fleiss κ de 0,86 à 0,93).
- **Auto-cohérence** (p. 7) : dix solutions par problème, réponse majoritaire retenue, taux d'erreur relevé.
- **Essai** (p. 8) : tirage de la condition (sans aide, aide humaine, aide ChatGPT) puis du thème ; 3 questions de prétest, 5 problèmes d'entraînement avec la condition, post-test identique au prétest ; le témoin reçoit seulement la correction juste/faux et peut obtenir la réponse.

## Résultats

- Qualité (tableau 1, p. 10) : 24 aides sur 75 fausses (32 %) : algèbre élémentaire 25 %, intermédiaire 47 %, premier cycle 27 %, probabilités 29 % ; toutes par erreur de calcul et de réponse ; 38 s de vérification par aide. Avec auto-cohérence : 0 %, 2 %, 2 % et 13 %.
- Longueur : aides ChatGPT de 355 mots (médiane) contre 277 pour les séquences humaines.
- Gains (tableau 2, p. 11) : sans aide 1,9 % (n = 90) ; aide humaine 11,6 % (n = 86) ; aide ChatGPT 17,0 % (n = 98). Effet de la condition F(2, 262) = 5,04, p = 0,007 ; ChatGPT > témoin (p = 0,011) ; humain contre témoin p = 0,087 ; ChatGPT contre humain p = 0,42.
- Temps : 5 min 40 s sans aide, environ 8 min avec aide (les deux conditions d'aide ne diffèrent pas).
- Attrition : 394 participants, 120 exclus (30 %), répartis à peu près également.

## Avis critique

**Apport.** Deux résultats directement utiles pour ExoForge : une solution générée non vérifiée est fausse dans environ un tiers des cas en mathématiques de premier cycle, et une fois vérifiée elle aide autant qu'une aide écrite par un tuteur. La technique d'auto-cohérence est une première barrière automatique peu coûteuse.

**Points forts**
- Tirage au sort individuel, prétest équilibré dans chaque thème, témoin sans aide.
- Taux d'erreur mesuré par six relecteurs avec un accord très élevé ; données ouvertes.
- Coût de la vérification mesuré (38 s par aide).

**Réserves**
1. **Majeure** — Les aides générées utilisées dans l'essai ont été filtrées (seules les correctes sont gardées) : le résultat porte sur des aides générées *et vérifiées*, pas sur la sortie brute du modèle ; les exercices écartés ne sont pas représentés.
2. **Majeure** — Adultes MTurk, sessions de huit minutes, post-test identique au prétest et immédiat ; gains de quelques points sur trois questions par thème, sans transfert ni mesure différée.
3. **Importante** — Les deux aides diffèrent de forme (solution complète contre indices et sous-questions) et de longueur ; l'essai compare deux formats autant que deux auteurs. Le prétest global est plus bas en condition ChatGPT (43,5 % contre 53,5 %) à cause d'une répartition inégale des thèmes (28 contre 16 en algèbre de premier cycle), ce qui laisse plus de marge de progression.
4. **Mineure** — Absence de différence entre aides humaines et générées sur environ 90 personnes par groupe : puissance limitée pour un écart modeste ; le titre (« équivalent ») n'est pas un test d'équivalence.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Environ un tiers des solutions générées par GPT-3.5 en maths de premier cycle sont fausses | B | Mesure directe, accord très élevé, modèle de 2022 |
| L'auto-cohérence réduit fortement les erreurs | C | Un modèle, quatre objectifs, probabilités encore à 13 % |
| Une aide générée vérifiée aide autant qu'une aide humaine | C | Un essai randomisé, public éloigné, pas de test d'équivalence |

**Transférabilité** : moyenne. Mathématiques proches de nos prérequis, mais adultes non étudiants et problèmes très courts ; les exercices de mécanique avec figure ou calcul long risquent un taux d'erreur plus élevé.

**Pour conclure, il faudrait** mesurer le taux d'erreur des solutions générées par le modèle actuel sur un lot d'exercices ExoForge de mécanique (avec et sans auto-cohérence), puis comparer, avec des étudiants de L3 tirés au sort, l'aide générée vérifiée et l'aide écrite par l'enseignant sur un test de transfert différé.

## Pour Forge

- **ExoForge** : vérification obligatoire des solutions générées (niveau B) ; auto-cohérence sur plusieurs tirages (niveau C) ; solution générée vérifiée utilisable comme aide (niveau C).
- **QuizForge** : même vérification pour les clés des QCM générés ([Riehm et al., 2026](riehm2026.md)).
- Exemples résolus et aides : fiches de l'axe D ; rétroaction : axe A.
