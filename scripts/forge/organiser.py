"""AtelierForge — organiser une capsule : ses diaporamas (sources) et son plan (parties, sections, diapositives).

Page ``/organiser?capsule=<nom>`` de l'atelier (``organiser.html``). À gauche, les diaporamas de la capsule et leurs
diapositives (vignette si la diapositive est déjà reprise, sinon titre et début des notes) ; à droite, le plan. On y
ajoute un diaporama, on insère, déplace ou retire des diapositives, on coupe une section là où le propos change, on
réunit deux sections, on en crée, on renomme, on déplace les questions et les exercices d'une section à l'autre.
On retire aussi un diaporama qui ne fournit plus rien au plan. En haut du plan, un schéma repliable montre le fil, ce
que chaque section appelle et l'ordre de chaque lecture (``plan_chapitre``), recalculé à chaque modification. Chaque tirage de questions de fin de section
montre les questions qu'il trouve dans la banque ; une section nouvelle reçoit un tirage sur l'étiquette
``cap-mxx-<son identifiant>``.

L'ordre de la capsule est celui du plan : les diaporamas servent de réservoir. Une section peut prendre ses
diapositives dans plusieurs diaporamas (``source.extraits`` de ``pptx_lire``). Enregistrer n'écrit que
``chapitre.yaml`` (copie de l'ancien dans ``sauvegardes/``) : les pas déjà repris gardent images, voix, réglages et
traductions ; une diapositive insérée sans pas se remplit à la reprise de son diaporama.

Licence : GPL v3.
"""
from __future__ import annotations

import re
import shutil
import time
from pathlib import Path

import capsules as C
import plan_chapitre as PC

MOTS_PAR_MINUTE = 150


def _modules():
    import format_chapitre as F
    import pptx_edition as PE
    import pptx_lire as L
    return F, L, PE


def _court(t: str, n: int = 140) -> str:
    t = re.sub(r"⟦[^⟧]*⟧|\[[^\]]*\]", " ", str(t or ""))          # balises des notes
    t = " ".join(t.split())
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"


def _texte(v, langue):
    F, _, _ = _modules()
    return F.texte(v, langue)


def _chemin_diaporama(d: Path, chap: dict, fichier: str) -> Path | None:
    _, _, PE = _modules()
    notes = PE.chemins_diaporamas(chap)
    c = PE.trouver(d, fichier, notes.get(fichier))
    if c:
        return c
    connu = (C.reglages().get("diaporamas") or {}).get(fichier)
    return Path(connu) if connu and Path(connu).is_file() else None


def _image(d: Path, q: dict) -> str | None:
    """Vignette d'un pas : sa dernière image (tout est apparu), sinon son fond."""
    ims = [o.get("fichier") for o in q.get("objets") or [] if o.get("type") == "apparition" and o.get("fichier")]
    for rel in ([ims[-1]] if ims else []) + [q.get("fond")]:
        if rel and (d / rel).is_file():
            return rel
    return None


MARQUES = ("Question éclair", "À retenir", "À vous")      # repères du contenu d'une diapositive


def _blocs(q: dict, langue: str) -> list[str]:
    out = []
    for b in q.get("texte_diapo") or []:
        t = _texte(b.get("texte"), langue) if isinstance(b, dict) else str(b)
        t = " ".join(re.sub(r"</?\d+>", "", t or "").split())
        if t:
            out.append(t)
    return out


def _resume_pas(q: dict, langue: str) -> dict:
    """Titre (titre de la diapositive, sinon son premier texte) et repères (question éclair, à retenir…) d'un pas."""
    blocs = _blocs(q, langue)
    titre = (q.get("source") or {}).get("titre") or (blocs[0] if blocs else "")
    return {"titre": _court(titre, 90), "marques": [m for m in MARQUES if any(m.lower() in b.lower() for b in blocs)]}


def lire(nom: str) -> dict:
    """Sources et plan de la capsule pour la page (rien n'est écrit)."""
    F, L, _ = _modules()
    d = C.dossier(nom)
    y = d / "chapitre.yaml"
    chap = F.lire(y)
    langue = (chap.get("langues") or {}).get("source") or "fr"
    L.diaporamas(chap)                                  # en mémoire seulement
    tous = [q for p in chap.get("parties") or [] for s in p.get("sections") or [] for q in s.get("pas") or []]
    par_cle = {(q["source"].get("fichier"), q["source"].get("sid")): q for q in tous
               if (q.get("source") or {}).get("type") == "pptx"}
    N = F.noms(chap)
    sources, lus, cache = [], {}, {}
    for e in chap["diaporamas"]:
        f = e["fichier"]
        chemin = _chemin_diaporama(d, chap, f)
        x = {"fichier": f, "trouve": bool(chemin), "chemin": str(chemin) if chemin else None, "diapos": []}
        if chemin:
            lu = L.lire(chemin)
            rap = L.relier(chap, f, lu)                 # numéros actuels (en mémoire)
            lus[f] = {dd["sid"]: dd for dd in lu["diapos"]}
            for dd in lu["diapos"]:
                q = par_cle.get((f, dd["sid"]))
                mots = len(_court(dd.get("notes"), 100000).split())
                rq = _resume_pas(q, langue) if q else {"titre": dd.get("titre") or "", "marques": []}
                x["diapos"].append({
                    "n": dd["n"], "sid": dd["sid"], "titre": rq["titre"], "marques": rq["marques"], "notes": _court(dd.get("notes")),
                    "duree_s": (q or {}).get("duree_s") or dd.get("audio_s") or dd.get("duree_s")
                    or (round(mots * 60 / MOTS_PAR_MINUTE, 1) if mots else None),
                    "estimee": not ((q or {}).get("duree_s") or dd.get("audio_s") or dd.get("duree_s")),
                    "image": _image(d, q) if q else None, "pas": (q or {}).get("id"), "etat": _etat(q),
                    "nouvelle": dd["n"] in rap["nouvelles"]})
        sources.append(x)
    parties = []
    for ip, p in enumerate(chap.get("parties") or []):
        modifiable = p.get("type") != "exercice"
        secs = []
        for s in p.get("sections") or []:
            elements = []
            for ex in L.extraits(s):
                for n, sid in zip(ex.get("diapos") or [], ex.get("sids") or [None] * len(ex.get("diapos") or [])):
                    q = par_cle.get((ex["fichier"], sid))
                    dd = (lus.get(ex["fichier"]) or {}).get(sid) or {}
                    rq = _resume_pas(q, langue) if q else {"titre": dd.get("titre") or "", "marques": []}
                    elements.append({"type": "diapo", "fichier": ex["fichier"], "sid": sid, "n": dd.get("n", n),
                                     "titre": rq["titre"], "marques": rq["marques"],
                                     "notes": _court(_texte((q or {}).get("narration"), langue) or dd.get("notes")),
                                     "duree_s": (q or {}).get("duree_s") or dd.get("audio_s") or dd.get("duree_s"),
                                     "image": _image(d, q) if q else None, "pas": (q or {}).get("id"), "etat": _etat(q),
                                     "absente": bool(lus.get(ex["fichier"])) and sid not in lus[ex["fichier"]]})
            for q in s.get("pas") or []:
                if (q.get("source") or {}).get("type") != "pptx":
                    elements.append({"type": "autre", "pas": q.get("id"), "titre": _texte((q.get("source") or {}).get("titre"), langue)
                                     or (q.get("source") or {}).get("type") or "pas", "notes": _court(_texte(q.get("narration"), langue)),
                                     "duree_s": q.get("duree_s"), "image": _image(d, q)})
            secs.append({"id": s.get("id"), "nom": N[("section", p.get("id"), s.get("id"))], "titre": _texte(s.get("titre"), langue),
                         "questions": [_tirage(r, d, cache) for r in s.get("questions") or []],
                         "annexes": s.get("annexes") or [], "elements": elements})
        ex = p.get("exercice") or {}
        parties.append({"id": p.get("id"), "lettre": N[("partie", p.get("id"))], "titre": _texte(p.get("titre"), langue),
                        "type": p.get("type") or "tronc", "place": p.get("place") or "libre",
                        "duree_s": float(ex["duree_min"]) * 60 if ex.get("duree_min") else None,
                        "modifiable": modifiable, "sections": secs})
    dans_plan = {(e["fichier"], e["sid"]) for p in parties for s in p["sections"] for e in s["elements"] if e["type"] == "diapo"}
    for x in sources:                                   # à taper dans « Diapositives » de l'atelier pour la reprise
        x["a_reprendre"] = liste_diapos([dd["n"] for dd in x["diapos"] if not dd["pas"] and (x["fichier"], dd["sid"]) in dans_plan])
    appelables = [{"id": p_["id"], "lettre": p_["lettre"], "titre": p_["titre"], "type": p_["type"]}
                  for p_ in parties if p_["type"] in ("annexe", "exercice")]
    return {"ok": True, "capsule": nom, "titre": _texte(chap.get("titre"), langue), "langue": langue, "version": version(nom),
            "appelables": appelables, "lectures": PC.lectures_du_chapitre(chap),
            "couleurs": PC.couleurs_etages(C.reglages().get("profil")),
            "sources": sources, "parties": parties, "media": f"/capsule-media/{nom}/"}


def schema(nom: str, plan: dict) -> dict:
    """Schéma du plan en cours (pas encore enregistré) : fil, repères, lectures et signalements (``plan_chapitre``).

    ``plan.parties`` vient de la page : parties ``{id ou cle, titre, type, place, lettre, duree_s}`` et sections
    ``{id, titre, duree_s, partielle, annexes}`` ; la durée d'une section est la somme de ses diapositives.
    """
    F, _, _ = _modules()
    chap = F.lire(C.dossier(nom) / "chapitre.yaml")
    parties = [{"id": p.get("id") or p.get("cle"), "titre": p.get("titre") or "", "type": p.get("type") or "tronc",
                "place": p.get("place") or "libre", "lettre": p.get("lettre"), "duree_s": p.get("duree_s"),
                "sections": [{"id": s.get("id"), "titre": s.get("titre") or "", "duree_s": s.get("duree_s") or None,
                              "partielle": bool(s.get("partielle")), "annexes": list(s.get("annexes") or [])}
                             for s in p.get("sections") or []]}
               for p in (plan or {}).get("parties") or []]
    return {"ok": True, **PC.graphe(parties, PC.lectures_du_chapitre(chap))}


def _etat(q: dict | None) -> str:
    """État d'une diapositive du plan : à reprendre (pas de pas), sans texte, à relire, relue."""
    if not q:
        return "a_reprendre"
    if not q.get("phrases") and not q.get("narration"):
        return "sans_texte"
    return "relue" if (q.get("source") or {}).get("relu") else "a_relire"


def liste_diapos(ns) -> str:
    """« 3,5,9-12 » : la forme du champ « Diapositives » de l'atelier."""
    v = sorted(set(int(n) for n in ns))
    out, i = [], 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[j + 1] == v[j] + 1:
            j += 1
        out.append(str(v[i]) if i == j else f"{v[i]}-{v[j]}")
        i = j + 1
    return ",".join(out)


def version(nom: str) -> str:
    """Version du chapitre (date de modification, en texte : un entier de cette taille perd sa précision en
    JavaScript) : la page voit qu'une reprise ou une relecture l'a changé."""
    return str((C.dossier(nom) / "chapitre.yaml").stat().st_mtime_ns)


def _tirage(ref, d: Path, cache: dict):
    """Un tirage de questions de fin de section, avec ce qu'il trouve dans la banque (clé ``_infos``, pour la page)."""
    if not isinstance(ref, dict) or not ref.get("banque"):
        return ref
    import construire_chapitre as CC
    banque = CC._banque(ref["banque"], d, cache)
    if banque is None:
        return {**ref, "_infos": {"banque": False, "questions": []}}
    if ref.get("id"):
        qs = [q for q in banque if q.get("titre") == ref["id"]]
    elif ref.get("etiquette"):
        qs = [q for q in banque if ref["etiquette"] in (q.get("tags") or [])]
    else:
        qs = list(banque)
    return {**ref, "_infos": {"banque": True, "questions": [{"titre": q.get("titre"), "type": q.get("type"),
                                                             "texte": _court(_texte(q.get("question"), "fr"), 110)} for q in qs]}}


def _propre(refs) -> list:
    return [{k: v for k, v in r.items() if k != "_infos"} if isinstance(r, dict) else r for r in refs or []]


CAP = re.compile(r"cap-(m\d{2})-s\d{2}")


def _modele_tirage(chap: dict) -> dict | None:
    """Le tirage type de la capsule (banque, module, nombre), pris dans ses sections : sert aux sections nouvelles."""
    for p in chap.get("parties") or []:
        for s in p.get("sections") or []:
            for r in s.get("questions") or []:
                m = CAP.fullmatch(str((r or {}).get("etiquette") or ""))
                if m and r.get("banque"):
                    return {"banque": r["banque"], "module": m.group(1), "nombre": r.get("nombre") or 3}
    return None


def _nouvel_id(pris: set) -> str:
    k = 1
    while f"s{k:02d}" in pris:
        k += 1
    pris.add(f"s{k:02d}")
    return f"s{k:02d}"


def enregistrer(nom: str, plan: dict) -> dict:
    """Écrit le plan venu de la page : ``{parties: [{id, sections: [{id|None, titre, questions, annexes, elements:
    [{type: diapo, fichier, sid, n} | {type: autre, pas}]}]}]}`` ; les parties d'exercice ne changent pas.
    Renvoie ``{ok, message, a_reprendre: {fichier: nombre}}``."""
    F, L, _ = _modules()
    d = C.dossier(nom)
    y = d / "chapitre.yaml"
    if plan.get("version") and str(plan["version"]) != str(y.stat().st_mtime_ns):
        raise ValueError("le chapitre a changé depuis l'ouverture de cette page (reprise, relecture…) : "
                         "« Annuler les modifications » recharge le plan à jour ; refaites ensuite vos changements")
    chap = F.lire(y)
    langue = (chap.get("langues") or {}).get("source") or "fr"
    L.diaporamas(chap)
    for e in chap["diaporamas"]:                       # identifiants des diapositives, comme la page les a lus
        ch = _chemin_diaporama(d, chap, e["fichier"])    # (capsule jamais reprise depuis : notés maintenant)
        if ch:
            L.relier(chap, e["fichier"], L.lire(ch))
    sans_sid = sorted({(q.get("source") or {}).get("fichier") for p in chap.get("parties") or [] for s in p.get("sections") or []
                       for q in s.get("pas") or [] if (q.get("source") or {}).get("type") == "pptx" and not (q.get("source") or {}).get("sid")})
    if sans_sid:
        raise ValueError("diaporama introuvable, ses diapositives ne peuvent pas être suivies : " + ", ".join(map(str, sans_sid))
                         + " (remettez-le à sa place, ou « Changer de fichier » dans l'écran Capsules)")
    anciennes = {s.get("id"): s for p in chap.get("parties") or [] for s in p.get("sections") or []}
    tous = [q for s in anciennes.values() for q in s.get("pas") or []]
    par_cle = {(q["source"].get("fichier"), q["source"].get("sid")): q for q in tous if (q.get("source") or {}).get("type") == "pptx"}
    autres = {q.get("id"): q for q in tous if (q.get("source") or {}).get("type") != "pptx"}
    connus = {x["fichier"] for x in chap["diaporamas"]}
    par_partie = {p.get("id"): p for p in chap.get("parties") or []}
    vues_sections, vus_elements, a_reprendre, creees = set(), set(), {}, []
    modele = _modele_tirage(chap)
    pris = set(anciennes)
    nouvelles_parties, renvois = [], {}                 # approfondissements créés dans la page (« cle » provisoire)
    for pp in plan.get("parties") or []:
        if pp.get("id") is None and pp.get("cle"):
            t = " ".join(str(pp.get("titre") or "").split())
            if not t:
                raise ValueError("un approfondissement sans titre")
            pris_p = {x.get("id") for x in chap.get("parties") or []} | {x["id"] for x in nouvelles_parties}
            ident = C.ident_section(t, pris_p)
            neuve = {"id": ident, "titre": t, "type": "annexe", "sections": []}
            nouvelles_parties.append(neuve)
            par_partie[ident] = neuve
            renvois[pp["cle"]] = ident
            pp["id"] = ident
    for pp in plan.get("parties") or []:
        for sp in pp.get("sections") or []:
            sp["annexes"] = [renvois.get(a, a) if isinstance(a, str) else a for a in sp.get("annexes") or []]
    vues_parties = {pp.get("id") for pp in plan.get("parties") or []}
    for pp in plan.get("parties") or []:
        p = par_partie.get(pp.get("id"))
        if p is None:
            raise ValueError(f"partie inconnue : {pp.get('id')}")
        if pp.get("titre") and p.get("type") in ("annexe", "exercice"):   # titre d'un approfondissement ou d'un exercice
            t = " ".join(str(pp["titre"]).split())
            if isinstance(p.get("titre"), dict):
                if t != _texte(p["titre"], langue):
                    p["titre"] = {**p["titre"], langue: t}
            else:
                p["titre"] = t
        if p.get("type") == "exercice":
            continue
        nouvelles = []
        for sp in pp.get("sections") or []:
            sid_sec = sp.get("id")
            if sid_sec in anciennes:
                if sid_sec in vues_sections:
                    raise ValueError(f"section {sid_sec} en double")
                s = {k: v for k, v in anciennes[sid_sec].items()}
            else:
                sid_sec = _nouvel_id(pris)
                s = {"id": sid_sec}
                creees.append(sid_sec)
                if modele and not sp.get("questions"):     # tirage prévu, sur l'étiquette de la nouvelle section
                    sp["questions"] = [{"banque": modele["banque"], "etiquette": f"cap-{modele['module']}-{sid_sec}",
                                        "nombre": modele["nombre"]}]
            vues_sections.add(sid_sec)
            titre = " ".join(str(sp.get("titre") or "").split())
            if not titre:
                raise ValueError("une section sans titre")
            if isinstance(s.get("titre"), dict):           # titre traduit : seule la langue source change
                if titre != _texte(s["titre"], langue):
                    s["titre"] = {**s["titre"], langue: titre}
            else:
                s["titre"] = titre
            ex, pas = [], []
            for el in sp.get("elements") or []:
                if el.get("type") == "diapo":
                    cle = (el.get("fichier"), el.get("sid"))
                    if cle[0] not in connus:
                        raise ValueError(f"diaporama inconnu : {cle[0]}")
                    if cle in vus_elements:
                        raise ValueError(f"diapositive {el.get('n')} de {cle[0]} placée deux fois")
                    vus_elements.add(cle)
                    ex.append({"fichier": cle[0], "diapos": [int(el.get("n") or 0)], "sids": [cle[1]]})
                    if cle in par_cle:
                        pas.append(par_cle[cle])
                    else:
                        a_reprendre[cle[0]] = a_reprendre.get(cle[0], 0) + 1
                elif el.get("type") == "autre" and el.get("pas") in autres:
                    pas.append(autres[el["pas"]])
            notes = {e.get("fichier"): e.get("chemin") for e in L.extraits(anciennes.get(sp.get("id"), {})) if e.get("chemin")}
            notes.update({x["fichier"]: x.get("chemin") for x in chap["diaporamas"] if x.get("chemin")})
            for e in ex:
                if notes.get(e["fichier"]):
                    e["chemin"] = notes[e["fichier"]]
            src = {k: v for k, v in (s.get("source") or {}).items() if k not in ("duree_s",)}
            diapos = [q for q in pas if (q.get("source") or {}).get("type") == "pptx"]
            if diapos and len(diapos) == len(ex):          # durée recalculée comme à la reprise (toutes les diapositives reprises)
                src["duree_s"] = L.duree_diapos(diapos, chap)
            s["source"] = src
            L.poser_extraits(s, ex)
            if not s["source"].get("extraits"):
                s["source"].pop("extraits", None)
            if not s["source"]:
                s.pop("source")
            s["pas"] = pas
            if not pas:
                s.pop("pas", None)
            for k in ("questions", "annexes"):
                if sp.get(k):
                    s[k] = _propre(sp[k]) if k == "questions" else sp[k]
                else:
                    s.pop(k, None)
            nouvelles.append(F.ordonner(s, F.ORDRE_SECTION))
        p["sections"] = nouvelles
    retirees_p = [p for p in chap.get("parties") or [] if p.get("type") == "annexe" and p.get("id") not in vues_parties]
    for p in retirees_p:
        if p.get("sections") and any(s.get("id") not in vues_sections for s in p["sections"]):
            raise ValueError(f"l'approfondissement {_texte(p.get('titre'), langue)} a encore des sections : les déplacer avant de le supprimer")
    if retirees_p:
        ids_r = {p.get("id") for p in retirees_p}
        chap["parties"] = [p for p in chap["parties"] if p.get("id") not in ids_r]
        for p in chap["parties"]:
            for s in p.get("sections") or []:
                if s.get("annexes"):
                    s["annexes"] = [a for a in s["annexes"] if a not in ids_r] or None
                    if not s["annexes"]:
                        s.pop("annexes")
    chap["parties"] = (chap.get("parties") or []) + nouvelles_parties
    connues_p = {p.get("id") for p in chap["parties"]}
    for p in chap["parties"]:                           # un appel vers une partie qui n'existe pas : refusé
        for s in p.get("sections") or []:
            for a in s.get("annexes") or []:
                if isinstance(a, str) and a not in connues_p:
                    raise ValueError(f"la section {_texte(s.get('titre'), langue)} appelle une partie inconnue : {a}")
    perdues = [i for i, s in anciennes.items() if i not in vues_sections
               and not any(p.get("type") == "exercice" and s in (p.get("sections") or []) for p in chap.get("parties") or [])]
    for i in perdues:
        if anciennes[i].get("questions") or anciennes[i].get("annexes"):
            raise ValueError(f"la section {_texte(anciennes[i].get('titre'), langue)} a des questions ou des exercices : "
                             "les déplacer avant de la supprimer")
    retirees = sum(1 for k in par_cle if k not in vus_elements)
    (d / "sauvegardes").mkdir(exist_ok=True)
    shutil.copy2(y, d / "sauvegardes" / f"chapitre_{time.strftime('%Y%m%d_%H%M%S')}.yaml")
    F.ecrire(chap, y)
    msg = f"Plan enregistré : {len(vues_sections)} section(s)"
    if retirees:
        msg += f" ; {retirees} diapositive(s) retirée(s) du plan (leurs pas sont dans la copie du chapitre, sauvegardes/)"
    for i in creees:
        if modele:
            msg += f" ; nouvelle section {i} : ses questions de fin de section sont celles étiquetées cap-{modele['module']}-{i} (et {modele['module']}-{i})"
    if a_reprendre:
        msg += " ; à reprendre : " + ", ".join(f"{n} diapositive(s) de {f}" for f, n in a_reprendre.items())
        msg += " (numéros à copier sous chaque diaporama, à gauche)"
    return {"ok": True, "message": msg, "a_reprendre": a_reprendre, "version": str(y.stat().st_mtime_ns)}


def ajouter_diaporama(nom: str, chemin: str) -> dict:
    """Ajoute un diaporama aux sources de la capsule (aucune diapositive prise)."""
    _, L, _ = _modules()
    f = Path(chemin or "")
    if f.suffix.lower() != ".pptx" or not f.is_file():
        raise ValueError("diaporama introuvable : choisissez un fichier .pptx")
    try:
        r = L.ajouter_diaporama(C.dossier(nom) / "chapitre.yaml", f)
    except SystemExit as e:
        raise ValueError(str(e))
    connus = C.reglages().get("diaporamas") or {}
    connus[f.name] = str(f)
    C.garder_reglage("diaporamas", connus)
    return {"ok": True, "message": f"« {r['fichier']} » ajouté ({r['diapos']} diapositives) : glissez ses diapositives dans le plan."}


def retirer_diaporama(nom: str, fichier: str) -> dict:
    """Retire un diaporama des sources de la capsule, s'il ne fournit plus aucune diapositive au plan."""
    F, L, _ = _modules()
    d = C.dossier(nom)
    y = d / "chapitre.yaml"
    chap = F.lire(y)
    L.diaporamas(chap)
    if not any(x["fichier"] == fichier for x in chap["diaporamas"]):
        raise ValueError(f"« {fichier} » n'est pas une source de la capsule")
    for p in chap.get("parties") or []:
        for s in p.get("sections") or []:
            if any(e.get("fichier") == fichier for e in L.extraits(s)):
                raise ValueError(f"« {fichier} » fournit encore des diapositives au plan ({_texte(s.get('titre'), 'fr')}) : "
                                 "retirez-les du plan et enregistrez d'abord")
    chap["diaporamas"] = [x for x in chap["diaporamas"] if x["fichier"] != fichier]
    (d / "sauvegardes").mkdir(exist_ok=True)
    shutil.copy2(y, d / "sauvegardes" / f"chapitre_{time.strftime('%Y%m%d_%H%M%S')}.yaml")
    F.ecrire(chap, y)
    return {"ok": True, "message": f"« {fichier} » n'est plus une source de la capsule (le fichier lui-même n'est pas touché)."}


def media(nom: str, rel: str) -> Path | None:
    """Fichier d'image d'une capsule (vignettes), seulement sous ``images/``."""
    d = C.dossier(nom).resolve()
    f = (d / rel).resolve()
    if (d / "images").resolve() in f.parents and f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and f.is_file():
        return f
    return None
