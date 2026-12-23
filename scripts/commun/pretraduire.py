"""Première traduction automatique dans les relecteurs d'exercices et de quiz (bouton « Traduire les textes vides »).

Le moteur est celui des capsules (Argos, hors ligne : :mod:`traduction`). La page demande un lot après l'autre ; chaque lot
est enregistré, on peut donc arrêter à tout moment. Seuls les textes vides sont remplis, et ils restent « à relire ». Une
phrase déjà traduite ailleurs dans le fichier est reprise (:mod:`coherence`) au lieu d'être renvoyée au moteur.

Formules, expressions ``{=…}``, balises et symboles sont protégés ; un texte dont une formule n'a pas survécu au moteur
reste vide, à traduire à la main.
Licence : GPL v3.
"""
from __future__ import annotations

import re

import coherence as COH
import traduction as TR

_P = (r"(?:\{=[^{}]*\}|\\\(.*?\\\)|\\\[.*?\\\]|\$\$.*?\$\$|\$[^$\n]+\$|</?[a-zA-Z\d][^<>]*>"
      r"|[⊗∧∑·ᵢⱼₖₗᵗᵉ₀₁₂₃λθαβγδσΩ]+)")
PROTEGE = re.compile(rf"{_P}(?:\s*{_P})*", re.S)             # morceaux qui se suivent : un seul jeton
LOT = 10


def a_traduire(e: dict) -> bool:
    """Vrai pour un texte vide qui contient des mots."""
    return not (e.get("cible") or "").strip() and bool(re.search(r"[^\W\d_]", PROTEGE.sub("", str(e.get("source") or ""))))


def _moteur(textes: list[str], langue: str) -> list[str]:
    """Textes traduits par Argos ; vide si une formule a été perdue. Les espaces du début et de la fin sont gardées."""
    masques = []
    for t in textes:
        morceaux: list[str] = []

        def jeton(m):
            morceaux.append(m.group(0))
            return f"ZQ{len(morceaux) - 1}Z"
        masques.append((PROTEGE.sub(jeton, t.strip()), morceaux))
    out = []
    for t, brut, (_, morceaux) in zip(textes, TR._argos([m[0] for m in masques], "fr", langue), masques):
        r = TR._demasquer(brut.strip(), morceaux)
        if not r or re.search(r"ZQ\s*\d+\s*Z", r, re.I):     # jeton perdu ou répété
            out.append("")
        else:
            out.append(t[:len(t) - len(t.lstrip())] + r + t[len(t.rstrip()):])
    return out


def lot(elements: list[dict], langue: str, sautes=()) -> dict:
    """Traduit les prochains textes vides de ``elements`` (``{cle, source, cible, relu}``), sauf ``sautes``.

    Renvoie ``{ok, cibles: {clé: traduction}, perdus: [clés], reste}`` ou ``{ok: False, message}`` ; n'écrit rien."""
    sautes = set(sautes or ())
    vides = [e for e in elements if e["cle"] not in sautes and a_traduire(e)]
    connus, cibles, seuls = COH.memoire(elements), {}, []
    for e in vides:
        s = str(e["source"])
        t = COH.composer(s, connus, langue)
        if t:
            cibles[e["cle"]] = t
        elif len(seuls) < LOT:
            seuls.append(e)
    uniques = list(dict.fromkeys(str(e["source"]) for e in seuls))
    try:
        trad = dict(zip(uniques, _moteur(uniques, langue))) if uniques else {}
    except SystemExit as e:                                  # Argos absent, ou modèle de langue introuvable
        return {"ok": False, "message": str(e)}
    perdus = []
    for e in seuls:
        if trad[str(e["source"])]:
            cibles[e["cle"]] = trad[str(e["source"])]
        else:
            perdus.append(e["cle"])
    return {"ok": True, "cibles": cibles, "perdus": perdus, "reste": len(vides) - len(cibles) - len(perdus)}
