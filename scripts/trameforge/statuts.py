"""TrameForge — statuts d'une version : la règle qui déduit le statut d'un module de celui de ses notions.

Commune à l'import de la carte (``import_carte.py``) et à la lecture des versions dérivées (``trame.py``), pour
qu'une version calculée et une version importée donnent le même résultat.

Licence : GPL v3.
"""
from __future__ import annotations

from collections import Counter, OrderedDict

# Les huit statuts de la carte (onglet « Options des listes déroulantes », colonne A), dans l'ordre de la carte.
STATUTS = ["cours", "TD", "autonomie programmée", "autonomie libre, exigible", "autonomie libre, non exigible",
           "évoqué", "survolé", "impasse"]


def section_de(ref: str) -> str:
    """V.3.5 → V.3 ; II.3 → II.3 ; Annexe I → Annexe I."""
    if ref.startswith("Annexe") or ref.startswith("H."):
        return ref
    parts = ref.split(".")
    return ".".join(parts[:2])


def statut_module(refs: list, st: dict):
    """Statut principal d'un module et exceptions (``sauf``), d'après le statut des sections qu'il cite."""
    vus = OrderedDict((ref, st.get(section_de(ref))) for ref in refs)
    remplis = [s for s in vus.values() if s]
    if not remplis:
        return None, None
    c = Counter(remplis)
    # à égalité, le statut le plus « présent » l'emporte (ordre de la carte : cours avant impasse)
    principal = sorted(c, key=lambda k: (-c[k], STATUTS.index(k) if k in STATUTS else 99))[0]
    if len(c) == 1 and len(remplis) == len(vus):
        return principal, None
    return principal, OrderedDict((ref, s or "vide") for ref, s in vus.items() if s != principal)
