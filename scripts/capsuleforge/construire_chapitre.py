"""CapsuleForge — construction du lecteur d'un chapitre (format 2) : de ``chapitre.yaml`` à ``index.html``.

Sortie : ``<sortie>/index.html`` (lecteur autonome, données incluses : s'ouvre aussi depuis le disque),
``<sortie>/images/`` (WebP par défaut) et ``<sortie>/audio/`` (MP3 mono par défaut, WAV recopié si la conversion
n'est pas possible). Rien n'est supprimé dans la sortie ; un média déjà converti et plus récent que sa source
est gardé.

Le lecteur joue les pas d'une section à la suite : image de départ, apparitions, sous-titres tirés des phrases,
spots, cadres, pointeurs et caches. Les parcours du chapitre filtrent le plan (annexes absentes, à la demande
ou intégrées). En fin de section, il pose les questions tirées de la banque QuizForge désignée par la section
(vrai/faux, QCM, numérique), avec leurs rétroactions.

Une partie peut porter un exercice ExoForge (``exercice: {outil: exoforge, fiche: …yaml}``, ou une liste) : la fiche
est construite par ``scripts/exoforge/build.py`` si ``dist/exoforge/<id>/`` manque ou est plus ancien qu'elle ou que le
moteur, ses fichiers sont recopiés dans ``<sortie>/exercices/<id>/``, et l'exercice devient la dernière section de la
partie. Le lecteur l'affiche dans un cadre et lui fournit une API SCORM 1.2 : score, réussite et réponses sont
gardés dans le navigateur (jauge « Pratique », journal « exercices »).

Paquets SCORM 2004 (option ``scorm``) : « chapitre » = un paquet pour tout le chapitre ; « parties » = un paquet par partie
du tronc, avec les annexes et exercices qu'elle appelle ; « tout » = les deux. Dans une plateforme (Moodle), le lecteur
y garde l'avancement (``cmi.suspend_data``), renvoie l'achèvement (sections du tronc vues), une note = la pratique en %
pondérée (question : poids 1, 1 si juste au moins une fois ; exercice : ``poids`` de l'entrée ``exercice``, par défaut sa
durée en minutes, fois son meilleur score ; poids 0 = hors note) et une interaction par section vue, question
répondue et réponse d'exercice. Paquets écrits à côté de la sortie : ``<nom>_scorm2004.zip``, ``<nom>_<lettre>_<id>_scorm2004.zip``.
Option ``scorm_version="1.2"`` : mêmes paquets au format SCORM 1.2 (``…_scorm12.zip``), le seul que Moodle prend
officiellement en charge ; l'avancement gardé est alors limité à 4 096 caractères (les plus anciennes sections vues
sont oubliées au-delà) et il n'y a ni mesure de progression ni description des interactions.
Licence : GPL v3.
"""
from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import calage as CAL
import format_chapitre as F
import voix as voix_mod

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "commun"))
import trad_cours as TRC  # noqa: E402  (traduction du cours : textes de l'édition, adresses des liens)

DEBIT_MP3 = 64000            # mono : 0,48 Mo par minute
OBJETS = ("spot", "cadre", "pointeur", "cache", "image", "bulle")


def superpose(o: dict) -> bool:
    """Objet dessiné par le lecteur sur la diapositive. Une bulle sans instant (ni ``debut_s`` ni ``phrase``) est celle
    d'un didacticiel : elle n'est pas superposée mais jouée par le didacticiel (``didacticiel``)."""
    if o.get("type") == "bulle" and o.get("debut_s") is None and o.get("phrase") is None:
        return False
    return o.get("type") in OBJETS


def _mp3(src: Path, dst: Path, debit: int = DEBIT_MP3) -> None:
    """Convertit un son en MP3 mono avec PyAV (bibliothèque « av », déjà là pour la transcription)."""
    import av
    with av.open(str(src)) as entree, av.open(str(dst), "w", format="mp3") as sortie:
        piste = entree.streams.audio[0]
        taux = piste.rate if piste.rate in (16000, 22050, 24000, 32000, 44100, 48000) else 44100
        flux = sortie.add_stream("libmp3lame", rate=taux)
        flux.bit_rate = debit if taux >= 32000 else min(debit, 48000)
        try:
            flux.layout = "mono"
        except Exception:
            pass
        reech = av.AudioResampler(format=flux.format.name if flux.format else "s16p", layout="mono", rate=taux)
        for trame in entree.decode(piste):
            for t in reech.resample(trame):
                for paquet in flux.encode(t):
                    sortie.mux(paquet)
        for t in reech.resample(None):
            for paquet in flux.encode(t):
                sortie.mux(paquet)
        for paquet in flux.encode(None):
            sortie.mux(paquet)


MINUTES_PAR_ETAPE = 1.5      # durée estimée d'un exercice ExoForge, faute de `duree_min`


#: clés d'une fiche ExoForge dont la valeur est un texte affiché (traduisible) ; ``entetes`` et ``options`` : listes de textes
TEXTES_FICHE = {"titre", "cours", "message", "texte", "enonce", "indice", "solution", "retour", "retour_juste",
                "retour_faux", "explication", "etiquette", "alt", "entetes", "options"}

#: textes de l'interface du moteur ExoForge (littéraux du code de la page), par langue ; le reste reste en français
UI_EXOFORGE = {"en": [
    ("'Valider'", "'Check'"), ("'Vérifier'", "'Check'"), ("'Continuer'", "'Continue'"), ("'Exact.'", "'Correct.'"),
    ("'Ce n’est pas la bonne réponse.'", "'This is not the right answer.'"),
    ("'Ce n’est pas la bonne valeur.'", "'This is not the right value.'"),
    ("'La bonne réponse est indiquée en vert.'", "'The right answer is shown in green.'"),
    ("'Une partie seulement de votre réponse est juste.'", "'Only part of your answer is correct.'"),
    ("'Plusieurs réponses possibles.'", "'Several answers possible.'"),
    ("'Entrez un nombre.'", "'Enter a number.'"),
    ("'Entrez un nombre ou une fraction, par exemple 0,25 ou 1/4.'", "'Enter a number or a fraction, for example 0.25 or 1/4.'"),
    ("'Votre réponse (ex. 0,25 ou 1/4)'", "'Your answer (e.g. 0.25 or 1/4)'"), ("'Votre réponse'", "'Your answer'"),
    ("'Besoin d’un rappel de méthode ?'", "'Need a reminder of the method?'"),
    ("'Recommencer avec de nouvelles données'", "'Start again with new data'"),
    ("'Tout afficher sans écouter'", "'Show everything without listening'"), ("'Tout afficher'", "'Show everything'"),
    ("'Description textuelle du graphique'", "'Text description of the graph'"),
    ("'Lire la courbe pour une valeur donnée'", "'Read the curve at a given value'"),
    ("'Se complète au fil des questions.'", "'Fills in as you answer the questions.'"),
    ("'Écouter (synthèse vocale)'", "'Listen (speech synthesis)'"), ("'Écouter ce commentaire'", "'Listen to this commentary'"),
    ("'Écouter le commentaire'", "'Listen to the commentary'"), ("'Transcription du commentaire'", "'Commentary transcript'"),
    ("'Avancement du commentaire'", "'Commentary progress'"), ("'↺ Réécouter'", "'↺ Listen again'"),
    ("'▶ Écouter'", "'▶ Listen'"), ("'🔊 Écouter'", "'🔊 Listen'"), ("'Réécouter la partie '", "'Listen again to part '"),
    ("`${nbT} essais.`", "`${nbT} attempts.`"), ("'Partie')", "'Part')"), ("'Lire')", "'Read')"),
    ("'Modèle'", "'Model'"), ("'Valeur'", "'Value'"), ("' mégapascals'", "' megapascals'"),
    ("'<b>Correction</b> : '", "'<b>Solution</b>: '"), ("'<br><i>Indice</i> : '", "'<br><i>Hint</i>: '"),
    ("`Essai ${essai} sur ${nbT} : réessayez.`", "`Attempt ${essai} of ${nbT}: try again.`"),
    ("`Score : ${Math.round(pc)} / 100`", "`Score: ${Math.round(pc)} / 100`"),
    ("`Tentatives : ${nbT}`", "`Attempts: ${nbT}`"), ("`Tentatives restantes : ${reste}`", "`Attempts left: ${reste}`"),
    ('<html lang="fr">', '<html lang="en">'),
]}


def textes_fiche(obj, chemin: str = ""):
    """Produit ``(chemin, texte)`` pour chaque texte affiché d'une fiche ExoForge (clés de :data:`TEXTES_FICHE`).

    Le chemin suit la structure de la fiche (``etapes/2/options/1/retour``) ; il sert de clé de traduction
    (``exercice/<id>/<chemin>``) et retrouve le même texte dans la configuration incluse dans la page construite.
    """
    if isinstance(obj, dict):
        for k, v in obj.items():
            c = f"{chemin}/{k}" if chemin else str(k)
            if k in TEXTES_FICHE and isinstance(v, str) and v.strip():
                yield c, v
            elif k in ("entetes", "options") and isinstance(v, list):
                for i, x in enumerate(v):
                    if isinstance(x, str) and x.strip():
                        yield f"{c}/{i}", x
                    else:
                        yield from textes_fiche(x, f"{c}/{i}")
            elif isinstance(v, (dict, list)):
                yield from textes_fiche(v, c)
    elif isinstance(obj, list):
        for i, x in enumerate(obj):
            yield from textes_fiche(x, f"{chemin}/{i}")


def _poser(obj, chemin: str, valeur) -> None:
    parties = chemin.split("/")
    for p in parties[:-1]:
        obj = obj[int(p)] if isinstance(obj, list) else obj[p]
    dernier = parties[-1]
    if isinstance(obj, list):
        obj[int(dernier)] = valeur
    else:
        obj[dernier] = valeur


def page_traduite(code: str, ident: str, langue: str, d: dict, perimees: list) -> str | None:
    """Renvoie la page d'un exercice ExoForge traduite (textes de la fiche, interface du moteur), ou ``None`` sans traduction.

    ``d`` : éléments du fichier de traduction (clé → élément). Les sons du commentaire (langue source) sont retirés.
    """
    m = re.search(r'(<script id="config" type="application/json">)(.*?)(</script>)', code, re.S)
    if not m:
        return None
    cfg = json.loads(m.group(2))
    n = 0
    for chemin, texte in list(textes_fiche(cfg)):
        e = d.get(f"exercice/{ident}/{chemin}")
        if not e:
            continue
        if e.get("source") != " ".join(texte.split()):
            perimees.append(f"exercice/{ident}/{chemin}")
            continue
        _poser(cfg, chemin, e["cible"])
        n += 1
    if not n:
        return None
    for k in ("audios", "transcriptions", "reperes"):
        if k in cfg:
            cfg[k] = {}
    js = json.dumps(cfg, ensure_ascii=False, indent=1).replace("</", "<\\/")
    page = code[:m.start(2)] + js + code[m.end(2):]
    for a, b in UI_EXOFORGE.get(langue, []):
        page = page.replace(a, b)
    return page


def _traduction_fiche():
    """Module ExoForge des traductions de fiches (``scripts/exoforge/traduction_fiche.py``)."""
    import sys
    d = str(ICI.parent / "exoforge")
    if d not in sys.path:
        sys.path.insert(0, d)
    import traduction_fiche
    return traduction_fiche


def fiche_exoforge(nom: str, dossier: Path) -> Path | None:
    """Renvoie le chemin d'une fiche ExoForge, cherchée à côté du chapitre puis dans ``data/exoforge`` (``None`` si absente)."""
    f = dossier / nom
    if f.is_file():
        return f
    racine = dossier.parent.parent / "exoforge"
    trouves = sorted(racine.rglob(Path(nom).name)) if racine.is_dir() else []
    return trouves[0] if trouves else None


PREFIXE_EXERCICE = re.compile(r"^\s*(?:exercice|exercise)\s*:\s*", re.IGNORECASE)   # \s couvre les espaces insécables


def sans_prefixe_exercice(titre: str) -> str:
    """Titre d'une fiche ExoForge sans « Exercice : » en tête : le lecteur l'ajoute déjà devant le titre."""
    return PREFIXE_EXERCICE.sub("", titre or "").strip()


def enonce_imprimable(cfg: dict) -> dict:
    """Énoncé d'un exercice ExoForge pour le PDF : le « rappel » (données : texte, image, formules, tableau) et les
    questions. Une étape répétée compte une fois (``fois``) ; parmi les étapes conditionnelles (``si``), seules celles
    de la première condition rencontrée sont gardées (``variantes`` vrai : l'exercice en ligne en propose d'autres)."""
    def textes(x):
        return [str(x)] if isinstance(x, (str, int, float)) else []

    r = cfg.get("rappel") or {}
    enonce = {}
    if r:
        T = r.get("tableau") or {}
        lignes = T.get("lignes") if isinstance(T.get("lignes"), list) else []
        enonce = {"titre": F.texte(r.get("titre") or ""), "texte": F.texte(r.get("texte") or ""),
                  "image": r.get("image") or "", "ordre": r.get("ordre") or ["texte", "image", "formules", "tableau"],
                  "formules": [f.get("tex") if isinstance(f, dict) else str(f) for f in r.get("formules") or [] if f],
                  "tableau": {"entetes": [str(x) for x in T.get("entetes") or []],
                              "lignes": [[str(c) for c in (l if isinstance(l, list) else [l])] for l in lignes]} if T else {}}
    questions, premiere, variantes = [], None, False
    for e in cfg.get("etapes") or []:
        if e.get("si"):
            variantes = True
            premiere = premiere or e["si"]
            if e["si"] != premiere:
                continue
        if e.get("type") == "info" or not (e.get("enonce") or e.get("options")):
            continue
        if e.get("note") is False and e.get("type") == "choix" and any((o or {}).get("pose") for o in e.get("options") or []
                                                                    if isinstance(o, dict)):
            variantes = True                     # choix de méthode : il oriente la suite, il n'appelle pas de réponse écrite
            continue
        opts = [o.get("texte") if isinstance(o, dict) else str(o) for o in e.get("options") or []]
        try:
            fois = int(e.get("repeter") or 1)
        except (TypeError, ValueError):
            fois = 1
        variantes = variantes or "{=" in str(e.get("enonce") or "") + str(e.get("titre") or "")
        questions.append({"titre": F.texte(e.get("titre") or ""), "enonce": F.texte(e.get("enonce") or ""),
                          "options": [F.texte(o) for o in opts if o], "fois": fois})
    variantes = variantes or "{=" in str(enonce)
    return {"enonce": enonce, "questions": questions, "variantes": variantes}


def exercices_partie(p: dict, dossier: Path, sortie: Path, journal=print, trad_ext: dict | None = None,
                     perimees: list | None = None, profil: str | None = None) -> list[dict]:
    """Renvoie les exercices ExoForge d'une partie sous forme de sections « exercice » du lecteur (HTML de l'exercice inclus).

    Chaque fiche est construite si besoin (``scripts/exoforge/build.py``) et ses fichiers sont recopiés dans
    ``<sortie>/exercices/<id>/`` ; une fiche introuvable ou qui ne se construit pas est signalée et ignorée.
    ``trad_ext`` (langue → éléments ``exercice/…`` des fichiers de traduction) ajoute une page traduite par langue
    (``html_tr``) et le titre traduit de la section (``tr``). ``profil`` : charte de l'école de l'édition (habillage),
    appliquée à l'exercice comme au lecteur ; l'exercice est reconstruit quand le profil change.
    """
    import yaml
    refs = p.get("exercice") or []
    refs = [refs] if isinstance(refs, dict) else list(refs)
    depot = ICI.parent.parent
    moteur = depot / "scripts" / "exoforge" / "moteur" / "exercice.html"
    sections = []
    for ref in refs:
        if not isinstance(ref, dict) or (ref.get("outil") or "exoforge") != "exoforge" or not ref.get("fiche"):
            journal(f"  partie {p.get('id')} : exercice ignoré ({ref})")
            continue
        fiche = fiche_exoforge(ref["fiche"], dossier)
        if not fiche:
            journal(f"  partie {p.get('id')} : fiche ExoForge introuvable « {ref['fiche']} » (exercice ignoré)")
            continue
        cfg = yaml.safe_load(fiche.read_text(encoding="utf-8")) or {}
        ident = cfg.get("id") or fiche.stem
        construit = depot / "dist" / "exoforge" / ident
        page = construit / "index.html"
        sources = [fiche] + ([moteur] if moteur.is_file() else [])
        temoin = construit / ".profil_capsule"
        meme_profil = (temoin.read_text(encoding="utf-8") if temoin.is_file() else "") == (profil or "")
        if not page.is_file() or not meme_profil or page.stat().st_mtime < max(f.stat().st_mtime for f in sources):
            journal(f"  exercice {ident} : construction ExoForge" + (f" (profil {profil})" if profil else "") + "…")
            r = subprocess.run([sys.executable, str(depot / "scripts" / "exoforge" / "build.py"), str(fiche)]
                               + (["--profil", profil] if profil else []),
                               cwd=str(depot), capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode or not page.is_file():
                journal(f"  exercice {ident} : construction impossible (exercice ignoré)\n"
                        + "\n".join("    " + l for l in (r.stdout + r.stderr).strip().splitlines()[-8:]))
                continue
            temoin.write_text(profil or "", encoding="utf-8")
        cible = sortie / "exercices" / ident
        for f in construit.rglob("*"):                   # mathjax.js, médias ; la page est incluse dans le lecteur
            if f.is_file() and f.name not in ("index.html", "imsmanifest.xml"):
                d = cible / f.relative_to(construit)
                if not (d.is_file() and d.stat().st_mtime >= f.stat().st_mtime and d.stat().st_size == f.stat().st_size):
                    d.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, d)
        code = page.read_text(encoding="utf-8")
        code = code.replace("<head>", '<head>\n<base href="__BASE__">', 1)    # adresse absolue posée par le lecteur
        etapes = len(cfg.get("etapes") or [])
        duree = ref.get("duree_min") or max(3, round(etapes * MINUTES_PAR_ETAPE))
        html_tr, tr_titre = {}, {}
        TF = _traduction_fiche()
        for l, d in (trad_ext or {}).items():
            df = TF.traductions(fiche, l)                # traduction de la fiche (relue avec ExoForge) : elle fait foi
            if df:
                pf: list = []
                t = TF.page_traduite(code, df, l, pf, liens=TF.liens_fiche(fiche, l))
                if perimees is not None:
                    perimees.extend(f"{fiche.name} › {c}" for c in pf)
                e = df.get("titre")
            else:
                t = page_traduite(code, ident, l, d, perimees if perimees is not None else [])
                e = d.get(f"exercice/{ident}/titre")
            if t:
                html_tr[l] = t
            if e and not ref.get("titre"):
                tr_titre[l] = {"titre": sans_prefixe_exercice(e["cible"])}
        titre = ref.get("titre") or sans_prefixe_exercice(F.texte(cfg.get("titre") or "")) or ident
        sections.append({"id": "exo-" + ident, "titre": F.texte(titre), "tr": tr_titre,
                         "objectif": F.texte(ref.get("objectif") or ""), "ouverture": "", "arret": True, "annexes": [],
                         "questions": 0, "lots": [], "duree_s": float(duree) * 60, "pas": [],
                         "exercice": {"id": ident, "base": f"exercices/{ident}/", "etapes": etapes, "html": code, "html_tr": html_tr,
                                      "impression": enonce_imprimable(cfg),
                                      "poids": float(ref["poids"]) if ref.get("poids") is not None else float(duree)}})
        journal(f"  exercice {ident} ({etapes} étapes, ~{duree} min, poids {sections[-1]['exercice']['poids']:g}) dans la partie {p.get('id')}")
    return sections


TYPES_QUESTION = ("vf", "qcm", "numerique")


def _manifeste_2004(ident: str, titre: str, fichiers: list[str]) -> str:
    """Renvoie le ``imsmanifest.xml`` SCORM 2004 (4e édition) : un seul SCO, le lecteur."""
    e = lambda t: html.escape(t, quote=True)
    lignes = "\n".join(f'      <file href="{e(f)}"/>' for f in fichiers)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="CF_{e(ident)}" version="1"
  xmlns="http://www.imsglobal.org/xsd/imscp_v1p1"
  xmlns:adlcp="http://www.adlnet.org/xsd/adlcp_v1p3"
  xmlns:adlseq="http://www.adlnet.org/xsd/adlseq_v1p3"
  xmlns:adlnav="http://www.adlnet.org/xsd/adlnav_v1p3"
  xmlns:imsss="http://www.imsglobal.org/xsd/imsss"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.imsglobal.org/xsd/imscp_v1p1 imscp_v1p1.xsd http://www.adlnet.org/xsd/adlcp_v1p3 adlcp_v1p3.xsd http://www.adlnet.org/xsd/adlseq_v1p3 adlseq_v1p3.xsd http://www.adlnet.org/xsd/adlnav_v1p3 adlnav_v1p3.xsd http://www.imsglobal.org/xsd/imsss imsss_v1p0.xsd">
  <metadata>
    <schema>ADL SCORM</schema>
    <schemaversion>2004 4th Edition</schemaversion>
  </metadata>
  <organizations default="ORG_{e(ident)}">
    <organization identifier="ORG_{e(ident)}">
      <title>{e(titre)}</title>
      <item identifier="ITEM_{e(ident)}" identifierref="RES_{e(ident)}">
        <title>{e(titre)}</title>
      </item>
    </organization>
  </organizations>
  <resources>
    <resource identifier="RES_{e(ident)}" type="webcontent" adlcp:scormType="sco" href="index.html">
{lignes}
    </resource>
  </resources>
</manifest>
'''


def _manifeste_12(ident: str, titre: str, fichiers: list[str]) -> str:
    """Renvoie le ``imsmanifest.xml`` SCORM 1.2 : un seul SCO, le lecteur."""
    e = lambda t: html.escape(t, quote=True)
    lignes = "\n".join(f'      <file href="{e(f)}"/>' for f in fichiers)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="CF_{e(ident)}" version="1.0"
  xmlns="http://www.imsproject.org/xsd/imscp_rootv1p1p2"
  xmlns:adlcp="http://www.adlnet.org/xsd/adlcp_rootv1p2"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.imsproject.org/xsd/imscp_rootv1p1p2 imscp_rootv1p1p2.xsd http://www.adlnet.org/xsd/adlcp_rootv1p2 adlcp_rootv1p2.xsd">
  <metadata>
    <schema>ADL SCORM</schema>
    <schemaversion>1.2</schemaversion>
  </metadata>
  <organizations default="ORG_{e(ident)}">
    <organization identifier="ORG_{e(ident)}">
      <title>{e(titre)}</title>
      <item identifier="ITEM_{e(ident)}" identifierref="RES_{e(ident)}">
        <title>{e(titre)}</title>
      </item>
    </organization>
  </organizations>
  <resources>
    <resource identifier="RES_{e(ident)}" type="webcontent" adlcp:scormtype="sco" href="index.html">
{lignes}
    </resource>
  </resources>
</manifest>
'''


def _medias(parties: list[dict], sortie: Path) -> list[str]:
    """Renvoie les fichiers (chemins relatifs à la sortie) dont ces parties ont besoin : images, sons, dossiers d'exercices."""
    rels: list[str] = []
    for p in parties:
        for s in p["sections"]:
            for q in s["pas"]:
                rels += [q.get("fond"), q.get("audio"), (q.get("video") or {}).get("src"), (q.get("camera") or {}).get("src")] + [a[1] for a in q.get("apparitions") or []]
                rels += [r for v in q.get("incrustes") or [] for r in (v.get("src"), v.get("af"), v.get("fi"))]
                rels += [v.get("audio") for v in (q.get("voix") or {}).values()]
                rels += [o.get("src") for o in q.get("objets") or []]   # images superposées (avatars…)
                rels += [r for m in (q.get("fonds_tr") or {}).values() for r in m.values()]
            if s.get("exercice"):
                d = sortie / s["exercice"]["base"]
                rels += [f.relative_to(sortie).as_posix() for f in sorted(d.rglob("*")) if f.is_file()]
    vus, res = set(), []
    for r in rels:
        if r and r not in vus and (sortie / r).is_file():
            vus.add(r); res.append(r)
    return res


def affichage(chap: dict) -> list[int]:
    """Format d'affichage du lecteur (clé ``affichage`` du chapitre, « 16:9 » par défaut) : les fonds y sont calés sans
    déformation, les bords remplis de la couleur du cadre."""
    a = str(chap.get("affichage") or "16:9")
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*[:/x×]\s*(\d+(?:\.\d+)?)\s*", a)
    return [float(m.group(1)), float(m.group(2))] if m and float(m.group(2)) else [16, 9]


def habiller(h: dict | None, sortie: Path, autres: list | None = None) -> dict | None:
    """Données d'habillage pour le lecteur ; recopie le logo dans ``<sortie>/habillage/``. ``tr`` : les textes du cours
    et de l'édition dans chaque autre langue (traduction du cours : titre, mentions, pied de page, licence)."""
    if not h:
        return None
    logo = None
    if h.get("logo"):
        d = sortie / "habillage"
        d.mkdir(parents=True, exist_ok=True)
        dst = d / ("logo" + Path(h["logo"]).suffix.lower())
        shutil.copy2(h["logo"], dst)
        logo = f"habillage/{dst.name}"
    ch = h.get("champs") or {}
    return {"logo": logo, "couleurs": h.get("couleurs") or {}, "cadre": h.get("cadre"), "pied": h.get("pied") or "",
            "cours": ch.get("cours") or "", "ligne": " · ".join(x for x in (ch.get("code"), ch.get("ecole"), ch.get("annee"),
                                                                                 ch.get("promo")) if x),
            "enseignant": ch.get("enseignant") or "", "mentions": h.get("mentions") or "", "licence": h.get("licence") or "",
            "police_texte": h.get("police_texte"), "police_titres": h.get("police_titres"), "polices_url": h.get("polices_url"),
            "tr": _hab_traduit(h, autres or [])}


def _liens_langues(h: dict | None, dossier: Path, autres: list) -> dict:
    """``{langue: {adresse d'origine: adresse}}`` : table des liens du cours de la capsule (traduction du cours)."""
    out = {}
    for l in autres:
        t = (TRC.pour_cours(h.get("cours"), l) if h and h.get("cours") else TRC.pour_fichier(dossier, l))["liens"]
        if t:
            out[l] = t
    return out


def _hab_traduit(h: dict, autres: list) -> dict:
    """``{langue: {cours, mentions, pied, licence}}`` : ce que la traduction du cours change (rien sinon)."""
    out = {}
    for l in autres:
        tab = TRC.pour_cours(h.get("cours"), l)
        ch = h.get("champs") or {}
        x = {k: TRC.traduire_texte(v, tab) for k, v in (("cours", ch.get("cours")), ("mentions", h.get("mentions")),
                                                         ("pied", h.get("pied")), ("licence", h.get("licence"))) if v}
        x = {k: v for k, v in x.items() if v != {"cours": ch.get("cours")}.get(k, h.get(k))}
        if x:
            out[l] = x
    return out


def _medias_habillage(donnees: dict) -> list[str]:
    """Fichiers communs du lecteur à mettre dans les paquets : logo de l'école, MathJax et sa licence."""
    h = donnees.get("habillage") or {}
    return ([h["logo"]] if h.get("logo") else []) + list(donnees.get("ressources") or [])


MATHJAX = ICI.parent / "exoforge" / "moteur" / "vendor" / "mathjax-tex-svg-full.js"


def texte_diapo(q: dict, src: str, autres: list[str], publics, champs: dict) -> list[dict]:
    """Texte de la diapositive d'un pas pour le lecteur (volet Texte) : formes d'édition gardées pour ce public
    (``publics`` : ``None`` pour la capsule nue), champs remplis, traductions présentes.

    Chaque bloc : ``k`` (``t`` titre, ``p`` paragraphe, ``f`` formule, ``c`` tableau), ``x`` (texte, LaTeX ou
    lignes de cellules), ``n`` (niveau), ``e`` (état à partir duquel il est visible), ``l`` (liens ``[texte, adresse]``),
    ``tr`` (``{langue: x}``).
    """
    import pptx_images as PI
    import pptx_lire as PL
    out = []

    def texte(v, langue):
        t = v.get(langue) if isinstance(v, dict) else (v if langue == src else None)
        return PL.remplir_texte(t, champs) if t else None
    for b in q.get("texte_diapo") or []:
        if b.get("cas") and not PI.montree({"cas": b["cas"], "publics": b.get("publics") or []}, publics):
            continue
        x = {"e": b["etat"]} if b.get("etat") else {}
        if b.get("formule"):
            x.update(k="f", x=b["formule"])
        elif b.get("cellules"):
            lignes = [[PL.sans_balises(texte(c.get("texte"), src) or "") for c in l] for l in b["cellules"]]
            if all(PL.vide(c) for l in lignes for c in l):
                continue
            x.update(k="c", x=lignes)
            tr = {l: [[PL.sans_balises(texte(c.get("texte"), l) or "") or lignes[i][j] for j, c in enumerate(li)] for i, li in enumerate(b["cellules"])]
                  for l in autres if any(isinstance(c.get("texte"), dict) and c["texte"].get(l) for li in b["cellules"] for c in li)}
            if tr:
                x["tr"] = tr
        else:
            t = texte(b.get("texte"), src)
            if not t or PL.vide(t):
                continue
            x.update(k="t" if b.get("titre") else "p", x=t)
            if b.get("niveau"):
                x["n"] = b["niveau"]
            if b.get("maths"):                           # équations natives dans le texte : \( … \)
                x["m"] = 1
            if b.get("liens"):                                # liens de la diapositive, cliquables dans le volet Texte
                x["l"] = [[li["texte"], li["url"]] for li in b["liens"] if li.get("texte") and li.get("url")]
            if b.get("styles"):                               # balises de style : gras, italique… dans toutes les langues
                x["s"] = b["styles"]
                srct = texte(b.get("texte"), src) or ""
                u = {}
                for n, fl in b["styles"].items():             # un passage balisé et lié garde son lien une fois traduit
                    m = re.search(rf"<{n}>(.*?)</{n}>", srct)
                    li = m and next((li for li in b.get("liens") or [] if li.get("texte") and li["texte"] in m.group(1)), None)
                    if "l" in fl and li and li.get("url"):
                        u[n] = li["url"]
                if u:
                    x["u"] = u
            tr = {l: v for l in autres for v in [texte(b.get("texte"), l)] if v}
            if tr:
                x["tr"] = tr
        out.append(x)
    return out


def latex_capsule(chap: dict, dossier: Path, profil: str | None, journal=print) -> tuple[dict, dict]:
    """Macros et couleurs LaTeX des formules du texte des diapositives, pour MathJax : préambule des équations
    (``latex.fichiers`` du chapitre, ``ppt_commandes.tex`` par défaut) et jeu de couleurs du profil de l'école
    (``charte.latex_couleurs``), comme pour ExoForge."""
    sys.path.insert(0, str(ICI.parent / "exoforge"))
    import generique as G
    import yaml
    schema = None
    if profil:
        import habillage as HB
        fp = HB._fichier_profil(profil)
        if fp:
            sc = ((yaml.safe_load(fp.read_text(encoding="utf-8")) or {}).get("charte") or {}).get("latex_couleurs")
            if sc:
                schema = str((fp.parent / sc).resolve())
    cfg = {"latex": chap.get("latex") or {"fichiers": ["ppt_commandes.tex"]}}
    avert: list = []
    macros, couleurs = G.preparer_latex(cfg, dossier, avert, schema)
    for a in avert:
        if "inconnues" not in a:
            journal(f"  formules : {a}")
    return macros, couleurs


def _paquet(zip_: Path, ident: str, titre: str, page: str, sortie: Path, rels: list[str], version: str = "2004") -> Path:
    """Écrit le paquet SCORM ``zip_`` (manifeste 2004 ou 1.2, page du lecteur, médias) et renvoie son chemin."""
    fichiers = ["index.html"] + rels
    manifeste = _manifeste_12 if version == "1.2" else _manifeste_2004
    with zipfile.ZipFile(zip_, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("imsmanifest.xml", manifeste(ident, titre, fichiers))
        z.writestr("index.html", page)
        for r in rels:
            z.write(sortie / r, r, compress_type=zipfile.ZIP_STORED if Path(r).suffix.lower() in (".mp3", ".webp", ".png", ".wav") else zipfile.ZIP_DEFLATED)
    return zip_


def _banque(nom: str, dossier: Path, cache: dict) -> list | None:
    """Renvoie les questions d'une banque QuizForge (``…_banque.yaml``), cherchée à côté du chapitre puis dans ``data/quizforge``.

    Renvoie ``None`` si la banque est introuvable ; le résultat est gardé dans ``cache``.
    """
    if nom in cache:
        return cache[nom]
    import yaml
    f = dossier / nom
    racine = dossier.parent.parent / "quizforge"
    if not f.is_file():
        trouves = sorted(racine.rglob(Path(nom).name)) if racine.is_dir() else []
        f = trouves[0] if trouves else None
    # le classeur d'origine (m01_tenseurs.xlsx pour m01_tenseurs_banque.yaml), s'il est plus récent que la banque :
    # c'est lui qui fait foi (questions corrigées, traductions « … EN » relues avec « quizforge traduire »)
    stem = Path(nom).name.removesuffix(".yaml").removesuffix("_banque") + ".xlsx"
    classeurs = ([dossier / stem] if (dossier / stem).is_file() else []) + (sorted(racine.rglob(stem)) if racine.is_dir() else [])
    xl = classeurs[0] if classeurs else None
    if xl and (not f or xl.stat().st_mtime > f.stat().st_mtime):
        cache[nom] = _lire_classeur(xl)
        cache[("dossier", nom)] = xl.parent           # les images sont rangées à côté du classeur
        return cache[nom]
    cache[nom] = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("questions") or [] if f else None
    if f:
        cache[("dossier", nom)] = f.parent           # les images des questions sont rangées à côté de la banque
    return cache[nom]


def _lire_classeur(xl: Path) -> list:
    """Questions d'un classeur QuizForge lues directement (comme la banque YAML qu'en tire « convertir »)."""
    import sys
    sys.path.insert(0, str(ICI.parent / "quizforge"))
    import quizforge as Q
    try:
        Q.charger_profil(Q.profil_par_defaut())
    except Exception:
        pass
    rapport: list = []
    qs = Q.filtrer_types(Q.lire_excel(xl, rapport=rapport), rapport)
    return [{k: v for k, v in q.items() if not k.startswith("_")} for q in qs]


def _image_question(q: dict, dossier: Path | None) -> str:
    """Image d'une question (``image: images/x.png``, relative à la banque) en URL ``data:``, ou ``""``."""
    if not q.get("image") or dossier is None:
        return ""
    f = dossier / q["image"]
    if not f.is_file():
        return ""
    import base64, mimetypes
    return f"data:{mimetypes.guess_type(f.name)[0] or 'image/png'};base64,{base64.b64encode(f.read_bytes()).decode('ascii')}"


def _question(q: dict) -> dict:
    """Convertit une question de la banque en ce dont le lecteur a besoin (français seulement pour l'instant)."""
    x = {"type": q["type"], "titre": q.get("titre", ""), "question": q.get("question", ""), "feedback": q.get("feedback", "")}
    if q["type"] == "vf":
        x["reponse"] = bool(q.get("reponse"))
        x["feedback_juste"], x["feedback_faux"] = q.get("feedback_juste", ""), q.get("feedback_faux", "")
    elif q["type"] == "qcm":
        x["plusieurs"] = bool(q.get("plusieurs"))
        x["choix"] = [{"texte": c.get("texte", ""), "feedback": c.get("feedback", ""), "correct": bool(c.get("correct")),
                       "erreur": c.get("erreur", "")} for c in q.get("choix") or []]
    else:
        x["valeur"], x["tolerance"] = q.get("valeur"), q.get("tolerance") or 0
        x["erreurs"] = [{"valeur": e.get("valeur"), "tolerance": e.get("tolerance") or 0, "feedback": e.get("feedback", ""),
                         "code": e.get("code", "")} for e in q.get("erreurs") or []]
        x["feedback_juste"], x["feedback_faux"] = q.get("feedback_juste", ""), q.get("feedback_faux", "")
        x["indices"] = q.get("indices") or []
        x["unite"] = q.get("unite", "")
    return x


def textes_question(x: dict) -> list[tuple[str, str]]:
    """Renvoie les textes traduisibles d'une question convertie : ``[(chemin, texte)]``, chemins du type ``choix/1/texte``.

    Ce sont les clés du fichier de traduction du chapitre (``question/<banque>/<titre>/<chemin>``) et de ``tr`` dans le lecteur.
    """
    out = [(k, x.get(k)) for k in ("question", "feedback", "feedback_juste", "feedback_faux", "unite")]
    out += [(f"choix/{i}/{k}", c.get(k)) for i, c in enumerate(x.get("choix") or []) for k in ("texte", "feedback")]
    out += [(f"erreurs/{i}/feedback", e.get("feedback")) for i, e in enumerate(x.get("erreurs") or [])]
    out += [(f"indices/{i}", t) for i, t in enumerate(x.get("indices") or [])]
    return [(k, str(t)) for k, t in out if t and str(t).strip()]


CHAMPS_TRADUITS = ("question", "feedback", "feedback_juste", "feedback_faux", "unite", "choix", "erreurs", "indices")


def traductions_banque(q: dict) -> dict:
    """Traductions d'une question écrites dans la banque QuizForge (colonnes « … EN » du classeur) :
    ``{langue: {chemin: texte}}``, chemins de :func:`textes_question`. La banque fait foi pour ses questions."""
    res = {}
    for l, t in (q.get("traductions") or {}).items():
        if not t:
            continue
        v = {k: val for k, val in q.items() if k != "traductions"}
        for k in CHAMPS_TRADUITS:
            if k not in t and k != "unite":              # rien de la langue source ne doit passer pour traduit
                v.pop(k, None)
        v.update(t)
        d = dict(textes_question(_question(v)))
        if d:
            res[l] = d
    return res


def questions_ref(ref: dict, dossier: Path, cache: dict, journal=print, sec_id: str = "") -> list[dict] | None:
    """Renvoie les questions converties d'un renvoi ``{banque, id | etiquette, nombre}`` (types joués par le lecteur).

    Chaque question porte ``cle_tr`` = ``question/<banque>/<titre>``, préfixe de ses clés de traduction.
    Renvoie ``None`` si la banque est introuvable.
    """
    banque = _banque(ref["banque"], dossier, cache)
    if banque is None:
        return None
    if ref.get("id"):
        choisies = [q for q in banque if q.get("titre") == ref["id"]]
    elif ref.get("etiquette"):
        choisies = [q for q in banque if ref["etiquette"] in (q.get("tags") or [])]
    else:
        choisies = list(banque)
    ecartees = [q.get("titre") for q in choisies if q.get("type") not in TYPES_QUESTION]
    if ecartees:
        journal(f"  section {sec_id} : types non joués par le lecteur ({', '.join(map(str, ecartees))})")
    res = []
    for q in choisies:
        if q.get("type") in TYPES_QUESTION:
            x = _question(q)
            if q.get("image"):
                x["image"] = _image_question(q, cache.get(("dossier", ref["banque"])))
                if not x["image"]:
                    journal(f"  section {sec_id} : image introuvable pour {q.get('titre')} ({q['image']})")
            x["cle_tr"] = f"question/{ref['banque']}/{q.get('titre', '')}"
            tb = traductions_banque(q)
            if tb:
                rep = cache.get(("dossier", ref["banque"]))
                if rep:                                    # adresses des liens dans la langue (traduction du cours)
                    tb = {l: TRC.liens_profond(t, TRC.pour_fichier(rep, l)["liens"]) for l, t in tb.items()}
                x["tr_banque"] = tb
            res.append(x)
    return res


def questions_section(sec: dict, dossier: Path, cache: dict, journal=print) -> list[dict]:
    """Convertit les renvois « questions » d'une section en lots ``[{nombre, questions}]``.

    Le lecteur tire ``nombre`` questions par lot ; seuls les types vrai/faux, QCM et numérique sont gardés.
    """
    lots = []
    for ref in sec.get("questions") or []:
        if not isinstance(ref, dict) or not ref.get("banque"):
            continue
        choisies = questions_ref(ref, dossier, cache, journal, sec.get("id"))
        if choisies is None:
            journal(f"  section {sec.get('id')} : banque introuvable « {ref['banque']} » (questions ignorées)")
            continue
        if not choisies:
            journal(f"  section {sec.get('id')} : aucune question pour {ref}")
            continue
        lots.append({"nombre": min(int(ref.get("nombre") or len(choisies)), len(choisies)), "questions": choisies})
    return lots


def didacticiel(q: dict, chap: dict) -> dict | None:
    """Renvoie, pour un pas de didacticiel (gestes, bulle), ce que le lecteur joue en « Regarder » et attend en « À vous ».

    Renvoie ``None`` si le pas n'a ni geste ni bulle.
    """
    gestes = q.get("gestes") or []
    objets = q.get("objets") or []
    bulle = next((o for o in objets if o.get("type") == "bulle" and not superpose(o)), None)
    montre = next((o for o in objets if o.get("type") == "cadre" and o.get("id") == "cadre"), None)
    if not gestes and not bulle:
        return None
    reg = chap.get("reglages") or {}
    d: dict = {}
    if gestes:
        g = gestes[0]
        d["action"] = g.get("type", "clic")
        for a, b in (("point", "point"), ("cadre", "zone"), ("texte", "texte"), ("touches", "touches"), ("arrivee", "arrivee"),
                     ("crans", "crans"), ("accepte", "accepte"), ("tolerance", "tolerance")):
            if g.get(b) not in (None, "", []):
                d[a] = g[b]
        if (g.get("trajectoire") or reg.get("trajectoire")) == "enregistree" and g.get("trajet"):
            d["trajet"] = g["trajet"]
        if (g.get("cible") or {}).get("origine"):
            d["origine"] = g["cible"]["origine"]
        ou = [{"action": h.get("type", "clic"), **({"cadre": h["zone"]} if h.get("zone") else {}),
               **({"touches": h["touches"]} if h.get("touches") else {})} for h in gestes[1:]]
        if ou:
            d["ou"] = ou
    else:
        d["action"] = "montrer"
        if montre and montre.get("cadre"):
            d["cadre"] = montre["cadre"]
    if d.get("cadre") and not d.get("point"):
        c = d["cadre"]
        d["point"] = [c[0] + c[2] / 2, c[1] + c[3] / 2]
    if bulle:
        d["bulle"] = F.texte(bulle.get("texte"), (chap.get("langues") or {}).get("source") or "fr")
        if bulle.get("position"):
            d["bulle_position"] = bulle["position"]
    for k in ("observer", "indice"):
        if (q.get("a_vous") or {}).get(k) is not None:
            d[k] = q["a_vous"][k]
    for a, b in (("juste", "retour_juste"), ("faux", "retour_faux")):
        if (q.get("retours") or {}).get(a):
            d[b] = F.texte(q["retours"][a])
    if q.get("duree_s") and not q.get("audio"):
        d["lecture_s"] = q["duree_s"]
    return d


def reperes_plan(chap: dict, langue: str | None, parties: list[dict]) -> None:
    """Pose sur les parties et sections du lecteur leur repère du plan (``plan_chapitre`` : 2, 2.3, 2a, 2c.1).

    Une partie ou une section que le fil n'atteint pas garde son nom de travail (B, B-S3) ; une section d'exercice
    prend le repère de son exercice.
    """
    try:
        import plan_chapitre as PC
        g = PC.graphe(PC.depuis_chapitre(chap, langue), PC.lectures_du_chapitre(chap))
    except Exception:
        return
    secs = {}

    def noeud(q):
        if q.get("renvoi"):
            return
        for s in q.get("sections") or []:
            secs[(q["id"], s["id"])] = s["repere"]
            for a in s.get("appels") or []:
                noeud(a)

    for p in g["fil"]:
        noeud(p)
    for p in parties:
        rp = g["reperes"].get(p.get("id"))
        if rp:
            p["repere"] = rp
        for s in p.get("sections") or []:
            rs = secs.get((p.get("id"), s.get("id"))) or (rp if p.get("type") == "exercice" else None)
            if rs:
                s["repere"] = rs


def couleurs_etages(profil: str | None) -> dict:
    """Couleurs des étages du plan : rôles ``etage_*`` du profil de l'édition ; pour une capsule seule, du profil
    choisi dans les réglages de l'Atelier (comme l'écran Organiser), sinon du profil par défaut."""
    try:
        import plan_chapitre as PC
        if not profil:
            try:
                import chemins
                profil = json.loads((chemins.DATA / "_atelier" / "reglages.json").read_text(encoding="utf-8")).get("profil") or None
            except (OSError, ValueError, ImportError):
                profil = None
        return PC.couleurs_etages(profil)
    except Exception:
        return {}


def construire(chapitre_yaml: Path, sortie: Path, largeur: int | None = None, fmt: str = "webp",
               audio: str = "mp3", journal=print, scorm: str | None = None, scorm_version: str = "2004",
               habillage: dict | None = None, nom_paquets: str | None = None, paquets: list | None = None,
               variante=None, images_edition: dict | None = None, images_langues: dict | None = None,
               pdf: dict | None = None, pdfs: list[dict] | None = None) -> Path:
    """Construit le lecteur d'un chapitre et renvoie le chemin de ``<sortie>/index.html``.

    ``largeur`` : largeur maximale des images (réduction seulement) ; ``fmt`` : ``webp`` ou ``png`` ;
    ``audio`` : ``mp3`` pour convertir les sons (sinon recopiés) ; ``scorm`` : ``chapitre``, ``parties`` ou
    ``tout`` pour écrire aussi les paquets SCORM ; ``scorm_version`` : ``2004`` (défaut) ou ``1.2``. Arrête le programme (``SystemExit``) si le chapitre
    contient des erreurs bloquantes. ``habillage`` (``habillage.pour_cours``) : charte, logo, accueil, pied, crédits et
    filigrane d'une édition ; ``nom_paquets`` : nom de base des paquets (sinon le dossier de sortie) ; ``paquets`` :
    liste complétée par les paquets écrits ; ``variante`` : variante(s) du chapitre (sinon celles de l'édition, sinon
    la capsule nue) — voir ``variantes.py`` ; ``images_edition`` : images du chapitre remplacées par celles de
    l'édition (``pptx_edition.produire``) ; ``images_langues`` : ``{langue: {image: image traduite}}``, diapositives
    traduites (``pptx_edition.produire_langues``), montrées par le lecteur dans la langue des sous-titres ;
    ``pdfs`` : versions du PDF à refaire et à joindre (``pdf_capsule``, une par langue), mises dans les paquets et
    ouvertes depuis le lecteur dans la langue des sous-titres ; ``pdf`` (ancien réglage) : une seule version.
    Les données du lecteur sont gardées dans ``<sortie>/lecteur.json`` pour faire d'autres PDF sans reconstruire.
    """
    from PIL import Image
    chapitre_yaml = Path(chapitre_yaml)
    dossier = chapitre_yaml.parent
    chap = F.lire(chapitre_yaml)
    err, av_ = F.verifier(chap, dossier)
    if err:
        raise SystemExit("Chapitre non construit :\n  - " + "\n  - ".join(err))
    sortie = Path(sortie)
    import variantes as V
    variante = list(V.actives(variante or (habillage or {}).get("variante")))
    inconnues = [v for v in variante if v not in {x.get("id") for x in chap.get("variantes") or []}]
    if inconnues:
        journal(f"  variante(s) {', '.join(inconnues)} absente(s) de la liste « variantes » du chapitre (rien ne la concerne)")
    chap = V.appliquer(chap, variante, dossier, sortie / "_variante", journal)
    (sortie / "images").mkdir(parents=True, exist_ok=True)
    (sortie / "audio").mkdir(parents=True, exist_ok=True)
    ecran = chap.get("ecran") or {}
    W = ecran.get("largeur") or 1440
    echelle = min(1.0, largeur / W) if largeur else 1.0
    fmt = (fmt or "webp").lower().lstrip(".")
    masques = chap.get("masques") or []
    filigrane = (habillage or {}).get("filigrane")
    images_edition = {str(k): Path(v) for k, v in (images_edition or {}).items()}
    images_langues = {l: {str(k): Path(v) for k, v in d.items()} for l, d in (images_langues or {}).items()}
    reglages = json.dumps([largeur, fmt, audio, masques, filigrane, variante,
                           sorted((k, str(v)) for k, v in images_edition.items()),
                           sorted((l, k, str(v)) for l, d in images_langues.items() for k, v in d.items())], sort_keys=True)
    temoin = sortie / "_reglages.json"
    memes = temoin.is_file() and temoin.read_text(encoding="utf-8") == reglages
    temoin.write_text(reglages, encoding="utf-8")
    images: dict[str, str] = {}
    liens_images: dict[str, list] = {}                        # image du lecteur → zones cliquables (liens des diapositives)
    lus_liens: dict = {}

    def zones_de(src: Path) -> list:
        """Zones cliquables d'une image exportée de PowerPoint (``images/liens.json`` à côté d'elle)."""
        f = Path(src).parent / "liens.json"
        if f not in lus_liens:
            try:
                lus_liens[f] = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
            except (OSError, ValueError):
                lus_liens[f] = {}
        return lus_liens[f].get(Path(src).name) or []
    sons: dict[str, str] = {}
    etat = {"mp3": audio == "mp3", "prevenu": False}

    def a_jour(src: Path, dst: Path) -> bool:
        return memes and dst.is_file() and dst.stat().st_size > 0 and dst.stat().st_mtime >= src.stat().st_mtime

    def image(rel: str | None, langue: str | None = None) -> str | None:
        if not rel:
            return None
        cle_im = (rel, langue) if langue else rel
        if cle_im in images:
            return images[cle_im]
        if langue:                                            # diapositive traduite
            src = images_langues[langue][rel]
            nom = Path(rel).stem + f".{langue}" + (".webp" if fmt == "webp" else ".png")
        else:
            src = images_edition.get(rel) or dossier / rel    # diapositive habillée pour l'édition, sinon nue
            nom = Path(rel).stem + (".webp" if fmt == "webp" else ".png")
        dst = sortie / "images" / nom
        if not a_jour(src, dst):
            with Image.open(src) as im:
                im = im.convert("RGB")
                if masques:                                  # zones floutées du chapitre (barre des tâches…)
                    import construire as C1
                    im = C1.masquer(im, masques, im.width / W)
                if echelle < 1:
                    im = im.resize((round(im.width * echelle), round(im.height * echelle)), Image.LANCZOS)
                if filigrane:                                # marquage de l'édition (habillage)
                    import habillage as HB
                    im = HB.filigraner(im, filigrane)
                if fmt == "webp":
                    im.save(dst, "WEBP", quality=86, method=5)
                else:
                    im.save(dst, "PNG", optimize=True)
        images[cle_im] = f"images/{nom}"
        z = zones_de(src)
        if z:
            liens_images[images[cle_im]] = z
        return images[cle_im]

    videos: dict[str, str] = {}

    def video(rel: str) -> str:
        """Recopie la vidéo d'un pas telle quelle (déjà comprimée à l'import) dans ``<sortie>/videos/``."""
        if rel not in videos:
            src = dossier / rel
            dst = sortie / "videos" / src.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not (dst.is_file() and dst.stat().st_size == src.stat().st_size and dst.stat().st_mtime >= src.stat().st_mtime):
                shutil.copy2(src, dst)
            videos[rel] = f"videos/{src.name}"
        return videos[rel]

    def image_brute(rel: str | None) -> str | None:
        """Recopie une image telle quelle (première ou dernière image d'une vidéo insérée) dans ``<sortie>/images/``."""
        if not rel or not (dossier / rel).is_file():
            return None
        if rel not in images:
            src_im, dst = dossier / rel, sortie / "images" / Path(rel).name
            if not a_jour(src_im, dst):
                shutil.copy2(src_im, dst)
            images[rel] = f"images/{dst.name}"
        return images[rel]

    def incrustes(q: dict, instant) -> list[dict]:
        """Vidéos insérées du pas, pour le lecteur : place, apparition, départ, durée, images, options.

        ``instant(objet)`` donne l'instant d'un objet dans la langue de la voix (accroche ou instant recalé)."""
        objets_q = q.get("objets") or []
        par_id = {o.get("id"): o for o in objets_q}
        out = []
        for o in objets_q:
            if o.get("type") != "video" or not o.get("fichier") or not (dossier / o["fichier"]).is_file() or not o.get("cadre"):
                continue
            ap = par_id.get(o.get("apparait"))
            a = instant(ap) if ap else 0.0
            if o.get("avec"):                            # lancée avec une apparition, ou à l'ouverture du pas
                av = par_id.get(o["avec"])
                d = instant(av) if av else 0.0
            else:
                d = instant(o)
            e = {"id": o.get("id"), "src": video(o["fichier"]), "cadre": o["cadre"], "a": round(a, 2), "d": round(max(d, a), 2),
                 "du": float(o.get("duree_s") or 0), "af": image_brute(o.get("affiche")), "fi": image_brute(o.get("finale"))}
            for k, c in (("boucle", "b"), ("plein_ecran", "pe"), ("masquer", "m"), ("rembobiner", "r")):
                if o.get(k):
                    e[c] = 1
            out.append(e)
        return out

    def son(rel: str | None) -> str | None:
        if not rel:
            return None
        if rel in sons:
            return sons[rel]
        src = dossier / rel
        if etat["mp3"] and src.suffix.lower() != ".mp3":
            dst = sortie / "audio" / (src.stem + ".mp3")
            try:
                if not a_jour(src, dst):
                    _mp3(src, dst)
                sons[rel] = f"audio/{dst.name}"
                return sons[rel]
            except Exception as e:                       # pas de PyAV, ou codec absent : on recopie le son d'origine
                etat["mp3"] = False
                if not etat["prevenu"]:
                    journal(f"  conversion MP3 impossible ({type(e).__name__} : {e}) : sons recopiés tels quels")
                    etat["prevenu"] = True
        dst = sortie / "audio" / src.name
        if not a_jour(src, dst):
            shutil.copy2(src, dst)
        sons[rel] = f"audio/{dst.name}"
        return sons[rel]

    N = F.noms(chap)
    banques: dict = {}
    src = (chap.get("langues") or {}).get("source") or "fr"
    autres = [l for l in (chap.get("langues") or {}).get("autres") or [] if l != src]

    def objet_lecteur(o: dict, **instants) -> dict:
        """Objet superposé pour le lecteur : place, couleur, instants ; image recopiée telle quelle (transparence
        gardée) ; texte d'une bulle et ses traductions."""
        x = {k: o[k] for k in ("type", "forme", "cadre", "position", "trajet", "couleur", "debut_s", "duree_s") if k in o}
        x.update(instants)
        if o.get("type") == "image":
            x["src"] = image_brute(o.get("fichier"))
        elif o.get("type") == "bulle":
            v = o.get("texte")
            x["texte"] = F.texte(v, src) or ""
            tr = {l: v[l] for l in autres if isinstance(v, dict) and v.get(l)}
            if tr:
                x["tr"] = tr
        return x

    # traductions des questions (fichiers traductions/<langue>.yaml, clés « question/… ») : la banque reste en langue source
    trad_ext: dict = {}
    for l in autres:
        ft = dossier / "traductions" / f"{l}.yaml"
        if ft.is_file():
            import yaml as _yaml
            elts = (_yaml.safe_load(ft.read_text(encoding="utf-8")) or {}).get("elements") or []
            trad_ext[l] = {e["cle"]: e for e in elts if str(e.get("cle", "")).startswith(("question/", "exercice/")) and e.get("cible")}
    perimees: list = []

    def tr_question(x: dict) -> None:
        """Pose ``x["tr"] = {langue: {chemin: texte}}`` à partir des fichiers de traduction ; retire ``cle_tr``."""
        cle = x.pop("cle_tr", None)
        banque = x.pop("tr_banque", None) or {}
        for l, t in banque.items():                     # la banque QuizForge fait foi pour ses questions
            if l in autres:
                x.setdefault("tr", {})[l] = dict(t)
        if not cle:
            return
        for l, d in trad_ext.items():
            if l in banque:
                continue
            t = {}
            for chemin, texte in textes_question(x):
                e = d.get(f"{cle}/{chemin}")
                if not e:
                    continue
                if e.get("source") != " ".join(texte.split()):
                    perimees.append(f"{cle}/{chemin}")
                    continue
                t[chemin] = e["cible"]
            if t:
                x.setdefault("tr", {})[l] = t

    import pptx_edition as PE
    publics_ed = PE.publics(habillage) if habillage else None
    champs_ed = (habillage or {}).get("champs") or {}

    def tr(obj: dict, champs) -> dict:
        """Renvoie les traductions présentes : ``{langue: {champ: texte}}`` (le lecteur retombe sur la source sinon)."""
        res = {}
        for l in autres:
            d = {c: obj[c][l] for c in champs if isinstance(obj.get(c), dict) and obj[c].get(l)}
            if d:
                res[l] = d
        return res
    parties = []
    for p in chap.get("parties") or []:
        sections = []
        for s in p.get("sections") or []:
            pas = []
            for q in s.get("pas") or []:
                if q.get("ecarte"):
                    continue
                CAL.appliquer_pas(q, chap)                   # objets accrochés aux phrases : instants de la voix
                objets = q.get("objets") or []
                x = {"id": q["id"], "nom": N.get(("pas", q["id"]), q["id"]), "fond": image(q.get("fond")),
                     "audio": son(q.get("audio")), "duree_s": q.get("duree_s"),
                     "phrases": [[ph.get("debut_s"), ph.get("fin_s"), F.texte(ph.get("texte"), src)]
                                 for ph in q.get("phrases") or [] if ph.get("debut_s") is not None],
                     "apparitions": sorted(([o.get("debut_s") or 0, image(o.get("fichier"))] for o in objets
                                            if o.get("type") == "apparition" and o.get("fichier")), key=lambda a: a[0]),
                     "objets": [objet_lecteur(o) for o in objets if superpose(o)]}
                inc = incrustes(q, lambda o: float(o.get("debut_s") or 0))
                if inc:
                    x["incrustes"] = inc
                td = texte_diapo(q, src, autres, publics_ed, champs_ed)
                if td:
                    x["diapo"] = td
                ft = {}                                       # diapositives traduites : image d'origine → image traduite
                for l, d_l in images_langues.items():
                    m = {image(r): image(r, l) for r in [q.get("fond")] + [o.get("fichier") for o in objets
                                                                           if o.get("type") == "apparition"] if r and r in d_l}
                    if m:
                        ft[l] = m
                if ft:
                    x["fonds_tr"] = ft
                d = didacticiel(q, chap)
                if d:
                    x["didac"] = d
                c = q.get("camera")
                sans_cameo = (c or {}).get("position", (chap.get("cameo") or {}).get("position")) == "aucune"
                if c and not sans_cameo and c.get("fichier") and (dossier / c["fichier"]).is_file():
                    x["camera"] = {"src": video(c["fichier"]), "debut": float(c.get("debut_s") or 0),
                                   "fin": float(c.get("fin_s") or (c.get("debut_s") or 0) + (q.get("duree_s") or 0))}
                    for k in ("position", "taille", "forme"):
                        if c.get(k) is not None:
                            x["camera"][k] = c[k]
                v = q.get("video")
                if v and v.get("fichier") and (dossier / v["fichier"]).is_file():
                    x["video"] = {"src": video(v["fichier"]), "debut": float(v.get("debut_s") or 0),
                                  "fin": float(v.get("fin_s") or (v.get("debut_s") or 0) + (q.get("duree_s") or 0))}
                if not x["duree_s"]:
                    d, _ = F.duree_pas_s(q, None, W)
                    estime = CAL.temps(q, chap)              # sans voix : instants estimés au débit de la langue
                    fin_estimee = estime[-1][1] + CAL.reglages(chap)["pause_s"] if estime else 0
                    x["duree_s"] = round(max(d, len(F.narration_pas(q).split()) * 60 / F.MOTS_PAR_MINUTE, 2.0,
                                             fin_estimee), 1)
                # fin du pas : automatique (voix, puis vidéos non bouclées), ou réglée (après une vidéo, une ligne, un instant)
                if x.get("audio"):
                    x["audio_s"] = x["duree_s"]
                t_src = [[p[0], p[1]] for p in x["phrases"]] or CAL.temps(q, chap)
                x["duree_s"] = CAL.fin_pas(q.get("fin"), float(x["duree_s"] or 0), t_src, x.get("incrustes") or [])
                if not x["phrases"] and F.narration_pas(q, src).strip():
                    x["texte"] = F.narration_pas(q, src).strip()
                    tt = {l: F.narration_pas(q, l).strip() for l in autres}          # texte dit sans horodatage, traduit
                    tt = {l: t for l, t in tt.items() if t and t != x["texte"]}
                    if tt:
                        x["texte_tr"] = tt
                horodatees = [ph for ph in q.get("phrases") or [] if ph.get("debut_s") is not None]
                trad = {l: [ph["texte"].get(l, "") if isinstance(ph.get("texte"), dict) else "" for ph in horodatees] for l in autres}
                x["trad"] = {l: t for l, t in trad.items() if any(t)}
                if (q.get("source") or {}).get("voix") == "synthese":
                    x["synthese"] = True
                x["voix"] = {}
                for l, v in (q.get("voix") or {}).items():
                    if l == src or not v.get("audio") or not (dossier / v["audio"]).is_file() or len(v.get("phrases") or []) != len(x["phrases"]):
                        continue
                    t0 = [[a, b] for a, b, _ in x["phrases"]]
                    rc = lambda t: round(voix_mod.recaler(t, t0, v["phrases"], x.get("audio_s") or x["duree_s"], v["duree_s"]), 2)
                    acc = CAL.instants_langue(q, chap, l)     # objets accrochés : instants de la voix de la langue

                    def t_l(o):
                        return acc[o.get("id")] if acc.get(o.get("id")) is not None else rc(o.get("debut_s") or 0)

                    def d_l(o):
                        d0 = o.get("debut_s") or 0
                        if acc.get(o.get("id")) is not None:
                            return o.get("duree_s") or 0
                        return round(rc(d0 + (o.get("duree_s") or 0)) - rc(d0), 2)
                    x["voix"][l] = {"audio": son(v["audio"]), "duree_s": v["duree_s"], "temps": v["phrases"], "synthese": True,
                                    "apparitions": sorted(([t_l(o), image(o.get("fichier"))] for o in objets
                                                           if o.get("type") == "apparition" and o.get("fichier")),
                                                          key=lambda a: a[0]),
                                    "objets": [objet_lecteur(o, debut_s=t_l(o), duree_s=d_l(o))
                                               for o in objets if superpose(o)]}
                    if x.get("incrustes"):
                        x["voix"][l]["incrustes"] = incrustes(q, t_l)
                    x["voix"][l]["audio_s"] = v["duree_s"]
                    x["voix"][l]["duree_s"] = CAL.fin_pas(q.get("fin"), float(v["duree_s"]), v["phrases"],
                                                          x["voix"][l].get("incrustes") or [])
                pas.append(x)
            lots = questions_section(s, dossier, banques, journal)
            for lot in lots:
                for x in lot["questions"]:
                    tr_question(x)
            duree = sum(x["duree_s"] for x in pas) if pas else F.duree_section_s(s, largeur=W)
            sections.append({"id": s.get("id"), "nom": N.get(("section", p.get("id"), s.get("id")), ""),
                             "titre": F.texte(s.get("titre"), src), "objectif": F.texte(s.get("objectif"), src),
                             "narration": F.texte(s.get("narration"), src),
                             "ouverture": F.texte(s.get("ouverture"), src), "arret": s.get("arret", True),
                             "tr": tr(s, ("titre", "objectif", "ouverture")),
                             "annexes": s.get("annexes") or [],
                             "questions": sum(l["nombre"] for l in lots), "lots": lots,
                             "duree_s": round(duree, 1) if duree else None, "pas": pas})
        nom_p = N.get(("partie", p.get("id")), "")
        exos = exercices_partie(p, dossier, sortie, journal, trad_ext, perimees, (habillage or {}).get("profil"))
        for k, x in enumerate(exos):
            x["nom"] = nom_p + "-Ex" + (str(k + 1) if len(exos) > 1 else "")
        sections += exos
        parties.append({"id": p.get("id"), "nom": nom_p, "titre": F.texte(p.get("titre"), src), "tr": tr(p, ("titre",)),
                        "type": p.get("type", "tronc"), "place": p.get("place", "libre"),
                        "parcours": p.get("parcours"), "sections": sections})
    reperes_plan(chap, src, parties)
    noms_l = {"fr": "Français", "en": "English", "es": "Español", "de": "Deutsch", "it": "Italiano", "pt": "Português",
              "zh": "中文", "ar": "العربية"}
    reg = chap.get("reglages") or {}
    cle = dossier.name + (f"@{habillage.get('declinaison') or habillage['cours']}/{habillage.get('edition') or ''}" if habillage else "")
    donnees = {"titre": F.texte(chap.get("titre"), src), "tr": tr(chap, ("titre",)), "cle": cle,
               "didac": {"modes": reg.get("modes") or ["regarder", "a_vous"], "essais": reg.get("essais") or 3,
                         "juste": F.texte((reg.get("retours") or {}).get("juste")) or "Oui.",
                         "faux": F.texte((reg.get("retours") or {}).get("faux")) or "Pas tout à fait.",
                         "trajectoire": reg.get("trajectoire") or "arc"},
               "langues": {"source": src, "autres": autres, "noms": {l: noms_l.get(l, l) for l in [src] + autres}}, "ecran": {"largeur": W, "hauteur": ecran.get("hauteur") or 1080},
               "parcours": [{"id": c.get("id"), "titre": F.texte(c.get("titre"), src), "tr": tr(c, ("titre",)), "annexes": c.get("annexes", "a_la_demande"), "questions": c.get("questions", "proposees"), "exercices": bool(c.get("exercices"))}
                            for c in chap.get("parcours") or []],
               "cameo": {"position": (chap.get("cameo") or {}).get("position", "bas-droite"),
                         "taille": float((chap.get("cameo") or {}).get("taille", 0.22)),
                         "forme": (chap.get("cameo") or {}).get("forme", "rond")},
               "parties": parties, "affichage": affichage(chap), "habillage": habiller(habillage, sortie, autres),
               "etages": couleurs_etages((habillage or {}).get("profil")),
               "texte_diapo": chap.get("texte_diapositives", True) is not False,
               "liens_images": liens_images,                  # liens des diapositives, cliquables sur l'image
               "liens_tr": _liens_langues(habillage, dossier, autres)}   # adresses des liens dans chaque langue                  # liens des diapositives, cliquables sur l'image
    ressources = []
    maths_q = any("\\(" in t or "\\[" in t for p in parties for s in p["sections"] for lot in s.get("lots") or []
                  for q in lot["questions"] for _, t in textes_question(q))   # formules \( … \) des questions de fin de section
    if maths_q or any(b.get("k") == "f" or b.get("m") for p in parties for s in p["sections"] for x in s["pas"] for b in x.get("diapo") or []):
        (sortie / "lecteur").mkdir(exist_ok=True)
        shutil.copy2(MATHJAX, sortie / "lecteur" / "mathjax.js")
        shutil.copy2(MATHJAX.parent / "MATHJAX_LICENSE", sortie / "lecteur" / "MATHJAX_LICENSE")
        ressources += ["lecteur/mathjax.js", "lecteur/MATHJAX_LICENSE"]
        donnees["latex_macros"], donnees["latex_couleurs"] = latex_capsule(chap, dossier, (habillage or {}).get("profil"), journal)
    donnees["ressources"] = ressources
    gabarit = (ICI / "lecteur_chapitre.html").read_text(encoding="utf-8")
    langue = html.escape((chap.get("langues") or {}).get("source", "fr"))

    def rendre(d: dict) -> str:
        return (gabarit.replace("__CHAPITRE_JSON__", json.dumps(d, ensure_ascii=False).replace("</", "<\\/"))
                .replace("__TITRE__", html.escape(d["titre"] or "Chapitre")).replace("__LANGUE__", langue))
    page = rendre(donnees)
    (sortie / "index.html").write_text(page, encoding="utf-8")
    (sortie / "lecteur.json").write_text(json.dumps(donnees, ensure_ascii=False), encoding="utf-8")
    import pdf_capsule
    if pdf is not None:                                   # ancien réglage : une version, dans le paquet
        contenu = ",".join(pdf.get("contenu") or ()) or "diapos"
        pdfs = list(pdfs or []) + [pdf_capsule.norme({"langue": pdf.get("langue"), "contenu": contenu,
                                                       "notes": pdf.get("notes"), "paquet": True}, src)]
    fichiers_pdf = []
    if pdfs:                                              # PDF faits à partir du lecteur construit (mêmes images, mêmes textes)
        par_langue = {}
        for v in pdfs:
            par_langue[v["langue"]] = v                   # une version par langue (la dernière demandée)
        lien = {}
        for l, v in par_langue.items():
            f = pdf_capsule.faire(donnees, sortie, sortie.name, v, journal)
            if f:
                fichiers_pdf.append(f)
                lien[l] = pdf_capsule.fichier(v, sortie.name)
        if lien:
            donnees["pdf"] = lien
            donnees["ressources"] = list(donnees.get("ressources") or []) + list(lien.values())
            page = rendre(donnees)
            (sortie / "index.html").write_text(page, encoding="utf-8")
    fichier_pdf = fichiers_pdf[0] if fichiers_pdf else None
    utiles = [sortie / "index.html"] + [sortie / v for v in list(images.values()) + list(sons.values()) + list(videos.values())]
    taille = sum(f.stat().st_size for f in utiles if f.is_file())
    minutes = sum(x["duree_s"] for p in parties for s in p["sections"] for x in s["pas"]) / 60
    n_sec = sum(1 for p in parties for s in p["sections"] if s["pas"])
    journal(f"  {sortie / 'index.html'}")
    n_x = sum(1 for p in parties for s in p["sections"] if s.get("exercice"))
    if n_x:
        journal(f"  {n_x} exercice(s) ExoForge (dossier exercices/)")
    if perimees:
        journal(f"  {len(perimees)} traduction(s) de question dont la source a changé depuis (texte d'origine affiché) : "
                "relancer « capsuleforge traduire » pour les remettre à jour")
    n_q = sum(s["questions"] for p in parties for s in p["sections"])
    if n_q:
        journal(f"  {n_q} question(s) posée(s) en fin de section")
    journal(f"  {n_sec} section(s) jouable(s), {minutes:.1f} min, {len(images)} images, {len(sons)} sons, {taille / 1e6:.1f} Mo"
            + (f" ({taille / 1e6 / minutes:.1f} Mo/min)" if minutes else ""))
    if scorm:
        paquets = paquets if paquets is not None else []
        nom = nom_paquets or sortie.name
        suffixe = "scorm12" if scorm_version == "1.2" else "scorm2004"
        if scorm in ("chapitre", "tout"):
            titre_p = (donnees["titre"] or nom) + (f" — {habillage['libelle']}" if habillage else "")
            paquets.append(_paquet(sortie.parent / f"{nom}_{suffixe}.zip", nom, titre_p, page, sortie,
                                   _medias(parties, sortie) + _medias_habillage(donnees), scorm_version))
        if scorm in ("parties", "tout"):
            jouable = lambda p: any(s["pas"] or s.get("exercice") for s in p["sections"])
            for p in parties:
                if p["type"] != "tronc":
                    continue
                ids = {p["id"]} | {a for s in p["sections"] for a in s["annexes"]}
                sous = [x for x in parties if x["id"] in ids]
                if not any(jouable(x) for x in sous):
                    continue
                d = dict(donnees, parties=sous, cle=f"{donnees['cle']}-{p['id']}", titre=f"{donnees['titre']} — {p['titre']}")
                ident = f"{nom}_{p['nom']}_{p['id']}"
                paquets.append(_paquet(sortie.parent / f"{ident}_{suffixe}.zip", ident,
                                       d["titre"] + (f" — {habillage['libelle']}" if habillage else ""), rendre(d), sortie,
                                       _medias(sous, sortie) + _medias_habillage(donnees), scorm_version))
            seules = [p["id"] for p in parties if p["type"] != "tronc" and jouable(p)
                      and not any(p["id"] in s["annexes"] for x in parties if x["type"] == "tronc" for s in x["sections"])]
            if seules:
                journal(f"  parties hors de tout paquet par partie (appelées par aucune partie du tronc) : {', '.join(seules)}")
        for z in paquets:
            journal(f"  SCORM {'1.2' if scorm_version == '1.2' else '2004'} : {z} ({z.stat().st_size / 1e6:.1f} Mo)")
    if fichiers_pdf and paquets is not None:              # rangés avec les paquets dans la version d'une édition
        paquets.extend(fichiers_pdf)
    return sortie / "index.html"
