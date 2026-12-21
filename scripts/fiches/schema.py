"""Fiches de révision et Schéma d'une version du cours.

Une fiche neutre par module (data/cours/<cours>/fiches/mXX.tex) ; ce script en tire :
  - la fiche d'un module seul :            --module m01
  - le Schéma d'une version du cours :     --version ensta_ms101
    toutes les fiches, dans l'ordre du fonds, chacune avec le statut du module dans
    la version ; un module en impasse n'apparaît que dans la table des matières.

Titres des modules et texte des objectifs : lus dans la trame (fonds.yaml), jamais recopiés.

    python scripts/fiches/schema.py --version ensta_ms101 [--cours mmc] [-o _brouillons/fiches]
    python scripts/fiches/schema.py --module m01

Écrit le .tex dans le dossier de sortie et le compile avec lualatex s'il est installé
(deux passes, pour la table des matières). --brouillon liste aussi les modules sans fiche.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[2]
ICI = Path(__file__).resolve().parent
PROFIL = RACINE / "profils" / "Autre" / "BD_Green_ColorScheme"

# Statut d'un module dans une version → (libellé court du bandeau, inclus dans le Schéma)
STATUTS = {
    "cours": ("Au programme", True),
    "TD": ("Au programme", True),
    "autonomie programmée": ("Au programme, en autonomie", True),
    "autonomie libre, exigible": ("Au programme, en autonomie", True),
    "autonomie libre, non exigible": ("Non exigible : outils pour la suite", True),
    "évoqué": ("À connaître", True),
    "survolé": ("À connaître, pas à refaire", True),
    "impasse": ("Hors programme", False),
}


def tex(texte):
    """Texte brut → LaTeX (caractères spéciaux échappés)."""
    rempl = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
             "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(rempl.get(c, c) for c in str(texte))


def chemin_tex(p):
    """Chemin utilisable par \\input, y compris sous Windows."""
    return Path(p).resolve().as_posix()


def statut_principal(statut):
    """« impasse (III.4 en impasse) » → « impasse »."""
    s = str(statut).split("(")[0].strip()
    return s if s in STATUTS else None


def arguments(texte, debut, n):
    """Les n arguments {…} qui suivent la position debut (accolades équilibrées)."""
    args, i = [], debut
    for _ in range(n):
        while texte[i] in " \t\n":
            i += 1
        if texte[i] != "{":
            raise ValueError(texte[debut:debut + 60])
        prof, j = 0, i
        while True:
            if texte[j] == "\\":
                j += 2
                continue
            prof += {"{": 1, "}": -1}.get(texte[j], 0)
            if prof == 0:
                break
            j += 1
        args.append(texte[i + 1:j])
        i = j + 1
    return args, i


def sans_commentaires(texte):
    return "\n".join(re.sub(r"(?<!\\)%.*", "", ligne) for ligne in texte.splitlines())


def lire_notations(fichier):
    """Entrées \\notation{déclencheur}{symbole}{sens}{id} et commandes créées par le fichier."""
    texte = sans_commentaires(fichier.read_text(encoding="utf-8"))
    entrees = []
    for m in re.finditer(r"\\notation(?![A-Za-z])", texte):
        (decl, symbole, sens, gid), _ = arguments(texte, m.end(), 4)
        entrees.append({"declencheur": decl, "symbole": symbole, "sens": sens, "glossaire": gid})
    creees = re.findall(r"\\(?:re)?newcommand\s*\{?\\([A-Za-z]+)", texte)
    return entrees, creees


def verifier_notations(entrees, creees, dossier_cours):
    """Un nom de commande déjà pris par les commandes de base, ou un id inconnu du glossaire : signalés."""
    base = (RACINE / "style" / "latex" / "ppt_commandes.tex").read_text(encoding="utf-8", errors="replace")
    prises = set(re.findall(r"\\newcommand\s*\{?\\([A-Za-z]+)", base))
    conflits = [c for c in creees if c in prises]
    if conflits:
        raise SystemExit("Commande déjà définie dans ppt_commandes.tex : " + ", ".join("\\" + c for c in conflits))
    g = dossier_cours / "glossaire.yaml"
    if g.exists():
        ids = {t["id"] for t in yaml.safe_load(g.read_text(encoding="utf-8"))["termes"]}
        inconnus = sorted({e["glossaire"] for e in entrees if e["glossaire"] not in ids})
        if inconnus:
            print("Glossaire : id inconnu(s), entrée(s) à créer : " + ", ".join(inconnus))


def notations_de(fiche, entrees):
    """Notations employées par une fiche, dans l'ordre de première apparition."""
    texte = sans_commentaires(fiche.read_text(encoding="utf-8"))
    trouvees = []
    for e in entrees:
        d = e["declencheur"]
        motif = re.escape(d) + (r"(?![A-Za-z])" if re.fullmatch(r"\\[A-Za-z]+", d) else "")
        m = re.search(motif, texte)
        if m:
            trouvees.append((m.start(), e))
    return [e for _, e in sorted(trouvees, key=lambda x: x[0])]


def lignes_notations(liste, module=None):
    return "".join(rf"${e['symbole']}$ & {e['sens']}" + (f" & {module}" if module else "") + r"\\" for e in liste)


def ligne_toc(m, raison):
    num = f"{m['num']}.~" if m.get("num") is not None else ""
    return rf"\addtocontents{{toc}}{{\protect\tocsanspage{{{num}{tex(m['titre'])}}}{{{raison}}}}}"


def definitions(fonds, version, notations=None):
    """Macros lues par fiche_style.tex : numéro, titre, objectifs et statut de chaque module."""
    lignes = []
    for m in fonds["modules"]:
        mid = m["id"]
        lignes.append(rf"\expandafter\def\csname num-{mid}\endcsname{{{m['num']}}}")
        lignes.append(rf"\expandafter\def\csname titre-{mid}\endcsname{{{tex(m['titre'])}}}")
        for o in m.get("objectifs") or []:
            lignes.append(rf"\expandafter\def\csname {o['id']}\endcsname{{{tex(o['texte'])}}}")
        if version and mid in version:
            brut = version[mid]
            court = STATUTS[statut_principal(brut)][0] if statut_principal(brut) else brut
            lignes.append(rf"\expandafter\def\csname statut-{mid}\endcsname{{{tex(brut)}}}")
            lignes.append(rf"\expandafter\def\csname statutcourt-{mid}\endcsname{{{tex(court)}}}")
    for mid, liste in (notations or {}).items():
        lignes.append(rf"\expandafter\def\csname notations-{mid}\endcsname{{{lignes_notations(liste)}}}")
    return "\n".join(lignes)


NOTATIONS = None  # data/cours/<cours>/notations.tex, fixé par main()
VARIANTE = None   # data/cours/<cours>/notations_<nom>.tex (option --notations), ou None


def document(titre, sous_titre, corps, defs, schema):
    style = chemin_tex(RACINE / "style" / "latex")
    if schema:
        entete = "\n".join([
            r"\schematrue",
            r"\begin{center}",
            r"  {\sffamily\small\color{black!55} Mécanique des milieux continus}\par\vspace{0.4em}",
            r"  {\sffamily\Huge\bfseries\color{roleMC} " + tex(titre) + r"}\par\vspace{0.3em}",
            r"  {\sffamily\large " + tex(sous_titre) + "}",
            r"\end{center}",
            r"\vspace{1em}\tableofcontents"])
    else:
        entete = r"{\sffamily\small\color{black!55} Mécanique des milieux continus \textendash{} fiche de révision}\par\smallskip"
    return "\n".join([
        "% Écrit par scripts/fiches/schema.py : ne pas modifier, modifier les fiches.",
        r"\documentclass[10pt,a4paper]{article}",
        r"\newcommand{\fichierprofil}{" + chemin_tex(PROFIL) + "}",
        r"\newcommand{\dossierstyle}{" + style + "/}",
        r"\newcommand{\fichiernotations}{" + chemin_tex(NOTATIONS) + "}",
        (r"\newcommand{\fichiervariante}{" + chemin_tex(VARIANTE) + "}") if VARIANTE else "",
        r"\makeatletter\def\input@path{{" + chemin_tex(ICI) + "/}{" + style + r"/}}\makeatother",
        r"\input{fiche_style}",
        defs,
        r"\begin{document}",
        entete,
        corps,
        r"\end{document}",
        ""])


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    choix = p.add_mutually_exclusive_group(required=True)
    choix.add_argument("--version", help="id d'une version de la trame (versions/<id>.yaml)")
    choix.add_argument("--module", help="id d'un module (fiche seule, sans statut)")
    p.add_argument("--cours", default="mmc")
    p.add_argument("-o", "--sortie", default=None, help="dossier de sortie (défaut : _brouillons/fiches, non suivi)")
    p.add_argument("--notations", metavar="NOM", help="notations d'un collègue ou d'une école : data/cours/<cours>/notations_<NOM>.tex")
    p.add_argument("--brouillon", action="store_true", help="lister aussi les modules sans fiche")
    a = p.parse_args()

    dossier_cours = RACINE / "data" / "cours" / a.cours
    fonds = yaml.safe_load((dossier_cours / "trame" / "fonds.yaml").read_text(encoding="utf-8"))
    fiches = dossier_cours / "fiches"
    modules = {m["id"]: m for m in fonds["modules"]}
    sortie = Path(a.sortie) if a.sortie else RACINE / "_brouillons" / "fiches"
    sortie.mkdir(parents=True, exist_ok=True)
    global NOTATIONS, VARIANTE
    NOTATIONS = dossier_cours / "notations.tex"
    if a.notations:
        VARIANTE = dossier_cours / ("notations_" + a.notations + ".tex")
        if not VARIANTE.exists():
            raise SystemExit("Notations introuvables : " + str(VARIANTE))
    entrees, creees = lire_notations(NOTATIONS)
    verifier_notations(entrees, creees, dossier_cours)

    if a.module:
        if a.module not in modules:
            raise SystemExit(f"Module inconnu dans le fonds : {a.module}")
        f = fiches / f"{a.module}.tex"
        if not f.exists():
            raise SystemExit(f"Pas encore de fiche : {f}")
        m = modules[a.module]
        nom = f"fiche_{a.module}"
        corps = rf"\input{{{chemin_tex(f)}}}"
        source = document("", "", corps, definitions(fonds, None, {a.module: notations_de(f, entrees)}), False)
    else:
        v = yaml.safe_load((dossier_cours / "trame" / "versions" / f"{a.version}.yaml").read_text(encoding="utf-8"))
        statuts = {x["module"]: x["statut"] for x in v["modules"]}
        corps, absents, hors, incluses = [], [], [], {}
        for m in fonds["modules"]:
            mid = m["id"]
            s = statuts.get(mid)
            ps = statut_principal(s) if s else None
            if s is None:
                continue  # module absent de cette version
            if ps and not STATUTS[ps][1]:
                hors.append(m)
                corps.append(ligne_toc(m, "hors programme"))
                continue
            f = fiches / f"{mid}.tex"
            if f.exists():
                corps.append(rf"\input{{{chemin_tex(f)}}}")
                incluses[mid] = notations_de(f, entrees)
            else:
                absents.append(m)
                if a.brouillon:
                    corps.append(ligne_toc(m, "fiche à écrire"))
        # Index des notations : chaque notation une fois, avec le module où elle apparaît d'abord
        vues, index = set(), []
        for mid, liste in incluses.items():
            for e in liste:
                if e["declencheur"] not in vues:
                    vues.add(e["declencheur"])
                    index.append(lignes_notations([e], modules[mid]["num"]))
        if index:
            corps.append(r"\begin{indexnotations}" + "".join(index) + r"\end{indexnotations}")
        nom = f"schema_{a.version}"
        source = document("Schéma", v.get("titre", a.version), "\n".join(corps),
                          definitions(fonds, statuts, incluses), True)
        print(f"{len(incluses)} fiche(s) ; {len(hors)} module(s) hors programme ; "
              f"{len(absents)} fiche(s) à écrire" + (f" : {', '.join(m['id'] for m in absents)}" if absents else ""))

    fichier = sortie / f"{nom}.tex"
    fichier.write_text(source, encoding="utf-8")
    print(f"Écrit : {fichier}")
    if shutil.which("lualatex"):
        for _ in range(2):
            r = subprocess.run(["lualatex", "-interaction=nonstopmode", "-halt-on-error", fichier.name],
                               cwd=sortie, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode:
                print(r.stdout[-3000:])
                raise SystemExit(f"Échec de lualatex : voir {sortie / (nom + '.log')}")
        print(f"PDF : {sortie / (nom + '.pdf')}")
    else:
        print("lualatex introuvable : compilez le .tex vous-même (deux passes).")


if __name__ == "__main__":
    sys.exit(main())
