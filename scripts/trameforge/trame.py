"""TrameForge — lecture de la trame d'un cours (pour la page en lecture de l'Atelier) et export en Excel.

La trame est écrite par ``import_carte.py`` dans ``data/cours/<cours>/trame/`` : ``fonds.yaml``, ``cadres.yaml``,
``versions/<id>.yaml`` et ``import_signalements.yaml``. Ce module ne l'écrit jamais. S'y ajoutent deux sortes de
fichiers écrits à la main, que l'import ne touche pas : ``exercices.yaml`` (les exercices du fonds : ce qu'ils
requièrent, ce que leur énoncé fournit) et ``complements/<version>.yaml`` (exceptions au grain de l'objectif, rôle
des exercices, séances avec leur socle et leur réservoir). Une **version dérivée** (``derive_de`` dans
``versions/<id>.yaml``, écrite à la main) reprend statuts, séances et limites de sa version de départ et n'écrit que
ce qu'elle change (``changements`` : statut d'une notion, avec sa raison) ou ajoute (ressources, exercices en
autonomie, quiz). Une version importée peut aussi dire de quelle version elle vient (``vient_de`` dans ses compléments) :
les changements sont alors calculés, et les ``raisons`` écrites à la main.

- ``lire(cours)`` rend ce qu'il faut à la page ``trame.html`` : modules (prérequis, rappels, approches et variantes),
  versions (cadre, statut de chaque module avec ses exceptions, trame détaillée), notions et leurs modules,
  approches et variantes à compléter, signalements de l'import.
- ``exporter(cours)`` écrit ``trame/export_trame.xlsx`` pour relire hors de l'Atelier ou partager avec d'autres
  enseignants : modules × versions, notions × versions (comme la carte du fonds), objectifs, approches et variantes,
  séances et exercices, cadres, signalements. Les couleurs sont celles de la page.

Commande : ``python scripts/trameforge/trame.py <cours> [--exporter]``

Licence : GPL v3.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import yaml

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "commun"))
import chemins  # noqa: E402

sys.path.insert(0, str(ICI))
from statuts import statut_module  # noqa: E402

STATUTS = ["cours", "TD", "autonomie programmée", "autonomie libre, exigible", "autonomie libre, non exigible",
           "survolé", "évoqué", "impasse"]
# couleur par famille ; « r » : rayé (non exigible) — mêmes valeurs que trame.html
COULEURS = {"cours": ("1F3A5F", "FFFFFF", False), "TD": ("5B8FD6", "FFFFFF", False),
            "autonomie programmée": ("0F766E", "FFFFFF", False), "autonomie libre, exigible": ("4CAF50", "FFFFFF", False),
            "autonomie libre, non exigible": ("4CAF50", "1D2433", True), "survolé": ("E8A33D", "1D2433", False),
            "évoqué": ("E8A33D", "1D2433", True), "impasse": ("D4D4D4", "555555", False)}


def dossier(cours: str) -> Path:
    for racine in (chemins.DATA / "cours", chemins.DONNEES / "cours"):
        d = racine / cours / "trame"
        if (d / "fonds.yaml").is_file():
            return d
    raise ValueError(f"pas de trame pour le cours « {cours} » : lancez d'abord l'import de la carte du fonds "
                     f"(scripts/trameforge/import_carte.py)")


def _yaml(f: Path):
    return yaml.safe_load(f.read_text(encoding="utf-8")) if f.is_file() else None


def charger(cours: str):
    d = dossier(cours)
    fonds = _yaml(d / "fonds.yaml")
    cadres = (_yaml(d / "cadres.yaml") or {}).get("cadres", [])
    ordre = [c["id"] for c in cadres]
    versions = [_yaml(f) for f in sorted((d / "versions").glob("*.yaml"))]
    versions.sort(key=lambda v: (ordre.index(v.get("cadre")) if v.get("cadre") in ordre else 99, v["id"]))
    sig = (_yaml(d / "import_signalements.yaml") or {}).get("signalements", [])
    comp = {c.get("version"): c for c in (_yaml(f) for f in sorted((d / "complements").glob("*.yaml"))) if c}
    for v in versions:
        c = comp.get(v["id"])
        if not c:
            continue
        for e in v.get("modules", []):
            if e["module"] in (c.get("sauf") or {}):
                e["sauf"] = {**(e.get("sauf") or {}), **c["sauf"][e["module"]]}
        v["complements"] = c
    sig = sig + deriver(versions, fonds)
    return d, fonds, cadres, versions, sig


def _liste(x) -> list:
    return x if isinstance(x, list) else [x]


def deriver(versions: list, fonds: dict) -> list:
    """Complète chaque version dérivée à partir de sa version de départ, sans rien écrire : reprend ses statuts et ses
    séances, applique les changements de statut des notions, puis redéduit le statut des modules. Pose aussi dans
    ``ecarts`` ce qui change d'une version à l'autre, notion par notion. Rend les signalements."""
    par_id = {v["id"]: v for v in versions}
    faites, sig = set(), []
    refs = {n["ref"] for n in fonds["notions"]}
    notions_de = {m["id"]: m.get("notions") or [] for m in fonds["modules"] if m["id"] != "histoire"}
    choix = {m["id"]: [c for c in ("approche", "variante") if m.get(c + "s")] for m in fonds["modules"]}

    def appliquer(v):
        st, touches = dict(v.get("notions") or {}), set()
        for ch in v.get("changements") or []:
            if ch.get("type", "statut") != "statut":
                sig.append(f"Version {v['id']} : changement de type « {ch['type']} » non pris en compte")
                continue
            vers = ch.get("vers")
            if vers is not None and vers not in STATUTS:
                sig.append(f"Version {v['id']} : statut inconnu « {vers} », changement non pris en compte")
                continue
            for ref in _liste(ch["cible"]):
                if ref not in refs:
                    sig.append(f"Version {v['id']} : notion inconnue « {ref} », changement non pris en compte")
                    continue
                if "de" in ch and st.get(ref) != ch["de"]:
                    sig.append(f"Version {v['id']}, {ref} : le changement part de « {ch['de']} », mais la version de "
                               f"départ dit « {st.get(ref) or 'absente'} »")
                if vers is None:
                    st.pop(ref, None)
                else:
                    st[ref] = vers
                touches.add(ref)
        if not touches:
            return
        v["notions"] = st
        anciens, modules = {e["module"]: e for e in v.get("modules", [])}, []
        for mid, cites in notions_de.items():
            if not any(_section(r) in touches for r in cites):
                if mid in anciens:
                    modules.append(anciens[mid])
                continue
            principal, sauf = statut_module(cites, st)
            if principal is None:
                continue
            e = {**{c: None for c in choix[mid]}, **anciens.get(mid, {}), "module": mid, "statut": principal}
            e.pop("sauf", None)
            if sauf:
                e["sauf"] = dict(sauf)
            modules.append(e)
        v["modules"] = modules
        # la trame détaillée commente les statuts de départ : on n'en garde que la séance
        if v.get("trame_detaillee"):
            v["trame_detaillee"] = {"modules": [{k: x[k] for k in ("module", "seance") if k in x}
                                                for x in v["trame_detaillee"].get("modules", [])]}

    def completer(v, chemin=()):
        if v["id"] in faites or not v.get("derive_de"):
            return
        if v["id"] in chemin:
            raise ValueError("versions qui dérivent l'une de l'autre en boucle : " + " → ".join(chemin + (v["id"],)))
        base = par_id.get(v["derive_de"])
        if not base:
            raise ValueError(f"la version « {v['id']} » dérive de « {v['derive_de']} », qui n'existe pas")
        completer(base, chemin + (v["id"],))
        for cle in ("modules", "notions", "trame_detaillee", "complements"):
            if cle not in v and cle in base:
                v[cle] = copy.deepcopy(base[cle])
        (v.get("complements") or {}).pop("vient_de", None)
        appliquer(v)
        faites.add(v["id"])

    for v in versions:
        completer(v)
    for v in versions:
        c = v.get("complements") or {}
        depart = v.get("derive_de") or c.get("vient_de")
        if not depart:
            continue
        if depart not in par_id:
            sig.append(f"Version {v['id']} : elle dit venir de « {depart} », qui n'existe pas")
            continue
        raisons = {r: ch.get("raison") for ch in (v.get("changements") if v.get("derive_de") else c.get("raisons")) or []
                   for r in _liste(ch["cible"])}
        a, b = par_id[depart].get("notions") or {}, v.get("notions") or {}
        v["depart"] = depart
        v["ecarts"] = [{"ref": n["ref"], "titre": n.get("titre"), "de": a.get(n["ref"]), "vers": b.get(n["ref"]),
                        "raison": raisons.get(n["ref"])}
                       for n in fonds["notions"] if a.get(n["ref"]) != b.get(n["ref"])]
    return sig


PRESENT = lambda st: bool(st) and st != "impasse"  # noqa: E731


def _module_de(ref: str) -> str:
    return "m" + ref.split("-")[1].split(".")[0] if ref.startswith("obj-") else ref


def _vu(v: dict):
    """Ce que la version traite : un module requis demande plus qu'« évoqué » ; un objectif, au moins « évoqué »."""
    statut = {e["module"]: e for e in v.get("modules", [])}

    def vu(ref):
        e = statut.get(_module_de(ref))
        if not e:
            return False
        if ref.startswith("obj-") and ref in (e.get("sauf") or {}):
            return PRESENT(e["sauf"][ref])
        if not ref.startswith("obj-"):
            return PRESENT(e["statut"]) and e["statut"] != "évoqué"
        return PRESENT(e["statut"])
    return vu


def hors_seance(d: Path, v: dict) -> list:
    """Exercices du fonds qu'aucune séance de la version ne place (examens, rattrapages, oraux…), avec ce qui leur
    manquerait dans cette version : de quoi choisir un réservoir pour une autre version."""
    places = {it["exercice"] for s in ((v.get("complements") or {}).get("seances") or [])
              for cle in ("socle", "reservoir") for it in (s.get(cle) or [])}
    places |= {it["exercice"] for a in (v.get("autonomie") or {}).values() for l in a.values() for it in l or []}
    vu = _vu(v)
    return [{"id": e["id"], "titre": e.get("titre"), "type": e.get("type", "TD"), "source": e.get("source"),
             "note": e.get("note"), "requiert": e.get("requiert", []), "fournit": e.get("fournit", []),
             "manque": [r for r in e.get("requiert", []) if not vu(r) and r not in e.get("fournit", [])]}
            for e in (_yaml(d / "exercices.yaml") or {}).get("exercices", []) if e["id"] not in places]


TRAVAILLES = ("cours", "TD", "autonomie programmée", "autonomie libre, exigible")
AUTONOMIE = {"conseille": "conseillé", "au_choix": "au choix"}


def sans_exercice(d: Path, fonds: dict, v: dict) -> list:
    """Objectifs exigibles des modules traités en cours, en TD ou en autonomie exigible qu'aucun exercice placé par la version ne travaille ;
    « quiz » dit si un quiz de la version les vise, « limite » si c'est une limite connue (texte qui commence par
    l'identifiant du module ou de l'objectif). Vide pour une version sans séances : rien n'y est placé."""
    c = v.get("complements") or {}
    if not c.get("seances"):
        return []
    hors = {e["id"] for e in hors_seance(d, v)}
    travaille = {o for e in (_yaml(d / "exercices.yaml") or {}).get("exercices", []) if e["id"] not in hors
                 for o in e.get("travaille") or []}
    vises = {o for q in v.get("quiz") or [] for o in q.get("objectifs", [])}
    limites = {str(t).split(" :")[0].strip() for t in c.get("limites") or []}
    statut = {e["module"]: e for e in v.get("modules", [])}
    return [{"id": o["id"], "texte": o.get("texte"), "module": m["id"], "quiz": o["id"] in vises,
             "limite": o["id"] in limites or m["id"] in limites}
            for m in fonds["modules"] if (statut.get(m["id"]) or {}).get("statut") in TRAVAILLES
            for o in m.get("objectifs", [])
            if o.get("exigible") and o["id"] not in travaille
            and (statut[m["id"]].get("sauf") or {}).get(o["id"]) != "impasse"]


def seances(d: Path, v: dict) -> list:
    """Séances d'une version, avec pour chaque exercice ce qui lui manque : un prérequis ni traité dans la version,
    ni fourni par l'énoncé d'un exercice du socle d'une séance précédente (ou de la même, plus haut)."""
    c = v.get("complements") or {}
    if not c.get("seances"):
        return []
    ex = {e["id"]: e for e in (_yaml(d / "exercices.yaml") or {}).get("exercices", [])}
    vu = _vu(v)

    fourni, sortie = {}, []
    roles = c.get("exercices") or {}
    for s in c["seances"]:
        out = {"id": s["id"], "titre": s.get("titre"), "note": s.get("note"), "socle": [], "reservoir": []}
        for cle in ("socle", "reservoir"):
            for it in s.get(cle) or []:
                e = ex.get(it["exercice"], {"titre": it["exercice"], "inconnu": True})
                manque = [r for r in e.get("requiert", []) if not vu(r) and r not in fourni and _module_de(r) not in fourni]
                par = sorted({f"{fourni.get(r) or fourni.get(_module_de(r))}" for r in e.get("requiert", [])
                              if not vu(r) and (r in fourni or _module_de(r) in fourni)})
                r = roles.get(it["exercice"], {})
                out[cle].append({"id": it["exercice"], "titre": e.get("titre"), "questions": it.get("questions"),
                                 "pourquoi": it.get("pourquoi"), "requiert": e.get("requiert", []),
                                 "fournit": e.get("fournit", []), "note": e.get("note"), "inconnu": e.get("inconnu", False),
                                 "role": r.get("role", "entraînement"), "aussi": r.get("aussi"),
                                 "exigible": r.get("exigible", True), "manque": manque, "couvert_par": par})
                if cle == "socle":
                    for f in e.get("fournit", []):
                        fourni.setdefault(f, f"{s['id']} : {e.get('titre')}")
        # en autonomie : après la séance, donc avec ce que son socle a fourni
        out["autonomie"] = []
        for cle, nom in AUTONOMIE.items():
            for it in ((v.get("autonomie") or {}).get(s["id"]) or {}).get(cle) or []:
                e = ex.get(it["exercice"], {"titre": it["exercice"], "inconnu": True})
                out["autonomie"].append({
                    "id": it["exercice"], "titre": e.get("titre"), "place": nom, "questions": it.get("questions"),
                    "pourquoi": it.get("pourquoi"), "source": e.get("source"), "requiert": e.get("requiert", []),
                    "inconnu": e.get("inconnu", False),
                    "manque": [r for r in e.get("requiert", [])
                               if not vu(r) and r not in fourni and _module_de(r) not in fourni]})
        sortie.append(out)
    return sortie


def _section(ref: str) -> str:
    return ref if ref.startswith(("Annexe", "H.")) else ".".join(ref.split(".")[:2])


def lire(cours: str) -> dict:
    d, fonds, cadres, versions, sig = charger(cours)
    par_cadre = {c["id"]: c for c in cadres}
    modules = []
    rattache = {}
    for m in fonds["modules"]:
        for r in m.get("notions", []):
            rattache.setdefault(_section(r), set()).add("hist." if m["id"] == "histoire" else m["id"])
        modules.append({"id": m["id"], "num": m.get("num"), "titre": m["titre"],
                        "prer": str(m.get("prerequis") or ""), "rappel": str(m.get("un_rappel_suffit_pour") or ""),
                        "nobj": len(m.get("objectifs", [])),
                        "appr": [o["nom"] for o in m.get("approches", [])],
                        "vari": [o["nom"] for o in m.get("variantes", [])]})
    sortie = []
    for v in versions:
        c = par_cadre.get(v.get("cadre"), {})
        td = {e["module"]: e for e in (v.get("trame_detaillee") or {}).get("modules", [])}
        mods = {}
        for e in v.get("modules", []):
            t = td.get(e["module"], {})
            mods[e["module"]] = {"statut": e["statut"], "sauf": e.get("sauf"),
                                 "approche": e.get("approche"), "variante": e.get("variante"),
                                 "seance": t.get("seance"), "signal": t.get("signalement"), "reponse": t.get("reponse")}
        sortie.append({"id": v["id"], "titre": v.get("titre") or v["id"], "derive_de": v.get("derive_de"),
                       "seances": seances(d, v), "hors_seance": hors_seance(d, v),
                       "limites": (v.get("complements") or {}).get("limites") or [],
                       "depart": v.get("depart"), "ecarts": v.get("ecarts") or [],
                       "etat": v.get("etat"), "ressources": v.get("ressources") or [], "quiz": v.get("quiz") or [],
                       "sans_exercice": sans_exercice(d, fonds, v),
                       "cadre": {k: c.get(k) for k in ("ecole", "seances", "ects", "charge_h", "avant", "apres")},
                       "modules": mods})
    notions = [{"ref": n["ref"], "titre": n.get("titre"), "mods": sorted(rattache.get(n["ref"], [])),
                "ns": len(n.get("sous_sections", []))} for n in fonds["notions"]]
    choix = [{"module": m["id"], "type": k[:-1], "nom": o["nom"], "nobj": len(o.get("objectifs", [])),
              "nnot": len(o.get("notions", []))} for m in fonds["modules"] for k in ("approches", "variantes")
             for o in m.get(k, [])]
    return {"ok": True, "cours": cours, "dossier": str(d.relative_to(chemins.RACINE)).replace("\\", "/"),
            "origine": fonds.get("origine"), "statuts": fonds.get("statuts") or STATUTS,
            "modules": modules, "versions": sortie, "notions": notions, "choix": choix, "signalements": sig,
            "export": (d / "export_trame.xlsx").is_file()}


# --- export Excel ---------------------------------------------------------------------------------------------

def exporter(cours: str) -> Path:
    from openpyxl import Workbook
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    d, fonds, cadres, versions, sig = charger(cours)
    wb = Workbook()
    gras = Font(bold=True)
    vertical = Alignment(text_rotation=90, horizontal="center", vertical="bottom")

    def remplir(cell, statut):
        if statut not in COULEURS:
            return
        fond, texte, raye = COULEURS[statut]
        cell.fill = PatternFill("lightUp", fgColor=fond, bgColor="FFFFFF") if raye else PatternFill("solid", fgColor=fond)
        cell.font = Font(color=texte if not raye else "1D2433", bold=True, size=9)
        cell.alignment = Alignment(horizontal="center", vertical="center")

    def entete(ws, titres, larges):
        ws.append(titres)
        for i, t in enumerate(titres, 1):
            c = ws.cell(1, i)
            c.font = gras
            if i > larges:
                c.alignment = vertical
        ws.freeze_panes = ws.cell(2, larges + 1)
        ws.row_dimensions[1].height = 130

    # 1. Modules × versions
    ws = wb.active
    ws.title = "Modules × versions"
    entete(ws, ["N°", "Module", "Approches / variantes"] + [v.get("titre") or v["id"] for v in versions], 3)
    for m in fonds["modules"]:
        if m["id"] == "histoire":
            continue
        ch = " ; ".join(o["nom"] for k in ("approches", "variantes") for o in m.get(k, []))
        ws.append([m.get("num"), m["titre"], ch])
        r = ws.max_row
        for j, v in enumerate(versions, 4):
            e = next((x for x in v.get("modules", []) if x["module"] == m["id"]), None)
            if not e:
                continue
            c = ws.cell(r, j, e["statut"])
            remplir(c, e["statut"])
            notes = []
            if e.get("sauf"):
                notes.append("sauf " + ", ".join(f"{k} : {s}" for k, s in e["sauf"].items()))
            for k in ("approche", "variante"):
                if k in e:
                    notes.append(f"{k} : {e[k] or 'à choisir'}")
            if notes:
                c.comment = Comment("\n".join(notes), "TrameForge")
                c.value = e["statut"] + " *"
    ws.column_dimensions["B"].width = 48
    ws.column_dimensions["C"].width = 30
    for j in range(4, 4 + len(versions)):
        ws.column_dimensions[get_column_letter(j)].width = 12

    # 2. Notions × versions
    ws = wb.create_sheet("Notions × versions")
    entete(ws, ["Réf.", "Notion", "Modules"] + [v.get("titre") or v["id"] for v in versions], 3)
    rattache = {}
    for m in fonds["modules"]:
        for r in m.get("notions", []):
            rattache.setdefault(_section(r), []).append(m["id"])
    for n in fonds["notions"]:
        ws.append([n["ref"], n.get("titre"), ", ".join(sorted(set(rattache.get(n["ref"], [])))) or "aucun module"])
        r = ws.max_row
        for j, v in enumerate(versions, 4):
            s = (v.get("notions") or {}).get(n["ref"])
            if s:
                remplir(ws.cell(r, j, s), s)
    ws.column_dimensions["B"].width = 44
    ws.column_dimensions["C"].width = 14
    for j in range(4, 4 + len(versions)):
        ws.column_dimensions[get_column_letter(j)].width = 12

    # 3. Objectifs
    ws = wb.create_sheet("Objectifs")
    entete(ws, ["Module", "Identifiant", "Objectif (l'étudiant sait…)", "Statut", "Exigible", "Approche", "Variante",
                "Origine"], 99)
    for m in fonds["modules"]:
        for o in m.get("objectifs", []):
            ws.append([f"{m.get('num')} {m['titre']}", o["id"], o.get("texte"), o.get("statut"),
                       {True: "oui", False: "non"}.get(o.get("exigible"), ""), o.get("approche"), o.get("variante"),
                       o.get("origine")])
    ws.row_dimensions[1].height = 20
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["C"].width = 70

    # 4. Approches et variantes
    ws = wb.create_sheet("Approches et variantes")
    entete(ws, ["Module", "Type", "Chemin", "Remarque", "Préférée", "Objectifs", "Sous-sections"], 99)
    for m in fonds["modules"]:
        for k in ("approches", "variantes"):
            for o in m.get(k, []):
                ws.append([m["id"], k[:-1], o["nom"], o.get("remarque"), "oui" if o.get("prefere") else "",
                           ", ".join(o.get("objectifs", [])), ", ".join(o.get("notions", [])) or "à attribuer"])
    ws.row_dimensions[1].height = 20
    ws.column_dimensions["C"].width = 40
    ws.column_dimensions["D"].width = 40

    # 4 bis. Séances et exercices (versions qui ont leurs compléments)
    lignes = [(v, se) for v in versions for se in seances(d, v)]
    if lignes:
        ws = wb.create_sheet("Séances et exercices")
        ws.append(["Version", "Séance", "Place", "Exercice", "Questions", "Rôle", "Examen", "Pourquoi",
                   "Requiert", "L'énoncé fournit", "Manque"])
        for c in ws[1]:
            c.font = gras
        for v, se in lignes:
            for place in ("socle", "reservoir"):
                for e in se[place]:
                    ws.append([v.get("titre") or v["id"], f"{se['id']} — {se.get('titre') or ''}",
                               "socle" if place == "socle" else "réservoir", e["titre"],
                               ", ".join(e["questions"]) if e["questions"] else "tout", e["role"],
                               "oui" if e["exigible"] else "hors examen", e.get("pourquoi") or "",
                               " ; ".join(e["requiert"]), " ; ".join(e["fournit"]), " ; ".join(e["manque"])])
            for e in se["autonomie"]:
                ws.append([v.get("titre") or v["id"], f"{se['id']} — {se.get('titre') or ''}",
                           f"autonomie, {e['place']}", e["titre"], ", ".join(e["questions"]) if e["questions"] else "tout",
                           "entraînement", "", e.get("pourquoi") or "", " ; ".join(e["requiert"]), "",
                           " ; ".join(e["manque"])])
        for col, w in zip("ABCDEFGHIJK", (14, 34, 10, 40, 12, 22, 12, 50, 26, 26, 20)):
            ws.column_dimensions[col].width = w
        ws.freeze_panes = "A2"

    # 4 ter. Ressources des versions dérivées
    lignes = [(v, x) for v in versions for x in v.get("ressources") or []]
    if lignes:
        ws = wb.create_sheet("Ressources")
        ws.append(["Version", "Sorte", "Titre", "Séance", "Moment", "Examen", "Objectifs", "Ce qu'elle comble",
                   "Phil", "Mériem", "Mathis", "État"])
        for c in ws[1]:
            c.font = gras
        for v, x in lignes:
            reg = x.get("regards") or {}
            ws.append([v.get("titre") or v["id"], x.get("sorte"), x.get("titre"), x.get("seance"), x.get("moment"),
                       "oui" if x.get("exigible") else "hors examen", ", ".join(x.get("porte", [])), x.get("comble"),
                       reg.get("phil"), reg.get("meriem"), reg.get("mathis"), x.get("etat")])
        for col, w in zip("ABCDEFGHIJKL", (20, 18, 46, 9, 9, 12, 26, 50, 44, 44, 44, 24)):
            ws.column_dimensions[col].width = w
        for ligne in ws.iter_rows(min_row=2):
            for c in ligne:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A2"

    # 4 quater. Ce qui change d'une version à celle dont elle vient
    lignes = [(v, x) for v in versions for x in v.get("ecarts") or []]
    if lignes:
        titres = {v["id"]: v.get("titre") or v["id"] for v in versions}
        ws = wb.create_sheet("Changements")
        ws.append(["Version", "Par rapport à", "Réf.", "Notion", "De", "Vers", "Raison"])
        for c in ws[1]:
            c.font = gras
        for v, x in lignes:
            ws.append([titres[v["id"]], titres[v["depart"]], x["ref"], x["titre"], x["de"] or "absente",
                       x["vers"] or "absente", x["raison"] or "à écrire"])
            remplir(ws.cell(ws.max_row, 5), x["de"])
            remplir(ws.cell(ws.max_row, 6), x["vers"])
        for col, w in zip("ABCDEFG", (24, 24, 10, 50, 26, 26, 60)):
            ws.column_dimensions[col].width = w
        ws.freeze_panes = "A2"

    # 5. Cadres
    ws = wb.create_sheet("Cadres")
    cles = ["id", "nom", "ecole", "seances", "cours_par_seance_h", "td_par_seance_h", "volume_total_h",
            "hanp_officielles_h", "hanp_estimees_h", "ects", "charge_h", "heures_par_credit", "avant", "apres", "remarques"]
    entete(ws, cles, 99)
    for c in cadres:
        ws.append([c.get(k) for k in cles])
    ws.row_dimensions[1].height = 20

    # 6. Signalements
    ws = wb.create_sheet("Signalements")
    ws.append(["Signalements de l'import (" + str(fonds.get("origine") or "") + ")"])
    ws.cell(1, 1).font = gras
    for s in sig:
        ws.append([s])
    ws.column_dimensions["A"].width = 140

    # légende
    ws = wb.create_sheet("Légende", 0)
    ws.append(["Statuts : une couleur par famille ; rayé = non exigible. « * » : la case a une note (exceptions, approche ou variante)."])
    ws.cell(1, 1).font = gras
    for s in STATUTS:
        ws.append([s])
        remplir(ws.cell(ws.max_row, 1), s)
    ws.column_dimensions["A"].width = 34
    ws.append([])
    ws.append([f"Exporté par TrameForge depuis {d.relative_to(chemins.RACINE)} ; l'Excel n'est pas relu par l'import."])

    sortie = d / "export_trame.xlsx"
    wb.save(sortie)
    return sortie


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    if "--exporter" in sys.argv:
        print(exporter(sys.argv[1]))
    else:
        x = lire(sys.argv[1])
        print(f"{len(x['modules'])} modules, {len(x['versions'])} versions, {len(x['notions'])} notions, "
              f"{len(x['signalements'])} signalements")
