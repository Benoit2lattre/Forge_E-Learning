"""TrameForge — lire et écrire le fichier d'une version, avec l'historique de ses décisions.

``trame/versions/<id>.yaml`` fait foi pour la version, d'où qu'elle vienne (classeur importé, page, fichier écrit à la main) :

- une version **qui a ses propres statuts** les porte dans ``modules`` et ``notions``. Une décision prise dans la page change
  ces statuts et s'ajoute à ``historique``, avec ce qu'il y avait avant : elle peut donc être annulée. ``decide: true`` marque
  un module dont le statut a été choisi en entier : ses notions ne le font plus changer ;
- une version **dérivée** (``derive_de``) reprend les statuts de sa version de départ et n'écrit que ses changements
  (``changements``). Une décision prise dans la page s'ajoute à ``decisions``, à la fin du fichier ; ce qui précède n'est pas
  réécrit, commentaires compris.

Le reste du fichier (séances, limites, rôles des exercices, ressources…) n'est jamais modifié par ce module.

Licence : GPL v3.
"""
from __future__ import annotations

import copy
import re
import shutil
import time
from pathlib import Path

import yaml

from statuts import Statut, clair, convertir

LECTEUR = getattr(yaml, "CSafeLoader", yaml.SafeLoader)     # la version en C, bien plus rapide quand elle est là
MARQUE = "# --- décisions enregistrées par la page « Trame du cours » (ce qui précède n'est pas réécrit) ---\n"
# trois organisations possibles pour toute une version
FACONS = ("traditionnelle", "semi-autonome", "classe inversée")
# ce qui décrit une version sans être un statut ; une version dérivée dans le même cadre le reprend
AUTOUR = ("limites", "exercices", "seances", "a_rappeler", "fiches", "rappels", "reemploi", "vient_de", "raisons")
_LUS = {}


def lire(f: Path):
    """Un fichier déjà lu et qui n'a pas changé n'est pas relu ; chacun reçoit sa copie."""
    if not f.is_file():
        return None
    e = f.stat()
    marque = (e.st_mtime_ns, e.st_size)
    if _LUS.get(f, (None,))[0] != marque:
        _LUS[f] = (marque, yaml.load(f.read_text(encoding="utf-8"), Loader=LECTEUR))
    return copy.deepcopy(_LUS[f][1])


class _Dumper(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


# un statut s'écrit d'un mot, ou en réponses aux quatre questions
_Dumper.add_representer(Statut, lambda d, s: d.represent_data(clair(s)))


def texte(x) -> str:
    return yaml.dump(x, Dumper=_Dumper, allow_unicode=True, sort_keys=False, width=110)


def _poser(f: Path, contenu: str):
    """Écrit d'un coup, après avoir gardé la version précédente du fichier, datée, dans ``sauvegardes/avant/``."""
    f.parent.mkdir(parents=True, exist_ok=True)
    if f.is_file():
        trame = f.parent.parent if f.parent.name == "versions" else f.parent
        garde = trame / "sauvegardes" / "avant" / f"{f.stem}_{time.strftime('%Y%m%d_%H%M%S')}{f.suffix}"
        garde.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, garde)
    provisoire = f.with_suffix(".tmp")
    provisoire.write_text(contenu, encoding="utf-8")
    provisoire.replace(f)


def ecrire(f: Path, x: dict):
    """Réécrit un fichier en gardant ses lignes de commentaire du début."""
    tete = ""
    if f.is_file():
        for ligne in f.read_text(encoding="utf-8").splitlines(True):
            if not ligne.startswith("#"):
                break
            tete += ligne
    _poser(f, tete + texte(x))


def _fichier(d: Path, vid: str) -> Path:
    f = d / "versions" / f"{vid}.yaml"
    if not re.fullmatch(r"[A-Za-z0-9_-]+", vid or "") or not f.is_file():
        raise ValueError(f"version inconnue : « {vid} »")
    return f


def lire_version(f: Path) -> dict | None:
    v = lire(f)
    return convertir(v) if v else v


def _ecrire_version(d: Path, v: dict):
    f = _fichier(d, v["id"])
    if not v.get("derive_de"):
        return ecrire(f, v)
    debut = f.read_text(encoding="utf-8").split(MARQUE)[0]
    if "decisions" in (yaml.load(debut, Loader=LECTEUR) or {}):        # déplacé ou recopié à la main : tout se réécrit
        return ecrire(f, v)
    l = v.get("decisions")
    _poser(f, debut + ((("" if debut.endswith("\n") else "\n") + MARQUE + texte({"decisions": l})) if l else ""))


def lire_versions(d: Path) -> list:
    """Les versions, prêtes pour ``trame.deriver`` : décisions sur un module entier, et ce qui entoure les statuts."""
    versions = []
    for f in sorted((d / "versions").glob("*.yaml")):
        try:
            v = lire_version(f)
        except ValueError as e:
            raise ValueError(f"versions/{f.name} : {e}") from None
        if not v:
            continue
        v["complements"] = {k: v[k] for k in AUTOUR if v.get(k)}
        if not v["complements"]:
            v.pop("complements")
        if v.get("facon") not in (None, *FACONS):
            v["facon_detail"], v["facon"] = v["facon"], None
        for e in v.get("modules") or []:
            if e.pop("decide", None):
                v.setdefault("fixes", {})[e["module"]] = (e["statut"], dict(e.get("sauf") or {}))
        versions.append(v)
    return versions


def hors_statuts(v: dict) -> dict:
    return {k: x for k, x in v.items() if k not in ("modules", "notions", "introduction", "historique", "decisions", "changements")}


def lots(v: dict) -> list:
    """Les décisions enregistrées sur la version, de la plus ancienne à la plus récente."""
    return (v.get("decisions") if v.get("derive_de") else v.get("historique")) or []


def _date() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _etat(v: dict) -> dict:
    return {"modules": {e["module"]: e for e in v.get("modules") or []}, "notions": v.get("notions") or {},
            "introduction": {"m00": v["introduction"]} if v.get("introduction") else {}}


def _remettre(v: dict, etat: dict, ordre: list):
    v["modules"] = sorted(etat["modules"].values(), key=lambda e: ordre.index(e["module"]) if e["module"] in ordre else 999)
    v["notions"] = etat["notions"]
    reste = {k: x for k, x in v.items() if k != "introduction"}
    v.clear()
    for k, x in reste.items():                           # l'introduction reste écrite juste avant les modules
        if k == "modules" and etat["introduction"]:
            v["introduction"] = etat["introduction"]["m00"]
        v[k] = x


def noter(d: Path, vid: str, lot: dict, nouveau: dict | None, ordre: list) -> Path:
    """Enregistre des décisions. ``nouveau`` : pour une version qui a ses propres statuts, ce qu'ils deviennent."""
    f = _fichier(d, vid)
    v, lot = lire_version(f), {"le": _date(), **lot}
    while any(x.get("le") == lot["le"] for x in lots(v)):              # deux enregistrements dans la même seconde
        lot["le"] += "+"
    if v.get("derive_de"):
        v["decisions"] = [*(v.get("decisions") or []), lot]
        _ecrire_version(d, v)
        return f
    a, b = _etat(v), _etat(nouveau)
    avant, apres = {}, {}
    for k in a:
        for i in [*a[k], *(i for i in b[k] if i not in a[k])]:
            if a[k].get(i) != b[k].get(i):
                avant.setdefault(k, {})[i], apres.setdefault(k, {})[i] = a[k].get(i), b[k].get(i)
    if not apres:
        raise ValueError("ces choix ne changent rien à cette version")
    _remettre(v, b, ordre)
    v["historique"] = [*(v.get("historique") or []), {**lot, "avant": avant, "apres": apres}]
    _ecrire_version(d, v)
    return f


def annuler(d: Path, vid: str, le: str, ordre: list) -> Path:
    """Annule des décisions : la version retrouve, pour ces éléments, ce qu'elle avait juste avant."""
    f = _fichier(d, vid)
    v = lire_version(f)
    lot = next((x for x in lots(v) if x.get("le") == le), None)
    if lot is None:
        raise ValueError("cette décision n'existe plus : recharge la page")
    if v.get("derive_de"):
        v["decisions"] = [x for x in v["decisions"] if x is not lot]
        _ecrire_version(d, v)
        return f
    if "avant" not in lot:
        raise ValueError("cette décision date d'avant l'historique : change le statut toi-même")
    etat = _etat(v)
    for k, l in lot["apres"].items():
        for i, x in l.items():
            if etat[k].get(i) != x:
                raise ValueError(f"{i} a changé depuis : annule d'abord la décision la plus récente")
    for k, l in lot["avant"].items():
        for i, x in l.items():
            if x is None:
                etat[k].pop(i, None)
            else:
                etat[k][i] = x
    _remettre(v, etat, ordre)
    v["historique"] = [x for x in v["historique"] if x is not lot]
    if not v["historique"]:
        v.pop("historique")
    _ecrire_version(d, v)
    return f


def renommer(d: Path, vid: str, titre: str) -> Path:
    """Change le titre d'une version, sans toucher au reste du fichier."""
    f = _fichier(d, vid)
    t, n = re.subn(r"^titre:.*\n(?:[ \t]+.*\n)*", lambda _: texte({"titre": titre}), f.read_text(encoding="utf-8"), count=1, flags=re.M)
    if not n or (yaml.load(t, Loader=LECTEUR) or {}).get("titre") != titre:
        raise ValueError("le nom n'a pas pu être écrit : le fichier de la version n'a pas de titre")
    _poser(f, t)
    return f


TEMPS = ("cours_h", "td_h", "personnel_h")


def choisir_temps(d: Path, vid: str, temps: dict) -> Path:
    """Écrit le temps prévu pour des modules ({module: {cours_h, td_h, personnel_h}}), sans toucher aux statuts ni aux
    modules qui ne sont pas cités. Un temps vide s'efface."""
    f = _fichier(d, vid)
    l = dict(lire(f).get("temps") or {})
    for m, x in (temps or {}).items():
        if not re.fullmatch(r"m\d+", str(m)):
            raise ValueError(f"module inconnu : « {m} »")
        y = {}
        for k in TEMPS:
            t = str(x.get(k) if x.get(k) is not None else "").strip().replace(",", ".")
            if t:
                if not re.fullmatch(r"\d{1,3}(\.\d+)?", t):
                    raise ValueError(f"module {int(m[1:])} : « {t} » n'est pas une durée en heures")
                y[k] = int(float(t)) if float(t) == int(float(t)) else float(t)
        l[m] = y
        if not y:
            l.pop(m)
    l = {m: l[m] for m in sorted(l)}
    t = f.read_text(encoding="utf-8")
    bloc = texte({"temps": l}) if l else ""
    if re.search(r"^temps:", t, re.M):
        t = re.sub(r"^temps:.*\n(?:[ \t]+.*\n)*", lambda _: bloc, t, count=1, flags=re.M)
    else:
        t = re.sub(r"^titre:.*\n(?:[ \t]+.*\n)*", lambda m: m[0] + bloc, t, count=1, flags=re.M)
    if ((yaml.load(t, Loader=LECTEUR) or {}).get("temps") or {}) != l:
        raise ValueError("les temps n'ont pas pu être écrits : le fichier de la version n'a pas de titre")
    _poser(f, t)
    return f


def choisir_fil(d: Path, vid: str, forme: str | None) -> Path:
    """Écrit la forme du fil historique d'une version, sans toucher au reste du fichier."""
    f, forme = _fichier(d, vid), " ".join(str(forme or "").split())
    t = f.read_text(encoding="utf-8")
    ligne = texte({"fil_historique": forme}) if forme else ""
    if re.search(r"^fil_historique:", t, re.M):
        t = re.sub(r"^fil_historique:.*\n(?:[ \t]+.*\n)*", lambda _: ligne, t, count=1, flags=re.M)
    else:
        t = re.sub(r"^titre:.*\n(?:[ \t]+.*\n)*", lambda m: m[0] + ligne, t, count=1, flags=re.M)
    if ((yaml.load(t, Loader=LECTEUR) or {}).get("fil_historique") or "") != forme:
        raise ValueError("la forme du fil historique n'a pas pu être écrite : le fichier de la version n'a pas de titre")
    _poser(f, t)
    return f


def choisir_facon(d: Path, vid: str, facon: str | None) -> Path:
    """Écrit la façon de faire d'une version, sans toucher au reste du fichier."""
    if facon and facon not in FACONS:
        raise ValueError(f"façon de faire inconnue : « {facon} »")
    f = _fichier(d, vid)
    v = lire(f)
    ligne = f"facon: {facon or 'null'}\n"
    t = f.read_text(encoding="utf-8")
    ancienne = v.get("facon")
    if ancienne and ancienne not in FACONS and not v.get("facon_detail"):          # texte libre écrit avant : il reste, à côté
        ligne += texte({"facon_detail": ancienne})
    if re.search(r"^facon:", t, re.M):
        t = re.sub(r"^facon:.*\n(?:[ \t]+.*\n)*", lambda _: ligne, t, count=1, flags=re.M)
    else:
        t = re.sub(r"^titre:.*\n(?:[ \t]+.*\n)*", lambda m: m[0] + ligne, t, count=1, flags=re.M)
    if (yaml.load(t, Loader=LECTEUR) or {}).get("facon") != (facon or None):
        raise ValueError("la façon de faire n'a pas pu être écrite : le fichier de la version n'a pas de titre")
    _poser(f, t)
    return f


# --- quand le fonds change ----------------------------------------------------------------------------------------

def _toutes(d: Path) -> list:
    return [v for v in (lire_version(f) for f in sorted((d / "versions").glob("*.yaml"))) if v]


def nouvel_objectif(d: Path, module: str | None, ids: list, partout: bool):
    """Un objectif de plus dans un module : les versions qui ont ce module ne le prennent que si on le demande."""
    if partout or not module or not ids:
        return
    for v in _toutes(d):
        e = next((e for e in v.get("modules") or [] if e["module"] == module), None)
        if e and not v.get("derive_de"):
            e["non_retenus"] = [*(e.get("non_retenus") or []), *ids]
            _ecrire_version(d, v)


def oublier(d: Path, ids: list):
    """Des identifiants qui n'existent plus dans le fonds quittent les statuts des versions."""
    ids = set(ids)
    for v in _toutes(d) if ids else ():
        avant = copy.deepcopy(v)
        for e in [*(v.get("modules") or []), *([v["introduction"]] if v.get("introduction") else [])]:
            for cle, reste in (("sauf", {k: s for k, s in (e.get("sauf") or {}).items() if k not in ids}),
                               ("non_retenus", [i for i in e.get("non_retenus") or [] if i not in ids])):
                if reste:
                    e[cle] = reste
                else:
                    e.pop(cle, None)
        if v.get("decisions"):
            for x in v["decisions"]:
                x["changements"] = [c for c in x["changements"] if not set(c["cible"]) <= ids]
            v["decisions"] = [x for x in v["decisions"] if x["changements"]]
        if v != avant:
            _ecrire_version(d, v)


def redire(d: Path, fonds: dict, modules: set):
    """Un module dont les notions ont changé prend le statut que donnent ses notions d'aujourd'hui, dans chaque version
    qui a ses propres statuts, sauf si elle l'a décidé en entier. Les exceptions par objectif restent."""
    from statuts import section_de, statut_module
    ajoutees = {n["ref"] for n in fonds["notions"] if n.get("ajoute_le")}
    ordre = [m["id"] for m in fonds["modules"]]
    for v in _toutes(d) if modules else ():
        if v.get("derive_de"):
            continue
        st, touches = v.get("notions") or {}, []
        for m in fonds["modules"]:
            if m["id"] not in modules or m["id"] == "histoire":
                continue
            e = next((e for e in v.get("modules") or [] if e["module"] == m["id"]), None)
            if e and e.get("decide"):
                continue
            # une notion ajoutée n'a pas forcément de statut à elle : elle suit alors le module
            refs = [r for r in m["notions"] if section_de(r) not in ajoutees or st.get(section_de(r))]
            principal, sauf = statut_module(refs, st)
            if principal is None:
                if e and m["notions"]:
                    v["modules"].remove(e)
                    touches.append(m["id"])
                continue
            neuf = {**(e or {"module": m["id"], **{c: None for c in ("approche", "variante") if m.get(c + "s")}}), "statut": principal}
            sauf = {**(sauf or {}), **{k: s for k, s in ((e or {}).get("sauf") or {}).items() if k.startswith("obj-")}}
            neuf.pop("sauf", None)
            if sauf:
                neuf["sauf"] = sauf
            if neuf != e:
                v["modules"] = sorted([x for x in v.get("modules") or [] if x is not e] + [neuf],
                                      key=lambda x: ordre.index(x["module"]) if x["module"] in ordre else 999)
                touches.append(m["id"])
        if touches:
            v["historique"] = [*(v.get("historique") or []), {"le": _date(), "note": "statuts redéduits après un changement de notions dans le fonds",
                                                               "modules": touches, "changements": []}]
            _ecrire_version(d, v)
