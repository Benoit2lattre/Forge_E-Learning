"""TrameForge — commencer la trame d'un cours sans classeur, puis écrire ses cadres et ses versions vides.

``trame/cadres.yaml`` décrit chaque enseignement : école, séances, volumes, crédits. Une version (``versions/<id>.yaml``)
suit un cadre. Elle naît vide ; ses modules y entrent un par un dans « Préparer un choix ». Rien de ce qui existe n'est
remplacé par une création.

Licence : GPL v3.
"""
from __future__ import annotations

import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decisions as DE  # noqa: E402
from statuts import STATUTS  # noqa: E402

TEXTES = ("ecole", "poly", "avant", "apres", "remarques")
NOMBRES = {"seances": "nombre de séances", "cours_par_seance_h": "heures de cours par séance",
           "td_par_seance_h": "heures de TD par séance", "examens_h": "heures d'examen",
           "hanp_officielles_h": "travail personnel déclaré", "hanp_estimees_h": "travail personnel estimé", "ects": "crédits"}
# une évaluation, et l'endroit où son temps compte
EVALUATIONS = ("quiz", "devoir sur table", "bureau d'étude", "projet", "devoir à la maison", "contrôle continu")
COMPTE = ("examens", "travail personnel", "séances")
FAIT_FOI = "Ce fichier fait foi ; la page « Trame du cours » le lit et l'écrit."
ENTETES = {"fonds": f"# Le fonds du cours : notions, modules, objectifs. {FAIT_FOI}\n",
           "cadres": f"# Les cadres du cours : école, volumes, crédits. {FAIT_FOI}\n",
           "version": "# Ce fichier fait foi pour cette version. La page « Trame du cours » le lit et l'écrit ; "
                      "tu peux aussi le modifier à la main.\n"}


def _ligne(t) -> str:
    return re.sub(r"\s+", " ", str(t if t is not None else "")).strip()


def identifiant(nom: str) -> str:
    t = unicodedata.normalize("NFKD", _ligne(nom)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")


def _nombre(cle: str, x):
    t = _ligne(x).replace(",", ".")
    if not t:
        return None
    if not re.fullmatch(r"\d{1,4}(\.\d+)?", t):
        raise ValueError(f"{NOMBRES.get(cle, cle).capitalize()} : « {_ligne(x)} » n'est pas un nombre")
    return _rond(float(t))


def _rond(x):
    x = round(x, 2)
    return int(x) if x == int(x) else x


def _totaux(c: dict):
    """Ce qui se calcule : volumes, charge, heures par crédit. Un total déjà écrit reste si ses termes sont inconnus."""
    if c.get("programme"):
        c["seances"] = len(c["programme"])
        c["volume_seances_h"] = _rond(sum(s.get(k) or 0 for s in c["programme"] for k in ("cours_h", "td_h")))
    elif all(c.get(k) is not None for k in ("seances", "cours_par_seance_h", "td_par_seance_h")):
        c["volume_seances_h"] = _rond(c["seances"] * (c["cours_par_seance_h"] + c["td_par_seance_h"]))
    temps = {k: _rond(sum((x.get("nombre") or 1) * x["duree_h"] for x in c.get("evaluations") or [] if x["compte"] == k and x.get("duree_h")))
             for k in COMPTE}
    if temps["examens"]:                                 # sinon, les heures d'examen écrites à la main restent
        c["examens_h"] = temps["examens"]
    c.pop("devoirs_h", None)
    if temps["travail personnel"]:
        c["devoirs_h"] = temps["travail personnel"]
    if c.get("volume_seances_h") is not None:
        c["volume_total_h"] = _rond(c["volume_seances_h"] + (c.get("examens_h") or 0))
    if c.get("volume_total_h") is not None and c.get("hanp_estimees_h") is not None:
        c["charge_h"] = _rond(c["volume_total_h"] + c["hanp_estimees_h"] + (c.get("devoirs_h") or 0))
        c["ecart_hanp_h"] = _rond(c["hanp_estimees_h"] + (c.get("devoirs_h") or 0) - (c.get("hanp_officielles_h") or 0))
        if c.get("ects"):
            c["heures_par_credit"] = _rond(c["charge_h"] / c["ects"])


def lire(d: Path) -> dict:
    x = DE.lire(d / "cadres.yaml") or {}
    x["cadres"] = x.get("cadres") or []
    return x


def _programme(l) -> list:
    """Les séances une par une, quand elles ne se ressemblent pas."""
    s = []
    for i, x in enumerate(l or [], 1):
        y = {"cours_h": _nombre(f"cours magistral de la séance {i}", x.get("cours_h")) or 0,
             "td_h": _nombre(f"travaux dirigés de la séance {i}", x.get("td_h")) or 0}
        s.append({**y, **({"contenu": t} if (t := _ligne(x.get("contenu"))) else {})})
    return s


def _evaluations(l) -> list:
    s = []
    for i, x in enumerate(l or [], 1):
        if x.get("sorte") not in EVALUATIONS or x.get("compte") not in COMPTE:
            raise ValueError(f"évaluation {i} : choisis sa sorte, et où son temps compte")
        nombre = _nombre(f"nombre de l'évaluation {i}", x.get("nombre"))
        if nombre is not None and (nombre != int(nombre) or not nombre):
            raise ValueError(f"évaluation {i} : le nombre est un entier, 1 au moins")
        y = {"sorte": x["sorte"], "nom": _ligne(x.get("nom")) or None, "nombre": nombre or 1,
             "duree_h": _nombre(f"durée de l'évaluation {i}", x.get("duree_h")),
             "poids": _nombre(f"part de la note de l'évaluation {i}", x.get("poids")), "compte": x["compte"]}
        s.append({k: v for k, v in y.items() if v is not None})
    return s


def _preparer(x: dict, p: dict) -> dict:
    """Crée ou modifie un cadre dans la liste, sans l'écrire."""
    nom, ident = _ligne(p.get("nom")), p.get("id") or None
    if not identifiant(nom):
        raise ValueError("donne un nom au cadre")
    if any(identifiant(c.get("nom") or c["id"]) == identifiant(nom) for c in x["cadres"] if c["id"] != ident):
        raise ValueError(f"le cadre « {nom} » existe déjà")
    if ident:
        c = next((c for c in x["cadres"] if c["id"] == ident), None)
        if c is None:
            raise ValueError(f"cadre inconnu : « {ident} »")
    else:
        ident = identifiant(nom)
        if any(c["id"] == ident for c in x["cadres"]):
            raise ValueError(f"l'identifiant « {ident} » est déjà pris par un autre cadre")
        c = {"id": ident}
        x["cadres"].append(c)
    compte = (*NOMBRES, "programme", "evaluations")
    avant = {k: c.get(k) for k in compte}
    c["nom"] = nom
    for k in (*TEXTES, *NOMBRES):
        if k in p:
            v = _nombre(k, p[k]) if k in NOMBRES else _ligne(p[k]) or None
            if v is None:
                c.pop(k, None)
            else:
                c[k] = v
    for k, lire_l in (("programme", _programme), ("evaluations", _evaluations)):
        if k in p:
            c.pop(k, None)
            if l := lire_l(p[k]):
                c[k] = l
    if c.get("programme"):                               # les durées communes ne disent plus rien
        for k in ("cours_par_seance_h", "td_par_seance_h"):
            c.pop(k, None)
    if {k: c.get(k) for k in compte} != avant:
        _totaux(c)
    return c


def cadre(d: Path, p: dict) -> dict:
    x = lire(d)
    c = _preparer(x, p)
    DE.ecrire(d / "cadres.yaml", x)
    return {"id": c["id"]}


def _version(d: Path, p: dict, cadres: list) -> tuple[Path, dict]:
    titre, facon = _ligne(p.get("titre")), p.get("facon") or None
    vid = identifiant(titre)
    if not vid:
        raise ValueError("donne un nom à la version")
    if facon and facon not in DE.FACONS:
        raise ValueError(f"façon de faire inconnue : « {facon} »")
    if p.get("cadre") not in {c["id"] for c in cadres}:
        raise ValueError("choisis le cadre de cette version")
    _libre(d, titre)
    f = d / "versions" / f"{vid}.yaml"
    if f.exists():
        raise ValueError(f"une version a déjà l'identifiant « {vid} » : choisis un autre nom")
    return f, {"format": "forge-version/2", "id": vid, "cadre": p["cadre"], "titre": titre, "facon": facon,
               "modules": [], "notions": {}}


def _libre(d: Path, titre: str, sauf: str | None = None):
    for f in (d / "versions").glob("*.yaml"):
        v = DE.lire(f) or {}
        if v.get("id") != sauf and identifiant(v.get("titre") or "") == identifiant(titre):
            raise ValueError(f"la version « {titre} » existe déjà")


def _neuf(f: Path, entete: str, x: dict):
    f.parent.mkdir(parents=True, exist_ok=True)
    with open(f, "x", encoding="utf-8") as h:            # « x » : refuse d'écrire sur un fichier qui existe
        h.write(entete + DE.texte(x))


def version_vide(d: Path, p: dict) -> dict:
    """Une version sans aucun module : elle ne part d'aucune autre."""
    f, v = _version(d, p, lire(d)["cadres"])
    _neuf(f, ENTETES["version"], v)
    return {"id": v["id"]}


def renommer(d: Path, vid: str, titre: str) -> dict:
    """Change le nom affiché d'une version. Son identifiant, cité ailleurs, ne change pas."""
    titre = _ligne(titre)
    if not identifiant(titre):
        raise ValueError("donne un nom à la version")
    _libre(d, titre, vid)
    DE.renommer(d, vid, titre)
    return {"id": vid}


def commencer(d: Path, p: dict) -> dict:
    """Écrit une trame vide dans ``d`` : un fonds sans module, un cadre et une première version. Tout est vérifié avant
    d'écrire ; une trame qui existe, même incomplète, n'est jamais touchée."""
    if d.exists() and any(d.iterdir()):
        raise ValueError(f"le dossier {d.name}/ de ce cours contient déjà des fichiers : rien n'est remplacé")
    source, c = _ligne(p.get("source")), p.get("cadre") or {}
    if not identifiant(p.get("titre")):
        raise ValueError("donne un nom à la première version")
    x = {"format": "forge-cadres/1", "cadres": []}
    c = _preparer(x, {**c, "id": None, "nom": _ligne(c.get("nom")) or p.get("titre")})
    f, v = _version(d, {**p, "cadre": c["id"]}, x["cadres"])
    fonds = {"format": "forge-fonds/2",
             **({"sources": [{"id": identifiant(source)[:40], "titre": source, "role": "source principale"}]} if source else {}),
             "statuts": list(STATUTS), "notions": [],
             "modules": [{"id": "histoire", "num": None, "titre": "Fil historique", "notions": [], "objectifs": []}],
             "historique": [{"le": date.today().isoformat(), "note": "trame commencée vide, dans la page « Trame du cours »"}]}
    _neuf(f, ENTETES["version"], v)
    _neuf(d / "cadres.yaml", ENTETES["cadres"], x)
    _neuf(d / "fonds.yaml", ENTETES["fonds"], fonds)     # en dernier : c'est lui qui dit que la trame existe
    return {"id": v["id"]}
