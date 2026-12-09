---
cle: grivel2025
reference: "Grivel, E., & Steffanutto, L. (2025). Intégrer l'usage de ChatGPT dans des projets de traitement du signal. J3eA, 24, 30."
doi: 10.1051/j3ea/20250030
axe: [O5, O2]
type_etude: "retour d'expérience sur deux années de projet (usage de ChatGPT autorisé et documenté, test individuel ajouté), sans mesure"
public: "élèves ingénieurs en télécommunications, niveau bac + 4 ; module de filtrage et estimation (8 h de cours, 4 h de TD, 4 h de TP, 16 h de projet)"
lecture: "texte complet, 02/12/2026"
regles:
  - outil: ExoForge
    regle: "avant de donner un énoncé de projet ou d'exercice, le soumettre soi-même à un modèle de langage pour voir quelles réponses un étudiant obtiendrait, et repérer les notions où le modèle se trompe à cause d'abus de langage courants"
    niveau: D
    transferabilite: forte
    note: "exemple du corrélogramme confondu avec l'autocorrélation ; même logique que la vérification des solutions générées (pardos2024)"
  - outil: QuizForge
    regle: "quand l'IA est autorisée dans un projet, ajouter une évaluation individuelle courte et surveillée (quiz Moodle à questions tirées au sort par thème, ou oral de 10 min) pour garder une mesure de ce que chacun sait"
    niveau: D
    transferabilite: forte
    note: "test Moodle de 50 min, 18 thèmes, une question tirée par thème"
  - outil: QuizForge
    regle: "en début d'année, un quiz non noté sur les résultats incontournables des cours précédents, corrigé aussitôt, sert à l'étudiant pour se situer et à l'équipe pour savoir quoi reprendre"
    niveau: D
    transferabilite: forte
    note: "25 résultats majeurs de traitement du signal ; pratique installée depuis plusieurs années, non évaluée"
  - outil: skill de conception
    regle: "si l'usage de l'IA est autorisé, demander aux étudiants de joindre leurs requêtes et les réponses obtenues, avec un court retour sur leur démarche, pour évaluer leur capacité à questionner et à critiquer"
    niveau: D
    transferabilite: forte
---

# Autoriser ChatGPT dans un projet de traitement du signal (Grivel et Steffanutto, 2025)

Grivel, E., & Steffanutto, L. (2025). Intégrer l'usage de ChatGPT dans des projets de traitement du signal. *J3eA*, 24, 30. [DOI](https://doi.org/10.1051/j3ea/20250030)

**En une phrase.** Deux enseignants d'école d'ingénieurs autorisent ChatGPT dans un projet de traitement du signal de bac + 4, à condition que les étudiants documentent leurs échanges avec l'outil, et ajoutent un test Moodle individuel noté pour garder une mesure de ce que chacun sait.

## La source

| | |
| --- | --- |
| **Équipe** | Un enseignant-chercheur en traitement du signal et un vacataire de l'école. |
| **Nature** | Retour d'expérience sur leur propre module ; pas de financement mentionné. |
| **Support** | *J3eA* (EDP Sciences), accès ouvert ; communication d'un colloque d'enseignement des sciences de l'ingénieur. |
| **Audience** | Aucune citation (OpenAlex, 02/12/2026). |
| **Reproductibilité** | Moyenne pour le dispositif (sujets, consignes, exemple de question du test) ; faible pour le bilan (enquête de fin de semestre non chiffrée, un témoignage). |

## Ce que fait l'étude

- **Module** (§ 2.2) : filtrage et estimation (caractérisation temps-fréquence, modélisation, estimation des paramètres, filtrage adapté).
- **Projet** (§ 3.1) : en 2023-2024, débruitage d'un signal de parole par méthodes en sous-espace ; en 2024-2025, analyse des fluctuations sans tendance (DFA) ; usage de ChatGPT autorisé à condition de joindre requêtes, réponses et dialogues ; consigne d'obtenir une explication théorique puis une explication du code ; bonus pour une interface graphique.
- **Préparation** (§ 3.1) : les enseignants se sont mis à la place des étudiants pour voir ce que ChatGPT répondrait ; il confond le corrélogramme (estimateur de densité spectrale) avec la représentation graphique de l'autocorrélation.
- **Évaluation individuelle** (§ 3.2) : quiz de rentrée non noté sur 25 résultats majeurs de première année ; test Moodle noté de 50 min, 18 questions, chacune tirée dans un jeu de questions par thème ; exemple de question sur un processus autorégressif.
- **Bilan** (§ 4) : analyse des retours d'expérience écrits des étudiants, enquête de fin de semestre, réflexion selon le modèle de littératie en IA K-SAVE ; deux analyses SWOT (forces, faiblesses, opportunités, menaces) générées par ChatGPT à cinq mois d'écart.

## Résultats

- Deux profils d'usage (§ 4.1) : ceux qui dialoguent avec des requêtes précises jusqu'à une réponse acceptable, et ceux qui acceptent la première réponse.
- L'encadrant doit être plus présent auprès de chaque étudiant pendant les séances de projet.
- Retour des étudiants « positif » selon l'enquête (non chiffré) ; le test individuel en temps limité est source de stress pour certains.

## Avis critique

**Apport.** Exemple concret, dans un domaine proche de la mécanique numérique, de ce que peut être un cadrage honnête de l'IA dans un projet : autorisée, documentée, et compensée par une mesure individuelle. Le test Moodle à questions tirées par thème est exactement le type de quiz que QuizForge produit.

**Points forts**
- Dispositif précis et reproductible (sujets, consignes, test).
- Exemple vérifiable d'erreur du modèle sur une notion du domaine.
- Les auteurs se mettent à la place de l'étudiant avant de rédiger le sujet.

**Réserves**
1. **Majeure** — Aucune donnée : ni la répartition des deux profils d'usage, ni les notes du test, ni les résultats de l'enquête ne sont donnés.
2. **Importante** — Pas de comparaison avec les années sans ChatGPT, ni entre étudiants qui l'utilisent plus ou moins.
3. **Mineure** — La section sur les analyses SWOT générées par ChatGPT (§ 4.3) occupe deux pages sans apporter d'information sur le dispositif.
4. **Mineure** — Les attentes de littératie (K-SAVE) sont énoncées mais ni enseignées ni évaluées explicitement.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| ChatGPT se trompe sur certaines notions de traitement du signal | C | Exemple vérifiable, un modèle à une date |
| Un test individuel compense l'usage de l'IA en projet | D | Intention, pas de données |
| Les étudiants apprennent à utiliser l'IA de façon critique | D | Un témoignage |

**Transférabilité** : forte. Même public (bac + 4, ingénieurs), domaine voisin (signal, calcul), mêmes outils (Moodle, Matlab).

**Pour conclure, il faudrait** comparer, sur une même promotion, les notes du test individuel à la qualité des projets, selon que les étudiants dialoguent avec l'outil ou acceptent la première réponse (classement fait sur les dialogues joints).

## Pour Forge

- **ExoForge** : soumettre l'énoncé à un modèle de langage avant de le donner (niveau D) ; même principe que la vérification des solutions générées ([pardos2024](pardos2024.md), B).
- **QuizForge** : test individuel à questions tirées par thème ; quiz de rentrée non noté sur les acquis antérieurs (niveau D) ; ce dernier rejoint le diagnostic des prérequis par la trame.
- **skill de conception** : faire joindre les échanges avec l'IA quand elle est autorisée (niveau D).
- Concepteurs et IA : [luo2024](luo2024.md) ; autre exemple francophone : [dhyne2025](dhyne2025.md).
