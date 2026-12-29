"""TrameForge — statuts d'une version : la règle qui déduit le statut d'un module de celui de ses notions.

Commune à l'import de la carte (``import_carte.py``) et à la lecture des versions dérivées (``trame.py``), pour
qu'une version calculée et une version importée donnent le même résultat.

Licence : GPL v3.
"""
from __future__ import annotations

import json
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


# --- les quatre questions -----------------------------------------------------------------------------------------
# Un statut répond d'un seul mot à quatre questions. Il peut aussi être écrit en toutes lettres dans une version :
#   statut: {profondeur: travaillé, cours magistral: autonomie libre, travaux dirigés: présentiel, exigible: non}
# Une réponse absente est « à compléter » : elle n'est jamais devinée. Le nom court (la liste STATUTS) en est déduit ;
# c'est lui qui donne la couleur, et c'est à lui que le reste du code compare un statut.

PROFONDEURS = ("travaillé", "survolé", "évoqué", "impasse")
SEANCES = ("cours magistral", "travaux dirigés", "travaux pratiques")
ENCADREMENTS = ("présentiel", "autonomie programmée", "autonomie libre", "rien")
AUTONOMIE = "autonomie"          # ancien statut d'autonomie dont on ne sait pas encore quelle séance elle remplace
CLES = ("profondeur", *SEANCES, AUTONOMIE, "exigible")
OUI_NON = {True: "oui", False: "non"}


def _ranger(x: dict) -> dict:
    """Réponses vérifiées, dans l'ordre des questions ; ce qu'une réponse rend inutile est retiré."""
    x = {k: OUI_NON.get(v, v) for k, v in x.items() if v not in (None, "")}
    permis = {"profondeur": PROFONDEURS, "exigible": ("oui", "non"), AUTONOMIE: ENCADREMENTS[1:3],
              **{s: ENCADREMENTS for s in SEANCES}}
    for k, v in x.items():
        if k not in permis:
            raise ValueError(f"question inconnue : « {k} » ; les questions sont : {', '.join(CLES)}")
        if v not in permis[k]:
            raise ValueError(f"« {v} » n'est pas une réponse pour « {k} » ; les réponses sont : {', '.join(permis[k])}")
    if "profondeur" not in x:
        raise ValueError("il manque la profondeur : " + ", ".join(PROFONDEURS))
    if x["profondeur"] == "impasse":
        return {"profondeur": "impasse"}
    if x["profondeur"] == "évoqué":
        x["exigible"] = "non"
    if any(x.get(s) in ENCADREMENTS[1:3] for s in SEANCES) or "cours magistral" in x:
        x.pop(AUTONOMIE, None)
    return {k: x[k] for k in CLES if k in x}


def nom_court(x: dict) -> str:
    """Le statut, en un mot, que donnent les réponses : celui de la première rencontre avec la notion."""
    if x["profondeur"] != "travaillé":
        return x["profondeur"]
    premier = next((x[k] for k in ("cours magistral", AUTONOMIE, "travaux dirigés", "travaux pratiques")
                    if x.get(k) not in (None, "rien")), None)
    if premier is None:
        raise ValueError("un module travaillé l'est quelque part : en cours magistral, en travaux dirigés ou en autonomie")
    if premier == "présentiel":
        return "cours magistral" if x.get("cours magistral") == "présentiel" else "TD"
    if premier == "autonomie programmée":
        return premier
    return "autonomie libre, non exigible" if x.get("exigible") == "non" else "autonomie libre, exigible"


class Statut(str):
    """Un nom court, et les réponses écrites (``reponses``, ou None : ancien statut d'un seul mot).

    Comparé à un mot, il se comporte comme ce mot ; comparé à un autre statut, les réponses comptent."""

    def __new__(cls, nom, reponses=None):
        s = super().__new__(cls, nom)
        s.reponses = reponses
        return s

    def __eq__(self, autre):
        if isinstance(autre, Statut):
            return str.__eq__(self, autre) and self.reponses == autre.reponses
        return str.__eq__(self, autre)

    def __ne__(self, autre):
        return not self == autre

    __hash__ = str.__hash__

    def __deepcopy__(self, memo):
        return self

    __copy__ = lambda self: self  # noqa: E731


def lire_statut(x):
    """Un statut écrit d'un mot, en réponses, ou envoyé par la page (réponses en JSON) → Statut."""
    if x is None or x == "vide" or isinstance(x, Statut):
        return x
    if isinstance(x, str) and x.startswith("{"):
        x = json.loads(x)
    if isinstance(x, dict):
        r = _ranger(x)
        return Statut(nom_court(r), r)
    return Statut(x)


def clair(x):
    """L'inverse, pour écrire dans un fichier : un mot, ou les réponses."""
    if isinstance(x, Statut):
        return dict(x.reponses) if x.reponses else str(x)
    if isinstance(x, dict):
        return {k: clair(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clair(v) for v in x]
    return x


def code(x):
    """Pour la page : un mot, ou les réponses en JSON, toujours dans le même ordre."""
    if isinstance(x, Statut):
        return json.dumps(x.reponses, ensure_ascii=False, separators=(",", ":")) if x.reponses else str(x)
    if isinstance(x, dict):
        return {k: code(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [code(v) for v in x]
    return x


def convertir(v: dict) -> dict:
    """Les statuts d'une version lue dans son fichier deviennent des ``Statut`` ; le reste n'est pas touché."""
    def aller(x):
        if isinstance(x, list):
            return [aller(y) for y in x]
        if not isinstance(x, dict):
            return x
        return {k: lire_statut(y) if k in ("statut", "vers", "de") else
                {r: lire_statut(s) for r, s in y.items()} if k in ("sauf", "notions") and isinstance(y, dict) else aller(y)
                for k, y in x.items()}
    for k in ("modules", "introduction", "changements", "decisions", "historique"):
        if v.get(k):
            v[k] = aller(v[k])
    if isinstance(v.get("notions"), dict):
        v["notions"] = {r: lire_statut(s) for r, s in v["notions"].items()}
    return v


def reponses(st, facon: str | None = None) -> dict:
    """Ce qu'un statut répond aux quatre questions ; une clé absente : on ne le sait pas. En classe inversée, l'autonomie
    remplace toujours le cours magistral."""
    if not st or st == "vide":
        return {}
    if getattr(st, "reponses", None):
        return dict(st.reponses)
    if st in ("impasse", "survolé"):
        return {"profondeur": str(st)}
    if st == "évoqué":
        return {"profondeur": "évoqué", "exigible": "non"}
    x = {"profondeur": "travaillé"}
    if st == "cours magistral":
        x["cours magistral"] = "présentiel"
    elif st == "TD":
        x["travaux dirigés"] = "présentiel"
    else:
        x["cours magistral" if facon == "classe inversée" else AUTONOMIE] = str(st).split(",")[0]
    x["exigible"] = "non" if st == "autonomie libre, non exigible" else "oui"
    return {k: x[k] for k in CLES if k in x}


def a_completer(st, facon: str | None = None) -> list:
    """Questions auxquelles un statut ne répond pas. Les travaux pratiques ne sont demandés à personne."""
    x = reponses(st, facon)
    if not x or x["profondeur"] == "impasse":
        return []
    return [k for k in ("cours magistral", "travaux dirigés", "exigible") if k not in x]


def en_lettres(st, facon: str | None = None) -> str:
    x = reponses(st, facon)
    if not x or x["profondeur"] == "impasse":
        return str(st or "")
    return " ; ".join([x["profondeur"], *(f"{k} : {x[k]}" for k in (*SEANCES, AUTONOMIE) if k in x),
                       *({"oui": ["exigible"], "non": ["non exigible"]}.get(x.get("exigible"), []))])


def est_exigible(st) -> bool:
    """D'après la réponse si elle est écrite, sinon d'après le nom du statut."""
    r = getattr(st, "reponses", None) or {}
    if r.get("exigible"):
        return r["exigible"] == "oui"
    return st in ("cours magistral", "TD", "autonomie programmée", "autonomie libre, exigible")
