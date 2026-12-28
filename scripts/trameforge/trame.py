"""TrameForge — lecture de la trame d'un cours (pour la page en lecture de l'Atelier) et export en Excel.

La trame est écrite par ``import_carte.py`` dans ``data/cours/<cours>/trame/`` : ``fonds.yaml``, ``cadres.yaml``,
``versions/<id>.yaml`` et ``import_signalements.yaml``. Ce module ne l'écrit jamais. S'y ajoutent deux sortes de
fichiers écrits à la main, que l'import ne touche pas : ``exercices.yaml`` (les exercices du fonds : ce qu'ils
requièrent, ce que leur énoncé fournit) et ``complements/<version>.yaml`` (exceptions au grain de l'objectif, rôle
des exercices, séances avec leur socle et leur réservoir). Une **version dérivée** (``derive_de`` dans
``versions/<id>.yaml``, écrite à la main) reprend statuts, séances et limites de sa version de départ et n'écrit que
ce qu'elle change (``changements`` : statut d'une notion, avec sa raison) ou ajoute (ressources, exercices en
autonomie, quiz). Une version importée peut aussi dire de quelle version elle vient (``vient_de`` dans ses compléments) :
les changements sont alors calculés, et les ``raisons`` écrites à la main. Les modules et objectifs ajoutés depuis la page
sont dans ``ajouts.yaml`` (voir ``ajouts.py``) et se joignent au fonds à la lecture.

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
import re
import sys
import unicodedata
from pathlib import Path

import yaml

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "commun"))
import chemins  # noqa: E402

sys.path.insert(0, str(ICI))
import ajouts as AJ  # noqa: E402
from choix import EXIGIBLES as TRAVAILLES, RANG, candidats, conseils, examiner, manquants, precede  # noqa: E402
from reemploi import nourrir  # noqa: E402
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


LECTEUR = getattr(yaml, "CSafeLoader", yaml.SafeLoader)     # la version en C, bien plus rapide quand elle est là
_LUS = {}


def _yaml(f: Path):
    """Un fichier déjà lu et qui n'a pas changé n'est pas relu ; chacun reçoit sa copie."""
    if not f.is_file():
        return None
    e = f.stat()
    marque = (e.st_mtime_ns, e.st_size)
    if _LUS.get(f, (None,))[0] != marque:
        _LUS[f] = (marque, yaml.load(f.read_text(encoding="utf-8"), Loader=LECTEUR))
    return copy.deepcopy(_LUS[f][1])


def charger(cours: str, essai: dict | None = None):
    """``essai`` : version dérivée qui n'est pas encore écrite, traitée comme les autres."""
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
        # ce que l'enseignant corrige du cadre lu dans la carte (cours d'avant, remarque…)
        for cadre in cadres:
            if cadre["id"] == v.get("cadre"):
                cadre.update(c.get("cadre") or {})
    if essai:
        versions.append(essai)
    s = retirer_liens(fonds, (_yaml(d / "corrections.yaml") or {}).get("liens_retires"))
    joints, s2 = AJ.joindre(fonds, AJ.charger(d))
    s += s2
    _redire_statuts(versions, fonds)
    sig = sig + s + deriver(versions, fonds, joints) + AJ.poser_introduction(versions, fonds)
    return d, fonds, cadres, versions, sig


def _redire_statuts(versions: list, fonds: dict):
    """Un module dont les notions ont changé (page « Compléter le fonds ») prend, dans chaque version de la carte, le
    statut que donnent ses notions d'aujourd'hui."""
    ordre = {m["id"]: i for i, m in enumerate(fonds["modules"])}
    ajoutees = {n["ref"] for n in fonds["notions"] if n.get("ajoutee")}
    for m in fonds["modules"]:
        if m["id"] not in fonds["liens_changes"] or m["id"] == "histoire":
            continue
        for v in versions:
            if v.get("derive_de"):
                continue
            # une notion ajoutée n'a pas de statut dans la carte : elle suit le module
            refs = [r for r in m["notions"] if _section(r) not in ajoutees or (v.get("notions") or {}).get(_section(r))]
            e = next((e for e in v.get("modules", []) if e["module"] == m["id"]), None)
            principal, sauf = statut_module(refs, v.get("notions") or {})
            if principal is None:
                v["modules"] = [x for x in v.get("modules", []) if x is not e]
                continue
            if e is None:
                e = {"module": m["id"], **{c: None for c in ("approche", "variante") if m.get(c + "s")}}
                v["modules"] = sorted(v.get("modules", []) + [e], key=lambda x: ordre.get(x["module"], 99))
            e["statut"] = principal
            e.pop("sauf", None)
            sauf = {**(sauf or {}), **(((v.get("complements") or {}).get("sauf") or {}).get(m["id"]) or {})}
            if sauf:
                e["sauf"] = sauf


def retirer_liens(fonds: dict, liens: list | None) -> list:
    """Liens notion → support que l'enseignant a jugés faux (``corrections.yaml``) : retirés du fonds lu, pas du fichier
    ni de la carte, pour qu'un nouvel import ne les ramène pas. Rend les signalements."""
    par_ref, sig = {n["ref"]: n for n in fonds["notions"]}, []
    for x in liens or []:
        for ref in _liste(x["notion"]):
            if x["support"] not in (par_ref.get(ref, {}).get("supports") or {}):
                sig.append(f"corrections.yaml : pas de lien entre « {ref} » et « {x['support']} », rien à retirer")
                continue
            par_ref[ref]["supports"] = {k: t for k, t in par_ref[ref]["supports"].items() if k != x["support"]}
    return sig


def _liste(x) -> list:
    return x if isinstance(x, list) else [x]


def deriver(versions: list, fonds: dict, joints: list | None = None) -> list:
    """Complète chaque version dérivée à partir de sa version de départ, sans rien écrire : reprend ses statuts et ses
    séances, applique les changements de statut des notions, puis redéduit le statut des modules. Pose aussi dans
    ``ecarts`` ce qui change d'une version à l'autre, notion par notion. Rend les signalements."""
    par_id = {v["id"]: v for v in versions}
    faites, sig = set(), []
    refs = {n["ref"] for n in fonds["notions"]}
    notions_de = {m["id"]: m.get("notions") or [] for m in fonds["modules"] if m["id"] != "histoire"}
    choix = {m["id"]: [c for c in ("approche", "variante") if m.get(c + "s")] for m in fonds["modules"]}
    ordre = {m["id"]: i for i, m in enumerate(fonds["modules"])}

    def fixer(v):
        """Statuts décidés pour un module entier : ils passent avant ce que ses notions feraient déduire."""
        for mid, (statut, sauf) in (v.get("fixes") or {}).items():
            e = next((e for e in v["modules"] if e["module"] == mid), None)
            if statut is None:                           # module retiré de la version
                v["modules"] = [x for x in v["modules"] if x is not e]
                continue
            if e is None:
                e = {**{c: None for c in choix[mid]}, "module": mid}
                v["modules"] = sorted(v["modules"] + [e], key=lambda x: ordre.get(x["module"], 99))
            e["statut"] = statut
            e.pop("sauf", None)
            if sauf:
                e["sauf"] = dict(sauf)

    def appliquer(v, changements):
        st, touches = dict(v.get("notions") or {}), set()
        exceptions = {} if v.get("derive_de") else (v.get("complements") or {}).get("sauf") or {}
        # un choix fait dans la page sur un module que la version de départ avait décidé en entier remplace cette décision
        refaits = {ch.get("module") for ch in changements or []}
        v["fixes"] = {m: x for m, x in (v.get("fixes") or {}).items() if m not in refaits}
        # choix faits module par module : en ajouter un ne fait pas entrer ceux qui partagent seulement une notion avec lui
        par_module = bool(changements) and all(ch.get("module") for ch in changements)
        v["non_ajoutes"] = []
        for ch in changements or []:
            if ch.get("type", "statut") != "statut":
                sig.append(f"Version {v['id']} : changement de type « {ch['type']} » non pris en compte")
                continue
            vers = ch.get("vers")
            if vers is not None and vers not in STATUTS:
                sig.append(f"Version {v['id']} : statut inconnu « {vers} », changement non pris en compte")
                continue
            for ref in _liste(ch["cible"]):
                if ref == AJ.INTRO:                      # l'introduction générale : voir ajouts.poser_introduction
                    continue
                if notions_de.get(ref) == []:            # module sans section de la source : il porte lui-même son statut
                    e = next((e for e in v["modules"] if e["module"] == ref), None)
                    if "de" in ch and (e or {}).get("statut") != ch["de"]:
                        sig.append(f"Version {v['id']}, {ref} : le changement part de « {ch['de']} », mais la version de "
                                   f"départ dit « {(e or {}).get('statut') or 'absent'} »")
                    if vers is None:
                        v["modules"] = [x for x in v["modules"] if x is not e]
                    elif e:
                        e["statut"] = vers
                    else:
                        v["modules"].append({**{c: None for c in choix[ref]}, "module": ref, "statut": vers})
                    continue
                if ref in notions_de:                    # module entier, sans toucher aux notions qu'il partage
                    if "de" in ch and next((e["statut"] for e in v["modules"] if e["module"] == ref), None) != ch["de"]:
                        sig.append(f"Version {v['id']}, {ref} : le changement part de « {ch['de']} », mais la version de départ dit autre chose")
                    v["fixes"] = {**(v.get("fixes") or {}), ref: (vers, ch.get("sauf") or exceptions.get(ref) or {})}
                    continue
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
            return fixer(v)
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
            if exceptions.get(mid):          # exceptions écrites à la main : le nouveau calcul ne doit pas les perdre
                sauf = {**(sauf or {}), **exceptions[mid]}
            e = {**{c: None for c in choix[mid]}, **anciens.get(mid, {}), "module": mid, "statut": principal}
            e.pop("sauf", None)
            if sauf:
                e["sauf"] = dict(sauf)
            if par_module and mid not in refaits:
                avant = anciens.get(mid)
                if RANG.get(principal, 0) > RANG.get(avant and avant["statut"], 0):
                    v["non_ajoutes"].append(mid)
                    if avant:
                        modules.append(avant)
                    continue
            modules.append(e)
        v["modules"] = modules
        fixer(v)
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
        # dans un autre cadre, les séances et les limites de la version de départ ne valent plus
        meme = v.get("cadre", base.get("cadre")) == base.get("cadre")
        v.setdefault("cadre", base.get("cadre"))
        for cle in ("modules", "notions", "fixes") + (("trame_detaillee", "complements") if meme else ()):
            if cle not in v and cle in base:
                v[cle] = copy.deepcopy(base[cle])
        (v.get("complements") or {}).pop("vient_de", None)
        AJ.poser(v, joints or [], par_id, ("module",))
        appliquer(v, v.get("changements"))
        AJ.poser(v, joints or [], par_id, ("objectif",))
        faites.add(v["id"])

    for v in versions:
        if not v.get("derive_de"):
            AJ.poser(v, joints or [], par_id)
            appliquer(v, (v.get("complements") or {}).get("changements"))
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
        comparer(v, par_id[depart], fonds, raisons)
    return sig


def raisons_ici(v: dict) -> dict:
    """Raisons des changements écrits dans les compléments d'une version importée."""
    return {r: ch.get("raison") for ch in (v.get("complements") or {}).get("changements") or [] for r in _liste(ch["cible"])}


def comparer(v: dict, base: dict, fonds: dict, raisons: dict | None = None):
    """Pose dans ``v`` ce qui la sépare de ``base``, notion par notion."""
    a, b = base.get("notions") or {}, v.get("notions") or {}
    v["depart"] = base["id"]
    v["ecarts"] = [{"ref": n["ref"], "titre": n.get("titre"), "de": a.get(n["ref"]), "vers": b.get(n["ref"]),
                    "raison": (raisons or {}).get(n["ref"])}
                   for n in fonds["notions"] if a.get(n["ref"]) != b.get(n["ref"])]
    # modules sans section de la source et objectifs ajoutés : ils se comparent un par un
    def statut(w, m, o=None):
        e = next((e for e in w.get("modules", []) if e["module"] == m), None)
        if not e or (o and o in (e.get("non_retenus") or [])):
            return None
        return (e.get("sauf") or {}).get(o, e["statut"]) if o else e["statut"]
    # modules qui portent eux-mêmes leur statut : sans section de la source, ou décidés en entier
    connus = {m["id"] for m in fonds["modules"] if not m.get("notions")} | set(v.get("fixes") or {}) | set(base.get("fixes") or {})
    for m in fonds["modules"]:
        if m["id"] in connus and statut(base, m["id"]) != statut(v, m["id"]):
            v["ecarts"].append({"ref": m["id"], "titre": m["titre"], "de": statut(base, m["id"]), "vers": statut(v, m["id"]),
                                "raison": (raisons or {}).get(m["id"]) or (raisons_ici(v).get(m["id"])), "ajout": bool(m.get("origine"))})
        for o in m.get("objectifs") or []:
            if o.get("origine") in (None, "fonds") or m["id"] in connus:
                continue
            x, y = (o["id"] not in ((next((e for e in w.get("modules", []) if e["module"] == m["id"]), None) or
                                     {"non_retenus": [o["id"]]}).get("non_retenus") or []) for w in (base, v))
            if x != y:
                v["ecarts"].append({"ref": o["id"], "titre": o["texte"], "de": statut(base, m["id"], o["id"]),
                                    "vers": statut(v, m["id"], o["id"]), "raison": None, "ajout": True})


PRESENT = lambda st: bool(st) and st != "impasse"  # noqa: E731


def _module_de(ref: str) -> str:
    return "m" + ref.split("-")[1].split(".")[0] if ref.startswith("obj-") else ref


def _vu(v: dict):
    """Ce que la version traite : un module requis demande plus qu'« évoqué » ; un objectif, au moins « évoqué »."""
    statut = {e["module"]: e for e in v.get("modules", [])}

    def vu(ref):
        e = statut.get(_module_de(ref))
        if not e or ref in (e.get("non_retenus") or []):
            return False
        if ref.startswith("obj-") and ref in (e.get("sauf") or {}):
            return PRESENT(e["sauf"][ref])
        if not ref.startswith("obj-"):
            return PRESENT(e["statut"]) and e["statut"] != "évoqué"
        return PRESENT(e["statut"])
    return vu


def avec_introduction(versions: list, fonds: dict) -> tuple[list, dict]:
    """Les mêmes versions et le même fonds, où l'introduction générale (module 0) compte comme un module : pour examiner
    un choix. Ailleurs elle reste à part, sinon elle décalerait la numérotation des étudiants."""
    m = fonds.get("introduction")
    if not m:
        return versions, fonds
    def avec(v):
        e = v.get("introduction")
        return {**v, "modules": [{"module": m["id"], **e}, *v.get("modules", [])]} if e else v
    return [avec(v) for v in versions], {**fonds, "modules": [m, *fonds["modules"]]}


def examen(d: Path, v: dict, versions: list, fonds: dict, par_cadre: dict) -> list:
    """Ce qu'entraîne chaque choix qui sépare une version de sa version de départ (voir ``choix.py``)."""
    versions, fonds = avec_introduction(versions, fonds)
    v = next((w for w in versions if w["id"] == v["id"]), v)
    base = next((w for w in versions if w["id"] == v.get("depart")), None)
    if not base:
        return []
    return examiner(v, base, versions, fonds, par_cadre, (_yaml(d / "exercices.yaml") or {}).get("exercices", []), _vu)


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
            and (statut[m["id"]].get("sauf") or {}).get(o["id"]) != "impasse"
            and o["id"] not in (statut[m["id"]].get("non_retenus") or [])]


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


def _lue(d: Path, fonds: dict, par_cadre: dict, versions: list, v: dict) -> dict:
    """Une version, telle que la page la lit."""
    c = par_cadre.get(v.get("cadre"), {})
    td = {e["module"]: e for e in (v.get("trame_detaillee") or {}).get("modules", [])}
    mods = {}
    for e in v.get("modules", []):
        t = td.get(e["module"], {})
        mods[e["module"]] = {"statut": e["statut"], "sauf": e.get("sauf"), "non_retenus": e.get("non_retenus") or [],
                             "approche": e.get("approche"), "variante": e.get("variante"),
                             "seance": t.get("seance"), "signal": t.get("signalement"), "reponse": t.get("reponse")}
    return {"id": v["id"], "titre": v.get("titre") or v["id"], "derive_de": v.get("derive_de"), "cadre_id": v.get("cadre"),
                   "changements": v.get("changements") or [], "entraines": v.get("entraines") or [], "ecrit_par": v.get("ecrit_par"),
                   "precedentes": [w["id"] for w in versions if w is not v and not w.get("derive_de") and precede(w, v, par_cadre)],
                   "seances": seances(d, v), "hors_seance": hors_seance(d, v),
                   "limites": (v.get("complements") or {}).get("limites") or [],
                   "a_rappeler": (v.get("complements") or {}).get("a_rappeler") or [],
                   "decisions": [{"cible": _liste(ch["cible"]), "vers": ch.get("vers"), "sauf": ch.get("sauf") or next((x for r in _liste(ch["cible"]) for x in [((v.get("complements") or {}).get("sauf") or {}).get(r)] if x), None),
                                  "raison": ch.get("raison")}
                                 for ch in (v.get("complements") or {}).get("changements") or []] if not v.get("derive_de") else [],
                   "depart": v.get("depart"), "ecarts": v.get("ecarts") or [],
                   "choix": examen(d, v, versions, fonds, par_cadre),
                   "etat": v.get("etat"), "ressources": v.get("ressources") or [], "quiz": v.get("quiz") or [],
                   "sans_exercice": sans_exercice(d, fonds, v), "reemploi": nourrir(v, fonds),
                   "introduction": v.get("introduction"), "cadre": {k: c.get(k) for k in ("ecole", "seances", "ects", "charge_h", "avant", "apres", "cours_par_seance_h",
                                             "td_par_seance_h", "volume_seances_h")},
                   "modules": mods}


def parties(d: Path, fonds: dict) -> list:
    """Les grandes parties du cours : ``trame/parties.yaml`` s'il existe, sinon la colonne « Partie du cours » du classeur."""
    ecrites = (_yaml(d / "parties.yaml") or {}).get("parties")
    if ecrites:
        return [{"titre": p["titre"], "modules": p.get("modules") or []} for p in ecrites]
    sortie = {}
    for m in fonds["modules"]:
        if m.get("partie"):
            sortie.setdefault(m["partie"], []).append(m["id"])
    return [{"titre": t, "modules": l} for t, l in sortie.items()]


def _objectifs(d: Path, fonds: dict) -> list:
    """Tous les objectifs, avec les colonnes de la carte ; ceux de l'introduction et ceux qui attendent un module aussi."""
    cles = ("id", "texte", "statut", "exigible", "approche", "variante", "source", "remarques", "origine", "ajoute_le", "prevu")
    l = [{**{k: o.get(k) for k in cles}, "module": m["id"]} 
         for m in ([fonds["introduction"]] if fonds["introduction"] else []) + fonds["modules"] for o in m.get("objectifs") or []]
    return l + [{**{k: o.get(k) for k in cles}, "module": None} for o in fonds["objectifs_libres"]]


def lire(cours: str) -> dict:
    d, fonds, cadres, versions, sig = charger(cours)
    par_cadre = {c["id"]: c for c in cadres}
    modules = []
    rattache = {}
    intro = fonds["introduction"]
    for m in fonds["modules"] + ([intro] if intro else []):
        for r in m.get("notions", []):
            rattache.setdefault(_section(r), set()).add(m["id"])
        modules.append({"id": m["id"], "num": m.get("num"), "titre": m["titre"],
                        "prer": str(m.get("prerequis") or ""), "rappel": str(m.get("un_rappel_suffit_pour") or ""),
                        "nobj": len(m.get("objectifs", [])), "remarques": m.get("remarques"),
                        "ajoute": m.get("ajoute_le") or None, "notions": m.get("notions") or [],
                        "approches": m.get("approches") or [], "variantes": m.get("variantes") or [],
                        "sections": list(dict.fromkeys(_section(r) for r in m.get("notions") or [])),
                        "appr": [o["nom"] for o in m.get("approches", [])],
                        "vari": [o["nom"] for o in m.get("variantes", [])]})
    introduction = {**modules.pop(), "etat": intro.get("etat")} if intro else None
    sortie = [_lue(d, fonds, par_cadre, versions, v) for v in versions]
    notions = [{"ref": n["ref"], "titre": n.get("titre"), "mods": sorted(rattache.get(n["ref"], [])),
                "ns": len(n.get("sous_sections", [])),
                **{k: n.get(k) for k in ("supports", "remarques", "prevu", "hors_module", "ajoutee")},
                "vers": {v["id"]: v["notions"][n["ref"]] for v in versions if (v.get("notions") or {}).get(n["ref"])},
                "ss": [{"ref": x["ref"], "titre": x.get("titre")} for x in n.get("sous_sections", [])]} for n in fonds["notions"]]
    choix = [{"module": m["id"], "type": k[:-1], "nom": o["nom"], "nobj": len(o.get("objectifs", [])),
              "nnot": len(o.get("notions", []))} for m in fonds["modules"] for k in ("approches", "variantes")
             for o in m.get(k, [])]
    return {"ok": True, "cours": cours, "dossier": str(d.relative_to(chemins.RACINE)).replace("\\", "/"),
            "origine": fonds.get("origine"), "statuts": fonds.get("statuts") or STATUTS,
            "parties": parties(d, fonds), "introduction": introduction, "prevus": fonds["prevus"], "modules": modules, "versions": sortie, "notions": notions, "choix": choix,
            "objectifs": _objectifs(d, fonds), "signalements": sig,
            "cadres": [{"id": c["id"], "nom": c.get("nom")} for c in cadres],
            "ajouts": [{"genre": g, **{k: x.get(k) for k in ("id", "module", "titre", "texte", "exigible", "origine", "ajoute_le") if k != "ajoute_le" or x.get(k)},
                        "retenu_par": x.get("retenu_par") or {}}
                       for g, x in AJ.joindre(copy.deepcopy(fonds), AJ.charger(d))[0]
                       + ([("module", intro)] + [("objectif", o) for o in intro["objectifs"]] if intro else [])],
            "export": (d / "export_trame.xlsx").is_file()}


# --- compléter le fonds -------------------------------------------------------------------------------------------

def completer_fonds(cours: str, action: str, p: dict) -> dict:
    """Crée ou modifie un ``objectif``, un ``module``, une ``notion`` ou un module à faire (``prevu``) ; écrit les
    ``chemins`` (approches, variantes) d'un module, ou les modules d'un chemin (``transverse``) ; fait ``retenir`` un
    ajout par une version, le ``retirer``, ou ``placer`` l'introduction générale."""
    d, fonds, _, versions, _ = charger(cours)
    par_id = {v["id"]: v for v in versions}
    if action == "objectif":
        return AJ.objectif(d, fonds, par_id, p)
    if action == "module":
        return AJ.module(d, fonds, par_id, p)
    if action == "notion":
        return AJ.notion(d, fonds, p)
    if action == "prevu":
        return AJ.prevu(d, p)
    if action == "placer":
        return AJ.placer(d, par_id, str(p.get("version") or ""), p.get("module") or None)
    if action == "transverse":
        return AJ.chemin_transverse(d, fonds, par_id, str(p.get("genre") or ""), p.get("ancien") or None,
                                    str(p.get("nom") or ""), p.get("liste") or [])
    if action == "chemins":
        return AJ.chemins_du_module(d, fonds, par_id, str(p.get("module") or ""), str(p.get("genre") or ""), p.get("liste") or [])
    if action == "retenir":
        AJ.retenir(d, par_id, str(p.get("id") or ""), str(p.get("version") or ""), p.get("statut"))
    elif action == "retirer":
        AJ.retirer(d, str(p.get("id") or ""))
    else:
        raise ValueError(f"action inconnue : « {action} »")
    return {"id": p.get("id")}


# --- préparer un choix --------------------------------------------------------------------------------------------

def confronter(cours: str, version: str, depart: str) -> dict:
    """Ce qui sépare deux versions quelconques du même fonds, et ce que chaque différence entraîne."""
    d, fonds, cadres, versions, _ = charger(cours)
    par_id = {v["id"]: v for v in versions}
    if version not in par_id or depart not in par_id:
        raise ValueError(f"version inconnue : « {depart if version in par_id else version} »")
    comparer(par_id[version], par_id[depart], fonds)
    return {"ok": True, "version": _lue(d, fonds, {c["id"]: c for c in cadres}, versions, par_id[version])}


def _verifier(changements) -> list:
    """Garde les seuls champs connus d'un changement proposé par la page, et refuse ce qui n'a pas de sens."""
    propres = []
    for ch in changements or []:
        cible = [str(r) for r in _liste(ch.get("cible") or [])]
        vers = ch.get("vers") or None
        if not cible or (vers is not None and vers not in STATUTS):
            raise ValueError(f"changement illisible : {ch}")
        x = {"type": "statut", "cible": cible, "vers": vers}
        if ch.get("module"):
            x["module"] = str(ch["module"])
        x.update(_reponses(ch))
        propres.append(x)
    return propres


def _reponses(ch: dict) -> dict:
    x = {}
    if ch.get("evalue") is not None:
        x["evalue"] = bool(ch["evalue"])
    if ch.get("temps_rendu_h") not in (None, ""):
        x["temps_rendu_h"] = float(ch["temps_rendu_h"])
    if str(ch.get("raison") or "").strip():
        x["raison"] = str(ch["raison"]).strip()
    return x


def _verifier_entraines(entraines, demandes: set) -> list:
    """Réponses données pour des modules qu'un choix change sans qu'on l'ait demandé (notion partagée)."""
    l = [{"module": str(e.get("module")), **_reponses(e)} for e in entraines or [] if e.get("module")]
    return [e for e in l if len(e) > 1 and e["module"] not in demandes]


def essayer(cours: str, depart: str, cadre: str | None = None, changements: list | None = None,
            entraines: list | None = None) -> dict:
    """Une version qui n'est pas écrite : ce que donneraient ces changements, les conseils pour chaque choix, et ce que
    coûterait chaque autre réduction. ``entraines`` : réponses (temps, évaluation, raison) pour les modules que ces
    changements touchent aussi, parce qu'ils partagent une notion. N'écrit rien."""
    chg = _verifier(changements)
    essai = {"id": "_essai", "titre": "Essai", "derive_de": depart, "changements": chg}
    if cadre:
        essai["cadre"] = cadre
    d, fonds, cadres, versions, sig = charger(cours, essai)
    par_cadre = {c["id"]: c for c in cadres}
    if cadre and cadre not in par_cadre:
        raise ValueError(f"cadre inconnu : « {cadre} »")
    lue = _lue(d, fonds, par_cadre, versions, essai)
    # un choix de module peut tenir en plusieurs changements (un statut différent par notion) : ses réponses se réunissent
    reponses = {}
    for ch in chg:
        if ch.get("module"):
            reponses.setdefault(ch["module"], {}).update({k: ch[k] for k in ("evalue", "temps_rendu_h", "raison") if k in ch})
    # un module changé par une notion partagée prend ou rend du temps lui aussi
    a_part = {e["module"]: e for e in _verifier_entraines(entraines, set(reponses))}
    notions_de = {m["id"]: {_section(r) for r in m.get("notions") or []} for m in fonds["modules"]}
    causes = lambda mid: sorted({ch["module"] for ch in chg if ch.get("module") and ch["module"] != mid
                                 and any(_section(r) in notions_de.get(mid, ()) for r in ch["cible"])})
    suivis = {}
    for x in lue["choix"]:
        mid = x["module"]
        x["demande"] = mid in reponses
        if not x["demande"]:
            x["cause"] = causes(mid)
            if x["sens"] != "traité autrement":
                suivis[mid] = a_part.get(mid, {})
        r = reponses[mid] if mid in reponses else suivis.get(mid)   # {} : choix sans réponse encore
        # l'impasse d'un module entraîné est déjà justifiée par le choix qui l'entraîne
        x["conseils"] = [] if r is None else conseils(x, r if x["demande"] else {"raison": "entraîné", **r})
    comptes = [*reponses.values(), *suivis.values()]
    base = next(v for v in versions if v["id"] == depart)
    tout, fonds0 = avec_introduction(versions, fonds)
    essai0 = next(v for v in tout if v["id"] == essai["id"])
    return {"ok": True, "version": lue, "temps_rendu_h": sum(r.get("temps_rendu_h", 0) for r in comptes),
            "sans_temps": sum(1 for r in comptes if "temps_rendu_h" not in r),
            "non_ajoutes": [{"module": m, "cause": causes(m)} for m in essai.get("non_ajoutes") or []],
            "manquants": manquants(essai0, tout, fonds0, par_cadre),
            "cadres": [par_cadre.get(k) for k in (base.get("cadre"), essai.get("cadre"))],
            "candidats": candidats(essai0, tout, fonds0, par_cadre,
                                   (_yaml(d / "exercices.yaml") or {}).get("exercices", []), _vu),
            "signalements": [s for s in sig if s.startswith("Version _essai")]}


def enregistrer(cours: str, titre: str, depart: str, cadre: str | None, changements: list, remplacer: bool = False,
                entraines: list | None = None) -> Path:
    """Écrit l'essai comme version dérivée. Ne remplace qu'une version écrite par la page, et seulement sur demande."""
    titre = (titre or "").strip()
    simple = unicodedata.normalize("NFKD", titre).encode("ascii", "ignore").decode().lower()
    vid = re.sub(r"[^a-z0-9]+", "_", simple).strip("_")
    if not vid:
        raise ValueError("donnez un nom à cette version")
    chg = _verifier(changements)
    vus = {x["module"] for x in essayer(cours, depart, cadre, chg)["version"]["choix"] if not x["demande"]}   # refuse une version de départ ou un cadre inconnus avant d'écrire
    aussi = [e for e in _verifier_entraines(entraines, {ch.get("module") for ch in chg}) if e["module"] in vus]
    f = dossier(cours) / "versions" / f"{vid}.yaml"
    if f.exists():
        if (_yaml(f) or {}).get("ecrit_par") != "Trame du cours":
            raise ValueError(f"« {titre} » existe déjà et n'a pas été écrite par cette page : choisissez un autre nom")
        if not remplacer:
            raise FileExistsError(f"« {titre} » existe déjà")
        if depart == vid:
            raise ValueError("une version ne peut pas partir d'elle-même")
    v = {"format": "forge-version/1", "id": vid, **({"cadre": cadre} if cadre else {}), "titre": titre,
         "derive_de": depart, "ecrit_par": "Trame du cours", "etat": "essai", "changements": chg,
         **({"entraines": aussi} if aussi else {})}
    provisoire = f.with_suffix(".tmp")
    provisoire.write_text("# Version dérivée, écrite par la page « Trame du cours » (onglet Préparer un choix).\n"
                          + yaml.safe_dump(v, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
    provisoire.replace(f)
    return f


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
    intro = fonds["introduction"]
    for m in ([intro] if intro else []) + fonds["modules"]:
        if m["id"] == "histoire":
            continue
        ch = " ; ".join(o["nom"] for k in ("approches", "variantes") for o in m.get(k, []))
        ws.append([m.get("num"), m["titre"], ch])
        r = ws.max_row
        for j, v in enumerate(versions, 4):
            e = v.get("introduction") if m is intro else next((x for x in v.get("modules", []) if x["module"] == m["id"]), None)
            if not e:
                continue
            c = ws.cell(r, j, e["statut"])
            remplir(c, e["statut"])
            notes = [f"au début du module {int(e['dans'][1:])}"] if e.get("dans") else []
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
    entete(ws, ["Réf.", "Notion", "Modules", "Sources"] + [v.get("titre") or v["id"] for v in versions], 4)
    rattache = {}
    for m in ([intro] if intro else []) + fonds["modules"]:
        for r in m.get("notions", []):
            rattache.setdefault(_section(r), []).append(m["id"])
    for n in fonds["notions"]:
        ws.append([n["ref"], n.get("titre"), ", ".join(sorted(set(rattache.get(n["ref"], []))))
                   or (f"à faire : {n['prevu']}" if n.get("prevu") else "hors module, par choix" if n.get("hors_module") else "module manquant"),
                   " ; ".join(f"{k} : {x}" if x else k for k, x in (n.get("supports") or {}).items())])
        r = ws.max_row
        for j, v in enumerate(versions, 5):
            s = (v.get("notions") or {}).get(n["ref"])
            if s:
                remplir(ws.cell(r, j, s), s)
    ws.column_dimensions["B"].width = 44
    ws.column_dimensions["C"].width = 22
    ws.column_dimensions["D"].width = 40
    for j in range(5, 5 + len(versions)):
        ws.column_dimensions[get_column_letter(j)].width = 12

    # 3. Objectifs
    ws = wb.create_sheet("Objectifs")
    entete(ws, ["Module", "Identifiant", "Objectif (l'étudiant sait…)", "Statut", "Exigible", "Approche", "Variante",
                "Origine"], 99)
    titres = {m["id"]: f"{m.get('num')} {m['titre']}" for m in ([intro] if intro else []) + fonds["modules"]}
    for o in _objectifs(d, fonds):
        ws.append([titres.get(o["module"]) or f"À faire : {o['prevu'] or 'à rattacher'}", o["id"], o["texte"], o["statut"],
                   {True: "oui", False: "non"}.get(o["exigible"], ""), o["approche"], o["variante"], o["origine"]])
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

    # 4 quater. Ce qui peut venir d'une autre version
    lignes = [(v, r, x) for v in versions for r in [nourrir(v, fonds)] if r for x in r["ressources"]]
    if lignes:
        ws = wb.create_sheet("Réemploi")
        ws.append(["Version", "Séance", "Sorte", "Titre", "Usage", "Adaptation ou raison", "Objectifs", "Examen", "Fichier",
                   "À vérifier"])
        for c in ws[1]:
            c.font = gras
        for v, r, x in lignes:
            ws.append([v.get("titre") or v["id"], x.get("seance"), x.get("sorte"), x.get("titre"), x.get("usage"),
                       x.get("adaptation") or x.get("pourquoi"), ", ".join(x.get("objectifs") or []),
                       "hors examen" if x["hors_examen"] else "", x.get("ou"), " ; ".join(x["alertes"])])
        for col, w in zip("ABCDEFGHIJ", (20, 9, 18, 46, 16, 60, 34, 12, 50, 40)):
            ws.column_dimensions[col].width = w
        for ligne in ws.iter_rows(min_row=2):
            for c in ligne:
                c.alignment = Alignment(wrap_text=True, vertical="top")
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
                       x["vers"] or "absente", x["raison"] or ""])
            remplir(ws.cell(ws.max_row, 5), x["de"])
            remplir(ws.cell(ws.max_row, 6), x["vers"])
        for col, w in zip("ABCDEFG", (24, 24, 10, 50, 26, 26, 60)):
            ws.column_dimensions[col].width = w
        ws.freeze_panes = "A2"

    # 4 quinquies. Ce que chaque choix entraîne : des faits, et une colonne à remplir par l'enseignant
    par_cadre = {c["id"]: c for c in cadres}
    lignes = [(v, x) for v in versions for x in (examen(d, v, versions, fonds, par_cadre) if v.get("ecarts") else [])]
    if lignes:
        ws = wb.create_sheet("Choix à examiner")
        ws.append(["Version", "Module", "Titre", "De", "Vers", "Sens", "Objectifs qui ne sont plus exigibles (ou le deviennent)",
                   "S'appuient dessus, ici", "S'appuient dessus, dans la suite", "Exercices que ce seul choix écarte",
                   "Versions où il est exigible", "Ressources prévues", "Sert ensuite à", "Remarque du fonds", "À vérifier", "Décision et raison"])
        for c in ws[1]:
            c.font = gras
        appui = lambda l: " ; ".join(y["module"] + ("" if y["suffit"] else " (manque)") for y in l)
        for v, x in lignes:
            ws.append([v.get("titre"), x["module"], x["titre"], x["de"] or "absent", x["vers"] or "absent", x["sens"],
                       "\n".join(f"{o['id']} {o['texte']}" for o in x["objectifs"]), appui(x["ici"]),
                       "\n".join(f"{s['version']} : {appui(s['appuis'])}" for s in x["suite"] if s["appuis"]),
                       len(x["exercices"]["rendus"]), " ; ".join(x["puiser"]), " ; ".join(x["ressources"]), x["usages"], x["remarques"],
                       " ; ".join(f"{q['ref']} : {q['statut']}, mais {q['support']}" for q in x["a_verifier"]), ""])
            remplir(ws.cell(ws.max_row, 4), x["de"])
            remplir(ws.cell(ws.max_row, 5), x["vers"])
        for col, w in zip("ABCDEFGHIJKLMNOP", (22, 9, 34, 22, 22, 18, 60, 20, 36, 14, 36, 44, 34, 44, 44, 60)):
            ws.column_dimensions[col].width = w
        ws.freeze_panes = "D2"

    # 5. Cadres
    # 5. Ce qui ouvre le cours, et ce qui a été décidé après l'import de la carte
    lignes = [(v, ch) for v in versions if not v.get("derive_de") for ch in (v.get("complements") or {}).get("changements") or []]
    if intro or lignes:
        ws = wb.create_sheet("Ouverture et décisions")
        ws.append(["Version", "Quoi", "Statut", "Sauf", "Raison ou objet"])
        for c in ws[1]:
            c.font = gras
        for v in versions if intro else ():
            e = v.get("introduction")
            if e:
                ws.append([v.get("titre") or v["id"], f"0 {intro['titre']}", e["statut"], "",
                           f"au début du module {int(e['dans'][1:])}" if e["dans"] else "à part, avant le premier module"])
        for v in versions:
            for x in (v.get("complements") or {}).get("a_rappeler") or []:
                ws.append([v.get("titre") or v["id"], f"À rappeler : {x['objectif']}", "", "", x.get("quand") or ""])
        for v, ch in lignes:
            ws.append([v.get("titre") or v["id"], ", ".join(_liste(ch["cible"])), ch.get("vers") or "",
                       " ; ".join(f"{r} : {s}" for m in _liste(ch["cible"])
                                  for r, s in (ch.get("sauf") or ((v.get("complements") or {}).get("sauf") or {}).get(m) or {}).items()), ch.get("raison") or ""])
        for col, w in zip("ABCDE", (24, 60, 26, 30, 80)):
            ws.column_dimensions[col].width = w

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
