---
cle: moons2025
reference: "Moons, F., Vandervieren, E. et Colpaert, J. (2025). Checkbox grading of large-scale mathematics exams with multiple assessors: Field study on assessors' inter-rater reliability, time investment and usage experience. Studies in Educational Evaluation, 85, 101443."
doi: 10.1016/j.stueduc.2024.101443
axe: [P5]
type_etude: étude de terrain sur un examen réel ; dix correcteurs, mêmes 30 copies corrigées sous trois modalités (grille à cases avec ou sans points visibles, barème classique trois mois plus tard)
public: examen de mathématiques de fin de secondaire (commission d'examen flamande, candidats libres), dix correcteurs enseignants de mathématiques expérimentés
lecture: texte complet, 08/12/2026 (article à numéro, pages 1 à 14 du PDF)
regles:
  - outil: DiagForge
    regle: "écrire chaque élément du barème comme une question à réponse oui ou non qu'un correcteur compétent tranche sans ambiguïté, avec ses points et, si possible, une phrase de retour pour l'étudiant"
    niveau: C
    transferabilite: forte
  - outil: DiagForge
    regle: "ne pas masquer les points aux correcteurs par défaut : le masquage n'améliore l'accord que pour des critères très stricts, et les correcteurs le rejettent"
    niveau: C
    transferabilite: moyenne
  - outil: DiagForge
    regle: "quand un élément est ajouté au barème en cours de correction, signaler les copies déjà corrigées qui pourraient être concernées, pour une relecture"
    niveau: D
    transferabilite: forte
    note: "dans l'étude, les copies déjà corrigées ne sont pas reprises (p. 3) ; la règle vient du contexte d'un fichier partagé entre correcteurs"
  - outil: DiagForge
    regle: "garder une grille de correction courte et permettre d'enregistrer les combinaisons d'éléments fréquentes : une grille fine double le temps de correction sans gagner en accord quand le barème classique est déjà clair"
    niveau: C
    transferabilite: moyenne
---

# Corriger avec une grille à cases (Moons et al., 2025)

Moons, F., Vandervieren, E. et Colpaert, J. (2025). Checkbox grading of large-scale mathematics exams with multiple assessors: Field study on assessors' inter-rater reliability, time investment and usage experience. *Studies in Educational Evaluation*, 85, 101443. [DOI](https://doi.org/10.1016/j.stueduc.2024.101443)

**En une phrase.** Sur un vrai examen de mathématiques corrigé par dix correcteurs, une grille de cases à cocher (chaque case est un retour élémentaire associé à des points) donne le même accord entre correcteurs qu'un barème classique bien écrit, mais prend presque deux fois plus de temps ; masquer les points pendant la correction n'aide que pour quelques questions et déplaît aux correcteurs.

## La source

| | |
| --- | --- |
| **Équipe** | Didactique des mathématiques, universités d'Anvers et d'Utrecht ; travail tiré de la thèse du premier auteur (2023). |
| **Nature** | Académique ; bourse doctorale du FWO (Flandre) ; pas de conflit déclaré (p. 13). Les auteurs ont conçu l'outil évalué (extension Moodle). |
| **Support** | *Studies in Educational Evaluation* (Elsevier). Pages citées : celles du PDF de l'article (1 à 14). |
| **Audience** | 5 citations (OpenAlex, 08/12/2026). |
| **Reproductibilité** | Moyenne : examen et grilles en matériel supplémentaire, analyses décrites (p. 7-8) ; données sur demande (p. 13). La démarche se refait ; les chiffres ne se vérifient pas directement. |

## Ce que fait l'étude

- **Grille à cases** (p. 3) : pour chaque exercice, une liste de cases (« atomiques » : chacune tranchée sans ambiguïté par oui ou non) qui portent un retour et, au besoin, des points ajoutés, retirés ou un plafond ; des dépendances imposent un ordre de lecture ; un correcteur peut ajouter une case, que les concepteurs peuvent ensuite doter de points (les copies déjà notées ne sont pas reprises).
- **Examen** (p. 5-6) : partie papier (54 % de la note, 10 exercices) d'un examen de mathématiques avancées de fin de secondaire ; barèmes classiques écrits par trois concepteurs, puis traduits en grilles donnant exactement la même note.
- **Plan** (p. 6-7) : 30 copies tirées au sort parmi les 60 (après retrait des copies presque blanches) ; les dix correcteurs corrigent toutes les 30 copies avec la grille, points visibles pour la moitié des exercices et masqués pour l'autre (ordre tiré au sort), puis, trois mois plus tard, avec le barème classique.
- **Mesures** (p. 7-8) : accord entre correcteurs (kappa par case ; alpha de Krippendorff sur les notes), temps chronométré par copie, questionnaire d'acceptation et cases ajoutées.

## Résultats

- **Points visibles contre masqués** (p. 8, 10-11) : pas de différence pour l'examen entier (kappa 0,698 contre 0,722, p = 0,22) ni pour 6 exercices sur 10 ; le masquage améliore l'accord pour 3 exercices dont les critères étaient très stricts, la visibilité pour 1 exercice au barème complexe.
- **Grille contre barème classique** (tableau 3, p. 8) : accord voisin (alpha 0,882 contre 0,893 pour l'examen entier), la plupart des valeurs au-dessus de 0,8 ; seul l'exercice 3 est meilleur avec le barème classique.
- **Temps** (p. 9, 11) : 4,19 heures contre 2,28 heures pour les 30 copies (Wilcoxon, p = 0,002), soit 8,4 contre 4,6 minutes par copie ; pas de différence entre points visibles et masqués.
- **Cases ajoutées** (tableau 4, p. 10) : 102 [décompte] ; 39 % justifient le choix de cocher ou non, 29 % notent une erreur de notation, 13 % une hésitation ; 3 % seulement portent sur une méthode imprévue.
- **Avis** (p. 10-12) : grille jugée utile et facile ; points masqués rejetés (« sans repère »), les correcteurs se servant de la note pour vérifier leur correction.

## Avis critique

**Apport.** L'étude compare des modes de correction sur un vrai examen, avec les mêmes copies et les mêmes correcteurs. Elle donne un résultat utile pour qui conçoit un fichier de correction : la finesse de la grille ne rend pas la correction plus fiable quand le barème est déjà clair ; son intérêt est le retour à l'étudiant et la trace de ce qui a été vu.

**Points forts**
- Terrain réel, mêmes copies sous toutes les conditions.
- Tirage au sort de l'ordre points visibles ou masqués.
- Mesure objective du temps, et analyse des cases ajoutées.

**Réserves**
1. **Importante** — Dix correcteurs et trente copies : les intervalles de confiance sont larges (par exemple 0,11 à 1,00 pour un exercice, tableau 3, p. 8).
2. **Importante** — Ordre non contrebalancé entre grille et barème classique (p. 7) : la seconde correction, trois mois après, peut bénéficier de la première.
3. **Importante** — Correcteurs qui ne connaissent pas les candidats et exercices surtout procéduraux (p. 12) ; les auteurs jugent la méthode trop coûteuse à préparer pour un contrôle de classe ordinaire (p. 12).
4. **Mineure** — Temps sous-estimé (relectures non chronométrées), de la même façon dans toutes les conditions (p. 7).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Une grille à cases n'améliore pas l'accord par rapport à un barème classique clair | C | Une étude de terrain, petits effectifs |
| Elle prend environ deux fois plus de temps | C | Mesure directe, une seule étude |
| Masquer les points n'aide que pour des critères très stricts | C | 3 exercices sur 10, explication proposée après coup |

**Transférabilité** : forte pour la règle « une case = une question oui ou non » et pour le partage du barème entre correcteurs ; moyenne pour les chiffres de temps et d'accord, obtenus en fin de secondaire.

**Pour conclure, il faudrait** corriger un même lot de copies d'un écrit de mécanique avec le fichier de correction habituel (éléments à 0, 50 ou 100 %) et avec une version plus fine, par deux correcteurs, et comparer accord, temps et usage du retour par les étudiants.

## Pour Forge

- **DiagForge** : éléments du barème formulés comme des questions oui ou non, avec retour (niveau C).
- **DiagForge** : points visibles par défaut (niveau C).
- **DiagForge** : copies déjà corrigées signalées quand un élément est ajouté (niveau D).
- **DiagForge** : grille courte et combinaisons enregistrées (niveau C).
- Renvois : [Kane et Case (2004)](kane2004.md) pour les poids ; [Tavakol et Doody (2015)](tavakol2015.md) pour l'analyse des éléments avant publication.
