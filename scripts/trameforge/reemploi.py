"""TrameForge — nourrir une version avec ce qui a été produit pour une autre.

Le fichier d'une version (``versions/<version>.yaml``) peut contenir une partie ``reemploi`` :

    reemploi:
      etat: brouillon
      source: version complète
      seances: [{id: S1, titre: "…", contexte: "…"}]
      ressources:
      - {seance: S1, sorte: fiche, titre: "…", objectifs: [obj-03.01], usage: tel quel, ou: "chemin/fichier.pdf"}
      - {seance: S2, sorte: exercice, titre: "…", objectifs: [obj-04.03], usage: à adapter, adaptation: "garder …"}

``adapte: true`` marque une ressource déjà adaptée à la version : un objectif traité en partie ne la contredit plus.
``traite`` (facultatif) liste des objectifs traités que la carte ne sait pas dire, faute de statut pour leur module.

``usage`` est un jugement d'enseignant (tel quel, à adapter, à écrire, hors programme). Le programme, lui, se lit dans
les statuts : ce module dit où en est chaque objectif dans la version et signale les désaccords entre les deux.
"""
from __future__ import annotations

import re

from statuts import est_exigible, section_de, statut_part, statut_vu

USAGES = ("tel quel", "à adapter", "à écrire", "hors programme")
NON_EXIGIBLE = "autonomie libre, non exigible"
FAIBLES = (NON_EXIGIBLE, "évoqué", "survolé")
SECTION = re.compile(r"\b([IVX]+)\.(\d+)|(Annexe [IVX]+)|\b(H\.\d+)")


def sections(o: dict, module: dict) -> list:
    """Sections d'un objectif, lues dans sa source ; à défaut (source hors du livre), les notions de son module."""
    src = o.get("source") or ""
    lues = [] if src.startswith("hors ") else [a and f"{a}.{b}" or c or d for a, b, c, d in SECTION.findall(src)]
    if not lues:
        lues = [section_de(n if isinstance(n, str) else n.get("id", "")) for n in module.get("notions") or []]
    return list(dict.fromkeys(x for x in lues if x))


def situation(o: dict, module: dict, v: dict) -> str:
    """Où en est un objectif dans la version : programme, hors examen, en partie, hors programme."""
    e = next((x for x in v.get("modules", []) if x["module"] == module["id"]), None)
    if e and o["id"] in (e.get("non_retenus") or []):
        return "hors programme"
    sauf = (e or {}).get("sauf") or {}
    if o["id"] in sauf:
        st = [sauf[o["id"]]]
    elif module["id"] in (v.get("fixes") or {}):         # statut décidé pour le module entier
        refs = module.get("notions") or []
        st = [statut_part(s, refs, {r: statut_vu(e, r) for r in refs} | {s: statut_vu(e, s)}) or "impasse" for s in sections(o, module)] or [e["statut"]]
    else:
        notions = v.get("notions") or {}
        st = [sauf.get(s) or statut_part(s, module.get("notions") or [], notions) or (e or {}).get("statut") or "impasse" for s in sections(o, module)] or \
             [(e or {}).get("statut") or "impasse"]
    vus = [s for s in st if s != "impasse"]
    if not vus:
        return "hors programme"
    if len(vus) < len(st):
        return "en partie"
    return "hors examen" if any(s in FAIBLES or not est_exigible(s) for s in vus) else "programme"


def nourrir(v: dict, fonds: dict) -> dict | None:
    """La partie ``reemploi`` d'une version, avec la situation de chaque objectif, les désaccords et les manques."""
    r = (v.get("complements") or {}).get("reemploi")
    if not r:
        return None
    etat, textes, exigible = {}, {}, {}
    for m in fonds["modules"]:
        for o in m.get("objectifs") or []:
            etat[o["id"]] = "programme" if o["id"] in (r.get("traite") or []) else situation(o, m, v)
            textes[o["id"]], exigible[o["id"]] = o.get("texte"), bool(o.get("exigible"))
    lignes = []
    for x in r.get("ressources") or []:
        objs = x.get("objectifs") or []
        alertes = [f"objectif {o} inconnu dans le fonds" for o in objs if o not in etat]
        if x.get("usage") not in USAGES:
            alertes.append(f"usage « {x.get('usage')} » inconnu")
        vus = [etat[o] for o in objs if o in etat]
        if x.get("usage") == "tel quel":
            alertes += [f"dit « tel quel », mais {o[4:]} est {etat[o]}" for o in objs
                        if etat.get(o) == "hors programme" or (etat.get(o) == "en partie" and not x.get("adapte"))]
        if x.get("usage") == "à adapter" and not x.get("adaptation"):
            alertes.append("adaptation non décrite")
        if x.get("usage") == "hors programme" and vus and all(s in ("programme", "hors examen") for s in vus):
            alertes.append("dit « hors programme », mais ses objectifs sont traités par la version")
        lignes.append({**x, "alertes": alertes,
                       "hors_examen": bool(vus) and all(s != "programme" and s != "en partie" for s in vus)})
    utiles = {}
    for x in lignes:
        if x.get("usage") in ("tel quel", "à adapter"):
            for o in x.get("objectifs") or []:
                utiles.setdefault(o, []).append(x.get("sorte"))
    couverture = [{"id": o, "texte": textes[o], "situation": etat[o], "sortes": sorted(set(utiles.get(o, [])))}
                  for o in etat if exigible[o] and etat[o] in ("programme", "en partie")]
    return {"etat": r.get("etat"), "source": r.get("source"), "note": r.get("note"), "seances": r.get("seances") or [],
            "ressources": lignes, "couverture": couverture}
