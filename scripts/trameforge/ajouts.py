"""TrameForge — travailler sur le fonds depuis la page : modules, objectifs, notions, approches et variantes.

``fonds.yaml`` vient de la carte et un nouvel import le remplace. Ce qui est ajouté ou modifié depuis la page « Trame du
cours » s'écrit donc à part, dans ``trame/ajouts.yaml``, et se joint au fonds à la lecture :

- ``objectifs`` et ``modules`` : les ajouts. Chacun reçoit le prochain numéro libre ; ce numéro ne resservira jamais, même
  si l'ajout est retiré, car des questions ou des fiches peuvent le citer. Un objectif peut attendre son module : il porte
  alors un numéro provisoire ``obj-ar.xx`` (« à rattacher »), et prend celui du module en le rejoignant (``anciens`` garde
  la trace) ;
- le module ``m00`` est l'introduction générale du cours. Il a ses objectifs (``obj-00.xx``) mais reste hors de
  ``fonds["modules"]`` : il ne compte pas dans la numérotation que voient les étudiants. Chaque version dit si elle le
  donne à part, en tête du cours, ou au début d'un autre module (``dans``) ;
- ``prevus`` : les modules à faire. Un nom suffit pour y ranger des objectifs et des notions ; ils n'ont de numéro
  qu'une fois créés ;
- ``notions`` : les notions ajoutées, avec leurs sources (``supports``) ;
- ``retouches`` : ce qui a été changé d'un élément venu de la carte, avec la valeur qu'avait la carte (``carte``) : si la
  carte change ensuite, un signalement le dit ;
- ``retenu_par`` dit quelles versions mettent un ajout à leur programme, avec quel statut (pour un objectif, vide = celui
  de son module). Une version dérivée suit sa version de départ, sauf si elle dit autre chose. Pour les autres versions,
  rien ne change tant qu'elles ne le retiennent pas. Un objectif né avec un module ajouté suit ce module.

Licence : GPL v3.
"""
from __future__ import annotations

import re
import sys
import unicodedata
import zipfile
from datetime import date
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from statuts import STATUTS, section_de  # noqa: E402

FICHIER = "ajouts.yaml"
ENTETE = ("# Ajouts au fonds, écrits par la page « Trame du cours » (onglet Compléter le fonds). L'import de la carte n'y\n"
          "# touche pas. Un numéro retiré (retire: true) ne resservira pas : des questions peuvent le citer.\n")


GENRES = ("objectifs", "modules", "notions")
INTRO = "m00"
LECTEUR = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def _yaml(f: Path) -> dict:
    return (yaml.load(f.read_text(encoding="utf-8"), Loader=LECTEUR) if f.is_file() else None) or {}


def charger(d: Path) -> dict:
    a = _yaml(d / FICHIER)
    r = a.get("retouches") or {}
    a = {"format": "forge-ajouts/1", "modules": a.get("modules") or [], "objectifs": a.get("objectifs") or [],
         "notions": a.get("notions") or [], "prevus": a.get("prevus") or [],
         "retouches": {k: r.get(k) or {} for k in GENRES}}
    if not any(m["id"] == INTRO for m in a["modules"]):
        _reprendre_ouverture(d, a)
    return a


def _reprendre_ouverture(d: Path, a: dict):
    """L'introduction écrite à la main dans ``ouverture.yaml`` devient le module 0 ; enregistré à la première écriture."""
    o = _yaml(d / "ouverture.yaml")
    if not o.get("titre"):
        return
    pour = o.get("versions")
    if not isinstance(pour, list):
        pour = [v["id"] for v in map(_yaml, sorted((d / "versions").glob("*.yaml"))) if v and not v.get("derive_de")]
    a["modules"].insert(0, {"id": INTRO, "num": 0, "titre": o["titre"],
                            **{k: o[c] for k, c in (("remarques", "objet"), ("etat", "etat")) if o.get(c)},
                            "origine": "fonds", "retenu_par": {i: "cours" for i in pour}, "dans": {}})
    connus = {x["id"] for x in a["objectifs"]}
    a["objectifs"][:0] = [{**x, "module": INTRO, "origine": "fonds", "retenu_par": {}}
                          for x in o.get("objectifs") or [] if x["id"] not in connus]


def _ecrire(d: Path, a: dict) -> Path:
    f = d / FICHIER
    r = {k: x for k, x in a["retouches"].items() if x}
    a = {**{k: x for k, x in a.items() if k != "retouches" and (x or k not in ("notions", "prevus"))},
         **({"retouches": r} if r else {})}
    provisoire = f.with_suffix(".tmp")
    provisoire.write_text(ENTETE + yaml.safe_dump(a, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
    provisoire.replace(f)
    return f


def _cle(t) -> str:
    t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def _section(ref: str) -> str:
    return section_de(str(ref))


def _relier(m: dict, ref: str, oui: bool):
    """Rattache une notion à un module, ou l'en détache avec toutes ses sous-sections."""
    l = m.get("notions") or []
    if oui and not any(_section(r) == ref for r in l):
        m["notions"] = l + [ref]
    elif not oui:
        m["notions"] = [r for r in l if _section(r) != ref]


CHAMPS_NOTION = ("titre", "supports", "remarques")


def _retoucher(fonds: dict, r: dict) -> list:
    """Applique les retouches aux éléments venus de la carte (en mémoire)."""
    sig, par_id = [], {m["id"]: m for m in fonds["modules"]}
    objectifs = {o["id"]: (o, m) for m in fonds["modules"] for o in m.get("objectifs") or []}
    for genre, trouves in (("modules", par_id), ("objectifs", {k: o for k, (o, _) in objectifs.items()})):
        for ident, x in r[genre].items():
            e = trouves.get(ident)
            if e is None:
                sig.append(f"Fonds, {ident} : retouché dans la page, mais la carte ne le contient plus")
                continue
            for k, avant in (x.get("carte") or {}).items():
                if (e.get(k) or None) not in ((avant or None), (x.get(k) or None)):
                    sig.append(f"Fonds, {ident} : la carte a changé depuis ta retouche ({k}) ; c'est la retouche qui compte")
            for k, val in x.items():
                if k not in ("carte", "deplace"):
                    e[k] = val
            if x.get("deplace"):
                m = objectifs[ident][1]
                m["objectifs"] = [o for o in m["objectifs"] if o["id"] != ident]
    changes, notions = set(), {n["ref"]: n for n in fonds["notions"]}
    for ref, x in r["notions"].items():
        if ref in notions:
            notions[ref].update({k: x[k] for k in (*CHAMPS_NOTION, "prevu", "hors_module") if k in x})
        for oui, cle in ((True, "ajoute"), (False, "retire")):
            for mid in x.get(cle) or []:
                if mid in par_id:
                    _relier(par_id[mid], ref, oui)
                    changes.add(mid)
    fonds["liens_changes"] = sorted(changes)
    return sig


def joindre(fonds: dict, a: dict) -> tuple[list, list]:
    """Joint les ajouts et les retouches au fonds (en mémoire). Rend (ajouts retenus dans le fonds, signalements)."""
    deja = {n["ref"] for n in fonds["notions"]}
    fonds["notions"] += [{**n, "ajoutee": True} for n in a["notions"] if not n.get("retire") and n["ref"] not in deja]
    sig, joints = _retoucher(fonds, a["retouches"]), []
    fonds.update(objectifs_libres=[], prevus=a["prevus"], introduction=None)
    par_id = {m["id"]: m for m in fonds["modules"]}
    for x in a["modules"]:
        if x.get("retire"):
            continue
        if x["id"] == INTRO:
            fonds["introduction"] = par_id[INTRO] = {**x, "notions": x.get("notions") or [], "objectifs": []}
            continue
        deja = par_id.get(x["id"])
        if deja and _cle(deja["titre"]) != _cle(x["titre"]):
            sig.append(f"Ajouts, {x['id']} : la carte donne ce numéro à « {deja['titre']} », l'ajout « {x['titre']} » n'est "
                       f"pas pris en compte ; à renuméroter dans la carte")
            continue
        if not deja:
            m = {k: v for k, v in x.items() if k not in ("retenu_par", "ajoute_le")}
            m.update(notions=m.get("notions") or [], objectifs=[])
            fonds["modules"].append(m)
            par_id[x["id"]] = m
        joints.append(("module", x))
    objectifs = {o["id"]: o for m in fonds["modules"] for o in m.get("objectifs") or []}
    for x in a["objectifs"]:
        if x.get("retire"):
            continue
        if not x.get("module"):
            fonds["objectifs_libres"].append({k: v for k, v in x.items() if k != "retenu_par"})
            continue
        if x["module"] == INTRO and INTRO in par_id:
            par_id[INTRO]["objectifs"].append(x)
            continue
        m, deja = par_id.get(x["module"]), objectifs.get(x["id"])
        if not m:
            sig.append(f"Ajouts, {x['id']} : son module {x['module']} n'est pas dans le fonds")
            continue
        if deja and _cle(deja.get("texte")) != _cle(x["texte"]):
            sig.append(f"Ajouts, {x['id']} : la carte donne ce numéro à un autre objectif (« {deja.get('texte')} »), l'ajout "
                       f"« {x['texte']} » n'est pas pris en compte ; à renuméroter dans la carte")
            continue
        if not deja:
            m.setdefault("objectifs", []).append(
                {**{k: v for k, v in x.items() if k not in ("module", "retenu_par", "ajoute_le")},
                 "num": f"{int(x['id'][4:6])}.{int(x['id'][7:])}"})
        joints.append(("objectif", x))
    return joints, sig


def poser(v: dict, joints: list, par_id: dict, genres=("module", "objectif")):
    """Applique à une version ce qu'elle retient des ajouts, ou ce que retient la version dont elle dérive."""
    lignee, w = [], v
    while w and w["id"] not in lignee:
        lignee.append(w["id"])
        w = par_id.get(w.get("derive_de"))

    def choix(x):
        r = x.get("retenu_par") or {}
        return next(((True, r[i]) for i in lignee if i in r), (False, None))

    etats = {e["module"]: e for e in v.setdefault("modules", [])}
    ajoutes = {x["id"] for g, x in joints if g == "module"}
    for genre, x in joints:
        if genre not in genres:
            continue
        retenu, statut = choix(x)
        if genre == "module":
            if retenu and statut:
                if x["id"] in etats:
                    etats[x["id"]]["statut"] = statut
                else:
                    etats[x["id"]] = {"module": x["id"], "statut": statut}
                    v["modules"].append(etats[x["id"]])
            continue
        e = etats.get(x["module"])
        if not e:
            continue
        if not retenu and x["module"] in ajoutes:      # objectif d'un module ajouté : il vient avec son module
            retenu, statut = True, None
        sauf = {k: s for k, s in (e.get("sauf") or {}).items() if k != x["id"]}
        reste = [o for o in e.get("non_retenus") or [] if o != x["id"]]
        if not retenu:
            reste.append(x["id"])
        elif statut and statut != e["statut"]:
            sauf[x["id"]] = statut
        for cle, val in (("sauf", sauf), ("non_retenus", reste)):
            if val:
                e[cle] = val
            else:
                e.pop(cle, None)


def _choisi(v: dict, mid: str) -> tuple | None:
    """Le statut qu'une version dérivée donne elle-même à un module, dans « Préparer un choix » : ``(statut,)`` ou rien."""
    ch = next((c for c in v.get("changements") or [] if v.get("derive_de") and c.get("module") == mid), None)
    return (ch.get("vers"),) if ch else None


def poser_introduction(versions: list, fonds: dict) -> list:
    """Dit, pour chaque version, si elle donne l'introduction générale, avec quel statut et à quelle place. Une fois les
    versions complètes, car au début d'un module elle en prend le statut."""
    m, sig, par_id = fonds["introduction"], [], {v["id"]: v for v in versions}
    for v in versions if m else ():
        lignee, w = [], v
        while w and w["id"] not in lignee:
            lignee.append(w["id"])
            w = par_id.get(w.get("derive_de"))
        herite = lambda table: next(((True, table[i]) for i in lignee if i in (table or {})), (False, None))
        # le plus proche dans la lignée gagne ; un choix de « Préparer un choix » passe avant ce qui est réglé ici
        retenu, statut = False, None
        for i in lignee:
            choisi = _choisi(par_id[i], INTRO)
            if choisi or i in (m.get("retenu_par") or {}):
                # un choix sans statut retire l'introduction ; un réglage sans statut suit le module qui l'accueille
                retenu, statut = (choisi[0] is not None, choisi[0]) if choisi else (True, m["retenu_par"][i])
                break
        if not retenu:
            continue
        hote = herite(m.get("dans"))[1]
        if hote:
            e = next((e for e in v.get("modules", []) if e["module"] == hote), None)
            if e is None:
                sig.append(f"Introduction, {v.get('titre') or v['id']} : placée au début du module {_num(hote)}, que cette "
                           f"version ne contient pas")
            statut = statut or (e["statut"] if e else "impasse")
        x = {"statut": statut or "cours", "dans": hote}
        etats = {o["id"]: herite(o.get("retenu_par"))[1] for o in m["objectifs"]}
        sauf = {i: s for i, s in etats.items() if s and s != x["statut"]}
        v["introduction"] = {**x, **({"sauf": sauf} if sauf else {})}
    return sig


# --- écriture, depuis la page -----------------------------------------------------------------------------------

def _statut(s, vide_permis: bool):
    s = (s or "").strip() or None
    if s is None and vide_permis:
        return None
    if s not in STATUTS:
        raise ValueError("choisissez un statut" if s is None else f"statut inconnu : « {s} »")
    return s


def _une_ligne(t) -> str:
    return re.sub(r"\s+", " ", str(t or "")).strip()


def _numero(prefixe: str, pris) -> int:
    return max([int(i[len(prefixe):]) for i in pris if re.fullmatch(re.escape(prefixe) + r"\d+", i)] or [0]) + 1


def _brut(d: Path) -> dict:
    """Le fonds tel que la carte l'a donné, sans ajout ni retouche."""
    return _yaml(d / "fonds.yaml")


def _pris(d: Path, a: dict) -> set:
    """Tous les identifiants d'objectif déjà utilisés un jour, ceux de l'introduction compris."""
    return ({o["id"] for m in _brut(d)["modules"] for o in m.get("objectifs") or []}
            | {i for o in a["objectifs"] for i in [o["id"], *(o.get("anciens") or [])]})


def citations(d: Path, ident: str) -> list:
    """Fichiers du cours et des outils qui citent cet identifiant : le changer casserait leur lien."""
    motif, sortie = re.compile(re.escape(ident).encode() + rb"(?!\d)"), []
    donnees = d.parents[2]
    propres = {"fonds.yaml", FICHIER, "ouverture.yaml", "import_signalements.yaml", "export_trame.xlsx"}
    for racine in (d.parent, donnees / "quizforge", donnees / "capsuleforge", donnees / "exoforge"):
        for f in sorted(racine.rglob("*")) if racine.is_dir() else ():
            if f.suffix.lower() not in (".yaml", ".json", ".csv", ".md", ".tex", ".txt", ".xlsx") or not f.is_file():
                continue
            if f.parent == d and f.name in propres:
                continue
            try:
                if f.suffix.lower() == ".xlsx":
                    with zipfile.ZipFile(f) as z:
                        vu = any(motif.search(z.read(n)) for n in z.namelist() if n.endswith(".xml"))
                else:
                    vu = bool(motif.search(f.read_bytes()))
            except (OSError, zipfile.BadZipFile):
                continue
            if vu:
                sortie.append(str(f.relative_to(donnees)).replace("\\", "/"))
    return sortie


def _refuser_si_cite(d: Path, ident: str, geste: str):
    l = citations(d, ident)
    if l:
        raise ValueError(f"{ident} est cité dans {len(l)} fichier{'s' if len(l) > 1 else ''} ({', '.join(l[:3])}"
                         f"{'…' if len(l) > 3 else ''}) : {geste} casserait ces liens. Rien n'a été changé")


def _garder(a: dict, d: Path, genre: str, ident: str, champs: dict):
    """Écrit des champs : dans l'ajout s'il en est un, sinon comme retouche de l'élément venu de la carte."""
    x = next((x for x in a[genre] if x["id"] == ident), None)
    if x:
        for k, v in champs.items():
            if v in (None, ""):
                x.pop(k, None)
            else:
                x[k] = v
        return
    brut = _brut(d)
    source = brut["modules"] if genre == "modules" else [o for m in brut["modules"] for o in m.get("objectifs") or []]
    e = next((e for e in source if e["id"] == ident), None)
    if e is None:
        raise ValueError(f"« {ident} » n'est pas dans le fonds")
    r = a["retouches"][genre].setdefault(ident, {})
    carte = r.setdefault("carte", {})
    for k, v in champs.items():
        if (v or None) == (e.get(k) or None) and v is not False:       # comme la carte : plus de retouche
            r.pop(k, None)
            carte.pop(k, None)
        else:
            r[k], carte[k] = v, e.get(k)
    if not carte and not r.get("deplace"):
        a["retouches"][genre].pop(ident)


NATURES = ("noyau", "complément")


def _champs_objectif(p: dict) -> dict:
    texte = _une_ligne(p.get("texte"))
    if not texte:
        raise ValueError("écris l'objectif")
    if p.get("statut") not in NATURES:
        raise ValueError("choisis « noyau » ou « complément »")
    return {"texte": texte, "statut": p["statut"], "exigible": bool(p.get("exigible")),
            **{k: _une_ligne(p.get(k)) or None for k in ("approche", "variante", "source", "remarques")}}


def _prefixe(module: str | None) -> str:
    return f"obj-{module[1:] if module else 'ar'}."


def _tous(fonds: dict) -> list:
    """Les modules où l'on peut ranger quelque chose : ceux du fonds et l'introduction."""
    return [m for m in fonds["modules"] if m["id"] != "histoire"] + ([fonds["introduction"]] if fonds["introduction"] else [])


def _prevu(a: dict, nom) -> str | None:
    nom = _une_ligne(nom) or None
    if nom and nom not in {x["nom"] for x in a["prevus"]}:
        raise ValueError(f"pas de module à faire nommé « {nom} »")
    return nom


def _nouvel_objectif(d: Path, a: dict, module: str | None, champs: dict, **plus) -> dict:
    prefixe = _prefixe(module)
    o = {"id": f"{prefixe}{_numero(prefixe, _pris(d, a)):02d}", "module": module,
         **{k: v for k, v in champs.items() if v is not None}, "origine": "fonds", "ajoute_le": date.today().isoformat(),
         **plus}
    o.setdefault("retenu_par", {})
    a["objectifs"].append(o)
    return o


def _qui_a(versions: dict, module: str | None) -> dict:
    """Versions de départ qui contiennent ce module : les dérivées suivent."""
    return {i: None for i, v in versions.items()
            if not v.get("derive_de") and any(e["module"] == module for e in v.get("modules", []))}


def objectif(d: Path, fonds: dict, versions: dict, p: dict) -> dict:
    """Crée ou modifie un objectif, le rattache à un module ou l'en change. Aucune version n'est nécessaire."""
    a, champs, ident = charger(d), _champs_objectif(p), p.get("id") or None
    modules = {m["id"]: m for m in _tous(fonds)}
    module = p.get("module") or None
    champs["prevu"] = None if module else _prevu(a, p.get("prevu"))
    if module and module not in modules:
        raise ValueError("ce module n'est pas dans le fonds")
    tous = [(o, m["id"]) for m in _tous(fonds) for o in m.get("objectifs") or []] + [(o, None) for o in fonds["objectifs_libres"]]
    for o, _ in tous:
        if o["id"] != ident and _cle(o.get("texte")) == _cle(champs["texte"]):
            raise ValueError(f"cet objectif existe déjà : {o['id']}")
    retenu = _qui_a(versions, module) if p.get("partout") else {}
    if not ident:
        o = _nouvel_objectif(d, a, module, champs, retenu_par=retenu)
        _ecrire(d, a)
        return {"id": o["id"]}
    actuel = next((m for o, m in tous if o["id"] == ident), "?")
    if actuel == "?":
        raise ValueError(f"« {ident} » n'est pas dans le fonds")
    if actuel == module:
        _garder(a, d, "objectifs", ident, champs)
        x = next((x for x in a["objectifs"] if x["id"] == ident), None)
        if x and retenu:
            x["retenu_par"] = {**retenu, **(x.get("retenu_par") or {})}
        _ecrire(d, a)
        return {"id": ident}
    if not ident.startswith(_prefixe(module)):
        _refuser_si_cite(d, ident, "changer son numéro")
    nouveau = _rattacher(d, a, ident, module, champs, retenu)
    _ecrire(d, a)
    return {"id": nouveau, **({"ancien": ident} if nouveau != ident else {})}


def _rattacher(d: Path, a: dict, ident: str, module: str | None, champs: dict | None, retenu: dict) -> str:
    """Donne à un objectif le module voulu, donc un nouveau numéro ; l'ancien ne resservira pas."""
    x = next((x for x in a["objectifs"] if x["id"] == ident), None)
    if x:
        prefixe, nouveau = _prefixe(module), ident
        if not ident.startswith(prefixe):
            nouveau = f"{prefixe}{_numero(prefixe, _pris(d, a)):02d}"
            x["anciens"] = [*(x.get("anciens") or []), ident]
        x.update(id=nouveau, module=module, retenu_par=retenu)
        x.pop("prevu", None)
        if champs:
            _garder(a, d, "objectifs", nouveau, champs)
        return nouveau
    o = _nouvel_objectif(d, a, module, champs, anciens=[ident], retenu_par=retenu)
    a["retouches"]["objectifs"][ident] = {"deplace": o["id"]}
    return o["id"]


def module(d: Path, fonds: dict, versions: dict, p: dict) -> dict:
    """Crée ou modifie un module. Aucune version n'est nécessaire : l'onglet « Préparer un choix » l'ajoute à une version."""
    a, ident = charger(d), p.get("id") or None
    titre = _une_ligne(p.get("titre"))
    if not titre:
        raise ValueError("donne un titre au module")
    for m in _tous(fonds):
        if m["id"] != ident and _cle(m["titre"]) == _cle(titre):
            raise ValueError(f"ce module existe déjà : {m['id']}")
    prevu = _prevu(a, p.get("prevu"))
    connus = {m.get("num") for m in _tous(fonds) if m["id"] != ident}
    champs = {"titre": titre, "remarques": _une_ligne(p.get("remarques")) or None}
    for k, nom in (("prerequis", "prérequis"), ("un_rappel_suffit_pour", "un rappel suffit pour")):
        champs[k] = _une_ligne(p.get(k)) or None
        # « 7 ; 8 si déduite du lagrangien », « 7 : dérivée convective seule (7.1) » : seul le début de chaque morceau compte
        for t in (champs[k] or "").split(";"):
            for n in re.findall(r"\d+", re.split(r"[:(]|\bsi\b|\bpar\b|\ben\b", t)[0]):
                if int(n) not in connus:
                    raise ValueError(f"{nom} : pas de module {n} dans le fonds" if int(n) != _num(ident) else f"{nom} : un module ne se demande pas lui-même")
    libres = {o["id"] for o in fonds["objectifs_libres"]}
    choisis = [i for i in p.get("objectifs") or [] if i in libres]
    textes = [t for t in (_une_ligne(re.sub(r"^\s*[-•]\s*", "", x)) for x in str(p.get("nouveaux") or "").splitlines()) if t]
    deja = {_cle(o.get("texte")): o["id"] for m in _tous(fonds) for o in m.get("objectifs") or []}
    deja.update({_cle(o.get("texte")): o["id"] for o in fonds["objectifs_libres"]})
    for t in textes:
        if _cle(t) in deja:
            raise ValueError(f"cet objectif existe déjà : {deja[_cle(t)]}. Modifie-le, ou choisis-le dans la liste")
    if len({_cle(t) for t in textes}) < len(textes):
        raise ValueError("le même objectif est écrit deux fois")
    for i in choisis:
        _refuser_si_cite(d, i, "changer son numéro")
    if ident:
        if ident not in {m["id"] for m in _tous(fonds)}:
            raise ValueError(f"« {ident} » n'est pas dans le fonds")
        _garder(a, d, "modules", ident, champs)
    else:
        if p.get("introduction"):
            if any(m["id"] == INTRO for m in a["modules"]):
                raise ValueError("ce cours a déjà une introduction générale")
            num = 0
        else:
            num = _numero("m", {m["id"] for m in _brut(d)["modules"]} | {m["id"] for m in a["modules"]})
        ident = f"m{num:02d}"
        a["modules"].append({"id": ident, "num": num, **{k: v for k, v in champs.items() if v}, "origine": "fonds",
                             "ajoute_le": date.today().isoformat(), "retenu_par": {}})
    # les objectifs joints maintenant à un module déjà au programme : à retenir version par version
    faits = [_rattacher(d, a, i, ident, None, {}) for i in choisis]
    faits += [_nouvel_objectif(d, a, ident, {"texte": t, "statut": "noyau", "exigible": True})["id"] for t in textes]
    if prevu:       # le module à faire est fait : ce qui l'attendait encore le rejoint
        for ref, x in list(a["retouches"]["notions"].items()):
            if x.get("prevu") == prevu:
                _affecter(d, a, ref, {ident}, None, False)
        for o in a["objectifs"]:
            if o.get("prevu") == prevu:
                o.pop("prevu")
        a["prevus"] = [x for x in a["prevus"] if x["nom"] != prevu]
    _ecrire(d, a)
    return {"id": ident, "objectifs": faits}


def _num(ident) -> int:
    return int(ident[1:]) if ident and re.fullmatch(r"m\d+", ident) else -1


def prevu(d: Path, p: dict) -> dict:
    """Nomme, renomme ou enlève un module à faire."""
    a, ancien, nom = charger(d), p.get("ancien") or None, _une_ligne(p.get("nom"))
    if ancien:
        _prevu(a, ancien)
    ranges = [o for o in a["objectifs"] if ancien and o.get("prevu") == ancien]
    notions_ = [x for x in a["retouches"]["notions"].values() if ancien and x.get("prevu") == ancien]
    if p.get("retirer"):
        if ranges or notions_:
            raise ValueError(f"« {ancien} » contient encore {len(ranges)} objectif(s) et {len(notions_)} notion(s) : "
                             f"range-les ailleurs d'abord")
        a["prevus"] = [x for x in a["prevus"] if x["nom"] != ancien]
    else:
        if not nom:
            raise ValueError("donne un nom au module à faire")
        if _cle(nom) in {_cle(x["nom"]) for x in a["prevus"] if x["nom"] != ancien}:
            raise ValueError(f"« {nom} » est déjà dans la liste")
        x = next((x for x in a["prevus"] if x["nom"] == ancien), None)
        if x is None:
            x = {}
            a["prevus"].append(x)
        x["nom"] = nom
        x.pop("remarque", None)
        if _une_ligne(p.get("remarque")):
            x["remarque"] = _une_ligne(p["remarque"])
        for y in ranges + notions_:
            y["prevu"] = nom
    _ecrire(d, a)
    return {"id": nom or ancien}


def _affecter(d: Path, a: dict, ref: str, voulus: set, nom_prevu: str | None, hors_module: bool):
    """Écrit où va une notion : des modules, un module à faire, ou aucun par choix."""
    des_ajouts = {m["id"] for m in a["modules"]}
    for m in a["modules"]:
        _relier(m, ref, m["id"] in voulus)
        if not m.get("notions"):
            m.pop("notions", None)
    carte = {m["id"] for m in _brut(d)["modules"] if any(_section(r) == ref for r in m.get("notions") or [])}
    x = a["retouches"]["notions"].pop(ref, {})
    for k in ("ajoute", "retire", "prevu", "hors_module"):
        x.pop(k, None)
    x.update({k: l for k, l in (("ajoute", sorted(voulus - carte - des_ajouts)), ("retire", sorted(carte - voulus)),
                                ("prevu", None if voulus else nom_prevu),
                                ("hors_module", bool(hors_module and not voulus and not nom_prevu))) if l})
    if x:
        a["retouches"]["notions"][ref] = x


def _sources(texte) -> dict:
    """« Poly de X : ch. 5 », une source par ligne."""
    l = [_une_ligne(t).removesuffix(" :").partition(" : ") for t in str(texte or "").splitlines() if _une_ligne(t)]
    return {nom.strip(): ou.strip() for nom, _, ou in l}


def notion(d: Path, fonds: dict, p: dict) -> dict:
    """Crée une notion hors de la source principale, ou en modifie une ; dit où elle va. Le statut des modules de la
    carte se redéduit alors dans chaque version."""
    a, ref = charger(d), p.get("ref") or None
    connus = {m["id"] for m in _tous(fonds)} | {m["id"] for m in fonds["modules"] if m["id"] == "histoire"}
    voulus = set(p.get("modules") or [])
    if voulus - connus:
        raise ValueError(f"module inconnu : {', '.join(sorted(voulus - connus))}")
    champs = {"titre": _une_ligne(p.get("titre")), "supports": _sources(p.get("sources")) or None,
              "remarques": _une_ligne(p.get("remarques")) or None}
    if not champs["titre"]:
        raise ValueError("donne un titre à la notion")
    for n in fonds["notions"]:
        if n["ref"] != ref and _cle(n.get("titre")) == _cle(champs["titre"]) and not ref:
            raise ValueError(f"cette notion existe déjà : {n['ref']}")
    if not ref:
        ref = f"H.{_numero('H.', {n['ref'] for n in fonds['notions']} | {n['ref'] for n in a['notions']})}"
        a["notions"].append({"ref": ref, **{k: v for k, v in champs.items() if v}, "tome": "hors source",
                             "ajoute_le": date.today().isoformat()})
    else:
        x = next((n for n in a["notions"] if n["ref"] == ref), None)
        carte = next((n for n in _brut(d)["notions"] if n["ref"] == ref), None)
        if x is None and carte is None:
            raise ValueError(f"notion inconnue : « {ref} »")
        r = x if x is not None else a["retouches"]["notions"].setdefault(ref, {})
        for k, v in champs.items():
            if (x is None and v == (carte.get(k) or None)) or (x is not None and not v):
                r.pop(k, None)
            else:
                r[k] = v
    _affecter(d, a, ref, voulus, _prevu(a, p.get("prevu")), bool(p.get("hors_module")))
    _ecrire(d, a)
    return {"id": ref}


def placer(d: Path, versions: dict, version: str, hote: str | None) -> dict:
    """Place l'introduction générale dans une version : à part, en tête (``hote`` vide), ou au début d'un module."""
    if version not in versions:
        raise ValueError(f"version inconnue : « {version} »")
    v, a = versions[version], charger(d)
    x = _trouver(a, INTRO)
    if hote and not any(e["module"] == hote for e in v.get("modules", [])):
        raise ValueError("cette version ne contient pas ce module")
    x.setdefault("dans", {})[version] = hote or None
    # au début d'un module, elle en suit le statut ; à part, elle garde celui qu'elle avait
    x.setdefault("retenu_par", {})[version] = None if hote else (v.get("introduction") or {}).get("statut") or "cours"
    _ecrire(d, a)
    return {"id": INTRO}


def chemins_du_module(d: Path, fonds: dict, versions: dict, mid: str, genre: str, liste: list) -> dict:
    """Écrit les approches ou les variantes d'un module (la liste entière)."""
    m = next((m for m in _tous(fonds) if m["id"] == mid), None)
    if not m or genre not in ("approches", "variantes"):
        raise ValueError("choisis un module, et « approche » ou « variante »")
    a = charger(d)
    _garder(a, d, "modules", mid, {genre: _liste_chemins(m, versions, genre, liste)})
    _ecrire(d, a)
    return {"id": mid}


def chemin_transverse(d: Path, fonds: dict, versions: dict, genre: str, ancien: str | None, nom: str, liste: list) -> dict:
    """La même chose vue dans l'autre sens : une approche ou une variante, et tous les modules qui la proposent."""
    nom = _une_ligne(nom)
    if genre not in ("approches", "variantes") or not nom:
        raise ValueError("donne un nom")
    voulus, a, change = {x["module"]: x for x in liste or []}, charger(d), 0
    for m in _tous(fonds):
        avant = m.get(genre) or []
        deja = next((x for x in avant if ancien and x["nom"] == ancien), None)
        v = voulus.pop(m["id"], None)
        if not deja and not v:
            continue
        neuf = v and {**(deja or {}), "nom": nom, **{k: v.get(k) for k in ("remarque", "objectifs", "notions")}}
        apres = [y for x in avant for y in ([neuf] if x is deja else [x]) if y] + ([neuf] if not deja else [])
        try:
            propres = _liste_chemins(m, versions, genre, apres)
        except ValueError as e:
            raise ValueError(f"module {m.get('num')} : {e}") from None
        _garder(a, d, "modules", m["id"], {genre: propres})
        change += 1
    if voulus:
        raise ValueError(f"module inconnu : {', '.join(voulus)}")
    if not change:
        raise ValueError("coche au moins un module")
    _ecrire(d, a)
    return {"id": nom}


def _liste_chemins(m: dict, versions: dict, genre: str, liste: list) -> list:
    objectifs, sections = {o["id"] for o in m.get("objectifs") or []}, {_section(r) for r in m.get("notions") or []}
    propres = []
    for x in liste or []:
        nom = _une_ligne(x.get("nom"))
        if not nom:
            raise ValueError("donne un nom")
        if _cle(nom) in {_cle(y["nom"]) for y in propres}:
            raise ValueError(f"« {nom} » existe déjà pour ce module")
        rem = _une_ligne(x.get("remarque"))
        propres.append({"nom": nom, **({"remarque": rem} if rem else {}), **({"prefere": True} if x.get("prefere") else {}),
                        "objectifs": [o for o in x.get("objectifs") or [] if o in objectifs],
                        "notions": [r for r in x.get("notions") or [] if _section(r) in sections]})
    if sum(1 for x in propres if x.get("prefere")) > 1:
        raise ValueError("une seule peut être préférée")
    partis = {x["nom"] for x in m.get(genre) or []} - {x["nom"] for x in propres}
    for v in versions.values():
        for e in v.get("modules", []):
            if e["module"] == m["id"] and e.get(genre[:-1]) in partis:
                raise ValueError(f"« {v.get('titre') or v['id']} » utilise « {e[genre[:-1]]} » : change d'abord cette version")
    return propres


def _trouver(a: dict, ident: str) -> dict:
    x = next((x for x in a["modules"] + a["objectifs"] if x["id"] == ident and not x.get("retire")), None)
    if not x:
        raise ValueError(f"« {ident} » n'est pas un ajout")
    return x


def retenir(d: Path, versions: dict, ident: str, version: str, statut: str | None):
    """Une version retient un ajout (avec son statut), ou ne le retient plus (``statut`` = « non »)."""
    if version not in versions:
        raise ValueError(f"version inconnue : « {version} »")
    a = charger(d)
    x = _trouver(a, ident)
    if "module" not in x and _choisi(versions[version], ident):
        raise ValueError(f"« {versions[version].get('titre') or version} » a déjà un choix sur ce module dans « Préparer un "
                         f"choix » : change-le là")
    r = x.setdefault("retenu_par", {})
    if statut == "non":
        # une version dérivée doit le dire, sinon elle suivrait sa version de départ
        # (de même un objectif né avec un module ajouté : sinon il viendrait avec ce module)
        if versions[version].get("derive_de") or x.get("module") in {m["id"] for m in a["modules"]}:
            r[version] = "impasse"
        else:
            r.pop(version, None)
        (x.get("dans") or {}).pop(version, None)
    else:
        v = versions[version]
        r[version] = _statut(statut, "module" in x or bool((v.get("introduction") or {}).get("dans")))
        if x.get("module") == INTRO:
            if not v.get("introduction"):
                raise ValueError("cette version n'a pas l'introduction générale")
        elif "module" in x and not any(e["module"] == x["module"] for e in versions[version].get("modules", [])):
            raise ValueError("cette version ne contient pas le module de cet objectif")
        if "module" not in x:   # un module retenu apporte ses objectifs ajoutés
            for o in a["objectifs"]:
                if o["module"] == ident and not o.get("retire"):
                    o.setdefault("retenu_par", {}).setdefault(version, None)
    _ecrire(d, a)


def retirer(d: Path, ident: str):
    a = charger(d)
    n = next((n for n in a["notions"] if n["ref"] == ident), None)
    if n:
        _affecter(d, a, ident, set(), None, False)
        a["retouches"]["notions"].pop(ident, None)
        n["retire"] = True
        return _ecrire(d, a)
    x = _trouver(a, ident)
    if "module" in x:
        _refuser_si_cite(d, ident, "le retirer")
    x["retire"] = True
    if "module" not in x:
        for o in a["objectifs"]:
            if o["module"] == ident:
                o["retire"] = True
    _ecrire(d, a)
