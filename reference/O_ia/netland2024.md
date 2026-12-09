---
cle: netland2024
reference: "Netland, T., von Dzengelevski, O., Tesch, K., & Kwasnitschka, D. (2025). Comparing human-made and AI-generated teaching videos: An experimental study on learning effects. Computers & Education, 224, 105164 (en ligne 2024)."
doi: 10.1016/j.compedu.2024.105164
axe: [O4]
type_etude: "expérience en ligne (MTurk) : 447 participants voient quatre vidéos courtes, deux faites par les enseignants et deux générées par IA (script ChatGPT, avatar de l'enseignant, illustrations générées), dans deux ordres opposés ; expérience déclarée après chaque vidéo et QCM final"
public: 447 adultes américains recrutés sur MTurk (86 % diplômés du supérieur), vidéos de 2 min 30 à 3 min 30 d'un cours de gestion de production (5S, TRIZ, juste-à-temps et Kanban, quantité économique de commande)
lecture: texte complet, 26/11/2026
regles:
  - outil: CapsuleForge
    regle: "une vidéo courte avec avatar et script générés, relue par l'enseignant, peut remplacer une vidéo tournée pour un contenu d'introduction : même apprentissage immédiat, appréciation un peu moindre"
    niveau: C
    transferabilite: moyenne
    note: "score au QCM −0,01 (p = 0,69) ; expérience −0,16 sur 5 (0,23 écart-type) ; public non étudiant, vidéos de 3 min, test immédiat"
  - outil: CapsuleForge
    regle: "garder la relecture par l'enseignant du script et des images générés (hallucinations, images hors sujet), qui reste incluse dans les 3 à 4 h de production d'une vidéo générée"
    niveau: C
    transferabilite: forte
    note: "3 à 4 h par vidéo générée contre 16 à 28 h pour une vidéo tournée et montée, d'après les auteurs"
  - outil: DiagForge
    regle: "dans un essai vidéo générée contre vidéo tournée, mesurer l'apprentissage avec plusieurs questions par vidéo et un test différé, en plus de l'appréciation"
    niveau: D
    transferabilite: forte
    note: "ici 3 QCM par vidéo, test immédiat ; l'appréciation et le score ne sont pas corrélés (r = −0,02)"
---

# Vidéos de cours tournées ou générées par IA : une expérience (Netland et al., 2024)

Netland, T., von Dzengelevski, O., Tesch, K., & Kwasnitschka, D. (2025). Comparing human-made and AI-generated teaching videos: An experimental study on learning effects. *Computers & Education*, 224, 105164 (publié en ligne en 2024). [DOI](https://doi.org/10.1016/j.compedu.2024.105164)

**En une phrase.** Des vidéos de cours de trois minutes générées par IA (script ChatGPT, avatar de l'enseignant, illustrations générées) donnent le même score à un QCM immédiat que les vidéos tournées par les enseignants, pour une appréciation un peu plus basse (−0,16 sur 5) et un temps de production divisé par quatre à six.

## La source

| | |
| --- | --- |
| **Équipe** | Chaire de gestion de production, ETH Zurich (T. Netland) ; les auteurs sont aussi les enseignants des vidéos tournées. |
| **Nature** | Académique ; financement non rapporté dans le texte lu ; hypothèses déposées dans un résumé de congrès (EurOMA 2023) non publié. |
| **Support** | *Computers & Education* (Elsevier). |
| **Audience** | 156 citations (OpenAlex, 26/11/2026). |
| **Reproductibilité** | Bonne : vidéos en ligne (liens YouTube, tableau 1), outils et procédure de génération décrits (annexe A), questionnaire en annexe ; données non publiées. La démarche se refait ; les chiffres se vérifient sur les tableaux 3, 5 et 6. |

## Ce que fait l'étude

- **Vidéos** (§ 3.1) : quatre thèmes, quatre enseignants ; version tournée (fond vert, montage Adobe, 2020) et version générée (2023) : script ChatGPT 3.5, avatar et voix de l'enseignant (Movio/HeyGen) à partir d'une photo, images Midjourney et DALL-E, montage ; présence de l'enseignant à l'écran comparable.
- **Plan** (§ 3.2, figure 1) : condition 1 = tournée, générée, tournée, générée ; condition 2 = l'inverse ; chaque participant voit donc deux vidéos de chaque type, chaque thème est vu tourné par un groupe et généré par l'autre.
- **Mesures** (§ 3.2) : indice d'expérience d'apprentissage (9 items, 1-5) après chaque vidéo ; QCM final de 12 questions (3 par vidéo) ; cinq questions de contrôle de l'attention ; covariables (familiarité, diplôme, « style d'apprentissage », optimisme envers l'IA).
- **Échantillon** (§ 3.3) : 955 inscrits, 447 retenus (213 et 234), 8 $ chacun, 28 min en moyenne ; recrutement de la seconde condition deux semaines après la première.

## Résultats

- Expérience (tableau 5, p. 7) : vidéos générées −0,16 (p < 0,001) sur une moyenne de 4,10, soit 0,23 écart-type ; toutes les vidéos générées sont jugées au-dessus de « neutre ».
- Apprentissage (tableau 6, p. 8) : −0,01 point sur 3 (p = 0,69) ; score moyen 1,24 sur 3 par vidéo ; fortes différences entre thèmes (juste-à-temps −0,72, quantité économique −0,46 par rapport à 5S).
- Expérience et score non corrélés (r = −0,02, tableau 4).
- Robustesse (§ 4.5) : mêmes résultats avec des critères d'attention plus stricts, des effets fixes, le temps de réponse et une correction du biais de méthode.
- Production (§ 3.1) : 3 à 4 h par vidéo générée (jamais plus de 8 h) contre environ 16 à 28 h par vidéo tournée (script 3 h, tournage 1 h, montage 12 à 24 h).

## Avis critique

**Apport.** La seule expérience de taille correcte qui compare directement vidéo tournée et vidéo générée avec avatar de l'enseignant : pour une courte présentation d'introduction, l'apprentissage immédiat est le même et le gain de temps est important. C'est un argument pour une option « vidéo générée » dans CapsuleForge, avec relecture.

**Points forts**
- Même enseignant (réel ou avatar), mêmes thèmes, durée et présence à l'écran comparables.
- Plan croisé qui calibre chaque participant sur les deux types de vidéo.
- Nombreuses analyses de robustesse ; effectif plus que suffisant pour un petit effet.

**Réserves**
1. **Majeure** — Public de travailleurs MTurk, vidéos de trois minutes, test immédiat de trois questions par vidéo : on mesure la rétention immédiate de notions simples, pas l'apprentissage d'étudiants sur un cours. L'absence de différence peut tenir à un test peu sensible (score moyen 41 %).
2. **Importante** — Les deux conditions ont été recrutées à deux semaines d'intervalle, pas tirées au sort en même temps ; comme chaque thème n'est vu dans un format que par un groupe, l'effet du format est en partie confondu avec les différences entre groupes.
3. **Importante** — Les auteurs sont les enseignants des vidéos tournées et ont produit les vidéos générées avec une curation non négligeable ; les vidéos tournées datent de 2020 (conditions Covid).
4. **Mineure** — « Styles d'apprentissage » utilisés comme covariable, notion sans base empirique ; coquille sur un p (« −0,12, p = 0,79 » présenté comme significatif, § 4.2).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Vidéo générée et vidéo tournée donnent le même apprentissage immédiat | C | Une expérience, public non étudiant, test court |
| Les vidéos générées sont un peu moins appréciées | B | Effet petit mais stable, grand échantillon |
| La production est quatre à six fois plus rapide | C | Estimation des auteurs, une équipe |

**Transférabilité** : moyenne. Notions d'introduction en gestion de production, proches d'un premier contact avec une notion de mécanique ; pas de démonstration ni de calcul long, qui sont le cœur de nos capsules.

**Pour conclure, il faudrait** comparer, avec des étudiants de L3 tirés au sort, une capsule de mécanique avec vidéo tournée et la même capsule avec vidéo générée (script relu, avatar de l'enseignant), sur des exercices de transfert passés une semaine après.

## Pour Forge

- **CapsuleForge** : vidéo générée relue comme option pour les contenus d'introduction (niveau C) ; relecture du script et des images (niveau C).
- **DiagForge** : plusieurs questions par vidéo et test différé dans ce type d'essai (niveau D).
- Vidéo interactive et multimédia : fiches des axes E et F ; génération de contenus : [Fan et al. (2024)](fan2024.md).
