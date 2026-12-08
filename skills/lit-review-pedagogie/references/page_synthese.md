# Page de synthèse d'un axe

Une revue de littérature aboutit, une fois les fiches de lecture écrites, à une page de synthèse par axe (ou par sujet), en français. `exemple_page_axe.md` en montre une, publiée dans la bibliographie Forge E-Learning (ses liens renvoient aux fiches du dépôt, absentes ici) ; elle range les règles en un tableau par outil, la forme ci-dessous en un seul tableau avec une colonne Outil : les deux conviennent.

Avant les fiches, la page reste un brouillon : vue d'ensemble, historique et sous-axes tirés du guide ; « Ce que disent les fiches » et « Règles » vides ; colonne Fiche à « à lire ».

## Plan

1. **Titre et question de conception** (une phrase), sans en-tête de travail.
2. **Vue d'ensemble** : les questions qui structurent l'axe, les fonctions ou outils concernés, ce qu'apporte la littérature francophone, la solidité des preuves et l'écart avec le public de l'enseignant.
3. **Historique du domaine** : périodes datées, en gras, dans l'ordre chronologique.
4. **Un paragraphe par sous-axe.**
5. **Ce que disent les fiches** : une phrase qui dit sur combien de fiches repose la synthèse, puis des paragraphes numérotés « **1. Énoncé.** » qui ne disent que ce que les fiches soutiennent, avec leur niveau de preuve (A à D, voir `fiches_methode.md`) ; « **Confirmé** », « **Précisé** », « **Nuancé** » marquent l'apport d'une fiche à un constat.
6. **Règles** : tableau Règle · Outil (fonction ou outil de l'enseignant) · Niveau · Fiches (clés nues), trié par outil puis par niveau, suivi du décompte des niveaux. Dans un dépôt Forge, ajouter la phrase « Ces règles sont reprises sous forme lisible par un programme dans l'en-tête de chaque fiche (champ `regles`). »
7. **Ce qui reste ouvert** : questions concrètes, chacune avec l'essai qui y répondrait, de préférence faisable par l'enseignant avec ses outils.
8. **Références** : « Références complètes : `<fichier>.bib` », puis un tableau Réf. · Sous-axe · Apport · Priorité · Fiche. La colonne Fiche donne le lien, ou la raison de l'absence : « à lire », « inaccessible », « fiche à venir (ouvrage papier) ». Une référence en français a un apport qui commence par « en français : ».

Dans le texte, une référence se cite « Auteur, année » (« Auteur et Auteur, année » à deux, « Auteur et al., année » à partir de trois) ; un lien vers une fiche porte ce nom, jamais une clé BibTeX nue. Pas de section décrivant les fichiers de travail, pas de chemin de dossier de travail, pas de renvoi à un document interne.

## Squelette

```markdown
# Axe K — Parcours, embranchements et différenciation

Quelles libertés de parcours aident l'étudiant ?

## Vue d'ensemble
…

## Historique du domaine
**1980-1995.** …

## K1 — Scénarios et vidéos à embranchements
…

## Ce que disent les fiches
Cette synthèse repose sur 17 fiches.

**1. Le contrôle par l'apprenant aide surtout les étudiants avancés.** … (niveau B ; [Auteur et al., 2015](cle2015.md)). **Nuancé** par [Auteur, 2020](cle2020.md) : …

## Règles
| Règle | Outil | Niveau | Fiches |
| --- | --- | --- | --- |
| … | Parcours | B | cle2015, cle2020 |

Niveaux : 2 B, 5 C, 3 D.

## Ce qui reste ouvert
- … Essai : …

## Références
Références complètes : `parcours.bib`.

| Réf. | Sous-axe | Apport | Priorité | Fiche |
| --- | --- | --- | --- | --- |
| `cle2015` — Auteur et al. | K2 | … | 1 | [fiche](cle2015.md) |
| `cle2019` — Auteur | K1 | en français : … | 1 | fiche à venir (ouvrage papier) |
```

## Textes publiés ou partagés

Fiches, pages de synthèse et `.bib` peuvent être partagés :

- l'utilisateur est « l'enseignant » ; aucun nom de personne, d'établissement, de parcours, de campus ni de cours réel (un établissement étudié par un article peut être cité) ;
- aucun lien ni mention d'un accès institutionnel personnel (proxy de bibliothèque, identifiants) ;
- typographie française : espace insécable avant ; : ! ? et à l'intérieur des guillemets.

Contrôle avant partage : rechercher les noms propres, les sigles d'établissement et les mots « proxy », « ezproxy », « login » dans les fichiers.
