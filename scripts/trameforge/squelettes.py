"""TrameForge — squelettes d'un module : capsule, banque de questions, exercice, à partir de ses objectifs.

Rien n'est écrasé : si le module a déjà une capsule, une banque ou l'exercice demandé, le fichier est laissé tel quel.
Un squelette ne peut pas partir chez les étudiants par erreur :

- **capsule** (``chapitre.yaml``) : une introduction, une section par objectif retenu, une conclusion ; ce qui n'est pas
  exigible va dans un approfondissement. Les sections sont vides et le chapitre se dit ``squelette``. On y ajoute ensuite
  un diaporama dans l'écran « Organiser la capsule » ;
- **banque** (classeur QuizForge) : les titres et les étiquettes (section, objectif, capsule) sont prêts, la question est
  à écrire. QuizForge ignore une ligne sans question ;
- **exercice** (fiche ExoForge) : la structure et les étapes, sans réponse attendue. ExoForge refuse de construire une
  fiche dont une réponse manque. En tête, les exercices du fonds qui travaillent cet objectif.

Le numéro d'une section (``s03``) est un nom fixe : il relie la section à ses questions (étiquette ``cap-m02-s03``), rien
d'autre. Il naît avec la capsule ; déplacer une section dans « Organiser la capsule » ne le change pas. L'ordre du cours et
les repères des étudiants viennent du plan. Quand la capsule existe, c'est donc son plan qui sert ici, pas une proposition ;
et un nom de fiche d'exercice ne porte pas de numéro de section, car c'est le plan qui place l'exercice.

Tant que la capsule et ses questions sont entièrement vides, ``refaire`` remplace leur plan (copie de l'ancien dans
``trame/sauvegardes/``).

Les objectifs et leur statut viennent d'une version si on la donne (``--version``), sinon du fonds.

Commande : ``python scripts/trameforge/squelettes.py <cours> <module> [--version <id>] [--exercice <objectif>] [--refaire] [--ecrire]``
(sans ``--ecrire``, dit seulement ce qui serait fait).

Licence : GPL v3.
"""
from __future__ import annotations

import re
import shutil
import sys
import time
import unicodedata
from copy import copy
from pathlib import Path

import yaml

ICI = Path(__file__).resolve().parent
for d in (ICI, ICI.parent / "commun", ICI.parent / "capsuleforge", ICI.parent / "quizforge"):
    sys.path.insert(0, str(d))
import chemins  # noqa: E402
import couverture  # noqa: E402
import trame  # noqa: E402
from choix import EXIGIBLES  # noqa: E402

VIDES = {"de", "du", "des", "la", "le", "les", "et", "en", "un", "une", "au", "aux", "par", "sur", "dans", "retrouvees"}
QUESTIONS_PAR_SECTION = [("QCM", 2), ("VF", 1), ("Numerique", 1)]


def _slug(t: str, mots: int = 3) -> str:
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return "_".join([m for m in re.split(r"[^a-z0-9]+", t) if len(m) > 2 and m not in VIDES][:mots])


def _rel(f: Path) -> str:
    return str(f.relative_to(chemins.RACINE)).replace("\\", "/")


def _num(oid: str) -> str:
    return f"{int(oid[4:6])}.{int(oid[7:])}" if oid[4:6].isdigit() else oid[4:]


def objectifs(m: dict, v: dict | None) -> list:
    """Objectifs du module dans cette version : [(objectif, exigible)] ; sans version, tous ceux du fonds."""
    if v is None:
        return [(o, bool(o.get("exigible"))) for o in m.get("objectifs") or [] if o.get("origine") in (None, "fonds")]
    e = next((e for e in v.get("modules", []) if e["module"] == m["id"]), None)
    if not e or (e["statut"] == "impasse" and not any(k.startswith("obj-") and s != "impasse" for k, s in (e.get("sauf") or {}).items())):
        raise ValueError(f"« {v.get('titre') or v['id']} » ne traite pas le module {m['id']}")
    sortie = []
    for o in m.get("objectifs") or []:
        st = (e.get("sauf") or {}).get(o["id"], e["statut"])
        if o["id"] not in (e.get("non_retenus") or []) and st != "impasse":
            sortie.append((o, bool(o.get("exigible")) and st in EXIGIBLES))
    return sortie


def proposer(objs: list, reel: list) -> list:
    """Sections proposées : [{objectif, titre, genre}]. L'ordre et les titres d'une capsule déjà là (vide) sont repris."""
    # rien d'exigible dans cette version : tout va dans le fil, sinon la capsule n'aurait qu'une introduction et une conclusion
    fil = not any(x for _, x in objs)
    connus = {s["objectif"]: (i, s["titre"]) for i, s in enumerate(reel) if s["objectif"]}
    objs = sorted(objs, key=lambda ox: connus.get(ox[0]["id"], (len(reel), ""))[0])
    return [{"objectif": o["id"], "titre": connus.get(o["id"], (0, o["texte"]))[1], "genre": "tronc" if x or fil else "annexe"}
            for o, x in objs]


def plan(objs: list, voulues: list) -> list:
    """Sections numérotées dans l'ordre voulu : introduction, fil principal, conclusion, puis l'approfondissement."""
    par_id, secs, k = {o["id"]: o for o, _ in objs}, [], 0
    ids = [str(s.get("objectif")) for s in voulues]
    if sorted(ids) != sorted(par_id):
        raise ValueError("les objectifs du module ont changé entre-temps : rouvrez « Préparer »")
    if any(not str(s.get("titre") or "").strip() for s in voulues):
        raise ValueError("une section n'a pas de titre")

    def sec(genre, titre, o=None):
        nonlocal k
        k += 1
        secs.append({"id": f"s{k:02d}", "genre": genre, "titre": titre, "objectif": o})
    sec("introduction", "Introduction")
    for genre in ("tronc", "annexe"):
        for s in voulues:
            if (s.get("genre") == "annexe") == (genre == "annexe"):
                sec(genre, str(s["titre"]).strip(), par_id[s["objectif"]])
        if genre == "tronc":
            sec("conclusion", "Conclusion")
    return secs


def plan_reel(chap: dict) -> list:
    """Sections d'une capsule écrite, dans l'ordre de son plan (le fil, puis les approfondissements)."""
    fr, parties = couverture._fr, chap.get("parties") or []
    fiches = {p.get("id"): [Path(str(e.get("fiche"))).stem for e in (p["exercice"] if isinstance(p.get("exercice"), list) else [p.get("exercice")])
                            if isinstance(e, dict) and e.get("fiche")] for p in parties}
    plus_loin = {p.get("id"): fr(p.get("titre")) for p in parties if p.get("type") == "annexe"}
    sortie = []
    for p in sorted(parties, key=lambda p: p.get("type") != "tronc"):
        genre = {"debut": "introduction", "fin": "conclusion"}.get(p.get("place"), "tronc") if p.get("type") == "tronc" else "annexe"
        for s in p.get("sections") or []:
            oid = re.match(r"obj-\w\w\.\d+", str(s.get("objectif") or ""))
            sortie.append({"id": s["id"], "genre": genre, "titre": fr(s.get("titre")), "objectif": oid and oid[0], "pas": len(s.get("pas") or []),
                           "partie": fr(p.get("titre")), "exercices": [f for a in s.get("annexes") or [] for f in fiches.get(a, [])],
                           # ce que la section appelle, dans l'ordre de la lecture immersive
                           "appels": [x for a in s.get("annexes") or [] for x in (
                               [f"approfondissement « {plus_loin[a]} »"] if a in plus_loin else [f"exercice {f}" for f in fiches.get(a, [])])]})
    return sortie


def vierge(dossier: Path, chap: dict, classeurs: list) -> bool:
    """La capsule et ses questions sortent-elles de « Préparer » sans que rien n'y ait été mis ?"""
    neuf = {"id", "titre", "objectif", "questions", "pas", "annexes"}
    if (chap.get("source") or {}).get("statut") != "squelette" or set(chap["source"]) - {"statut", "note"} \
            or any(f.name not in ("chapitre.yaml", "sauvegardes") for f in dossier.iterdir()):
        return False
    for p in chap.get("parties") or []:
        if p.get("exercice") or any(s.get("pas") or set(s) - neuf for s in p.get("sections") or []):
            return False
    return not any(couverture._questions(f) for f in classeurs)


def chapitre(m: dict, secs: list, banque: str) -> dict:
    import format_chapitre as F
    import nouvelle

    def section(s):
        out = {"id": s["id"], "titre": s["titre"]}
        if s["objectif"]:
            out["objectif"] = f"{s['objectif']['id']} : {s['objectif']['texte']}"
            out["questions"] = [{"banque": banque, "etiquette": f"cap-{m['id']}-{s['id']}", "nombre": 3}]
        return {**out, "pas": []}
    de = lambda g: [section(s) for s in secs if s["genre"] == g]
    parties = [{"id": "introduction", "titre": "Introduction", "type": "tronc", "place": "debut", "sections": de("introduction")}]
    if de("tronc"):
        parties.append({"id": "principale", "titre": m["titre"], "type": "tronc", "place": "libre", "sections": de("tronc")})
    parties.append({"id": "conclusion", "titre": "Conclusion", "type": "tronc", "place": "fin", "sections": de("conclusion")})
    if de("annexe"):
        parties.append({"id": "approfondissement", "titre": "Pour aller plus loin", "type": "annexe", "sections": de("annexe")})
        appelle = parties[1] if len(parties) > 3 else parties[0]
        appelle["sections"][-1]["annexes"] = ["approfondissement"]
    return {"format": F.FORMAT, "titre": m["titre"], "langues": {"source": "fr"}, "ecran": {"largeur": 1920, "hauteur": 1080},
            "source": {"statut": "squelette", "note": "Plan préparé par TrameForge d'après les objectifs du module : une section par "
                                                      "objectif. À recouper une fois la durée connue (5 à 6 min au plus par section)."},
            "reglages": nouvelle.REGLAGES, "masques": [], "parcours": nouvelle.PARCOURS, "parties": parties}


def ecrire_banque(f: Path, m: dict, secs: list):
    import openpyxl
    import quizforge
    provisoire = f.with_name("~" + f.name)
    quizforge.creer_modele(provisoire, vide=True, onglets=[t for t, _ in QUESTIONS_PAR_SECTION])
    wb = openpyxl.load_workbook(provisoire)
    provisoire.unlink()
    lm = wb["Lisez-moi"]
    lm.insert_rows(1, 3)
    lm["A1"] = f"{m['id']} {m['titre']} : questions à écrire (squelette de TrameForge)"
    lm["A2"] = ("Titres et étiquettes sont prêts. Écrivez la question et ses réponses ; une ligne dont la question est vide est "
                "ignorée. Changez de type en déplaçant la ligne d'un onglet à l'autre, ajoutez ou supprimez des lignes librement.")
    lm["A1"].font = openpyxl.styles.Font(bold=True, size=14)
    rang = {s["id"]: 0 for s in secs}
    for typ, nb in QUESTIONS_PAR_SECTION:
        ws = wb[typ]
        tete = [c.value for c in ws[1]]
        if "Tags" not in tete:
            c = ws.cell(1, len(tete) + 1, "Tags")
            c.font, c.fill = copy(ws.cell(1, 1).font), copy(ws.cell(1, 1).fill)
            ws.column_dimensions[c.column_letter].width = 34
            tete.append("Tags")
        k = 0
        for s in secs:
            for _ in range(nb if s["genre"] in ("tronc", "annexe") else 0):
                k, rang[s["id"]] = k + 1, rang[s["id"]] + 1
                sec = f"{m['id']}-{s['id']}"
                for t, val in (("Num", k), ("Titre", f"{sec}-{rang[s['id']]}"),
                               ("Tags", ";".join([sec, *([s["objectif"]["id"]] if s["objectif"] else []), f"cap-{sec}"]))):
                    ws.cell(k + 1, tete.index(t) + 1, val)
    wb.save(f)


def fiche_exercice(m: dict, o: dict, nom: str, titre_cours: str, reservoir: list) -> str:
    """Fiche ExoForge commentée ; écrite en texte, car elle se lit et se complète à la main."""
    q = lambda t: yaml.safe_dump(str(t), allow_unicode=True, width=10 ** 6, default_style='"').strip()
    sujets = "".join(f"#   - {e['titre']} ({e.get('source') or e.get('type') or 'fonds'})\n" for e in reservoir[:12]) \
        or "#   (aucun pour l'instant)\n"
    if len(reservoir) > 12:
        sujets += f"#   … et {len(reservoir) - 12} autres : page Trame du cours, onglet « Séances et exercices »\n"
    return f"""# SQUELETTE à compléter (TrameForge). Objectif {_num(o['id'])} : {o['texte']}
# Tant qu'une réponse « attendu » manque, ExoForge refuse de construire l'exercice.
# Retirez la ligne « a_ecrire » quand il est prêt. Mode d'emploi : outils/exoforge/README.md
# Exercices du fonds qui travaillent cet objectif, à adapter :
{sujets}
a_ecrire: true
id: {nom}
titre: {q('Exercice : ' + m['titre'])}
cours: {q(titre_cours + ' — ' + m['titre'])}

donnees:
  tirage: {{}}        # valeurs tirées, par exemple  F: {{parmi: [10, 15, 20]}}
  calculs: {{}}       # par exemple  sigma: "F*1000/S"
  fixe: {{}}          # les valeurs de la version sans tirage

rappel:
  titre: "Énoncé"
  texte: ""

etapes:
  - id: demarche
    type: choix
    titre: "Question 1 : choisir la démarche"
    enonce: ""
    options: []       # au moins deux ; « correct: true » pour la bonne, « retour » pour expliquer chaque erreur
    explication: ""
  - id: resultat
    type: numerique
    titre: "Question 2 : calculer"
    enonce: ""
    attendu: ""       # l'expression de la réponse
    erreurs: []       # une par erreur fréquente : {{si: "...", message: "..."}}
    indice: ""        # la démarche, jamais le résultat
    solution: ""

conclusion:
  titre: "Bilan"
  recommencer: true
"""


LIEN = re.compile(r"^# Objectifs travaillés :(.*)$", re.M)


def objectifs_fiche(t: str) -> list:
    """Objectifs d'une fiche : la ligne « Objectifs travaillés » si elle y est, sinon celui pour lequel elle a été préparée.
    C'est un commentaire : l'exercice construit, celui des étudiants, ne le contient pas."""
    if lien := LIEN.search(t):
        return re.findall(r"obj-\w\w\.\d+", lien[1])
    o = re.search(r"^#.*\bObjectif (\d+)\.(\d+) :", t, re.M)
    return [f"obj-{int(o[1]):02d}.{int(o[2]):02d}"] if o else []


def relier(cours: str, module: str, fiche: str, voulus: list) -> dict:
    """Écrit en tête d'une fiche les objectifs qu'elle travaille ; le reste de la fiche ne change pas."""
    d, fonds, _, versions, _ = trame.charger(cours)
    connus = {o["id"] for m in trame.avec_introduction(versions, fonds)[1]["modules"] for o in m.get("objectifs") or []}
    f = next((f for f in couverture._sources(cours).get(module, {}).get("exercices", []) if f.stem == fiche), None)
    if not f:
        raise ValueError(f"exercice introuvable : « {fiche} »")
    if inconnus := [str(o) for o in voulus if o not in connus]:
        raise ValueError("objectif inconnu : " + ", ".join(inconnus))
    b = f.read_bytes()
    t, fin = b.decode("utf-8"), "\r\n" if b"\r\n" in b else "\n"
    ligne = "# Objectifs travaillés : " + (", ".join(sorted(set(voulus))) or "aucun")
    neuf = LIEN.sub(lambda m: ligne + ("\r" if m[0].endswith("\r") else ""), t, count=1) if LIEN.search(t) else ligne + fin + t
    if neuf != t:
        _mettre_de_cote(d, [f])
        f.write_bytes(neuf.encode("utf-8"))
    nums = ", ".join(_num(o) for o in sorted(set(voulus)))
    return {"ok": True, "message": f"« {fiche} » travaille {'les objectifs' if len(set(voulus)) > 1 else 'l’objectif'} {nums}." if nums
            else f"« {fiche} » n'est relié à aucun objectif."}


def fiches_la(fichiers: list, reel: list) -> list:
    """Exercices déjà là : objectifs (écrits en tête de la fiche), à compléter ou non, placé dans la capsule ou non."""
    places = {f for s in reel for f in s["exercices"]}
    sortie = []
    for f in fichiers:
        t = f.read_text(encoding="utf-8")
        sortie.append({"chemin": _rel(f), "nom": f.stem, "objectifs": objectifs_fiche(t),
                       "a_remplir": bool(re.search(r"^a_ecrire:\s*true", t, re.M)), "place": f.stem in places})
    return sortie


def _mettre_de_cote(d: Path, fichiers: list):
    """Copie les fichiers dans ``trame/sauvegardes/<date>/``, après avoir vérifié qu'aucun n'est ouvert ailleurs."""
    for f in fichiers:
        try:
            with f.open("r+b"):
                pass
        except OSError:
            raise ValueError(f"« {f.name} » est ouvert dans un autre logiciel : fermez-le, puis recommencez") from None
    cote = d / "sauvegardes" / time.strftime("%Y%m%d_%H%M%S")
    cote.mkdir(parents=True, exist_ok=True)
    for f in fichiers:
        shutil.copy2(f, cote / (f"{f.parent.name}_{f.name}" if f.name == "chapitre.yaml" else f.name))
    return cote


def preparer(cours: str, module: str, version: str | None = None, quoi=("capsule", "questions"), exercices: dict | None = None,
             ecrire: bool = False, sections: list | None = None, refaire: bool = False) -> dict:
    """Dit ce qui existe et ce qui serait écrit pour un module ; l'écrit si ``ecrire``.
    ``exercices`` : combien de fiches d'exercice ajouter pour chaque objectif, en plus de celles qui existent.
    ``sections`` : l'ordre, les titres et la place voulus ([{objectif, titre, genre}]) d'une capsule à créer.
    ``refaire`` : remplace le plan d'une capsule et de ses questions, seulement si elles sont encore vides."""
    import format_chapitre as F
    d, fonds, _, versions, _ = trame.charger(cours)
    versions, fonds = trame.avec_introduction(versions, fonds)
    m = next((m for m in fonds["modules"] if m["id"] == module and m["id"] != "histoire"), None)
    if not m:
        raise ValueError(f"module inconnu : « {module} »")
    v = next((v for v in versions if v["id"] == version), None)
    if version and not v:
        raise ValueError(f"version inconnue : « {version} »")
    objs = objectifs(m, v)
    if not objs:
        raise ValueError(f"le module {module} n'a pas d'objectif à travailler : écrivez-les d'abord")
    src = couverture._sources(cours).get(module, {})
    dossiers, classeurs = src.get("capsules", []), src.get("questions", [])
    chap = (trame._yaml(dossiers[0] / "chapitre.yaml") or {}) if dossiers else {}
    reel = plan_reel(chap)
    vide = len(dossiers) == 1 and len(classeurs) < 2 and vierge(dossiers[0], chap, classeurs)
    if refaire and not vide:
        raise ValueError("cette capsule ou ses questions ne sont plus vides : son plan se change dans « Organiser la capsule »")
    voulues = sections or proposer(objs, reel)
    par_id = {o["id"]: o for o in m.get("objectifs") or []}
    creer = refaire or not dossiers
    secs = plan(objs, voulues) if creer else [{**s, "objectif": par_id.get(s["objectif"])} for s in reel]
    titre_cours = (trame._yaml(d.parent / "cours.yaml") or {}).get("titre") or cours
    if isinstance(titre_cours, dict):
        titre_cours = titre_cours.get("fr") or next(iter(titre_cours.values()))
    nom, sortie = f"{module}_{_slug(m['titre'])}", []

    def ajouter(genre, f, existants, faire, detail):
        deja = [_rel(x) for x in existants] or ([_rel(f)] if f.exists() else [])
        remplace = bool(deja) and refaire and genre != "exercice"
        etat = "à refaire" if remplace else "existe" if deja else "à écrire"
        if ecrire and etat != "existe":
            f.parent.mkdir(parents=True, exist_ok=True)
            faire(f)
            etat = "refait" if remplace else "écrit"
        sortie.append({"genre": genre, "chemin": _rel(f) if remplace else (deja or [_rel(f)])[0], "etat": etat,
                       "detail": "laissé tel quel" if etat == "existe" else detail})

    n = sum(1 for s in secs if s["genre"] in ("tronc", "annexe"))
    cote, renommes = None, []
    classeur = classeurs[0] if classeurs else chemins.DATA / "quizforge" / cours / f"{nom}.xlsx"
    if creer and "capsule" in quoi:
        nouveau = chapitre(m, secs, f"{classeur.stem}_banque.yaml")
        fichier = dossiers[0] / "chapitre.yaml" if dossiers else \
            chemins.DATA / "capsuleforge" / f"{cours}_{nom}"[:48].rstrip("_") / "chapitre.yaml"
        err, _ = F.verifier(nouveau, fichier.parent)
        if err:
            raise ValueError("plan refusé par CapsuleForge : " + " ; ".join(err))
    # refaire : la capsule et ses questions vont ensemble, car les questions portent le numéro de leur section
    if refaire:
        quoi = ("capsule", "questions")
        # les fiches encore à compléter perdent le numéro de section de leur nom : il ne voudrait plus rien dire
        for f in src.get("exercices", []):
            t = f.read_text(encoding="utf-8")
            neuf = f.with_name(re.sub(r"^(m\d\d)_s\d\d_", r"\1_", f.name))
            if neuf != f and not neuf.exists() and neuf not in [b for _, b, _ in renommes] and re.search(r"^a_ecrire:\s*true", t, re.M):
                renommes.append((f, neuf, re.sub(rf"^id: {re.escape(f.stem)}\s*$", f"id: {neuf.stem}", t, flags=re.M)))
        if ecrire:
            cote = _mettre_de_cote(d, [fichier, *classeurs, *[a for a, _, _ in renommes]])
            for a, b, t in renommes:
                b.write_text(t, encoding="utf-8")
                a.unlink()
    if "capsule" in quoi:
        ajouter("capsule", fichier if creer else dossiers[0], dossiers, lambda f: F.ecrire(nouveau, f),
                f"{len(secs)} sections, dont {n} pour les objectifs")
    if "questions" in quoi:
        ajouter("questions", classeur, classeurs, lambda f: ecrire_banque(f, m, secs),
                f"{n * sum(k for _, k in QUESTIONS_PAR_SECTION)} questions à écrire, déjà étiquetées")
    voulus = {o: int(k) for o, k in (exercices or {}).items() if int(k) > 0}
    du_fonds = (trame._yaml(d / "exercices.yaml") or {}).get("exercices", []) if voulus else []
    for oid, combien in voulus.items():
        o = next((o for o, _ in objs if o["id"] == oid), None)
        if not o:
            raise ValueError(f"l'objectif {oid} n'est pas travaillé ici")
        if combien > 10:
            raise ValueError("dix exercices au plus par objectif à la fois")
        base = f"{module}_{_slug(o['texte'])}"
        dossier = chemins.DATA / "exoforge" / cours
        reservoir = [e for e in du_fonds if oid in (e.get("travaille") or [])]
        pris = {b.stem for _, b, _ in renommes}
        libres = (x for x in (base if i == 1 else f"{base}_{i}" for i in range(1, 1000))
                  if x not in pris and not (dossier / f"{x}.yaml").exists())
        for nex in [next(libres) for _ in range(combien)]:
            ajouter("exercice", dossier / f"{nex}.yaml", [],
                    lambda f, nex=nex, o=o, reservoir=reservoir: f.write_text(
                        fiche_exercice(m, o, nex, titre_cours, reservoir), encoding="utf-8"),
                    f"objectif {_num(oid)}, {len(reservoir)} exercice(s) du fonds à adapter")
    if ecrire:                                        # ce qui est là maintenant
        rattaches = rattacher(cours, sortie)
        src = couverture._sources(cours).get(module, {})
    return {"ok": True, "module": module, "fichiers": sortie, "exercices": fiches_la(src.get("exercices", []), reel),
            "objectifs": [{"id": o["id"], "texte": o["texte"]} for o, _ in objs], "capsule": dossiers[0].name if dossiers else None,
            "reel": not creer, "vide": vide, "sections": voulues, "sauvegarde": _rel(cote) if cote else None,
            "renommes": [[a.stem, b.stem] for a, b, _ in renommes], "rattaches": rattaches if ecrire else [],
            "plan": [{**{k: s.get(k) for k in ("id", "genre", "titre", "pas", "exercices", "appels", "partie")}, "objectif": s["objectif"] and s["objectif"]["id"]} for s in secs]}


def placer(cours: str, module: str, fiche: str, section: str) -> dict:
    """Fait appeler une fiche d'exercice à la fin d'une section de la capsule (copie de l'ancien chapitre dans ``sauvegardes/``)."""
    import format_chapitre as F
    src = couverture._sources(cours).get(module, {})
    f = next((f for f in src.get("exercices", []) if f.stem == fiche), None)
    if not f or len(src.get("capsules", [])) != 1:
        raise ValueError(f"exercice ou capsule introuvable pour le module {module}")
    dossier = src["capsules"][0]
    y = dossier / "chapitre.yaml"
    chap = F.lire(y)
    if fiche in {x for s in plan_reel(chap) for x in s["exercices"]}:
        raise ValueError("cet exercice est déjà placé : il se déplace dans « Organiser la capsule »")
    s = next((s for p in chap["parties"] for s in p.get("sections") or [] if s["id"] == section), None)
    if not s:
        raise ValueError("cette section n'existe plus : rouvrez « Préparer »")
    # une partie que plus aucune section n'appelle ressert
    deja = next((p for p in chap["parties"] if isinstance(p.get("exercice"), dict) and p["exercice"].get("fiche") == f.name), None)
    if not deja:
        base = "exo_" + re.sub(r"^m\d\d_(s\d\d_)?", "", f.stem)
        pris = {p.get("id") for p in chap["parties"]}
        ident = next(x for x in (base if i == 1 else f"{base}_{i}" for i in range(1, 1000)) if x not in pris)
        contenu = trame._yaml(f) or {}
        # une fiche encore à remplir porte le titre du module : l'objectif la distingue mieux des autres
        but = re.search(r"^#.*\bObjectif \d+\.\d+ : (.+)", f.read_text(encoding="utf-8"), re.M) if contenu.get("a_ecrire") else None
        titre = but[1].strip() if but else couverture._fr(contenu.get("titre")) or f.stem
        deja = {"id": ident, "titre": re.sub(r"^\s*exercice\s*:\s*", "", titre, flags=re.I), "type": "exercice",
                "exercice": {"outil": "exoforge", "fiche": f.name}, "sections": []}
        rang = next((i for i, p in enumerate(chap["parties"]) if p.get("type") == "annexe"), len(chap["parties"]))
        chap["parties"].insert(rang, deja)
    s["annexes"] = [*(s.get("annexes") or []), deja["id"]]
    err, _ = F.verifier(chap, dossier)
    if err:
        raise ValueError("plan refusé par CapsuleForge : " + " ; ".join(err))
    (dossier / "sauvegardes").mkdir(exist_ok=True)
    shutil.copy2(y, dossier / "sauvegardes" / f"chapitre_{time.strftime('%Y%m%d_%H%M%S')}.yaml")
    F.ecrire(chap, y)
    return {"ok": True, "message": f"« {fiche} » est appelé à la fin de « {couverture._fr(s.get('titre'))} »."}


def rattacher(cours: str, fichiers: list) -> list:
    """Ajoute aux sources du cours les dossiers des fichiers écrits, s'il ne les connaît pas : sinon l'Atelier ne les verrait pas."""
    sys.path.insert(0, str(ICI.parent / "forge"))
    import cours as K
    c, ajoutes = K.trouver(cours), []
    types = {"capsule": "capsules", "questions": "questions", "exercice": "exercices"}
    for x in fichiers:
        if x["etat"] != "écrit" or any(K.correspond(x["chemin"], m) for m in (c.get("sources") or {}).get(types[x["genre"]]) or []):
            continue
        ajoutes.append(K.ajouter_source(c, types[x["genre"]], str(Path(x["chemin"]).parent)))
    if ajoutes:
        K.ecrire(c)
    return ajoutes


def main(argv: list) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Squelettes d'un module (n'écrase jamais rien).")
    ap.add_argument("cours")
    ap.add_argument("module")
    ap.add_argument("--version")
    ap.add_argument("--exercice", action="append", help="objectif d'un exercice à préparer (obj-04.02) ; à répéter pour en préparer plusieurs")
    ap.add_argument("--refaire", action="store_true", help="remplacer le plan d'une capsule et de questions encore vides (copie gardée)")
    ap.add_argument("--ecrire", action="store_true")
    a = ap.parse_args(argv)
    try:
        r = preparer(a.cours, a.module, a.version, exercices={o: a.exercice.count(o) for o in a.exercice or []}, ecrire=a.ecrire, refaire=a.refaire)
    except ValueError as e:
        print(e)
        return 1
    for s in r["plan"]:
        print(f"  {s['id']} {s['genre']:<12} {s['titre']}")
    for f in r["fichiers"]:
        print(f"{f['etat']} : {f['chemin']} ({f['detail']})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
