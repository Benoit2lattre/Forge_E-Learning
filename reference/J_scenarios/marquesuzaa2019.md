---
cle: marquesuzaa2019
reference: "Etcheverry, P., Marquesuzaà, C., Lopistéguy, P., Dagorret, P., Nodenot, T., & Toribio Fontenla, M. (2019). Une plateforme et des modèles pour la scénarisation coopérative de modules pédagogiques. Médiations et médiatisations, 2, 156-175."
doi: 10.52358/mm.vi2.81
axe: [J3, L1]
type_etude: "retour d'expérience de conception (formation diplômante en ligne) et rapport de conception d'une plateforme, sans évaluation auprès d'utilisateurs"
public: "diplôme universitaire à distance en administration des systèmes et réseaux (adultes d'Amérique latine) ; 18 enseignants de cinq pays, un ingénieur pédagogique"
lecture: "texte complet, 02/12/2026 ; couche texte du PDF brouillée par l'éditorial du numéro superposé à chaque page, passages lus avec difficulté"
regles:
  - outil: TrameForge
    regle: "faire correspondre explicitement la structure de la trame à celle de la plateforme cible (module → sections, séance → activités et ressources Moodle), pour pouvoir produire les squelettes automatiquement"
    niveau: D
    transferabilite: forte
    note: "la mise en ligne manuelle à partir du scénario était jugée fastidieuse ; le modèle de scénario a été calqué sur Moodle pour l'éviter"
  - outil: skill de conception
    regle: "conduire la conception par étapes de questions (cadre et pratiques de l'enseignant, descriptif synthétique des chapitres, scénario détaillé de chaque chapitre), chaque étape débloquant la suivante une fois complète"
    niveau: D
    transferabilite: forte
    note: "démarche de l'ingénieur pédagogique du diplôme (questionnaire de 50 questions puis formulaires commentés), transposée dans la plateforme"
  - outil: TrameForge
    regle: "afficher l'état d'avancement de la conception par étape (complète, en attente de réponse, à valider) quand plusieurs personnes y travaillent"
    niveau: D
    transferabilite: moyenne
    note: "maquette proposée, non évaluée"
---

# Une plateforme de scénarisation coopérative reliée à Moodle (Etcheverry et al., 2019)

Etcheverry, P., Marquesuzaà, C., Lopistéguy, P., Dagorret, P., Nodenot, T., & Toribio Fontenla, M. (2019). Une plateforme et des modèles pour la scénarisation coopérative de modules pédagogiques. *Médiations et médiatisations*, 2, 156-175. [DOI](https://doi.org/10.52358/mm.vi2.81)

**En une phrase.** À partir de la conception d'un diplôme en ligne (11 modules, 18 enseignants de cinq pays, 10 mois), une équipe d'informaticiens propose un modèle de scénario calqué sur Moodle, un modèle de démarche de scénarisation par étapes de questions, et une plateforme qui permet à un ingénieur pédagogique et des enseignants de concevoir ensemble puis d'exporter vers Moodle.

## La source

| | |
| --- | --- |
| **Équipe** | Laboratoire d'informatique de l'Université de Pau et des Pays de l'Adour (IUT de Bayonne). |
| **Nature** | Académique ; les auteurs décrivent leur propre expérience et leur propre plateforme. |
| **Support** | *Médiations et médiatisations* (Université TÉLUQ), numéro issu du colloque CIRTA 2018. |
| **Audience** | 1 citation (OpenAlex, 02/12/2026). |
| **Reproductibilité** | Moyenne pour les modèles (diagrammes de classes, interfaces) ; nulle pour l'évaluation, absente. |

**Référence.** Le plan de téléchargement place Marquesuzaà en premier auteur ; l'article et l'éditorial du numéro donnent Etcheverry en premier. La clé `marquesuzaa2019` est gardée jusqu'à la normalisation des clés.

## Ce que fait l'étude

- **Expérience** (p. 158-160) : diplôme universitaire à distance en espagnol ; 11 modules de 30 à 60 h de travail étudiant (500 h au total) ; démarche de l'ingénieur pédagogique en trois étapes : questionnaire de 50 questions sur les pratiques de l'enseignant, descriptif synthétique (public, prérequis, compétences, évaluation, liste de chapitres), scénario détaillé (activités, ressources, livraison) ; échanges par fichiers Word et Excel et courriels.
- **Défauts constatés** (p. 160-161) : versions de documents difficiles à gérer, formulaires peu adaptables, mise en ligne manuelle longue.
- **État de l'art** (p. 161-163) : modèles de scénario jugés trop riches pour le délai ; standards (SCORM, IMS-LD) et outils (Scenari, LAMS) ; ADDIE préféré à SAM pour son caractère structurant.
- **Modèles** (p. 164-167) : scénario = module → chapitres (sections Moodle) → séances → activités et ressources ; démarche = étapes contenant des questions générales, de séquence et de séance ; démarches construites de façon descendante, ascendante ou mixte à partir d'une banque de questions.
- **Plateforme** (p. 167-171) : l'ingénieur crée la démarche, sollicite l'enseignant, valide les réponses ; une étape remplie à 100 % débloque la suivante ; tableau de bord d'avancement ; export vers Moodle.

## Résultats

Aucune évaluation d'usage n'est rapportée : la démarche manuelle a permis de mettre en ligne les 11 modules entre 2015 et 2017 ; la plateforme est décrite et maquettée. Limites reconnues : les ressources pédagogiques de chaque activité ne sont pas encore spécifiables ; les rôles (auteur, médiatiseur…) ne sont pas modélisés.

## Avis critique

**Apport.** Exemple concret de ce que vise TrameForge : une structure de scénario qui correspond à celle de Moodle pour produire les squelettes, et une démarche de conception par questions qui ressemble au dialogue du skill de conception. Le constat de départ (fichiers échangés, mise en ligne manuelle) est celui de l'auteur de Forge.

**Points forts**
- Cas réel d'ampleur (11 modules, 18 enseignants, plusieurs pays).
- Choix pragmatique d'un modèle simple et opérationnalisable plutôt qu'un modèle riche.
- Modèles décrits (diagrammes de classes).

**Réserves**
1. **Majeure** — Aucune évaluation de la plateforme ni des scénarios produits ; tout est intention ou maquette.
2. **Importante** — La couche texte du PDF est mêlée à l'éditorial du numéro : certains passages (figures, diagrammes) n'ont pas pu être lus en détail.
3. **Mineure** — Ordre des auteurs différent dans le plan de téléchargement (voir plus haut).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Un modèle calqué sur le LMS facilite la mise en ligne | D | Raisonnement de conception, non mesuré |
| Une démarche par étapes de questions structure la coopération | D | Démarche employée une fois, plateforme non évaluée |

**Transférabilité** : forte pour l'architecture (Moodle, enseignants et ingénieur) ; preuve nulle.

**Pour conclure, il faudrait** mesurer le temps de mise en ligne d'un module et le nombre d'allers-retours avec et sans la plateforme, sur deux modules comparables.

## Pour Forge

- **TrameForge** : correspondance trame ↔ structure Moodle pour produire les squelettes ; état d'avancement par étape (niveau D). Voir l'axe J ([vanderaalst2011](vanderaalst2011.md) pour les modèles exécutables).
- **skill de conception** : démarche par étapes de questions qui se débloquent (niveau D), cohérente avec le dialogue décidé pour la 0.4 (cadre, public, objectifs, évaluations, impasses, séquence).
- ADDIE comme liste d'étapes : [stefaniak2020](../L_demarches/stefaniak2020.md).
