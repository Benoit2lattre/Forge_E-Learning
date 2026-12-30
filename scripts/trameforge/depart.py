"""TrameForge — démarrer la trame d'un cours qui n'en a pas : une trame vide, à remplir dans la page, ou l'import
d'un classeur Excel (le classeur modèle, ou une carte déjà remplie). Dans les deux cas, les fichiers YAML font ensuite foi.

Utilisé par la page « Trame du cours ». Rien n'est remplacé : un classeur ou une trame qui existe est laissé tel quel.

Licence : GPL v3.
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
for _d in (ICI, ICI.parent / "commun"):
    sys.path.insert(0, str(_d))
import chemins  # noqa: E402


def _dossier(cours: str) -> Path:
    for racine in (chemins.DATA / "cours", chemins.DONNEES / "cours"):
        if cours and Path(cours).name == cours and (racine / cours / "cours.yaml").is_file():
            return racine / cours
    raise ValueError(f"cours inconnu : « {cours} »")


def _rel(f: Path) -> str:
    return str(f.relative_to(chemins.RACINE)).replace("\\", "/")


def etat(cours: str) -> dict:
    """Le cours a-t-il une trame, sinon quels classeurs peut-on importer ?"""
    d = _dossier(cours)
    return {"ok": True, "dossier": _rel(d), "trame": (d / "trame" / "fonds.yaml").is_file(),
            "classeurs": [f.name for f in sorted(d.glob("*.xlsx")) if not f.name.startswith("~")]}


def vierge(cours: str, p: dict) -> dict:
    """Une trame vide : la source principale, un premier cadre et une première version."""
    import cadres
    return {"ok": True, **cadres.commencer(_dossier(cours) / "trame", p)}


def modele(cours: str) -> dict:
    import modele_carte
    f = _dossier(cours) / f"carte_{cours}.xlsx"
    if f.exists():
        raise ValueError(f"{f.name} existe déjà : ouvrez-le ou importez-le")
    modele_carte.creer(f)
    return {"ok": True, "chemin": _rel(f)}


def importer(cours: str, fichier: str) -> dict:
    import import_carte as I
    d = _dossier(cours)
    if (d / "trame" / "fonds.yaml").exists():
        raise ValueError("ce cours a déjà une trame : elle n'est pas remplacée")
    src = d / Path(fichier).name
    try:
        fonds, cadres, versions, sig = I.importer(src)
        if not fonds["modules"] or not versions:
            raise ValueError(f"{src.name} : " + ("l'onglet Modules est vide" if not fonds["modules"] else
                                                 "aucune version n'a de statut rempli") + ". Remplissez-le, enregistrez, puis réessayez.")
        I.main([str(src)])
    except SystemExit as e:
        raise ValueError(str(e)) from None
    except (zipfile.BadZipFile, KeyError) as e:
        raise ValueError(f"{src.name} n'a pas pu être lu ({type(e).__name__})") from None
    except PermissionError:
        raise ValueError(f"{src.name} est occupé : enregistrez-le et fermez-le dans Excel, puis réessayez") from None
    return {"ok": True, "modules": len(fonds["modules"]), "versions": len(versions), "signalements": sig}
