---
cle: schwonke2009
reference: "Schwonke, R., Renkl, A., Krieg, C., Wittwer, J., Aleven, V. et Salden, R. (2009). The worked-example effect: Not an artefact of lousy control conditions. Computers in Human Behavior, 25(2), 258-266."
doi: 10.1016/j.chb.2008.12.011
axe: [D1]
type_etude: deux essais randomisés en laboratoire, système tutoriel intelligent avec ou sans exemples estompés
public: collégiens et lycéens allemands (50 en 8e-9e année, puis 30 en 9e-10e année), géométrie du cercle
lecture: texte complet, 08/11/2026 ; renvois aux pages ajoutés le 08/12/2026
regles:
  - outil: ExoForge
    regle: "ajouter des exemples estompés à des exercices déjà corrigés étape par étape fait gagner du temps sans perte de résultats"
    niveau: C
    transferabilite: moyenne
---

# Exemples estompés dans un tuteur intelligent (Schwonke et al., 2009)

Schwonke, R., Renkl, A., Krieg, C., Wittwer, J., Aleven, V. et Salden, R. (2009). The worked-example effect: Not an artefact of lousy control conditions. *Computers in Human Behavior*, 25(2), 258-266. [DOI](https://doi.org/10.1016/j.chb.2008.12.011)

**En une phrase.** Comparés à la résolution guidée par un système tutoriel intelligent (STI), qui corrige déjà chaque étape, les exemples estompés donnent les mêmes résultats en nettement moins de temps et, dans la seconde expérience, une meilleure compréhension conceptuelle.

## La source

| | |
| --- | --- |
| **Équipe** | Université de Fribourg-en-Brisgau (Schwonke, Renkl, Krieg), IPN de Kiel (Wittwer) et Carnegie Mellon (Aleven, Salden). |
| **Nature** | Académique ; le STI (Cognitive Tutor de géométrie) vient de l'équipe de Carnegie Mellon, l'estompage de l'équipe de Fribourg. |
| **Support** | *Computers in Human Behavior* (Elsevier). |
| **Audience** | 215 citations (OpenAlex, 08/11/2026). |
| **Reproductibilité** | Moyenne : dispositif, tests et grille de codage décrits ; logiciel et données non publiés. La démarche se refait ; les chiffres se vérifient sur les moyennes publiées. |

## Ce que fait l'étude

- **Expérience 1** (p. 259-261) : 50 élèves d'un lycée allemand (22 en 8e année, 28 en 9e ; 14,3 ans en moyenne), 25 par groupe. STI standard (toutes les étapes à faire, retour et indices) contre STI enrichi d'exemples estompés : les quatre premiers problèmes sont des exemples, la part à faire augmente du cinquième au septième. Dans les deux cas, l'élève justifie chaque étape par le principe (saisie ou glossaire). Séance d'environ 90 minutes (p. 261).
- **Mesures** (p. 261) : prétest conceptuel ; transfert procédural (calculs, proche et éloigné, regroupés) ; transfert conceptuel (expliquer, argumenter, marquer des angles et des arcs, sans calcul) ; temps passé dans le STI.
- **Expérience 2** (p. 262-263) : 30 élèves de 9e et 10e année (15 par groupe), même plan, avec des fiches d'aide à l'usage du STI, des séances individuelles et la pensée à voix haute ; auto-explications codées (accord κ = 0,90 sur 10 % des segments).

## Résultats

| | Exemples | STI seul | Test |
| --- | --- | --- | --- |
| **Exp. 1** (p. 261, tableau 1) | | | |
| Transfert conceptuel (%) | 53,6 | 54,2 | t(48) = 0,11, d < 0,01 |
| Transfert procédural (%) | 11,9 | 11,1 | t(48) = 0,22, d = 0,08 |
| Temps d'apprentissage (min) | 30,0 | 35,4 | t(48) = 3,11, p < 0,01 unilatéral, d = 0,88 |
| **Exp. 2** (p. 263, tableau 3) | | | |
| Transfert conceptuel (%) | 60,5 | 50,1 | t(28) = 1,85, p < 0,05 unilatéral, d = 0,73 |
| Transfert procédural (%) | 19,0 | 24,3 | t(28) = 0,61, d = 0,21 |
| Temps d'apprentissage (min) | 30,0 | 39,2 | t(28) = 3,14, p < 0,01 unilatéral, d = 1,17 |

- **Processus** (p. 263-264, tableaux 3 et 4) : avec les exemples, plus d'explications fondées sur les principes et plus de mises en relation entre texte et figure ; avec le STI seul, plus de couples but-opération. Nombre total d'auto-explications identique. Les mises en relation visuelles sont les plus liées au transfert conceptuel (r = 0,53).
- Dans l'expérience 1, une partie des élèves du groupe « exemples » ne comprennent pas le rôle des étapes données et les justifient par « donné » (p. 262).

## Avis critique

**Apport.** Répond à la critique selon laquelle l'avantage des exemples viendrait de témoins faibles (résolution sans aide) : face à un STI qui corrige chaque étape et demande les mêmes justifications, les exemples estompés restent plus efficaces en temps, et peut-être en compréhension.

**Points forts**
- Témoin exigeant : retour, indices et même nombre d'invites de justification (p. 265).
- Seule la présence d'exemples change entre les conditions.
- Mesure des processus dans l'expérience 2, avec un bon accord entre codeurs.

**Réserves**
1. **Importante** — Petits effectifs (25 puis 15 par groupe) ; le gain de compréhension tient à un seul test unilatéral à p < 0,05 dans l'expérience 2 (p. 263). En bilatéral, t(28) = 1,85 donne p ≈ 0,075 [calcul].
2. **Importante** — Transfert procédural très bas dans les deux groupes (11 à 24 % de réussite, tableaux 1 et 3) : un effet plancher peut masquer une différence sur le calcul.
3. **Importante** — Élèves de 14 à 16 ans, géométrie élémentaire, une séance en laboratoire.
4. **Mineure** — Tests unilatéraux pour le temps et le transfert ; l'écart de temps ne s'explique pas par les auto-explications mesurées (p. 264).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Les exemples estompés font gagner du temps sans perte, même avec un STI | C | Deux petits essais concordants, d = 0,88 et 1,17 |
| Ils améliorent la compréhension conceptuelle | C | Une expérience de 30 élèves, test unilatéral |

**Transférabilité** : moyenne. ExoForge corrige déjà chaque étape, comme le STI ; public plus jeune, contenu plus simple.

**Pour conclure, il faudrait** mesurer dans ExoForge le temps et la réussite avec et sans exemples estompés, sur un test de calcul qui ne soit pas au plancher.

## Pour Forge

- **ExoForge** : même avec un retour par étape, les exemples estompés font gagner du temps (niveau C). À nuancer avec Salden et al. (2010), où seul l'estompage adapté améliorait les résultats.
- **ExoForge** : expliquer à l'étudiant le rôle des étapes données (les lire et les justifier, pas les recopier), faute de quoi il se méprend sur l'exercice (p. 262).
