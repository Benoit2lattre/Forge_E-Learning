---
cle: hooshyar2024
reference: "Hooshyar, D., Weng, X., Sillat, P. J., Tammets, K., Wang, M., & Hämäläinen, R. (2024). The effectiveness of personalized technology-enhanced learning in higher education: A meta-analysis with association rule mining. Computers & Education, 223, 105169."
doi: 10.1016/j.compedu.2024.105169
axe: [K3]
type_etude: méta-analyse à effets aléatoires de 47 études expérimentales ou quasi expérimentales avec prétest et post-test (3 277 étudiants), complétée par une fouille de règles d'association
public: étudiants du supérieur ; 25 études sur 46 en ingénierie et technologie (tableau 5) ; 18 études sur 47 menées à Taïwan (12) ou en Chine continentale (6) [décompte, tableau A1]
lecture: texte complet, 25/11/2026
regles:
  - outil: QuizForge
    regle: "après un quiz, proposer des ressources ou des exercices choisis selon les erreurs commises, plutôt que la même suite pour tous"
    niveau: C
    transferabilite: moyenne
    note: "g = 0,43 (k = 46) contre le même type d'outil numérique non adaptatif ; hétérogénéité annoncée mais non rapportée, systèmes très divers"
  - outil: ExoForge
    regle: "l'étayage adaptatif (indices, retours selon l'erreur) et la recommandation de ressources se valent : commencer par la forme la plus simple à produire"
    niveau: D
    transferabilite: moyenne
    note: "g = 0,34 (k = 15) contre 0,47 (k = 17), différence non significative (p = 0,64) ; comparaison entre études"
  - outil: CapsuleForge
    regle: "fonder l'adaptation du parcours sur les résultats aux quiz (connaissances), sans modéliser de style ou de préférence d'apprentissage"
    niveau: D
    transferabilite: moyenne
    note: "aucune différence significative selon la caractéristique modélisée sur les acquis (p = 0,13) ; l'avantage sur les variables non cognitives repose sur 2 et 3 études"
  - outil: DiagForge
    regle: "pour juger un parcours adaptatif, le comparer à la même capsule sans adaptation, avec prétest et post-test, et non à l'absence de capsule"
    niveau: C
    transferabilite: forte
    note: "c'est le critère d'inclusion de la méta-analyse (tableau 2) ; il isole l'effet de l'adaptation de celui de l'outil numérique"
---

# Efficacité de l'apprentissage personnalisé numérique dans le supérieur (Hooshyar et al., 2024)

Hooshyar, D., Weng, X., Sillat, P. J., Tammets, K., Wang, M., & Hämäläinen, R. (2024). The effectiveness of personalized technology-enhanced learning in higher education: A meta-analysis with association rule mining. *Computers & Education*, 223, 105169. [DOI](https://doi.org/10.1016/j.compedu.2024.105169)

**En une phrase.** Sur 47 études du supérieur qui comparent un outil numérique adaptatif (recommandation de ressources, étayage adaptatif, ou les deux) au même type d'outil sans adaptation, avec prétest et post-test, l'effet moyen est de g = 0,43 sur les acquis (k = 46) et de 0,40 sur la motivation et les attitudes (k = 11) ; aucun modérateur ne change significativement l'effet sur les acquis, et les modérateurs signalés pour les variables non cognitives reposent sur une à trois études.

## La source

| | |
| --- | --- |
| **Équipe** | Université de Tallinn (centre de technologie éducative), Education University of Hong Kong, University of Hong Kong, Zhejiang University, université de Jyväskylä ; technologies éducatives, modélisation de l'apprenant. |
| **Nature** | Académique ; financement du Conseil estonien de la recherche et de l'Education University of Hong Kong (p. 14) ; pas de conflit d'intérêts déclaré ; aucune étude des auteurs dans le corpus [décompte, tableau 3], bien que le premier auteur ait publié sur des systèmes adaptatifs (cités en introduction). |
| **Support** | *Computers & Education* (Elsevier). Article numéroté 105169, pages imprimées 1 à 18, citées ici. |
| **Audience** | 71 citations (OpenAlex, 25/11/2026). |
| **Reproductibilité** | Moyenne : équations de recherche (tableau 1), critères (tableau 2), diagramme de sélection, liste et codage des 47 études (tableaux 3 et A1), effets par étude (fig. 2) publiés ; données « sur demande » (p. 14). La démarche se refait ; les chiffres se vérifient sur la figure 2 et les tableaux 5 et 6. |

## Ce que fait l'étude

- **Recherche** (p. 4) : Web of Science, Scopus, ScienceDirect et les dix premières pages de Google Scholar, jusqu'à 2023.
- **Critères** (tableau 2, p. 5) : études expérimentales ou quasi expérimentales, supérieur, avec prétest et post-test, qui comparent un outil numérique adaptatif à un outil numérique non adaptatif (exclusion des comparaisons au papier ou au cours en présence seul). Double codage, accord de 88,89 % (p. 4).
- **Qualité** (tableau 4, p. 8) : grille MERSQI (qualité des études en enseignement médical), moyenne 12,85 sur 18 ; 32 essais tirés au sort et 15 à deux groupes non tirés au sort ; 42 études sur 47 dans un seul établissement.
- **Analyse** (p. 7-8) : g de Hedges, effets aléatoires, une taille d'effet par échantillon (moyenne des mesures quand une étude en rapporte plusieurs) ; biais de publication par entonnoir, nombre de sécurité, Begg et Egger ; neuf modérateurs ; règles d'association (algorithme Apriori) entre domaine, stratégie d'adaptation, caractéristique modélisée et sens de l'effet.

## Résultats

| Résultat | k | N | g | IC 95 % | Page |
| --- | --- | --- | --- | --- | --- |
| Acquis (cognitif) | 46 | 3 205 | 0,43 | 0,29 à 0,56 (lecture de la figure) | p. 9, fig. 2 |
| Motivation, attitudes, perceptions (non cognitif) | 11 | 821 | 0,40 | — | p. 11 |
| Ensemble | 47 | 3 277 | 0,42 | — | p. 18 |

| Modérateur, acquis (tableau 5, p. 10) | Sous-groupes : k, g | Test entre groupes |
| --- | --- | --- |
| Plan d'étude | non tiré au sort : 17, 0,29 ; tiré au sort : 29, 0,50 | p = 0,14 |
| Durée | < 2 semaines : 15, 0,35 ; 2-4 : 5, 0,23 ; 5-8 : 9, 0,32 ; 9-24 : 17, 0,61 | p = 0,16 |
| Stratégie | recommandation : 17, 0,47 ; étayage adaptatif : 15, 0,34 ; les deux : 14, 0,47 | p = 0,64 |
| Caractéristique modélisée | connaissances : 23, 0,29 ; préférences ou comportements : 11, 0,59 ; les deux : 12, 0,53 | p = 0,13 |
| Domaine | sciences de la nature : 10, 0,38 ; sciences sociales : 11, 0,38 ; ingénierie et technologie : 25, 0,48 | p = 0,76 |
| Cadre | laboratoire : 8, 0,49 ; classe : 36, 0,44 ; autres : 2, −0,06 | p = 0,58 |

- Biais de publication sur les acquis (p. 9) : entonnoir jugé symétrique, Begg τ = 0,03 (p = 0,79), Egger p = 0,93 ; nombre de sécurité 1 610.
- Variables non cognitives (tableau 6, p. 12) : effets significativement différents selon le cadre (laboratoire : k = 1, g = 0,91 ; classe : k = 10, 0,35), le support (téléphone : k = 1, 1,06 ; ordinateur : k = 10, 0,35) et la caractéristique modélisée (connaissances : k = 6, 0,14 ; préférences : k = 2, 0,72 ; les deux : k = 3, 0,73).
- Règles d'association (tableau 7, p. 13) : par exemple, en ingénierie, étayage adaptatif et modélisation des connaissances et des préférences → effet positif (confiance 0,9) ; support de chaque règle : 0,1, soit environ 5 études [calcul : 0,1 × 47].

## Avis critique

**Apport.** Méta-analyse récente restreinte au supérieur, avec un groupe témoin qui utilise déjà un outil numérique : l'effet mesuré est celui de l'adaptation elle-même, pas celui du passage au numérique. Un gain moyen de l'ordre de 0,4 écart type est un repère utile pour décider si une remédiation adaptative dans QuizForge ou un parcours conditionnel dans CapsuleForge vaut l'effort.

**Points forts**
- Témoin numérique non adaptatif exigé, prétest exigé, deux codeurs.
- Liste des études, codage et effets individuels publiés : chaque modérateur se vérifie.
- Biais de publication examiné par plusieurs méthodes, dont le test d'Egger.

**Réserves**
1. **Majeure** — L'hétérogénéité est annoncée (I², p. 7) mais n'est rapportée nulle part ; la figure 2 montre pourtant des effets individuels allant d'environ −0,6 à plus de 1 (lecture de la figure). Sans I² ni τ², on ne peut pas calculer d'intervalle de prédiction : 0,43 est une moyenne de systèmes très différents (jeux, tuteurs, recommandation de lectures, langues, programmation), pas l'effet attendu d'un outil donné.
2. **Majeure** — Les modérateurs non cognitifs présentés comme des consignes en discussion (préférer le laboratoire, le téléphone, modéliser plusieurs caractéristiques, p. 13-14) reposent sur une, deux ou trois études par sous-groupe (tableau 6) : aucune conclusion de conception ne peut en être tirée.
3. **Importante** — Les règles d'association ont un support de 0,1 (environ 5 études [calcul]) alors que la méthode annonce un seuil de support de 0,8 (p. 9) ; elles décrivent des combinaisons fréquentes, pas des effets causaux.
4. **Importante** — Une taille d'effet par étude est obtenue en moyennant toutes les mesures (p. 7), y compris des mesures de sens opposé (tableau A1 : « positive, negative ») et parfois la charge cognitive classée en « cognitif » ; le résultat mélange réussite au test et ressenti.
5. **Mineure** — Incohérences de décompte : 32 essais tirés au sort au tableau 4, 30 dans le tableau A1 [décompte] et 29 au tableau 5 (pour 46 études) ; formule du lift erronée (p. 8) ; l'effet n'est pas corrigé pour le prétest de façon décrite, alors que le prétest est un critère d'inclusion.

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Un outil numérique adaptatif améliore les acquis par rapport au même type d'outil non adaptatif (g ≈ 0,4) | C | 46 études, biais de publication peu probable, mais hétérogénéité non rapportée et interventions très diverses |
| Les essais tirés au sort et les durées longues donnent des effets plus grands | D | Tendances non significatives, comparaison entre études |
| La forme d'adaptation (recommandation, étayage) ne change pas l'effet | D | Absence de différence entre sous-groupes, comparaison entre études |
| Laboratoire, téléphone et modélisation multiple favorisent la motivation | D | Une à trois études par sous-groupe |

**Transférabilité** : moyenne. Étudiants du supérieur et une majorité d'études en ingénierie et technologie, mais beaucoup d'études en classe à Taïwan et en Chine, et des systèmes plus lourds que ce que Forge produira.

**Pour conclure, il faudrait** tirer au sort, après un quiz QuizForge de fin de section, une remédiation choisie selon les erreurs ou la même série d'exercices pour tous, à durée égale, et comparer les scores à un test différé et le temps passé.

## Pour Forge

- **QuizForge** : remédiation choisie selon les erreurs plutôt qu'identique pour tous (niveau C).
- **ExoForge** : indices et retours adaptatifs ou recommandation de ressources, sans préférence démontrée ; commencer par le plus simple (niveau D).
- **CapsuleForge** : adaptation fondée sur les résultats aux quiz, pas sur des styles ou préférences (niveau D).
- **DiagForge** : comparer un parcours adaptatif à la même capsule non adaptative, avec prétest (niveau C).
- Voir [Landers et Reddock (2016)](landers2016.md) (remédiation proposée sans être imposée), [Scheiter et Gerjets (2007)](scheiter2007.md) (l'adaptation automatique comme réponse aux écarts entre apprenants) ; du Plooy et al. (2024), Zhong (2022) et Pagano et al. (2026) restent à lire.
