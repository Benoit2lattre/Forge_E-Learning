"""TrameForge — statuts d'une version : la règle qui déduit le statut d'un module de celui de ses notions.

Commune à l'import de la carte (``import_carte.py``) et à la lecture des versions dérivées (``trame.py``), pour
qu'une version calculée et une version importée donnent le même résultat.

Licence : GPL v3.
"""
from __future__ import annotations

from collections import Counter, OrderedDict

# Les huit statuts de la carte (onglet « Options des listes déroulantes », colonne A), dans l'ordre de la carte.
STATUTS = ["cours magistral", "TD", "autonomie programmée", "autonomie libre, exigible", "autonomie libre, non exigible",
           "évoqué", "survolé", "impasse"]


def section_de(ref: str) -> str:
    """V.3.5 → V.3 ; II.3 → II.3 ; Annexe I → Annexe I."""
    if ref.startswith("Annexe") or ref.startswith("H."):
        return ref
    parts = ref.split(".")
    return ".".join(parts[:2])


def statut_de(ref: str, st: dict):
    """Statut d'une section, ou d'une sous-section : le sien si la version lui en donne un, sinon celui de sa section."""
    return st.get(ref) or st.get(section_de(ref))


def statut_vu(e: dict, ref: str):
    """Statut d'une notion dans un module (``e`` : ce que la version dit de ce module) : l'exception, sinon le module."""
    sauf = e.get("sauf") or {}
    s = sauf.get(ref) or sauf.get(section_de(ref)) or e.get("statut")
    return None if s == "vide" else s


def statut_part(section: str, refs: list, st: dict):
    """Statut d'une section vue par un module qui n'en cite que des sous-sections : le leur, si elles ont toutes le même."""
    vus = {statut_de(r, st) for r in refs if section_de(r) == section}
    return vus.pop() if len(vus) == 1 else st.get(section)


def statut_module(refs: list, st: dict):
    """Statut principal d'un module et exceptions (``sauf``), d'après le statut des sections ou sous-sections qu'il cite."""
    vus = OrderedDict((ref, statut_de(ref, st)) for ref in refs)
    remplis = [s for s in vus.values() if s]
    if not remplis:
        return None, None
    c = Counter(remplis)
    # à égalité, le statut le plus « présent » l'emporte (ordre de la liste)
    principal = sorted(c, key=lambda k: (-c[k], STATUTS.index(k) if k in STATUTS else 99))[0]
    if len(c) == 1 and len(remplis) == len(vus):
        return principal, None
    return principal, OrderedDict((ref, s or "vide") for ref, s in vus.items() if s != principal)
