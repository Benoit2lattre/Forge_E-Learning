"""Fiches de révision et Schéma d'une version du cours.

Une fiche neutre par module (data/cours/<cours>/fiches/mXX.tex) ; ce script en tire :
  - la fiche d'un module seul :            --module m01
  - les formulaires (examen, PDF) :         --formulaire tout | cylindrique | cylindrique,operateurs
    pièces de data/cours/<cours>/formulaires/, séparables pour ne donner que la base utile
  - le Schéma d'une version du cours :     --version ensta_ms101
    toutes les fiches, dans l'ordre du fonds, chacune avec le statut du module dans
    la version ; un module en impasse n'apparaît pas.
  - la fiche d'un module pour une version : --module m02 --version ensta_ms101

La version est lue par scripts/trameforge/trame.py : statuts de la carte, changements décidés ensuite, versions
dérivées. Dans ses compléments (trame/complements/<version>.yaml, écrit à la main), ce script regarde :
  sauf:     {m07: {obj-07.01: évoqué}}   statut d'un objectif, quand il diffère de celui de son module.
            Objectif en impasse : sa partie de la fiche est retirée. Module en impasse avec un objectif
            qui ne l'est pas : sa fiche se compile seule (--module), comme un « rappel » sans numéro.
  fiches:   {m04: m04_petites_deformations}   autre fiche que mXX.tex pour cette version
  rappels:  [{avant: m14, fiche: r_puissances_virtuelles, titre: "…"}]   rappel placé dans le Schéma

Numéros des modules : ceux du fonds (m01, m02…) sont des identifiants pour l'enseignant. Avec
--version, les modules enseignés sont numérotés de 1 en 1 : les étudiants ne voient pas de trou.
Dans une fiche, un renvoi s'écrit \\module{m04}. Sans --version, les numéros du fonds sont gardés.

Titres des modules et texte des objectifs : lus dans la trame (fonds.yaml, ajouts.yaml), jamais recopiés.

    python scripts/fiches/schema.py --version ensta_ms101 [--cours mmc] [-o _brouillons/fiches]
    python scripts/fiches/schema.py --module m01

Écrit le .tex dans le dossier de sortie et le compile avec lualatex s'il est installé
(deux passes, pour la table des matières). --brouillon (pour l'enseignant) liste aussi, dans la table
des matières, les modules sans fiche et les modules hors programme.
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


def texte_affiche(fiche, neutre, numeros=None):
    """Texte d'une fiche sans ses commentaires, ni (neutre) ses apartés et ses schémas explicatifs.

    \\selonmodule{…}{…}{…} : seul le texte retenu pour cette version (numeros) est gardé."""
    texte = sans_commentaires(fiche.read_text(encoding="utf-8"))
    for commande, n in (("regard", 3), ("schemaexplicatif", 2)) if neutre else ():
        while m := re.search(r"\\" + commande + r"(?![A-Za-z])", texte):
            _, fin = arguments(texte, m.end(), n)
            texte = texte[:m.start()] + texte[fin:]
    while m := re.search(r"\\selon(module|objectif)(?![A-Za-z])", texte):
        (cle, avec, sans), fin = arguments(texte, m.end(), 3)
        garde = (numeros is None or cle in numeros) if m[1] == "module" else cle not in EXCLUS
        texte = texte[:m.start()] + (avec if garde else sans) + texte[fin:]
    return texte


def lire_trame(cours):
    """(fonds, versions) avec les objectifs ajoutés dans la page Trame (trame/ajouts.yaml)."""
    sys.path.insert(0, str(RACINE / "scripts" / "trameforge"))
    import trame
    _, fonds, _, versions, _ = trame.charger(cours)
    return fonds, versions


def lire_version(cours, version):
    """Version du cours avec toutes ses décisions appliquées : (version, statuts des modules, objectifs en
    impasse, modules réduits à un rappel → statut de l'objectif gardé)."""
    fonds, versions = lire_trame(cours)
    v = next((x for x in versions if x["id"] == version), None)
    if v is None:
        raise SystemExit(f"Version inconnue : {version} ; choisir parmi " + ", ".join(x["id"] for x in versions))
    entrees = {e["module"]: e for e in v["modules"]}
    exclus, rappels = set(), {}
    for m in fonds["modules"]:
        if m["id"] not in entrees:
            continue
        statut, sauf = entrees[m["id"]]["statut"], entrees[m["id"]].get("sauf") or {}
        etats = {o["id"]: sauf.get(o["id"], statut) for o in m.get("objectifs") or []}
        exclus |= {o for o, s in etats.items() if statut_principal(s) == "impasse"}
        gardes = [s for s in etats.values() if statut_principal(s) != "impasse"]
        if statut_principal(statut) == "impasse" and gardes:
            rappels[m["id"]] = gardes[0]
    return v, {mid: e["statut"] for mid, e in entrees.items()}, exclus, rappels


def fiche_de(fiches, mid, complements, sortie):
    """Fiche d'un module pour la version : mXX.tex, ou celle que nomment les compléments ; si un objectif y est
    en impasse, une copie sans sa partie, écrite dans le dossier de sortie."""
    f = fiches / f"{(complements.get('fiches') or {}).get(mid, mid)}.tex"
    if not f.exists():
        return f
    texte = f.read_text(encoding="utf-8")
    if not EXCLUS & set(re.findall(r"\\objectif\{([^}]*)\}", texte)):
        return f
    # Une partie va de \\objectif au prochain \\objectif, au prochain trait de commentaire ou à la fin de l'encadré, de la fiche.
    fin = r"(?=^\s*\\objectif\{|^%-{20,}|^\s*\\end\{pourallerplusloin\}|^\s*\\finfiche)"
    for o in EXCLUS:
        texte = re.sub(r"^\s*\\objectif\{" + re.escape(o) + r"\}.*?" + fin, "", texte, flags=re.M | re.S)
    texte = re.sub(r"\\begin\{pourallerplusloin\}\s*\\end\{pourallerplusloin\}", "", texte)
    copie = sortie / f"_{f.stem}_sans_impasse.tex"
    copie.write_text("% Copie écrite par schema.py : ne pas modifier.\n" + texte, encoding="utf-8")
    return copie


def numeroter(fonds, statuts):
    """Numéro de chaque module pour les étudiants d'une version : 1, 2, 3… sans les modules en impasse
    ni les modules absents. Sans version (statuts vide) : les numéros du fonds."""
    if not statuts:
        return {m["id"]: m["num"] for m in fonds["modules"]}
    vus = [m["id"] for m in fonds["modules"]
           if m["id"] in statuts and STATUTS.get(statut_principal(statuts[m["id"]]), ("", True))[1]]
    return {mid: n for n, mid in enumerate(vus, 1)}


def verifier_renvois(fiche, numeros, modules):
    """Renvois \\module{…} : un id inconnu arrête tout ; un module non enseigné est signalé."""
    cites = sorted(set(re.findall(r"\\module\{([^}]*)\}", texte_affiche(fiche, not REGARD, numeros))))
    inconnus = [c for c in cites if c not in modules]
    if inconnus:
        raise SystemExit(f"{fiche.name} : module inconnu dans le fonds : " + ", ".join(inconnus))
    for c in cites:
        if c not in numeros:
            print(f"{fiche.name} renvoie à {c} ({modules[c]['titre']}), non enseigné dans cette version : cité par son titre.")


def notations_de(fiche, entrees, numeros=None):
    """Notations employées par le texte neutre d'une fiche, dans l'ordre de première apparition.

    Les apartés et les schémas explicatifs n'y comptent pas : le tableau est le même avec ou sans triplé."""
    texte = texte_affiche(fiche, True, numeros)
    trouvees = []
    for e in entrees:
        d = e["declencheur"]
        motif = re.escape(d) + (r"(?![A-Za-z])" if re.fullmatch(r"\\[A-Za-z]+", d) else "")
        m = re.search(motif, texte)
        if m:
            trouvees.append((m.start(), e))
    return [e for _, e in sorted(trouvees, key=lambda x: x[0])]


def lignes_notations(liste, module=None):
    return "".join(rf"\symbolenotation{{{e['symbole']}}} & {e['sens']}" + (f" & {module}" if module else "") + r"\\" for e in liste)


def ligne_toc(m, raison, num=None):
    num = f"{num}.~" if num else ""
    return rf"\addtocontents{{toc}}{{\protect\tocsanspage{{{num}{tex(m['titre'])}}}{{{raison}}}}}"


def definitions(fonds, version, notations=None, numeros=None, rappels=None):
    """Macros lues par fiche_style.tex : numéro, titre, objectifs et statut de chaque module."""
    lignes = []
    numeros = numeros or numeroter(fonds, None)
    for m in fonds["modules"]:
        mid = m["id"]
        if mid in numeros:
            lignes.append(rf"\expandafter\def\csname num-{mid}\endcsname{{{numeros[mid]}}}")
        lignes.append(rf"\expandafter\def\csname titre-{mid}\endcsname{{{tex(m['titre'])}}}")
        for o in m.get("objectifs") or []:
            lignes.append(rf"\expandafter\def\csname {o['id']}\endcsname{{{tex(o['texte'])}}}")
        if version and mid in version:
            brut = version[mid]
            court = STATUTS[statut_principal(brut)][0] if statut_principal(brut) else brut
            lignes.append(rf"\expandafter\def\csname statut-{mid}\endcsname{{{tex(brut)}}}")
            lignes.append(rf"\expandafter\def\csname statutcourt-{mid}\endcsname{{{tex(court)}}}")
    for o in sorted(EXCLUS):
        lignes.append(rf"\expandafter\def\csname hors-{o}\endcsname{{}}")
    for mid in rappels or {}:
        lignes.append(rf"\expandafter\def\csname rappel-{mid}\endcsname{{}}")
    for mid, liste in (notations or {}).items():
        lignes.append(rf"\expandafter\def\csname notations-{mid}\endcsname{{{lignes_notations(liste)}}}")
    return "\n".join(lignes)


EXCLUS = set()  # objectifs en impasse dans la version, fixé par main()
NOTATIONS = None  # data/cours/<cours>/notations.tex, fixé par main()
# Pièces de formulaire (data/cours/<cours>/formulaires/<pièce>.tex), dans l'ordre d'assemblage
FORMULAIRES = {"operateurs": "opérateurs différentiels", "cartesien": "coordonnées cartésiennes",
               "cylindrique": "coordonnées cylindriques", "spherique": "coordonnées sphériques",
               "compatibilite": "compatibilité des déformations"}
# Compilés seuls, jamais dans « tout » : la page vierge à distribuer et son mode d'emploi
SEULS = {"schema_integration": "schéma d'intégration", "integration": "mode d'emploi du schéma d'intégration"}
VARIANTE = None   # data/cours/<cours>/notations_<nom>.tex (option --notations), ou None
REGARD = ""       # mathis, meriem, phil, tous (option --regard), ou "" pour la fiche neutre
AVATARS = RACINE / "outils" / "triples" / "exemple_mmc" / "avatars" / "tete"  # option --avatars
TRIPLES = {"mathis": "Mathis", "meriem": "Mériem", "phil": "Phil"}


def document(titre, sous_titre, corps, defs, schema, genre="fiche de révision"):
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
    elif not genre:
        entete = ""  # page à remplir : toute la feuille pour l'étudiant
    else:
        entete = r"{\sffamily\small\color{black!55} Mécanique des milieux continus \textendash{} " + genre + r"}\par\smallskip"
    return "\n".join([
        "% Écrit par scripts/fiches/schema.py : ne pas modifier, modifier les fiches.",
        r"\documentclass[10pt,a4paper]{article}",
        r"\newcommand{\fichierprofil}{" + chemin_tex(PROFIL) + "}",
        r"\newcommand{\dossierstyle}{" + style + "/}",
        r"\newcommand{\fichiernotations}{" + chemin_tex(NOTATIONS) + "}",
        (r"\newcommand{\fichiervariante}{" + chemin_tex(VARIANTE) + "}") if VARIANTE else "",
        r"\newcommand{\regardactif}{" + REGARD + "}",
        r"\newcommand{\dossieravatars}{" + chemin_tex(AVATARS) + "}",
        r"\newcommand{\dossierschemas}{" + chemin_tex(NOTATIONS.parent / "fiches" / "schemas") + "}",
        r"\newcommand{\dossierformulaires}{" + chemin_tex(NOTATIONS.parent / "formulaires") + "}",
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
    p.add_argument("--version", help="id d'une version de la trame (versions/<id>.yaml) : son Schéma, "
                   "ou avec --module la fiche numérotée pour ses étudiants")
    choix = p.add_mutually_exclusive_group()
    choix.add_argument("--module", help="id d'un module (fiche seule, sans statut)")
    choix.add_argument("--formulaire", metavar="PIÈCES",
                       help="tout, ou une liste parmi " + ", ".join(FORMULAIRES) + " (ex. cylindrique,operateurs) ; "
                       "ou un document seul : " + ", ".join(SEULS))
    p.add_argument("--cours", default="mmc")
    p.add_argument("-o", "--sortie", default=None, help="dossier de sortie (défaut : _brouillons/fiches, non suivi)")
    p.add_argument("--notations", metavar="NOM", help="notations d'un collègue ou d'une école : data/cours/<cours>/notations_<NOM>.tex")
    p.add_argument("--regard", choices=list(TRIPLES) + ["tous"],
                   help="fiche de révision : schémas explicatifs et apartés d'un triplé (tous : les trois, pour relire) ; sans : fiche neutre")
    p.add_argument("--avatars", default=None, help="dossier des têtes des triplés en PDF (défaut : outils/triples/exemple_mmc/avatars/tete)")
    p.add_argument("--brouillon", action="store_true", help="pour l'enseignant : lister aussi les modules sans fiche et hors programme")
    a = p.parse_args()
    if not (a.version or a.module or a.formulaire):
        p.error("choisir --version, --module ou --formulaire")

    dossier_cours = RACINE / "data" / "cours" / a.cours
    fonds = lire_trame(a.cours)[0]
    fiches = dossier_cours / "fiches"
    modules = {m["id"]: m for m in fonds["modules"]}
    sortie = Path(a.sortie) if a.sortie else RACINE / "_brouillons" / "fiches"
    sortie.mkdir(parents=True, exist_ok=True)
    global NOTATIONS, VARIANTE, REGARD, AVATARS
    if a.regard:
        REGARD = a.regard
        if a.avatars:
            AVATARS = Path(a.avatars).resolve()
        if not (AVATARS / "mathis_explique.pdf").exists():
            raise SystemExit("Avatars introuvables dans " + str(AVATARS) + " ; les générer :\n"
                             "  python scripts/triples/triples.py lot -o " + str(AVATARS) + " --tete --profil <jeu .tex> --pdf")
    NOTATIONS = dossier_cours / "notations.tex"
    if a.notations:
        VARIANTE = dossier_cours / ("notations_" + a.notations + ".tex")
        if not VARIANTE.exists():
            raise SystemExit("Notations introuvables : " + str(VARIANTE))
    entrees, creees = lire_notations(NOTATIONS)
    verifier_notations(entrees, creees, dossier_cours)

    global EXCLUS
    v, statuts, EXCLUS, rappels = lire_version(a.cours, a.version) if a.version else (None, {}, set(), {})
    complements = (v or {}).get("complements") or {}
    numeros = numeroter(fonds, statuts)

    if a.formulaire:
        pieces = list(FORMULAIRES) if a.formulaire == "tout" else [x.strip() for x in a.formulaire.split(",") if x.strip()]
        seul = len(pieces) == 1 and pieces[0] in SEULS
        inconnues = [x for x in pieces if x not in FORMULAIRES and not seul]
        if inconnues:
            raise SystemExit("Pièce(s) inconnue(s) : " + ", ".join(inconnues) + " ; choisir parmi " + ", ".join(FORMULAIRES)
                             + " ; ou, seul : " + ", ".join(SEULS))
        if not seul:
            pieces = [x for x in FORMULAIRES if x in pieces]  # ordre fixe : opérateurs d'abord
        dossier = dossier_cours / "formulaires"
        corps = []
        for x in pieces:
            f = dossier / (x + ".tex")
            if not f.exists():
                raise SystemExit("Pas encore de formulaire : " + str(f))
            corps.append(r"\input{" + chemin_tex(f) + "}")
        nom = pieces[0] if seul else "formulaire_" + ("tout" if a.formulaire == "tout" else "_".join(pieces))
        sous = ", ".join({**FORMULAIRES, **SEULS}[x] for x in pieces)
        if len(pieces) > 1:
            source = document("Formulaire", sous, "\n".join(corps), definitions(fonds, None), True)
        else:
            source = document("", "", corps[0], definitions(fonds, None), False,
                              "" if pieces == ["schema_integration"] else "outil de calcul" if seul else "formulaire")
    elif a.module:
        if a.module not in modules:
            raise SystemExit(f"Module inconnu dans le fonds : {a.module}")
        f = fiche_de(fiches, a.module, complements, sortie)
        if not f.exists():
            raise SystemExit(f"Pas encore de fiche : {f}")
        if a.module not in numeros and a.module not in rappels:
            raise SystemExit(f"{a.module} ({modules[a.module]['titre']}) n'est pas enseigné dans {a.version}.")
        verifier_renvois(f, numeros, modules)
        nom = f"fiche_{a.module}" + ("_" + REGARD if REGARD else "") + ("_" + a.version if a.version else "")
        corps = rf"\input{{{chemin_tex(f)}}}"
        genre = "fiche de révision" + (" \\textendash{} avec " + TRIPLES[REGARD] if REGARD in TRIPLES else "")
        # Un rappel dit ce qu'on en attend : le statut de l'objectif gardé, dans le bandeau
        statut = {a.module: rappels[a.module]} if a.module in rappels else None
        source = document("", "", corps, definitions(fonds, statut, {a.module: notations_de(f, entrees, numeros)}, numeros, rappels), False, genre)
    else:
        corps, absents, hors, incluses = [], [], [], {}
        for m in fonds["modules"]:
            mid = m["id"]
            s = statuts.get(mid)
            ps = statut_principal(s) if s else None
            if s is None:
                continue  # module absent de cette version
            if ps and not STATUTS[ps][1]:
                hors.append(m)
                if a.brouillon:
                    corps.append(ligne_toc(m, "hors programme"))
                continue
            f = fiche_de(fiches, mid, complements, sortie)
            for x in complements.get("rappels") or []:
                if x["avant"] == mid:
                    g = fiches / "rappels" / f"{x['fiche']}.tex"
                    verifier_renvois(g, numeros, modules)
                    corps.append(rf"\debutrappel{{{tex(x['titre'])}}}\input{{{chemin_tex(g)}}}")
            if f.exists():
                verifier_renvois(f, numeros, modules)
                corps.append(rf"\input{{{chemin_tex(f)}}}")
                incluses[mid] = notations_de(f, entrees, numeros)
            else:
                absents.append(m)
                if a.brouillon:
                    corps.append(ligne_toc(m, "fiche à écrire", numeros[mid]))
        # Index des notations : chaque notation une fois, avec le module où elle apparaît d'abord
        vues, index = set(), []
        for mid, liste in incluses.items():
            for e in liste:
                if e["declencheur"] not in vues:
                    vues.add(e["declencheur"])
                    index.append(lignes_notations([e], numeros[mid]))
        if index:
            corps.append(r"\begin{indexnotations}" + "".join(index) + r"\end{indexnotations}")
        nom = f"schema_{a.version}" + ("_" + REGARD if REGARD else "")
        source = document("Schéma", v.get("titre", a.version), "\n".join(corps),
                          definitions(fonds, statuts, incluses, numeros, rappels), True)
        if rappels:
            print("Rappels sans numéro, à compiler seuls (--module) : " + ", ".join(rappels))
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
