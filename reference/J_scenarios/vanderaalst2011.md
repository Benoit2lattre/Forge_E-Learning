---
cle: vanderaalst2011
reference: "van der Aalst, W. M. P., van Hee, K. M., ter Hofstede, A. H. M., Sidorova, N., Verbeek, H. M. W., Voorhoeve, M., & Wynn, M. T. (2011). Soundness of workflow nets: classification, decidability, and analysis. Formal Aspects of Computing, 23(3), 333-363."
doi: 10.1007/s00165-010-0161-4
axe: [J4]
type_etude: article théorique (informatique, méthodes formelles) avec synthèse des notions de correction et des méthodes d'analyse ; pas d'étude empirique propre
public: sans objet (modèles de processus métier) ; transfert par analogie aux scénarios de cours
lecture: texte complet (sections 1, 2, 5 à 8 ; démonstrations de la section 6 parcourues), 25/11/2026
regles:
  - outil: TrameForge
    regle: "vérifier avant export que, depuis le début, toute position du scénario permet encore d'atteindre une fin (pas d'impasse ni de boucle sans sortie)"
    niveau: D
    transferabilite: forte
    note: "propriété formelle (« option de terminer ») ; vérifiable exactement sur un scénario sans parallélisme ; l'intérêt pédagogique n'est pas testé"
  - outil: TrameForge
    regle: "signaler tout élément du scénario qu'aucun chemin ne peut atteindre (section, question, annexe morte)"
    niveau: D
    transferabilite: forte
    note: "« pas de transition morte » ; à relâcher pour les éléments volontairement optionnels"
  - outil: TrameForge
    regle: "garder le langage de scénario simple (séquence, choix, retour) : les ajouts de type annulation ou priorité rendent la vérification générale impossible"
    niveau: D
    transferabilite: moyenne
---

# Vérifier qu'un processus est correct : la notion de « soundness » (van der Aalst et al., 2011)

van der Aalst, W. M. P., van Hee, K. M., ter Hofstede, A. H. M., Sidorova, N., Verbeek, H. M. W., Voorhoeve, M., & Wynn, M. T. (2011). Soundness of workflow nets: classification, decidability, and analysis. *Formal Aspects of Computing*, 23(3), 333-363. [DOI](https://doi.org/10.1007/s00165-010-0161-4)

**En une phrase.** Un processus modélisé par un réseau de Petri à une entrée et une sortie est dit correct (« sound ») si toute exécution peut toujours finir, finit proprement et si chaque activité est atteignable ; les huit variantes de cette notion se vérifient automatiquement pour les modèles simples, mais deviennent en général invérifiables dès qu'on ajoute annulations ou priorités.

## La source

| | |
| --- | --- |
| **Équipe** | Université technique d'Eindhoven et Queensland University of Technology ; groupe fondateur des réseaux de workflow (van der Aalst, 1997) et du langage YAWL. |
| **Nature** | Académique ; financement non rapporté ; synthèse de travaux du groupe et d'autres auteurs, plus des résultats de décidabilité nouveaux. |
| **Support** | *Formal Aspects of Computing* (Springer), accès ouvert. |
| **Audience** | 460 citations (OpenAlex, 25/11/2026). |
| **Reproductibilité** | Sans objet pour l'essentiel (résultats démontrés) ; les chiffres empiriques cités (taux d'erreurs dans des modèles industriels) viennent d'autres études. |

## Ce que fait l'article

- **Définition de base** (p. 334) : un réseau de workflow a une place de départ et une place de fin. Il est correct si : (1) **option de terminer** : depuis tout état atteint, on peut encore atteindre la fin ; (2) **terminaison propre** : quand la fin est atteinte, plus rien d'autre n'est en cours ; (3) **pas de transition morte** : chaque activité peut être exécutée par un chemin. Cette propriété se ramène à un problème classique (vivacité et bornitude du réseau refermé sur lui-même) et se décide automatiquement.
- **Variantes** (p. 336-337, section 5) : huit notions recensées dans la littérature ; certaines affaiblissent la définition (« faible » : on accepte des activités mortes ; « relâchée » : chaque activité appartient à au moins une exécution correcte, des impasses restent possibles ; « paresseuse » : seule la fin compte), d'autres la renforcent (plusieurs instances simultanées : k-soundness, généralisée).
- **Résultats** (section 6, p. 360) : 4 classes de réseaux × 8 notions = 32 problèmes. Sans arcs de remise à zéro ni arcs inhibiteurs, les huit notions sont décidables ; avec ces extensions (qui servent à modéliser annulation, priorité, jonction « OU »), presque toutes deviennent indécidables.
- **Pratique** (section 7) : même quand le problème est indécidable, invariants et règles de réduction trouvent beaucoup d'erreurs ; dans une étude citée, plus de 10 % de 2 000 modèles de processus industriels et plus de 20 % des 604 modèles de référence SAP contenaient des erreurs (p. 334).
- **Pistes** (p. 360) : étudier pourquoi les concepteurs se trompent et intégrer ces connaissances dans des éditeurs qui posent des questions quand ils soupçonnent une erreur.

## Avis critique

**Apport.** C'est la référence qui donne un sens précis à « vérifier le parcours » : on sait exactement quelles propriétés tester (impasse, fin propre, élément inatteignable) et on sait que, pour un scénario de capsule fait de séquences, de choix et de retours, ces tests sont exacts et rapides. Le Check Flow d'ActivePresenter teste à peu près la même chose (diapositives inatteignables, impasses).

**Points forts**
- Définitions rigoureuses et comparées entre elles.
- Résultats généraux qui disent où s'arrêtent les vérifications possibles.
- Article très cité, en accès ouvert.

**Réserves**
1. **Importante** — Ce n'est pas une étude en éducation : rien ne dit qu'un scénario « correct » est pédagogiquement meilleur, ni que les enseignants commettent les mêmes erreurs que les concepteurs de processus.
2. **Importante** — Un scénario de capsule a des particularités que le modèle ne couvre pas directement : un étudiant peut quitter à tout moment, sauter une section, revenir ; « terminer » a plusieurs sens (fin d'un parcours, toutes les questions faites). Il faudra choisir la variante (stricte, faible ou relâchée) adaptée à chaque parcours.
3. **Mineure** — Les taux d'erreurs cités viennent de modèles de processus métier, pas de scénarios pédagogiques.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Les trois propriétés se vérifient automatiquement pour un modèle sans annulation ni priorité | A (au sens mathématique) | Résultat démontré ; échelle A-D non conçue pour ce type de résultat |
| Les concepteurs de modèles font souvent des erreurs de flux | C | Études industrielles citées, hors éducation |
| Un éditeur qui vérifie le parcours aide les enseignants | D | Non testé |

**Transférabilité** : forte pour la méthode (un scénario Forge est un graphe à début et fins), nulle pour les chiffres.

**Pour conclure, il faudrait** introduire volontairement trois erreurs de parcours dans des scénarios de capsule et comparer leur détection par des collègues avec et sans la vérification automatique.

## Pour Forge

- **TrameForge, fonction « Vérifier le parcours »** : option de terminer depuis chaque section, élément inatteignable, annexe sans retour, fin atteinte avec des questions obligatoires non faites (niveau D, méthode exacte).
- Garder un langage de scénario simple (séquence, choix, retour, conditions sur des variables bornées) pour que la vérification reste exacte.
- À lire ensuite : Yessad et al. (2013) et Muratet et al. (2022), réseaux de Petri pour les scénarios de jeux sérieux (P2, fiches non écrites).
