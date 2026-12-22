"""Paquet H5P « Fais connaissance avec les triplés » (activité d'accueil Moodle).

Une colonne H5P (H5P.Column) qui enchaîne :
  1. une introduction ;
  2. les trois triplés (image des bustes, puis un paragraphe par triplé) ;
  3. la démarche du cours ;
  4. les douze visages (planche) et ce que signale chaque famille ;
  5. « Qui dit quoi ? » : des répliques du module Calcul tensoriel, à attribuer au bon triplé
     (H5P.SingleChoiceSet, la première réponse est la bonne, l'ordre est mélangé à l'affichage).

Le paquet embarque ses bibliothèques H5P (dossier --bibliotheques : un clone de
chaque dépôt github.com/h5p/<dépôt>), pour s'importer sur un Moodle qui ne les a
pas encore. Versions retenues : celles qui n'ont pas besoin d'être compilées
(voir BIBLIOTHEQUES), à une version compatible avec un cœur H5P 1.24
(chaque clone est placé sur le bon commit avant de lancer le script).

    python scripts/triples/paquet_h5p.py --avatars <dossier des avatars> --images <sortie de page_moodle.py>/images \
        --profil profils/Autre/BD_Green_ColorScheme.tex \
        --bibliotheques <dossier des clones h5p> -o triples_accueil.h5p

--images : le dossier images/ produit par page_moodle.py (attitudes.png).
Demande le paquet cairosvg.
"""
import argparse
import base64
import html
import io
import json
import struct
import uuid
import zipfile
from pathlib import Path

import sys

import cairosvg

sys.path.insert(0, str(Path(__file__).resolve().parent))  # page_moodle.py, à côté
from page_moodle import DONNEES, FAMILLES, ROLE_COURT, TRIPLES, ROLES, couleurs_profil

# dossier du clone -> (nom H5P, version majeure.mineure)
BIBLIOTHEQUES = {
    # Versions choisies pour un cœur H5P 1.24 au plus (Moodle) et sans compilation (pas de H5P.Components).
    "h5p-column": ("H5P.Column", 1, 18),
    "h5p-advanced-text": ("H5P.AdvancedText", 1, 1),
    "h5p-image": ("H5P.Image", 1, 1),
    "h5p-single-choice-set": ("H5P.SingleChoiceSet", 1, 11),
    "h5p-question": ("H5P.Question", 1, 5),
    "h5p-joubel-ui": ("H5P.JoubelUI", 1, 3),
    "h5p-transition": ("H5P.Transition", 1, 0),
    "h5p-font-icons": ("H5P.FontIcons", 1, 0),
    "font-awesome": ("FontAwesome", 4, 5),
    # bibliothèques de l'éditeur, demandées à l'import
    "h5p-editor-vertical-tabs": ("H5PEditor.VerticalTabs", 1, 3),
    "h5p-editor-range-list": ("H5PEditor.RangeList", 1, 0),
    "h5p-editor-table-list": ("H5PEditor.TableList", 1, 0),
    "h5p-editor-show-when": ("H5PEditor.ShowWhen", 1, 0),
    "h5p-editor-single-choice-set-textual-editor": ("H5PEditor.SingleChoiceSetTextualEditor", 1, 0),
}
CONTENU = ["H5P.Column", "H5P.AdvancedText", "H5P.Image", "H5P.SingleChoiceSet"]
EXTENSIONS = {".js", ".css", ".json", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".eot", ".ttf",
              ".woff", ".woff2", ".otf", ".md", ".txt"}
A_IGNORER = {"node_modules", "test", "tests", "src", ".git", ".github"}

# Répliques du module Calcul tensoriel, sans nom dans le texte : (réplique, bon triplé)
REPLIQUES = [
    ("« Un ordre 3 ? Je m'arrête toujours là. »", "mathis"),
    ("« Moi, j'ajoute un indice et un ⊗. »", "meriem"),
    ("« L'ordre 4, nous le reverrons quand nous parlerons des lois de comportement. »", "phil"),
    ("« Pour trois matrices antisymétriques, je reconnais le produit mixte des trois vecteurs "
     "associés (au signe près). »", "mathis"),
    ("« Au lieu d'écrire toute la matrice de passage, j'écris terme à terme les projections "
     "d'une base sur l'autre. »", "meriem"),
    ("« Ω ∧ v, c'est la vitesse d'un point d'un solide qui tourne : la partie antisymétrique, "
     "c'est la rotation. »", "phil"),
]


def taille_png(donnees):
    largeur, hauteur = struct.unpack(">II", donnees[16:24])
    return largeur, hauteur


def bustes_png(avatars, triples, couleurs):
    """Les trois bustes côte à côte, nom et côté dessous, en PNG."""
    cote, marge = 300, 40
    largeur, hauteur = 3 * cote + 4 * marge, cote + 110
    morceaux = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{largeur}" height="{hauteur}"><rect width="100%" height="100%" fill="#FFFFFF"/>']
    for i, qui in enumerate(TRIPLES):
        x = marge + i * (cote + marge)
        png = cairosvg.svg2png(url=str(avatars / "buste" / f"{qui}_bienvenue.svg"), output_height=2 * cote)
        morceaux.append(f'<image x="{x}" y="10" width="{cote}" height="{cote}" '
                        f'xlink:href="data:image/png;base64,{base64.b64encode(png).decode()}"/>')
        c = couleurs[ROLES[qui]]
        morceaux.append(f'<text x="{x + cote / 2}" y="{cote + 55}" text-anchor="middle" font-family="DejaVu Sans, Arial" '
                        f'font-size="36" font-weight="bold" fill="{c}">{html.escape(triples[qui]["nom"])}</text>')
        morceaux.append(f'<text x="{x + cote / 2}" y="{cote + 92}" text-anchor="middle" font-family="DejaVu Sans, Arial" '
                        f'font-size="26" fill="#5F6368">{html.escape(triples[qui]["cote"])}</text>')
    morceaux.append("</svg>")
    return cairosvg.svg2png(bytestring="\n".join(morceaux).encode("utf-8"))


# Libellés français de H5P.SingleChoiceSet (la traduction fr.json du dépôt est décalée)
L10N_FR = {
    "nextButtonLabel": "Question suivante", "nextButton": "Suivante",
    "showSolutionButtonLabel": "Voir la solution", "retryButtonLabel": "Recommencer",
    "solutionViewTitle": "Les bonnes réponses", "correctText": "Correct !", "incorrectText": "Incorrect !",
    "shouldSelect": "Il fallait choisir cette réponse", "shouldNotSelect": "Il ne fallait pas choisir cette réponse",
    "muteButtonLabel": "Couper le son", "closeButtonLabel": "Fermer",
    "slideOfTotal": "Question :num sur :total", "scoreBarLabel": "Vous avez :num points sur :total",
    "solutionListQuestionNumber": "Question :num",
    "a11yShowSolution": "Voir la solution : les bonnes réponses seront affichées.",
    "a11yRetry": "Recommencer : toutes les réponses seront effacées.",
}
BEHAVIOUR = {"autoContinue": False, "timeoutCorrect": 2000, "timeoutWrong": 3000, "soundEffectsEnabled": False,
             "enableRetry": True, "enableSolutionsButton": True, "passPercentage": 100}


def element(bibliotheque, params, titre):
    return {"content": {"params": params, "library": bibliotheque, "subContentId": str(uuid.uuid4()),
                        "metadata": {"contentType": bibliotheque.split()[0].split(".")[-1], "license": "U",
                                     "title": titre}},
            "useSeparator": "auto"}


def texte(html_texte, titre):
    return element("H5P.AdvancedText 1.1", {"text": html_texte}, titre)


def image(chemin, donnees, alt, titre):
    largeur, hauteur = taille_png(donnees)
    return element("H5P.Image 1.1", {"contentName": "Image", "decorative": False, "alt": alt,
                                     "file": {"path": chemin, "mime": "image/png", "copyright": {"license": "U"},
                                              "width": largeur, "height": hauteur}}, titre)


def contenu(triples, png_triples, png_attitudes):
    blocs = [texte(
        "<h2>Mathis, Mériem et Phil : les triplés du cours</h2>"
        "<p>La mécanique des milieux continus se lit de trois façons : par les mathématiques, par la mécanique "
        "de l'ingénieur et par la physique. Tout au long du cours, trois triplés portent ces trois regards. "
        "Aucun n'a raison seul : trouvez celui qui vous parle, et servez-vous des autres quand ils vous aident.</p>",
        "Introduction")]
    blocs.append(image("images/triples.png", png_triples,
                       "Mathis (casquette à l'envers, t-shirt π, compas), Mériem (casque antibruit, chemise à "
                       "engrenage, clé plate) et Phil (lunettes relevées, blouse, erlenmeyer)", "Les triplés"))
    paragraphes = "".join(
        f"<p><strong>{html.escape(triples[q]['nom'])}</strong> ({html.escape(triples[q]['cote'])}) "
        f"<em>{html.escape(triples[q]['accroche'])}</em><br>{ROLE_COURT[q]}</p>" for q in TRIPLES)
    blocs.append(texte(paragraphes, "Les trois triplés"))
    blocs.append(texte(
        "<h3>La démarche du cours</h3><p>Regarder l'objet comme Phil, l'écrire comme Mériem, calculer comme "
        "Mathis (ou comme Mériem). Matrices ou tenseurs : les deux méthodes sont acceptables.</p>"
        "<h3>Leurs visages</h3><p>Les trois triplés ont les mêmes douze attitudes. Une attitude ne dit rien du "
        "triplé : elle vous dit ce qui se passe dans le cours à cet endroit.</p>", "Démarche et visages"))
    blocs.append(image("images/attitudes.png", png_attitudes,
                       "Les douze attitudes des triplés, en quatre familles", "Les visages"))
    familles = "".join(f"<li><strong>{html.escape(t)}</strong> : {html.escape(s)}</li>" for t, _, s in FAMILLES)
    blocs.append(texte(f"<ul>{familles}</ul>"
                       "<h3>Qui dit quoi ?</h3><p>Voici des répliques du module Calcul tensoriel. Retrouvez qui les dit.</p>",
                       "Familles et consigne"))
    noms = {q: triples[q]["nom"] for q in TRIPLES}
    choix = []
    for replique, bon in REPLIQUES:
        autres = [q for q in TRIPLES if q != bon]
        choix.append({"subContentId": str(uuid.uuid4()),
                      "question": f"<p>{html.escape(replique)}</p>",
                      "answers": [f"<p>{noms[q]}</p>" for q in [bon] + autres]})
    scs = {"choices": choix, "behaviour": BEHAVIOUR, "l10n": L10N_FR}
    scs["overallFeedback"] = [
        {"from": 0, "to": 66, "feedback": "Relisez les fiches ci-dessus : chaque triplé a sa façon de parler."},
        {"from": 67, "to": 99, "feedback": "Presque ! Vous reconnaissez déjà bien les trois regards."},
        {"from": 100, "to": 100, "feedback": "Bravo : vous savez qui parle. Quand l'un ne vous parle pas, essayez un autre regard."}]
    blocs.append(element("H5P.SingleChoiceSet 1.11", scs, "Qui dit quoi ?"))
    return {"content": blocs}


def copier_bibliotheque(zf, dossier, nom, majeure, mineure):
    lib = json.loads((dossier / "library.json").read_text(encoding="utf-8"))
    if (lib["machineName"], lib["majorVersion"], lib["minorVersion"]) != (nom, majeure, mineure):
        raise SystemExit(f"{dossier.name} : {lib['machineName']} {lib['majorVersion']}.{lib['minorVersion']} "
                         f"au lieu de {nom} {majeure}.{mineure}")
    cible = f"{nom}-{majeure}.{mineure}"
    for f in sorted(dossier.rglob("*")):
        rel = f.relative_to(dossier)
        if not f.is_file() or any(p in A_IGNORER or p.startswith(".") for p in rel.parts):
            continue
        if f.suffix.lower() not in EXTENSIONS or f.name in {"package.json", "package-lock.json"}:
            continue
        zf.write(f, f"{cible}/{rel.as_posix()}")
    return lib


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--avatars", required=True)
    p.add_argument("--images", required=True, help="dossier images/ de page_moodle.py")
    p.add_argument("--profil", required=True)
    p.add_argument("--bibliotheques", required=True)
    p.add_argument("-o", "--sortie", default="triples_accueil.h5p")
    a = p.parse_args()

    triples = json.loads((DONNEES / "triples.json").read_text(encoding="utf-8"))
    couleurs = couleurs_profil(a.profil)
    bib = Path(a.bibliotheques)

    png_triples = bustes_png(Path(a.avatars), triples, couleurs)
    png_attitudes = (Path(a.images) / "attitudes.png").read_bytes()
    c = contenu(triples, png_triples, png_attitudes)

    h5p = {"title": "Fais connaissance avec les triplés", "language": "fr", "mainLibrary": "H5P.Column",
           "embedTypes": ["div"], "license": "CC BY-NC-SA", "licenseVersion": "4.0",
           "authors": [{"name": "Benoît Delattre", "role": "Author"}],
           "preloadedDependencies": [{"machineName": n, "majorVersion": M, "minorVersion": m}
                                     for n, M, m in BIBLIOTHEQUES.values() if n in CONTENU]}

    with zipfile.ZipFile(a.sortie, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("h5p.json", json.dumps(h5p, ensure_ascii=False, indent=1))
        zf.writestr("content/content.json", json.dumps(c, ensure_ascii=False))
        zf.writestr("content/images/triples.png", png_triples)
        zf.writestr("content/images/attitudes.png", png_attitudes)
        for dossier, (n, M, m) in BIBLIOTHEQUES.items():
            copier_bibliotheque(zf, bib / dossier, n, M, m)
    print(f"Écrit : {a.sortie}")


if __name__ == "__main__":
    main()
