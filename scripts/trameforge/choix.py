"""TrameForge — examiner les choix d'une version : ce que chaque changement entraîne, d'après la trame.

Pour chaque module dont le statut change entre une version et sa version de départ, relève des faits, sans verdict :
objectifs exigibles perdus ou gagnés ; modules de la version, puis des cours suivants, qui s'appuient dessus ;
exercices du fonds que le choix écarte ; remarques et usages déjà notés dans le fonds ; supports qui existent ; versions plus développées et ressources où puiser. La décision et sa raison
restent à l'enseignant.

- ``examiner`` : les changements d'une version par rapport à une autre ;
- ``conseils`` : ce que cinq questions, dans l'ordre, suggèrent pour un choix (qui en a besoin ? est-ce évalué ?
  combien de temps rendu ? possible en autonomie ? sinon, impasse assumée) ;
- ``candidats`` : ce que coûterait de mettre en impasse chaque module traité, du moins au plus coûteux.

Licence : GPL v3.
"""
from __future__ import annotations

import re

from statuts import statut_part, statut_vu

EXIGIBLES = ("cours magistral", "TD", "autonomie programmée", "autonomie libre, exigible")
RANG = {None: 0, "impasse": 0, "évoqué": 1, "survolé": 2, "autonomie libre, non exigible": 2,
        **{s: 3 for s in EXIGIBLES}}


def prerequis(m: dict) -> dict:
    """{module requis: {rappel, condition}} : « 20 par la voie thermodynamique » et « 8 ou 9 » sont conditionnels."""
    rappels = {int(n) for x in str(m.get("un_rappel_suffit_pour") or "").split(";")
               for n in re.findall(r"\b\d+\b", x.split(":")[0])}
    liens = {}
    for x in str(m.get("prerequis") or "").split(";"):
        nums = [int(n) for n in re.findall(r"\b\d+\b", x)]
        reste = re.sub(r"^\s*\d+\s*", "", x).strip()
        for n in nums:
            liens[f"m{n:02d}"] = {"rappel": n in rappels, "condition": x.strip() if reste else None, "outil": None,
                                  # « 8 ou 9 » : l'un des deux suffit
                                  "ou": [f"m{k:02d}" for k in nums if k != n] if re.search(r"\d+\s+ou\s+\d+", x) else []}
    # outils mathématiques : « Théorème de la divergence (2.3) » renvoie à l'objectif 2.3, donc au module 2
    for x in re.split(r"[;,](?![^(]*\))", str(m.get("outils_maths") or "")):
        for n in re.findall(r"\b(\d+)\.\d+", x):
            liens.setdefault(f"m{int(n):02d}", {"rappel": False, "condition": None, "outil": x.strip(), "ou": []})
    return liens


def _etat(v: dict) -> dict:
    return {e["module"]: e for e in v.get("modules", [])}


def _couvre(e: dict | None) -> str:
    """« entier », « partie » (un simple rappel est possible) ou « rien »."""
    if not e:
        return "rien"
    if RANG.get(e["statut"], 0) >= 2:
        return "entier"
    if e["statut"] == "évoqué" or any(RANG.get(s, 0) for s in (e.get("sauf") or {}).values()):
        return "partie"
    return "rien"


def _poids(e: dict | None) -> int:
    """Ce qui reste traité dans les exceptions, pour départager deux modules de même statut."""
    return sum(RANG.get(s, 0) for s in ((e or {}).get("sauf") or {}).values())


def precede(v: dict, w: dict, cadres: dict) -> bool:
    """Vrai si le cadre de ``w`` dit venir après la version ``v`` (« avant : Statique I ; Structures »). Les noms se comparent
    par mots entiers : « Statique I » n'est pas « Statique III », « Statique I » est bien « L2 Statique I »."""
    if v.get("cadre") == w.get("cadre"):
        return False
    noms = {(cadres.get(v.get("cadre")) or {}).get("nom") or "", v.get("titre") or ""}
    avant = str((cadres.get(w.get("cadre")) or {}).get("avant") or "")
    return any(x.strip() and re.search(rf"(?<!\w){re.escape(x.strip())}(?!\w)", n)
               for x in re.split(r"[;,(]", avant) for n in noms)


def _suivantes(v: dict, versions: list, cadres: dict) -> list:
    """Versions importées dont le cadre dit venir après celle-ci."""
    return [w for w in versions if w is not v and not w.get("derive_de") and precede(v, w, cadres)]


def examiner(v: dict, depart: dict, versions: list, fonds: dict, cadres: dict, exercices: list, vu) -> list:
    """Un élément par module qui change ; ``vu(version)`` rend la fonction qui dit si une référence y est traitée."""
    a, b = _etat(depart), _etat(v)
    supports = {n["ref"]: n.get("supports") or {} for n in fonds["notions"]}
    section = lambda r: r if r.startswith(("Annexe", "H.")) else ".".join(r.split(".")[:2])
    ecole = (cadres.get(v.get("cadre")) or {}).get("ecole")
    titres = {m["id"]: m["titre"] for m in fonds["modules"]}
    liens = {m["id"]: prerequis(m) for m in fonds["modules"]}
    suite = [(w, _etat(w)) for w in _suivantes(v, versions, cadres)]
    avant = [_etat(w) for w in versions if w is not v and not w.get("derive_de") and precede(w, v, cadres)]
    vu_ici, sortie = vu(v), []
    manques = {e["id"]: {r for r in e.get("requiert", []) if not vu_ici(r) and r not in e.get("fournit", [])}
               for e in exercices}

    def appuis(mid, etats):
        """Modules présents qui demandent ``mid``, et si ce que la version en garde leur suffit."""
        def suffit(lien):
            # un cours précédent peut avoir déjà traité le prérequis
            restes = [_couvre(e.get(k)) for e in [b, *avant] for k in [mid, *lien["ou"]]]
            return "entier" in restes or ("partie" in restes and lien["rappel"])
        return [{"module": x, "titre": titres.get(x), "condition": liens[x][mid]["condition"],
                 "outil": liens[x][mid]["outil"], "suffit": suffit(liens[x][mid]),
                 "rappel": liens[x][mid]["rappel"]}
                for x, e in etats.items() if mid in liens.get(x, {}) and RANG.get(e["statut"], 0) >= 2]

    for m in fonds["modules"]:
        mid = m["id"]
        x, y = a.get(mid), b.get(mid)
        if (x and (x["statut"], x.get("sauf") or {})) == (y and (y["statut"], y.get("sauf") or {})):
            continue
        ra, rb = RANG.get(x and x["statut"], 0), RANG.get(y and y["statut"], 0)
        exig = lambda e: bool(e) and e["statut"] in EXIGIBLES
        objectifs = [{"id": o["id"], "texte": o.get("texte")} for o in m.get("objectifs", [])
                     if o.get("exigible") and o["id"] not in ((y or x or {}).get("non_retenus") or [])]
        ecartes = [e for e in exercices
                   if any(r == mid or r.startswith(f"obj-{mid[1:]}.") for r in manques[e["id"]])]
        seuls = [e for e in ecartes
                 if all(r == mid or r.startswith(f"obj-{mid[1:]}.") for r in manques[e["id"]])]
        # statut d'une notion pour ce module ; s'il n'est pas dans la version, celui que la version donne à la notion
        notion = lambda r, m=m, y=b.get(mid): statut_part(r, m["notions"], {x: statut_vu(y, x) for x in m["notions"]} if y else v.get("notions") or {})
        sortie.append({
            "module": mid, "titre": m["titre"],
            "de": x and x["statut"], "de_sauf": x and x.get("sauf"), "vers": y and y["statut"], "vers_sauf": y and y.get("sauf"),
            "sens": "réduit" if rb < ra else "ajouté ou renforcé" if rb > ra
                    else "réduit en partie" if ra == 3 or _poids(y) < _poids(x) else "traité autrement",
            "objectifs": objectifs if exig(x) != exig(y) else [],
            "exigible": [exig(x), exig(y)],
            "ici": appuis(mid, b),
            "suite": [{"version": w.get("titre") or w["id"], "refait": _couvre(e.get(mid)) == "entier",
                       "appuis": appuis(mid, e)} for w, e in suite if appuis(mid, e) or mid in e],
            "exercices": {"ecartes": len(ecartes),
                          "rendus": [{"id": e["id"], "titre": e.get("titre"), "type": e.get("type", "TD")} for e in seuls]},
            "puiser": [w.get("titre") or w["id"] for w in versions
                       if w is not v and not w.get("derive_de") and exig(_etat(w).get(mid))],
            "remarques": m.get("remarques"), "usages": m.get("reutilise_dans"), "reserves": m.get("reserves_sources"),
            # supports de l'école pour des notions que la version dit en impasse ou absentes : la carte est à vérifier
            "a_verifier": [{"ref": r, "statut": notion(r) or "absente", "support": f"{nom} {t}"}
                           for r in dict.fromkeys(section(n) for n in m.get("notions") or [])
                           if RANG.get(notion(r), 0) == 0
                           for nom, t in supports.get(r, {}).items() if ecole and ecole in nom],
            "ressources": [r["titre"] for w in versions if w is not v for r in w.get("ressources") or []
                           if any(o == mid or o.startswith(f"obj-{mid[1:]}.") for o in r.get("porte") or [])],
        })
    return sortie


def manquants(v: dict, versions: list, fonds: dict, cadres: dict) -> list:
    """Prérequis que ni la version ni un cours précédent ne donnent (ou pas assez), avec les modules qui les demandent.
    Même règle que les flèches rouges de « Une version »."""
    etats = [_etat(v)] + [_etat(w) for w in versions if w is not v and not w.get("derive_de") and precede(w, v, cadres)]
    titres = {m["id"]: m["titre"] for m in fonds["modules"]}
    donne = lambda k: {_couvre(e.get(k)) for e in etats}
    trous = {}
    for m in fonds["modules"]:
        if RANG.get((etats[0].get(m["id"]) or {}).get("statut"), 0) == 0:
            continue
        for p, lien in prerequis(m).items():
            restes = set().union(*(donne(k) for k in [p, *lien["ou"]]))
            if "entier" in restes or ("partie" in restes and (lien["rappel"] or lien["condition"])):
                continue
            trous.setdefault(p, []).append({"module": m["id"], "titre": m["titre"], "rappel": lien["rappel"],
                                            "condition": lien["condition"], "outil": lien["outil"]})
    return [{"module": p, "titre": titres.get(p), "statut": (etats[0].get(p) or {}).get("statut"), "pour": l}
            for p, l in sorted(trous.items()) if p in titres]


def conseils(x: dict, reponse: dict) -> list:
    """Suggestions pour un choix examiné. ``reponse`` : ``evalue`` (True, False ou None), ``temps_rendu_h``, ``raison``."""
    if x["sens"] not in ("réduit", "réduit en partie"):
        return []
    l = []
    for ou, appuis in [("cette version", x["ici"])] + [(s["version"], s["appuis"]) for s in x["suite"]]:
        for y in appuis:
            if y["suffit"]:
                continue
            quoi = "au moins un rappel" if y["rappel"] else "ce module traité"
            cond = f" ({y['condition']})" if y["condition"] else ""
            l.append({"question": 1, "texte": f"Garder {quoi} : le module {int(y['module'][1:])} « {y['titre']} » en a besoin dans {ou}{cond}."})
    if reponse.get("evalue") and not x["exigible"][1]:
        l.append({"question": 2, "texte": "Évalué ou utilisé au bureau d'étude : devrait rester exigible."})
    if reponse.get("evalue") is None:
        l.append({"question": 2, "texte": "À répondre : est-ce évalué, ou utilisé au bureau d'étude ?"})
    if reponse.get("temps_rendu_h") is None:
        l.append({"question": 3, "texte": "À répondre : combien de temps cette réduction rend-elle ?"})
    if RANG.get(x["vers"], 0) == 0:
        if x["ressources"]:
            l.append({"question": 4, "texte": "Une ressource est prévue : l'autonomie libre est possible au lieu de l'impasse."})
        elif x["puiser"]:
            l.append({"question": 4, "texte": f"Pas de ressource prévue, mais {', '.join(x['puiser'])} le traite : à y puiser."})
        if not reponse.get("raison"):
            l.append({"question": 5, "texte": "Impasse à assumer : noter sa raison."})
    return l


def candidats(v: dict, versions: list, fonds: dict, cadres: dict, exercices: list, vu) -> list:
    """Pour chaque module que la version traite, ce que coûterait de le mettre en impasse : appuis directs, ici et dans
    la suite, exercices aujourd'hui possibles qui ne le seraient plus, autres modules qui partagent ses notions."""
    etat, vu_ici = _etat(v), vu(v)
    liens = {m["id"]: prerequis(m) for m in fonds["modules"]}
    titres = {m["id"]: m["titre"] for m in fonds["modules"]}
    section = lambda r: r if r.startswith(("Annexe", "H.")) else ".".join(r.split(".")[:2])
    notions = {m["id"]: {section(r) for r in m.get("notions") or []} for m in fonds["modules"]}
    suite = [(w, _etat(w)) for w in _suivantes(v, versions, cadres)]
    ok = lambda e, voit: all(voit(r) or r in e.get("fournit", []) for r in e.get("requiert", []))
    possibles, sortie = [e for e in exercices if ok(e, vu_ici)], []
    for m in fonds["modules"]:
        mid = m["id"]
        if mid not in etat or RANG.get(etat[mid]["statut"], 0) < 2:
            continue
        sans = {**v, "modules": [{"module": mid, "statut": "impasse"} if e["module"] == mid else e for e in v["modules"]]}
        voit = vu(sans)
        seul = lambda x: not any(_couvre(etat.get(k)) == "entier" for k in liens[x][mid]["ou"])
        ici = [x for x, e in etat.items() if mid in liens.get(x, {}) and RANG.get(e["statut"], 0) >= 2 and seul(x)]
        apres = [f"{w.get('titre')} : {x}" for w, ew in suite for x, e in ew.items()
                 if mid in liens.get(x, {}) and RANG.get(e["statut"], 0) >= 2 and seul(x) and _couvre(ew.get(mid)) != "entier"]
        perdus = [e.get("titre") for e in possibles if not ok(e, voit)]
        sortie.append({"module": mid, "titre": m["titre"], "statut": etat[mid]["statut"], "sauf": etat[mid].get("sauf") or {}, "ici": ici, "suite": apres,
                       "exercices": perdus, "remarque": m.get("remarques"), "usages": m.get("reutilise_dans"),
                       "partage": [x for x in etat if x != mid and notions[x] & notions[mid]],
                       "ressources": [r["titre"] for w in versions for r in w.get("ressources") or []
                                      if any(o == mid or o.startswith(f"obj-{mid[1:]}.") for o in r.get("porte") or [])]})
    sortie.sort(key=lambda x: (len(x["ici"]) + len(x["suite"]), len(x["exercices"]), x["module"]))
    return sortie
