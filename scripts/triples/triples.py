#!/usr/bin/env python3
"""Générateur des avatars des triplés (Mathis, Mériem, Phil).

Indépendant de Forge : bibliothèque standard de Python seulement (le PNG
demande en plus le paquet facultatif cairosvg). Forge pourra l'appeler en
ligne de commande ou l'importer :

    from triples import composer_svg
    svg = composer_svg("meriem", attitude="eureka", jeu="tmc", teinte="vert")

Un avatar est un empilement de pièces SVG (dossier pieces/), dessinées dans
des couleurs de référence que le générateur remplace par celles du jeu choisi.
Mode d'emploi : LISEZMOI.md.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
TRIPLES = ("mathis", "meriem", "phil")
ROLES = {"mathis": "roleMath", "meriem": "roleMeca", "phil": "rolePhy"}  # rôles déclarés dans les profils
JEUX = ("triples", "tmc", "trait")
TEINTES = ("vert", "bleu", "violet")
VB_BUSTE = "0 0 240 240"
VB_TETE = "34 2 172 172"
_HEX = re.compile(r"#[0-9A-Fa-f]{6}")


# ---------------------------------------------------------------------------
# Données
# ---------------------------------------------------------------------------
def _json(nom: str, dossier: Path = ICI) -> dict:
    return json.loads((dossier / "donnees" / nom).read_text(encoding="utf-8"))


def lire_piece(chemin: Path) -> str:
    """Contenu du groupe <g id="piece"> d'un fichier de pièce."""
    texte = chemin.read_text(encoding="utf-8")
    # le groupe se ferme par « </g> » en début de ligne (les groupes internes sont indentés) ;
    # ce qui suit (métadonnées ajoutées par un logiciel) est ignoré
    m = re.search(r'<g id="piece">\r?\n?(.*?)\r?\n</g>', texte, re.S)
    if not m:
        raise ValueError(f"Pièce illisible (groupe id=\"piece\" absent) : {chemin}")
    return m.group(1).strip("\n")


def pieces(dossier: Path = ICI) -> dict[str, str]:
    """Toutes les pièces, indexées par leur chemin sans extension (ex. 'yeux/Y3')."""
    base = dossier / "pieces"
    return {str(p.relative_to(base).with_suffix("")).replace("\\", "/"): lire_piece(p)
            for p in sorted(base.rglob("*.svg"))}


def decoder_code(code: str) -> tuple[str, str, str]:
    """'S1-Y1-B1' (ou 'S1 · Y1 · B1') -> ('S1', 'Y1', 'B1')."""
    parts = re.findall(r"[SYB]\d", code.upper())
    trouve = {p[0]: p for p in parts}
    if set(trouve) != {"S", "Y", "B"}:
        raise ValueError(f"Code d'expression incomplet : {code!r} (attendu par ex. S1-Y1-B1)")
    return trouve["S"], trouve["Y"], trouve["B"]


# ---------------------------------------------------------------------------
# Couleurs
# ---------------------------------------------------------------------------
def _hex(rgb) -> str:
    return "#" + "".join(f"{max(0, min(255, round(c))):02X}" for c in rgb)


def _rgb(hexa: str) -> tuple[int, int, int]:
    h = hexa.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def melanger_blanc(hexa: str, part_blanc: float) -> str:
    r, g, b = _rgb(hexa)
    return _hex(c + (255 - c) * part_blanc for c in (r, g, b))


def deriver(trait: str) -> dict[str, str]:
    """Demi-teinte et fond déduits d'une seule couleur de trait."""
    return {"trait": trait.upper(), "demi": melanger_blanc(trait, 0.55), "fond": melanger_blanc(trait, 0.87)}


def lire_profil(tex: Path) -> dict[str, str]:
    """Couleurs d'un jeu LaTeX de Forge (\\definecolor rgb/RGB/HTML, \\colorlet)."""
    texte = tex.read_text(encoding="utf-8", errors="replace")
    couleurs: dict[str, str] = {}
    for nom, modele, val in re.findall(r"^[^%\n]*\\definecolor\{(\w+)\}\{(\w+)\}\{([^}]*)\}", texte, re.M):
        v = [x.strip() for x in val.split(",")]
        if modele == "rgb":
            couleurs[nom] = _hex(float(x) * 255 for x in v)
        elif modele == "RGB":
            couleurs[nom] = _hex(float(x) for x in v)
        elif modele == "HTML":
            couleurs[nom] = "#" + v[0].upper()
    for nom, cible in re.findall(r"^[^%\n]*\\colorlet\{(\w+)\}\{(\w+)\}", texte, re.M):
        if cible in couleurs:
            couleurs[nom] = couleurs[cible]
    return couleurs


def couleurs(qui: str, jeu: str = "triples", teinte: str = "vert", couleur: str | None = None,
             profil: Path | None = None, dossier: Path = ICI) -> dict[str, str]:
    """Les cinq couleurs utiles : trait, demi, fond, plein, detail."""
    jc = _json("jeux_couleurs.json", dossier)
    if jeu not in JEUX:
        raise ValueError(f"Jeu inconnu : {jeu} (choix : {', '.join(JEUX)})")
    if jeu == "trait":
        c = dict(jc["trait"])
    elif couleur:
        c = deriver(couleur)
    else:
        if jeu == "triples" and qui in TRIPLES:
            entree = jc["triples"][qui]
        else:
            entree = jc["tmc"].get(teinte) or jc["tmc"]["vert"]
        c = {k: entree[k] for k in ("trait", "demi", "fond")}
        if profil:
            prof = lire_profil(Path(profil))
            if jeu == "triples" and qui in TRIPLES:
                # le rôle du triplé (roleMath, roleMeca, rolePhy), sinon la couleur nommée du JSON
                noms = [ROLES[qui], entree["profil"]]
            else:
                noms = ["roleMC"]
            nom = next((n for n in noms if n in prof), None)
            if nom is None:
                raise ValueError(f"Couleur {' ou '.join(noms)} absente du profil {profil}")
            c = deriver(prof[nom])
    c["plein"] = "#FFFFFF" if jeu == "trait" else c["trait"]
    c["detail"] = c["trait"] if jeu == "trait" else c["fond"]
    return c


def recolorer(svg: str, c: dict[str, str], dossier: Path = ICI) -> str:
    ref = _json("jeux_couleurs.json", dossier)["couleurs_de_reference"]
    table = {ref[k].upper(): c[k] for k in ("trait", "demi", "fond", "plein", "detail")}
    return _HEX.sub(lambda m: table.get(m.group(0).upper(), m.group(0)), svg)


# ---------------------------------------------------------------------------
# Composition
# ---------------------------------------------------------------------------
def couches(qui: str, s: str, y: str, b: str, buste: bool = True) -> list[str]:
    """Ordre d'empilement des pièces, du fond vers l'avant."""
    perso = qui in TRIPLES
    liste = []
    if perso and buste:
        liste.append(f"{qui}/buste")
    liste += ["tete", f"sourcils/{s}", f"yeux/{y}", f"bouche/{b}"]
    if perso:
        liste.append(f"{qui}/coiffe")
        if buste:
            liste.append(f"{qui}/accessoire")
    return liste


def composer_svg(qui: str = "mathis", attitude: str | None = "bienvenue", code: str | None = None,
                 jeu: str = "triples", teinte: str = "vert", couleur: str | None = None,
                 profil: Path | None = None, buste: bool = True, taille: int | None = 240,
                 dossier: Path = ICI) -> str:
    """Un avatar complet, en SVG autonome."""
    if qui not in TRIPLES + ("neutre",):
        raise ValueError(f"Triplé inconnu : {qui} (choix : {', '.join(TRIPLES)}, neutre)")
    if code is None:
        att = _json("attitudes.json", dossier)
        if attitude not in att:
            raise ValueError(f"Attitude inconnue : {attitude} (voir : python triples.py liste)")
        code = att[attitude]["code"]
    s, y, b = decoder_code(code)
    tout = pieces(dossier)
    manquantes = [n for n in couches(qui, s, y, b, buste) if n not in tout]
    if manquantes:
        raise ValueError("Pièces absentes : " + ", ".join(manquantes))
    corps = "\n".join(f'<g id="{n.replace("/", "-")}">\n{tout[n]}\n</g>' for n in couches(qui, s, y, b, buste))
    nom = _json("triples.json", dossier).get(qui, {}).get("nom", "Visage")
    dim = f' width="{taille}" height="{taille}"' if taille else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB_BUSTE if buste else VB_TETE}"{dim} '
           f'stroke-linecap="round" stroke-linejoin="round" role="img">\n'
           f'<title>{html.escape(nom)} — {s}-{y}-{b}</title>\n{corps}\n</svg>\n')
    return recolorer(svg, couleurs(qui, jeu, teinte, couleur, profil, dossier), dossier)


def ecrire(svg: str, sortie: Path, png: bool = False, taille: int = 240, pdf: bool = False) -> list[Path]:
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(svg, encoding="utf-8")
    faits = [sortie]
    if png or pdf:
        try:
            import cairosvg  # facultatif
        except ImportError:
            sys.exit("PNG ou PDF : installer d'abord le paquet cairosvg (pip install cairosvg), ou garder le SVG.")
    if png:
        p = sortie.with_suffix(".png")
        cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(p), output_width=taille * 2,
                         output_height=taille * 2)
        faits.append(p)
    if pdf:  # pour LaTeX (\includegraphics), vectoriel
        p = sortie.with_suffix(".pdf")
        cairosvg.svg2pdf(bytestring=svg.encode("utf-8"), write_to=str(p))
        faits.append(p)
    return faits


# ---------------------------------------------------------------------------
# Page de démonstration
# ---------------------------------------------------------------------------
def page_demo(dossier: Path = ICI) -> str:
    donnees = {
        "pieces": pieces(dossier),
        "triples": _json("triples.json", dossier),
        "attitudes": _json("attitudes.json", dossier),
        "jeux": _json("jeux_couleurs.json", dossier),
    }
    modele = (dossier / "modeles" / "demo.html").read_text(encoding="utf-8")
    js = json.dumps(donnees, ensure_ascii=False).replace("</", "<\\/")
    return modele.replace("/*__DONNEES__*/null", js)


# ---------------------------------------------------------------------------
# Ligne de commande
# ---------------------------------------------------------------------------
def _options_couleur(p: argparse.ArgumentParser) -> None:
    p.add_argument("--jeu", choices=JEUX, default="triples",
                   help="triples : une couleur par triplé ; tmc : couleur principale du thème ; trait : noir et blanc")
    p.add_argument("--teinte", choices=TEINTES, default="vert", help="teinte du jeu tmc (défaut : vert)")
    p.add_argument("--couleur", help="couleur de trait imposée, ex. #2B4F4A (demi-teinte et fond déduits)")
    p.add_argument("--profil", type=Path, help="jeu de couleurs LaTeX de Forge (ex. profils/Autre/BD_Green_ColorScheme.tex)")
    p.add_argument("--tete", action="store_true", help="tête seule, sans buste ni accessoire")
    p.add_argument("--taille", type=int, default=240, help="taille en pixels (défaut : 240)")
    p.add_argument("--png", action="store_true", help="écrit aussi un PNG (demande cairosvg)")
    p.add_argument("--pdf", action="store_true", help="écrit aussi un PDF, pour LaTeX (demande cairosvg)")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="triples.py", description="Avatars des triplés Mathis, Mériem et Phil.")
    sous = ap.add_subparsers(dest="commande", required=True)

    a = sous.add_parser("avatar", help="un avatar")
    a.add_argument("qui", choices=TRIPLES + ("neutre",))
    a.add_argument("attitude", nargs="?", default="bienvenue", help="nom d'attitude (voir liste)")
    a.add_argument("--code", help="expression sur mesure, ex. S2-Y3-B4 (remplace l'attitude)")
    a.add_argument("-o", "--sortie", type=Path, help="fichier SVG (défaut : <qui>_<attitude>.svg)")
    _options_couleur(a)

    lot = sous.add_parser("lot", help="tous les triplés dans toutes les attitudes")
    lot.add_argument("-o", "--sortie", type=Path, default=Path("avatars"), help="dossier (défaut : avatars)")
    _options_couleur(lot)

    d = sous.add_parser("demo", help="page de démonstration autonome")
    d.add_argument("-o", "--sortie", type=Path, default=ICI.parent.parent / "outils" / "triples" / "demo.html")

    sous.add_parser("liste", help="attitudes et pièces disponibles")

    arg = ap.parse_args(argv)
    try:
        if arg.commande == "liste":
            att = _json("attitudes.json")
            print("Attitudes :")
            for k, v in att.items():
                print(f"  {k:<14} {v['code']:<10} {v['nom']} — {v['usage']}")
            print("\nPièces :")
            for n in pieces():
                print("  " + n)
            return 0
        if arg.commande == "demo":
            arg.sortie.write_text(page_demo(), encoding="utf-8")
            print(f"Page écrite : {arg.sortie}")
            return 0
        commun = dict(jeu=arg.jeu, teinte=arg.teinte, couleur=arg.couleur, profil=arg.profil,
                      buste=not arg.tete, taille=arg.taille)
        if arg.commande == "avatar":
            nom = arg.code.replace(" ", "") if arg.code else arg.attitude
            sortie = arg.sortie or Path(f"{arg.qui}_{nom}.svg")
            svg = composer_svg(arg.qui, attitude=arg.attitude, code=arg.code, **commun)
            for f in ecrire(svg, sortie, arg.png, arg.taille, arg.pdf):
                print(f"Écrit : {f}")
            return 0
        if arg.commande == "lot":
            n = 0
            for qui in TRIPLES:
                for att in _json("attitudes.json"):
                    svg = composer_svg(qui, attitude=att, **commun)
                    n += len(ecrire(svg, arg.sortie / f"{qui}_{att}.svg", arg.png, arg.taille, arg.pdf))
            print(f"{n} fichiers écrits dans {arg.sortie}")
            return 0
    except (ValueError, FileNotFoundError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
