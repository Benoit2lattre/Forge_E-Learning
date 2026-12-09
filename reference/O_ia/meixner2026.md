---
cle: meixner2026
reference: "Meixner, B., Tristram, C., Schranner, M., Kenner, A., Serwe-Pandrick, E., Sperlich, B., & Düking, P. (2026). A comparison of lessons planned by different publicly available large language models in the context of physical education: an expert survey. Frontiers in Education, 11, 1765699."
doi: 10.3389/feduc.2026.1765699
axe: [O1]
type_etude: "enquête d'experts : un plan de séance généré par chacun de trois modèles (GPT-4o, Claude Sonnet 3, Gemini Advanced) avec la même consigne, noté par 16 experts sur 28 critères (échelle 1-5)"
public: séance de 90 min sur le tir en course (layup) en basket pour des étudiants en sciences du sport ; experts enseignants du supérieur et du secondaire (Allemagne)
lecture: texte complet, 26/11/2026
regles:
  - outil: skill de conception
    regle: "ne pas faire du choix du modèle de langage un réglage important du skill : soigner plutôt la consigne (contexte, prérequis, matériel, durée, format) et la relecture"
    niveau: C
    transferabilite: moyenne
    note: "aucune différence entre les trois modèles sur 26 critères sur 28 ; mais un seul plan par modèle et accord entre experts très faible (Fleiss 0,09-0,15)"
  - outil: skill de conception
    regle: "ne jamais reprendre telles quelles les références bibliographiques proposées par le modèle : vérifier leur existence (DOI, catalogue) avant de les citer"
    niveau: C
    transferabilite: forte
    note: "critères « littérature existante » et « pertinence des sources » notés bas pour deux modèles sur trois"
---

# Trois modèles de langage pour préparer une séance d'éducation physique et sportive (EPS) : une enquête d'experts (Meixner et al., 2026)

Meixner, B., Tristram, C., Schranner, M., Kenner, A., Serwe-Pandrick, E., Sperlich, B., & Düking, P. (2026). A comparison of lessons planned by different publicly available large language models in the context of physical education: an expert survey. *Frontiers in Education*, 11, 1765699. [DOI](https://doi.org/10.3389/feduc.2026.1765699)

**En une phrase.** Avec une même consigne détaillée, GPT-4o, Claude et Gemini produisent chacun une séance de basket jugée « acceptable » (médiane 3 sur 5 pour 64 notes sur 84) et ne diffèrent presque pas (2 critères sur 28), mais l'étude ne repose que sur trois plans et sur des experts qui s'accordent très peu.

## La source

| | |
| --- | --- |
| **Équipe** | Sciences du sport, universités d'Erlangen-Nuremberg, de Wurtzbourg et TU Braunschweig ; une enseignante d'école spécialisée. |
| **Nature** | Académique ; pas de conflit d'intérêts ; publication financée par Projekt DEAL. |
| **Support** | *Frontiers in Education*, accès ouvert. |
| **Audience** | 3 citations (OpenAlex, 26/11/2026). |
| **Reproductibilité** | Bonne pour la démarche : consigne publiée, questionnaire en annexe, date de génération (15/05/2024) ; données « disponibles sur demande » ; les modèles ont changé depuis. Les chiffres se vérifient sur les tableaux 1 et 2. |

## Ce que fait l'étude

- **Consigne** (p. 3) : rôle d'enseignant d'université, séance de 90 min, 20 étudiants, objectifs (réaliser le layup, se donner un retour entre pairs, connaître les critères de réussite et les erreurs fréquentes), prérequis (dribble, passe), matériel (8 paniers, 20 ballons), format tableau, échauffement, retour au calme, réflexion, sources scientifiques. Une génération par modèle, sans échange.
- **Critères** (p. 2-3) : 28 critères construits par les auteurs (objectifs, activités, exercices et descriptions, supports, structure, méthodes, sécurité, inclusion, temps, réflexion, faisabilité, temps d'adaptation, littérature) ; testés sur 5 personnes, sans validation formelle.
- **Experts** (p. 3) : 16 enseignants ou formateurs recrutés par les réseaux des auteurs ; échelle 1-5 ; tests de Skillings-Mack puis Wilcoxon avec correction de Holm par critère.

## Résultats

- Médiane « acceptable » (3) pour 64 des 84 combinaisons critère × modèle ; résumé (tableau 1, p. 4-5) : sous 3, 4 critères pour Claude, 2 pour Gemini, 0 pour GPT-4o ; au-dessus de 3 : 1, 3 et 10.
- Différences globales sur 2 critères : description des exercices (Claude plus bas, p = 0,001) et niveau de détail (GPT-4o au-dessus de Claude, p = 0,005) ; différences par paires sur les supports, l'aide visuelle et la littérature (GPT-4o mieux noté).
- Accord entre experts (p. 5) : Gwet AC2 = 0,04 ; Fleiss κ de 0,09 à 0,15 ; même catégorie 29 %, à une catégorie près 74 %.

## Avis critique

**Apport.** Un repère simple : avec une consigne riche en contexte, les trois modèles grand public donnent un premier jet « acceptable » qui demande la relecture d'un enseignant, et le choix du modèle compte peu par rapport à la consigne et à la relecture.

**Points forts**
- Consigne détaillée et publiée, identique pour les trois modèles.
- Experts nombreux pour ce type d'étude (16), questionnaire disponible.
- Limites honnêtement discutées (modèles non stationnaires, absence d'interaction, grille non validée).

**Réserves**
1. **Majeure** — Un seul plan par modèle : la comparaison porte sur trois textes, pas sur trois modèles. Avec la variabilité d'un tirage à l'autre (grossmann2025), l'absence de différence ne dit rien sur les modèles.
2. **Majeure** — Accord entre experts quasi nul une fois le hasard corrigé (κ ≤ 0,15) : les notes reflètent surtout les préférences de chaque expert ; grille construite par les auteurs sans validation ni calibrage.
3. **Importante** — 28 critères testés avec une correction de Holm seulement à l'intérieur de chaque critère ; les deux différences significatives peuvent être fortuites. Les experts ne sont pas dits aveugles au modèle.
4. **Mineure** — Domaine éloigné (habileté motrice en EPS) ; versions de modèles de mai 2024.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Les plans générés sont « acceptables » mais à reprendre | C | Notes d'experts peu concordantes, trois plans |
| Les modèles grand public ne diffèrent guère | D | Un plan par modèle |
| Les sources citées par le modèle sont peu fiables | C | Cohérent avec d'autres travaux sur les références inventées |

**Transférabilité** : moyenne pour le message général (premier jet, relecture, consigne riche) ; faible pour les comparaisons entre modèles, qui datent de 2024.

**Pour conclure, il faudrait** générer une dizaine de plans par modèle pour une même séance de mécanique, les faire noter par des enseignants calibrés sur une grille d'alignement, aveugles au modèle, et estimer la part de variance due au modèle et au tirage.

## Pour Forge

- **Skill de conception** : soigner la consigne et la relecture plutôt que le choix du modèle (niveau C) ; vérifier l'existence des références proposées (niveau C).
- Variabilité d'un tirage à l'autre : [Großmann et al. (2025)](grossmann2025.md) ; consignes structurées : [Hu et al. (2024)](hu2024.md) ; outil à gabarit : [Fan et al. (2024)](fan2024.md).
