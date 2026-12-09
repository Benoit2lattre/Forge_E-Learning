---
cle: yessad2013
reference: "Yessad, A., Carron, T., & Labat, J.-M. (2013). An Approach to Model and Validate Scenarios of Serious Games in the Design Stage. In J.-F. Wang & R. Lau (Eds.), Advances in Web-Based Learning – ICWL 2013, Lecture Notes in Computer Science 8167 (pp. 264-273). Springer."
doi: 10.1007/978-3-642-41175-5_27
axe: [J4]
type_etude: rapport de conception (actes de conférence) ; cadre formel de modélisation (réseaux de Petri colorés) illustré sur un scénario de jeu sérieux, sans évaluation
public: sans objet (aucun participant) ; scénario exemple d'un jeu sérieux multijoueur d'arithmétique (école primaire)
lecture: texte complet (extrait des actes LNCS, 10 pages), 25/11/2026
regles:
  - outil: TrameForge
    regle: "décrire chaque élément du scénario par ce qu'il exige (sections vues, questions réussies) et ce qu'il apporte, pour que les contrôles de parcours se calculent à partir du scénario lui-même"
    niveau: D
    transferabilite: moyenne
    note: "modèle activité = prérequis + acquis (compétences, objets) ; démontré sur un exemple, pas évalué"
  - outil: CapsuleForge
    regle: "organiser la vérification avant export en trois familles de contrôles : toujours vrai (on peut toujours revenir au sommaire), atteignable (chaque section et chaque quiz peut être atteint), d'ordre (on ne peut pas atteindre le quiz final sans la section prérequise)"
    niveau: D
    transferabilite: forte
    note: "classification invariant / atteignabilité / temporel, croisée apprentissage / jeu (tableau 1, p. 266)"
  - outil: TrameForge
    regle: "quand un contrôle échoue, montrer un chemin concret qui mène à l'erreur (contre-exemple), pas seulement un message d'erreur"
    niveau: D
    transferabilite: forte
    note: "avantage annoncé du model checking (p. 265), non montré dans l'article"
---

# Modéliser et vérifier un scénario de jeu sérieux avant de le développer (Yessad et al., 2013)

Yessad, A., Carron, T., & Labat, J.-M. (2013). An Approach to Model and Validate Scenarios of Serious Games in the Design Stage. In J.-F. Wang & R. Lau (Eds.), *Advances in Web-Based Learning – ICWL 2013*, Lecture Notes in Computer Science 8167 (pp. 264-273). Springer. [DOI](https://doi.org/10.1007/978-3-642-41175-5_27)

**En une phrase.** Les auteurs proposent de décrire un scénario de jeu sérieux comme un ensemble d'activités définies par leurs prérequis et leurs acquis (compétences, objets du jeu), de le traduire en réseau de Petri coloré et de le simuler avec CPN Tools pour détecter avant développement les blocages et les parcours incohérents ; ils classent les propriétés à vérifier (apprentissage ou jeu ; invariant, atteignabilité ou temporelle), mais l'article ne rapporte la vérification d'aucune propriété.

## La source

| | |
| --- | --- |
| **Équipe** | LIP6 (CNRS et université Pierre-et-Marie-Curie, Paris 6), équipe d'informatique travaillant sur les jeux sérieux et les environnements d'apprentissage. |
| **Nature** | Académique ; financement non rapporté ; l'article dit s'inscrire dans un projet sur la vérification formelle des jeux sérieux (p. 273). |
| **Support** | Actes de la conférence ICWL 2013, *Lecture Notes in Computer Science* 8167 (Springer) ; relecture d'actes de conférence. |
| **Audience** | 4 citations (OpenAlex, 25/11/2026). |
| **Reproductibilité** | Faible à moyenne : le modèle de l'exemple est donné (tableau 2, marquage initial p. 271) et l'outil (CPN Tools) est public ; mais ni le fichier du modèle ni le résultat d'une vérification ne sont fournis. La démarche se refait ; aucun résultat ne se vérifie, faute de résultat publié. |

## Ce que fait l'étude

- **Problème** (p. 264-266) : un scénario non linéaire, surtout multijoueur, produit trop de parcours pour être relu à la main ; les tests par des joueurs une fois le jeu développé sont coûteux et ne trouvent pas les erreurs de conception (blocage d'un joueur, victoire sans avoir acquis les compétences, prérequis entre compétences non respectés).
- **Classification des propriétés** (tableau 1, p. 266) : deux axes. Type : propriété d'apprentissage (compétences, quiz) ou de jeu (gagner un duel, ouvrir une porte). Portée : invariant (vrai dans tout état : « le joueur peut toujours demander de l'aide »), atteignabilité (vrai dans au moins un état atteignable : « le joueur peut atteindre un quiz », « le joueur peut acquérir toutes les compétences »), temporelle (enchaînement d'états, logique CTL (temporelle arborescente) ou LTL (temporelle linéaire) : « le joueur ne peut pas finir le niveau tant qu'il n'a pas la compétence C »).
- **Modèle générique** (p. 267, fig. 1) : une activité peut être faite si le joueur possède les compétences et objets requis ; elle lui apporte de nouvelles compétences et de nouveaux objets. Les activités s'enchaînent en séquence, en parallèle ou s'excluent.
- **Réseau de Petri coloré** (p. 267-269, fig. 2) : une place « Joueurs » (jeton = joueur, liste de compétences, liste d'objets), une place « Activités » (jeton = activité, prérequis, acquis) ; une transition « commencer » gardée par l'inclusion des prérequis dans l'état du joueur ; deux issues, réussite (gain de compétences et d'objets) ou échec (le joueur perd ses objets, garde ses compétences, p. 272).
- **Exemple** (p. 269-272, tableau 2, fig. 3) : un jeu d'aventure médiéval où l'on résout des exercices d'addition, de soustraction et de multiplication pour délivrer une prisonnière ; 7 activités d'apprentissage, 5 activités de jeu, 5 compétences, 12 objets.
- **Outil** (p. 272, fig. 4) : simulateur de CPN Tools (pas à pas, aléatoire, rapide) pour explorer les parcours.

## Résultats

- Aucun résultat de vérification n'est rapporté : l'article montre la construction du modèle et les commandes de simulation, pas la liste des propriétés vérifiées ni les erreurs trouvées dans l'exemple.
- Les auteurs disent avoir appliqué la démarche à « une douzaine de scénarios » (p. 269) et à « de vrais cas » (p. 273), sans en donner le détail.
- Travaux annoncés (p. 273) : définir formellement les propriétés, étendre CPN Tools pour les vérifier, et un outil qui construit le réseau à partir de descriptions plus simples pour les concepteurs (eAdventure, LEGADEE).

## Avis critique

**Apport.** L'article donne deux choses utiles pour Forge : une façon de décrire un élément de scénario (ce qu'il exige, ce qu'il apporte) qui rend le parcours calculable, et une grille de propriétés à vérifier (toujours vrai, atteignable, dans le bon ordre), avec des exemples d'apprentissage et de jeu. Il prolonge en éducation la notion de correction des processus de [van der Aalst et al. (2011)](vanderaalst2011.md) : là où celle-ci ne regarde que la structure du graphe, Yessad et al. ajoutent des conditions sur l'état de l'apprenant (ce qu'il a acquis).

**Points forts**
- Classification des propriétés claire, avec des exemples parlants des deux côtés (apprentissage et jeu).
- Modèle prérequis / acquis simple, qui se transpose à une capsule (section vue, question réussie).
- Les auteurs reconnaissent que les concepteurs ne construiront pas eux-mêmes un réseau de Petri et prévoient un outil intermédiaire.

**Réserves**
1. **Majeure** — Le titre et le résumé annoncent une validation par vérification de modèle, mais aucune propriété n'est vérifiée dans l'article : seule la simulation est décrite (p. 272). L'intérêt de la méthode pour trouver des erreurs reste une affirmation.
2. **Importante** — Aucune évaluation avec des concepteurs ou des enseignants : ni temps de modélisation, ni erreurs détectées, ni comparaison avec une relecture humaine ou des tests par des joueurs.
3. **Importante** — Le langage choisi (réseaux de Petri colorés, expressions CPN ML) demande une expertise que les enseignants n'ont pas ; c'est la limite que van der Aalst et al. (2011) signalent pour les langages riches (la vérification peut devenir coûteuse ou impossible).
4. **Mineure** — Incohérences dans l'exemple : l'ensemble des activités est donné comme {a1, …, a7} alors que le marquage initial et le tableau 2 comptent aussi a8 à a12 (p. 270-271) ; la règle de perte des objets en cas d'échec n'apparaît qu'au moment de la simulation (p. 272).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Un scénario décrit par prérequis et acquis se traduit en modèle exécutable dont on peut explorer tous les parcours | D | Démontré par construction sur un exemple, sans résultat publié |
| La vérification automatique détecte des erreurs que les tests par des joueurs ne trouvent pas | D | Affirmé, non montré |
| La grille invariant / atteignabilité / temporelle couvre les besoins des concepteurs | D | Proposition des auteurs, non confrontée à des concepteurs |

**Transférabilité** : moyenne. Le cadre vise des jeux multijoueurs à états riches ; une capsule Forge est un parcours individuel, beaucoup plus petit. La grille de propriétés et le couple prérequis / acquis se transposent directement ; le recours aux réseaux de Petri colorés ne semble pas nécessaire pour un graphe de quelques dizaines de nœuds (interprétation, non testée).

**Pour conclure, il faudrait** donner à quelques collègues des scénarios de capsule contenant des erreurs de parcours connues (section inatteignable, quiz final atteignable sans la section prérequise, annexe sans retour), et comparer le nombre d'erreurs trouvées et le temps passé avec une relecture du tableau seul, puis avec le bouton « Vérifier le parcours » qui affiche un contre-exemple.

## Pour Forge

- **TrameForge** : décrire chaque élément par ses prérequis et ses apports, pour que les contrôles se calculent (niveau D) ; afficher un chemin concret quand un contrôle échoue (niveau D).
- **CapsuleForge** : vérification avant export en trois familles, toujours vrai, atteignable, d'ordre (niveau D).
- Complète [van der Aalst et al. (2011)](vanderaalst2011.md) : garder un langage simple pour que la vérification reste exacte ; les conditions sur l'état de l'étudiant (sections vues, questions réussies) sont l'ajout propre à l'éducation. Voir aussi [Muratet et al. (2022)](muratet2022.md) : le concepteur assemble de petits réseaux types au lieu de dessiner le réseau de Petri complet.
