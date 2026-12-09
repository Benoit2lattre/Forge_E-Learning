---
cle: riehm2026
reference: "Riehm, L., Nanji, K., Lakhani, M., Pankiv, E., Hasanee, D., & Pfeifer, W. (2026). The use of large language models in generating multiple choice questions for health professions education: A systematic review and network meta-analysis. PLOS ONE, 21(1), e0340277."
doi: 10.1371/journal.pone.0340277
axe: [O3]
type_etude: revue systématique enregistrée (PROSPERO) avec méta-analyse en réseau, méta-analyses par paires et analyses à un bras, certitude évaluée par GRADE ; 15 études
public: 15 études sur des QCM générés pour la médecine (11), la pharmacie, le dentaire et des cours universitaires de biologie ; 5 comparent aux QCM écrits par des humains, 8 font passer les QCM à des étudiants
lecture: texte complet, 26/11/2026
regles:
  - outil: QuizForge
    regle: "faire relire chaque QCM généré par un enseignant du domaine (exactitude de la clé, énoncé, distracteurs) avant toute utilisation : environ un quart des QCM générés sont jugés incorrects"
    niveau: C
    transferabilite: forte
    note: "exactitude moyenne 73 % [57 ; 87] (ChatGPT 3.5 et Bard, 4 études) ; certitude GRADE très faible"
  - outil: QuizForge
    regle: "piloter les QCM générés sur un petit groupe et contrôler indices de difficulté et de discrimination avant de les mettre dans une évaluation notée"
    niveau: C
    transferabilite: forte
    note: "QCM générés un peu plus faciles (73 % de réussite contre 68 %) et moins discriminants (sous 0,3) que les QCM humains, différences non significatives"
  - outil: QuizForge
    regle: "faire générer les QCM à partir du support du cours fourni (polycopié, capsule) plutôt que des connaissances générales du modèle"
    niveau: D
    transferabilite: forte
    note: "recommandation des auteurs ; le seul outil travaillant sur un document fourni (ChatPDF) donne des items plus discriminants, une seule étude"
---

# QCM générés par des modèles de langage en santé : revue et méta-analyse en réseau (Riehm et al., 2026)

Riehm, L., Nanji, K., Lakhani, M., Pankiv, E., Hasanee, D., & Pfeifer, W. (2026). The use of large language models in generating multiple choice questions for health professions education: A systematic review and network meta-analysis. *PLOS ONE*, 21(1), e0340277. [DOI](https://doi.org/10.1371/journal.pone.0340277)

**En une phrase.** Sur 15 études, les QCM écrits par GPT-4 sont jugés aussi pertinents, clairs et bien pourvus en distracteurs que ceux écrits par des humains, ceux de GPT-3.5 et de Llama 2 moins bons, environ un quart des QCM générés sont inexacts, et la certitude des preuves est « très faible » pour tous les résultats.

## La source

| | |
| --- | --- |
| **Équipe** | Anesthésie (Hospital for Sick Children, Toronto), ophtalmologie et méthodes de recherche en santé (McMaster University), médecine (Ottawa). |
| **Nature** | Académique ; pas de financement ; protocole enregistré (PROSPERO CRD42025608775). |
| **Support** | *PLOS ONE*, accès ouvert. |
| **Audience** | 16 citations (OpenAlex, 26/11/2026). |
| **Reproductibilité** | Bonne : protocole, stratégie de recherche, tableaux des études et de qualité (MERSQI, grille de qualité des études en enseignement médical), forêts et GRADE (cotation de la certitude des preuves) en annexe ; code non fourni. La démarche se refait ; les chiffres se vérifient sur les tableaux et figures. |

## Ce que fait l'étude

- **Recherche** (p. 3) : MEDLINE, EMBASE, Scopus jusqu'au 1er novembre 2024 ; tri et extraction en double ; 1 017 notices, 59 lues, 15 retenues.
- **Critères** (p. 3) : QCM générés par un modèle ou par des humains pour des étudiants en santé ; tous types d'études primaires, y compris les actes.
- **Résultats mesurés** (p. 4) : pertinence, clarté, qualité des distracteurs, exactitude, indice de difficulté, indice de discrimination, corrélation bisériale ; notes de Likert ramenées sur 10.
- **Analyse** (p. 4-5) : méta-analyse en réseau à effets aléatoires quand plusieurs bras sont comparés, sinon par paires, sinon analyse à un bras ; qualité MERSQI (grille de qualité des études en enseignement médical) ; GRADE (cotation de la certitude des preuves).

## Résultats

- Études (tableau 1, p. 6) : 10 avec ChatGPT 3.5, 4 avec GPT-4, plus Bard, Llama 2, ChatPDF ; MERSQI moyen 11,8 sur 18, 8 études sur 15 de qualité faible (tableau 2) ; 8 plans à un groupe, 7 à deux groupes non randomisés.
- Méta-analyse en réseau (GPT-4, Llama 2, humains ; 2 études) : pertinence GPT-4 − humains −0,13 [−0,44 ; 0,18] sur 10 ; clarté −0,03 [−0,15 ; 0,10] ; distracteurs −0,10 [−0,24 ; 0,04] ; Llama 2 moins bon (clarté −1,21, distracteurs −1,50).
- Analyses à un bras : GPT-3.5 moins clair et avec de moins bons distracteurs que GPT-4, Llama 2 et les humains (tests exploratoires).
- Exactitude (4 études, GPT-3.5 et Bard) : 73 % [57 ; 87] des QCM corrects.
- Difficulté : GPT-3.5 contre humains + 5,9 points de réussite [−8,5 ; 20,2] (73 % contre 68 %) ; discrimination −0,07 [−0,34 ; 0,20] ; bisériale −0,05 [−0,21 ; 0,11].
- Certitude GRADE : très faible pour tous les résultats.

## Avis critique

**Apport.** La synthèse la plus rigoureuse sur la qualité des QCM générés : elle fixe deux repères utiles pour QuizForge — une part importante d'items inexacts sans relecture, et des items plutôt faciles et peu discriminants — et confirme que la relecture par un enseignant et le pilotage restent indispensables.

**Points forts**
- Protocole enregistré, double sélection et extraction, GRADE.
- Distinction entre jugements d'experts et indices psychométriques mesurés sur des étudiants.
- Limites clairement assumées (certitude très faible).

**Réserves**
1. **Majeure** — Base très mince : la « méta-analyse en réseau » repose sur 2 études ; seules 5 études sur 15 comparent à des QCM humains ; aucune n'est randomisée. Les conclusions sur GPT-4 tiennent sur quelques dizaines de questions.
2. **Importante** — Notes de Likert d'experts non validées, transformées sur 10 et agrégées entre grilles différentes ; experts rarement aveugles à la source.
3. **Importante** — Tests post hoc multiples sans correction (choix assumé) ; conclusions favorables à ChatPDF tirées d'une seule étude sans témoin.
4. **Mineure** — Incohérence dans le résumé : intervalle de la clarté de Llama 2 donné « −1,60 ; 0,82 » au lieu de « −1,60 ; −0,82 » dans le texte. Modèles de 2023-2024, déjà dépassés.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Environ un quart des QCM générés sont inexacts | C | 4 études, anciens modèles |
| GPT-4 écrit des QCM comparables aux humains selon des experts | D | 2 études, GRADE très faible |
| Les QCM générés sont un peu plus faciles et moins discriminants | D | Tendances non significatives |

**Transférabilité** : moyenne. Médecine surtout ; les QCM de mécanique demandent souvent un calcul, que le modèle peut rater (voir pardos2024) ; les repères de relecture et de pilotage se transposent directement.

**Pour conclure, il faudrait** faire passer à des étudiants de L3 un test mêlant, à l'aveugle, des QCM QuizForge générés à partir du polycopié et relus, et des QCM écrits par l'enseignant, puis comparer difficulté, discrimination et taux d'erreurs de clé.

## Pour Forge

- **QuizForge** : relecture systématique par un enseignant (niveau C) ; pilotage et indices psychométriques avant usage noté (niveau C) ; génération à partir du support du cours (niveau D). Voir les fiches de l'axe C (analyse d'items) et de l'axe B (conception de QCM).
- Double résolution des aides générées : [Pardos et Bhandari (2024)](pardos2024.md) ; alignement des items sur les niveaux de Bloom : axe M.
