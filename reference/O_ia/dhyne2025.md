---
cle: dhyne2025
reference: "Dhyne, M., & Plumat, J. (2025). L'IA au service des stagiaires et formateurs pour évaluer et améliorer les préparations de cours. SHS Web of Conferences, 214, 01008 (CIFEM 2024)."
doi: 10.1051/shsconf/202521401008
axe: [O1, M1]
type_etude: "étude exploratoire : trois assistants GPT configurés, « validés » sur quelques documents de référence, puis appliqués à une trentaine de préparations de cours"
public: "futurs enseignants de sciences (physique, chimie, biologie) d'une université belge ; préparations pour des élèves de 15 à 18 ans"
lecture: "texte complet, 02/12/2026"
regles:
  - outil: skill de conception
    regle: "ne pas utiliser un modèle de langage pour étiqueter chaque activité par niveau de Bloom et en conclure à la conformité : au mieux, un profil global à présenter comme indicatif, relu par l'enseignant"
    niveau: C
    transferabilite: forte
    note: "la « validation » ne compare que des répartitions globales (test du khi-deux non significatif), pas l'accord activité par activité ; rejoint larsen2022 et kolagar2025"
  - outil: skill de conception
    regle: "une critique automatique d'une séquence selon un gabarit (ici contextualisation, décontextualisation, recontextualisation) peut signaler une phase absente ou faible, notamment la phase de transfert ; l'enseignant juge le fond"
    niveau: D
    transferabilite: moyenne
    note: "l'expert note que l'assistant repère les phases mais manque des manques importants (hypothèses, restructuration, retour à la question initiale)"
  - outil: TrameForge
    regle: "dans un gabarit de séquence, vérifier qu'une activité de réinvestissement dans une situation nouvelle (transfert) est prévue en fin de séquence ; c'est la phase la plus souvent réduite à des exercices d'application"
    niveau: D
    transferabilite: forte
---

# Des assistants GPT pour analyser des préparations de cours de sciences (Dhyne et Plumat, 2025)

Dhyne, M., & Plumat, J. (2025). L'IA au service des stagiaires et formateurs pour évaluer et améliorer les préparations de cours. *SHS Web of Conferences*, 214, 01008 (CIFEM 2024). [DOI](https://doi.org/10.1051/shsconf/202521401008)

**En une phrase.** Deux formateurs d'enseignants belges configurent trois assistants GPT (repérage des niveaux de Bloom, repérage des phases d'une séquence « contextualisation, décontextualisation, recontextualisation », proposition de situations-problèmes), les jugent « validés » sur quelques documents de référence, puis les appliquent à une trentaine de préparations de stagiaires.

## La source

| | |
| --- | --- |
| **Équipe** | Formateurs en didactique des sciences (UNamur, UCLouvain). |
| **Nature** | Académique ; les auteurs évaluent leurs propres assistants ; pas de financement mentionné. |
| **Support** | Actes du colloque CIFEM 2024 publiés dans *SHS Web of Conferences* (EDP Sciences), relecture légère. |
| **Audience** | 2 citations (OpenAlex, 02/12/2026). |
| **Reproductibilité** | Faible : instructions des assistants, base documentaire, version du modèle, préparations analysées et données des figures non fournies. |

L'article est publié sous un numéro d'article ; les renvois sont faits aux sections.

## Ce que fait l'étude

- **Cadre** (§ 3) : modèle de séquence CDR (Meirieu, Tardif) ; référentiel de sciences de la Fédération Wallonie-Bruxelles (connaître, appliquer, transférer) mis en regard de la taxonomie de Bloom révisée.
- **Assistants** (§ 4.1-4.3) : *Bloom Transformer* (niveaux cognitifs des activités et cohérence avec l'évaluation) ; *CDR-Valse3* (présence et articulation des trois phases) ; *Situations-Problèmes* (activités contextualisées par niveau).
- **« Validation »** (§ 5.1) : Bloom Transformer sur un texte de biodiversité écrit par les auteurs (sept paragraphes, un par niveau) et sur les items TIMSS (enquête internationale sur les acquis en mathématiques et en sciences) analysés par Wasis et al. (2017), comparaison des répartitions par un test du khi-deux ; CDR-Valse3 sur une préparation « idéale » de photosynthèse rédigée par un expert ; Situations-Problèmes jugé par un expert sur un thème (la cellule).
- **Application** (§ 4.4, 5.2-5.3) : une vingtaine de préparations de physique et une dizaine de chimie, déjà validées par les formateurs, soumises aux deux assistants d'analyse.

## Résultats

- Bloom Transformer : répartitions des niveaux sur TIMSS « similaires » à celles de Wasis et al., khi-deux non significatif à 5 % dans les trois disciplines ; les auteurs en tirent « un taux de confiance de 95 % » (§ 5.1.1).
- CDR-Valse3 : phases identifiées comme l'expert (30 / 45 / 25 %), mais l'expert relève des manques importants non vus par l'assistant (conceptions peu exploitées, pas d'hypothèses, pas de restructuration, pas de retour à la question initiale) (§ 5.1.2).
- Situations-Problèmes : activités jugées originales et conformes au référentiel ; une imprécision scientifique (le ribosome « produit » les protéines) (§ 5.1.3).
- Préparations des stagiaires (§ 5.2-5.3) : environ 20 % mémorisation, 25 % compréhension, un peu moins de 30 % application, 7 % synthèse, moins de 5 % évaluation ou création ; recontextualisation la moins développée.

## Avis critique

**Apport.** Exemple francophone d'outils proches de ce que le skill de conception pourrait faire (critique automatique d'une séquence selon un gabarit). Le constat que la phase de transfert est la plus faible est utile pour TrameForge. Mais la démarche de validation illustre surtout ce qu'il ne faut pas en conclure.

**Points forts**
- Outils ancrés dans un modèle de séquence et un référentiel explicites.
- Comparaison avec un jugement d'expert qui relève franchement les manques de l'assistant.
- Une erreur scientifique générée est signalée.

**Réserves**
1. **Majeure** — La « validation » de l'étiquetage de Bloom compare des répartitions globales ; un khi-deux non significatif ne montre pas que l'assistant classe bien chaque item, et « 95 % de confiance » ou « marge d'erreur de 5 % » (§ 7) confondent le seuil du test avec une précision. L'accord item par item n'est pas mesuré.
2. **Majeure** — Les autres validations reposent sur un seul document chacune, dont un écrit par les auteurs, et sur un seul expert, remercié comme contributeur.
3. **Importante** — Les résultats sur les préparations sont ceux de l'assistant, sans contrôle humain chiffré ; « la qualité des préparations est confirmée » est circulaire, puisqu'elles avaient été choisies parmi les préparations validées.
4. **Importante** — Le « gain de temps substantiel » annoncé dans le résumé n'est pas mesuré.
5. **Mineure** — Le tableau de correspondance place « synthèse » face à « créer » ; dans la révision de Bloom, « évaluer » et « créer » ont été réordonnés, ce qui n'est pas discuté.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| L'assistant étiquette correctement les niveaux de Bloom | D | Répartitions globales seulement, test mal interprété |
| L'assistant repère les phases d'une séquence | C | Un document de référence, accord partiel avec l'expert |
| La recontextualisation est la phase la plus faible des préparations | D | Analyse par l'assistant, non contrôlée |

**Transférabilité** : moyenne. Formation d'enseignants du secondaire, pas cours d'ingénieurs ; mais la question (critique automatique d'une séquence) est celle du skill de conception.

**Pour conclure, il faudrait** faire classer par deux enseignants et par l'assistant, une à une, les activités d'une dizaine de séances de mécanique, et mesurer l'accord (kappa) plutôt que comparer des pourcentages globaux.

## Pour Forge

- **skill de conception** : pas d'étiquette de Bloom par activité présentée comme fiable (niveau C, avec [larsen2022](../M_alignment/larsen2022.md) et [kolagar2025](../M_alignment/kolagar2025.md)) ; la décision b3 de la 0.4 (pas de niveau cognitif dans la trame) va dans ce sens. Critique automatique selon un gabarit, comme signal (niveau D ; voir [grossmann2025](grossmann2025.md) pour la variabilité).
- **TrameForge** : vérifier qu'une phase de transfert est prévue en fin de séquence (niveau D) ; rejoint l'application dans Merrill ([merrill2002](../N_strategies/merrill2002.md)).
- Contenu généré : erreur scientifique ponctuelle, comme dans [pardos2024](pardos2024.md).
