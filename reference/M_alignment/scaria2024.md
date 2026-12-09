---
cle: scaria2024
reference: "Scaria, N., Dharani Chenna, S., & Subramani, D. (2024). Automated educational question generation at different Bloom's skill levels using large language models: Strategies and evaluation. In A. M. Olney et al. (Eds.), Artificial Intelligence in Education (AIED 2024), Lecture Notes in Computer Science (LNAI 14830), 165-179. Springer."
doi: 10.1007/978-3-031-64299-9_12
axe: [M5, M2]
type_etude: "évaluation technique d'artefacts générés, plan factoriel : 5 modèles × 5 consignes × 17 thèmes × 6 niveaux de Bloom = 2 550 questions, notées par deux experts (grille hiérarchique à 9 items) et par un LLM juge (Gemini Pro) ; pas d'étudiants"
public: "questions ouvertes pour un cours de science des données de niveau master (Inde), générées sans support de cours ; aucune mesure d'apprentissage"
lecture: texte complet, 26/11/2026
regles:
  - outil: QuizForge
    regle: "chaque question générée porte le niveau de Bloom demandé, et l'enseignant confirme ou corrige ce niveau avant publication ; une question sans niveau confirmé ne sort pas"
    niveau: C
    transferabilite: forte
    note: "78 % des questions jugées de bonne qualité et 65,6 % de celles-ci au niveau demandé, soit environ la moitié des questions générées [calcul] (p. 172, tableau 4 p. 174)"
  - outil: ExoForge
    regle: "la consigne de génération donne la définition de chaque niveau visé ou un exemple écrit par l'enseignant dans la discipline, sans empiler toutes les aides ; la consigne est testée sur un petit lot avant adoption"
    niveau: C
    transferabilite: moyenne
    note: "la consigne la plus chargée (PS5) fait tomber le taux de questions au bon niveau à 51 % contre 61 à 76 % pour PS2 à PS4 (tableau 4 p. 174) ; un tirage par cellule, sans test statistique"
  - outil: QuizForge
    regle: "ne pas confier à un LLM juge le contrôle du niveau de Bloom des questions générées ; un contrôle automatique sert au mieux d'alerte, la validation reste humaine"
    niveau: C
    transferabilite: forte
    note: "Gemini Pro place au niveau demandé 19 à 54 % des questions selon la cellule, contre 37 à 90 % pour les experts, et range la plupart en « appliquer » ou « analyser » (p. 176)"
  - outil: ExoForge
    regle: "fournir au modèle le contenu du chapitre (notations, hypothèses, exemples) plutôt que compter sur ses connaissances générales ; les questions de niveau « créer » sont écrites ou réécrites par l'enseignant"
    niveau: D
    transferabilite: moyenne
    note: "piste des auteurs (p. 178), non testée ; difficulté au niveau « créer » signalée sans chiffre"
---

# Générer des questions à un niveau de Bloom donné avec des LLM (Scaria et al., 2024)

Scaria, N., Dharani Chenna, S., & Subramani, D. (2024). Automated educational question generation at different Bloom's skill levels using large language models: Strategies and evaluation. In *AIED 2024*, Lecture Notes in Computer Science (LNAI 14830), 165-179. Springer. [DOI](https://doi.org/10.1007/978-3-031-64299-9_12)

**En une phrase.** Cinq LLM de 2023 et cinq consignes produisent 2 550 questions de science des données ; deux experts en jugent 78 % de bonne qualité et, parmi celles-ci, 65,6 % au niveau de Bloom demandé (environ une question sur deux bonne et au bon niveau), avec de grands écarts entre modèles et consignes ; un LLM juge s'accorde mal avec les experts.

## La source

| | |
| --- | --- |
| **Équipe** | Computational and Data Sciences, Indian Institute of Science (Bengaluru), et une étudiante de VIT-AP ; informatique, sans didacticien affiché. |
| **Nature** | Académique ; financement non rapporté ; lien des deux experts avec les auteurs ou le cours non précisé. |
| **Support** | Actes AIED 2024 (Springer, LNAI 14830), article court de 15 pages. |
| **Audience** | 151 citations (OpenAlex, 26/11/2026). |
| **Reproductibilité** | Bonne pour les données : dépôt GitHub sous licence MIT (consulté le 26/11/2026) avec consignes, questions et notations des experts ; versions des modèles datées, mais plusieurs ne sont plus servies. Les chiffres se vérifient sur les tableaux 3 à 5 ; la démarche se refait avec d'autres modèles. |

## Ce que fait l'étude

- **Modèles** (p. 168) : Mistral-7B-Instruct-v0.1, Llama-2-70b-chat, PaLM 2 (chat-bison-001), GPT-3.5 (gpt-3.5-turbo-0613), GPT-4 (gpt-4-0613) ; température 0,9 ; une génération par cellule.
- **Contenu** (p. 168) : 17 thèmes d'un cours de master en science des données, sans support de cours fourni.
- **Consignes** (p. 169) : PS1 simple ; PS2 raisonnement guidé (CoT, *chain of thought*) et définitions des niveaux ; PS3 CoT et un exemple d'expert par niveau ; PS4 CoT, noms des niveaux et exemples ; PS5 CoT, définitions et exemples. Toutes demandent un contexte indien ; une consigne produit les six questions d'un thème. Corpus : 102 questions par modèle et consigne, 2 550 au total.
- **Notation humaine** (p. 169-171, tableau 2) : deux enseignants, ordre aléatoire, consigne masquée ; grille hiérarchique à neuf items (compréhensible, liée au thème, grammaticale, claire, reformulation, « répondable », centrale, « l'utiliseriez-vous ? », niveau de Bloom). « Haute qualité » si les deux experts la jugent telle ; le niveau n'est examiné que sur ces questions (p. 172). κ pondéré quadratique pour les items ordinaux.
- **Notation automatique** (p. 171) : Gemini Pro, température 0, même grille ; diversité mesurée par le score PINC.

## Résultats

- **Accord des experts** (tableau 3, p. 173) : niveau de Bloom, 82 à 93 % d'accord, κ pondéré 0,83 à 0,93 ; « l'utiliseriez-vous ? » κ 0,58 à 0,85.
- **Ensemble** (p. 172, tableau 4 p. 174) : 78,0 % de haute qualité, 65,56 % de celles-ci au niveau demandé, PINC moyen 0,92 ; soit environ 51 % des questions bonnes et au bon niveau [calcul : 0,78 × 0,656].
- **Par modèle** (tableau 4, colonne « Overall ») :

| Modèle | Qualité | Niveau respecté (parmi les bonnes) |
| --- | --- | --- |
| Mistral 7B | 72,55 % | 60,00 % |
| Llama 2 70B | 70,58 % | 61,67 % |
| PaLM 2 | 71,56 % | 60,00 % |
| GPT-3.5 | 86,27 % | 73,41 % |
| GPT-4 | 89,02 % | 70,04 % |

- **Par consigne** (tableau 4) : niveau respecté 66,4 % (PS1), 76,3 % (PS2), 61,0 % (PS3), 72,8 % (PS4), 51,2 % (PS5). Meilleure cellule : GPT-3.5 avec PS2 (94,1 % de qualité, 89,6 % au bon niveau, soit 84 % [calcul]) ; PaLM 2 tombe à 37,0 % avec PS5 (p. 173).
- **Contexte** (p. 175) : neuf thèmes indiens récurrents, quelques généralisations culturelles.
- **LLM juge** (tableau 5, p. 176) : Gemini Pro place au niveau demandé 19 à 54 % des questions, les range surtout en « appliquer » ou « analyser » et favorise PaLM 2, du même éditeur (p. 177). Aucun accord question par question avec les experts n'est rapporté.
- **Limites** (p. 177-178) : Mistral et Llama 2 confondent « prompt engineering » et ingénierie générale ; niveau « créer » difficile (sans chiffre).

## Avis critique

**Apport.** La mesure la plus directe, parmi nos fiches, de la question « un LLM peut-il générer des questions d'un niveau de Bloom voulu ? » : un LLM respecte le niveau de Bloom demandé dans environ deux cas sur trois parmi les questions jugées bonnes, et la consigne pèse autant que le modèle. Un LLM juge ne remplace pas l'enseignant pour vérifier le niveau.

**Points forts**
- Plan factoriel complet et versions de modèles datées.
- Deux experts à l'aveugle de la consigne, accord rapporté item par item.
- Questions, consignes et notations publiées.

**Réserves**
1. **Majeure** — Aucun résultat par niveau de Bloom, objet du titre : on ignore si les erreurs portent sur « créer », « évaluer » ou des niveaux voisins. C'est le chiffre qui manque pour Forge.
2. **Importante** — Un tirage par cellule (17 questions par niveau, modèle et consigne) et aucun test statistique, alors que le texte écrit « significantly » (p. 174, 177) : les classements entre consignes ne sont pas établis.
3. **Importante** — Le niveau est mesuré sur les seules questions de haute qualité, dont le nombre varie (41 sur 72 pour Mistral avec PS1 [calcul]) ; la justesse des réponses attendues n'est pas évaluée.
4. **Importante** — Incohérences : la discussion recommande PS3 comme « la plus efficace » (p. 177) alors que l'analyse retient PS4 (p. 174) et que PS3 a le plus faible taux de niveau respecté entre PS2 et PS4 ; GPT-4 et GPT-3.5 dépasseraient les modèles ouverts « sur toutes les mesures » (p. 177), ce que contredit le tableau 4 (PS5 : Mistral 58,8 % contre GPT-4 56,6 %) ; GPT-3.5 à 74,41 % dans le texte (p. 172) contre 73,41 % au tableau 4 ; les gabarits publiés ne contiennent pas d'instruction explicite de raisonnement étape par étape.
5. **Mineure** — La définition de la haute qualité (p. 170) relie par « or » des conditions appliquées comme cumulatives ; deux experts seulement.
6. **Mineure** — Science des données, thèmes très présents sur Internet, modèles de 2023 : la mécanique avec figure et calcul est hors champ.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Environ la moitié des questions générées sont bonnes et au niveau demandé | C | Deux experts, un domaine, modèles de 2023, un tirage |
| Définitions ou exemples améliorent la consigne, trop d'aides la dégradent | C | Écarts non testés, sens variable selon les modèles |
| Un LLM juge ne retrouve pas le niveau des experts | C | Un seul juge, taux agrégés seulement |
| Fournir le support de cours améliorerait les questions | D | Proposition non testée |

**Transférabilité** : moyenne. Le mécanisme (étiquette de niveau peu fiable, consigne déterminante, juge biaisé) se transpose ; les pourcentages ne se transposent pas.

**Pour conclure, il faudrait** générer, avec le modèle de Forge et le support d'un chapitre de mécanique, au moins 30 questions par niveau sur plusieurs tirages, les faire classer à l'aveugle par deux enseignants, et rapporter la matrice de confusion par niveau et la justesse des corrigés.

## Pour Forge

- **QuizForge** : niveau généré confirmé par l'enseignant avant publication (niveau C) ; pas de LLM juge comme seul contrôle du niveau (niveau C).
- **ExoForge** : définitions ou exemple de la discipline dans la consigne, testée sur un petit lot (niveau C) ; contenu du chapitre fourni au modèle, questions « créer » écrites par l'enseignant (niveau D).
- Classement automatique des objectifs : [Kolagar et al. (2025)](kolagar2025.md). Corrigés générés : [Pardos et Bhandari (2024)](../O_ia/pardos2024.md) ; QCM générés : [Riehm et al. (2026)](../O_ia/riehm2026.md). Variabilité entre tirages : [Großmann et al. (2025)](../O_ia/grossmann2025.md). Objectifs à verbe d'action : [Wang et al. (2012)](wang2012.md).
