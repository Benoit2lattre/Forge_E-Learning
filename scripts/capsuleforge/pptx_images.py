"""CapsuleForge — images d'un diaporama, une par état d'animation, produites par PowerPoint (Windows).

PowerPoint est piloté par COM : le fichier est ouvert en lecture seule, sans fenêtre ; pour chaque état, les
formes et paragraphes qui ne sont pas encore apparus sont cachés en mémoire, puis la diapositive est exportée
en PNG. Rien n'est enregistré dans le diaporama. Si PowerPoint était déjà ouvert, il le reste.

Habillage (paramètre ``edition`` de :func:`exporter`) : les formes « cf édition … » et « cf nu » sont montrées ou
cachées selon le public, les champs ``{cours}``, ``{promo}``… sont remplis (vides pour la capsule nue ; une forme
qui n'a plus que des séparateurs est cachée), et, masque nu, les formes du masque (« Masquer les graphiques
d'arrière-plan ») et les pieds de page sans champ sont cachés ; le fond et les couleurs du thème restent. Avec
le modèle d'une école (``edition["modele"]``), ce modèle est appliqué au diaporama ouvert (jamais enregistré) et
son masque est montré ; les pieds de page de l'auteur restent cachés.

Dépendance : ``comtypes`` (déjà installé avec ``uiautomation``).
Licence : GPL v3.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MSO_GROUPE, MSO_MEDIA, MSO_ESPACE_RESERVE = 6, 16, 14
CHAMPS = ("cours", "code", "bloc", "promo", "annee", "ecole", "declinaison", "edition", "enseignant", "capsule")


def _formes(diapo) -> dict:
    """Renvoie les formes d'une diapositive par identifiant, groupes dépliés."""
    out = {}
    coll = diapo.Shapes
    for i in range(1, coll.Count + 1):
        f = coll.Item(i)
        out[int(f.Id)] = f
        if int(f.Type) == MSO_GROUPE:
            g = f.GroupItems
            for j in range(1, g.Count + 1):
                out[int(g.Item(j).Id)] = g.Item(j)
    return out


TOLERANCE_PT = 3.0                                     # recouvrement ou débord en dessous : ignoré


def _cadre_texte(f):
    """Rectangle (gauche, haut, droite, bas) du texte d'une forme visible, en points, ou ``None`` sans texte."""
    try:
        if not int(f.Visible) or not int(f.HasTextFrame) or not int(f.TextFrame2.HasText):
            return None
        t = f.TextFrame2.TextRange
        g, h = float(t.BoundLeft), float(t.BoundTop)
        return (g, h, g + float(t.BoundWidth), h + float(t.BoundHeight))
    except Exception:
        return None


def _cadre(f):
    try:
        g, h = float(f.Left), float(f.Top)
        return (g, h, g + float(f.Width), h + float(f.Height))
    except Exception:
        return None


def _recouvre(a, b, tol: float = TOLERANCE_PT) -> bool:
    return min(a[2], b[2]) - max(a[0], b[0]) > tol and min(a[3], b[3]) - max(a[1], b[1]) > tol


def _dans(a, b, tol: float = TOLERANCE_PT) -> bool:
    """Rectangle ``a`` entièrement dans ``b`` (à la tolérance près)."""
    return a[0] >= b[0] - tol and a[1] >= b[1] - tol and a[2] <= b[2] + tol and a[3] <= b[3] + tol


def _dessinee(f) -> bool:
    """La forme se voit par elle-même (fond, contour, image, tableau, graphique), pas seulement par son texte. Les
    traits et connecteurs sont laissés de côté : leur cadre déborde de ce qu'ils dessinent."""
    try:
        if not int(f.Visible):
            return False
        t = int(f.Type)
        if t == 9 or int(getattr(f, "Connector", 0) or 0):
            return False
        if t in (3, 11, 13, 19, 28):                    # graphique, image liée, image, tableau, graphique SVG
            return True
        try:
            if int(f.Fill.Visible) and float(f.Fill.Transparency) < 0.95:
                return True
        except Exception:
            pass
        try:
            return bool(int(f.Line.Visible))
        except Exception:
            return False
    except Exception:
        return False


def _nom(f) -> str:
    try:
        return str(f.Name)
    except Exception:
        return "?"


def chevauchements(diapo, n: int, largeur_pt: float, hauteur_pt: float, masque: bool = True) -> list[str]:
    """Textes qui se chevauchent ou débordent sur une diapositive, après l'application du modèle de l'école (ou la
    traduction) : texte plus grand que sa zone, texte hors de la diapositive, deux textes l'un sur l'autre, texte
    qui passe en partie sur une autre forme (fond, contour, image, tableau), texte sur une forme du masque ou de la
    disposition (logo, pied de page). Un texte posé tout entier sur une forme n'est pas signalé. Renvoie une phrase par
    problème."""
    out = []
    textes = []
    dessins = []                                        # formes qui se voient par elles-mêmes, avec leur cadre
    coll = diapo.Shapes
    for i in range(1, coll.Count + 1):
        f = coll.Item(i)
        membres = [f]
        try:
            if int(f.Type) == MSO_GROUPE:
                membres = [f.GroupItems.Item(j) for j in range(1, f.GroupItems.Count + 1)]
        except Exception:
            pass
        for m in membres:
            t = _cadre_texte(m)
            if t:
                textes.append((m, t))
            if _dessinee(m):
                c = _cadre(m)
                if c:
                    dessins.append((m, c))
    for f, t in textes:
        c = _cadre(f)
        if c and (t[3] - c[3] > TOLERANCE_PT or t[2] - c[2] > TOLERANCE_PT):
            out.append(f"le texte de « {_nom(f)} » déborde de sa zone")
        if t[0] < -TOLERANCE_PT or t[1] < -TOLERANCE_PT or t[2] > largeur_pt + TOLERANCE_PT or t[3] > hauteur_pt + TOLERANCE_PT:
            out.append(f"le texte de « {_nom(f)} » sort de la diapositive")
    for i, (f, t) in enumerate(textes):
        for g, u in textes[i + 1:]:
            if _recouvre(t, u):
                out.append(f"les textes de « {_nom(f)} » et « {_nom(g)} » se chevauchent")
    for f, t in textes:                                 # texte qui passe en partie sur une autre forme de la diapositive
        for g, c in dessins:                            # (un texte posé tout entier sur une forme est voulu)
            if g is f:
                continue
            if _recouvre(t, c) and not _dans(t, c):
                out.append(f"le texte de « {_nom(f)} » passe sur « {_nom(g)} »")
    if masque:                                          # formes du masque et de la disposition, hors espaces réservés
        try:
            montrees = int(diapo.DisplayMasterShapes)
        except Exception:
            montrees = 1
        fonds = []
        if montrees:
            for source in ("CustomLayout", "Master"):
                try:
                    sh = getattr(diapo, source).Shapes
                    for i in range(1, sh.Count + 1):
                        x = sh.Item(i)
                        try:
                            if int(x.Type) == MSO_ESPACE_RESERVE or not int(x.Visible):
                                continue
                        except Exception:
                            continue
                        c = _cadre_texte(x) or _cadre(x)
                        if c and (c[2] - c[0]) * (c[3] - c[1]) < 0.5 * largeur_pt * hauteur_pt:   # pas un fond plein
                            fonds.append((x, c))
                except Exception:
                    pass
        for f, t in textes:
            for x, c in fonds:
                if _recouvre(t, c):
                    out.append(f"le texte de « {_nom(f)} » passe sur « {_nom(x)} » du modèle")
    return out


def _paragraphe(forme, i: int):
    """Renvoie le paragraphe n° ``i`` (compté à partir de 1) du texte d'une forme.

    ``Paragraphs`` est une propriété à paramètres : selon la façon dont le pilotage dynamique la présente,
    elle s'indexe, s'appelle ou se parcourt ; les différentes formes d'accès sont essayées tour à tour.
    """
    plage = forme.TextFrame2.TextRange
    acces = plage.Paragraphs
    erreurs = []
    for essai in (lambda: acces[i, 1], lambda: acces(i, 1), lambda: acces.Item(i), lambda: plage.Paragraphs(i, 1)):
        try:
            par = essai()
            par.Font                                   # vérifie que c'est bien une plage de texte
            return par
        except Exception as exc:
            erreurs.append(f"{type(exc).__name__}: {exc}")
    raise RuntimeError("paragraphe inaccessible — " + " | ".join(erreurs))


def _plages(forme) -> list:
    """Renvoie les plages de texte d'une forme : son cadre de texte, ou les cellules d'un tableau."""
    out = []
    try:
        if int(forme.HasTextFrame) and int(forme.TextFrame.HasText):
            out.append(forme.TextFrame.TextRange)
    except Exception:
        pass
    try:
        if int(forme.HasTable):
            t = forme.Table
            for i in range(1, t.Rows.Count + 1):
                for j in range(1, t.Columns.Count + 1):
                    out.append(t.Cell(i, j).Shape.TextFrame.TextRange)
    except Exception:
        pass
    return out


SEPARATEURS = " \t·•|,;:/—–-"
FINS = "\r\n\v\x0b"


def _effacer(plage, cle: str) -> bool:
    """Efface un champ vide et un séparateur voisin (« Benoit Delattre - {code} » → « Benoit Delattre »).

    Champ en fin de ligne : le séparateur qui le précède part avec lui ; en début ou au milieu de ligne : celui
    qui le suit. Renvoie faux si le champ n'est plus dans le texte.
    """
    t = str(plage.Text)
    i = t.find(cle)
    if i < 0:
        return False
    j = i + len(cle)
    k = i
    while k > 0 and t[k - 1] in SEPARATEURS:
        k -= 1
    m = j
    while m < len(t) and t[m] in SEPARATEURS:
        m += 1
    debut, fin = (k, m) if (m == len(t) or t[m] in FINS) else (i, m)
    try:
        plage.Characters(debut + 1, fin - debut).Text = ""
    except Exception:                                   # à défaut, le champ seul
        r = plage.Find(cle)
        if r is None:
            return False
        r.Text = ""
    return True


def remplir(forme, valeurs: dict) -> str:
    """Remplace les champs ``{…}`` du texte d'une forme par ``valeurs``, mise en forme gardée ; un champ vide est
    effacé avec un séparateur voisin. Renvoie le texte obtenu."""
    import re
    texte = []
    for plage in _plages(forme):
        for nom in CHAMPS:
            cle = "{" + nom + "}"
            val = str(valeurs.get(nom) or "")
            for _ in range(50):                                 # chaque occurrence, sans boucle sans fin
                if cle not in str(plage.Text):
                    break
                if not val:
                    if not _effacer(plage, cle):
                        break
                    continue
                r = plage.Find(cle)
                if r is None:
                    break
                r.Text = val
        texte.append(str(plage.Text))
    return re.sub(r"\s+", " ", " ".join(texte)).strip()


def _vide(texte: str) -> bool:
    """Vrai si un texte n'a plus que des espaces et des séparateurs (« · », « - », « , »…)."""
    import re
    return not re.sub(r"[\s·•|,;:/—–\-()]+", "", texte or "")


def _masques(pres, valeurs: dict, journal) -> None:
    """Remplit les champs écrits dans les masques et les dispositions du diaporama (masque gardé)."""
    for i in range(1, pres.Designs.Count + 1):
        try:
            m = pres.Designs.Item(i).SlideMaster
            collections = [m.Shapes] + [m.CustomLayouts.Item(j).Shapes for j in range(1, m.CustomLayouts.Count + 1)]
        except Exception as exc:
            journal(f"  masque {i} : non lu ({type(exc).__name__})")
            continue
        for coll in collections:
            for k in range(1, coll.Count + 1):
                try:
                    remplir(coll.Item(k), valeurs)
                except Exception as exc:
                    journal(f"  masque : champ non rempli ({type(exc).__name__})")


def appliquer_modele(pres, modele: Path, numeros: list[int], journal) -> None:
    """Applique le modèle de l'école au diaporama ouvert (en mémoire, jamais enregistré) et vérifie que chaque
    diapositive garde sa disposition (appariée par son nom) ; sinon, la remet d'après son nom si le modèle l'a."""
    avant = {}
    for n in numeros:
        try:
            avant[n] = str(pres.Slides.Item(n).CustomLayout.Name)
        except Exception:
            pass
    pres.ApplyTemplate(str(Path(modele).resolve()))
    journal(f"  modèle {Path(modele).name} appliqué")
    par_nom = {}
    for i in range(1, pres.Designs.Count + 1):
        m = pres.Designs.Item(i).SlideMaster
        for j in range(1, m.CustomLayouts.Count + 1):
            lay = m.CustomLayouts.Item(j)
            par_nom.setdefault(str(lay.Name), lay)
    for n, nom in avant.items():
        diapo = pres.Slides.Item(n)
        try:
            apres = str(diapo.CustomLayout.Name)
        except Exception:
            continue
        if apres == nom:
            continue
        if nom in par_nom:
            try:
                diapo.CustomLayout = par_nom[nom]
                journal(f"  diapo {n} : disposition « {nom} » remise (PowerPoint avait choisi « {apres} »)")
                continue
            except Exception:
                pass
        journal(f"  diapo {n} : disposition « {nom} » absente du modèle, « {apres} » à la place : à vérifier")


def _norme(t) -> str:
    return " ".join(str(t or "").replace("\x0b", " ").replace("\v", " ").split())


def _tables_decales():
    """``({car. Unicode: (car. simple, -1|+1)})`` : indices et exposants écrits en Unicode (ceux de ``pptx_lire``)."""
    import pptx_lire as PL
    d = {u: (c, -1) for c, u in PL._INDICE.items()}
    d.update({u: (c, 1) for c, u in PL._EXPOSANT.items()})
    return d


def _texte_unicode(plage, t: str) -> tuple[str, float, float]:
    """Texte de la plage où les morceaux en indice ou en exposant (décalage vertical de PowerPoint) sont écrits
    en Unicode, comme ``pptx_lire`` les lit (δ + ii en indice → δᵢᵢ) : même longueur que ``t``, donc mêmes positions.
    Renvoie aussi les décalages trouvés (indice, exposant), pour les remettre après la traduction."""
    import pptx_lire as PL
    u, bas, haut = list(t), -0.25, 0.3
    try:
        runs = plage.Runs()
        for k in range(1, int(runs.Count) + 1):
            r = plage.Runs(k, 1)
            dec = float(r.Font.BaselineOffset or 0)
            if not dec:
                continue
            if dec < 0:
                bas = dec
            else:
                haut = dec
            i0, txt = int(r.Start) - int(plage.Start), str(r.Text)
            pos = 0
            for morceau in txt.split("\r"):
                v = PL._indice(morceau, -1 if dec < 0 else 1)
                if v != morceau and len(v) == len(morceau):
                    u[i0 + pos:i0 + pos + len(v)] = list(v)
                pos += len(morceau) + 1
    except Exception:
        return t, bas, haut
    return "".join(u) if len(u) == len(t) else t, bas, haut


def _remettre_decales(plage, debut: int, texte: str, bas: float, haut: float, sauf: tuple[int, int] | None = None):
    """Récrit en caractères simples décalés (indice, exposant de PowerPoint) les indices et exposants Unicode de
    ``texte``, posé à la position ``debut`` (base 0) de la plage : les polices du diaporama n'ont pas ces glyphes.
    ``sauf`` : ``(position, longueur)`` dans ``texte`` à laisser (texte lié)."""
    rev = _tables_decales()
    i = 0
    while i < len(texte):
        if texte[i] not in rev or (sauf and sauf[0] <= i < sauf[0] + sauf[1]):
            i += 1
            continue
        sens = rev[texte[i]][1]
        j = i
        while j < len(texte) and texte[j] in rev and rev[texte[j]][1] == sens and not (sauf and sauf[0] <= j < sauf[0] + sauf[1]):
            j += 1
        simple = "".join(rev[c][0] for c in texte[i:j])
        r = plage.Characters(debut + 1 + i, j - i)
        r.Text = simple
        plage.Characters(debut + 1 + i, j - i).Font.BaselineOffset = bas if sens < 0 else haut
        i = j


def _positions(brut: str, balise: str) -> tuple[dict, list[int]] | None:
    """Place sur le texte du paragraphe dans PowerPoint (``brut`` : espaces, retours, indices en Unicode) les balises
    de sa version lue (``balise`` : espaces réduites, ``<1>…</1>``) : ``{n: (début, fin)}`` en positions de ``brut``,
    ou ``None`` si les deux textes ne se correspondent pas."""
    pos: dict = {}
    j, k = 0, 0
    sp = lambda c: c.isspace() or c in "\x0b\r"
    while j < len(brut) and sp(brut[j]):
        j += 1
    while k < len(balise):
        m = re.match(r"<(/?)(\d+)>", balise[k:])
        if m:
            if m.group(1):
                pos[m.group(2)] = (pos[m.group(2)][0], j)
            else:
                pos[m.group(2)] = (j, j)
            k += m.end()
            continue
        c = balise[k]
        if sp(c):
            while k < len(balise) and sp(balise[k]):
                k += 1
            if j < len(brut) and not sp(brut[j]):
                return None
            while j < len(brut) and sp(brut[j]):
                j += 1
            continue
        if j >= len(brut) or brut[j] != c:
            return None
        j += 1
        k += 1
    return pos


def _style(plage, i: int) -> dict:
    """Style visible du caractère ``i`` (base 0) de la plage : gras, italique, souligné, taille, police, couleur, lien."""
    r = plage.Characters(i + 1, 1)
    f = r.Font
    st = {"Bold": int(f.Bold), "Italic": int(f.Italic), "Underline": int(f.Underline), "Size": float(f.Size), "Name": str(f.Name)}
    try:
        c = f.Color
        st["couleur"] = ("theme", int(c.ObjectThemeColor)) if int(c.Type) == 2 else ("rgb", int(c.RGB))
    except Exception:
        pass
    try:
        hl = r.ActionSettings(1).Hyperlink
        st["lien"] = str(hl.Address or "") or None
        ancre = str(getattr(hl, "SubAddress", "") or "")
        if st["lien"] and ancre and "#" not in st["lien"]:          # l'ancre (#section) est rangée à part
            st["lien"] += "#" + ancre
    except Exception:
        st["lien"] = None
    return st


def _poser_style(r, st: dict, actuel: dict | None = None):
    """Applique un style (``_style``) à une plage de caractères ; seul ce qui diffère de ``actuel`` est touché."""
    actuel = actuel or {}
    f = r.Font
    for k in ("Bold", "Italic", "Underline", "Size", "Name"):
        if k in st and st[k] != actuel.get(k):
            try:
                setattr(f, k, st[k])
            except Exception:
                pass
    if st.get("couleur") and st["couleur"] != actuel.get("couleur"):
        try:
            if st["couleur"][0] == "theme":
                f.Color.ObjectThemeColor = st["couleur"][1]
            else:
                f.Color.RGB = st["couleur"][1]
        except Exception:
            pass
    if actuel.get("lien") and not st.get("lien"):       # lien hérité du premier caractère remplacé : retiré
        try:
            r.ActionSettings(1).Hyperlink.Delete()
        except Exception:
            pass
    # Un lien n'est jamais recréé : la diapositive devient une image (lien sans effet), et un lien recréé par
    # PowerPoint prend la couleur de lien du thème, pas celle choisie par l'auteur. Seule son apparence est
    # reprise (soulignement, couleur) ; le lien lui-même vit dans le volet « Texte » et le PDF.


def _remplacer(plage, debut: int, long: int, brut: str, source: str, cible: str, bas: float, haut: float,
               drapeaux: dict | None = None) -> list:
    """Remplace ``long`` caractères de la plage (à partir de ``debut``, base 0 ; texte ``brut``) par la traduction.

    La mise en forme suit les balises : tout le texte reçoit le style dominant de l'original (pris hors des
    balises), chaque passage balisé de la traduction le style de son passage dans l'original (gras, italique,
    souligné, taille, police, couleur, lien) ; puis ce qui se déduit du caractère : indices et exposants Unicode
    remis en caractères décalés, et symboles remis dans la police qu'ils avaient (⊗ en Cambria Math…). Une
    traduction sans ses balises reçoit le style dominant. Renvoie les passages liés de la traduction
    ``[(position dans le texte posé, longueur, adresse)]`` : le lien n'est pas recréé (voir ``_poser_style``), mais
    sa zone devient cliquable dans le lecteur (``zones_liens``).
    """
    import pptx_lire as PL
    pos = _positions(brut, source) or {}
    dans = lambda i: any(a <= i < b for a, b in pos.values())
    i_dom = next((i for i, c in enumerate(brut) if c.isalnum() and not dans(i)),
                 next((i for i, c in enumerate(brut) if c.isalnum()), 0))
    dominant = _style(plage, debut + i_dom) if brut else {}
    styles = {}
    for n, (a, b) in pos.items():
        i = next((x for x in range(a, b) if brut[x].isalnum()), a)
        if a < b:
            styles[n] = _style(plage, debut + i)
            styles[n]["url"] = styles[n].get("lien")
            styles[n]["lien"] = None                              # apparence du lien seulement (voir _poser_style)
            if "h" in (drapeaux or {}).get(n, ""):                # affiché dans la couleur de lien du thème
                styles[n]["couleur"] = ("theme", 11)
    polices = {}                    # symboles (hors ASCII : ⊗, ∧, ●…) dans une autre police que le texte, souvent
    for i, c in enumerate(brut):    # faute du glyphe ; la ponctuation ordinaire ne compte pas (accident de saisie)
        if ord(c) > 127 and not c.isalnum() and not c.isspace() and c not in polices:
            try:
                nom = str(plage.Characters(debut + i + 1, 1).Font.Name)
            except Exception:
                continue
            if nom and nom != dominant.get("Name"):
                polices[c] = nom
    texte = PL.sans_balises(cible)
    lies: list = []
    plage.Characters(debut + 1, long).Text = texte
    if texte:
        tout = plage.Characters(debut + 1, len(texte))
        _poser_style(tout, dominant, _style(plage, debut))
        nums = re.findall(r"<(\d+)>", source)
        ok = sorted(re.findall(r"<(\d+)>", cible)) == sorted(nums) and all(cible.count(f"</{x}>") == 1 for x in nums)
        if ok:                                                    # traduction sans ses balises : style dominant seul
            for m in re.finditer(r"<(\d+)>(.*?)</\1>", cible):
                plat_avant = len(PL.sans_balises(cible[:m.start()]))
                lg = len(PL.sans_balises(m.group(2)))
                if lg and m.group(1) in styles:
                    _poser_style(plage.Characters(debut + 1 + plat_avant, lg), styles[m.group(1)], dominant)
                    url = styles[m.group(1)].get("url")
                    if url and re.match(r"(https?:|mailto:)", url, re.I):
                        lies.append((plat_avant, lg, url))
        _remettre_decales(plage, debut, texte, bas, haut)
        for i, c in enumerate(texte):
            if c in polices:
                try:
                    plage.Characters(debut + i + 1, 1).Font.Name = polices[c]
                except Exception:
                    pass
    return lies


def traduire(forme, table: dict, liens: list | None = None) -> int:
    """Remplace dans une forme chaque paragraphe (ou cellule de tableau) dont le texte est dans ``table``
    (``{texte source: traduction}``, textes réduits à des espaces simples, balises de style ``<1>…</1>`` comprises) ;
    renvoie le nombre de remplacements. La mise en forme suit les balises (``_remplacer``). Les paragraphes sont
    parcourus du dernier au premier, pour que les positions restent justes. ``liens`` reçoit les passages liés
    traduits ``[forme, plage, début, longueur, adresse]`` (pour les zones cliquables du lecteur).
    """
    import pptx_lire as PL
    plats = {}
    for k, v in table.items():                                    # valeur : traduction, ou [traduction, styles]
        plats[_norme(PL.sans_balises(k))] = (k, v[0], v[1] if len(v) > 1 and isinstance(v[1], dict) else None) \
            if isinstance(v, list) else (k, v, None)
    n = 0
    cellules = False
    try:
        cellules = bool(int(forme.HasTable))
    except Exception:
        pass
    fins: list = []
    for plage in _plages(forme):
        t = str(plage.Text)
        u, bas, haut = _texte_unicode(plage, t)                # indices et exposants décalés écrits en Unicode
        if cellules:                                            # une cellule : tout son texte
            x = plats.get(_norme(u.replace("\r", " ")))
            if x is not None and t:
                for p0, lg, url in _remplacer(plage, 0, len(t), u, x[0], x[1], bas, haut, x[2]):
                    if liens is not None:
                        liens.append([forme, plage, p0, lg, url])
                n += 1
            continue
        morceaux, pos = [], 0
        for par in u.split("\r"):
            morceaux.append((pos, par))
            pos += len(par) + 1
        for debut, par in reversed(morceaux):
            x = plats.get(_norme(par))
            if x is None or not par:
                continue
            lies = _remplacer(plage, debut, len(par), par, x[0], x[1], bas, haut, x[2])
            if lies and liens is not None:                     # repérés depuis la fin : les paragraphes d'avant
                total = len(str(plage.Text))                   # (traités ensuite) ne les déplacent pas
                fins.extend([plage, total - (debut + p0), lg, url] for p0, lg, url in lies)
            n += 1
        for pl, fin, lg, url in fins:
            liens.append([forme, pl, len(str(pl.Text)) - fin, lg, url])
        fins.clear()
    return n


# --------------------------------------------------------------------------- liens cliquables sur l'image
# Une diapositive devient une image : ses liens ne se cliquent plus. À l'export, PowerPoint donne la place de
# chaque texte lié (caractère par caractère, réunis par ligne) ; ces zones sont écrites dans ``images/liens.json``
# (image → ``[[x, y, l, h, adresse]…]``, en fractions de la diapositive), pour chaque état de l'animation où le
# texte est visible, et le lecteur les rend cliquables. Seules les adresses web et ``mailto:`` comptent.
LIEN_WEB = re.compile(r"(https?:|mailto:)", re.I)


def _liens_forme(forme) -> list:
    """``[forme, plage, début, longueur, adresse]`` des textes liés d'une forme (morceaux qui se suivent vers la
    même adresse réunis)."""
    out = []
    for plage in _plages(forme):
        try:
            n = int(plage.Runs().Count)
        except Exception:
            continue
        cur = None
        for k in range(1, n + 1):
            try:
                r = plage.Runs(k, 1)
                hl = r.ActionSettings(1).Hyperlink
                url = str(hl.Address or "")
                try:                                         # l'ancre (#section) est rangée à part par PowerPoint
                    ancre = str(hl.SubAddress or "")
                except Exception:
                    ancre = ""
                if url and ancre and "#" not in url:
                    url += "#" + ancre
                d, lg = int(r.Start) - int(plage.Start), len(str(r.Text).rstrip("\r"))
            except Exception:
                cur = None
                continue
            if not LIEN_WEB.match(url):
                cur = None
                continue
            if cur and cur[4] == url and cur[2] + cur[3] == d:
                cur[3] += lg
            else:
                cur = [forme, plage, d, lg, url]
                out.append(cur)
    return out


def _rectangles(plage, debut: int, long: int, largeur: float, hauteur: float) -> list:
    """Rectangles d'un texte de la plage, un par ligne, en fractions de la diapositive ``[x, y, l, h]``."""
    rects: list = []
    for i in range(debut, debut + long):
        try:
            c = plage.Characters(i + 1, 1)
            if not str(c.Text).strip():
                continue
            x, y, w, h = float(c.BoundLeft), float(c.BoundTop), float(c.BoundWidth), float(c.BoundHeight)
        except Exception:
            continue
        if w <= 0 or h <= 0:
            continue
        if rects and abs(rects[-1][1] - y) < 0.5 * h and x >= rects[-1][0] - 1:       # même ligne
            r = rects[-1]
            r[2] = max(r[0] + r[2], x + w) - r[0]
            r[3] = max(r[1] + r[3], y + h) - r[1]
        else:
            rects.append([x, y, w, h])
    return [[round(r[0] / largeur, 5), round(r[1] / hauteur, 5), round(r[2] / largeur, 5), round(r[3] / hauteur, 5)]
            for r in rects]


def _texte_visible(forme, plage, debut: int) -> bool:
    """Vrai si le texte en ``debut`` de la plage est visible dans l'état exporté : forme (et son groupe) montrée,
    paragraphe non caché par une animation (transparence totale)."""
    try:
        if not int(forme.Visible):
            return False
        try:
            g = forme.ParentGroup
            if g is not None and not int(g.Visible):
                return False
        except Exception:
            pass
        if int(forme.HasTable):
            return True
        i = str(plage.Text)[:debut].count("\r") + 1
        return float(_paragraphe(forme, i).Font.Fill.Transparency) < 0.99
    except Exception:
        return True


def zones_liens(zones: list) -> list:
    """Zones cliquables visibles dans l'état exporté : ``[[x, y, l, h, adresse]…]``."""
    out, vus = [], set()
    for f, plage, d, lg, url, rects in zones:
        if not rects or not _texte_visible(f, plage, d):
            continue
        for r in rects:
            cle = (url, round(r[0], 3), round(r[1], 3))
            if cle not in vus:
                vus.add(cle)
                out.append(r + [url])
    return out


def ecrire_liens(dossier: Path, liens: dict):
    """Met à jour ``images/liens.json`` du dossier : zones des images écrites (une image sans lien en sort)."""
    import json
    f = Path(dossier) / "images" / "liens.json"
    try:
        tout = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    except (OSError, ValueError):
        tout = {}
    for rel, z in liens.items():
        nom = Path(rel).name
        if z:
            tout[nom] = z
        else:
            tout.pop(nom, None)
    if tout or f.is_file():
        f.write_text(json.dumps(tout, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")


def montree(f: dict, publics) -> bool:
    """Dit si une forme d'édition (``pptx_lire``) est montrée pour ces publics (``None`` : capsule nue)."""
    if f["cas"] == "nu":
        return publics is None
    return publics is not None and (not f["publics"] or bool(set(f["publics"]) & set(publics)))


def _powerpoint(journal):
    """Obtient PowerPoint et renvoie ``(application, déjà_ouverte)``.

    L'instance déjà ouverte est reprise si elle existe, sinon une nouvelle est créée ; si Windows refuse de
    la créer (« Échec de l'exécution du serveur »), PowerPoint est lancé comme par un double-clic puis rattaché.
    """
    import os
    import time
    import comtypes.client

    def actif():
        try:
            return comtypes.client.GetActiveObject("PowerPoint.Application", dynamic=True)
        except Exception:
            return None

    app = actif()
    if app is not None:
        journal("  PowerPoint déjà ouvert : je m'y rattache")
        return app, True
    try:
        return comtypes.client.CreateObject("PowerPoint.Application", dynamic=True), False
    except Exception as exc:
        journal(f"  création directe de PowerPoint refusée ({type(exc).__name__} {getattr(exc, 'winerror', '')}) : "
                "je le lance normalement et je m'y rattache")
    try:
        os.startfile("powerpnt.exe")
    except Exception as exc:
        raise SystemExit(f"PowerPoint ne se lance pas ({exc}). Est-il installé en version bureau ?")
    for _ in range(60):                               # jusqu'à 60 s : écran d'accueil, connexion du compte…
        time.sleep(1)
        app = actif()
        if app is not None:
            return app, False
    raise SystemExit(
        "PowerPoint s'est lancé mais ne répond pas aux commandes. Causes habituelles :\n"
        "  - une fenêtre de PowerPoint attend une réponse (connexion, activation, récupération de fichier) : la fermer ;\n"
        "  - ce terminal est lancé « en tant qu'administrateur » alors que PowerPoint ne l'est pas (ou l'inverse) ;\n"
        "  - PowerPoint vient du Microsoft Store, qui limite le pilotage : dans ce cas, dites-le-moi.\n"
        "Puis relancer la même commande, PowerPoint restant ouvert.")


def exporter(fichier: Path, diapos: list[dict], dossier: Path, largeur: int, journal=print,
             edition: dict | None = None) -> list[str]:
    """Écrit ``<dossier>/images/<nom>_eK.png`` pour chaque état des diapositives données (``nom`` : celui du pas qui
    la montre, voir ``pptx_lire.relier`` ; ``dNN`` à défaut) et renvoie les chemins relatifs écrits.

    ``diapos`` : diapositives issues de ``pptx_lire.lire`` ; ``largeur`` : largeur des images en pixels.
    ``edition`` : ``{publics, champs, masque, modele}`` — ``publics`` : écoles et variantes de l'édition, ``None``
    pour la capsule nue ; ``champs`` : valeurs des champs ; ``masque`` : ``nu`` (défaut) ou ``garder`` ;
    ``modele`` : modèle PowerPoint de l'école, appliqué avant l'export (son masque est alors montré) ;
    ``traductions`` : ``{diapositive: {texte source: traduction}}``, textes remplacés avant les champs. Sans ``edition``,
    tout est montré tel quel. Ne fonctionne que sous Windows, avec PowerPoint installé.
    """
    if sys.platform != "win32":
        raise SystemExit("L'export des images demande PowerPoint, donc Windows.")
    import comtypes
    import comtypes.client
    fichier, dossier = Path(fichier).resolve(), Path(dossier).resolve()
    (dossier / "images").mkdir(parents=True, exist_ok=True)
    comtypes.CoInitialize()
    app, deja_ouvert = _powerpoint(journal)
    pres = None
    ecrits = []
    liens_images: dict = {}                                             # image → zones cliquables (liens.json)
    signales: set = set()
    chevauchants = 0
    try:
        pres = app.Presentations.Open(str(fichier), -1, 0, 0)          # lecture seule, sans fenêtre
        hauteur = round(largeur * float(pres.PageSetup.SlideHeight) / float(pres.PageSetup.SlideWidth))
        valeurs = (edition or {}).get("champs") or {}
        garder = (edition or {}).get("masque") == "garder"
        modele = (edition or {}).get("modele")
        if modele:
            appliquer_modele(pres, Path(modele), [d["n"] for d in diapos], journal)
        montrer_masque = garder or bool(modele)              # masque neutre gardé, ou celui de l'école
        if edition is not None and montrer_masque:
            _masques(pres, valeurs, journal)
        for d in diapos:
            diapo = pres.Slides.Item(d["n"])
            formes = _formes(diapo)
            fixes: set = set()                                          # cachées dans tous les états
            table = ((edition or {}).get("traductions") or {}).get(d["n"]) or {}
            liens_tr: list = []                                         # passages liés des textes traduits
            avant: set = set()
            if table:                                                   # diapositive traduite : textes remplacés
                try:                                                    # problèmes déjà là dans la langue source
                    avant = set(chevauchements(diapo, d["n"], float(pres.PageSetup.SlideWidth),
                                               float(pres.PageSetup.SlideHeight), masque=montrer_masque))
                except Exception:
                    pass
                faits = 0
                for f in formes.values():
                    try:
                        faits += traduire(f, table, liens_tr)
                    except Exception as exc:
                        journal(f"  diapo {d['n']} : texte non traduit dans « {getattr(f, 'Name', '?')} » ({type(exc).__name__})")
                if faits < len(table):
                    journal(f"  diapo {d['n']} : {faits} texte(s) traduit(s) sur {len(table)} (les autres n'ont pas été retrouvés)")
            if edition is not None:
                publics = edition.get("publics")
                fixes |= {f["spid"] for f in d.get("edition") or [] if not montree(f, publics)}
                champs = {int(k): v for k, v in (d.get("champs") or {}).items()}
                if not montrer_masque:
                    try:
                        diapo.DisplayMasterShapes = 0                   # « Masquer les graphiques d'arrière-plan »
                    except Exception as exc:
                        journal(f"  diapo {d['n']} : masque non caché ({type(exc).__name__})")
                if not garder:                                          # pied de page de l'auteur : jamais repris
                    fixes |= {s for s in d.get("pieds") or [] if s not in champs}
                for s in champs:
                    if s in fixes or s not in formes:
                        continue
                    try:
                        if _vide(remplir(formes[s], valeurs)):
                            fixes.add(s)                                # champ vide seul dans sa forme : cachée
                    except Exception as exc:
                        journal(f"  diapo {d['n']} : champs de la forme {s} non remplis ({type(exc).__name__} : {exc})")
                for s in fixes:
                    try:
                        formes[s].Visible = 0
                    except Exception:
                        pass
            for f in formes.values():                                   # icône de la narration : jamais montrée
                try:
                    if int(f.Type) == MSO_MEDIA:
                        f.Visible = 0
                except Exception:
                    pass
            for f in d.get("formes") or []:                             # annotations « cf … » : jamais sur l'image
                try:
                    formes[f["spid"]].Visible = 0
                except Exception as e:
                    journal(f"  diapositive {d['n']} : annotation « {f.get('nom')} » non cachée ({type(e).__name__})")
            if modele or table:                                         # mise en page à vérifier (texte de l'école ou traduit)
                try:
                    pbs = chevauchements(diapo, d["n"], float(pres.PageSetup.SlideWidth), float(pres.PageSetup.SlideHeight),
                                         masque=montrer_masque)
                except Exception as exc:
                    pbs = []
                    journal(f"  diapo {d['n']} : chevauchements non vérifiés ({type(exc).__name__})")
                pbs = [p for p in pbs if p not in avant]                # traduite : seulement ce que la traduction ajoute
                for p in pbs:
                    journal(f"  diapo {d['n']} : {p}" + (" après la traduction" if table else "") + " : à vérifier")
                chevauchants += bool(pbs)
            # textes liés et leur place (après traduction et habillage) : zones cliquables du lecteur
            zones = []
            try:
                L_pt, H_pt = float(pres.PageSetup.SlideWidth), float(pres.PageSetup.SlideHeight)
                for z in [z for f in formes.values() for z in _liens_forme(f)] + liens_tr:
                    zones.append(z + [_rectangles(z[1], z[2], z[3], L_pt, H_pt)])
            except Exception as exc:
                journal(f"  diapo {d['n']} : liens non repérés ({type(exc).__name__})")
            # tout ce qu'une animation fait apparaître ou disparaître dans cette diapositive
            animes = {tuple(c) if isinstance(c, list) else c for e in d["etats"] for c in e}
            animes = {c for c in animes if (c[0] if isinstance(c, tuple) else c) not in fixes}
            # Du dernier état au premier : le texte ne fait alors que se cacher, jamais se remontrer. Remontrer
            # un paragraphe abîme sa puce (une puce image redevient un numéro), constaté sur un diaporama réel.
            par_caches: set = set()
            for k in reversed(range(len(d["etats"]))):
                caches = {tuple(c) if isinstance(c, list) else c for c in d["etats"][k]}
                for c in animes:
                    visible = c not in caches
                    try:
                        if isinstance(c, tuple):                        # paragraphes d'une forme
                            if visible == (c not in par_caches):
                                continue                                # déjà dans le bon état
                            for i in range(c[1] + 1, c[2] + 2):
                                par = _paragraphe(formes[c[0]], i)
                                par.Font.Fill.Transparency = 0.0 if visible else 1.0
                                try:
                                    par.ParagraphFormat.Bullet.Visible = -1 if visible else 0
                                except Exception:
                                    pass
                            if visible:
                                par_caches.discard(c)
                                journal(f"  diapo {d['n']} : paragraphes {c[1]}-{c[2]} remontrés (animation de sortie) : puce à vérifier")
                            else:
                                par_caches.add(c)
                        else:
                            formes[c].Visible = -1 if visible else 0
                    except KeyError:
                        journal(f"  diapo {d['n']} : forme {c} introuvable (ignorée)")
                    except Exception as exc:
                        if (d["n"], c) not in signales:                 # une fois par élément, avec le détail
                            signales.add((d["n"], c))
                            journal(f"  diapo {d['n']} : {c} non réglé ({type(exc).__name__} : {exc})")
                rel = f"images/{d.get('nom') or 'd%02d' % d['n']}_e{k}.png"   # nom du pas (fixe), pas le numéro
                diapo.Export(str(dossier / rel), "PNG", int(largeur), int(hauteur))
                ecrits.append(rel)
                liens_images[rel] = zones_liens(zones) if zones else []
            journal(f"  diapo {d['n']} : {len(d['etats'])} image(s)")
        if chevauchants:
            journal(f"  {chevauchants} diapositive(s) à vérifier : textes qui se chevauchent ou débordent "
                    + ("après le modèle de l'école" if modele else "après la traduction")
                    + " (voir les lignes « à vérifier » plus haut)")
        elif modele or ((edition or {}).get("traductions")):
            journal("  aucun texte ne se chevauche ni ne déborde" + (" après le modèle de l'école" if modele else ""))
        ecrire_liens(dossier, liens_images)
        n_liens = sum(1 for z in liens_images.values() if z)
        if n_liens:
            journal(f"  liens cliquables : {n_liens} image(s) (images/liens.json)")
    finally:
        if pres is not None:
            pres.Saved = -1
            pres.Close()
        if not deja_ouvert:
            try:
                app.Quit()
            except Exception:
                pass
    return ecrits
