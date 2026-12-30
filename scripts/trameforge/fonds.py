"""TrameForge — travailler sur le fonds depuis la page : modules, objectifs, notions, approches et variantes.

``trame/fonds.yaml`` fait foi : la page le lit et l'écrit, et peu importe qu'un élément vienne d'un classeur importé, de la
page ou d'une modification à la main. Il contient :

- ``notions`` : une par section de la source, plus celles prises ailleurs (``H.x``) ;
- ``modules``, chacun avec ses ``objectifs`` (``obj-12.03``). Un numéro ne change pas et ne resservira jamais, même si
  l'élément est retiré, car des questions ou des fiches peuvent le citer (``numeros_retires``) ;
- ``introduction`` : le module ``m00``. Il a ses objectifs (``obj-00.xx``) mais reste hors de ``modules`` : il ne compte pas
  dans la numérotation que voient les étudiants. Chaque version dit si elle le donne à part, ou au début d'un module ;
- ``objectifs_libres`` : ceux qui attendent leur module, avec un numéro provisoire ``obj-ar.xx`` (« à rattacher ») ;
- ``prevus`` : les modules à faire. Un nom suffit pour y ranger des objectifs et des notions ; un numéro vient à la création ;
- ``chapitres`` : le nom des chapitres de la source, par numéro (« II » ou « 2 ») ;
- ``parties`` : les grandes parties du cours, dans l'ordre d'affichage.

Ce que chaque version fait d'un module ou d'un objectif est dans le fichier de la version (voir ``decisions.py``).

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
import decisions as DE  # noqa: E402
from statuts import section_de  # noqa: E402

FICHIER = "fonds.yaml"
INTRO = "m00"


def charger(d: Path) -> dict:
    """Le fonds tel qu'il est écrit, avec toutes ses parties."""
    f = DE.lire(d / FICHIER) or {}
    for k in ("notions", "modules", "objectifs_libres", "prevus", "numeros_retires"):
        f[k] = f.get(k) or []
    f.setdefault("introduction", None)
    for m in tous(f, histoire=True):
        m["notions"], m["objectifs"] = m.get("notions") or [], m.get("objectifs") or []
        for o in m["objectifs"]:
            o.setdefault("num", f"{int(o['id'][4:6])}.{int(o['id'][7:])}")
    return f


def _ecrire(d: Path, f: dict):
    DE.ecrire(d / FICHIER, {k: v for k, v in f.items() if v or k not in ("introduction", "chapitres", "objectifs_libres", "prevus", "numeros_retires")})


def tous(fonds: dict, histoire: bool = False) -> list:
    """Les modules où l'on peut ranger quelque chose : ceux du fonds et l'introduction."""
    return [m for m in fonds["modules"] if histoire or m["id"] != "histoire"] + ([fonds["introduction"]] if fonds.get("introduction") else [])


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


def _une_ligne(t) -> str:
    return re.sub(r"\s+", " ", str(t or "")).strip()


def _numero(prefixe: str, pris) -> int:
    return max([int(i[len(prefixe):]) for i in pris if re.fullmatch(re.escape(prefixe) + r"\d+", i)] or [0]) + 1


def _objectifs(f: dict) -> list:
    """(objectif, liste qui le contient, module) pour tous les objectifs, ceux qui attendent un module compris."""
    return [(o, m["objectifs"], m["id"]) for m in tous(f, histoire=True) for o in m["objectifs"]] + \
           [(o, f["objectifs_libres"], None) for o in f["objectifs_libres"]]


def _pris(f: dict) -> set:
    """Tous les identifiants d'objectif déjà utilisés un jour."""
    return {o["id"] for o, _, _ in _objectifs(f)} | set(f["numeros_retires"])


def citations(d: Path, ident: str) -> list:
    """Fichiers du cours et des outils qui citent cet identifiant : le changer casserait leur lien. Les statuts et
    l'historique des versions ne comptent pas : ils se mettent à jour tout seuls."""
    motif, sortie = re.compile(re.escape(ident).encode() + rb"(?!\d)"), []
    donnees = d.parents[2]
    propres = {FICHIER, "import_signalements.yaml", "export_trame.xlsx"}
    for racine in (d.parent, donnees / "quizforge", donnees / "capsuleforge", donnees / "exoforge"):
        for f in sorted(racine.rglob("*")) if racine.is_dir() else ():
            if f.suffix.lower() not in (".yaml", ".json", ".csv", ".md", ".tex", ".txt", ".xlsx") or not f.is_file():
                continue
            if f.parent == d and f.name in propres or d / "sauvegardes" in f.parents:
                continue
            try:
                if f.suffix.lower() == ".xlsx":
                    with zipfile.ZipFile(f) as z:
                        vu = any(motif.search(z.read(n)) for n in z.namelist() if n.endswith(".xml"))
                elif f.parent == d / "versions":
                    vu = bool(motif.search(yaml.safe_dump(DE.hors_statuts(DE.lire(f) or {})).encode()))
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


def _changer(e: dict, champs: dict):
    for k, v in champs.items():
        if v in (None, "", []):
            e.pop(k, None)
        else:
            e[k] = v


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


def _prevu(f: dict, nom) -> str | None:
    nom = _une_ligne(nom) or None
    if nom and nom not in {x["nom"] for x in f["prevus"]}:
        raise ValueError(f"pas de module à faire nommé « {nom} »")
    return nom


def _ajouter_objectif(f: dict, module: str | None, champs: dict) -> dict:
    prefixe = _prefixe(module)
    n = _numero(prefixe, _pris(f))
    o = {"id": f"{prefixe}{n:02d}", **({"num": f"{int(module[1:])}.{n}"} if module else {}),
         **{k: v for k, v in champs.items() if v is not None}, "ajoute_le": date.today().isoformat()}
    (_module(f, module)["objectifs"] if module else f["objectifs_libres"]).append(o)
    return o


def _module(f: dict, ident) -> dict:
    m = next((m for m in tous(f, histoire=True) if m["id"] == ident), None)
    if m is None:
        raise ValueError(f"« {ident} » n'est pas dans le fonds")
    return m


def objectif(d: Path, versions: dict, p: dict) -> dict:
    """Crée ou modifie un objectif, le rattache à un module ou l'en change. Aucune version n'est nécessaire : celles qui
    contiennent le module ne prennent un nouvel objectif que si ``partout`` est demandé."""
    f, champs, ident = charger(d), _champs_objectif(p), p.get("id") or None
    module = p.get("module") or None
    champs["prevu"] = None if module else _prevu(f, p.get("prevu"))
    if module:
        _module(f, module)
    for o, _, _ in _objectifs(f):
        if o["id"] != ident and _cle(o.get("texte")) == _cle(champs["texte"]):
            raise ValueError(f"cet objectif existe déjà : {o['id']}")
    if not ident:
        o = _ajouter_objectif(f, module, champs)
        _ecrire(d, f)
        DE.nouvel_objectif(d, module, [o["id"]], bool(p.get("partout")))
        return {"id": o["id"]}
    o, _, actuel = next((x for x in _objectifs(f) if x[0]["id"] == ident), (None, None, None))
    if o is None:
        raise ValueError(f"« {ident} » n'est pas dans le fonds")
    if actuel != module and not ident.startswith(_prefixe(module)):
        _refuser_si_cite(d, ident, "changer son numéro")
    _changer(o, champs)
    o["exigible"] = champs["exigible"]
    nouveau = ident if actuel == module else _rattacher(f, ident, module)
    _ecrire(d, f)
    if nouveau != ident:
        DE.oublier(d, [ident])
        DE.nouvel_objectif(d, module, [nouveau], bool(p.get("partout")))
    return {"id": nouveau, **({"ancien": ident} if nouveau != ident else {})}


def _rattacher(f: dict, ident: str, module: str | None) -> str:
    """Donne à un objectif le module voulu, donc un nouveau numéro ; l'ancien ne resservira pas."""
    o, liste, _ = next(x for x in _objectifs(f) if x[0]["id"] == ident)
    prefixe = _prefixe(module)
    n = _numero(prefixe, _pris(f))
    liste.remove(o)
    f["numeros_retires"].append(ident)
    o = {**o, "id": f"{prefixe}{n:02d}", "anciens": [*(o.get("anciens") or []), ident]}
    o.pop("num", None)
    if module:
        o["num"] = f"{int(module[1:])}.{n}"
        o.pop("prevu", None)
    (_module(f, module)["objectifs"] if module else f["objectifs_libres"]).append(o)
    return o["id"]


def _refs(f: dict, texte) -> list:
    """« I.1 ; I.2 ; V.3.5 » : des notions du fonds, ou une partie de l'une d'elles."""
    par, l = {n["ref"]: n for n in f["notions"]}, []
    for r in (_une_ligne(t) for t in re.split(r"[;,\n]", str(texte or ""))):
        if not r or r in l:
            continue
        n = par.get(_section(r))
        if n is None:
            raise ValueError(f"notion inconnue : « {r} ». Écris-la d'abord dans « Notions »")
        if r != n["ref"] and r not in {s["ref"] for s in n.get("sous_sections") or []}:
            raise ValueError(f"« {r} » n'est pas une partie connue de {n['ref']}. Ajoute-la d'abord dans « Notions »")
        l.append(r)
    return l


def _ranger_partie(f: dict, ident: str, nom: str):
    """Range un module dans une grande partie du cours, créée au besoin ; une partie vidée disparaît."""
    l = f.get("parties") or []
    if not l:                                            # ancienne écriture : la partie est notée sur chaque module
        for m in f["modules"]:
            if m.get("partie"):
                x = next((x for x in l if x["titre"] == m["partie"]), None)
                if x is None:
                    l.append(x := {"titre": m["partie"], "modules": []})
                x["modules"].append(m["id"])
    actuelle = next((x for x in l if ident in (x.get("modules") or [])), None)
    if _cle(actuelle["titre"] if actuelle else "") == _cle(nom):
        return
    if actuelle:
        actuelle["modules"].remove(ident)
    if nom:
        x = next((x for x in l if _cle(x["titre"]) == _cle(nom)), None)
        if x is None:
            l.append(x := {"titre": nom, "modules": []})
        x["modules"] = sorted([*(x.get("modules") or []), ident])
    f["parties"] = [x for x in l if x.get("modules")]


def _neuf(f: dict, champs: dict, introduction: bool = False) -> str:
    """Ajoute un module vide au fonds et rend son identifiant."""
    if introduction and f["introduction"]:
        raise ValueError("ce cours a déjà une introduction générale")
    num = 0 if introduction else _numero("m", {m["id"] for m in f["modules"]} | set(f["numeros_retires"]))
    m = {"id": f"m{num:02d}", "num": num, **{k: v for k, v in champs.items() if v}, "ajoute_le": date.today().isoformat(),
         "notions": [], "objectifs": []}
    if num:
        f["modules"].append(m)
    else:
        f["introduction"] = m
    return m["id"]


def plan_modules(d: Path, texte) -> dict:
    """Crée plusieurs modules d'un coup. Une ligne : un module ; une ligne qui commence par un tiret : un objectif du
    module au-dessus ; une ligne qui commence par # : la grande partie du cours où vont les modules suivants. Ce qui est
    déjà dans le fonds est laissé tel quel : la même liste, complétée, peut être recollée."""
    f, partie, faits, objs, deja, ici = charger(d), "", [], [], [], None
    titres = {_cle(m["titre"]): m["id"] for m in tous(f)}
    textes = {_cle(o.get("texte")): m for o, _, m in _objectifs(f)}
    for i, brut in enumerate(str(texte or "").splitlines(), 1):
        t = _une_ligne(brut)
        if not t:
            continue
        if t.startswith("#"):
            partie, ici = t.lstrip("# "), None
        elif t[0] in "-•–":
            t = t[1:].strip()
            if not t:
                continue
            if not ici:
                raise ValueError(f"ligne {i} : « {t} » commence par un tiret, c'est donc un objectif, mais il n'y a pas de module "
                                 + (f"au-dessus de lui dans « {partie} »" if partie else "au-dessus de lui") + ". Si c'est un module, enlève le tiret")
            if _cle(t) in textes:
                if textes[_cle(t)] != ici:
                    raise ValueError(f"ligne {i} : cet objectif existe déjà dans un autre module, « {t} »")
                deja.append(t)
                continue
            textes[_cle(t)] = ici
            objs.append((ici, _ajouter_objectif(f, ici, {"texte": t, "statut": "noyau", "exigible": True})["id"]))
        elif _cle(t) in titres:
            ici = titres[_cle(t)]
            deja.append(t)
        else:
            ici = titres[_cle(t)] = _neuf(f, {"titre": t})
            faits.append(ici)
            if partie:
                _ranger_partie(f, ici, partie)
    if not faits and not objs:
        raise ValueError("tout est déjà dans le fonds : rien à créer" if deja else "écris au moins un module, un par ligne")
    _ecrire(d, f)
    for m in {m for m, _ in objs} - set(faits):          # un objectif de plus n'entre pas tout seul dans les versions
        DE.nouvel_objectif(d, m, [o for x, o in objs if x == m], False)
    return {"id": (faits or [objs[0][0]])[0], "modules": faits, "objectifs": [o for _, o in objs], "deja": deja}


_REF = re.compile(r"(Annexe\s+[A-Za-z0-9]+|[A-Za-z0-9]+(?:\.[0-9]+)+)\.?[\s:–-]+(\S.*)", re.I)


_CHAPITRE = re.compile(r"(?:chapitre\s+)?([IVXLC]+|\d{1,2})(?:\.\s*|\s*[:–-]\s*|\s+)(\S.*)")


def chapitres(d: Path, noms: dict) -> dict:
    """Le nom des chapitres de la source : {« II » ou « 2 » : nom}. Un nom vide s'efface."""
    f = charger(d)
    connus = {n["ref"].split(".")[0] for n in f["notions"] if "." in n["ref"] and not n["ref"].startswith("H.")}
    l = dict(f.get("chapitres") or {})
    for k, nom in (noms or {}).items():
        if k not in connus:
            raise ValueError(f"aucune notion ne commence par « {k} »")
        l.pop(k, None)
        if _une_ligne(nom):
            l[k] = _une_ligne(nom)
    f["chapitres"] = l
    _ecrire(d, f)
    return {"id": "", "chapitres": l}


def plan_notions(d: Path, texte) -> dict:
    """Crée d'un coup les notions de la source principale, d'après son sommaire : « I.2 Description du mouvement », une
    section par ligne ; « I.2.1 … » est une partie de I.2. « II Déformations » donne son nom au chapitre."""
    f = charger(d)
    noms, neufs = {str(k): v for k, v in (f.get("chapitres") or {}).items()}, []
    par, faits, laisses, deja = {n["ref"]: n for n in f["notions"]}, [], [], []
    for i, brut in enumerate(str(texte or "").splitlines(), 1):
        t = _une_ligne(brut)
        if not t:
            continue
        m = _REF.fullmatch(t)
        if m is None:
            c = _CHAPITRE.fullmatch(t)
            if c is None:
                laisses.append(t)
            elif c[1] not in noms:
                noms[c[1]] = c[2]
                neufs.append(c[1])
            continue
        ref = re.sub(r"^annexe\s+", "Annexe ", m[1], flags=re.I)
        titre = m[2]
        if ref.upper().startswith("H."):
            raise ValueError(f"ligne {i} : « {ref} » est réservé aux notions prises hors de la source principale")
        sec = _section(ref)
        if ref == sec:
            if ref in par and _cle(par[ref].get("titre")) == _cle(titre):
                deja.append(ref)
                continue
            if ref in par:
                raise ValueError(f"ligne {i} : la notion {ref} existe déjà, « {par[ref].get('titre')} »")
            par[ref] = {"ref": ref, "titre": titre, "ajoute_le": date.today().isoformat()}
            f["notions"].append(par[ref])
            f["numeros_retires"] = [x for x in f["numeros_retires"] if x != ref]
        else:
            if sec not in par:
                raise ValueError(f"ligne {i} : écris d'abord la section {sec}, avant sa partie {ref}")
            l = par[sec].setdefault("sous_sections", [])
            if any(s["ref"] == ref and _cle(s.get("titre")) == _cle(titre) for s in l):
                deja.append(ref)
                continue
            if any(s["ref"] == ref for s in l):
                raise ValueError(f"ligne {i} : {ref} existe déjà")
            l.append({"ref": ref, "titre": titre})
        faits.append(ref)
    connus = {n["ref"].split(".")[0] for n in f["notions"]}
    neufs = [k for k in neufs if k in connus]            # un chapitre sans section n'est pas gardé
    if not faits and not neufs and deja:
        raise ValueError("tout est déjà dans le fonds : rien à créer")
    if not faits and not neufs:
        raise ValueError("aucune section reconnue : chaque ligne commence par son numéro, par exemple « I.2 Description du mouvement »")
    f["chapitres"] = {k: v for k, v in noms.items() if k in connus}
    _ecrire(d, f)
    return {"id": _section(faits[0]) if faits else "", "notions": faits, "laisses": laisses, "deja": deja, "chapitres": neufs}


def rattacher(d: Path, liste: dict) -> dict:
    """Range d'un coup plusieurs notions, chacune dans un module : {notion: module}. Les modules qui les couvrent déjà restent."""
    f, changes, faits = charger(d), set(), []
    par = {n["ref"]: n for n in f["notions"]}
    connus = {m["id"]: m for m in tous(f, histoire=True)}
    for ref, mid in (liste or {}).items():
        if not mid:
            continue
        if ref not in par or mid not in connus:
            raise ValueError(f"notion ou module inconnu : « {ref} », « {mid} »")
        deja = {m["id"] for m in connus.values() if any(_section(r) == ref for r in m.get("notions") or [])}
        changes |= set(_affecter(f, par[ref], deja | {mid}, None, False) or ())
        faits.append(ref)
    if not faits:
        raise ValueError("choisis au moins un module")
    _ecrire(d, f)
    DE.redire(d, f, changes)
    return {"id": faits[0], "notions": faits}


def module(d: Path, versions: dict, p: dict) -> dict:
    """Crée ou modifie un module. Aucune version n'est nécessaire : l'onglet « Préparer un choix » l'ajoute à une version."""
    f, ident = charger(d), p.get("id") or None
    titre = _une_ligne(p.get("titre"))
    if not titre:
        raise ValueError("donne un titre au module")
    for m in tous(f):
        if m["id"] != ident and _cle(m["titre"]) == _cle(titre):
            raise ValueError(f"ce module existe déjà : {m['id']}")
    prevu = _prevu(f, p.get("prevu"))
    connus = {m.get("num") for m in tous(f) if m["id"] != ident}
    champs = {"titre": titre, "remarques": _une_ligne(p.get("remarques")) or None}
    for k, nom in (("prerequis", "prérequis"), ("un_rappel_suffit_pour", "un rappel suffit pour")):
        champs[k] = _une_ligne(p.get(k)) or None
        # « 7 ; 8 si déduite du lagrangien », « 7 : dérivée convective seule (7.1) » : seul le début de chaque morceau compte
        for t in (champs[k] or "").split(";"):
            for n in re.findall(r"\d+", re.split(r"[:(]|\bsi\b|\bpar\b|\ben\b", t)[0]):
                if int(n) not in connus:
                    raise ValueError(f"{nom} : pas de module {n} dans le fonds" if int(n) != _num(ident) else f"{nom} : un module ne se demande pas lui-même")
    libres = {o["id"] for o in f["objectifs_libres"]}
    choisis = [i for i in p.get("objectifs") or [] if i in libres]
    textes = [t for t in (_une_ligne(re.sub(r"^\s*[-•]\s*", "", x)) for x in str(p.get("nouveaux") or "").splitlines()) if t]
    deja = {_cle(o.get("texte")): o["id"] for m in tous(f) for o in m.get("objectifs") or []}
    deja.update({_cle(o.get("texte")): o["id"] for o in f["objectifs_libres"]})
    for t in textes:
        if _cle(t) in deja:
            raise ValueError(f"cet objectif existe déjà : {deja[_cle(t)]}. Modifie-le, ou choisis-le dans la liste")
    if len({_cle(t) for t in textes}) < len(textes):
        raise ValueError("le même objectif est écrit deux fois")
    for i in choisis:
        _refuser_si_cite(d, i, "changer son numéro")
    refs = _refs(f, p["notions"]) if p.get("notions") is not None else None
    if ident:
        _changer(_module(f, ident), champs)
    else:
        ident = _neuf(f, champs, bool(p.get("introduction")))
    if p.get("partie") is not None and ident != INTRO:
        _ranger_partie(f, ident, _une_ligne(p["partie"]))
    faits = [_rattacher(f, i, ident) for i in choisis]
    faits += [_ajouter_objectif(f, ident, {"texte": t, "statut": "noyau", "exigible": True})["id"] for t in textes]
    changes = set()
    if refs is not None and refs != _module(f, ident)["notions"]:
        _module(f, ident)["notions"] = refs
        changes.add(ident)
        for n in f["notions"]:
            if n["ref"] in {_section(r) for r in refs}:
                _changer(n, {"prevu": None, "hors_module": None})
    if prevu:       # le module à faire est fait : ce qui l'attendait encore le rejoint
        for n in f["notions"]:
            if n.get("prevu") == prevu:
                changes |= _affecter(f, n, {ident}, None, False)
        for o in f["objectifs_libres"]:
            if o.get("prevu") == prevu:
                o.pop("prevu")
        f["prevus"] = [x for x in f["prevus"] if x["nom"] != prevu]
    _ecrire(d, f)
    # les objectifs joints maintenant à un module déjà au programme : à retenir version par version
    DE.oublier(d, choisis)
    if p.get("id"):
        DE.nouvel_objectif(d, ident, faits, False)
    DE.redire(d, f, changes)
    return {"id": ident, "objectifs": faits}


def _num(ident) -> int:
    return int(ident[1:]) if ident and re.fullmatch(r"m\d+", ident) else -1


def prevu(d: Path, p: dict) -> dict:
    """Nomme, renomme ou enlève un module à faire."""
    f, ancien, nom = charger(d), p.get("ancien") or None, _une_ligne(p.get("nom"))
    if ancien:
        _prevu(f, ancien)
    ranges = [o for o in f["objectifs_libres"] if ancien and o.get("prevu") == ancien]
    notions_ = [n for n in f["notions"] if ancien and n.get("prevu") == ancien]
    if p.get("retirer"):
        if ranges or notions_:
            raise ValueError(f"« {ancien} » contient encore {len(ranges)} objectif(s) et {len(notions_)} notion(s) : "
                             f"range-les ailleurs d'abord")
        f["prevus"] = [x for x in f["prevus"] if x["nom"] != ancien]
    else:
        if not nom:
            raise ValueError("donne un nom au module à faire")
        if _cle(nom) in {_cle(x["nom"]) for x in f["prevus"] if x["nom"] != ancien}:
            raise ValueError(f"« {nom} » est déjà dans la liste")
        x = next((x for x in f["prevus"] if x["nom"] == ancien), None)
        if x is None:
            x = {}
            f["prevus"].append(x)
        x["nom"] = nom
        _changer(x, {"remarque": _une_ligne(p.get("remarque"))})
        for y in ranges + notions_:
            y["prevu"] = nom
    _ecrire(d, f)
    return {"id": nom or ancien}


def _affecter(f: dict, n: dict, voulus: set, nom_prevu: str | None, hors_module: bool) -> set:
    """Écrit où va une notion : des modules, un module à faire, ou aucun par choix. Rend les modules changés."""
    changes = set()
    for m in tous(f, histoire=True):
        avant = list(m["notions"])
        _relier(m, n["ref"], m["id"] in voulus)
        if m["notions"] != avant:
            changes.add(m["id"])
    _changer(n, {"prevu": None if voulus else nom_prevu, "hors_module": bool(hors_module and not voulus and not nom_prevu) or None})
    return changes


def _sources(texte) -> dict:
    """« Poly de X : ch. 5 », une source par ligne."""
    l = [_une_ligne(t).removesuffix(" :").partition(" : ") for t in str(texte or "").splitlines() if _une_ligne(t)]
    return {nom.strip(): ou.strip() for nom, _, ou in l}


def notion(d: Path, p: dict) -> dict:
    """Crée une notion hors de la source principale, ou en modifie une ; dit où elle va. Le statut des modules touchés se
    redéduit alors dans chaque version."""
    f, ref = charger(d), p.get("ref") or None
    voulus = set(p.get("modules") or [])
    inconnus = voulus - {m["id"] for m in tous(f, histoire=True)}
    if inconnus:
        raise ValueError(f"module inconnu : {', '.join(sorted(inconnus))}")
    champs = {"titre": _une_ligne(p.get("titre")), "supports": _sources(p.get("sources")) or None,
              "remarques": _une_ligne(p.get("remarques")) or None}
    if not champs["titre"]:
        raise ValueError("donne un titre à la notion")
    if not ref:
        for n in f["notions"]:
            if _cle(n.get("titre")) == _cle(champs["titre"]):
                raise ValueError(f"cette notion existe déjà : {n['ref']}")
        ref = f"H.{_numero('H.', {n['ref'] for n in f['notions']} | set(f['numeros_retires']))}"
        n = {"ref": ref, "tome": "hors source", "ajoute_le": date.today().isoformat()}
        f["notions"].append(n)
    else:
        n = next((n for n in f["notions"] if n["ref"] == ref), None)
        if n is None:
            raise ValueError(f"notion inconnue : « {ref} »")
    _changer(n, champs)
    changes = _affecter(f, n, voulus, _prevu(f, p.get("prevu")), bool(p.get("hors_module")))
    _ecrire(d, f)
    DE.redire(d, f, changes)
    return {"id": ref}


def chemins_du_module(d: Path, versions: dict, mid: str, genre: str, liste: list) -> dict:
    """Écrit les approches ou les variantes d'un module (la liste entière)."""
    f = charger(d)
    if genre not in ("approches", "variantes") or not mid:
        raise ValueError("choisis un module, et « approche » ou « variante »")
    m = _module(f, mid)
    _changer(m, {genre: _liste_chemins(m, versions, genre, liste)})
    _ecrire(d, f)
    return {"id": mid}


def chemin_transverse(d: Path, versions: dict, genre: str, ancien: str | None, nom: str, liste: list) -> dict:
    """La même chose vue dans l'autre sens : une approche ou une variante, et tous les modules qui la proposent."""
    nom = _une_ligne(nom)
    if genre not in ("approches", "variantes") or not nom:
        raise ValueError("donne un nom")
    voulus, f, change = {x["module"]: x for x in liste or []}, charger(d), 0
    for m in tous(f):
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
        _changer(m, {genre: propres})
        change += 1
    if voulus:
        raise ValueError(f"module inconnu : {', '.join(voulus)}")
    if not change:
        raise ValueError("coche au moins un module")
    _ecrire(d, f)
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


def retirer(d: Path, versions: dict, ident: str):
    """Retire un élément du fonds. Refusé s'il est cité, ou s'il sert encore à une version : le numéro ne resservira pas."""
    f = charger(d)
    n = next((n for n in f["notions"] if n["ref"] == ident), None)
    o, liste, module = next((x for x in _objectifs(f) if x[0]["id"] == ident), (None, None, None))
    if n:
        dits = [v.get("titre") or v["id"] for v in versions.values() if any(_section(r) == ident for r in [*(v.get("notions") or {}), *(k for e in v.get("modules") or [] for k in e.get("sauf") or {} if not k.startswith("obj-"))])]
        if dits:
            raise ValueError(f"{ident} a un statut dans {', '.join(dits[:3])}{'…' if len(dits) > 3 else ''} : elle reste dans le fonds")
        changes = _affecter(f, n, set(), None, False)
        f["notions"].remove(n)
        f["numeros_retires"].append(ident)
        _ecrire(d, f)
        return DE.redire(d, f, changes)
    if o:
        _refuser_si_cite(d, ident, "le retirer")
        liste.remove(o)
        f["numeros_retires"].append(ident)
        _ecrire(d, f)
        return DE.oublier(d, [ident])
    m = _module(f, ident)
    pris = [v.get("titre") or v["id"] for v in versions.values()
            if (v.get("introduction") if ident == INTRO else any(e["module"] == ident for e in v.get("modules", [])))]
    if pris:
        raise ValueError(f"ce module est dans {', '.join(pris[:3])}{'…' if len(pris) > 3 else ''} : retire-le d'abord de ces versions")
    if m["notions"]:
        raise ValueError(f"ce module couvre encore {', '.join(m['notions'][:4])} : rattache d'abord ces notions ailleurs")
    for x in m["objectifs"]:
        _refuser_si_cite(d, x["id"], "le retirer")
    if ident == INTRO:
        f["introduction"] = None
    else:
        f["modules"].remove(m)
    f["numeros_retires"] += [ident] * (ident != INTRO) + [x["id"] for x in m["objectifs"]]
    _ecrire(d, f)
    DE.oublier(d, [ident, *(x["id"] for x in m["objectifs"])])
