"""Analyse pour la promotion du quiz « Plutôt Mathis, Mériem ou Phil ? ».

Lit l'export (Excel ou CSV) du rapport « Interactions » de l'activité SCORM dans Moodle
et écrit une page HTML autonome, sans aucun nom d'étudiant :
  1. la diversité de la promotion : chaque profil placé dans un triangle
     Mathis / Mériem / Phil, et le nombre d'étudiants par résultat ;
  2. la répartition des réponses, situation par situation ;
  3. le mot du prof et l'invitation à poser des questions
     (repris de donnees/quiz_profil.json).
La page est à relire, puis à déposer dans Moodle (ressource Fichier,
ou code source d'une Page).

    python scripts/triples/analyse_quiz.py export_interactions.xlsx \
        --avatars <dossier des avatars> --profil profils/Autre/BD_Green_ColorScheme.tex \
        -o analyse_promo.html [--promo "MMC 2026-2027"]

Pour chaque étudiant, seule la dernière tentative compte. Le script lit le
profil enregistré (mathis2-meriem4-phil1) ou, à défaut, recompte les 7 réponses.
N'utilise que la bibliothèque standard de Python.
"""
import argparse
import base64
import csv
import html
import math
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # quiz_scorm.py, à côté
from quiz_scorm import NOMS, TRIPLES, classer, couleurs_profil, lire_quiz  # noqa: E402

PROFIL = re.compile(r"mathis\s*(\d)\D+meriem\s*(\d)\D+phil\s*(\d)", re.I)
COLONNES_ETUDIANT = re.compile(r"courriel|e-?mail|utilisateur|username|identifiant|id number|numéro", re.I)
COLONNES_NOM = re.compile(r"^(prénom|nom|nom complet|first ?name|last ?name|surname|name|full ?name)$", re.I)
COLONNE_TENTATIVE = re.compile(r"tentative|attempt", re.I)
REPONSE = re.compile(r"^(?:q\d+\s*[:=-]\s*)?(mathis|meriem|phil)$", re.I)


# ---------------------------------------------------------------- lecture
NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def colonne(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = 26 * n + ord(ch) - 64
    return n - 1


def lire_xlsx(fichier):
    """Première feuille d'un classeur Excel, en lignes de texte (bibliothèque standard seulement)."""
    with zipfile.ZipFile(fichier) as z:
        partages = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("x:si", NS):
                partages.append("".join(t.text or "" for t in si.iter(f"{{{NS['x']}}}t")))
        feuilles = sorted(n for n in z.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml$", n))
        racine = ET.fromstring(z.read(feuilles[0]))
    lignes = []
    for row in racine.iter(f"{{{NS['x']}}}row"):
        ligne = {}
        for c in row.findall("x:c", NS):
            genre, v = c.get("t"), c.find("x:v", NS)
            if genre == "s" and v is not None:
                texte = partages[int(v.text)]
            elif genre == "inlineStr":
                texte = "".join(t.text or "" for t in c.iter(f"{{{NS['x']}}}t"))
            else:
                texte = v.text if v is not None and v.text else ""
            ligne[colonne(c.get("r"))] = texte
        lignes.append([ligne.get(k, "") for k in range(max(ligne, default=-1) + 1)])
    return lignes


def lire_lignes(fichier):
    if zipfile.is_zipfile(fichier):
        return lire_xlsx(fichier)
    texte = Path(fichier).read_text(encoding="utf-8-sig")
    try:
        dialecte = csv.Sniffer().sniff(texte[:4096], delimiters=",;\t")
    except csv.Error:
        dialecte = csv.excel
    return list(csv.reader(texte.splitlines(), dialecte))


def lire_export(fichier, nb_questions):
    """Liste de profils {triplé: n} (une entrée par étudiant) et réponses par question."""
    lignes = lire_lignes(fichier)
    if not lignes:
        raise SystemExit("Export vide.")
    entete, donnees = lignes[0], lignes[1:]
    cles = [k for k, c in enumerate(entete) if COLONNES_ETUDIANT.search(c)]
    if not cles:
        cles = [k for k, c in enumerate(entete) if COLONNES_NOM.match(c.strip())]
    tentative = next((k for k, c in enumerate(entete) if COLONNE_TENTATIVE.search(c)), None)

    retenues = {}  # étudiant -> (tentative, n° de ligne, profil, réponses)
    ignorees = 0
    # Les colonnes d'identité ne sont jamais lues comme des réponses (un prénom « Phil »…).
    exclues = {k for k, c in enumerate(entete) if COLONNES_ETUDIANT.search(c) or COLONNES_NOM.match(c.strip())}
    for n, ligne in enumerate(donnees):
        cellules = [c.strip() for c in ligne]
        utiles = [c for k, c in enumerate(cellules) if k not in exclues]
        reponses = [m.group(1).lower() for m in map(REPONSE.match, utiles) if m]
        profil = None
        for c in utiles:
            m = PROFIL.search(c)
            if m:
                profil = dict(zip(TRIPLES, map(int, m.groups())))
                break
        if profil is None and len(reponses) == nb_questions:
            profil = Counter(reponses)
            profil = {q: profil.get(q, 0) for q in TRIPLES}
        if profil is None or sum(profil.values()) != nb_questions:
            ignorees += 1  # ligne sans quiz terminé (tentative en cours, ligne de total…)
            continue
        cle = tuple(cellules[k] for k in cles if k < len(cellules)) if cles else ("ligne", n)
        num = 0
        if tentative is not None and tentative < len(cellules):
            chiffres = re.findall(r"\d+", cellules[tentative])
            num = int(chiffres[0]) if chiffres else 0
        if cle not in retenues or (num, n) >= retenues[cle][:2]:
            retenues[cle] = (num, n, profil, reponses if len(reponses) == nb_questions else None)
    if not cles:
        print("Attention : aucune colonne d'identité trouvée ; chaque ligne compte pour un étudiant.")
    if ignorees:
        print(f"{ignorees} ligne(s) ignorée(s) : quiz non terminé ou ligne sans réponses.")
    profils = [v[2] for v in retenues.values()]
    par_question = [Counter() for _ in range(nb_questions)]
    for v in retenues.values():
        if v[3]:
            for k, t in enumerate(v[3]):
                par_question[k][t] += 1
    return profils, par_question


# ---------------------------------------------------------------- triangle
def image_svg(fichier):
    return "data:image/svg+xml;base64," + base64.b64encode(Path(fichier).read_bytes()).decode()


def triangle(profils, nb, couleurs, tetes):
    """Triangle Mathis (bas gauche), Mériem (bas droite), Phil (haut) ; un disque par profil."""
    L, H = 640, 690
    sommets = {"phil": (320, 140), "mathis": (70, 573), "meriem": (570, 573)}

    def point(c):
        x = sum(c[q] * sommets[q][0] for q in TRIPLES) / nb
        y = sum(c[q] * sommets[q][1] for q in TRIPLES) / nb
        return x, y

    def poly(points):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {L} {H}" width="100%" '
         f'style="max-width:{L}px" role="img" aria-labelledby="titre-triangle">',
         '<title id="titre-triangle">Profils de la promotion dans le triangle Mathis, Mériem, Phil</title>']
    # Zones « plutôt X » (4 réponses ou plus), bornées à mi-chemin entre 3 et 4.
    seuil = (nb + 1) / 2
    for q in TRIPLES:
        autres = [t for t in TRIPLES if t != q]
        coins = [{q: nb, autres[0]: 0, autres[1]: 0},
                 {q: seuil, autres[0]: nb - seuil, autres[1]: 0},
                 {q: seuil, autres[0]: 0, autres[1]: nb - seuil}]
        s.append(f'<polygon points="{poly(point(c) for c in coins)}" fill="{couleurs[q]}" fill-opacity="0.13"/>')
    s.append(f'<polygon points="{poly(sommets[q] for q in ("phil", "mathis", "meriem"))}" '
             f'fill="none" stroke="#9AA5A0" stroke-width="1.5"/>')
    # Tous les profils possibles, en points discrets.
    for m in range(nb + 1):
        for me in range(nb + 1 - m):
            x, y = point({"mathis": m, "meriem": me, "phil": nb - m - me})
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2" fill="#C3CBC7"/>')
    # Sommets : tête et nom.
    decal = {"phil": (0, -62), "mathis": (-14, 50), "meriem": (14, 50)}
    for q in TRIPLES:
        x, y = sommets[q]
        dx, dy = decal[q]
        s.append(f'<image href="{tetes[q]}" x="{x + dx - 34:.0f}" y="{y + dy - 34:.0f}" width="68" height="68"/>')
        ty = y + dy + (48 if q != "phil" else -40)
        s.append(f'<text x="{x + dx:.0f}" y="{ty:.0f}" text-anchor="middle" font-size="17" '
                 f'font-weight="600" fill="#1F2A30">{NOMS[q]}</text>')
    # Un disque par profil, aire proportionnelle au nombre d'étudiants.
    effectifs = Counter((c["mathis"], c["meriem"], c["phil"]) for c in profils)
    plus_grand = max(effectifs.values(), default=1)
    for (m, me, p), n in sorted(effectifs.items(), key=lambda e: -e[1]):
        x, y = point({"mathis": m, "meriem": me, "phil": p})
        r = 7 + 17 * math.sqrt(n / plus_grand)
        info = f"Mathis {m} · Mériem {me} · Phil {p} : {n} étudiant{'s' if n > 1 else ''}"
        s.append(f'<g><title>{html.escape(info)}</title>'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 8:.1f}" fill="transparent"/>'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{couleurs["cours"]}" '
                 f'fill-opacity="0.88" stroke="#FFFFFF" stroke-width="2"/>')
        if r >= 11:
            s.append(f'<text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="middle" font-size="14" '
                     f'font-weight="600" fill="#FFFFFF">{n}</text>')
        else:
            s.append(f'<text x="{x + r + 3:.1f}" y="{y + 4:.1f}" font-size="12" fill="#1F2A30">{n}</text>')
        s.append('</g>')
    s.append('</svg>')
    return "\n".join(s)


# ---------------------------------------------------------------- page
def resume(profils):
    """Effectifs par résultat, avec les mêmes règles que le quiz."""
    groupes = Counter()
    for c in profils:
        genre, t = classer(c)
        groupes["plutot_" + t[0] if genre == "plutot" else genre] += 1
    return groupes


def pluriel(n, mot):
    return f"{n} {mot}{'s' if n > 1 else ''}"


def page(profils, par_question, quiz, couleurs, tetes, promo):
    nb = len(quiz["questions"])
    total = len(profils)
    g = resume(profils)
    c_cours = couleurs["cours"]
    lignes_tableau = [
        *(f'<tr><td><span style="display:inline-block;width:12px;height:12px;border-radius:3px;'
          f'background:{couleurs[q]};margin-right:8px;"></span>Plutôt {NOMS[q]}</td>'
          f'<td style="text-align:right;">{g["plutot_" + q]}</td></tr>' for q in TRIPLES),
        f'<tr><td>Entre deux regards</td><td style="text-align:right;">{g["entre"]}</td></tr>',
        f'<tr><td>Les trois regards familiers</td><td style="text-align:right;">{g["equilibre"]}</td></tr>',
        f'<tr style="border-top:1px solid #C9D2CE;"><td><strong>Total</strong></td>'
        f'<td style="text-align:right;"><strong>{total}</strong></td></tr>']
    plutot = ", ".join(f'{g["plutot_" + q]} plutôt {NOMS[q]}' for q in TRIPLES)
    autres = g["entre"] + g["equilibre"]
    phrase = (f"{pluriel(total, 'étudiant')} {'ont' if total > 1 else 'a'} répondu : {plutot}, "
              f"et {autres} entre deux regards ou à l'aise avec les trois. "
              "Aucun regard n'est seul : la promotion les porte tous.")

    entetes = "".join(f'<th style="text-align:left;padding:4px 8px;">{NOMS[q]}</th>' for q in TRIPLES)
    lignes_q = []
    for k, (q, cpt) in enumerate(zip(quiz["questions"], par_question)):
        n = sum(cpt.values()) or 1
        cellules = "".join(
            f'<td style="padding:6px 8px;min-width:120px;"><div style="display:flex;align-items:center;gap:6px;">'
            f'<div style="height:10px;width:{80 * cpt[t] / n:.0f}px;background:{couleurs[t]};border-radius:2px;"></div>'
            f'<span>{round(100 * cpt[t] / n)} %</span></div></td>' for t in TRIPLES)
        lignes_q.append(f'<tr style="border-top:1px solid #E3E8E6;"><td style="padding:6px 8px;">'
                        f'{k + 1}. {html.escape(q["texte"])}</td>{cellules}</tr>')
    mot = "".join(f"<p>{html.escape(p)}</p>" for p in quiz["mot_du_prof"])
    titre = "Plutôt Mathis, Mériem ou Phil ? La promotion" + (f" {html.escape(promo)}" if promo else "")

    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title></head>
<body style="margin:0;font-family:'Segoe UI',Helvetica,Arial,sans-serif;color:#1F2A30;line-height:1.45;">
<div style="max-width:860px;margin:0 auto;padding:24px 20px 40px;">
<h2 style="color:{c_cours};">{titre}</h2>

<h3 style="color:{c_cours};">Une promotion variée</h3>
<p>{phrase}</p>
<div style="display:flex;flex-wrap:wrap;gap:24px;align-items:flex-start;">
<div style="flex:1 1 420px;">{triangle(profils, nb, couleurs, tetes)}</div>
<div style="flex:0 1 280px;">
<table style="border-collapse:collapse;width:100%;">{''.join(lignes_tableau)}</table>
<p style="color:#5B6870;font-size:.92rem;">Chaque disque est un profil, et sa taille dit combien d'entre vous l'ont obtenu
(survolez-le pour le détail). Plus un disque est près d'un triplé, plus ce regard vous est naturel.
Les coins teintés réunissent les profils à 4 réponses ou plus pour un même triplé ; le centre,
ceux qui passent d'un regard à l'autre.</p>
</div></div>

<h3 style="color:{c_cours};">Situation par situation</h3>
<table style="border-collapse:collapse;width:100%;font-size:.95rem;">
<tr><th style="text-align:left;padding:4px 8px;">Situation</th>{entetes}</tr>
{''.join(lignes_q)}
</table>

<h3 style="color:{c_cours};">Le mot du prof</h3>
<div style="padding:10px 14px;border-left:4px solid {c_cours};background:#F4F6F5;">{mot}</div>

<h3 style="color:{c_cours};">Une question ?</h3>
<p>{html.escape(quiz["invitation"])}</p>
</div></body></html>
"""


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("export", help="export Excel (.xlsx) ou CSV du rapport « Interactions » de l'activité SCORM")
    p.add_argument("--avatars", required=True, help="dossier des avatars SVG (sous-dossier tete/)")
    p.add_argument("--profil", required=True, help="jeu de couleurs LaTeX du profil")
    p.add_argument("-o", "--sortie", default="analyse_promo.html")
    p.add_argument("--promo", default="", help="nom de la promotion, ajouté au titre")
    a = p.parse_args()

    quiz = lire_quiz()
    nb = len(quiz["questions"])
    profils, par_question = lire_export(a.export, nb)
    if not profils:
        raise SystemExit("Aucune réponse dans cet export. Prenez le rapport « Interactions » de l'activité "
                         "(pas le rapport de base ni « Objets d'apprentissage »), avec les réponses affichées.")
    if len(profils) < 5:
        print("Attention : moins de 5 étudiants ; un profil peut alors se reconnaître.")
    couleurs = couleurs_profil(a.profil)
    tetes = {q: image_svg(Path(a.avatars) / "tete" / f"{q}_bienvenue.svg") for q in TRIPLES}
    Path(a.sortie).write_text(page(profils, par_question, quiz, couleurs, tetes, a.promo), encoding="utf-8")
    print(f"Écrit : {a.sortie} ({pluriel(len(profils), 'étudiant')})")


if __name__ == "__main__":
    main()
