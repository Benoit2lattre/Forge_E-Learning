# CapsuleForge — le fichier `chapitre.yaml` d'une capsule

Une capsule (un cours interactif ou un didacticiel) est décrite par un seul fichier, `chapitre.yaml`, rangé avec ses médias (`images/`, `audio/`) ; sa première ligne utile est `format: capsuleforge/2`. Il remplace l'ancien `capsule.yaml` (étapes et pas à action unique), que `capsuleforge convertir` (« Mettre à jour pour le lecteur actuel » dans l'Atelier Forge) reprend sans perte.

Statut : format écrit et vérifié par `scripts/capsuleforge/format_chapitre.py` (conversion, noms, plan par parcours, contrôles), lu par le lecteur de chapitre (`lecteur_chapitre.html`, construit par `construire_chapitre.py`). L'éditeur visuel lit encore l'ancien `capsule.yaml`.

## Les quatre niveaux

| Niveau | Rôle | Nom affiché |
| --- | --- | --- |
| Chapitre | le fichier : titre, langues, écran, réglages, parcours | |
| Partie | un bloc cohérent : `tronc`, `annexe` ou `exercice` | `B` |
| Section | 5 à 6 min au plus ; c'est l'« étape » d'un didacticiel | `B-S2` |
| Pas | une scène : un fond et ce qui s'y passe | `B-S2-P4` |

Les noms affichés suivent la place dans le fichier : lettre de la partie, rang de la section, rang du pas joué. Un pas écarté prend une décimale (`B-S2-P4.1`). Chaque partie, section et pas garde par ailleurs un `id` fixe, qui sert aux renvois et ne change jamais.

## Exemple commenté

```yaml
format: capsuleforge/2
titre: "Dimensionnement fiabiliste : la méthode Contrainte-Résistance"
langues: {source: fr, autres: [en]}
ecran: {largeur: 1440, hauteur: 1080}       # pixels des fonds
vue: [0, 40, 1440, 1000]                    # cadrage commun (facultatif) : [x, y, largeur, hauteur]
reglages:
  modes: [regarder, a_vous]                 # ce que le lecteur propose
  essais: 3                                 # essais avant de montrer la zone
  trajectoire: arc                          # ou « enregistree »
  retours: {juste: "Oui.", faux: "Pas tout à fait.", indice_apres: essais}   # messages par défaut
masques: [[0, 1534, 2558, 69]]              # zones floutées sur tous les fonds

parcours:                                   # des filtres sur le même contenu
  - {id: ensemble,  titre: "Vue d'ensemble",    annexes: aucune,       questions: proposees}
  - {id: detaillee, titre: "Lecture détaillée", annexes: a_la_demande, questions: proposees}
  - {id: immersive, titre: "Lecture immersive", annexes: integrees,    questions: obligatoires, exercices: true}
variantes:                                  # publics : même principe que les parcours
  - {id: ecole1, titre: "École 1"}

parties:
  - id: introduction
    titre: Introduction
    type: tronc                             # tronc | annexe | exercice
    place: debut                            # debut (ouvre le chapitre) | libre (ordre au choix) | fin
    sections: [...]
  - id: dimensionnement
    titre: Dimensionnement fiabiliste
    type: tronc
    place: libre
    prerequis: [introduction]
    sections:
      - id: defaillance
        titre: Probabilité de défaillance
        objectif: Relier l'écart entre Contrainte et Résistance à un risque
        source: {fichier: diaporama_source.pptx, diapos: [11], duree_s: 111}
        narration: |                        # le scénario ; ou {fr: "…", en: "…"}
          La défaillance survient quand la Contrainte dépasse la Résistance…
        audio: audio/defaillance.mp3        # facultatif
        arret: true                         # arrêt en fin de section
        ouverture: "À votre avis, que vaut le risque quand les deux moyennes sont égales ?"
        questions:                          # fin de section : renvois à la banque QuizForge
          - {banque: fiabilite_banque.yaml, id: Q12}
          - {banque: fiabilite_banque.yaml, etiquette: defaillance, nombre: 1}
        annexes: [lois_normales]            # annexe annoncée à la fin de cette section, avec retour ici
        pas:
          - id: p011
            fond: images/d11_e3.png         # diapositive, capture, image ; ou une courte vidéo
            vue: [200, 300, 900, 600]       # zoom sur ce pas (facultatif)
            source: {type: pptx, diapo: 11, etat: 3}
            phrases:                        # cours : le texte dit, phrase par phrase, calé sur le son
              - {debut_s: 0.85, fin_s: 11.2, texte: "Pour calculer cette probabilité de défaillance…"}
              - {debut_s: 12.2, fin_s: 20.2, texte: "Nous retenons des distributions gaussiennes.", pause_s: 1.5}
            duree_s: 12.5                   # durée en mode « regarder » ; absente = calculée
            objets:                         # chacun avec son début et sa durée dans le pas
              - {id: o1, type: spot, cadre: [620, 410, 240, 120], debut_s: 3.2, duree_s: 4}
              - {id: e1, type: apparition, fichier: images/d11_e4.png, phrase: 2, debut_s: 11.8}   # suit la phrase 2
              - {id: o2, type: bulle, texte: "L'aire commune mesure le risque : $P_f$", position: [700, 560]}
              - {id: o3, type: bouton, texte: "Voir le calcul", ouvre: lois_normales, parcours: [detaillee]}
  - id: lois_normales
    titre: Lois normales et indice de fiabilité
    type: annexe
    parcours: [detaillee, immersive]        # absent = tous les parcours
    exercice: {outil: exoforge, fiche: fiabilite_indice.yaml}
    sections: [...]
```

Un pas de didacticiel porte en plus les gestes attendus et les retours :

```yaml
          - id: p021
            fond: images/p021.png
            source: {type: captation, duree_ms: 2540, processus: FreeCAD.exe}
            objets:
              - {id: bulle, type: bulle, texte: "Validez avec **Entrée** ou un clic sur **OK**", position: [672, 924]}
            gestes:                         # n'importe lequel valide le pas ; le premier est montré en mode « regarder »
              - {type: touche, touches: Entrée}
              - {type: clic, zone: [1150, 882, 120, 48]}
            a_vous: {observer: false, indice: false}
            retours: {juste: "La cote est enregistrée dans la liste des contraintes.", faux: "Le champ est encore ouvert."}
          - id: p016
            ecarte: true                    # gardé dans le fichier, absent du lecteur
            raison: saisie partie dans la vue
            fond: images/p016.png
```

## Référence des champs

**Chapitre** : `format`, `titre`, `langues` (`source`, `autres`), `ecran` (`largeur`, `hauteur`, `echelle`), `vue`, `source`, `reglages` (`modes`, `essais`, `trajectoire`, `retours`), `calage` (`decalage_s`, `pause_s`, `debit_mots_min`, `ancre` : voir « Accrocher les objets aux phrases » ci-dessous), `masques`, `affichage` (format de la zone d'image du lecteur, `16:9` par défaut ; les fonds y sont calés sans déformation), `latex` (`fichiers` : préambule des équations du texte des diapositives, `ppt_commandes.tex` par défaut, cherché à côté du chapitre, dans `style/latex` et les profils ; `macros` : macros ajoutées ; le jeu de couleurs du profil de l'école remplace celui du préambule), `powerpoint` (`video` : taille des vidéos insérées, voir plus bas ; `masque` : `nu` par défaut, les formes du masque et les pieds de page sans champ sont cachés sur les images des diapositives ; `garder` pour un masque neutre, montré partout ; voir « Habiller dans PowerPoint » dans le [mode d'emploi](README.md)), `parcours`, `variantes`, `parties`, `image_finale`, `prononciation` (par langue, mots que la voix de synthèse prononce mal et ce qu'elle doit lire à la place : `{fr: {Mathis: Matisse}}` ; mots entiers, casse comprise ; les sous-titres, le volet « Texte » et le PDF gardent le mot écrit ; complète `data/capsuleforge/_voix/prononciation.yaml`, pour toutes les capsules, et `data/cours/<cours>/prononciation.yaml`, pour chaque cours dont `cours.yaml` cite la capsule ; la table la plus précise l'emporte), `texte_diapositives` (`false` : le volet « Texte » du lecteur ne recopie pas le texte des diapositives ; vrai par défaut, l'étudiant peut alors le masquer ; le PDF n'en dépend pas), `diaporamas` (sources de la capsule : `[{fichier, chemin, vues}]`, `chemin` relatif au chapitre, `vues` : identifiants des diapositives déjà vues, pour signaler les nouvelles ; écrit par la reprise et l'écran « Organiser la capsule » ; remplace `powerpoint.vues`), `voix` (voix de la capsule par langue : `{fr: {moteur, nom, vitesse}}` ; écrite par `capsuleforge voix` sur tout le chapitre ou à la première voix d'une langue), `cameo` (`position` : `bas-droite` par défaut, `bas-gauche`, `haut-droite`, `haut-gauche`, ou `aucune` : webcam gardée mais non montrée ; `taille` : part de la largeur de l'image, 0,22 par défaut ; `forme` : `rond` ou `rectangle` ; écrit par `capsuleforge cameo`).

**Parcours** : `id`, `titre`, `annexes` (`aucune`, `a_la_demande`, `integrees`), `questions` (`aucune`, `proposees`, `obligatoires`), `exercices`.

**Partie** : `id`, `titre`, `type`, `place`, `prerequis`, `parcours`, `variantes`, `exercice`, `sections`.

**Exercice** (sur une partie, seul ou en liste) : `outil` (`exoforge`, valeur par défaut), `fiche` (fiche ExoForge, cherchée à côté du chapitre puis dans `data/exoforge`), `titre` (sinon celui de la fiche), `objectif`, `duree_min` (sinon 1,5 min par étape de la fiche), `poids` dans la note SCORM (une question pèse 1 ; par défaut la durée en minutes ; 0 = hors note). À la construction, la fiche est construite par ExoForge si besoin et l'exercice devient la dernière section de la partie (nom `B-Ex`). Une annexe peut ainsi porter du cours et un exercice ; une partie de type `exercice` peut n'avoir aucune section. L'exercice n'est proposé que par les parcours `exercices: true` ; il est appelé comme une annexe (`annexes: [id]` sur une section). Le lecteur l'affiche dans un cadre et lui sert d'API SCORM 1.2 : l'exercice compte comme fait quand il est terminé, avec son score (meilleur, dernier, nombre de fois) et ses réponses gardés dans le navigateur.

**Section** : `id`, `titre`, `objectif`, `source` (`extraits` : suite ordonnée `[{fichier, diapos, sids, chemin}]`, les diapositives prises dans chaque diaporama, dans l'ordre de la section, un même diaporama pouvant revenir ; `diapos` : numéros actuels, `sids` : identifiants PowerPoint qui ne changent pas, `chemin` : où le diaporama a été repris, relatif au chapitre ; `duree_s` : durée notée à la reprise. L'ancienne forme `source: {fichier, diapos, chemin}` est lue et convertie), `narration`, `audio`, `arret`, `ouverture`, `questions`, `annexes`, `variantes`, `sauf`, `pas`.

**Pas** : `id`, `fond`, `fond_pour`, `vue`, `source`, `narration`, `fin` (fin du pas, voir plus bas), `phrases` (`debut_s`, `fin_s`, `texte`, `pause_s`, `variantes`, `sauf`, `pour`, `audio_pour`), `variantes`, `sauf`, `audio`, `duree_s`, `voix`, `texte_diapo` (texte de la diapositive, écrit par `capsuleforge pptx` : blocs `{texte, titre: true}`, `{texte, niveau}`, `{formule}` en LaTeX, `{cellules: [[{texte}…]…]}` ; `liens` : `[{texte, url}]` d'un paragraphe ; `etat` : clic à partir duquel le bloc est visible ; `cas` et `publics` : bloc d'une forme « cf édition » ou « cf nu » ; textes traduisibles `{fr: …, en: …}`), `objets`, `gestes`, `a_vous` (`observer`, `indice`), `retours` (`juste`, `faux`), `ecarte`, `raison`.

**Pas vidéo** : `video` = `{fichier: videos/<nom>.mp4, debut_s, fin_s}` (extrait de la vidéo joué pendant le pas) ; le pas garde `fond` (image d'affiche), `audio` (son de l'extrait, horloge du pas), `duree_s`, `phrases` et `objets` comme une diapositive ; `source: {type: video, fichier, debut_s, fin_s}` (instants dans le fichier d'origine). Écrit par `capsuleforge video`. `camera` = `{fichier: videos/<nom>_camera.mp4, debut_s, fin_s}` : webcam filmée en même temps (caméo), même découpage que `video` (écrit par `capsuleforge filmer --webcam`) ; le lecteur la montre en médaillon, calée sur la vidéo (bouton « Caméo », touche V) ; `position`, `taille` et `forme` sur un pas remplacent ceux du chapitre.

**Langues** : tout texte (titre, objectif, ouverture, texte d'une phrase, narration, texte d'un objet) peut être une chaîne (langue source) ou `{fr: …, en: …}` ; `langues.autres` liste les langues traduites (écrit par `traduire --importer`). `voix.<langue>` d'un pas (écrit par `capsuleforge voix`) : `audio`, `duree_s`, `phrases` (une paire [début, fin] par phrase du pas, dans le son synthétisé), `moteur`, `nom`, `empreinte` (texte + voix : refait si elle change), `date`. `voix.<langue>` porte aussi `vitesse` et `precedente` (la voix d'avant le dernier remplacement, avec son texte : `capsuleforge voix --revenir`). Un pas dont le son source est synthétisé porte `source.voix: synthese` (et `voix_moteur`, `voix_nom`, `voix_vitesse`, `voix_empreinte`, `voix_precedente`). Les sons de synthèse s'appellent `audio/voix/<pas>.<langue>.<empreinte>.wav`. Un pas repris d'un diaporama porte `source.sid` (identifiant PowerPoint de sa diapositive) et `source.diapo` (son numéro actuel) ; son `id` (`d16`, `d16a`) ne change plus. Un pas repris d'un diaporama sans enregistrement porte `source.phrases_notes` (empreinte des phrases tirées des notes : une nouvelle reprise les remplace si elles n'ont pas été retouchées) et, s'il y en a, `source.notes_enseignant` (textes `[note] … [/note]` des notes, ni dits ni affichés).

**Objet** : `id`, `type`, `forme` (`ellipse` pour un spot ou un cadre ; rectangle sinon), `texte`, `position`, `cadre`, `trajet`, `ouvre`, `fichier`, `couleur`, `phrase`, `ancre`, `decalage_s`, `debut_s`, `duree_s`, `origine`, `modes`, `parcours`. Types : `bulle`, `texte`, `formule`, `cadre`, `spot`, `fleche`, `pointeur`, `image`, `video`, `bouton`, `apparition`, `cache`.

**Geste** : `type`, `zone`, `point`, `arrivee`, `crans`, `texte`, `accepte`, `tolerance`, `touches`, `cible` (`nom`, `type`, `origine`, `dans`), `trajectoire`, `trajet`. Types : `clic`, `double_clic`, `clic_droit`, `clic_milieu`, `glisser`, `molette`, `saisie`, `touche`.

Un texte (titre, narration, bulle, retour) est une chaîne dans la langue source, ou un dictionnaire par langue.

**Variantes** : une capsule reste nue (aucun établissement nommé) ; ce qui ne vaut que pour un public (une école, un client) le dit, et la construction le retient ou non selon les variantes actives : `construire --variante ecole1,aero`, ou avec `--cours` celles de la déclinaison (école, parcours) et de l'édition (année, groupe). Plusieurs variantes sont actives ensemble : un élément « seulement pour » est gardé si l'une d'elles est active, un élément « retiré pour » disparaît si l'une d'elles l'est, un remplacement vient de la première variante active qui en a un.

| Clé | Sur | Effet |
| --- | --- | --- |
| `variantes: [psa]` | partie, section, pas, phrase | seulement pour ces variantes ; absent de la capsule nue |
| `sauf: [psa]` | partie, section, pas, phrase | retiré pour ces variantes |
| `pour: {psa: "…"}` | phrase | autre texte pour cette variante (sous-titres, texte de la section) |
| `audio_pour: {psa: audio/….wav}` | phrase | son de remplacement de la phrase ; sans lui, le son dit encore l'ancienne phrase (signalé) |
| `fond_pour: {psa: images/….png}` | pas | autre image pour cette variante |
| `{zone: [x, y, l, h], variantes: […]}` ou `sauf` | masque | zone floutée selon la variante |

Une phrase retirée coupe son extrait de narration (de son début au début de la suivante) dans le son du pas et dans les voix de synthèse des autres langues ; les phrases, apparitions et objets qui suivent sont recalés. Un pas vidéo garde son film : seuls ses sous-titres changent. Dans l'écran de relecture, le bouton « Public » de chaque phrase règle `variantes`, `sauf` et `pour`.

### Fin du pas

Par défaut, un pas finit avec sa voix, prolongée jusqu'à la fin de ses vidéos insérées qui ne bouclent pas, plus 0,5 s : une vidéo n'est jamais coupée. La clé `fin` du pas la règle autrement :

```yaml
fin: {video: v20, decalage_s: 1}     # 1 s après la fin de la vidéo v20
fin: {phrase: 3, decalage_s: 0.5}    # 0,5 s après la fin de la ligne 3 (0,5 s par défaut)
fin: {instant_s: 24}                  # à 24 s
```

Le lecteur continue le pas en silence après la voix jusqu'à sa fin (pause, piste et vitesse comprises) ; une fin plus tôt que la voix la coupe. Dans une autre langue, la même règle s'applique aux instants de sa voix. La balise `[fin]` (ou `[fin 2 s]`) des notes la fixe après la ligne qui la précède.

### Vidéo insérée dans une diapositive

Une vidéo posée sur une diapositive (Insertion, Vidéo) devient, à la reprise, un objet `video` du pas :

```yaml
- {id: v20, type: video, origine: pptx, fichier: videos/d07_v20.mp4, cadre: [297, 477, 1114, 458],
   apparait: e5, phrase: 6, debut_s: 66.1, duree_s: 10.0,
   affiche: images/d07_v20_debut.png, finale: images/d07_v20_fin.png}
```

`cadre` : sa place sur la diapositive (pixels de l'écran du chapitre) ; `apparait` : l'apparition avec laquelle elle se montre (absente : dès le début du pas) ; `debut_s` : son départ, une action comme un clic d'animation (accrochable à une ligne) ; `avec` : lancée dans le même clic qu'une apparition, ou `debut` ; `duree_s` : sa durée ; `affiche` : sa première image, montrée avant le départ ; `finale` : sa dernière image, montrée après la lecture et dans le PDF. Options de lecture reprises de PowerPoint : `boucle` (en boucle jusqu'à la fin du pas), `plein_ecran` (lue en plein écran, à la place de la diapositive ; le PDF garde l'image dans sa zone), `masquer` (rien de la vidéo en dehors de la lecture : c'est l'image posée à sa place sur la diapositive qui tient la zone, dans le lecteur comme dans le PDF), `rembobiner` (après la lecture, la première image au lieu de la dernière). Le fond et les images d'apparition sont exportés sans la vidéo. La vidéo est recadrée comme dans PowerPoint, sans son, à la taille du réglage `powerpoint: {video: standard | fine | source}` (`fine` par défaut : 1,5 fois la zone ; `standard` : la zone ; `source` : toute la définition de la vidéo recadrée).

### Accrocher les objets aux phrases

Un objet (apparition, spot, cadre, pointeur…) peut être accroché à une phrase du texte dit au lieu d'un instant fixe : `phrase` (numéro de la phrase dans le pas, à partir de 1), `ancre` (`debut`, par défaut, ou `fin` de la phrase) et `decalage_s` (en secondes, négatif pour avancer ; réglage du chapitre s'il est absent). Son instant suit alors la phrase : une nouvelle voix, une phrase coupée ou fondue dans une autre, une pause ajoutée le déplacent sans rien retoucher. `debut_s` reste écrit, recalculé à la construction, à la voix de synthèse et à la relecture ; un objet sans `phrase` garde son `debut_s`. Dans une autre langue, l'objet suit la même phrase dans la voix de cette langue.

Une phrase peut porter `pause_s` : le silence à laisser après elle. Sans voix, les instants des phrases sont estimés d'après le débit de la langue.

Réglages par défaut, modifiables par chapitre :

```yaml
calage:
  decalage_s: -0.4             # l'objet apparaît juste avant d'être nommé
  pause_s: 0.4                 # silence après chaque phrase
  debit_mots_min: {fr: 150, en: 160}   # sans voix ; aussi pour une voix enregistrée
```

`capsuleforge accrocher <chapitre>` accroche les objets d'un chapitre existant : chaque objet est rattaché à la phrase qu'il annonce (elle commence dans la seconde qui suit) ou, à défaut, à celle qu'il illustre (elle est en cours), avec le décalage observé. Il faut que les phrases aient des instants (voix ou transcription). `--essai` montre le résultat sans rien écrire, `--sections` limite à des parties ou sections, `--remplacer` refait les accroches existantes.

## Règles

- L'introduction (`place: debut`) ouvre le chapitre, la conclusion (`place: fin`) le ferme ; les parties `libre` se suivent dans l'ordre choisi par l'étudiant.
- Une annexe est appelée depuis une section (`annexes:`) ou depuis un bouton d'un pas (`ouvre:`). Selon le parcours, elle est absente, ouverte à la demande ou insérée à son premier point d'appel.
- Un pas sans geste se regarde ; un pas avec gestes se refait en mode « à vous ».
- Les retours par défaut sont ceux des réglages ; un pas ne les redéfinit que s'il le mérite.
- Le texte dit pendant un pas est porté par ses `phrases` horodatées : c'est la seule source de la narration et des sous-titres. `narration` ne sert qu'à un pas sans son (scénario écrit avant l'enregistrement) ; `capsuleforge relire` la découpe en phrases et la retire.
- Un `pointeur` qui porte un `trajet` (liste de points) parcourt cette ligne brisée pendant sa durée. `origine: pptx` marque un objet dessiné dans PowerPoint (forme nommée « cf spot », « cf cadre », « cf pointeur ») : `capsuleforge pptx` relit sa forme et garde ses réglages de temps.
- Un `spot` éclaire son `cadre` et assombrit le reste (plusieurs spots au même instant percent le même voile) ; un `pointeur` est un point lumineux à sa `position` ; un `cache` recouvre son `cadre` de sa `couleur` depuis le début du pas et pendant `duree_s` : il sert à faire apparaître plus tard une zone que le diaporama montre d'emblée.
- Une `image` montre son `fichier` (relatif au chapitre, par exemple un avatar du cours : `../../cours/<cours>/avatars/<nom>.png`) dans son `cadre`, transparence gardée, au-dessus du voile des spots ; une `bulle` accrochée à une phrase ou datée (`phrase` ou `debut_s`) affiche son `texte` (traduisible) dans son `cadre`, la hauteur suivant le texte. Une bulle sans instant reste celle d'un didacticiel.
- Les `questions` d'une section renvoient à une banque QuizForge (`…_banque.yaml`), cherchée à côté du chapitre puis dans `data/quizforge` : `id` désigne une question par son titre, `etiquette` toutes celles qui portent ce tag, `nombre` combien en tirer au hasard (toutes par défaut). Le lecteur joue les types vrai/faux, QCM et numérique.
- Durée d'une section : celle de la source si elle est connue, sinon le plus long de la narration (150 mots par minute) et de la somme des pas. Au-delà de 6 min, `verifier` le signale.

## Commandes

```
capsuleforge convertir tuto1                  capsule.yaml -> chapitre.yaml (l'original n'est pas touché)
capsuleforge plan fiabilite                   plan par parcours : noms, durées, annexes, questions
capsuleforge plan fiabilite --parcours immersive --variante ecole1
capsuleforge relire fiabilite                 relecture dans le navigateur : son, texte phrase par phrase, apparitions
capsuleforge accrocher fiabilite --essai      accrocher les objets aux phrases (essai : rien n'est écrit)
capsuleforge diagnostic cours.pptx            degré de préparation du diaporama (guide « Préparer son diaporama »)
capsuleforge verifier fiabilite               contrôles des deux formats
capsuleforge diaporama Fiab_v2.pptx --chapitre fiabilite --ancien Fiab.pptx   la capsule passe à une autre version du diaporama
capsuleforge traduire fiabilite --langue en --moteur argos --sections s03 --estimer   ce que le moteur traduirait
capsuleforge voix fiabilite --langue fr --revenir --sections s03                     voix précédente de ces pas
```

## Correspondance avec l'ancien `capsule.yaml`

| `capsule.yaml` | `chapitre.yaml` |
| --- | --- |
| `etapes` | les `sections` d'une partie unique `principale` |
| `pas.image` | `pas.fond` |
| `pas.action` + `cible.cadre` + `point`… | premier élément de `pas.gestes` (`type`, `zone`, `point`…) |
| `pas.ou` | éléments suivants de `pas.gestes` |
| `pas.bulle`, `bulle_position` | objet `bulle` (`texte`, `position`) |
| `action: montrer` | pas sans geste, objet `cadre` |
| `lecture_s` | `duree_s` |
| `ignorer`, `raison` | `ecarte`, `raison` |
| `observer`, `indice` | `a_vous` |
| `retour_juste`, `retour_faux` | `retours` |
| `reglages.mode` | `reglages.modes` |
| `duree_ms`, `processus` | `source` du pas |

Licence : GPL v3 (code), CC BY-NC-SA (contenus).
