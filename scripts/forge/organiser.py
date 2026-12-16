"""AtelierForge — organiser une capsule : ses diaporamas (sources) et son plan (parties, sections, diapositives).

Page ``/organiser?capsule=<nom>`` de l'atelier (``organiser.html``). À gauche, les diaporamas de la capsule et leurs
diapositives (vignette si la diapositive est déjà reprise, sinon titre et début des notes) ; à droite, le plan. On y
ajoute un diaporama, on insère, déplace ou retire des diapositives, on coupe une section là où le propos change, on
réunit deux sections, on en crée, on renomme, on déplace les questions et les exercices d'une section à l'autre.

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
    sources, lus = [], {}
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
                    "image": _image(d, q) if q else None, "pas": (q or {}).get("id"),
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
                                     "image": _image(d, q) if q else None, "pas": (q or {}).get("id"),
                                     "absente": bool(lus.get(ex["fichier"])) and sid not in lus[ex["fichier"]]})
            for q in s.get("pas") or []:
                if (q.get("source") or {}).get("type") != "pptx":
                    elements.append({"type": "autre", "pas": q.get("id"), "titre": _texte((q.get("source") or {}).get("titre"), langue)
                                     or (q.get("source") or {}).get("type") or "pas", "notes": _court(_texte(q.get("narration"), langue)),
                                     "duree_s": q.get("duree_s"), "image": _image(d, q)})
            secs.append({"id": s.get("id"), "nom": N[("section", p.get("id"), s.get("id"))], "titre": _texte(s.get("titre"), langue),
                         "questions": s.get("questions") or [], "annexes": s.get("annexes") or [], "elements": elements})
        parties.append({"id": p.get("id"), "lettre": N[("partie", p.get("id"))], "titre": _texte(p.get("titre"), langue),
                        "type": p.get("type") or "tronc", "modifiable": modifiable, "sections": secs})
    return {"ok": True, "capsule": nom, "titre": _texte(chap.get("titre"), langue), "langue": langue,
            "sources": sources, "parties": parties, "media": f"/capsule-media/{nom}/"}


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
    chap = F.lire(y)
    langue = (chap.get("langues") or {}).get("source") or "fr"
    L.diaporamas(chap)
    anciennes = {s.get("id"): s for p in chap.get("parties") or [] for s in p.get("sections") or []}
    tous = [q for s in anciennes.values() for q in s.get("pas") or []]
    par_cle = {(q["source"].get("fichier"), q["source"].get("sid")): q for q in tous if (q.get("source") or {}).get("type") == "pptx"}
    autres = {q.get("id"): q for q in tous if (q.get("source") or {}).get("type") != "pptx"}
    connus = {x["fichier"] for x in chap["diaporamas"]}
    par_partie = {p.get("id"): p for p in chap.get("parties") or []}
    vues_sections, vus_elements, a_reprendre = set(), set(), {}
    pris = set(anciennes)
    for pp in plan.get("parties") or []:
        p = par_partie.get(pp.get("id"))
        if p is None:
            raise ValueError(f"partie inconnue : {pp.get('id')}")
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
            src = {k: v for k, v in (s.get("source") or {}).items() if k not in ("duree_s",)}   # durée : recalculée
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
                    s[k] = sp[k]
                else:
                    s.pop(k, None)
            nouvelles.append(F.ordonner(s, F.ORDRE_SECTION))
        p["sections"] = nouvelles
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
    if a_reprendre:
        msg += " ; à reprendre : " + ", ".join(f"{n} diapositive(s) de {f}" for f, n in a_reprendre.items())
    return {"ok": True, "message": msg, "a_reprendre": a_reprendre}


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


def media(nom: str, rel: str) -> Path | None:
    """Fichier d'image d'une capsule (vignettes), seulement sous ``images/``."""
    d = C.dossier(nom).resolve()
    f = (d / rel).resolve()
    if (d / "images").resolve() in f.parents and f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and f.is_file():
        return f
    return None
