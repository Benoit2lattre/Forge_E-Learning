"""TrameForge — lecture de la trame d'un cours (pour la page en lecture de l'Atelier) et export en Excel.

La trame est dans ``data/cours/<cours>/trame/`` et ce sont ces fichiers YAML qui font foi, d'où que viennent les informations
(classeur importé au départ, page de l'Atelier, modification à la main) :

- ``fonds.yaml`` : modules, objectifs, notions, introduction, modules à faire, grandes parties (écrit par ``fonds.py``) ;
- ``cadres.yaml`` : les cadres (école, volumes, crédits) ;
- ``versions/<id>.yaml`` : ce que chaque version fait du fonds, ses séances, sa façon de faire, et l'historique de ses
  décisions (écrit par ``decisions.py``). Une **version dérivée** (``derive_de``) reprend statuts, séances et limites de sa
  version de départ et n'écrit que ce qu'elle change ou ajoute. Une version peut aussi dire de laquelle elle vient
  (``vient_de``) : ce qui les sépare est alors calculé ;
- ``exercices.yaml`` : les exercices du fonds, ce qu'ils requièrent et ce que leur énoncé fournit.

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
import time
import unicodedata
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "commun"))
import chemins  # noqa: E402

sys.path.insert(0, str(ICI))
import decisions as DE  # noqa: E402
import fonds as FO  # noqa: E402
from choix import RANG, candidats, conseils, examiner, manquants, precede  # noqa: E402
from reemploi import nourrir  # noqa: E402
from statuts import (a_completer, code, en_lettres, est_exigible, lire_statut, reponses, statut_de,  # noqa: E402
                     statut_module, statut_vu)

STATUTS = ["cours magistral", "TD", "autonomie programmée", "autonomie libre, exigible", "autonomie libre, non exigible",
           "survolé", "évoqué", "impasse"]
# couleur par famille ; « r » : rayé (non exigible) — mêmes valeurs que trame.html
COULEURS = {"cours magistral": ("1F3A5F", "FFFFFF", False), "TD": ("5B8FD6", "FFFFFF", False),
            "autonomie programmée": ("0F766E", "FFFFFF", False), "autonomie libre, exigible": ("4CAF50", "FFFFFF", False),
            "autonomie libre, non exigible": ("4CAF50", "1D2433", True), "survolé": ("E8A33D", "1D2433", False),
            "évoqué": ("E8A33D", "1D2433", True), "impasse": ("D4D4D4", "555555", False)}


def dossier(cours: str) -> Path:
    for racine in (chemins.DATA / "cours", chemins.DONNEES / "cours"):
        d = racine / cours / "trame"
        if (d / "fonds.yaml").is_file():
            return d
    raise ValueError(f"pas de trame pour le cours « {cours} » : commencez-la dans la page "
                     f"« Trame du cours »")


_yaml = DE.lire


def charger(cours: str, essai: dict | None = None):
    """``essai`` : version dérivée qui n'est pas encore écrite, traitée comme les autres."""
    d = dossier(cours)
    if (d / "ajouts.yaml").is_file() or (d / "complements").is_dir():
        raise ValueError("cette trame est encore dans l'ancienne organisation (plusieurs fichiers par origine) : elle doit "
                         "d'abord être réunie")
    fonds = FO.charger(d)
    cadres = (_yaml(d / "cadres.yaml") or {}).get("cadres", [])
    ordre = [c["id"] for c in cadres]
    versions = DE.lire_versions(d)
    versions.sort(key=lambda v: (ordre.index(v.get("cadre")) if v.get("cadre") in ordre else 99, v["id"]))
    for v in versions:                                   # un fichier modifié à la main peut contenir une faute
        for quoi, st in [*((e["module"], e["statut"]) for e in v.get("modules") or []), *(v.get("notions") or {}).items(),
                         *(x for e in v.get("modules") or [] for x in (e.get("sauf") or {}).items() if x[1] != "vide"),
                         *([("introduction", v["introduction"]["statut"])] if (v.get("introduction") or {}).get("statut") else [])]:
            if st not in STATUTS:
                raise ValueError(f"versions/{v['id']}.yaml : le statut « {st} » de {quoi} n'existe pas ; les statuts sont : {', '.join(STATUTS)}")
    if essai:
        versions.append(essai)
    return d, fonds, cadres, versions, controler(fonds) + deriver(versions, fonds) + poser_introduction(versions, fonds)


def controler(fonds: dict) -> list:
    """Ce qui reste à préciser dans le fonds, tel qu'il est aujourd'hui."""
    sig, pris = [], {_section(r) for m in FO.tous(fonds, histoire=True) for r in m["notions"]}
    for m in fonds["modules"]:
        manque = [t for cle, t in (("objectifs", "aucun objectif"), ("notions", "aucune notion")) if not m.get(cle)]
        if m["id"] != "histoire" and manque:
            sig.append(f"Module {m['num']} {m['titre']} : {' ni '.join(manque)}")
    for m in FO.tous(fonds):
        for genre in ("approches", "variantes"):
            l = m.get(genre) or []
            if len(l) > 1 and not any(x.get("notions") for x in l):
                sig.append(f"Module {m['num']} : {len(l)} {genre} ({', '.join(x['nom'] for x in l)}), sans dire quelles sections "
                           f"de la source vont avec chacune")
        fines = [r for r in m["notions"] if _section(r) != r]
        if fines:
            sig.append(f"Module {m['num']} : il cite des sous-sections ({', '.join(fines)}) ; elles suivent le statut de la "
                       f"section entière, sauf dans les versions qui leur donnent un statut propre")
    for n in fonds["notions"]:
        if n["ref"] not in pris and not n.get("hors_module"):
            sig.append(f"Notion {n['ref']} : " + (f"le module est à faire ({n['prevu']})" if n.get("prevu") else "aucun module ne la couvre"))
    return sig


def _liste(x) -> list:
    return x if isinstance(x, list) else [x]


def deriver(versions: list, fonds: dict) -> list:
    """Complète chaque version dérivée à partir de sa version de départ, sans rien écrire : reprend ses statuts et ses
    séances, applique les changements de statut des notions, puis redéduit le statut des modules. Pose aussi dans
    ``ecarts`` ce qui change d'une version à l'autre, notion par notion. Rend les signalements."""
    par_id = {v["id"]: v for v in versions}
    faites, sig = set(), []
    refs = {n["ref"] for n in fonds["notions"]}
    fines = {x["ref"] for n in fonds["notions"] for x in n.get("sous_sections") or []} - refs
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

    def regler(v, reglages):
        """Un objectif qui a son propre statut, qui suit de nouveau son module (``suit``), ou que la version ne prend pas."""
        for ch in reglages:
            for ref in _liste(ch["cible"]):
                mid = _module_de(ref)
                e = next((e for e in v["modules"] if e["module"] == mid), None)
                if mid == FO.INTRO:
                    continue
                if e is None:
                    sig.append(f"Version {v['id']} : elle ne contient pas le module de l'objectif {ref}, changement non pris en compte")
                    continue
                sauf = {k: s for k, s in (e.get("sauf") or {}).items() if k != ref}
                reste = [o for o in e.get("non_retenus") or [] if o != ref]
                if ch.get("vers") and ch["vers"] != e["statut"]:
                    sauf[ref] = ch["vers"]
                elif not ch.get("vers") and not ch.get("suit"):
                    reste.append(ref)
                for cle, val in (("sauf", sauf), ("non_retenus", reste)):
                    e.pop(cle, None)
                    if val:
                        e[cle] = val
                if mid in (v.get("fixes") or {}):
                    v["fixes"][mid] = (v["fixes"][mid][0], sauf)

    def appliquer(v, changements):
        st, touches = dict(v.get("notions") or {}), set()
        # un objectif réglé à part : à la fin, une fois connu le statut de son module
        reglages = [ch for ch in changements or [] if all(r.startswith("obj-") for r in _liste(ch["cible"]))]
        changements = [ch for ch in changements or [] if ch not in reglages]
        exceptions = {e["module"]: x for e in v.get("modules") or []
                      if (x := {k: s for k, s in (e.get("sauf") or {}).items() if k.startswith("obj-")})}
        # un choix fait dans la page sur un module que la version de départ avait décidé en entier remplace cette décision
        refaits = {ch.get("module") for ch in changements}
        # régler ses sous-sections sur le statut décidé pour le module entier confirme cette décision, sans la défaire
        for m, (decide, sauf_m) in (v.get("fixes") or {}).items():
            siens = [ch for ch in changements if ch.get("module") == m]
            if siens and all(ch.get("vers") == decide and all(r in fines and r not in (sauf_m or {}) for r in _liste(ch["cible"])) for ch in siens):
                refaits.discard(m)
        a_part = {r for ch in changements for r in _liste(ch["cible"]) if r in fines}
        herites = v["fixes"] = {m: x for m, x in (v.get("fixes") or {}).items() if m not in refaits}
        # choix faits module par module : en ajouter un ne fait pas entrer ceux qui partagent seulement une notion avec lui
        par_module = bool(changements) and all(ch.get("module") for ch in changements)
        v["non_ajoutes"] = []
        for ch in changements:
            if ch.get("type", "statut") != "statut":
                sig.append(f"Version {v['id']} : changement de type « {ch['type']} » non pris en compte")
                continue
            vers = ch.get("vers")
            if vers is not None and vers not in STATUTS:
                sig.append(f"Version {v['id']} : statut inconnu « {vers} », changement non pris en compte")
                continue
            for ref in _liste(ch["cible"]):
                if ref == FO.INTRO:                      # l'introduction générale : voir poser_introduction
                    continue
                if notions_de.get(ref) == [] and not ch.get("notions"):   # module sans section de la source : il porte lui-même son statut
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
                if "notions" in ch:                      # un module et ses notions, réglés pour lui seul
                    propres = {r: s for r, s in ch["notions"].items() if s != vers}
                    # un objectif resté à l'ancien mot que donne aussi le module n'est plus une exception : il en prend les réponses
                    objs = {o: s for o, s in (exceptions.get(ref) or {}).items() if o not in ch["notions"] and (getattr(s, "reponses", None) or vers is None or s != str(vers))}
                    v["fixes"] = {**(v.get("fixes") or {}), ref: (vers, {**propres, **objs})}
                    continue
                if ref in notions_de:                    # module entier, sans toucher aux notions qu'il partage
                    if "de" in ch and next((e["statut"] for e in v["modules"] if e["module"] == ref), None) != ch["de"]:
                        sig.append(f"Version {v['id']}, {ref} : le changement part de « {ch['de']} », mais la version de départ dit autre chose")
                    v["fixes"] = {**(v.get("fixes") or {}), ref: (vers, ch["sauf"] if "sauf" in ch else exceptions.get(ref) or {})}
                    continue
                if ref not in refs and ref not in fines:
                    sig.append(f"Version {v['id']} : notion inconnue « {ref} », changement non pris en compte")
                    continue
                if "de" in ch and statut_de(ref, st) != ch["de"]:
                    sig.append(f"Version {v['id']}, {ref} : le changement part de « {ch['de']} », mais la version de "
                               f"départ dit « {statut_de(ref, st) or 'absente'} »")
                if ref in refs:                          # la section entière : ses parties suivent, sauf celles des autres modules
                    miennes = notions_de.get(ch.get("module"))
                    for r in [r for r in st if r in fines and _section(r) == ref and r not in a_part and (miennes is None or r in miennes)]:
                        st.pop(r)
                if vers is None:
                    st.pop(ref, None)
                else:
                    st[ref] = vers
                touches.add(ref)
        if not touches:
            fixer(v)
            return regler(v, reglages)
        v["notions"] = st
        # un module décidé dans la version de départ, et qu'elle traite, suit les changements de notions de celle-ci
        for mid, x in ({} if par_module else herites).items():
            if x[0] not in (None, "impasse") and (v["fixes"].get(mid) is x) and any(r in touches or _section(r) in touches for r in notions_de[mid]):
                vu = {r: statut_de(r, st) if r in touches or _section(r) in touches else statut_vu({"statut": x[0], "sauf": x[1]}, r) for r in notions_de[mid]}
                principal, sauf = statut_module(notions_de[mid], {_section(r): None for r in vu} | vu)
                v["fixes"] = {**v["fixes"], mid: (principal, {**(sauf or {}), **{k: s for k, s in (x[1] or {}).items() if k.startswith("obj-")}})}
        anciens, modules = {e["module"]: e for e in v.get("modules", [])}, []
        for mid, cites in notions_de.items():
            if not any(r in touches or _section(r) in touches for r in cites):
                if mid in anciens:
                    modules.append(anciens[mid])
                continue
            principal, sauf = statut_module(cites, st)
            if principal is None:
                continue
            if exceptions.get(mid):          # un objectif réglé à part le reste quand le module est recalculé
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
        regler(v, reglages)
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
        if not v.get("facon"):                           # à dire seulement si elle change
            v["facon"], v["facon_de"] = base.get("facon"), base["id"]
        if not v.get("fil_historique") and base.get("fil_historique"):
            v["fil_historique"], v["fil_de"] = base["fil_historique"], base["id"]
        for cle in ("modules", "notions", "fixes") + (("trame_detaillee", "complements") if meme else ()):
            if cle not in v and cle in base:
                v[cle] = copy.deepcopy(base[cle])
        (v.get("complements") or {}).pop("vient_de", None)
        v.setdefault("modules", [])
        appliquer(v, v.get("changements"))
        for lot in v.get("decisions") or []:
            appliquer(v, lot.get("changements"))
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
        comparer(v, par_id[depart], fonds, raisons_de(v))
    return sig


def raisons_de(v: dict) -> dict:
    """La dernière raison donnée pour chaque élément qu'une version change."""
    l = [*(v.get("changements") or []), *((v.get("complements") or {}).get("raisons") or []),
         *(ch for lot in DE.lots(v) for ch in lot.get("changements") or [])]
    return {r: ch["raison"] for ch in l if ch.get("raison") for r in _liste(ch["cible"])}


def poser_introduction(versions: list, fonds: dict) -> list:
    """Dit, pour chaque version, si elle donne l'introduction générale, avec quel statut et à quelle place. Une fois les
    versions complètes, car au début d'un module elle en prend le statut. Une version dérivée suit sa version de départ."""
    m, sig, par_id = fonds.get("introduction"), [], {v["id"]: v for v in versions}
    propres = {v["id"]: v.pop("introduction", None) for v in versions}

    def choix(v):
        if not v.get("derive_de"):
            return copy.deepcopy(propres[v["id"]])
        x = choix(par_id[v["derive_de"]])
        for ch in [*(v.get("changements") or []), *(ch for lot in v.get("decisions") or [] for ch in lot.get("changements") or [])]:
            for ref in _liste(ch["cible"]):
                if ref == FO.INTRO:
                    if not ch.get("vers") and not ch.get("suit"):
                        x = None
                        continue
                    x = {**(x or {}), "statut": ch.get("vers")}
                    if "dans" in ch:
                        x["dans"] = ch["dans"]
                elif ref.startswith("obj-00.") and x is not None:
                    x["sauf"] = {k: s for k, s in (x.get("sauf") or {}).items() if k != ref}
                    if ch.get("vers"):
                        x["sauf"][ref] = ch["vers"]
        return x

    for v in versions if m else ():
        x = choix(v)
        if x is None:
            continue
        hote, statut = x.get("dans"), x.get("statut")
        if hote:
            e = next((e for e in v.get("modules", []) if e["module"] == hote), None)
            if e is None:
                sig.append(f"Introduction, {v.get('titre') or v['id']} : placée au début du module {int(hote[1:])}, que cette "
                           f"version ne contient pas")
            statut = statut or (e["statut"] if e else "impasse")
        statut = statut or "autonomie programmée"
        sauf = {i: s for i, s in (x.get("sauf") or {}).items() if s and s != statut}
        v["introduction"] = {"statut": statut, "dans": hote, **({"sauf": sauf} if sauf else {})}
    return sig


def vues(v: dict, fonds: dict, section: str) -> dict:
    """Une section de la source, vue par chaque module de la version qui la traite : {module: {notion citée: statut}}."""
    e = {x["module"]: x for x in v.get("modules") or []}
    l = {m["id"]: [r for r in m.get("notions") or [] if _section(r) == section] for m in fonds["modules"] if m["id"] in e}
    return {mid: {r: statut_vu(e[mid], r) for r in refs} for mid, refs in l.items() if refs}


def comparer(v: dict, base: dict, fonds: dict, raisons: dict | None = None):
    """Pose dans ``v`` ce qui la sépare de ``base``, notion par notion."""
    a, b = base.get("notions") or {}, v.get("notions") or {}
    v["depart"] = base["id"]
    v["ecarts"], decides = [], set(v.get("fixes") or {}) | set(base.get("fixes") or {})
    for n in fonds["notions"]:
        A, B = vues(base, fonds, n["ref"]), vues(v, fonds, n["ref"])
        if not decides & (set(A) | set(B)):
            for x in [n, *(s for s in n.get("sous_sections") or [] if s["ref"] != n["ref"] and (s["ref"] in a or s["ref"] in b))]:
                de, vers = statut_de(x["ref"], a), statut_de(x["ref"], b)
                if de != vers:
                    v["ecarts"].append({"ref": x["ref"], "titre": x.get("titre"), "de": de, "vers": vers, "raison": (raisons or {}).get(x["ref"])})
            continue
        lignes = {}                                      # (statuts, notions) : modules concernés
        for mid in sorted(set(A) & set(B)):              # un module présent d'un seul côté a sa propre ligne
            for paire in dict.fromkeys((A[mid][r], B[mid].get(r)) for r in A[mid]):
                if paire[0] != paire[1]:
                    siennes = ", ".join(r for r in A[mid] if (A[mid][r], B[mid].get(r)) == paire)
                    lignes.setdefault((paire, siennes), []).append(mid)
        for ((de, vers), siennes), l in lignes.items():
            nums = ", ".join(str(int(m[1:])) for m in l)
            raison = next((raisons[k] for k in [*siennes.split(", "), n["ref"], *l] if k in raisons), None) if raisons else None
            v["ecarts"].append({"ref": siennes, "titre": f"{n.get('titre')} (module{'s' if len(l) > 1 else ''} {nums})", "de": de, "vers": vers, "raison": raison})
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
                                "raison": (raisons or {}).get(m["id"])})
        for o in m.get("objectifs") or []:
            ea, eb = (next((e for e in w.get("modules", []) if e["module"] == m["id"]), None) for w in (base, v))
            if not ea or not eb:
                continue
            x, y = statut(base, m["id"], o["id"]), statut(v, m["id"], o["id"])
            # un objectif pris par une seule des deux versions, ou réglé à part : le reste suit son module
            if (x is None) != (y is None) or (ea["statut"] == eb["statut"] and x != y):
                v["ecarts"].append({"ref": o["id"], "titre": o["texte"], "de": x, "vers": y, "raison": (raisons or {}).get(o["id"])})
    for x in v["ecarts"]:                                # même nom court, mais d'autres réponses aux quatre questions
        if x["de"] and x["vers"] and str(x["de"]) == str(x["vers"]):
            x["precise"] = [en_lettres(x["de"], base.get("facon")), en_lettres(x["vers"], v.get("facon"))]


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
            for m in fonds["modules"] if est_exigible((statut.get(m["id"]) or {}).get("statut"))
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


def _statut_notion(v: dict, fonds: dict, section: str):
    """Statut d'une section dans une version, en toutes lettres : un seul nom si tous ses modules sont d'accord, sinon
    module par module. Rend aussi ce statut unique, ou None."""
    par = {}
    for mid, x in vues(v, fonds, section).items():
        for s in dict.fromkeys(x.values()):
            siennes = [r for r in x if x[r] == s]
            par.setdefault(s, []).append(str(int(mid[1:])) + (f" ({', '.join(siennes)})" if len(siennes) < len(x) else ""))
    if not par:
        s = (v.get("notions") or {}).get(section)
        return s, s
    if len(par) == 1:
        s = next(iter(par))
        return s, s
    return " ; ".join(f"module{'s' if len(l) > 1 else ''} {', '.join(l)} : {s or 'absent'}" for s, l in par.items()), None


def _statuts_lus(e: dict | None, facon: str | None) -> dict | None:
    """Ce qu'une version dit d'un module : le statut court, et à côté (``plein``) les réponses aux quatre questions, pour le
    module (clé vide) et pour chaque exception ; ``incomplet`` : les questions qui attendent encore une réponse."""
    if e is None:
        return None
    tout = {"": e["statut"], **(e.get("sauf") or {})}
    return {**e, "plein": code(tout), "incomplet": {r: l for r, s in tout.items() if (l := a_completer(s, facon))}}


def temps_douteux(versions: list, fonds: dict) -> list:
    """Un temps qui contredit la réponse donnée : des heures de TD sans TD, ou un TD sans aucune heure."""
    titres = {m["id"]: f"{m['num']} {m['titre']}" for m in fonds["modules"]}
    sig = []
    for v in versions:
        for m, t in temps_de(v, versions).items():
            e = next((x for x in v.get("modules") or [] if x["module"] == m), None)
            dit = reponses(e["statut"]).get("travaux dirigés") if e else None
            h = t.get("td_h")
            if dit == "présentiel" and h == 0:
                sig.append(f"{v.get('titre') or v['id']}, module {titres.get(m, m)} : travaux dirigés en présentiel, mais 0 h prévue")
            elif dit == "rien" and h:
                sig.append(f"{v.get('titre') or v['id']}, module {titres.get(m, m)} : aucun travaux dirigés, mais {h:g} h prévues".replace(".", ","))
    return sig


def temps_de(v: dict, versions: list) -> dict:
    """Le temps prévu par module. Une version dérivée reprend celui de sa version de départ, sauf où elle écrit le sien."""
    base = next((w for w in versions if w["id"] == v.get("derive_de")), None)
    return {**(temps_de(base, versions) if base else {}), **(v.get("temps") or {})}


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
        mods[e["module"]] = _statuts_lus(mods[e["module"]], v.get("facon"))
    return {"id": v["id"], "titre": v.get("titre") or v["id"], "derive_de": v.get("derive_de"), "cadre_id": v.get("cadre"),
                   "changements": code(v.get("changements") or []), "entraines": v.get("entraines") or [], "ecrit_par": v.get("ecrit_par"),
                   "precedentes": [w["id"] for w in versions if w is not v and not w.get("derive_de") and precede(w, v, par_cadre)],
                   "seances": seances(d, v), "hors_seance": hors_seance(d, v),
                   "limites": (v.get("complements") or {}).get("limites") or [],
                   "a_rappeler": (v.get("complements") or {}).get("a_rappeler") or [],
                   "facon": v.get("facon"), "facon_detail": v.get("facon_detail"), "facon_de": v.get("facon_de"), "alertes": alertes(v, fonds),
                   "lots": [{"le": x["le"], "note": x.get("note"), "changements": code(x.get("changements") or []), "entraines": x.get("entraines") or [],
                             "annulable": bool(v.get("derive_de")) or "avant" in x} for x in DE.lots(v)],
                   "propres": sorted({r for ch in [*(v.get("changements") or []), *(c for x in v.get("decisions") or [] for c in x["changements"])]
                                      for r in [*_liste(ch["cible"]), *([ch["module"]] if ch.get("module") else [])]}) if v.get("derive_de") else [],
                   "depart": v.get("depart"), "ecarts": v.get("ecarts") or [],
                   "choix": examen(d, v, versions, fonds, par_cadre),
                   "etat": v.get("etat"), "ressources": v.get("ressources") or [], "quiz": v.get("quiz") or [],
                   "sans_exercice": sans_exercice(d, fonds, v), "reemploi": nourrir(v, fonds),
                   "introduction": _statuts_lus(v.get("introduction"), v.get("facon")), "fil_historique": v.get("fil_historique"), "fil_de": v.get("fil_de"),
                   "cadre": {k: c.get(k) for k in ("ecole", "seances", "ects", "charge_h", "avant", "apres", "cours_par_seance_h",
                                             "td_par_seance_h", "volume_seances_h", "programme", "hanp_estimees_h", "devoirs_h", "examens_h", "evaluations")},
                   "temps": temps_de(v, versions),
                   "modules": mods}


def parties(fonds: dict) -> list:
    """Les grandes parties du cours : celles du fonds, sinon la partie écrite sur chaque module."""
    if fonds.get("parties"):
        return [{"titre": p["titre"], "modules": p.get("modules") or []} for p in fonds["parties"]]
    sortie = {}
    for m in fonds["modules"]:
        if m.get("partie"):
            sortie.setdefault(m["partie"], []).append(m["id"])
    return [{"titre": t, "modules": l} for t, l in sortie.items()]


# --- façon de faire -----------------------------------------------------------------------------------------------

# un statut que la façon de faire d'une version contredit, et pourquoi
CONTREDIT = {"classe inversée": {"cours magistral": "en classe inversée, rien ne se découvre en amphi"},
             "traditionnelle": {"autonomie programmée": "dans un cours traditionnel, une séance ne compte pas sur un travail fait avant"}}


def alertes(v: dict, fonds: dict) -> list:
    """Ce que la façon de faire de la version contredit : modules, notions et objectifs, avec leur statut."""
    interdits, sortie = CONTREDIT.get(v.get("facon")) or {}, []
    if not interdits:
        return []
    titres = {m["id"]: m["titre"] for m in FO.tous(fonds, histoire=True)}
    par_notion = {}
    for m in fonds["modules"]:
        for r in m["notions"]:
            par_notion.setdefault(_section(r), []).append(m["id"])
    dits = set()
    intro = v.get("introduction")
    for e in [*([{"module": FO.INTRO, **intro}] if intro else []), *(v.get("modules") or [])]:
        for quoi, st in [(None, e["statut"]), *(e.get("sauf") or {}).items()]:
            if st in interdits:
                sortie.append({"module": e["module"], "titre": titres.get(e["module"]), "quoi": quoi, "statut": st, "pourquoi": interdits[st]})
                dits.add(quoi or e["module"])
    for n in fonds["notions"]:                           # une notion dont aucun module de la version ne parle déjà ici
        st = (v.get("notions") or {}).get(n["ref"])
        if any(e["module"] in par_notion.get(n["ref"], []) for e in v.get("modules") or []):
            continue                                     # ses modules disent déjà quel statut elle a chez eux
        if st in interdits and n["ref"] not in dits and not dits & set(par_notion.get(n["ref"], [])):
            sortie.append({"module": None, "titre": n.get("titre"), "quoi": n["ref"], "statut": st, "pourquoi": interdits[st]})
    return sortie


def _objectifs(d: Path, fonds: dict) -> list:
    """Tous les objectifs, avec les colonnes de la carte ; ceux de l'introduction et ceux qui attendent un module aussi."""
    cles = ("id", "texte", "statut", "exigible", "approche", "variante", "source", "remarques", "origine", "ajoute_le", "prevu")
    l = [{**{k: o.get(k) for k in cles}, "module": m["id"]} 
         for m in ([fonds["introduction"]] if fonds["introduction"] else []) + fonds["modules"] for o in m.get("objectifs") or []]
    return l + [{**{k: o.get(k) for k in cles}, "module": None} for o in fonds["objectifs_libres"]]


def _sortes() -> list:
    import cadres as CA
    return list(CA.EVALUATIONS)


def lire(cours: str) -> dict:
    d, fonds, cadres, versions, sig = charger(cours)
    sig = sig + temps_douteux(versions, fonds)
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
                **{k: n.get(k) for k in ("supports", "remarques", "prevu", "hors_module")}, "ajoute": n.get("ajoute_le"),
                "vers": {v["id"]: t for v in versions if (t := _statut_notion(v, fonds, n["ref"])[0])},
                "ss": [{"ref": x["ref"], "titre": x.get("titre")} for x in n.get("sous_sections", [])]} for n in fonds["notions"]]
    choix = [{"module": m["id"], "type": k[:-1], "nom": o["nom"], "nobj": len(o.get("objectifs", [])),
              "nnot": len(o.get("notions", []))} for m in fonds["modules"] for k in ("approches", "variantes")
             for o in m.get(k, [])]
    return {"ok": True, "cours": cours, "dossier": str(d.relative_to(chemins.RACINE)).replace("\\", "/"),
            "origine": fonds.get("origine"), "statuts": fonds.get("statuts") or STATUTS,
            "parties": parties(fonds), "introduction": introduction, "prevus": fonds["prevus"], "chapitres": {str(k): t for k, t in (fonds.get("chapitres") or {}).items()}, "modules": modules, "versions": sortie, "notions": notions, "choix": choix,
            "objectifs": _objectifs(d, fonds), "signalements": sig,
            "cadres": cadres, "source": next((s.get("titre") for s in fonds.get("sources") or []), None),
            "facons": list(DE.FACONS), "evaluations": _sortes(),
            "export": (d / "export_trame.xlsx").is_file()}


# --- compléter le fonds -------------------------------------------------------------------------------------------

def completer_fonds(cours: str, action: str, p: dict) -> dict:
    """Crée ou modifie un ``objectif``, un ``module``, une ``notion`` ou un module à faire (``prevu``) ; écrit les
    ``chemins`` (approches, variantes) d'un module, ou les modules d'un chemin (``transverse``) ; donne un statut à un
    élément dans une version (``retenir``), ``placer`` l'introduction générale, ou ``retirer`` un élément du fonds. ``plan_notions`` et
    ``plan_modules`` créent toute une liste d'un coup ; ``cadre``, ``version`` et ``renommer`` : voir ``cadres.py``."""
    d, _, _, versions, _ = charger(cours)
    par_id, ident, version = {v["id"]: v for v in versions}, str(p.get("id") or ""), str(p.get("version") or "")
    if action == "objectif":
        return FO.objectif(d, par_id, p)
    if action == "module":
        return FO.module(d, par_id, p)
    if action == "notion":
        return FO.notion(d, p)
    if action == "plan_notions":
        return FO.plan_notions(d, p.get("texte"))
    if action == "chapitres":
        return FO.chapitres(d, p.get("noms"))
    if action == "rattacher":
        return FO.rattacher(d, p.get("liste") or {})
    if action == "plan_modules":
        return FO.plan_modules(d, p.get("texte"))
    if action in ("cadre", "version", "renommer"):
        import cadres as CA
        return CA.cadre(d, p) if action == "cadre" else CA.version_vide(d, p) if action == "version" else CA.renommer(d, ident, p.get("titre"))
    if action == "prevu":
        return FO.prevu(d, p)
    if action == "transverse":
        return FO.chemin_transverse(d, par_id, str(p.get("genre") or ""), p.get("ancien") or None, str(p.get("nom") or ""), p.get("liste") or [])
    if action == "chemins":
        return FO.chemins_du_module(d, par_id, str(p.get("module") or ""), str(p.get("genre") or ""), p.get("liste") or [])
    if action == "retirer":
        FO.retirer(d, par_id, ident)
        return {"id": ident}
    if action not in ("retenir", "placer"):
        raise ValueError(f"action inconnue : « {action} »")
    v = par_id.get(version)
    if not v:
        raise ValueError(f"version inconnue : « {version} »")
    if action == "placer":
        hote = p.get("module") or None
        if hote and not any(e["module"] == hote for e in v["modules"]):
            raise ValueError("cette version ne contient pas ce module")
        # au début d'un module, l'introduction en suit le statut ; à part, elle garde celui qu'elle avait
        ch = {"cible": [FO.INTRO], "dans": hote, **({"suit": True} if hote else {"vers": (v.get("introduction") or {}).get("statut") or p.get("statut")})}
        if not hote and not ch["vers"]:
            raise ValueError("donne d'abord un statut à l'introduction dans cette version")
        ident = FO.INTRO
    else:
        st = p.get("statut")
        ch = {"cible": [ident], "vers": None if st == "non" else st or None, **({} if st else {"suit": True})}
        if not ident.startswith("obj-") and any(c.get("module") == ident for c in v.get("changements") or []) and v.get("ecrit_par"):
            raise ValueError(f"« {v['titre']} » a déjà un choix sur ce module dans « Préparer un choix » : change-le là")
    decider(cours, version, [ch])
    return {"id": ident}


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
        vers = lire_statut(ch.get("vers") or None)
        if not cible or (vers is not None and vers not in STATUTS):
            raise ValueError(f"changement illisible : {ch}")
        x = {"type": "statut", "cible": cible, "vers": vers}
        if ch.get("module"):
            x["module"] = str(ch["module"])
        if ch.get("suit") and vers is None:
            x["suit"] = True
        if "dans" in ch and cible == [FO.INTRO]:
            x["dans"] = ch["dans"] or None
        if "notions" in ch:
            x["notions"] = {str(r): lire_statut(s) for r, s in (ch["notions"] or {}).items()}
            if len(cible) != 1 or cible != [x.get("module")] or any(s not in (*STATUTS, "vide") for s in x["notions"].values()):
                raise ValueError(f"changement illisible : {ch}")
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
    avant = _yaml(f) or {} if f.exists() else {}
    v = {"format": "forge-version/1", "id": vid, **({"cadre": cadre} if cadre else {}), "titre": titre,
         "derive_de": depart, "ecrit_par": "Trame du cours", "etat": "essai", "changements": chg,
         **({"entraines": aussi} if aussi else {})}
    # le reste du fichier (façon de faire, décisions, séances…) ne vient pas de ce formulaire : il reste
    v = {**v, **{k: x for k, x in avant.items() if k not in v and k != "entraines"}, "etat": avant.get("etat") or "essai"}
    if not f.exists():
        f.write_text("# Version dérivée, commencée dans la page « Trame du cours » (onglet Préparer un choix).\n", encoding="utf-8")
    DE.ecrire(f, v)
    return f


def _ordre(cours: str) -> list:
    return [m["id"] for m in FO.charger(dossier(cours))["modules"]]


def decider(cours: str, version: str, changements: list, entraines: list | None = None) -> Path:
    """Enregistre des changements dans la version elle-même, avec leur date, pour pouvoir les annuler."""
    chg = _verifier(changements)
    if not chg:
        raise ValueError("aucun changement à enregistrer")
    essai = {"id": "_essai", "titre": "Essai", "derive_de": version, "changements": copy.deepcopy(chg)}
    d, fonds, _, versions, sig = charger(cours, essai)
    v = next((w for w in versions if w["id"] == version), None)
    if v is None:
        raise ValueError(f"version inconnue : « {version} »")
    refus = [x for x in sig if x.startswith("Version _essai")]
    if refus:
        raise ValueError(refus[0].split(" : ", 1)[-1])
    demandes = {ch.get("module") for ch in chg}
    aussi = [e for e in _verifier_entraines(entraines, demandes)]
    lot = {"changements": chg, **({"entraines": aussi} if aussi else {})}
    if v.get("derive_de"):
        return DE.noter(d, version, lot, None, _ordre(cours))
    fixes = essai.get("fixes") or {}
    modules = [{**e, **({"decide": True} if e["module"] in fixes else {})} for e in essai["modules"]]
    modules += [{"module": m, "statut": None, "decide": True} for m, (st, _) in fixes.items() if st is None]
    # l'introduction garde ce qui a été choisi, pas ce qui en est déduit
    intro = (DE.lire_version(d / "versions" / f"{version}.yaml") or {}).get("introduction")
    for ch in chg:
        for ref in ch["cible"]:
            if ref == FO.INTRO:
                intro = None if not ch.get("vers") and not ch.get("suit") else \
                    {**(intro or {}), "statut": ch.get("vers"), **({"dans": ch["dans"]} if "dans" in ch else {})}
            elif ref.startswith("obj-00."):
                if intro is None:
                    raise ValueError("cette version n'a pas l'introduction générale")
                sauf = {k: x for k, x in (intro.get("sauf") or {}).items() if k != ref} | ({ref: ch["vers"]} if ch.get("vers") else {})
                intro = {**{k: x for k, x in intro.items() if k != "sauf"}, **({"sauf": sauf} if sauf else {})}
    return DE.noter(d, version, lot, {"modules": modules, "notions": essai.get("notions") or {},
                                      **({"introduction": intro} if intro is not None else {})}, _ordre(cours))


def annuler(cours: str, version: str, le: str) -> Path:
    """Annule des changements enregistrés dans une version."""
    return DE.annuler(dossier(cours), version, le, _ordre(cours))


def choisir_temps(cours: str, version: str, temps: dict) -> Path:
    return DE.choisir_temps(dossier(cours), version, temps)


def choisir_facon(cours: str, version: str, facon: str | None) -> Path:
    return DE.choisir_facon(dossier(cours), version, facon or None)


def choisir_fil(cours: str, version: str, texte: str | None) -> Path:
    """La forme que prend le fil historique dans une version (un portrait, un petit texte), en toutes lettres."""
    return DE.choisir_fil(dossier(cours), version, texte)


# --- export Excel ---------------------------------------------------------------------------------------------

def exporter(cours: str) -> Path:
    from openpyxl import Workbook
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    d, fonds, cadres, versions, sig = charger(cours)
    sig = sig + temps_douteux(versions, fonds)
    if not fonds["notions"] and not any(m["id"] != "histoire" for m in fonds["modules"]):
        raise ValueError("la trame est encore vide : écris d'abord des notions ou des modules, puis exporte")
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
        ws.freeze_panes = f"{ws.cell(1, larges + 1 if larges < len(titres) else 1).column_letter}2"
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
    noms, vu = {str(k): t for k, t in (fonds.get("chapitres") or {}).items()}, None
    for n in fonds["notions"]:
        chap = n["ref"].split(".")[0]
        if noms.get(chap) and chap != vu:
            ws.append([chap, noms[chap]])
            ws.cell(ws.max_row, 1).font = ws.cell(ws.max_row, 2).font = gras
        vu = chap
        ws.append([n["ref"], n.get("titre"), ", ".join(sorted(set(rattache.get(n["ref"], []))))
                   or (f"à faire : {n['prevu']}" if n.get("prevu") else "hors module, par choix" if n.get("hors_module") else "module manquant"),
                   " ; ".join(f"{k} : {x}" if x else k for k, x in (n.get("supports") or {}).items())])
        r = ws.max_row
        for j, v in enumerate(versions, 5):
            s, unique = _statut_notion(v, fonds, n["ref"])
            if s:
                remplir(ws.cell(r, j, s), unique)        # statuts différents selon le module : écrits, sans couleur
    ws.column_dimensions["B"].width = 44
    ws.column_dimensions["C"].width = 22
    ws.column_dimensions["D"].width = 40
    for j in range(5, 5 + len(versions)):
        ws.column_dimensions[get_column_letter(j)].width = 12

    # 2 bis. Les quatre questions
    ws = wb.create_sheet("Quatre questions")
    questions = ["profondeur", "cours magistral", "travaux dirigés", "travaux pratiques", "exigible"]
    entete(ws, ["Version", "Module", "Titre", "Partie", "Statut court"] + [q[0].upper() + q[1:] for q in questions] + ["À compléter"], 99)
    titres = {m["id"]: m["titre"] for m in FO.tous(fonds, histoire=True)}
    for v in versions:
        intro_v = [{"module": FO.INTRO, **v["introduction"]}] if v.get("introduction") else []
        for e in intro_v + (v.get("modules") or []):
            for ref, s in [("", e["statut"]), *(e.get("sauf") or {}).items()]:
                x = reponses(s, v.get("facon"))
                if not x:
                    continue
                reste = a_completer(s, v.get("facon"))
                ws.append([v.get("titre") or v["id"], int(e["module"][1:]), titres.get(e["module"]), ref or "module entier", s]
                          + [x.get(q) or ("à compléter" if q in reste else "") for q in questions]
                          + [", ".join(reste) + (f" ({x['autonomie']} : à la place de quelle séance ?)" if x.get("autonomie") else "")])
                remplir(ws.cell(ws.max_row, 5), s)
    for col, w in zip("ABCDEFGHIJK", (26, 9, 44, 16, 26, 14, 22, 22, 18, 12, 60)):
        ws.column_dimensions[col].width = w
    ws.row_dimensions[1].height = 20
    ws.freeze_panes = "A2"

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

    # 5. Ce qui ouvre le cours, et l'historique des décisions
    lignes = [(v, x, ch) for v in versions for x in DE.lots(v) for ch in x.get("changements") or []]
    if intro or lignes:
        noms = {m["id"]: f"module {m['num']} {m['titre']}" for m in fonds["modules"]}
        noms.update({n["ref"]: f"{n['ref']} {n['titre']}" for n in fonds.get("notions") or []})
        noms.update({o["id"]: f"objectif {int(o['id'][4:6])}.{int(o['id'][7:])} {o['texte']}" for m in FO.tous(fonds) for o in m.get("objectifs") or []
                     if re.fullmatch(r"obj-\d\d\.\d\d", o["id"])})
        if fonds.get("introduction"):
            noms["m00"] = f"module 0 {fonds['introduction']['titre']}"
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
                ws.append([v.get("titre") or v["id"], f"À rappeler : {noms.get(x['objectif'], x['objectif'])}", "", "", x.get("quand") or ""])
        for v, x, ch in lignes:
            ws.append([v.get("titre") or v["id"], ", ".join(noms.get(x, x) for x in _liste(ch["cible"])), ch.get("vers") or ("comme le module" if ch.get("suit") else "retiré"),
                       " ; ".join(f"{r} : {s}" for r, s in (ch.get("sauf") or {}).items()), f"{x['le'][:10]} : {ch.get('raison') or 'sans raison notée'}"])
        for col, w in zip("ABCDE", (24, 60, 26, 30, 80)):
            ws.column_dimensions[col].width = w

    ws = wb.create_sheet("Cadres")
    def volume(c, cle):
        if c.get("programme"):
            return sum(x.get(cle) or 0 for x in c["programme"])
        x, n = c.get(cle.replace("_h", "_par_seance_h")), c.get("seances")
        return x * n if isinstance(x, (int, float)) and isinstance(n, (int, float)) else None
    colonnes = [("Cadre", "nom", 34), ("École", "ecole", 12), ("Séances", "seances", 10), ("Cours magistral (h)", "cours_h", 19),
                ("Travaux dirigés (h)", "td_h", 18), ("Examens (h)", "examens_h", 13), ("Heures programmées (h)", "volume_total_h", 23),
                ("Travail personnel déclaré (h)", "hanp_officielles_h", 28), ("Travail personnel estimé (h)", "hanp_estimees_h", 27),
                ("Devoirs et projets (h)", "devoirs_h", 21), ("Charge en tout (h)", "charge_h", 18), ("Crédits (ECTS)", "ects", 15),
                ("Heures par crédit", "heures_par_credit", 17), ("Fait suite à", "avant", 24), ("Suivi de", "apres", 24), ("Remarques", "remarques", 50)]
    entete(ws, [t for t, _, _ in colonnes], 99)
    for c in cadres:
        ws.append([volume(c, k) if k in ("cours_h", "td_h") else c.get(k) for _, k, _ in colonnes])
    for i, (_, _, w) in enumerate(colonnes, 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = w
    ws.row_dimensions[1].height = 20

    lignes = [(c, "séance", f"séance {i}", None, s.get("cours_h"), s.get("td_h"), None, s.get("contenu")) for c in cadres for i, s in enumerate(c.get("programme") or [], 1)] \
        + [(c, "évaluation", x["sorte"], x.get("nombre"), None, None, x.get("duree_h"), " ; ".join(t for t in (x.get("nom"), f"{x['poids']} % de la note" if x.get("poids") else "", f"temps compté dans : {x['compte']}") if t)) for c in cadres for x in c.get("evaluations") or []]
    if lignes:
        ws = wb.create_sheet("Séances et évaluations")
        entete(ws, ["Cadre", "Quoi", "Laquelle", "Nombre", "Cours magistral (h)", "Travaux dirigés (h)", "Durée (h)", "Détail"], 99)
        for c, *reste in lignes:
            ws.append([c.get("nom") or c["id"], *reste])
        ws.row_dimensions[1].height = 20
        for col, w in zip("ABCDEFGH", (30, 12, 22, 9, 20, 20, 11, 70)):
            ws.column_dimensions[col].width = w
    lignes = [(v, m, t) for v in versions for m, t in temps_de(v, versions).items() if any(e["module"] == m for e in v.get("modules") or [])]
    if lignes:
        ws = wb.create_sheet("Temps par module")
        entete(ws, ["Version", "N°", "Module", "Cours magistral (h)", "Travaux dirigés (h)", "Travail personnel (h)"], 99)
        for v, m, t in lignes:
            ws.append([v.get("titre") or v["id"], int(m[1:]), next((x["titre"] for x in fonds["modules"] if x["id"] == m), ""), *(t.get(k) for k in DE.TEMPS)])
        ws.row_dimensions[1].height = 20
        for col, w in zip("ABCDEF", (30, 6, 50, 20, 20, 22)):
            ws.column_dimensions[col].width = w

    # 6. Signalements
    ws = wb.create_sheet("Signalements")
    ws.append(["Ce qui reste à préciser" if sig else "Rien à préciser"])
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
    ws.append([f"Photo de la trame au {time.strftime('%d/%m/%Y à %H:%M')}, pour relire et partager. TrameForge ne relit pas ce classeur : ce qu'on y change n'entre pas dans la trame."])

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
