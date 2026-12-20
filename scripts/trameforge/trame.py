"""TrameForge — lecture de la trame d'un cours (pour la page en lecture de l'Atelier) et export en Excel.

La trame est écrite par ``import_carte.py`` dans ``data/cours/<cours>/trame/`` : ``fonds.yaml``, ``cadres.yaml``,
``versions/<id>.yaml`` et ``import_signalements.yaml``. Ce module ne l'écrit jamais.

- ``lire(cours)`` rend ce qu'il faut à la page ``trame.html`` : modules (prérequis, rappels, approches et variantes),
  versions (cadre, statut de chaque module avec ses exceptions, trame détaillée), notions et leurs modules,
  approches et variantes à compléter, signalements de l'import.
- ``exporter(cours)`` écrit ``trame/export_trame.xlsx`` pour relire hors de l'Atelier ou partager avec d'autres
  enseignants : modules × versions, notions × versions (comme la carte du fonds), objectifs, approches et variantes,
  cadres, signalements. Les couleurs sont celles de la page.

Commande : ``python scripts/trameforge/trame.py <cours> [--exporter]``

Licence : GPL v3.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "commun"))
import chemins  # noqa: E402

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
    return d, fonds, cadres, versions, sig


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
