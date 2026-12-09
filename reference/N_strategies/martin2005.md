---
cle: martin2005
reference: "Martin, F., Klein, J. D., & Sullivan, H. J. (2005). Effects of instructional events in computer-based instruction. In Proceedings of the Association for Educational Communications and Technology (AECT) Annual Meeting (pp. 631-638). ERIC ED484984."
doi: ""
axe: [N2]
type_etude: essai randomisé par classe (18 sections, tirage dans trois blocs de niveau), six versions d'une leçon en ligne obtenues en retirant un événement de Gagné à la fois ; actes de congrès
public: 256 étudiants de 1re et 2e année de licence (cours d'initiation à l'informatique, filières éducation, communication, journalisme…), Arizona State University
lecture: texte complet (actes AECT, ERIC ED484984), 26/11/2026
regles:
  - outil: CapsuleForge
    regle: "ne jamais publier une capsule sans questions d'entraînement avec retour, alignées sur l'évaluation : c'est l'événement de Gagné dont le retrait fait chuter le score"
    niveau: C
    transferabilite: moyenne
    note: "17,61 contre 14,98 sur 20 (d ≈ 1,1 [calcul]) ; analyse au niveau de l'étudiant alors que le tirage est par classe ; QCM identiques au prétest"
  - outil: skill de conception
    regle: "garder objectifs, exemples et synthèse finale dans le gabarit (coût faible, appréciés), sans attendre de gain de score de chacun pris isolément quand l'entraînement est présent"
    niveau: C
    transferabilite: moyenne
    note: "retirer un seul de ces trois événements ne change pas le score (17,16 à 17,36 contre 17,61, non significatif) ; puissance limitée et plafond"
  - outil: DiagForge
    regle: "dans le questionnaire de fin de capsule, ne pas interpréter la satisfaction sur les objectifs comme un indice de leur présence : les étudiants ne remarquent pas leur absence"
    niveau: D
    transferabilite: moyenne
---

# Quels événements de Gagné comptent dans une leçon en ligne (Martin et al., 2005)

Martin, F., Klein, J. D., & Sullivan, H. J. (2005). Effects of instructional events in computer-based instruction. *Proceedings of the AECT Annual Meeting*, 631-638. ERIC ED484984. Pas de DOI.

**En une phrase.** Dans une leçon en ligne d'une heure sur le fonctionnement d'un ordinateur, retirer l'entraînement avec retour fait perdre environ 2,6 points sur 20 au post-test, alors que retirer les objectifs, les exemples ou la synthèse, un à la fois, ne change pas le score ; l'entraînement améliore aussi l'opinion des étudiants sur la leçon.

## La source

| | |
| --- | --- |
| **Équipe** | Arizona State University (technologie éducative) ; F. Martin alors doctorante, J. D. Klein et H. J. Sullivan, chercheurs établis en conception pédagogique. |
| **Nature** | Académique ; financement non rapporté ; les auteurs écrivent qu'ils attendaient l'effet de l'entraînement « en partie à cause de [leurs] propres convictions » (p. 633). |
| **Support** | Actes du congrès annuel de l'AECT 2005, diffusés par ERIC ; relecture légère. Chercher s'il existe une version publiée en revue. |
| **Audience** | Non disponible dans OpenAlex (pas de DOI). |
| **Reproductibilité** | Faible : leçon, questions et questionnaire non publiés ; effectifs par groupe non donnés ; pas de données. La démarche (retrait d'un événement à la fois) se refait facilement ; les chiffres ne se vérifient que sur les moyennes du tableau 1 (p. 634). |

## Ce que fait l'étude

- **Participants** (p. 633) : 256 étudiants de 18 sections d'un cours d'initiation à l'informatique ; contenu obligatoire du cours, post-test compté dans la note.
- **Leçon** (p. 633) : leçon web « entrée, traitement, stockage, sortie » (IPSO), environ une heure à son rythme, en salle informatique, en 6e semaine.
- **Six versions** (p. 633) : complète (information + objectifs + entraînement avec retour + exemples + synthèse), sans objectifs, sans exemples, sans entraînement, sans synthèse, information seule.
- **Tirage** (p. 634) : classes réparties en trois blocs de niveau selon le prétest, une classe de chaque bloc tirée au sort pour chaque version.
- **Mesures** (p. 634) : prétest et post-test identiques (20 QCM à quatre choix, trois semaines d'écart, sans correction du prétest) ; questionnaire d'opinion de 12 items (0 à 4) et deux questions ouvertes. ANOVA puis Scheffé, seuil 0,01.

## Résultats

Tableau 1 (p. 634-635), post-test sur 20 :

| Version | Moyenne | Écart-type |
| --- | --- | --- |
| Complète | 17,61 | 1,99 |
| Sans objectifs | 17,36 | 1,75 |
| Sans exemples | 17,16 | 2,34 |
| Sans synthèse | 17,17 | 2,76 |
| Sans entraînement | 14,98 | 2,66 |
| Information seule | 14,73 | 3,21 |

- F(5, 250) = 11,69, p < 0,01 ; les quatre versions avec entraînement dépassent les deux versions sans, et ne diffèrent pas entre elles (p. 635).
- Écart complète contre sans entraînement : d ≈ 1,1 [calcul : (17,61 − 14,98) / 2,35, écart-type commun des deux groupes].
- Prétest moyen 8,68 sur 20 (43 %), sans différence entre groupes (p. 634) ; post-test moyen 16,44, soit 82 % [calcul].
- Opinion (tableaux 2 et 3, p. 635-636) : différences sur 11 items sur 12 ; information seule la moins appréciée (21 comparaisons défavorables), sans entraînement ensuite (10) ; la version sans objectifs reçoit les meilleures notes, y compris sur « les buts étaient clairs ». Les étudiants citent d'abord la synthèse (63), l'entraînement (59) et les exemples (37) comme ce qu'ils ont préféré.

## Avis critique

**Apport.** Un dispositif simple et lisible : on part d'une leçon complète selon Gagné et on retire un événement à la fois. Le message pour un gabarit de capsule est net : l'entraînement avec retour est l'élément qu'on ne peut pas enlever ; les autres événements, pris un par un, ne changent pas le score quand l'entraînement est là.

**Points forts**
- Contenu réel du cours, post-test compté dans la note (étudiants motivés).
- Six versions qui ne diffèrent que par le matériel, même procédure (p. 634).
- Prétest pour équilibrer les blocs de classes.

**Réserves**
1. **Majeure** — Tirage au sort par classe (18 classes, 3 par version), mais analyse au niveau de l'étudiant (ddl = 250) : les écarts entre classes sont comptés comme des effets de la version, la significativité est surestimée.
2. **Majeure** — Post-test identique au prétest et, très probablement, proche des questions d'entraînement (« aligné », p. 636-637) : l'effet de l'entraînement peut refléter la répétition des mêmes items plutôt qu'un apprentissage durable. Test immédiat, mémorisation factuelle seulement.
3. **Importante** — Plafond : 17,2 à 17,6 sur 20 dans les quatre versions avec entraînement ; l'absence d'effet des objectifs, exemples et synthèse peut venir d'un test trop facile et de la puissance (environ 43 étudiants par version [calcul], effectifs non donnés). Absence de preuve n'est pas preuve d'absence.
4. **Importante** — Le temps passé n'est pas mesuré : la version avec entraînement dure sans doute plus longtemps, ce qui confond entraînement et temps d'étude.
5. **Mineure** — Actes de congrès, peu de détails sur les exemples (images surtout) et sur la forme du retour ; effectifs par groupe absents ; MANOVA puis 11 ANOVA univariées sur des items de Likert.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Retirer l'entraînement avec retour fait baisser le score | C | Effet grand mais analyse au mauvais niveau, test aligné et immédiat, temps non contrôlé |
| Retirer objectifs, exemples ou synthèse un à un ne change pas le score | C | Résultat nul avec plafond et puissance limitée |
| Les étudiants ne remarquent pas l'absence d'objectifs | D | Items d'opinion, une seule étude |

**Transférabilité** : moyenne. Étudiants de premier cycle, contenu factuel simple, une heure ; nos contenus de mécanique sont procéduraux et conceptuels, mais le rôle central de l'entraînement avec retour est cohérent avec les fiches de l'axe A (tests et rétroaction).

**Pour conclure, il faudrait** comparer dans CapsuleForge une capsule avec et sans questions d'entraînement intégrées, à temps égal (la version sans entraînement relit un résumé pendant le même temps), avec un test de transfert différé qui n'utilise pas les mêmes items, en tirant au sort les étudiants et non les groupes de TD.

## Pour Forge

- **CapsuleForge** : questions d'entraînement avec retour obligatoires dans chaque capsule (niveau C).
- **Skill de conception** : garder objectifs, exemples et synthèse dans le gabarit, sans leur attribuer de gain mesuré (niveau C).
- **DiagForge** : ne pas lire la satisfaction sur les objectifs comme une preuve de leur présence (niveau D).
- Cadre plus large que les neuf événements : [Merrill (2002)](merrill2002.md) ; voir aussi les fiches de l'axe A sur l'effet de test et la rétroaction.
