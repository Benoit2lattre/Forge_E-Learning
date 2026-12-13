#!/usr/bin/env python3
"""ExoForge — construit un exercice interactif à partir d'une fiche YAML.

Usage :
    python build.py exercices/<fiche>.yaml [--profil Ecole1] [--cours traction:ecole1-meca] [--auteur]
    (l'extension .yaml peut être omise)

--cours : profil de l'école de l'édition (cours[:déclinaison[/édition]]), si --profil n'est pas donné.

--profil (-p) : applique la charte (couleurs, police, jeu de couleurs LaTeX) de profils/<nom>/profil.yaml
                (nom, alias ou première lettre) ; sinon le profil de la fiche, ou le profil par défaut.

--langue en (-l) : construit aussi la version traduite (fiche.en.yaml, relue avec traduire.py) :
                dist/exoforge/<id>_en/ et <id>_en_scorm12.zip.

--auteur (-a) : affiche les outils auteur (emplacements audio, relevé des temps d'apparition, données tirées).

La fiche décrit des étapes (info, choix, numerique), l'encadré permanent (rappel), les données
tirées et calculées, les audios ; generique.py la vérifie et la construit.

Produit dans dist/exoforge/<id>/ :

    index.html            l'exercice autonome (s'ouvre dans un navigateur)
    imsmanifest.xml       manifeste SCORM 1.2

et dist/exoforge/<id>_scorm12.zip, prêt à déposer dans Moodle (activité SCORM).
"""
import re
import sys
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE.parent / "commun"))
import chemins  # noqa: E402


def style_profil(nom) -> str:
    """Renvoie un bloc ``<style>`` qui remplace les couleurs et la police du moteur par celles du profil.

    ``nom`` : fichier du profil, ou nom / alias / première lettre (même tolérance que QuizForge).
    Les rôles de couleur de la charte deviennent des variables CSS (``principal_clair`` → ``--principal-clair``).
    """
    import generique
    f = Path(nom) if Path(str(nom)).is_file() else generique.trouver_profil(nom)
    nom = chemins.nom_profil(f)
    charte = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("charte", {})
    couleurs = charte.get("couleurs") or {}
    # rôle dans la charte -> variable CSS de style/web/exercice.css (principal_clair -> --principal-clair)
    ROLES = ["principal", "principal_clair", "succes", "succes_clair", "erreur", "erreur_clair", "texte",
             "texte_secondaire", "fond", "carte", "bord", "focus", "graphique", "points"]
    variables = {}
    for role, val in (charte.get("roles") or {}).items():
        if role in ROLES and val:
            variables[role.replace("_", "-")] = "#" + str(couleurs.get(val, val)).lstrip("#")
    css = ":root{" + ";".join(f"--{k}:{v}" for k, v in variables.items()) + "}"
    if charte.get("polices_url"):
        css = f'@import url("{charte["polices_url"]}");' + css
    if charte.get("police_texte"):
        css += f'body{{font-family:"{charte["police_texte"]}","Segoe UI",system-ui,sans-serif}}'
    if charte.get("police_titres"):
        css += f'header h1{{font-family:"{charte["police_titres"]}",Georgia,serif}}'
    return f"<style>/* profil {nom} */{css}</style>\n"


def construire(fiche: Path, profil: str | None = None, auteur: bool = False) -> Path:
    """Construit l'exercice décrit par la fiche YAML ``fiche`` et renvoie le chemin du paquet SCORM.

    ``profil`` : nom du profil à appliquer (sinon celui de la fiche) ; ``auteur`` : active le mode auteur.
    Quitte le programme si la fiche ne contient pas ``etapes``. Le travail est délégué à
    :func:`generique.construire_generique`.
    """
    cfg = yaml.safe_load(fiche.read_text(encoding="utf-8")) or {}
    if "etapes" not in cfg:
        sys.exit(f"{fiche.name} : la fiche doit contenir « etapes » (l'ancien format du Miner n'est plus pris en charge).")
    import generique
    return generique.construire_generique(fiche, cfg, profil, auteur, style_profil)


def empreinte_traduite(fiche: Path) -> tuple[str, list[str]]:
    """Ce qui entre dans un exercice construit, au-delà de la fiche et de ses médias : le code (moteur, construction,
    traduction), chaque traduction de la fiche (``<fiche>.<langue>.yaml``) et, pour chacune, la traduction des cours
    qui la contiennent (adresses des liens). Renvoie ``(empreinte, langues traduites)``."""
    import hashlib
    import json
    h = hashlib.md5()
    ici = Path(__file__).resolve().parent
    for f in ("moteur/exercice.html", "generique.py", "latex_macros.py", "build.py", "traduction_fiche.py", "textes_code.py"):
        if (ici / f).is_file():
            h.update((ici / f).read_bytes())
    langues = []
    for t in sorted(fiche.parent.glob(f"{fiche.stem}.*.yaml")):
        m = re.fullmatch(re.escape(fiche.stem) + r"\.([a-z]{2})\.yaml", t.name)
        if not m:
            continue
        langues.append(m.group(1))
        h.update(t.name.encode() + t.read_bytes())
        try:
            sys.path.insert(0, str(ici.parent / "commun"))
            import trad_cours                            # seuls comptent les liens présents dans la fiche
            texte = fiche.read_text(encoding="utf-8", errors="replace")
            liens = {u: c for u, c in trad_cours.pour_fichier(fiche, m.group(1))["liens"].items() if u in texte}
            if liens:
                h.update(json.dumps(liens, sort_keys=True).encode())
        except Exception:
            pass
    return h.hexdigest(), langues


def ranger_version(fiche: Path, paquet: Path, profil, cours: dict):
    """Avec --cours : copie le paquet SCORM dans l'édition comme une version (``exercices/<id>/v2/<id>_v2_scorm12.zip``),
    avec un paquet par langue traduite (``<id>_en_v2_scorm12.zip``, version traduite refaite ici), inscrite au
    registre ; une construction identique (même fiche, mêmes médias, même profil, mêmes traductions, même code)
    n'en crée pas."""
    import hashlib
    import shutil
    import registre
    cfg = yaml.safe_load(fiche.read_text(encoding="utf-8")) or {}
    ident = str(cfg.get("id") or fiche.stem)
    h = hashlib.md5(fiche.read_bytes())
    media = chemins.media_exoforge(fiche.parent, ident)
    for f in sorted(media.rglob("*")) if media.is_dir() else []:
        if f.is_file():
            h.update(f.relative_to(media).as_posix().encode() + f.read_bytes())
    trad, langues = empreinte_traduite(fiche)
    reglages = {"profil": profil or cfg.get("profil")}
    emp = registre.empreinte(fiche, {**reglages, "contenu": h.hexdigest(), "traductions": trad})
    b = registre.base(cours)
    v = registre.preparer(b, fiche, None, emp, "exercice", ident)
    if v["identique"]:
        print(f"Identique à la version {v['identique']['id']} (même fiche, mêmes médias, même profil, mêmes traductions) : rien de rangé")
        print(f"Version : {v['identique']['dossier']}")
        return
    d = Path(v["dossier"])
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(paquet, d / f"{ident}_{v['label']}_scorm12.zip")
    import traduction_fiche
    for l in langues:                                    # versions traduites : refaites avec la fiche de cette version
        p_l = traduction_fiche.construire_traduction(fiche, l, chemins.SORTIES / "exoforge" / ident)
        if p_l and Path(p_l).is_file():
            shutil.copy2(p_l, d / f"{ident}_{l}_{v['label']}_scorm12.zip")
    registre.enregistrer_exercice(b, v, fiche, {**reglages, "langues": langues}, emp, cours["cours"])
    print(f"Version {v['id']} inscrite au registre de {registre.rel(b)}" + (f" (langues : fr, {', '.join(langues)})" if langues else ""))
    print(f"Version : {registre.rel(d)}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if any(o in args for o in ("-h", "--help")):
        print(__doc__)
        sys.exit(0)
    profil = None
    opt = next((o for o in ("--profil", "-p", "-P") if o in args), None)
    if opt:
        i = args.index(opt)
        profil = args[i + 1] if i + 1 < len(args) else sys.exit(__doc__)
        del args[i:i + 2]
    cours = None
    if "--cours" in args:                       # profil de l'école de l'édition, si --profil n'est pas donné
        i = args.index("--cours")
        spec = args[i + 1] if i + 1 < len(args) else sys.exit(__doc__)
        del args[i:i + 2]
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "commun"))
            import cours_options
            cours = cours_options.resoudre(spec)
            print(f"Cours : {cours['libelle']}" + (f" (profil {cours['profil']})" if cours["profil"] else ""))
            profil = profil or cours["profil"]
        except Exception as e:
            print(f"Cours « {spec} » non appliqué : {e}")
    langue = None
    opt = next((o for o in ("--langue", "-l") if o in args), None)
    if opt:
        i = args.index(opt)
        langue = args[i + 1].lower() if i + 1 < len(args) else sys.exit(__doc__)
        del args[i:i + 2]
    auteur = False
    for o in ("--auteur", "-a"):
        if o in args:
            auteur = True
            args.remove(o)
    if len(args) != 1:
        sys.exit(__doc__)
    fiche = Path(args[0])
    if not fiche.exists() and fiche.with_name(fiche.name + ".yaml").exists():     # nom donné sans extension
        fiche = fiche.with_name(fiche.name + ".yaml")
    m = re.fullmatch(r"(.+)\.([a-z]{2})\.ya?ml", fiche.name)
    if m and fiche.with_name(m.group(1) + ".yaml").is_file():                        # fichier de traduction donné :
        print(f"{fiche.name} est la traduction de {m.group(1)}.yaml : construction de la fiche, version {m.group(2)}")
        fiche, langue = fiche.with_name(m.group(1) + ".yaml"), langue or m.group(2)
    paquet = construire(fiche, profil, auteur)
    if langue and paquet and Path(paquet).is_file():
        import traduction_fiche
        ident = str((yaml.safe_load(fiche.read_text(encoding="utf-8")) or {}).get("id") or fiche.stem)
        traduction_fiche.construire_traduction(fiche, langue, chemins.SORTIES / "exoforge" / ident)
    if cours and paquet and Path(paquet).is_file():
        ranger_version(fiche, Path(paquet), profil, cours)
