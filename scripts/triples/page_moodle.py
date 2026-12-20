"""Page Moodle des triplés : version courte du livret.

Produit, dans le dossier de sortie :
  - images/ : 3 bustes et une planche des 12 attitudes, en PNG ;
  - page_moodle.html : fragment HTML à coller dans une ressource « Page »
    (éditeur en mode code source), après avoir déposé les 4 images ;
  - page_moodle_integree.html : le même fragment, images intégrées, à coller
    tel quel (aucune image à déposer) ;
  - apercu.html : la même page, autonome (images intégrées), pour relire
    ou pour déposer telle quelle comme ressource « Fichier ».

Entrées : le dossier des avatars SVG produit par triples.py
(sous-dossiers buste/ et tete/, toutes les attitudes) et le jeu de couleurs
LaTeX du profil (pour les couleurs des titres).

    python scripts/triples/page_moodle.py --avatars <dossier des avatars> \
        --profil profils/Autre/BD_Green_ColorScheme.tex -o <dossier de sortie>

Demande le paquet cairosvg (conversion SVG -> PNG).
"""
import argparse
import base64
import html
import json
import re
from pathlib import Path

import cairosvg

ICI = Path(__file__).resolve().parent
DONNEES = ICI / "donnees"

TRIPLES = ["mathis", "meriem", "phil"]
ROLES = {"mathis": "roleMath", "meriem": "roleMeca", "phil": "rolePhy"}

# Ce que fait chaque triplé dans le cours (version courte du livret).
ROLE_COURT = {
    "mathis": "Il calcule : il choisit une base, écrit les matrices et sort le nombre. "
              "Il s'arrête à l'ordre 2, là où les tableaux s'arrêtent.",
    "meriem": "Elle écrit l'objet sans base, avec e<sub>i</sub>&#8855;e<sub>j</sub>, et une seule règle : "
              "le point contracte les deux indices les plus proches.",
    "phil": "Phil donne le sens : ce que représente l'objet, le repère où il est le plus simple, "
            "et la cohérence des unités.",
}

# Familles d'attitudes : (titre, [(triplé montré, attitude)], ce qu'elles signalent)
FAMILLES = [
    ("Ouvrir et expliquer", [("mathis", "bienvenue"), ("meriem", "explique"), ("phil", "pause")],
     "une notion commence, une étape est commentée, on fait le point."),
    ("Réfléchir", [("mathis", "reflechit"), ("meriem", "concentration"), ("phil", "sceptique")],
     "une question vous est posée ou une étape est délicate : cherchez, refaites, vérifiez."),
    ("Bloquer ou se tromper", [("mathis", "coince"), ("meriem", "piege"), ("phil", "pas_grave")],
     "une méthode atteint sa limite ou une erreur fréquente arrive : relisez avant de continuer."),
    ("Réussir", [("mathis", "eureka"), ("meriem", "enthousiasme"), ("phil", "satisfaction")],
     "un lien apparaît, un résultat est vérifié : notez-le, il se retient."),
]


def couleurs_profil(fichier):
    """Couleurs hexadécimales des rôles utiles, lues dans un jeu de couleurs LaTeX."""
    texte = Path(fichier).read_text(encoding="utf-8")
    definies = {}
    for nom, r, g, b in re.findall(r"\\definecolor\{(\w+)\}\{rgb\}\{([\d.]+),([\d.]+),([\d.]+)\}", texte):
        definies[nom] = "#%02X%02X%02X" % tuple(round(float(x) * 255) for x in (r, g, b))
    for nom, base in re.findall(r"\\colorlet\{(\w+)\}\{(\w+)\}", texte):
        if base in definies:
            definies[nom] = definies[base]
    voulus = list(ROLES.values()) + ["roleMC"]
    manquants = [r for r in voulus if r not in definies]
    if manquants:
        raise SystemExit(f"Rôles absents du profil : {', '.join(manquants)}")
    return {r: definies[r] for r in voulus}


def png(svg, sortie, hauteur):
    cairosvg.svg2png(url=str(svg), write_to=str(sortie), output_height=hauteur)


def planche(avatars, attitudes, couleur_titres, sortie):
    """Une planche PNG : une ligne par famille, trois têtes légendées par ligne."""
    cote, marge, legende, titre_h = 150, 30, 34, 36
    col_titre = 300
    largeur = col_titre + 3 * (cote + marge) + marge
    hauteur = len(FAMILLES) * (titre_h + cote + legende) + marge
    morceaux = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{largeur}" height="{hauteur}" viewBox="0 0 {largeur} {hauteur}">',
                f'<rect width="100%" height="100%" fill="#FFFFFF"/>']
    y = marge // 2
    for titre, tetes, _ in FAMILLES:
        morceaux.append(f'<text x="10" y="{y + titre_h + cote // 2}" font-family="DejaVu Sans, Arial, sans-serif" '
                        f'font-size="24" font-weight="bold" fill="{couleur_titres}">{html.escape(titre)}</text>')
        for i, (qui, att) in enumerate(tetes):
            x = col_titre + marge + i * (cote + marge)
            # tête convertie d'abord en PNG : cairosvg recadre mal un SVG imbriqué (viewBox décalé)
            tete_png = cairosvg.svg2png(url=str(avatars / "tete" / f"{qui}_{att}.svg"), output_height=2 * cote)
            donnees = base64.b64encode(tete_png).decode()
            morceaux.append(f'<image x="{x}" y="{y + titre_h // 2}" width="{cote}" height="{cote}" '
                            f'xlink:href="data:image/png;base64,{donnees}"/>')
            morceaux.append(f'<text x="{x + cote / 2}" y="{y + titre_h // 2 + cote + 26}" text-anchor="middle" '
                            f'font-family="DejaVu Sans, Arial, sans-serif" font-size="20" fill="#1D1D1D">'
                            f'{html.escape(attitudes[att]["nom"])}</text>')
        y += titre_h + cote + legende
    morceaux.append("</svg>")
    cairosvg.svg2png(bytestring="\n".join(morceaux).encode("utf-8"), write_to=str(sortie))


def page(triples, couleurs, src):
    """Fragment HTML ; src(nom) donne la source de chaque image."""
    c_mc = couleurs["roleMC"]
    cartes = []
    for qui in TRIPLES:
        t = triples[qui]
        c = couleurs[ROLES[qui]]
        cartes.append(
            f'<td style="width:33%; vertical-align:top; padding:10px; border:2px solid {c}; border-radius:10px; text-align:center;">'
            f'<img src="{src(qui + "_buste.png")}" alt="{html.escape(t["nom"])} : {html.escape(", ".join(t["attributs"]))}" '
            f'style="width:150px; height:auto;"><br>'
            f'<strong style="font-size:1.4em; color:{c};">{html.escape(t["nom"])}</strong><br>'
            f'<span style="color:#5F6368;">{html.escape(t["cote"])}</span>'
            f'<p style="font-style:italic; margin:8px 0;">{html.escape(t["accroche"])}</p>'
            f'<p style="text-align:left; margin:0;">{ROLE_COURT[qui]}</p></td>')
    familles = "".join(
        f'<li><strong>{html.escape(titre)}</strong> : {html.escape(sens)}</li>' for titre, _, sens in FAMILLES)
    alt_planche = "Les douze attitudes des triplés, en quatre familles : " + " ; ".join(
        f"{titre} ({', '.join(a for _, a in tetes)})" for titre, tetes, _ in FAMILLES)
    return f"""<div style="max-width:900px;">
<h3 style="color:{c_mc};">Mathis, Mériem et Phil : les triplés du cours</h3>
<p>La mécanique des milieux continus se lit de trois façons : par les mathématiques, par la mécanique de l'ingénieur et par la physique. Tout au long du cours, trois triplés portent ces trois regards. Aucun n'a raison seul : trouvez celui qui vous parle, et servez-vous des autres quand ils vous aident.</p>
<table style="width:100%; border-collapse:separate; border-spacing:10px;"><tr>
{''.join(cartes)}
</tr></table>
<p style="padding:8px 12px; border-left:4px solid {c_mc}; background:#F4F6F5;"><strong>La démarche du cours :</strong> regarder l'objet comme Phil, l'écrire comme Mériem, calculer comme Mathis (ou comme Mériem). Matrices ou tenseurs : les deux méthodes sont acceptables.</p>
<h4 style="color:{c_mc};">Leurs visages</h4>
<p>Les trois triplés ont les mêmes douze attitudes. Une attitude ne dit rien du triplé : elle vous dit ce qui se passe dans le cours à cet endroit.</p>
<p style="text-align:center;"><img src="{src('attitudes.png')}" alt="{html.escape(alt_planche)}" style="width:560px; max-width:100%; height:auto;"></p>
<ul>{familles}</ul>
<p>Pour tout savoir sur les triplés : <em>le livret des triplés</em> (PDF), dans cette section.</p>
</div>
"""


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--avatars", required=True, help="dossier des avatars SVG (buste/ et tete/)")
    p.add_argument("--profil", required=True, help="jeu de couleurs LaTeX du profil")
    p.add_argument("-o", "--sortie", default=".", help="dossier de sortie")
    a = p.parse_args()

    avatars, sortie = Path(a.avatars), Path(a.sortie)
    images = sortie / "images"
    images.mkdir(parents=True, exist_ok=True)
    triples = json.loads((DONNEES / "triples.json").read_text(encoding="utf-8"))
    attitudes = json.loads((DONNEES / "attitudes.json").read_text(encoding="utf-8"))
    couleurs = couleurs_profil(a.profil)

    for qui in TRIPLES:
        png(avatars / "buste" / f"{qui}_bienvenue.svg", images / f"{qui}_buste.png", 300)
    planche(avatars, attitudes, couleurs["roleMC"], images / "attitudes.png")

    (sortie / "page_moodle.html").write_text(page(triples, couleurs, lambda n: n), encoding="utf-8")

    def integree(nom):
        return "data:image/png;base64," + base64.b64encode((images / nom).read_bytes()).decode()
    # même fragment, images intégrées : à coller tel quel, sans déposer d'images
    (sortie / "page_moodle_integree.html").write_text(page(triples, couleurs, integree), encoding="utf-8")
    (sortie / "apercu.html").write_text(
        '<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Les triplés</title></head>'
        '<body style="font-family:Arial, sans-serif; color:#1D1D1D; margin:24px;">'
        + page(triples, couleurs, integree) + "</body></html>", encoding="utf-8")
    print(f"Écrit : {images}/ (4 PNG), page_moodle.html, page_moodle_integree.html, apercu.html")


if __name__ == "__main__":
    main()
