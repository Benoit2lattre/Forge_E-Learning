"""CapsuleForge — lecture d'un diaporama PowerPoint (.pptx), sans PowerPoint.

Lit dans l'archive : titre, notes, durée (minutage enregistré), audio de narration et états d'animation de
chaque diapositive. Un état = ce qui est visible après un clic ; l'état 0 est la diapositive à son ouverture.
Le fichier n'est jamais modifié. Les images sont produites à part, par PowerPoint lui-même (``pptx_images.py``).
:func:`reprendre` fait la reprise complète dans un chapitre (commande ``capsuleforge pptx``).

Formes d'annotation : une forme nommée « cf spot », « cf cadre », « cf pointeur » ou « cf cache » (volet Sélection de
PowerPoint) n'est jamais sur les images ; elle devient un objet du pas. Un pointeur tracé en ligne brisée
(forme libre) ou en trait donne une trajectoire.

Habillage (lot 6) : une forme « cf édition » n'est montrée que dans une capsule habillée pour une édition,
« cf édition ecole1 » seulement pour ce public (école ou variante), « cf nu » seulement dans la capsule nue ;
un texte ``{cours}``, ``{code}``, ``{promo}``… est un champ, rempli à l'export d'une édition (vide dans la
capsule nue). La lecture les repère (``edition``, ``champs``, ``pieds``) ; l'export est fait par ``pptx_images``.

Limite connue : PowerPoint n'enregistre pas l'instant des clics pendant une narration, seulement la durée de
la diapositive ; les apparitions sont donc réparties sur cette durée, à régler ensuite.
Licence : GPL v3.
"""
from __future__ import annotations

import posixpath
import re
import wave
import zipfile
import io
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
P = "{%s}" % NS["p"]
EMU_PAR_POUCE = 914400
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
A14_M = "{http://schemas.microsoft.com/office/drawing/2010/main}m"


def _formes(conteneur, tags: tuple) -> list:
    """Enfants d'un arbre de formes, y compris ceux d'un bloc de compatibilité (``mc:AlternateContent`` : une
    forme qui porte une équation native est rangée là, avec une image de secours que l'on ignore)."""
    out = []
    for e in conteneur:
        if e.tag in tags:
            out.append(e)
        elif e.tag == MC + "AlternateContent":
            choix = e.find(MC + "Choice")
            if choix is not None:
                out.extend(x for x in choix if x.tag in tags)
    return out


_INDICE = dict(zip("0123456789+-=()aehijklmnoprstuvx", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ"))
_EXPOSANT = dict(zip("0123456789+-=()abcdefghijklmnoprstuvwxyzT", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻᵀ"))


def _decale(e) -> int:
    """Décalage vertical d'un morceau de texte (``a:r``, ``a:fld``) : ``baseline`` en millièmes de %, 0 sans."""
    r = e.find("{%s}rPr" % NS["a"])
    try:
        return int(r.get("baseline", 0)) if r is not None else 0
    except ValueError:
        return 0


def _indice(t: str, decale: int) -> str:
    """Texte d'un morceau mis en indice ou en exposant dans PowerPoint, écrit avec les caractères Unicode
    correspondants quand ils existent tous (a + i en indice → aᵢ) ; sinon le texte tel quel."""
    table = _INDICE if decale < 0 else _EXPOSANT if decale > 0 else None
    if not table or not t or any(c not in table for c in t):
        return t
    return "".join(table[c] for c in t)


def _paragraphe_maths(par) -> list[tuple[str, str]]:
    """Morceaux d'un paragraphe qui contient des équations natives : ``[("t", texte) | ("f", latex)]``."""
    import omml
    out = []
    for e in par:
        if e.tag == A14_M:
            for om in e.iter(omml.M + "oMath"):
                x = omml.latex(om)
                if x:
                    out.append(("f", x))
        elif e.tag in ("{%s}r" % NS["a"], "{%s}fld" % NS["a"]):
            out.append(("t", _indice("".join(t.text or "" for t in e.iter("{%s}t" % NS["a"])), _decale(e))))
        elif e.tag == "{%s}br" % NS["a"]:
            out.append(("t", " "))
    return out


def _rels(z: zipfile.ZipFile, chemin: str) -> dict:
    """Renvoie les relations d'une partie de l'archive : ``{rId: (type court, cible résolue)}``."""
    d, f = posixpath.split(chemin)
    nom = f"{d}/_rels/{f}.rels"
    if nom not in z.namelist():
        return {}
    out = {}
    for r in ET.fromstring(z.read(nom)):
        cible = r.get("Target", "")
        if r.get("TargetMode") != "External":
            cible = posixpath.normpath(posixpath.join(d, cible))
        out[r.get("Id")] = (r.get("Type", "").rsplit("/", 1)[-1], cible)
    return out


def _texte(noeud) -> str:
    """Renvoie le texte d'un nœud, un paragraphe non vide par ligne."""
    lignes = []
    for par in noeud.iter("{%s}p" % NS["a"]):
        morceaux, decale = [], 0
        for e in par.iter():
            if e.tag in ("{%s}r" % NS["a"], "{%s}fld" % NS["a"]):   # indice ou exposant de ce morceau
                decale = _decale(e)
            elif e.tag == "{%s}t" % NS["a"]:
                morceaux.append(_indice(e.text or "", decale))
            elif e.tag == "{%s}br" % NS["a"]:              # retour à la ligne dans un paragraphe (Maj+Entrée)
                morceaux.append("\n")
        lignes.extend("".join(morceaux).split("\n"))
    return "\n".join(l for l in lignes if l.strip()).strip()


# --------------------------------------------------------------------------- balises de style d'un paragraphe
# La mise en forme d'un paragraphe PowerPoint est rangée à côté du texte, en morceaux (« runs »). Pour qu'elle
# survive à la traduction, chaque passage dont le style VISIBLE diffère du style dominant du paragraphe est entouré
# d'une balise numérotée : « <1>Question éclair :</1> combien vaut δᵢᵢ… ». Celui qui traduit place les balises ;
# les styles eux-mêmes restent dans le diaporama. Ne comptent pas : la langue, l'orthographe et les autres attributs
# invisibles ; un morceau sans lettre ni chiffre (ponctuation, symbole, espace) ne fait jamais une balise à lui seul ;
# indices, exposants et police des symboles se déduisent du caractère (pas de balise).
BALISE = re.compile(r"</?(\d+)>")


def sans_balises(texte) -> str:
    """Texte sans ses balises de style (``<1>…</1>``)."""
    return BALISE.sub("", str(texte or ""))


def _style_visible(r, avec_taille: bool) -> tuple:
    """Style visible d'un morceau : gras, italique, souligné, couleur, taille (au point), lien."""
    A = "{%s}" % NS["a"]
    p = r.find(A + "rPr")
    if p is None:
        return (False, False, False, None, None, False)
    col = next((c.get("val") for c in p if c.tag in (A + "solidFill",) for c in c), None)
    sz = p.get("sz")
    h = p.find(A + "hlinkClick")
    lien = False
    if h is not None:                                   # couleur du lien : celle du texte (« ahyp:hlinkClr tx »), ou du thème
        lien = "texte" if any(e.tag.endswith("}hlinkClr") and e.get("val") == "tx" for e in h.iter()) else "theme"
    return (p.get("b") in ("1", "true"), p.get("i") in ("1", "true"), (p.get("u") or "none") != "none", col,
            round(int(sz) / 100) if (sz and avec_taille) else None, lien)


def _lettre(t: str) -> bool:
    return any(c.isalnum() for c in t)


def texte_balise(pars) -> tuple[str, dict]:
    """Texte d'un ou plusieurs paragraphes (``a:p``, réunis par une espace) avec ses balises de style, et le style de
    chaque balise par rapport au style dominant : ``{"1": "g"}`` (g gras, i italique, s souligné, c couleur,
    t taille, l lien, h lien dans la couleur de lien du thème). Indices et exposants écrits en Unicode, comme ``_texte``."""
    A = "{%s}" % NS["a"]
    morceaux = []                                       # [texte, élément ou None]
    for k, par in enumerate(pars):
        if k:
            morceaux.append([" ", None])
        for e in par:
            if e.tag in (A + "r", A + "fld"):
                t = "".join(x.text or "" for x in e.iter(A + "t"))
                if t:
                    morceaux.append([_indice(t, _decale(e)), e])
            elif e.tag == A + "br":
                morceaux.append(["\n", None])
    lettres = [e for t, e in morceaux if e is not None and _lettre(t)]
    avec_taille = all(e.find(A + "rPr") is not None and e.find(A + "rPr").get("sz") for e in lettres)
    st = [(_style_visible(e, avec_taille) if e is not None else None) for _, e in morceaux]
    poids: dict = {}
    for (t, e), s in zip(morceaux, st):
        if e is not None and _lettre(t):
            poids[s] = poids.get(s, 0) + sum(c.isalnum() for c in t)
    texte = "".join(t for t, _ in morceaux)
    if len(poids) < 2:
        return texte.replace("\n", " ").strip(), {}
    dom = max(poids, key=poids.get)
    # style retenu : un morceau sans lettre garde le sien seulement s'il touche (espaces mis à part) un morceau
    # à lettres de même style ; sinon il prend le style dominant (ponctuation, symbole : pas de balise à lui seul)
    eff = list(st)
    n = len(morceaux)
    for k, (t, e) in enumerate(morceaux):
        if _lettre(t) and e is not None:
            continue
        if eff[k] is None or eff[k] == dom:
            eff[k] = dom if (e is not None and t.strip()) else None
            continue
        voisin = False
        for pas in (-1, 1):
            j = k + pas
            while 0 <= j < n and not morceaux[j][0].strip():
                j += pas
            if 0 <= j < n and st[j] == st[k] and _lettre(morceaux[j][0]):
                voisin = True
        eff[k] = st[k] if voisin else dom
    # les espaces seules prennent le style de part et d'autre s'il est le même, sinon le dominant
    for k, (t, e) in enumerate(morceaux):
        if eff[k] is None:
            av = next((eff[j] for j in range(k - 1, -1, -1) if eff[j] is not None), dom)
            ap = next((eff[j] for j in range(k + 1, n) if eff[j] is not None), dom)
            eff[k] = av if av == ap else dom
    out, styles, num, cur = "", {}, 0, None
    for (t, _), s in zip(morceaux, eff):
        if s != cur:
            if cur is not None and cur != dom:
                out += f"</{num}>"
            if s != dom:
                num += 1
                out += f"<{num}>"
                drap = "".join(c for c, k in zip("gisctl", range(6)) if s[k] != dom[k] and (k != 3 or s[k] is not None))
                if s[5] == "theme":
                    drap += "h"                         # lien affiché dans la couleur de lien du thème
                styles[str(num)] = drap or "c"
            cur = s
        out += t
    if cur is not None and cur != dom:
        out += f"</{num}>"
    out = re.sub(r"<(\d+)>(\s+)", r"\2<\1>", out)                  # espaces hors des balises
    out = re.sub(r"(\s+)</(\d+)>", r"</\2>\1", out)
    return out.replace("\n", " ").strip(), styles           # espaces gardées telles quelles (insécables comprises)


PREFIXE = "cf"                                     # formes d'annotation : nommées « cf spot », « cf pointeur »…
TYPES_CF = {"spot": "spot", "cadre": "cadre", "pointeur": "pointeur", "pointer": "pointeur", "cache": "cache"}


def _type_cf(nom: str) -> str | None:
    """Renvoie le type d'objet d'un nom de forme d'annotation (« cf spot », « CF-Pointeur 2 », « cf: cadre »…).

    Renvoie ``None`` si le nom n'est pas celui d'une annotation.
    """
    m = re.match(r"^\s*cf[\s:_-]+([a-zà-ÿ]+)", (nom or "").lower())
    return TYPES_CF.get(m.group(1)) if m else None


CHAMPS = ("cours", "code", "bloc", "promo", "annee", "ecole", "declinaison", "edition", "enseignant", "capsule")
CHAMP = re.compile(r"\{(" + "|".join(CHAMPS) + r")\}")
EDITION = re.compile(r"^\s*cf[\s:_-]+(édition|edition|nu)(?=$|[\s:_,;-])[\s:_,;-]*(.*)$")


def _cas_edition(nom: str) -> tuple[str, list[str]] | None:
    """Renvoie ``("edition", publics)`` pour « cf édition [public…] », ``("nu", [])`` pour « cf nu », sinon ``None``.

    Les publics (noms d'école ou de variante) sont séparés par des espaces ou des virgules ; une liste vide veut
    dire « toute édition ».
    """
    m = EDITION.match((nom or "").lower())
    if not m:
        return None
    if m.group(1) == "nu":
        return "nu", []
    return "edition", [x for x in re.split(r"[\s,;]+", m.group(2)) if x]


def _formes_edition(racine) -> list[dict]:
    """Renvoie les formes d'édition d'une diapositive (« cf édition … », « cf nu »), groupes compris :
    ``[{spid, nom, cas, publics}]``."""
    arbre = racine.find("p:cSld/p:spTree", NS)
    out = []
    if arbre is None:
        return out
    for c in arbre.iter(P + "cNvPr"):
        cas = _cas_edition(c.get("name"))
        if cas:
            out.append({"spid": int(c.get("id")), "nom": c.get("name"), "cas": cas[0], "publics": cas[1]})
    return out


def _champs(racine) -> dict:
    """Renvoie les champs (``{cours}``, ``{promo}``…) des formes de texte et des tableaux : ``{spid: [noms]}``.

    Un champ coupé en plusieurs morceaux de mise en forme est reconnu (le texte du paragraphe est recollé).
    """
    A = "{%s}" % NS["a"]
    out = {}
    arbre = racine.find("p:cSld/p:spTree", NS)
    if arbre is None:
        return out
    for el in arbre.iter():
        if el.tag not in (P + "sp", P + "graphicFrame"):
            continue
        c = el.find("*/p:cNvPr", NS)
        if c is None:
            continue
        noms = []
        for par in el.iter(A + "p"):
            t = "".join(x.text or "" for x in par.iter(A + "t"))
            noms += [m.group(1) for m in CHAMP.finditer(t)]
        if noms:
            out[int(c.get("id"))] = sorted(set(noms))
    return out


def _pieds(racine) -> list[int]:
    """Renvoie les espaces réservés de pied de page et de date d'une diapositive (cachés avec le masque nu)."""
    out = []
    for sp in racine.iter(P + "sp"):
        ph = sp.find("p:nvSpPr/p:nvPr/p:ph", NS)
        if ph is not None and ph.get("type") in ("ftr", "dt"):
            out.append(int(sp.find("p:nvSpPr/p:cNvPr", NS).get("id")))
    return out


SEPARATEURS = " \t·•|,;:/—–-"


def remplir_texte(texte: str, valeurs: dict) -> str:
    """Remplit les champs ``{cours}``… d'un texte ; un champ vide part avec un séparateur voisin, comme à l'export
    PowerPoint (« Benoit Delattre - {code} » → « Benoit Delattre » dans la capsule nue)."""
    lignes = []
    for t in str(texte or "").split("\n"):
        for _ in range(50):
            m = CHAMP.search(t)
            if not m:
                break
            v = str(valeurs.get(m.group(1)) or "")
            if v:
                t = t[:m.start()] + v + t[m.end():]
                continue
            i, j = m.start(), m.end()
            k = i
            while k > 0 and t[k - 1] in SEPARATEURS:
                k -= 1
            n = j
            while n < len(t) and t[n] in SEPARATEURS:
                n += 1
            t = t[:k] + t[j:] if n == len(t) else t[:i] + t[n:]
        lignes.append(t)
    return "\n".join(lignes).strip()


def vide(texte: str) -> bool:
    """Vrai si un texte n'a plus que des espaces et des séparateurs."""
    return not re.sub(r"[\s·•|,;:/—–\-()]+", "", texte or "")


def _formule_tikz(corps: str) -> str | None:
    """Formule d'une image IguanaTeX faite en TikZ, ou ``None`` si c'est un dessin.

    Une formule TikZ est une chaîne de nœuds mathématiques posés bout à bout à partir d'un nœud ``(base)`` en (0,0)
    (les flèches, accolades et étiquettes dessinées autour ne sont pas reprises). Un schéma (axes, figure) ou un
    gabarit fait de matrices TikZ n'a pas de texte : il reste une image, sans code dans le volet « Texte ».
    """
    if "\\matrix" in corps or not re.search(r"\\node(?:\[[^\]]*\])?\s*\(base\)\s*at\s*\(0,\s*0\)", corps):
        return None
    morceaux = re.findall(r"\\node(?:\[[^\]]*\])?\s*\([^()]*\)\s*at\s*\((?:[^()]|\([^()]*\))*\)\s*\{\$(.*?)\$\}\s*;", corps, re.S)
    return " ".join(" ".join(morceaux).split()) or None


def _latex_iguanatex(z: zipfile.ZipFile, rels_diapo: dict, el) -> str | None:
    """Renvoie la formule LaTeX d'une équation IguanaTeX (étiquette ``LATEXADDIN`` de la forme), sans préambule."""
    nv = next((x for x in el if x.tag.endswith("Pr") and x.tag.startswith(P + "nv")), None)
    if nv is None:
        return None
    for t in nv.iter(P + "tags"):
        cible = rels_diapo.get(t.get("{%s}id" % NS["r"]))
        if not cible or cible[1] not in z.namelist():
            continue
        for tag in ET.fromstring(z.read(cible[1])).iter(P + "tag"):
            if tag.get("name") == "LATEXADDIN":
                src = tag.get("val") or ""
                corps = src.split("\\begin{document}")[-1].split("\\end{document}")[0]
                corps = corps.strip()
                if "\\begin{tikzpicture}" in corps:
                    return _formule_tikz(corps)
                for a, b in (("$$", "$$"), ("\\[", "\\]"), ("$", "$")):
                    if corps.startswith(a) and corps.endswith(b) and len(corps) > len(a) + len(b):
                        corps = corps[len(a):-len(b)]
                        break
                return " ".join(corps.split()) or None
    return None


def _liens(par, rels: dict) -> list[dict]:
    """Liens hypertextes d'un paragraphe : ``[{texte, url}]`` (morceaux qui se suivent vers la même adresse réunis)."""
    A = "{%s}" % NS["a"]
    out, avant = [], None
    for r in par.findall(A + "r"):
        h = r.find(A + "rPr/" + A + "hlinkClick")
        cible = rels.get(h.get("{%s}id" % NS["r"])) if h is not None else None
        url = cible[1] if cible and re.match(r"(https?:|mailto:)", cible[1] or "", re.I) else None
        t = "".join(x.text or "" for x in r.iter(A + "t"))
        if url and out and avant == url:
            out[-1]["texte"] += t
        elif url and t.strip():
            out.append({"texte": t, "url": url})
        avant = url
    for x in out:
        x["texte"] = x["texte"].strip()
    return [x for x in out if x["texte"]]


def _xfrm(el) -> tuple[int, int]:
    """Coin haut-gauche d'une forme (``y, x``) pour l'ordre de lecture ; (0, 0) si la forme n'a pas de position."""
    x = el.find("p:spPr/a:xfrm/a:off", NS)
    if x is None:
        x = el.find("p:grpSpPr/a:xfrm/a:off", NS)
    if x is None:
        x = el.find("p:xfrm/a:off", NS)
    return (int(x.get("y")), int(x.get("x"))) if x is not None else (0, 0)


def _etat_de(spids: list, par: int | None, etats: list) -> int:
    """Premier état où un élément est visible : la forme (ou l'un de ses groupes) et, s'il y a lieu, son paragraphe."""
    for k, caches in enumerate(etats):
        cache = False
        for c in caches:
            if isinstance(c, list):
                if par is not None and c[0] in spids and c[1] <= par <= c[2]:
                    cache = True
            elif c in spids:
                cache = True
        if not cache:
            return k
    return max(0, len(etats) - 1)


def texte_diapo(z: zipfile.ZipFile, chemin: str, racine, etats: list) -> list[dict]:
    """Texte d'une diapositive, dans l'ordre de lecture (titre d'abord, puis de haut en bas et de gauche à droite).

    Blocs : ``{texte, titre: true}``, ``{texte, niveau}`` (un paragraphe, niveau de puce à partir de 0),
    ``{formule}`` (LaTeX d'une équation IguanaTeX), ``{cellules: [[{texte}…]…]}`` (tableau). Chaque bloc porte, s'il
    y a lieu, ``etat`` (premier état où il est visible) et, pour une forme d'édition, ``cas`` et ``publics``. Les
    annotations « cf … », les médias, les images et les pieds de page n'y sont pas ; les champs ``{cours}``… restent
    écrits tels quels (remplis à la construction).
    """
    A = "{%s}" % NS["a"]
    rels = _rels(z, chemin)
    arbre = racine.find("p:cSld/p:spTree", NS)
    titres, autres = [], []

    def ajouter(liste, bloc, spids, par, ed):
        k = _etat_de(spids, par, etats)
        if k:
            bloc["etat"] = k
        if ed:
            bloc["cas"] = ed[0]
            if ed[1]:
                bloc["publics"] = ed[1]
        liste.append(bloc)

    def visiter(el, ancetres: list, ed):
        c = el.find("*/p:cNvPr", NS)
        if c is None:
            return
        spid, nom = int(c.get("id")), c.get("name") or ""
        if _type_cf(nom):
            return                                                    # annotation : jamais du texte de diapositive
        ed = _cas_edition(nom) or ed
        spids = ancetres + [spid]
        latex = _latex_iguanatex(z, rels, el)
        if latex:
            ajouter(autres, {"formule": latex}, spids, None, ed)
            return
        if el.tag == P + "grpSp":
            for e in sorted(_formes(el, (P + "sp", P + "grpSp", P + "graphicFrame", P + "pic")), key=_xfrm):
                visiter(e, spids, ed)
            return
        if el.tag == P + "graphicFrame":
            tbl = el.find(".//" + A + "tbl")
            if tbl is not None:
                lignes = []
                for tr in tbl.findall(A + "tr"):
                    ligne = []
                    for tc in tr.findall(A + "tc"):
                        t, st = texte_balise(list(tc.iter(A + "p")))
                        ligne.append({"texte": t, "styles": st} if st else {"texte": t})
                    lignes.append(ligne)
                if any(x["texte"] for l in lignes for x in l):
                    ajouter(autres, {"cellules": lignes}, spids, None, ed)
            return
        if el.tag != P + "sp":
            return                                                    # image, média, connecteur
        ph = el.find("p:nvSpPr/p:nvPr/p:ph", NS)
        if ph is not None and ph.get("type") in ("ftr", "dt", "sldNum"):
            return
        corps = el.find("p:txBody", NS)
        if corps is None:
            return
        titre = ph is not None and ph.get("type") in ("title", "ctrTitle")
        for i, par in enumerate(corps.findall(A + "p")):
            if par.find(A14_M) is not None:             # équation native (Insertion, Équation)
                morceaux = _paragraphe_maths(par)
                if not "".join(x for k, x in morceaux if k == "t").strip():
                    for k, x in morceaux:
                        if k == "f":
                            ajouter(autres, {"formule": x}, spids, i, ed)
                    continue
                t = " ".join("".join(x if k == "t" else f"\\({x}\\)" for k, x in morceaux).split())
                ajouter(titres if titre else autres, {"texte": t, "maths": True}, spids, i, ed)
                continue
            t, styles = texte_balise([par])               # balises de style : la mise en forme suit la traduction
            if not t:
                continue
            if titre:
                b = {"texte": t, "titre": True}
            else:
                ppr = par.find(A + "pPr")
                niveau = int(ppr.get("lvl") or 0) if ppr is not None else 0
                b = {"texte": t, "niveau": niveau} if niveau else {"texte": t}
            if styles:
                b["styles"] = styles
            liens = _liens(par, rels)
            if liens:
                b["liens"] = liens
            ajouter(titres if titre else autres, b, spids, i, ed)

    if arbre is None:
        return []
    for el in sorted(_formes(arbre, (P + "sp", P + "grpSp", P + "graphicFrame", P + "pic")), key=_xfrm):
        visiter(el, [], None)
    out, vus = [], set()
    for b in titres + autres:
        if b.get("formule") is not None and _etiquette(b["formule"]):
            continue                                                  # « F », « σ » posés sur un schéma
        if b.get("texte") is not None and not re.search(r"[^\W\d_]", sans_balises(b["texte"])):
            continue                                                  # « 1. », « 0. » : numéros de section
        if b.get("texte") is not None and not b.get("titre") and re.fullmatch(r"\s*\w[\w₀-₉]?\s*", sans_balises(b["texte"])):
            continue                                                  # « x », « σ », « F₁ » : étiquette d'un schéma
        cle = repr({k: v for k, v in b.items() if k != "etat"})
        if cle in vus:
            continue
        vus.add(cle)
        out.append(b)
    return out


def _etiquette(latex: str) -> bool:
    """Vrai si une formule n'est qu'un symbole (lettre, lettre grecque), une fois retirées les commandes de couleur
    à un argument (``\\TR{F}``) : une étiquette de schéma, pas du texte à lire."""
    t = latex
    for _ in range(5):
        t2 = re.sub(r"\\[A-Za-z]+\s*\{\s*(.*?)\s*\}$", r"\1", t.strip())
        if t2 == t:
            break
        t = t2
    return bool(re.fullmatch(r"\s*(\\[A-Za-z]+|[A-Za-z])\s*(_\{?\w\}?)?\s*", t))


def _formes_cf(racine, journal: list) -> list[dict]:
    """Renvoie les formes d'annotation d'une diapositive (premier niveau), en unités du diaporama (EMU).

    Chaque forme est un dictionnaire ``{spid, type, nom, cadre: [x, y, l, h], forme, trajet: [[x, y], …]}``
    (``forme`` et ``trajet`` seulement s'ils s'appliquent). Les remarques (formes ignorées, rotation non lue)
    sont ajoutées à ``journal``.
    """
    A = "{%s}" % NS["a"]
    arbre = racine.find("p:cSld/p:spTree", NS)
    out = []
    if arbre is None:
        return out
    for g in arbre.iter(P + "grpSp"):                                 # dans un groupe : position relative, non lue
        for c in g.iter(P + "cNvPr"):
            if _type_cf(c.get("name")) and c is not g.find("p:nvGrpSpPr/p:cNvPr", NS):
                journal.append(f"forme « {c.get('name')} » dans un groupe : ignorée (la sortir du groupe)")
    for sp in arbre:
        if sp.tag not in (P + "sp", P + "cxnSp", P + "pic"):
            continue
        c = sp.find("*/p:cNvPr", NS)
        typ = _type_cf(c.get("name")) if c is not None else None
        if not typ:
            continue
        xfrm = sp.find("p:spPr/a:xfrm", NS)
        if xfrm is None or xfrm.find("a:off", NS) is None:
            journal.append(f"forme « {c.get('name')} » sans position : ignorée")
            continue
        off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
        x, y, l, h = int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy"))
        fh, fv = xfrm.get("flipH") == "1", xfrm.get("flipV") == "1"
        if xfrm.get("rot") not in (None, "0"):
            journal.append(f"forme « {c.get('name')} » : rotation non lue (position approchée)")
        f = {"spid": int(c.get("id")), "type": typ, "nom": c.get("name"), "cadre": [x, y, l, h]}
        geo = sp.find("p:spPr/a:prstGeom", NS)
        if geo is not None and geo.get("prst") == "ellipse":
            f["forme"] = "ellipse"
        if typ == "pointeur":
            pts = []
            chemin = sp.find("p:spPr/a:custGeom/a:pathLst/a:path", NS)
            if chemin is not None:                                     # forme libre : sommets de la ligne brisée
                w, hh = float(chemin.get("w") or 1) or 1.0, float(chemin.get("h") or 1) or 1.0
                for seg in chemin:
                    pt = seg.findall(A + "pt")
                    if pt and seg.tag in (A + "moveTo", A + "lnTo", A + "cubicBezTo", A + "quadBezTo"):
                        u, v = float(pt[-1].get("x")) / w, float(pt[-1].get("y")) / hh
                        pts.append([x + (1 - u if fh else u) * l, y + (1 - v if fv else v) * h])
            elif sp.tag == P + "cxnSp" or (geo is not None and geo.get("prst") in ("line", "straightConnector1")):
                pts = [[x + (l if fh else 0), y + (h if fv else 0)], [x + (0 if fh else l), y + (0 if fv else h)]]
            if len(pts) >= 2:
                f["trajet"] = pts
        out.append(f)
    return out


def _etats(racine, ignorer: set | None = None) -> tuple[list[list], bool]:
    """Renvoie les états d'animation d'une diapositive et l'indication d'une animation par paragraphe.

    Pour chaque état, la liste de ce qui est caché : une forme (son identifiant) ou des paragraphes d'une forme
    (``[identifiant, premier, dernier]``, comptés à partir de 0). Le booléen renvoyé est vrai si une animation
    vise des paragraphes. Les formes de ``ignorer`` (annotations) ne sont pas prises en compte.
    """
    seq = next((n for n in racine.iter(P + "cTn") if n.get("nodeType") == "mainSeq"), None)
    if seq is None:
        return [[]], False
    groupes = []                                   # [(automatique, [(classe, forme)])]
    par_paragraphe = False
    enfants = seq.find(P + "childTnLst")
    for par in (enfants if enfants is not None else []):
        ctn = par.find(P + "cTn")
        if ctn is None:
            continue
        auto = any(c.get("evt") == "onBegin" for c in ctn.iter(P + "cond"))
        effets = []
        for e in ctn.iter(P + "cTn"):
            classe = e.get("presetClass")
            if classe not in ("entr", "exit"):
                continue
            formes = []
            for cible in e.iter(P + "spTgt"):
                s = int(cible.get("spid"))
                rg = cible.find(P + "txEl/" + P + "pRg")
                if rg is not None:
                    par_paragraphe = True
                    s = (s, int(rg.get("st")), int(rg.get("end")))
                if (s[0] if isinstance(s, tuple) else s) in (ignorer or ()):
                    continue                                          # annotation : jamais sur l'image
                if s not in formes:
                    formes.append(s)
            effets += [(classe, s) for s in formes]
        groupes.append((auto, effets))
    premier = {}
    for _, effets in groupes:
        for classe, s in effets:
            premier.setdefault(s, classe)
    cachees = {s for s, c in premier.items() if c == "entr"}       # ce qui entre plus tard est caché au départ
    etats: list[list[int]] = []
    for i, (auto, effets) in enumerate(groupes):
        if not (auto and i == 0) and not etats:
            etats.append(_tri(cachees))                           # état 0 avant le premier clic
        for classe, s in effets:
            cachees.discard(s) if classe == "entr" else cachees.add(s)
        if auto and i == 0:
            continue                                                # effets joués à l'ouverture : dans l'état 0
        if effets:
            etats.append(_tri(cachees))
    if not etats:
        etats.append(_tri(cachees))
    # deux états identiques de suite (effets d'emphase seulement) n'en font qu'un
    out = [etats[0]]
    for e in etats[1:]:
        if e != out[-1]:
            out.append(e)
    return out, par_paragraphe


P14 = "{http://schemas.microsoft.com/office/powerpoint/2010/main}"


def _videos(racine, rels: dict, etats: list) -> list[dict]:
    """Vidéos posées sur une diapositive : fichier, recadrage, place, état où elle apparaît et options de lecture.

    Options lues dans l'animation : ``plein_ecran`` (lire en plein écran), ``masquer`` (masquer pendant la
    non-lecture), ``boucle`` (en boucle jusqu'à l'arrêt), ``rembobiner`` (revenir au début après la lecture).
    """
    out = []
    reglages = {}                                                   # options par forme, lues dans <p:video>
    for v in racine.iter(P + "video"):
        cm = v.find(P + "cMediaNode")
        if cm is None:
            continue
        cible = cm.find(P + "tgtEl/" + P + "spTgt")
        if cible is None:
            continue
        ctn = cm.find(P + "cTn")
        reglages[int(cible.get("spid"))] = {
            "plein_ecran": v.get("fullScrn") in ("1", "true"),
            "masquer": cm.get("showWhenStopped") in ("0", "false"),
            "boucle": ctn is not None and ctn.get("repeatCount") == "indefinite",
            "rembobiner": ctn is not None and ctn.get("fill") == "remove",
            "volume": round(int(cm.get("vol", "100000")) / 100000, 2)}
    for pic in racine.iter(P + "pic"):
        nv = pic.find("p:nvPicPr/p:nvPr", NS)
        if nv is None:
            continue
        vf = nv.find("{%s}videoFile" % NS["a"])
        if vf is None:
            continue
        c = pic.find("p:nvPicPr/p:cNvPr", NS)
        spid = int(c.get("id"))
        media = None
        m14 = nv.find(".//" + P14 + "media")
        for rid in ([m14.get("{%s}embed" % NS["r"])] if m14 is not None else []) + [vf.get("{%s}link" % NS["r"])]:
            if rid and rid in rels:
                media = rels[rid][1]
                break
        rect = pic.find("p:blipFill/a:srcRect", NS)
        rec = {k: int(rect.get(k, "0")) / 100000 for k in ("l", "t", "r", "b")} if rect is not None else {"l": 0, "t": 0, "r": 0, "b": 0}
        blip = pic.find("p:blipFill/a:blip", NS)
        affiche = rels.get(blip.get("{%s}embed" % NS["r"]), (None, None))[1] if blip is not None else None
        off, ext = pic.find("p:spPr/a:xfrm/a:off", NS), pic.find("p:spPr/a:xfrm/a:ext", NS)
        cadre = [int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy"))] if off is not None and ext is not None else None
        out.append({"spid": spid, "nom": c.get("name") or "", "media": media, "affiche_pptx": affiche, "recadrage": rec,
                    "cadre_emu": cadre, "etat": _etat_de([spid], None, etats), **reglages.get(spid, {})})
    return out


def _clics(racine, ignorer: set | None = None) -> list[tuple]:
    """Clics de la séquence principale, dans l'ordre : ``("e", k)`` fait apparaître l'état ``k`` ;
    ``("v", spid)`` ne fait que lancer une vidéo. Une vidéo lancée dans le même clic qu'un état est notée
    ``("e", k, [spid…])``."""
    seq = next((n for n in racine.iter(P + "cTn") if n.get("nodeType") == "mainSeq"), None)
    if seq is None:
        return []
    out, k = [], 0
    enfants = seq.find(P + "childTnLst")
    for i, par in enumerate(enfants if enfants is not None else []):
        ctn = par.find(P + "cTn")
        if ctn is None:
            continue
        auto = any(c.get("evt") == "onBegin" for c in ctn.iter(P + "cond"))
        vis, lance = False, []
        for e in ctn.iter(P + "cTn"):
            if e.get("presetClass") in ("entr", "exit"):
                if any(int(t.get("spid")) not in (ignorer or ()) for t in e.iter(P + "spTgt")):
                    vis = True
            elif e.get("presetClass") == "mediacall":
                cmd = next((x.get("cmd") or "" for x in e.iter(P + "cmd")), "")
                if cmd.startswith("playFrom") or cmd == "play":
                    lance += [int(t.get("spid")) for t in e.iter(P + "spTgt")]
        if auto and i == 0:
            if lance:
                out.append(("e", 0, lance))
            continue
        if vis:
            k += 1
            out.append(("e", k, lance) if lance else ("e", k))
        elif lance:
            out += [("v", sp) for sp in lance]
    return out


def _tri(cachees) -> list:
    """Renvoie les éléments cachés triés, les paragraphes sous forme de listes."""
    return [list(c) if isinstance(c, tuple) else c for c in sorted(cachees, key=lambda c: (c if isinstance(c, tuple) else (c, -1, -1)))]


def lire(fichier: Path) -> dict:
    """Lit un diaporama et renvoie sa structure : taille et, par diapositive, titre, notes, durée, audio, états.

    Chaque diapositive porte aussi les identifiants des formes à cacher à l'export (``medias``) et, s'il y en a,
    ses formes d'annotation (``formes``), ses formes d'édition (``edition``), ses champs (``champs`` :
    ``{spid: [noms]}``), ses pieds de page (``pieds``) et les remarques de lecture (``remarques``). Le diaporama porte
    ``champs_masque`` : les champs écrits dans les masques et les dispositions.
    """
    fichier = Path(fichier)
    with zipfile.ZipFile(fichier) as z:
        pres = ET.fromstring(z.read("ppt/presentation.xml"))
        taille = pres.find("p:sldSz", NS)
        rels = _rels(z, "ppt/presentation.xml")
        diapos = []
        for n, sld in enumerate(pres.find("p:sldIdLst", NS), 1):
            chemin = rels[sld.get("{%s}id" % NS["r"])][1]
            brut = z.read(chemin)
            racine = ET.fromstring(brut)
            r = _rels(z, chemin)
            titre = ""
            for sp in racine.iter(P + "sp"):
                ph = sp.find("p:nvSpPr/p:nvPr/p:ph", NS)
                if ph is not None and ph.get("type") in ("title", "ctrTitle"):
                    titre = _texte(sp).replace("\n", " ")
                    break
            notes = ""
            for typ, cible in r.values():
                if typ == "notesSlide" and cible in z.namelist():
                    for sp in ET.fromstring(z.read(cible)).iter(P + "sp"):
                        ph = sp.find("p:nvSpPr/p:nvPr/p:ph", NS)
                        if ph is not None and ph.get("type") == "body":
                            notes = _texte(sp)
            m = re.search(rb'advTm="(\d+)"', brut)
            audio = next((c for t, c in r.values() if t in ("audio", "media") and c.lower().endswith((".wav", ".m4a", ".mp3", ".wma"))), None)
            # formes de média (icône du haut-parleur) : toujours cachées à l'export
            medias = [int(pic.find("p:nvPicPr/p:cNvPr", NS).get("id")) for pic in racine.iter(P + "pic")
                      if pic.find("p:nvPicPr/p:nvPr", NS) is not None
                      and any(e.tag.endswith(("audioFile", "videoFile", "wavAudioFile")) for e in pic.find("p:nvPicPr/p:nvPr", NS))]
            notes_cf: list = []
            formes = _formes_cf(racine, notes_cf)
            medias += [f["spid"] for f in formes]                    # annotations : cachées à l'export, comme les médias
            etats, par_par = _etats(racine, {f["spid"] for f in formes})
            d = {"n": n, "sid": int(sld.get("id")), "nom": f"d{n:02d}", "titre": titre, "notes": notes,
                 "duree_s": round(int(m.group(1)) / 1000, 1) if m else None, "audio": audio, "etats": etats, "medias": medias}
            videos = _videos(racine, r, etats)
            if videos:
                d["videos"] = videos
                d["clics"] = _clics(racine, {f["spid"] for f in formes})
            if formes:
                d["formes"] = formes
            if notes_cf:
                d["remarques"] = notes_cf
            if audio and audio.lower().endswith(".wav"):
                try:
                    with wave.open(io.BytesIO(z.read(audio))) as w:
                        d["audio_s"] = round(w.getnframes() / w.getframerate(), 1)
                except Exception:
                    pass
            if par_par:
                d["animation_par_paragraphe"] = True
            d["texte_diapo"] = texte_diapo(z, chemin, racine, etats)
            ed, ch, pi = _formes_edition(racine), _champs(racine), _pieds(racine)
            if ed:
                d["edition"] = ed
            if ch:
                d["champs"] = ch
            if pi:
                d["pieds"] = pi
            diapos.append(d)
        champs_masque = sorted({c for n in z.namelist() if re.match(r"ppt/(slideMasters|slideLayouts)/[^/]+\.xml$", n)
                                for v in _champs(ET.fromstring(z.read(n))).values() for c in v})
    return {"fichier": fichier.name, "champs_masque": champs_masque, "largeur_emu": int(taille.get("cx")), "hauteur_emu": int(taille.get("cy")),
            "largeur_pouces": int(taille.get("cx")) / EMU_PAR_POUCE, "hauteur_pouces": int(taille.get("cy")) / EMU_PAR_POUCE,
            "diapos": diapos}


def extraire_audio(fichier: Path, diapos: list[dict], dossier: Path) -> dict:
    """Copie l'audio de narration des diapositives données dans ``<dossier>/audio/dNN.<ext>``.

    Renvoie ``{numéro de diapositive: chemin relatif}``.
    """
    out = {}
    (Path(dossier) / "audio").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(fichier) as z:
        for d in diapos:
            if not d.get("audio"):
                continue
            rel = f"audio/{d.get('nom') or 'd%02d' % d['n']}{Path(d['audio']).suffix.lower()}"
            (Path(dossier) / rel).write_bytes(z.read(d["audio"]))
            out[d["n"]] = rel
    return out


def plage(texte: str | None, maxi: int) -> list[int]:
    """Convertit une plage (« 6-12 », « 6,8,10-12 ») en liste de numéros de diapositives compris entre 1 et ``maxi``.

    Un texte vide donne toutes les diapositives.
    """
    if not texte:
        return list(range(1, maxi + 1))
    out = []
    for bloc in re.split(r"[,; ]+", texte.strip()):
        if not bloc:
            continue
        a, _, b = bloc.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return [n for n in out if 1 <= n <= maxi]


def _recouvre(c1, c2) -> float:
    """Part de la plus petite des deux zones ``[x, y, l, h]`` couverte par l'autre."""
    lx = min(c1[0] + c1[2], c2[0] + c2[2]) - max(c1[0], c2[0])
    ly = min(c1[1] + c1[3], c2[1] + c2[3]) - max(c1[1], c2[1])
    return max(0, lx) * max(0, ly) / max(1, min(c1[2] * c1[3], c2[2] * c2[3]))


SOURCE_PPTX = ("type", "fichier", "diapo", "sid", "etats", "titre", "animation_par_paragraphe", "phrases_notes", "notes_enseignant")
PAS_PPTX = ("id", "fond", "source", "narration", "phrases", "audio", "duree_s", "objets", "texte_diapo")


def garder_traductions(neuf: list[dict], vieux: list[dict] | None, src: str) -> list[dict]:
    """Reporte sur le texte de diapositive relu ``neuf`` les traductions de ``vieux`` dont le texte source n'a pas
    changé (textes ``{fr: …, en: …}`` du chapitre)."""
    connus: dict = {}

    def noter(v):
        if isinstance(v, dict) and v.get(src):
            connus.setdefault(" ".join(str(v[src]).split()), v)
    for b in vieux or []:
        noter(b.get("texte"))
        for l in b.get("cellules") or []:
            for c in l:
                noter(c.get("texte"))

    def reprendre_v(v):
        if not isinstance(v, str):
            return v
        ancien = connus.get(" ".join(v.split()))
        return {**ancien, src: v} if ancien else v
    for b in neuf:
        if "texte" in b:
            b["texte"] = reprendre_v(b["texte"])
        for l in b.get("cellules") or []:
            for c in l:
                c["texte"] = reprendre_v(c["texte"])
    return neuf


def _empreinte_phrases(textes: list[str]) -> str:
    """Empreinte courte des phrases tirées des notes : sert à savoir si elles ont été retouchées depuis."""
    import hashlib
    return hashlib.md5("\n".join(" ".join(t.split()) for t in textes).encode("utf-8")).hexdigest()[:12]


def _garder(q: dict, vieux: dict, enregistre: bool):
    """Reporte dans le pas repris ``q`` ce que l'ancien pas avait en plus de ce que donne le diaporama.

    Gardés : voix de synthèse des autres langues (``voix``), caméra, gestes et autres champs du pas, et les champs de
    ``source`` que la reprise ne réécrit pas. Une voix de synthèse en langue source (``source.voix: synthese``)
    est gardée avec son son seulement si la diapositive n'a pas d'enregistrement ; sinon l'enregistrement la remplace.
    """
    src = {k: v for k, v in (vieux.get("source") or {}).items() if k not in q["source"] and k not in SOURCE_PPTX}
    if enregistre:
        src = {k: v for k, v in src.items() if not k.startswith("voix")}
    elif src.get("voix") == "synthese" and vieux.get("audio"):
        q["audio"] = vieux["audio"]
        if vieux.get("duree_s"):
            q["duree_s"] = vieux["duree_s"]
    q["source"].update(src)
    for k, v in vieux.items():
        if k not in q and k not in PAS_PPTX:
            q[k] = v


def dispositions(fichier: Path) -> dict:
    """Lit sans PowerPoint ce qui compte pour appliquer un modèle : taille des diapositives (EMU), noms des
    dispositions du fichier et de chaque diapositive, champs des masques. Marche pour un .pptx ou un .potx."""
    out = {"taille": None, "dispositions": [], "diapos": {}, "champs_masque": []}
    with zipfile.ZipFile(fichier) as z:
        pres = ET.fromstring(z.read("ppt/presentation.xml"))
        t = pres.find("p:sldSz", NS)
        out["taille"] = [int(t.get("cx")), int(t.get("cy"))] if t is not None else None
        noms = {}
        champs = set()
        for n in z.namelist():
            if re.match(r"ppt/slideLayouts/slideLayout\d+\.xml$", n):
                r = ET.fromstring(z.read(n))
                c = r.find("p:cSld", NS)
                noms[n] = (c.get("name") if c is not None else "") or ""
            if re.match(r"ppt/(slideMasters|slideLayouts)/[^/]+\.xml$", n):
                champs |= {x for v in _champs(ET.fromstring(z.read(n))).values() for x in v}
        out["dispositions"] = sorted(set(noms.values()))
        out["champs_masque"] = sorted(champs)
        lst = pres.find("p:sldIdLst", NS)
        rels = _rels(z, "ppt/presentation.xml")
        for k, sld in enumerate(lst if lst is not None else [], 1):
            chemin = rels[sld.get("{%s}id" % NS["r"])][1]
            lay = next((c for t_, c in _rels(z, chemin).values() if t_ == "slideLayout"), None)
            out["diapos"][k] = noms.get(lay, "")
    return out


def masque_chapitre(chap: dict) -> str:
    """Masque des diapositives PowerPoint du chapitre (clé ``powerpoint: {masque: …}``) : ``nu`` (défaut, formes du
    masque et pieds de page cachés) ou ``garder`` (masque neutre, montré partout)."""
    m = str(((chap.get("powerpoint") or {}).get("masque")) or "nu").lower()
    return "garder" if m in ("garder", "garde", "montrer") else "nu"


# ------------------------------------------------------------------------------------------ diaporamas d'une capsule
# Une section prend ses diapositives dans un ou plusieurs diaporamas : ``source.extraits``, liste ordonnée
# d'extraits ``{fichier, diapos, sids, chemin}`` (numéros actuels, identifiants fixes, chemin relatif au chapitre).
# L'ordre de la capsule est celui des extraits, pas celui des diaporamas, qui servent de réservoir. Le chapitre tient
# aussi la liste de ses diaporamas (``diaporamas``, même ceux dont aucune diapositive n'est encore prise) et, pour
# chacun, les diapositives vues à la dernière lecture (``vues``) : une diapositive ajoutée ensuite est signalée.
# L'ancienne forme (``source: {fichier, diapos, sids, chemin}``, un seul diaporama par section) est lue et convertie.

def duree_diapos(pas: list, chap: dict) -> float:
    """Durée des pas venus d'un diaporama : la leur (minutage ou voix), sinon estimée d'après leurs phrases.
    C'est la durée de section notée à la reprise (``source.duree_s``) ; l'écran « Organiser la capsule » la recalcule
    de la même façon quand il recompose une section."""
    import calage as CAL
    reg = CAL.reglages(chap)
    tot = 0.0
    for q in pas:
        if q.get("duree_s"):
            tot += float(q["duree_s"])
        else:
            t = CAL.temps(q, chap)
            tot += t[-1][1] + float(reg["pause_s"]) if t else 0
    return round(tot, 1)


def extraits(sec: dict) -> list[dict]:
    """Extraits de diaporamas d'une section (ancienne forme convertie, sans modifier la section)."""
    src = sec.get("source") or {}
    if isinstance(src.get("extraits"), list):
        return src["extraits"]
    if src.get("fichier") and str(src["fichier"]).lower().endswith(".pptx"):
        e = {"fichier": src["fichier"], "diapos": list(src.get("diapos") or [])}
        for k in ("sids", "chemin"):
            if src.get(k):
                e[k] = list(src[k]) if k == "sids" else src[k]
        return [e]
    return []


def poser_extraits(sec: dict, ex: list[dict]) -> None:
    """Écrit les extraits d'une section (forme ``extraits``) : extraits vides retirés, voisins du même fichier réunis."""
    src = sec.setdefault("source", {})
    if src.get("fichier") and str(src["fichier"]).lower().endswith(".pptx"):
        for k in ("fichier", "diapos", "sids", "chemin"):
            src.pop(k, None)
    out = []
    for e in ex:
        if not e.get("diapos"):
            continue
        if out and out[-1]["fichier"] == e["fichier"] and out[-1].get("chemin") == e.get("chemin"):
            out[-1]["diapos"] = list(out[-1]["diapos"]) + list(e["diapos"])
            out[-1]["sids"] = list(out[-1].get("sids") or []) + list(e.get("sids") or [])
        else:
            out.append({k: (list(v) if isinstance(v, list) else v) for k, v in e.items()})
    src["extraits"] = out


def diaporamas(chap: dict) -> list[dict]:
    """Diaporamas de la capsule (``diaporamas`` du chapitre, complété de ceux que citent les sections ; ancien
    ``powerpoint.vues`` repris) ; modifie ``chap`` en place et renvoie la liste ``[{fichier, chemin?, vues?}]``."""
    liste = chap.setdefault("diaporamas", [])
    par = {d["fichier"]: d for d in liste if isinstance(d, dict) and d.get("fichier")}
    for p in chap.get("parties") or []:
        for sec in p.get("sections") or []:
            for e in extraits(sec):
                if e["fichier"] not in par:
                    par[e["fichier"]] = {"fichier": e["fichier"]}
                    liste.append(par[e["fichier"]])
                if e.get("chemin") and not par[e["fichier"]].get("chemin"):
                    par[e["fichier"]]["chemin"] = e["chemin"]
    anciennes = (chap.get("powerpoint") or {}).pop("vues", None) or {}
    for f, v in anciennes.items():
        if f in par and not par[f].get("vues"):
            par[f]["vues"] = v
    return liste


def relier(chap: dict, fichier: str, lu: dict) -> dict:
    """Rattache le chapitre au diaporama ``fichier`` tel qu'il est maintenant, par l'identifiant fixe de chaque
    diapositive (``sid`` : PowerPoint le garde quand on insère, supprime ou déplace des diapositives ; seul le numéro
    change). Modifie ``chap`` en place :

    - les extraits de ``fichier`` dans chaque section : numéros actuels (``diapos``) et identifiants (``sids``) ;
    - ``source.diapo`` de chaque pas (numéro actuel, ``None`` si la diapositive a disparu) et ``source.sid`` ;

    et nomme chaque diapositive de ``lu`` (``nom``) : le pas qui la montre garde son identifiant (``d16``), ses images,
    sa voix, ses réglages et ses traductions ; une diapositive qui n'a pas encore de pas reçoit un nom libre (``d16``,
    sinon ``d16a``…). Un chapitre sans identifiants (repris avant) est rattaché par les numéros, qui sont alors notés.
    Renvoie ``{deplacees: [(ancien, nouveau)], disparues: [(section, ancien)], nouvelles: [numéros], libres: [numéros],
    amorce: bool}`` ; ``nouvelles`` : diapositives ajoutées au diaporama depuis la dernière lecture et dans aucune
    section ; ``libres`` : toutes celles qui ne sont dans aucune section."""
    par_sid = {d["sid"]: d for d in lu["diapos"]}
    par_n = {d["n"]: d for d in lu["diapos"]}
    rap = {"deplacees": [], "disparues": [], "nouvelles": [], "libres": [], "amorce": False}
    diaporamas(chap)
    tous = [q for p in chap.get("parties") or [] for sec in p.get("sections") or [] for q in sec.get("pas") or []]
    dans = set()
    for p in chap.get("parties") or []:
        for sec in p.get("sections") or []:
            ex = extraits(sec)
            if not any(e["fichier"] == fichier for e in ex):
                continue
            for e in ex:
                if e["fichier"] != fichier:
                    continue
                diapos, sids = list(e.get("diapos") or []), e.get("sids")
                if not sids or len(sids) != len(diapos):      # amorce : les numéros de la dernière reprise
                    sids = [par_n[x]["sid"] if x in par_n else None for x in diapos]
                    rap["amorce"] = True
                nd, ns = [], []
                for x, sid in zip(diapos, sids):
                    d = par_sid.get(sid)
                    if d is None:
                        rap["disparues"].append((sec.get("id"), x))
                        continue
                    if d["n"] != x:
                        rap["deplacees"].append((x, d["n"]))
                    nd.append(d["n"])
                    ns.append(sid)
                e["diapos"], e["sids"] = nd, ns
                dans |= set(ns)
            poser_extraits(sec, ex)
    for q in tous:
        sq = q.get("source") or {}
        if sq.get("type") != "pptx" or sq.get("fichier") != fichier:
            continue
        if sq.get("sid") is None:                          # amorce
            d0 = par_n.get(sq.get("diapo"))
            sq["sid"] = d0["sid"] if d0 else None
        d = par_sid.get(sq.get("sid"))
        sq["diapo"] = d["n"] if d else None
    nom_par_sid = {q["source"]["sid"]: q.get("id") for q in tous
                   if (q.get("source") or {}).get("type") == "pptx" and q["source"].get("fichier") == fichier
                   and q["source"].get("sid") is not None and q.get("id")}
    pris = {q.get("id") for q in tous if q.get("id")}
    for d in lu["diapos"]:
        if d["sid"] in nom_par_sid:
            d["nom"] = nom_par_sid[d["sid"]]
            continue
        base = f"d{d['n']:02d}"
        nom, k = base, 0
        while nom in pris:
            nom, k = base + "abcdefghijklmnopqrstuvwxyz"[k % 26] * (k // 26 + 1), k + 1
        d["nom"] = nom
        pris.add(nom)
    entree = next((x for x in chap["diaporamas"] if x.get("fichier") == fichier), None)
    vues = (entree or {}).get("vues")
    rap["libres"] = [d["n"] for d in lu["diapos"] if d["sid"] not in dans]
    if vues:
        rap["nouvelles"] = [d["n"] for d in lu["diapos"] if d["sid"] not in vues and d["sid"] not in dans]
    return rap


def noter_vues(chap: dict, fichier: str, lu: dict, chemin: str | None = None) -> None:
    """Note les diapositives vues dans ``fichier`` (et son chemin) dans la liste des diaporamas de la capsule."""
    liste = diaporamas(chap)
    e = next((x for x in liste if x.get("fichier") == fichier), None)
    if e is None:
        e = {"fichier": fichier}
        liste.append(e)
    if chemin and chemin != fichier:
        e["chemin"] = chemin
    e["vues"] = sorted(d["sid"] for d in lu["diapos"])


def chemin_relatif(fichier: Path, y: Path) -> str | None:
    import os
    try:
        return Path(os.path.relpath(Path(fichier).resolve(), Path(y).parent.resolve())).as_posix()
    except ValueError:                                  # autre lecteur (Windows) : pas de chemin relatif
        return None


def changer_diaporama(y: Path, nouveau: Path, ancien: str | None = None, forcer: bool = False) -> dict:
    """Fait pointer la capsule ``y`` vers un autre fichier du même diaporama (``Plan_v5.pptx`` après ``Plan_v4.pptx`` :
    copie enregistrée sous un autre nom, puis modifiée). Les diapositives sont retrouvées par leur identifiant fixe
    (une copie le garde) : extraits et pas passent au nouveau fichier avec leurs numéros actuels ; rien n'est repris
    (images, texte), c'est le rôle de la reprise qui suit, où les diapositives ajoutées sont signalées.

    ``ancien`` : nom du diaporama remplacé (le seul de la capsule si ``None``). Refuse si moins de la moitié des
    diapositives que la capsule prend dans l'ancien sont dans le nouveau fichier (autre diaporama ?), sauf ``forcer``.
    Écrit une copie de l'ancien chapitre dans ``sauvegardes/`` et le nouveau ``chapitre.yaml`` ; renvoie le rapport
    de :func:`relier` complété de ``trouvees``, ``total``, ``ancien``."""
    import shutil
    import time
    import format_chapitre as F
    y, nouveau = Path(y), Path(nouveau)
    chap = F.lire(y)
    noms = [d["fichier"] for d in diaporamas(chap)]
    if ancien is None:
        if len(noms) != 1:
            raise SystemExit(f"Plusieurs diaporamas dans la capsule ({', '.join(noms)}) : dire lequel est remplacé.")
        ancien = noms[0]
    if ancien not in noms:
        raise SystemExit(f"La capsule ne cite pas « {ancien} ».")
    if nouveau.name == ancien:
        raise SystemExit("C'est déjà le diaporama de la capsule : le reprendre suffit.")
    if nouveau.name in noms:
        raise SystemExit(f"La capsule a déjà le diaporama « {nouveau.name} ».")
    secs = [s for p in chap.get("parties") or [] for s in p.get("sections") or []]
    ex_anciens = [e for s in secs for e in extraits(s) if e["fichier"] == ancien]
    if any(len(e.get("sids") or []) != len(e.get("diapos") or []) for e in ex_anciens):
        raise SystemExit(f"Les diapositives de « {ancien} » ne sont pas encore identifiées dans la capsule : "
                         "reprendre d'abord ce diaporama (même sans images), puis changer de fichier.")
    lu = lire(nouveau)
    sids = {d["sid"] for d in lu["diapos"]}
    voulus = [sid for e in ex_anciens for sid in e["sids"]]
    trouvees = sum(1 for sid in voulus if sid in sids)
    if not forcer and voulus and trouvees * 2 < len(voulus):
        raise SystemExit(f"Seulement {trouvees} diapositive(s) de la capsule sur {len(voulus)} dans « {nouveau.name} » : "
                         "ce n'est sans doute pas une version du même diaporama (rien n'est changé).")
    chemin = chemin_relatif(nouveau, y)
    for s in secs:
        ex = extraits(s)
        if not any(e["fichier"] == ancien for e in ex):
            continue
        for e in ex:
            if e["fichier"] == ancien:
                e["fichier"] = nouveau.name
                if chemin and chemin != nouveau.name:
                    e["chemin"] = chemin
                else:
                    e.pop("chemin", None)
        poser_extraits(s, ex)
        for q in s.get("pas") or []:
            sq = q.get("source") or {}
            if sq.get("type") == "pptx" and sq.get("fichier") == ancien:
                sq["fichier"] = nouveau.name
    for d in chap["diaporamas"]:                        # diapositives connues : celles de l'ancien fichier
        if d.get("fichier") == ancien:
            d["fichier"] = nouveau.name
            if chemin and chemin != nouveau.name:
                d["chemin"] = chemin
            else:
                d.pop("chemin", None)
    rap = relier(chap, nouveau.name, lu)
    rap.update(trouvees=trouvees, total=len(voulus), ancien=ancien)
    (y.parent / "sauvegardes").mkdir(exist_ok=True)
    shutil.copy2(y, y.parent / "sauvegardes" / f"chapitre_{time.strftime('%Y%m%d_%H%M%S')}.yaml")
    F.ecrire(chap, y)
    return rap


def ajouter_diaporama(y: Path, fichier: Path) -> dict:
    """Ajoute un diaporama à la liste des sources de la capsule, sans en prendre de diapositive (on les place
    ensuite dans les sections). Renvoie ``{fichier, diapos}``."""
    import shutil
    import time
    import format_chapitre as F
    y, fichier = Path(y), Path(fichier)
    chap = F.lire(y)
    noms = [d["fichier"] for d in diaporamas(chap)]
    if fichier.name in noms:
        raise SystemExit(f"La capsule a déjà le diaporama « {fichier.name} ».")
    lu = lire(fichier)
    e = {"fichier": fichier.name}
    chemin = chemin_relatif(fichier, y)
    if chemin and chemin != fichier.name:
        e["chemin"] = chemin
    chap["diaporamas"].append(e)
    (y.parent / "sauvegardes").mkdir(exist_ok=True)
    if y.is_file():
        shutil.copy2(y, y.parent / "sauvegardes" / f"chapitre_{time.strftime('%Y%m%d_%H%M%S')}.yaml")
    F.ecrire(chap, y)
    return {"fichier": fichier.name, "diapos": len(lu["diapos"])}


def reprendre(src: Path, y: Path, diapos: str | None = None, largeur: int | None = None, images: bool = True,
              profil: dict | None = None, video: str | None = None) -> dict:
    """Reprend le diaporama ``src`` dans les sections du chapitre ``y`` qui y renvoient ; renvoie le chapitre écrit.

    Les sections visées sont celles dont ``source.fichier`` est le nom du diaporama et dont ``source.diapos``
    contient une des diapositives demandées (``diapos`` : « 6-12 », « 3,5 »… ; toutes si ``None``). Chaque
    diapositive devient un pas (image, audio, durée), chaque clic d'animation une apparition, et les formes
    d'annotation des objets ; le texte déjà relu et les réglages de temps existants sont conservés. Les images sont
    celles de la capsule nue : formes « cf édition » cachées, champs vides, masque caché sauf ``powerpoint: {masque:
    garder}`` dans le chapitre (``pptx_edition`` refait celles d'une édition).

    Notes et balises (guide « Préparer son diaporama ») : sans enregistrement, les notes deviennent les phrases du
    texte dit, sans leurs balises ; chaque clic est accroché à sa balise ``[clic]`` ou, sans balise, à la phrase de
    même rang ; ``[pause]`` donne la pause après une phrase. Avec un enregistrement, les balises sont seulement
    retirées (les clics restent répartis sur la durée, à caler après la transcription). Le diagnostic du diaporama
    est écrit au journal.

    Vidéo insérée : extraite, recadrée et mise à la taille ``video`` (``standard``, ``fine``, ``source`` ; réglage
    ``powerpoint: {video: …}`` du chapitre, ``fine`` par défaut) par ``pptx_video`` ; elle devient un objet ``video``
    du pas (place, état où elle apparaît, départ, durée, première et dernière images, options de lecture). Le clic
    qui la lance est une action comme les autres (balise ``[clic]``, accroche).

    Écrit les images avec PowerPoint (``pptx_images``, sauf si ``images`` est faux), ``pptx_journal.txt``, une copie
    de l'ancien chapitre dans ``sauvegardes/`` et le nouveau ``chapitre.yaml``. ``largeur`` : largeur des images
    (par défaut celle de l'écran du chapitre, sinon 1440).
    """
    import shutil
    import time
    import calage as CAL
    import format_chapitre as F
    import scenario as SC
    src, y = Path(src), Path(y)
    dossier = y.parent
    chap = F.lire(y)
    lu = lire(src)
    lien = relier(chap, src.name, lu)                    # numéros actuels, par l'identifiant fixe des diapositives
    delims = SC.delimiteurs(profil, chap)
    import pptx_video as PV
    if video:
        chap.setdefault("powerpoint", {})["video"] = PV.qualite_chapitre(chap, video)
    qualite_video = PV.qualite_chapitre(chap)
    reg = CAL.reglages(chap)
    debit_src = CAL.debit(chap)
    voulues = set(plage(diapos, len(lu["diapos"])))
    par_n = {d["n"]: d for d in lu["diapos"]}
    def siennes(s):                                     # numéros des diapositives de ce diaporama dans la section
        return [n for e in extraits(s) if e["fichier"] == src.name for n in e.get("diapos") or []]
    cibles = [(p, s) for p in chap.get("parties") or [] for s in p.get("sections") or []
              if any(n in voulues for n in siennes(s))]
    if not cibles:
        raise SystemExit(f"Aucune section de {y.name} ne prend de diapositive de {src.name} parmi celles-ci "
                         "(placer d'abord les diapositives dans les sections : écran « Organiser la capsule »).")
    a_faire = sorted({n for _, s in cibles for n in siennes(s) if n in voulues and n in par_n})
    a_lire = [par_n[n] for n in a_faire]
    print(f"{src.name} : {len(lu['diapos'])} diapositives ; {len(a_faire)} à reprendre, "
          f"{sum(len(d['etats']) for d in a_lire)} états d'animation")
    audios = extraire_audio(src, a_lire, dossier)
    largeur = largeur or (chap.get("ecran") or {}).get("largeur") or 1440
    journal = dossier / "pptx_journal.txt"          # relu ensuite sans avoir à copier la console

    def noter(ligne):
        print(ligne)
        with open(journal, "a", encoding="utf-8") as f:
            f.write(ligne + "\n")

    journal.write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {src.name} diapos {a_faire}\n", encoding="utf-8")
    if lien["amorce"]:
        noter("  identifiants des diapositives notés dans le chapitre (les numéros pourront ensuite changer)")
    if lien["deplacees"]:
        dep = lien["deplacees"]
        noter(f"  {len(dep)} diapositive(s) renumérotée(s) dans le diaporama"
              + (f" ({', '.join(f'{a} → {b}' for a, b in dep)})" if len(dep) <= 6 else f" (de {dep[0][0]} → {dep[0][1]} à {dep[-1][0]} → {dep[-1][1]})")
              + " : pas, voix, réglages et traductions suivent ; l'ordre de la capsule ne change pas")
    for sec_id, x in lien["disparues"]:
        noter(f"  diapositive {x} (section {sec_id}) supprimée du diaporama : retirée de la section "
              "(son ancien pas est dans la copie du chapitre, sauvegardes/)")
    if lien["nouvelles"]:
        noter(f"  diapositives nouvelles dans aucune section : {', '.join(map(str, lien['nouvelles']))} "
              "(à placer dans une section)")
    for ligne in SC.resume_diagnostic(SC.diagnostiquer(src, profil=profil, chap=chap, lu=lu)):
        noter(ligne)
    if not images:
        noter("  images non produites (--sans-images)")
    else:
        import traceback
        import pptx_images
        masque = masque_chapitre(chap)
        for d in a_lire:                                # habillage repéré : à remplir pour chaque édition
            ed = ", ".join(f["nom"] for f in d.get("edition") or [])
            ch = ", ".join("{" + c + "}" for c in sorted({c for v in (d.get("champs") or {}).values() for c in v}))
            if ed or ch:
                noter(f"  diapositive {d['n']} : " + " ; ".join(x for x in (ed and f"formes d'édition {ed}",
                                                                             ch and f"champs {ch}") if x))
        if lu.get("champs_masque") and masque == "garder":
            noter(f"  masque : champs {', '.join('{' + c + '}' for c in lu['champs_masque'])}")
        noter(f"  capsule nue : formes « cf édition » cachées, champs vides, masque {'gardé' if masque == 'garder' else 'caché'}")
        try:
            ecrits = pptx_images.exporter(src, a_lire, dossier, largeur, journal=noter,
                                          edition={"publics": None, "champs": {}, "masque": masque})
            noter(f"  {len(ecrits)} images écrites dans {dossier / 'images'}")
        except BaseException:
            noter(traceback.format_exc())
            raise SystemExit(f"L'export des images a échoué : voir {journal}")
    import os
    try:                                                # noté pour retrouver le diaporama à la construction d'une édition
        chemin = Path(os.path.relpath(src.resolve(), dossier.resolve())).as_posix()
    except ValueError:                                  # autre lecteur (Windows) : pas de chemin relatif
        chemin = None
    N = F.noms(chap)
    for partie, sec in cibles:
        ex = extraits(sec)
        for e in ex:
            if e["fichier"] == src.name:
                if chemin and chemin != src.name:
                    e["chemin"] = chemin
                else:
                    e.pop("chemin", None)
        poser_extraits(sec, ex)
        anciens = {(q["source"].get("fichier"), q["source"].get("sid")): q for q in sec.get("pas") or []
                   if (q.get("source") or {}).get("type") == "pptx"}
        autres = [q for q in sec.get("pas") or [] if (q.get("source") or {}).get("type") != "pptx"]
        # suite des diapositives de la section, dans l'ordre de ses extraits (tous diaporamas confondus)
        suite = [(e["fichier"], n, sid) for e in sec["source"]["extraits"] for n, sid in zip(e.get("diapos") or [], e.get("sids") or [])]
        nouveaux = []
        for fichier_e, n, sid in suite:
            vieux = anciens.get((fichier_e, sid))
            if fichier_e != src.name:                   # diapositive d'un autre diaporama : son pas, tel quel
                if vieux:
                    nouveaux.append(vieux)
                continue
            d = par_n.get(n)
            if d is None or n not in voulues:
                if vieux:
                    nouveaux.append(vieux)
                continue
            K = len(d["etats"])
            duree = d.get("audio_s") or d.get("duree_s")
            nom = d["nom"]                              # identifiant du pas : fixe, même si la diapositive change de numéro
            q = {"id": nom, "fond": f"images/{nom}_e0.png",
                 "source": {"type": "pptx", "fichier": src.name, "diapo": n, "sid": d["sid"], "etats": K, "titre": d["titre"]},
                 "narration": (vieux or {}).get("narration") or d["notes"] or ""}
            notes = SC.lire_notes(d["notes"] or q["narration"], delims, debit_src)
            accr = []
            # actions de la diapositive, dans l'ordre des clics : états (e1…) et départs de vidéo (v20…)
            if d.get("videos"):
                actions = [f"e{c[1]}" if c[0] == "e" else f"v{c[1]}" for c in d.get("clics") or [] if c[:2] != ("e", 0)]
            else:
                actions = [f"e{k}" for k in range(1, K)]
            empreinte = _empreinte_phrases(notes["phrases"])
            vieilles = (vieux or {}).get("phrases")
            de_notes = vieilles and ((vieux or {}).get("source") or {}).get("phrases_notes") == _empreinte_phrases(
                [F.texte(ph.get("texte")) for ph in vieilles])          # phrases tirées des notes, jamais retouchées
            if vieilles and de_notes and empreinte != ((vieux or {}).get("source") or {}).get("phrases_notes") \
                    and n not in audios and notes["phrases"]:
                noter(f"  diapositive {n} : notes modifiées dans PowerPoint, texte dit repris (voix à refaire)")
                vieilles = None
            if vieilles:                                # texte déjà là (relu, ou notes inchangées) : gardé tel quel
                q["phrases"] = vieilles; q.pop("narration")
                if de_notes:
                    q["source"]["phrases_notes"] = vieux["source"]["phrases_notes"]
            elif n in audios:                           # enregistrement : balises retirées, texte à transcrire
                q["narration"] = notes["texte"]
                if notes["clics"] or notes["pauses"]:
                    noter(f"  diapositive {n} : enregistrée, balises retirées (accrocher après la transcription)")
            elif notes["phrases"]:                      # notes = texte dit, découpé en phrases ; clics accrochés
                q.pop("narration")
                q["phrases"] = [{"texte": t, **({"pause_s": notes["pauses"][i + 1]} if i + 1 in notes["pauses"] else {})}
                                for i, t in enumerate(notes["phrases"])]
                q["source"]["phrases_notes"] = empreinte
                if notes.get("fin"):
                    q["fin"] = notes["fin"]                  # [fin] : le pas finit après cette ligne
                accr, rem = SC.accroches(len(actions), notes, float(reg["decalage_s"]))
                for x in rem:
                    noter(f"  diapositive {n} : {x}")
            else:
                q["narration"] = notes["texte"]
            for x in notes["inconnues"]:
                noter(f"  diapositive {n} : balise inconnue {x}, retirée")
            if notes["notes"]:
                q["source"]["notes_enseignant"] = notes["notes"]
            for cle in ("narration", "minutage", "relu"):
                if cle in ((vieux or {}).get("source") or {}):
                    q["source"][cle] = vieux["source"][cle]
            if n in audios:
                q["audio"] = audios[n]
            if duree:
                q["duree_s"] = duree
            if vieux:                                   # ce que la reprise ne produit pas est gardé
                _garder(q, vieux, enregistre=n in audios)
            deja = {o.get("id"): o for o in (vieux or {}).get("objets") or []}
            objets = []
            for k in range(1, K):                       # instants répartis, sauf réglage déjà fait
                o = {"id": f"e{k}", "type": "apparition", "fichier": f"images/{nom}_e{k}.png",
                     "debut_s": (deja.get(f"e{k}") or {}).get("debut_s") or round((duree or 4.0 * K) * k / K, 1)}
                ancien = deja.get(f"e{k}") or {}
                if ancien.get("phrase") is not None and vieilles:
                    o.update({c: ancien[c] for c in CAL.CLES if c in ancien})   # accroche déjà réglée : gardée
                elif f"e{k}" in actions and actions.index(f"e{k}") < len(accr):
                    o.update(accr[actions.index(f"e{k}")])   # accroche lue dans les notes
                objets.append(F.ordonner(o, F.ORDRE_OBJET))
            k_emu = largeur / lu["largeur_emu"]
            for v in d.get("videos") or []:             # vidéo insérée : un objet du pas, lancé par son clic
                vid = f"v{v['spid']}"
                if not v.get("media"):
                    noter(f"  diapositive {n} : vidéo « {v['nom']} » sans fichier lisible (liée hors du diaporama ?), non reprise")
                    continue
                if not v.get("cadre_emu"):
                    noter(f"  diapositive {n} : vidéo « {v['nom']} » sans position lisible (dans un groupe ?), non reprise")
                    continue
                cadre = [round(x * k_emu) for x in v["cadre_emu"]]
                rel_v, rel_d, rel_f = f"videos/{nom}_{vid}.mp4", f"images/{nom}_{vid}_debut.png", f"images/{nom}_{vid}_fin.png"
                try:
                    inf = PV.extraire(src, v["media"], v["recadrage"], cadre[2], qualite_video, dossier / rel_v,
                                      dossier / rel_d, dossier / rel_f)
                except Exception as e:                  # module vidéo absent, fichier illisible
                    noter(f"  diapositive {n} : vidéo « {v['nom']} » non extraite ({type(e).__name__} : {e})")
                    continue
                noter(f"  diapositive {n} : vidéo « {v['nom']} » {inf['largeur']}×{inf['hauteur']}, {inf['duree_s']} s, "
                      f"qualité {qualite_video}" + ("" if inf["refaite"] else " (déjà faite)"))
                o = {"id": vid, "type": "video", "origine": "pptx", "fichier": rel_v, "cadre": cadre}
                if v.get("etat"):
                    o["apparait"] = f"e{v['etat']}"
                ancien = deja.get(vid) or {}
                lance = next((c for c in d.get("clics") or [] if c[0] == "e" and len(c) > 2 and v["spid"] in c[2]), None)
                if vid in actions:                      # lancée par son propre clic
                    i = actions.index(vid)
                    avant_ = next((x for x in objets if x.get("id") == (actions[i - 1] if i else None)), None)
                    apres_ = next((x for x in objets if x.get("id") == (actions[i + 1] if i + 1 < len(actions) else None)), None)
                    t0 = avant_["debut_s"] if avant_ else 0.0
                    t1 = apres_["debut_s"] if apres_ else (duree or t0 + 4.0)
                    o["debut_s"] = round((t0 + t1) / 2, 1)
                    if ancien.get("phrase") is not None and vieilles:
                        o.update({c: ancien[c] for c in CAL.CLES if c in ancien})
                    elif i < len(accr):
                        o.update(accr[i])
                else:                                   # lancée avec un état, ou au clic sur elle : avec son apparition
                    e = (f"e{lance[1]}" if lance[1] else None) if lance else o.get("apparait")
                    x = next((x for x in objets if x.get("id") == e), None)
                    o["debut_s"] = x["debut_s"] if x else 0.0
                    o["avec"] = e or "debut"
                if ancien.get("debut_s") is not None and ancien.get("phrase") is None and not o.get("phrase"):
                    o["debut_s"] = ancien["debut_s"]    # réglé à la main : gardé
                o["duree_s"] = inf["duree_s"]
                o.update({"affiche": rel_d, "finale": rel_f})
                for opt in ("boucle", "plein_ecran", "masquer", "rembobiner"):
                    if v.get(opt):
                        o[opt] = True
                objets.append(F.ordonner(o, F.ORDRE_OBJET))
            # annotations dessinées dans PowerPoint (formes « cf … ») : géométrie relue, réglages de temps gardés
            formes = d.get("formes") or []
            manuels = [o for o in (vieux or {}).get("objets") or [] if o.get("type") == "cache" and o.get("origine") != "pptx"]

            for i, f in enumerate(formes):
                o = {"id": f"f{f['spid']}", "type": f["type"], "origine": "pptx"}
                if f["type"] == "cache":
                    zone = [round(v * k_emu) for v in f["cadre"]]
                    if any(_recouvre(zone, m["cadre"]) > 0.5 for m in manuels if m.get("cadre")):
                        noter(f"  diapositive {n} : « {f['nom']} » non repris, un cache posé dans la relecture couvre déjà cette zone")
                        continue
                if f.get("forme"):
                    o["forme"] = f["forme"]
                if f["type"] == "pointeur":
                    pts = f.get("trajet") or [[f["cadre"][0] + f["cadre"][2] / 2, f["cadre"][1] + f["cadre"][3] / 2]]
                    pts = [[round(px * k_emu), round(py * k_emu)] for px, py in pts]
                    o["position"] = list(pts[0])
                    if len(pts) > 1:
                        o["trajet"] = pts
                else:
                    o["cadre"] = [round(v * k_emu) for v in f["cadre"]]
                v = deja.get(o["id"]) or {}
                o["debut_s"] = v["debut_s"] if v.get("debut_s") is not None else round((duree or 20.0) * (i + 1) / (len(formes) + 1), 1)
                if v.get("phrase") is not None and vieilles and f["type"] != "cache":
                    o.update({c: v[c] for c in CAL.CLES if c in v})
                o["duree_s"] = v.get("duree_s") or 4.0
                if f["type"] == "cache":                # un cache part du début du pas ; sa durée est l'instant où il est levé
                    o["duree_s"] = v.get("duree_s") or o["debut_s"]
                    o["debut_s"] = 0.0
                    o["couleur"] = v.get("couleur") or "#ffffff"
                objets.append(F.ordonner(o, F.ORDRE_OBJET))
            for r in d.get("remarques") or []:
                noter(f"  diapositive {n} : {r}")
            objets += [o for o in (vieux or {}).get("objets") or []
                       if o.get("type") != "apparition" and o.get("origine") != "pptx"]
            if objets:
                q["objets"] = objets
            if q.get("phrases") and not q.get("audio"):  # instants estimés au débit, en attendant la voix
                CAL.appliquer_pas(q, chap)
            if d.get("animation_par_paragraphe"):
                q["source"]["animation_par_paragraphe"] = True
            if d.get("texte_diapo"):                    # texte de la diapositive, lisible et traduisible (volet Texte)
                q["texte_diapo"] = garder_traductions(d["texte_diapo"], (vieux or {}).get("texte_diapo"),
                                                      (chap.get("langues") or {}).get("source") or "fr")
            nouveaux.append(F.ordonner(q, F.ORDRE_PAS))
        sec["pas"] = nouveaux + autres
        d_tot = duree_diapos(nouveaux, chap)
        sec["source"]["duree_s"] = d_tot or sec["source"].get("duree_s")
        print(f"  {N[('section', partie.get('id'), sec.get('id'))]} {F.texte(sec.get('titre'))} : {len(nouveaux)} pas, "
              f"{sum(1 for q in nouveaux for o in q.get('objets') or [] if o.get('type') == 'apparition')} apparitions, "
              f"{sum(1 for q in nouveaux for o in q.get('objets') or [] if o.get('origine') == 'pptx')} annotations, {F.minsec(d_tot)}")
    noter_vues(chap, src.name, lu, chemin)
    ecran = chap.setdefault("ecran", {})
    ecran["largeur"] = largeur
    ecran["hauteur"] = round(largeur * lu["hauteur_pouces"] / lu["largeur_pouces"])
    if y.is_file():
        (dossier / "sauvegardes").mkdir(exist_ok=True)
        shutil.copy2(y, dossier / "sauvegardes" / f"chapitre_{time.strftime('%Y%m%d_%H%M%S')}.yaml")
    F.ecrire(chap, y)
    print(f"-> {y}")
    return chap
