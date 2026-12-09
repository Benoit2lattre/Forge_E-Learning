---
cle: vaheoja2022
reference: "Vaheoja, M. (2022). Setting standards in small samples [Thèse de doctorat, Université de Twente]."
doi: 10.3990/1.9789464236767
axe: [P2, P3]
type_etude: thèse de psychométrie (simulations et données réelles) ; fiche centrée sur le chapitre 5 (équité des méthodes de Cohen et d'Angoff sur 12 versions d'un examen) et sur la conclusion (chapitre 8)
public: examens nationaux de connaissances des formations d'enseignants aux Pays-Bas (mathématiques), 38 à 282 candidats par version
lecture: "texte complet survolé, chapitres 5 et 8 lus en entier, 08/12/2026 (pages citées : pagination imprimée)"
regles:
  - outil: DiagForge
    regle: "pour tout seuil relatif (type Cohen), écrire et afficher les choix de calcul : centile retenu et méthode de calcul, part appliquée, correction du hasard ou non, règle d'arrondi, nombre minimal de copies"
    niveau: C
    transferabilite: forte
  - outil: DiagForge
    regle: "ne pas présenter un seuil relatif comme garantissant la même exigence d'une épreuve à l'autre : avec Cohen comme avec un jury, l'exigence réelle reste plus haute pour une épreuve plus difficile"
    niveau: C
    transferabilite: moyenne
    note: "12 versions d'un QCM de mathématiques ; moins de 300 candidats par version"
  - outil: DiagForge
    regle: "rendre explicite la règle d'arrondi du seuil et de la note, et montrer les copies dont le sort dépend de cette règle : un seuil sur une échelle discrète ne peut pas être exactement équitable"
    niveau: C
    transferabilite: forte
  - outil: QuizForge
    regle: "ne pas appliquer par défaut de correction du hasard sur le score total d'un QCM : elle ne change pas le classement, réduit la dispersion et repose sur une hypothèse (réponse au hasard sans connaissance) rarement vraie"
    niveau: C
    transferabilite: forte
    note: "argument de synthèse de la thèse (p. 133-134), appuyé sur des travaux antérieurs ; au chapitre 5, la correction ne change pas l'équité des seuils"
---

# Fixer des seuils avec peu de candidats (Vaheoja, 2022)

Vaheoja, M. (2022). *Setting standards in small samples* [Thèse de doctorat, Université de Twente]. [DOI](https://doi.org/10.3990/1.9789464236767)

**En une phrase.** Sur douze versions d'un examen national de mathématiques calibrées par un modèle de réponse à l'item, ni la méthode de Cohen ni un jury d'Angoff ne fixent la même exigence d'une version à l'autre (le seuil réel monte avec la difficulté de la version), Cohen étant le moins inégal ; la thèse conclut aussi qu'un seuil sur des notes entières ne peut jamais être exactement équitable et que la correction du hasard est inutile.

## La source

| | |
| --- | --- |
| **Équipe** | Université de Twente (Eggen, promoteur ; Verhelst, copromoteur, concepteur du modèle OPLM) ; jury comprenant Cohen-Schotanus et van der Vleuten. |
| **Nature** | Thèse ; recherche soutenue par l'association des hautes écoles néerlandaises, impression soutenue par l'organisme qui gère les examens étudiés (10voordeleraar). |
| **Support** | Thèse publiée (ISBN 978-94-6423-676-7) ; le chapitre 5 est écrit comme un article (trois auteurs). |
| **Audience** | 0 citation (OpenAlex, 08/12/2026). |
| **Reproductibilité** | Moyenne : méthodes et tableaux détaillés (tableau 5.2, p. 86) ; données non publiques, fonction R fournie sur demande payante (p. 136). La démarche se refait avec ses propres données ; les chiffres ne se vérifient pas. |

## Ce que fait l'étude

- **Chapitres 3 et 4** (simulations) : transférer un seuil d'une version d'examen à une autre avec peu de candidats ; la méthode par modèle de réponse à l'item est moins biaisée que la méthode « circle-arc », dès 50 candidats par version (p. 130).
- **Chapitre 5** (p. 75-92) : 12 versions d'un examen de mathématiques (50 à 60 questions, 524 questions en tout, 1784 candidats en première passation), calibrées sur une même échelle de compétence. Pour chaque version : seuil d'Angoff (jury de 8 à 12 enseignants) et seuils de Cohen en quatre variantes (60 % du score au 90e ou au 95e centile, ou part tirée des jurys, avec ou sans correction du hasard), calculés sur 1000 rééchantillonnages par version et par variante [calcul : 48 000 observations pour 12 versions et 4 variantes, tableau 5.3, p. 87]. Critère d'équité : un candidat de compétence donnée doit avoir la même probabilité de réussir quelle que soit la version.
- **Chapitre 7** : profils de réussite par domaine pour rendre compte des résultats aux formations.

## Résultats

- **Seuils effectifs** (tableau 5.2, p. 86) : les seuils d'Angoff et de Cohen ne concordent que pour 2 versions sur 12 ; les taux de réussite vont de 31 à 84 % avec Angoff et de 42 à 74 % avec Cohen (60 %, 95e centile).
- **Dépendance à l'épreuve** (p. 87-88) : 88 % de la variance des seuils de Cohen, exprimés sur l'échelle de compétence, vient de la version d'examen ; les seuils de toutes les méthodes sont plus exigeants pour les versions plus difficiles, y compris après correction de la compétence moyenne des candidats.
- **Probabilité de réussite à compétence égale** (tableau 5.5, p. 88) : pour un candidat situé au seuil de la première version, la probabilité de réussir va de 0 à 0,58 selon la version avec Angoff (écart-type 0,17), de 0 à 0,46 avec Cohen à 60 % du 90e centile (0,15) et de 0 à 0,38 avec Cohen à 60 % du 95e centile (0,12) ; l'écart entre plus petite et plus grande valeur est le plus faible pour ces deux variantes de Cohen (p. 89). Transférer le seuil de la première version par le modèle donne une probabilité constante (0,58 à 0,59).
- **Choix non spécifiés de la méthode de Cohen** (p. 91, 131) : calcul du centile (avec ou sans interpolation), correction du hasard, nombre minimal de candidats, arrondi.
- **Correction du hasard** (p. 131, 133-134) : sans correction, les seuils de Cohen ne sont pas moins équitables ; l'auteure la juge inutile (elle ne change pas le classement, réduit la dispersion et la fidélité, et suppose des réponses données sans aucune connaissance).
- **Paradoxe** (p. 134-135) : un seuil exprimé sur une note entière ne peut pas être exactement équitable entre deux épreuves, à cause de l'arrondi et des différences de forme des courbes d'épreuve.

## Avis critique

**Apport.** C'est la seule étude lue qui teste la méthode de Cohen contre un critère d'équité explicite et sur de petites promotions. Elle confirme que Cohen vaut mieux qu'un jury non entraîné, mais montre qu'aucune méthode simple ne fixe la même exigence d'une épreuve à l'autre, et elle liste les choix à expliciter.

**Points forts**
- Critère d'équité clair (même probabilité de réussite à compétence égale).
- Données réelles : 12 versions et des jurys réels.
- Choix de calcul de la méthode de Cohen discutés un par un.

**Réserves**
1. **Importante** — Le critère d'équité repose sur un modèle de réponse à l'item unidimensionnel et sur la calibration commune des versions ; si le modèle ajuste mal, la conclusion change.
2. **Importante** — QCM uniquement (questions notées juste ou faux) ; les écrits à crédit partiel ne sont pas traités.
3. **Importante** — Jurys d'Angoff de composition variable, sans formation préalable (p. 91) ; la comparaison défavorise Angoff.
4. **Mineure** — Corrélations calculées sur 12 versions seulement ; l'auteure recommande la prudence (p. 87).

**Niveau de preuve**

| Affirmation | Niveau | Raison |
| --- | --- | --- |
| Les seuils de Cohen et d'Angoff ne fixent pas la même exigence d'une version à l'autre | C | 12 versions d'un examen, critère tiré d'un modèle |
| Cohen est moins inégal qu'un jury d'Angoff non entraîné | C | Une étude, jurys de composition variable |
| La correction du hasard est inutile pour fixer un seuil | C | Résultat du chapitre 5 et arguments de la littérature |
| Un seuil sur une note discrète ne peut être exactement équitable | B | Argument mathématique |

**Transférabilité** : moyenne. Les effectifs (40 à 280 candidats) sont proches de ceux d'un cours d'ingénierie, mais les épreuves sont des QCM.

**Pour conclure, il faudrait** appliquer les variantes de Cohen à plusieurs années de fichiers de correction d'un même cours, mesurer la dispersion du score au 90e et au 95e centile par rééchantillonnage des copies, et en déduire un nombre minimal de copies sous lequel DiagForge ne propose pas ce repère.

## Pour Forge

- **DiagForge** : choix de calcul d'un seuil relatif écrits et affichés (niveau C).
- **DiagForge** : un seuil relatif ne garantit pas la même exigence d'une épreuve à l'autre (niveau C).
- **DiagForge** : règle d'arrondi explicite et copies concernées montrées (niveau C).
- **QuizForge** : pas de correction du hasard par défaut sur le score total (niveau C).
- Renvois : [Cohen-Schotanus et van der Vleuten (2010)](cohenschotanus2010.md) pour la méthode ; [McLachlan et al. (2021)](mclachlan2021.md) pour un repère tiré de toutes les questions ; [Burr et al. (2016)](burr2016.md) pour un repère tiré de la médiane.
