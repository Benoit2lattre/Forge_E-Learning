---
cle: wyse2020b
reference: "Wyse, A. E. (2020). A critical look into the Beuk standard-setting method. Educational Measurement: Issues and Practice, 39(1), 52-60."
doi: 10.1111/emip.12317
axe: [P2]
type_etude: analyse de 17 réunions de fixation du seuil (137 juges) avec recueil de poids d'importance, comparaison de trois calculs du seuil
public: examens de certification en imagerie médicale, radiologie interventionnelle et radiothérapie
lecture: texte complet, 09/12/2026
regles:
  - outil: DiagForge
    regle: "pour un seuil de Beuk avec l'enseignant seul, demander l'importance relative de ses deux valeurs idéales (seuil en pourcentage, taux de réussite) sous forme de poids sommant à 100, et prendre le rapport des poids comme pente de la droite, l'écart-type entre juges n'existant pas ; afficher ce choix avec le seuil"
    niveau: C
    transferabilite: moyenne
    note: "les juges donnent presque toujours plus de poids au seuil en pourcentage qu'au taux de réussite (pente supérieure à 1)"
---

# La pente de la méthode de Beuk ne reflète pas l'avis des juges (Wyse, 2020)

Wyse, A. E. (2020). A critical look into the Beuk standard-setting method. *Educational Measurement: Issues and Practice*, 39(1), 52-60. [DOI](https://doi.org/10.1111/emip.12317)

**En une phrase.** Dans la méthode de Beuk, la pente de la droite, rapport des écarts-types des avis des juges, est censée dire si le jury tient davantage au seuil en pourcentage ou au taux de réussite ; interrogés directement, les juges donnent presque tous plus d'importance au seuil en pourcentage, ce que la pente ne montre pas dans 4 réunions sur 17.

## La source

| | |
| --- | --- |
| **Équipe** | Wyse, psychométricien (Renaissance Learning ; données d'un organisme de certification). |
| **Nature** | Professionnelle ; auteur de plusieurs travaux sur Hofstee et Beuk. |
| **Support** | *Educational Measurement: Issues and Practice* (Wiley, revue du National Council on Measurement in Education). |
| **Audience** | 2 citations (OpenAlex, 09/12/2026). |
| **Reproductibilité** | Moyenne : formules publiées (équations 1 et 2, p. 53-54), données des réunions résumées (tableaux 1 et 2) ; distributions des scores non publiées. |

## Ce que fait l'étude

- **Méthode de Beuk** (p. 53) : chaque juge donne un seuil idéal en pourcentage et un taux de réussite idéal ; la droite passe par leurs moyennes, avec pour pente le rapport des écarts-types des deux séries d'avis ; le seuil est le point où la droite coupe la courbe des taux de réussite observés.
- **Données** (p. 54-55, tableau 1) : 17 réunions de certification, 4 à 18 juges chacune, examens de 75 à 360 questions ; 15 réunions autonomes, 2 après une méthode d'Angoff.
- **Poids d'importance** (p. 54) : chaque juge répartit 100 points entre ses deux avis (par exemple 60/40).
- **Deux calculs alternatifs** : pente égale au rapport des poids moyens ; ou seuil minimisant la somme pondérée des écarts aux deux avis ramenés sur l'échelle des scores (équation 2, sans droite).

## Résultats

- La pente de Beuk est inférieure à 1 (jury tourné vers le taux de réussite) dans 4 réunions sur 17 ; le rapport des poids est supérieur à 1 dans les 17 (p. 56).
- Sur 137 juges, 7 donnent plus de poids au taux de réussite, 24 des poids égaux (p. 56).
- Avec le rapport des poids comme pente, les seuils changent peu : au plus 1,9 point (tableau 2, p. 56).
- Avec l'équation 2, l'écart dépasse 3 points dans 10 réunions et 5 points dans 4, le seuil étant presque toujours plus haut (p. 56).
- L'écart est grand quand le point des deux avis idéaux est loin de la courbe des résultats (discussion, p. 57).

## Avis critique

**Apport.** Pour l'enseignant seul, la pente de Beuk ne peut pas venir de la dispersion d'un jury ; l'article fournit la donnée qui la remplace : l'importance que l'enseignant donne à chacune de ses deux valeurs.

**Réserves**
1. **Importante** — Jurys de certification, examens longs, avis recueillis après une présentation des résultats habituels.
2. **Importante** — L'équation 2 ne fait que pondérer deux points : elle tend vers le seuil idéal dès que son poids domine, ce qui explique des seuils plus hauts.
3. **Mineure** — Aucun critère ne dit quel calcul est le bon ; l'article montre une incohérence, pas une meilleure méthode.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| La pente de Beuk ne correspond pas toujours à l'importance déclarée par les juges | C | 17 réunions d'un organisme |
| Les juges tiennent davantage au seuil en pourcentage qu'au taux de réussite | C | 137 juges, contexte de certification |
| Remplacer la pente par le rapport des poids change peu le seuil | C | Écart d'au plus 1,9 point sur 17 réunions |

**Transférabilité** : moyenne : la question posée aux juges se pose telle quelle à l'enseignant.

**Pour conclure, il faudrait** recueillir auprès de l'enseignant ses deux valeurs idéales et leurs poids sur plusieurs examens, et comparer le seuil de Beuk ainsi calculé au seuil finalement retenu.

## Pour Forge

- **DiagForge** : pente de Beuk tirée des poids d'importance donnés par l'enseignant (niveau C).
- Renvois : [Wyse et Babcock (2017)](wyse2017.md) ; [Wyse (2020)](wyse2020.md) ; [De Gruijter (1985)](degruijter1985.md), dont le modèle demande aussi laquelle des deux valeurs l'enseignant tient le plus fermement.
