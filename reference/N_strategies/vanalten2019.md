---
cle: vanalten2019
reference: "van Alten, D. C. D., Phielix, C., Janssen, J., & Kester, L. (2019). Effects of flipping the classroom on learning outcomes and satisfaction: A meta-analysis. Educational Research Review, 28, 100281."
doi: 10.1016/j.edurev.2019.05.003
axe: [N4]
type_etude: méta-analyse (effets aléatoires, REML, ajustement de Knapp-Hartung) de 114 études comparant classe inversée et classe non inversée, avec méta-régressions par groupes de modérateurs
public: 114 études, 20 318 élèves et étudiants pour les résultats mesurés ; 104 dans le supérieur, 11 dans le secondaire ; 91 en Amérique du Nord ; sciences de la nature (51) et sciences formelles, mathématiques et informatique (40) surtout
lecture: texte complet, 26/11/2026
regles:
  - outil: skill de conception
    regle: "une séquence inversée ne doit pas réduire le temps en présence : garder le même volume de séances, consacré aux exercices"
    niveau: C
    transferabilite: forte
    note: "réduction du temps en présence : g plus faible de 0,26 (p = 0,027, k = 14 contre 97) ; méta-régression entre études"
  - outil: QuizForge
    regle: "ajouter des quiz dans une séquence inversée (avant ou en début de séance) quand le cours habituel n'en avait pas"
    niveau: C
    transferabilite: forte
    note: "ajout de quiz : g plus élevé de 0,19 (p = 0,044, k = 36 contre 78) ; cohérent avec l'effet de test"
  - outil: skill de conception
    regle: "ne pas promettre une meilleure satisfaction des étudiants avec la classe inversée : en moyenne elle ne change pas, et varie fortement d'un cours à l'autre"
    niveau: B
    transferabilite: forte
    note: "satisfaction g = 0,05 [−0,23 ; 0,32], k = 22, I² = 92 %"
  - outil: CapsuleForge
    regle: "garder possible un court exposé en séance (micro-cours) pour reprendre les difficultés repérées dans la capsule : il ne réduit pas l'effet"
    niveau: C
    transferabilite: forte
    note: "exposé en séance dans 53 % des classes inversées ; coefficient 0,03 (p = 0,73) en apprentissage, tendance favorable en satisfaction (0,55, p = 0,09)"
---

# Classe inversée : effets sur l'apprentissage et la satisfaction (van Alten et al., 2019)

van Alten, D. C. D., Phielix, C., Janssen, J., & Kester, L. (2019). Effects of flipping the classroom on learning outcomes and satisfaction: A meta-analysis. *Educational Research Review*, 28, 100281. [DOI](https://doi.org/10.1016/j.edurev.2019.05.003)

**En une phrase.** Sur 114 études, la classe inversée améliore un peu les résultats mesurés (g = 0,36) sans changer la satisfaction (g = 0,05) ; l'effet est plus faible quand on réduit le temps en présence et plus fort quand on ajoute des quiz, mais les modérateurs n'expliquent que 10 % de la variation entre études.

## La source

| | |
| --- | --- |
| **Équipe** | Département des sciences de l'éducation, Utrecht University (D. van Alten, doctorant ; L. Kester, J. Janssen, chercheurs établis en apprentissage et technologie). |
| **Nature** | Académique ; financement non rapporté ; aucune étude des auteurs parmi les études incluses. |
| **Support** | *Educational Research Review* (Elsevier), accès ouvert ; revue de synthèse exigeante sur la méthode. |
| **Audience** | 876 citations (OpenAlex, 26/11/2026) : méta-analyse de référence sur la classe inversée. |
| **Reproductibilité** | Bonne : équation de recherche, critères (tableau 1, p. 6), double codage avec κ moyen 0,77 (p. 6), formules d'effet (Morris, 2008) et listes des études en annexes en ligne ; logiciel R metafor. Les annexes ne sont pas dans le PDF lu. La démarche se refait ; les chiffres se vérifient sur les tableaux 3 à 5. |

## Ce que fait l'étude

- **Définition retenue** (p. 1-2) : les élèves étudient le contenu avant la séance et l'appliquent pendant ; la vidéo n'est pas exigée (en pratique, 110 interventions sur 115 en utilisent une).
- **Recherche** (p. 5) : MEDLINE, PsycINFO, Web of Science, ERIC, Scopus et Google Scholar jusqu'à mai 2016, (flip* OR invert*) AND (class* OR course* OR learning) ; littérature non publiée incluse ; 2 904 notices, tri à deux lecteurs.
- **Critères** (tableau 1, p. 6) : groupe témoin en classe traditionnelle (essai randomisé ou quasi-expérience), résultats mesurés, perçus ou satisfaction ; 54 études exclues faute de statistiques suffisantes.
- **Effets** (p. 6-7) : g de Hedges, de préférence ajusté sur le prétest ; une mesure par étude, prise à la fin de l'intervention.
- **Modérateurs** (p. 3-4, 7) : conception (temps en présence, travaux de groupe, exposé en séance, quiz), contexte (discipline, niveau, durée), qualité (tirage, équivalence des groupes, type de publication), chacun dans un modèle séparé.

## Résultats

Tableau 3 (p. 10) :

| Résultat | k (élèves) | g | IC 95 % | τ² | I² |
| --- | --- | --- | --- | --- | --- |
| Résultats mesurés (examens, tests) | 114 (20 318) | 0,36 | 0,28 à 0,44 | 0,14 | 88 % |
| Apprentissage perçu | 8 (953) | 0,36 | −0,13 à 0,85 | 0,28 | 87 % |
| Satisfaction | 22 (3 501) | 0,05 | −0,23 à 0,32 | 0,33 | 92 % |

- Intervalle de prédiction des résultats mesurés : −0,38 à 1,10 [calcul : 0,36 ± 1,96 √(0,14 + 0,04²)].
- Modèle « conception » (tableau 4, p. 11) : significatif (p = 0,016), il explique 10 % de l'hétérogénéité ; temps en présence réduit −0,26 (p = 0,027) ; quiz ajoutés +0,19 (p = 0,044) ; travaux de groupe +0,09 (p = 0,31) ; exposé en séance +0,03 (p = 0,73).
- Modèle « contexte » non significatif (p = 0,058) ; sciences sociales +0,28 par rapport aux sciences de la nature (p = 0,022) ; sciences formelles −0,04 (p = 0,70).
- Modèle « qualité » non significatif (p = 0,161) ; seules 11 interventions sur 115 tirent au sort les individus, 28 les classes ; 58 comparent à une promotion antérieure (tableau 2, p. 9).
- Biais de publication (p. 8) : entonnoirs, méta-analyse cumulée par précision et corrélation taille d'effet-effectif (r = −0,15, p = 0,49) sans signe fort.
- Enseignants : 41 % en étaient à leur première classe inversée (p. 8).

## Avis critique

**Apport.** La méta-analyse la plus large et la plus soignée sur la classe inversée. Elle donne trois messages de conception utiles : garder le temps en présence, ajouter des quiz, et ne pas attendre de gain de satisfaction. Elle reconnaît que les modérateurs expliquent peu, ce qui limite la portée de ces consignes.

**Points forts**
- Méthode solide : double codage, effets ajustés sur le prétest quand c'est possible, REML (maximum de vraisemblance restreint) et Knapp-Hartung, modérateurs regroupés pour limiter les comparaisons multiples, puissance discutée.
- Séparation des résultats mesurés, perçus et de la satisfaction.
- Limites et biais discutés en détail (Hawthorne, Pygmalion, première mise en œuvre, coûts ; p. 14-15).

**Réserves**
1. **Majeure** — Plans faibles dans l'ensemble : 76 interventions sur 115 sans tirage au sort et la moitié contre une promotion antérieure ; le modèle « qualité » n'est pas significatif, mais sa puissance est limitée. L'effet moyen inclut donc les différences de promotion et d'investissement de l'enseignant.
2. **Majeure** — Les modérateurs de conception sont des comparaisons entre études et n'expliquent que 10 % de l'hétérogénéité ; la règle « ne pas réduire le temps en présence » repose sur 14 études.
3. **Importante** — Hétérogénéité très forte (I² = 88 %) ; l'intervalle de prédiction inclut des effets négatifs.
4. **Importante** — Codage par défaut : une activité non mentionnée est supposée absente, un temps non précisé est supposé égal (p. 6) ; cela affaiblit les modérateurs « quiz » et « temps en présence ».
5. **Mineure** — Recherche arrêtée en mai 2016 : la littérature a beaucoup grandi depuis (voir kapur2022).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| La classe inversée améliore un peu les résultats mesurés | B | 114 études, effet cohérent avec les autres méta-analyses ; plans souvent faibles |
| Elle ne change pas la satisfaction en moyenne | B | k = 22, effet proche de zéro mais puissance faible |
| Réduire le temps en présence diminue l'effet | C | Méta-régression entre études, k = 14 |
| Ajouter des quiz augmente l'effet | C | Méta-régression entre études, cohérente avec l'effet de test |

**Transférabilité** : forte. Majorité d'études dans le supérieur, beaucoup en sciences et en mathématiques ; l'effet en sciences formelles n'est pas différent de celui en sciences de la nature.

**Pour conclure, il faudrait** un essai à l'intérieur d'un même cours : deux groupes de TD tirés au sort, l'un avec quiz QuizForge à la fin de la capsule préalable, l'autre sans, même temps en présence, même examen.

## Pour Forge

- **Skill de conception** : garder le temps en présence (niveau C) ; ne pas promettre de gain de satisfaction (niveau B).
- **QuizForge** : quiz ajoutés dans la séquence inversée (niveau C).
- **CapsuleForge** : micro-cours en séance possible pour reprendre les difficultés (niveau C).
- Même ordre de grandeur en ingénierie : [Lo et Hew (2019)](lo2019.md) ; synthèse de méta-analyses : [Kapur et al. (2022)](kapur2022.md) ; composantes isolées : [Bintz et al. (2024)](bintz2024.md).
