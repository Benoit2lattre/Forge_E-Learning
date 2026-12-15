"""Forge E-Learning — versions des conversions QuizForge et registre d'une édition (ou d'un cours).

Une conversion faite pour un cours devient une **version** : un dossier ``quiz/<classeur>/S03_v2/`` (séance si un
plan est demandé, numéro qui s'incrémente par classeur) sous l'édition, ou sous le cours pour un extrait commun à
plusieurs déclinaisons, avec des fichiers au nom explicite et une fiche ``version.yaml`` (date, classeur et son
empreinte, réglages, noms des questions). Rien n'est écrasé ; une reconversion sans changement du classeur ni des
réglages ne crée pas de version (« identique à v2 »).

Le **registre** (``registre.yaml`` du même dossier) a une ligne par version, que l'atelier et DiagForge complètent :
convertie → importée dans Moodle → passée → bilan fait (ou abandonnée), avec dates, test Moodle, bilans, remarques.
DiagForge reconnaît la version d'un bilan d'après les noms des questions de l'export XML de Moodle.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from pathlib import Path

import chemins

FICHIER = "registre.yaml"
ETATS = ("convertie", "importee", "passee", "bilan", "abandonnee")
LIBELLES = {"convertie": "convertie", "importee": "importée dans Moodle", "passee": "passée par les étudiants",
            "bilan": "bilan fait", "abandonnee": "abandonnée"}


def _yaml():
    import yaml
    return yaml


def rel(p) -> str:
    try:
        return Path(p).resolve().relative_to(chemins.RACINE).as_posix()
    except ValueError:
        return str(Path(p).resolve())


def absolu(chemin) -> Path:
    p = Path(chemin)
    return p if p.is_absolute() else chemins.RACINE / p


def maintenant() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


# --------------------------------------------------------------------------------------------- dossier et registre
def base(r: dict) -> Path:
    """Dossier du registre pour des réglages de cours (``cours_options.resoudre``) : l'édition, sinon le cours."""
    import cours_options  # noqa: F401  (met scripts/forge sur le chemin d'import)
    import cours as K
    c = K.trouver(r["cours"])
    d = K.dossier_cours(c)
    return d / r["declinaison"] / r["edition"] if r.get("declinaison") and r.get("edition") else d


def lire(b: Path) -> dict:
    f = Path(b) / FICHIER
    if not f.is_file():
        return {"versions": []}
    d = _yaml().safe_load(f.read_text(encoding="utf-8")) or {}
    d.setdefault("versions", [])
    return d


def ecrire(b: Path, reg: dict):
    f = Path(b) / FICHIER
    f.parent.mkdir(parents=True, exist_ok=True)
    tete = ("# Registre des versions (Forge) : une ligne par conversion de quiz, paquet d'exercice ou capsule, complétée par AtelierForge et "
            "DiagForge ;\n# modifiable à la main (etat : convertie, importee, passee, bilan, abandonnee).\n")
    f.write_text(tete + _yaml().safe_dump(reg, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8",
                 newline="\n")


def tous() -> list[Path]:
    """Dossiers qui ont un registre, dans data/cours et donnees/cours."""
    out = []
    for r in (chemins.DATA / "cours", chemins.DONNEES / "cours"):
        if r.is_dir():
            out += sorted(f.parent for f in r.rglob(FICHIER))
    return out


# --------------------------------------------------------------------------------------------- versions
def empreinte_fichier(f: Path) -> str:
    return hashlib.md5(Path(f).read_bytes()).hexdigest()


def empreinte(f: Path, reglages: dict) -> str:
    return hashlib.md5((empreinte_fichier(f) + json.dumps(reglages, sort_keys=True, ensure_ascii=False,
                                                          default=str)).encode("utf-8")).hexdigest()[:16]


DOSSIERS = {"quiz": "quiz", "exercice": "exercices", "capsule": "capsules"}


def genre(v: dict) -> str:
    return v.get("genre") or "quiz"


def nom_source(v: dict) -> str:
    """Nom de ce qui est versionné : classeur (quiz), identifiant de la fiche (exercice) ou dossier de la capsule."""
    return v.get("nom") or Path(v.get("classeur") or v.get("source") or "").stem


def preparer(b: Path, classeur: Path, seance, emp: str, genre_: str = "quiz", nom: str | None = None) -> dict:
    """Prochaine version d'un classeur ou d'une fiche (dossier, numéro, libellé) ; ``identique`` si une version a déjà
    cette empreinte."""
    reg = lire(b)
    stem = nom or Path(classeur).stem
    miennes = [v for v in reg["versions"] if nom_source(v) == stem and genre(v) == genre_]
    for v in miennes:                               # empreinte de sa construction, ou d'une construction qui a donné le même contenu
        if (v.get("empreinte") == emp or emp in (v.get("empreintes") or [])) and absolu(v["dossier"]).is_dir():
            return {"identique": v}
    n = 1 + max([int(v.get("version") or 0) for v in miennes]
                + [int(m.group(1)) for d in (Path(b) / DOSSIERS[genre_] / stem).glob("*v*") if (m := re.search(r"v(\d+)$", d.name))]
                + [0])
    label = (f"S{int(seance):02d}_" if seance else "") + f"v{n}"
    d = Path(b) / DOSSIERS[genre_] / stem / label
    return {"identique": None, "version": n, "label": label, "dossier": d, "id": f"{stem}/{label}", "nom": stem}


# --------------------------------------------------------------------------------------------- contenu livré
# Une version n'a de sens que si ce que reçoivent les étudiants change. L'empreinte d'entrée (fichier, réglages, code)
# évite de refaire une construction inutile ; quand elle a changé, on compare après construction le contenu des
# fichiers livrés (paquets SCORM fichier par fichier, PDF) à celui de la dernière version : s'il est le même, aucune
# version n'est rangée et l'empreinte d'entrée est retenue sur la version existante. Ce qui ne dépend que de la
# construction ne compte pas : fins de ligne (Windows ou Linux), numéro de version dans les noms et identifiants,
# dates et identifiant d'un PDF.
TEXTES = (".html", ".htm", ".xml", ".xsd", ".js", ".css", ".json", ".txt", ".svg", ".md", ".vtt", ".srt", ".yaml")


def _sans_label(t, label: str | None):
    if not label:
        return t
    if isinstance(t, bytes):
        return re.sub(rb"_" + re.escape(label.encode()) + rb"(?![0-9])", b"", t)
    return re.sub(r"_" + re.escape(label) + r"(?![0-9])", "", t)


def _norme(nom: str, data: bytes, label: str | None) -> bytes:
    n = nom.lower()
    if n.endswith(TEXTES):
        return _sans_label(data.replace(b"\r\n", b"\n"), label)
    if n.endswith(".pdf"):
        data = re.sub(rb"/(CreationDate|ModDate) ?\([^)]*\)", b"", data)
        return re.sub(rb"/ID ?\[ ?<[0-9A-Fa-f]*> ?<[0-9A-Fa-f]*> ?\]", b"", data)
    return data


def contenu(fichiers, label: str | None = None) -> str | None:
    """Empreinte du contenu livré : chaque fichier (``.zip`` : chaque fichier du zip), normalisé (voir plus haut) ;
    ``label`` est le numéro de version que portent les noms (``v8``)."""
    import zipfile
    h, vus = hashlib.md5(), False
    for f in sorted((Path(x) for x in fichiers), key=lambda x: _sans_label(x.name, label)):
        if not f.is_file():
            continue
        vus = True
        nom = _sans_label(f.name, label)
        if f.suffix.lower() == ".zip":
            with zipfile.ZipFile(f) as zf:
                for i in sorted(zf.infolist(), key=lambda i: i.filename):
                    if not i.is_dir():
                        h.update(f"{nom}/{_sans_label(i.filename, label)}|".encode()
                                 + hashlib.md5(_norme(i.filename, zf.read(i), label)).digest())
        else:
            h.update(f"{nom}|".encode() + hashlib.md5(_norme(f.name, f.read_bytes(), label)).digest())
    return h.hexdigest() if vus else None


def contenu_version(v: dict) -> str | None:
    """:func:`contenu` des fichiers rangés d'une version (hors ``version.yaml``)."""
    d = absolu(v["dossier"])
    if not d.is_dir():
        return None
    return contenu([f for f in d.iterdir() if f.is_file() and f.name != "version.yaml"], d.name)


def deja_livre(b: Path, genre_: str, nom: str, fichiers, label: str | None = None, emp: str | None = None) -> dict | None:
    """Dernière version (ordre du registre) de ``nom`` si elle a le même contenu livré que ``fichiers`` ; l'empreinte
    d'entrée ``emp`` lui est alors ajoutée (``empreintes``), pour que la prochaine construction identique soit évitée."""
    miennes = [v for v in lire(b)["versions"] if nom_source(v) == nom and genre(v) == genre_]
    if not miennes:
        return None
    der = miennes[-1]
    c = contenu(fichiers, label)
    if not c or contenu_version(der) != c:
        return None
    if emp and emp != der.get("empreinte") and emp not in (der.get("empreintes") or []):
        reg = lire(b)
        x = next(x for x in reg["versions"] if x.get("id") == der["id"])
        x["empreintes"] = (x.get("empreintes") or []) + [emp]
        ecrire(b, reg)
    return der


def enregistrer_exercice(b: Path, v: dict, fiche: Path, reglages: dict, emp: str, cours: str, genre_: str = "exercice"):
    """Fiche ``version.yaml`` et ligne du registre pour un paquet ExoForge (ou les paquets d'une capsule,
    ``genre_="capsule"``) copié dans le dossier de la version."""
    d = Path(v["dossier"])
    date = maintenant()
    infos = {"id": v["id"], "genre": genre_, "version": v["version"], "date": date, "cours": cours,
             "source": rel(fiche), "empreinte": emp, "reglages": reglages,
             "fichiers": sorted(x.name for x in d.iterdir() if x.is_file() and x.name != "version.yaml")}
    (d / "version.yaml").write_text(_yaml().safe_dump(infos, allow_unicode=True, sort_keys=False, width=110),
                                    encoding="utf-8", newline="\n")
    reg = lire(b)
    reg["versions"].append({"id": v["id"], "genre": genre_, "nom": v["nom"], "source": rel(fiche),
                            "version": v["version"], "dossier": rel(d), "date": date, "empreinte": emp,
                            "etat": "convertie", "dates": {"convertie": date}, "test_moodle": "", "bilans": [],
                            "utilisee_par": [], "remarques": ""})
    ecrire(b, reg)


def enregistrer(b: Path, v: dict, classeur: Path, reglages: dict, questions: list, seance, emp: str, cours: str):
    """Écrit ``version.yaml`` dans le dossier de la version et ajoute sa ligne au registre."""
    d = Path(v["dossier"])
    fichiers = sorted(x.name for x in d.iterdir() if x.is_file() and x.name != "version.yaml")
    fiche = {"id": v["id"], "version": v["version"], "date": maintenant(), "cours": cours, "classeur": rel(classeur),
             "empreinte_classeur": empreinte_fichier(classeur), "empreinte": emp, "seance": seance, "reglages": reglages,
             "fichiers": fichiers, "questions": [{"nom": str(q.get("titre")), "categorie": str(q.get("categorie"))}
                                                 for q in questions]}
    (d / "version.yaml").write_text(_yaml().safe_dump(fiche, allow_unicode=True, sort_keys=False, width=110),
                                    encoding="utf-8", newline="\n")
    reg = lire(b)
    reg["versions"].append({"id": v["id"], "genre": "quiz", "classeur": rel(classeur), "version": v["version"], "seance": seance,
                            "dossier": rel(d), "date": fiche["date"], "questions": len(questions), "empreinte": emp, "etat": "convertie",
                            "dates": {"convertie": fiche["date"]}, "test_moodle": "", "bilans": [], "utilisee_par": [],
                            "remarques": ""})
    ecrire(b, reg)


def modifier(b: Path, ident: str, champs: dict) -> dict:
    """Change l'état (daté du jour si aucune date n'est donnée), le test Moodle, les remarques, « utilisée par »."""
    reg = lire(b)
    v = next((x for x in reg["versions"] if x.get("id") == ident), None)
    if not v:
        raise ValueError(f"version inconnue : {ident}")
    if champs.get("etat"):
        if champs["etat"] not in ETATS:
            raise ValueError("état inconnu")
        v["etat"] = champs["etat"]
        v.setdefault("dates", {})[champs["etat"]] = str(champs.get("date") or maintenant())
    for k, maxi in (("test_moodle", 120), ("remarques", 1000)):
        if k in champs:
            t = str(champs[k] or "").strip()
            if len(t) > maxi:
                raise ValueError(f"{k} trop long")
            v[k] = t
    if "utilisee_par" in champs:
        v["utilisee_par"] = [str(x) for x in champs["utilisee_par"] or []][:20]
    ecrire(b, reg)
    return v


# --------------------------------------------------------------------------------------------- reconnaissance
def noms_xml(fichiers) -> set[str]:
    """Noms des questions d'exports Moodle XML (les questions « category » ne comptent pas)."""
    import xml.etree.ElementTree as ET
    noms = set()
    for f in fichiers or []:
        try:
            for q in ET.parse(f).getroot().iter("question"):
                if q.get("type") != "category":
                    t = q.find("name/text")
                    if t is not None and (t.text or "").strip():
                        noms.add(t.text.strip())
        except (ET.ParseError, OSError):
            continue
    return noms


def reconnaitre(noms: set, bases) -> dict | None:
    """Version dont les questions ressemblent le plus à ``noms`` : {base, version, score, manquantes, en_trop}."""
    if not noms:
        return None
    meilleure = None
    for b in bases:
        for v in lire(b)["versions"]:
            fv = absolu(v.get("dossier", "")) / "version.yaml"
            try:
                vn = {q["nom"] for q in (_yaml().safe_load(fv.read_text(encoding="utf-8")) or {}).get("questions") or []}
            except OSError:
                continue
            if not vn:
                continue
            commun = len(noms & vn)
            score = commun / len(noms | vn)
            if commun and (not meilleure or score > meilleure["score"]):
                meilleure = {"base": Path(b), "version": v, "score": score, "manquantes": len(vn - noms),
                             "en_trop": len(noms - vn)}
    return meilleure


def public(b: Path) -> bool:
    """Registre d'un cours de démonstration publié (donnees/cours) : lu, mais jamais réécrit par un bilan."""
    try:
        Path(b).resolve().relative_to((chemins.DONNEES / "cours").resolve())
        return True
    except ValueError:
        return False


def noter_bilan(b: Path, ident: str, bilan: Path | None, fiche: Path | None):
    if public(b):
        return
    reg = lire(b)
    v = next((x for x in reg["versions"] if x.get("id") == ident), None)
    if not v:
        return
    lien = {"date": maintenant(), "bilan": rel(bilan) if bilan else None, "fiche": rel(fiche) if fiche and fiche.is_file() else None}
    v.setdefault("bilans", []).append({k: x for k, x in lien.items() if x})
    if v.get("etat") != "abandonnee":
        v["etat"] = "bilan"
        v.setdefault("dates", {})["bilan"] = lien["date"]
    ecrire(b, reg)
