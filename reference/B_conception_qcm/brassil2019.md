---
cle: brassil2019
reference: "Brassil, C. E. et Couch, B. A. (2019). Multiple-true-false questions reveal more thoroughly the complexity of student thinking than multiple-choice questions: A Bayesian item response model comparison. International Journal of STEM Education, 6, article 16."
doi: 10.1186/s40594-019-0169-0
axe: [B3]
type_etude: essai croisé dans quatre examens (36 questions posées en QCM ou en vrai/faux multiples), modèle bayésien de réponse aux items
public: 194 étudiants d'un cours d'introduction à la biologie (États-Unis)
lecture: texte complet, 08/11/2026 ; renvois aux pages ajoutés le 08/12/2026
regles:
  - outil: QuizForge
    regle: "pour un diagnostic formatif, préférer le vrai/faux multiple (chaque affirmation jugée séparément) au QCM à réponse unique"
    niveau: C
    transferabilite: forte
  - outil: QuizForge
    regle: "ne pas lire un QCM réussi comme une maîtrise complète : une partie des étudiants qui ont la bonne réponse acceptent aussi un leurre"
    niveau: C
    transferabilite: forte
---

# Vrai/faux multiples contre QCM (Brassil et Couch, 2019)

Brassil, C. E. et Couch, B. A. (2019). Multiple-true-false questions reveal more thoroughly the complexity of student thinking than multiple-choice questions: A Bayesian item response model comparison. *International Journal of STEM Education*, 6, article 16. [DOI](https://doi.org/10.1186/s40594-019-0169-0)

**En une phrase.** Les mêmes questions posées en vrai/faux multiples plutôt qu'en QCM à réponse unique estiment mieux la part d'étudiants qui maîtrisent toutes les options et repèrent mieux les conceptions erronées, parce que beaucoup d'étudiants qui choisissent la bonne réponse jugeraient aussi vrai un leurre.

## La source

| | |
| --- | --- |
| **Équipe** | École des sciences biologiques de l'université du Nebraska ; recherche sur l'évaluation en biologie. |
| **Nature** | Académique ; étude menée dans les examens d'un cours de leur université. |
| **Support** | *International Journal of STEM Education* (Springer), libre accès. |
| **Audience** | 83 citations (OpenAlex, 08/11/2026). |
| **Reproductibilité** | Moyenne : plan et modèle décrits, priors et paramètres en matériel complémentaire ; données d'examen non publiques. La démarche se refait ; les chiffres ne se vérifient pas. Pages citées d'après la numérotation de l'article (« Page 3 of 17 »). |

## Ce que fait l'étude

- **Plan** (p. 3-4) : 36 questions à une affirmation vraie et trois fausses, intégrées à quatre examens d'un cours d'introduction à la biologie ; deux versions d'examen distribuées de façon semi-aléatoire ; chaque question apparaît en QCM dans une version et en vrai/faux multiples dans l'autre, avec le même texte et le même ordre ; chaque étudiant répond à la moitié des questions dans chaque format.
- **Échantillon** (p. 4) : 194 étudiants ayant consenti, 78 % des inscrits ; moyenne de 72 % (écart-type 13) aux quatre examens.
- **Modèle** (p. 4-7) : modèle bayésien de réponse aux items, ajusté aux deux formats à la fois, avec quatre façons de répondre : maîtrise de toutes les options ; maîtrise partielle (l'affirmation vraie est connue, mais le leurre le plus attirant est cru vrai) ; raisonnement informé selon l'attrait de chaque option ; biais vers les réponses à deux « vrai ». Un hasard uniforme est testé comme variante. Comparaison des modèles par le critère WAIC.

## Résultats

- **Pas de hasard pur** (p. 7-8, tableau 1) : le meilleur modèle comprend maîtrise, maîtrise partielle, raisonnement informé et biais vers deux « vrai » ; remplacer le raisonnement informé par un hasard uniforme dégrade le plus l'ajustement ; ajouter du hasard n'améliore jamais assez l'ajustement pour être retenu.
- **Maîtrise partielle** (p. 7) : elle n'apporte un meilleur ajustement que pour environ 7 questions sur 36, mais elle explique les réponses « vrai, vrai, faux, faux » que le QCM ne peut pas voir.
- **Maîtrise** (p. 9, figure 3) : le taux de bonnes réponses en QCM surestime fortement, et de façon variable d'une question à l'autre, la part d'étudiants qui maîtrisent toutes les options ; le taux de réponses entièrement justes en vrai/faux multiples la suit presque une pour une.
- **Chemins vers la bonne réponse** (p. 10, figure 4) : en QCM, beaucoup d'étudiants trouvent la bonne réponse par maîtrise partielle ou raisonnement informé ; en vrai/faux multiples, la réponse entièrement juste vient presque seulement de la maîtrise.
- **Prédiction** (p. 10-11, figure 5) : les réponses en vrai/faux multiples prédisent les réponses en QCM, pas l'inverse.
- **Leurres plus attirants** (p. 11-12, figure 6) : même avec des leurres très attirants, le QCM reste loin d'estimer la maîtrise.
- Résultat antérieur de la même équipe, cité en introduction (p. 2) : près de la moitié des étudiants qui réussissent un QCM auraient accepté au moins un leurre en vrai/faux multiples (Couch et al., 2018).

## Avis critique

**Apport.** Argument solide pour utiliser le vrai/faux multiple quand l'objectif est de savoir ce que les étudiants pensent de chaque option, notamment pour le retour en classe ou dans DiagForge ; l'article propose aussi une lecture simple pour l'enseignant (p. 15) : part de réponses entièrement justes, puis taux de réussite par affirmation.

**Points forts**
- Même énoncé dans les deux formats, plan croisé dans de vrais examens.
- Modèle qui teste explicitement l'hypothèse du hasard et le biais vers « vrai ».
- Conséquences pratiques discutées pour l'enseignant.

**Réserves**
1. **Importante** — Les conclusions passent par un modèle : la « maîtrise » est une variable latente inférée des réponses, limitée aux options de chaque question (p. 4), et les résultats dépendent de la structure retenue.
2. **Importante** — Le modèle ne porte que sur des questions à une seule affirmation vraie (p. 3), où le QCM et le vrai/faux multiple ont le même contenu ; les questions à plusieurs affirmations vraies ne sont pas comparées.
3. **Mineure** — Un cours de biologie, une université ; répartition semi-aléatoire des versions (p. 3) ; données incomplètes pour les étudiants qui ont abandonné en cours de semestre (p. 4).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Le vrai/faux multiple révèle des conceptions partielles que le QCM masque | C | Essai croisé dans un cours, conclusions par modèle |
| Les étudiants faibles raisonnent sur l'attrait des options plutôt qu'au hasard | C | Comparaison de modèles, un cours |

**Transférabilité** : forte. QuizForge et Moodle proposent les deux formats ; en mécanique, une même situation se prête à plusieurs affirmations à juger.

**Pour conclure, il faudrait** reprendre le plan croisé dans un cours de mécanique et comparer l'information que DiagForge tire des deux formats.

## Pour Forge

- **QuizForge** : pour les quiz de diagnostic, proposer des vrai/faux multiples sur une même situation (niveau C). Le barème est traité dans la fiche de Schmidt et al. (2021).
- **DiagForge** : ne pas présenter un QCM réussi comme une maîtrise complète ; avec le vrai/faux multiple, afficher la part de réponses entièrement justes, puis le taux d'acceptation de chaque affirmation fausse (niveau C ; p. 15).
