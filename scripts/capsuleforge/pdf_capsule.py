"""CapsuleForge — PDF d'une capsule (construire --pdf).

Le PDF est fait à partir du lecteur construit : mêmes images (habillage de l'édition, variantes, filigrane,
diapositives traduites), mêmes textes, même langue. Une page imprimable (``<sortie>/imprimer.html``) est écrite à côté
du lecteur, puis imprimée en PDF par Edge ou Chrome sans fenêtre (Edge est présent sur tout Windows). Sans navigateur,
la page reste : l'ouvrir et l'imprimer en PDF à la main.

Contenu : une couverture (logo, titre, cours, code, école, année, promo, enseignant, mentions, licence), le plan du
chapitre, puis les sections dans l'ordre de la lecture immersive (``plan_chapitre``) : chaque partie du fil, et après
chaque section ce qu'elle appelle (exercices, approfondissements). Chaque section porte son repère (1, 2.3, 2a) et la
marque de son étage (Vue d'ensemble, Pratique, Approfondissement, couleurs des rôles ``etage_*``) ; ce qui n'est pas
la Vue d'ensemble s'ouvre sur un lien pour passer à la suite du fil et se ferme sur un lien de retour. Le plan renvoie
à chaque section par un lien interne. Une diapositive est imprimée dans son dernier état (toutes ses apparitions) ; à
la demande, le texte dit, le texte de la diapositive (formules comprises) et de la place pour les notes, en marge ou
dessous. Un exercice est imprimé en énoncé (données, questions) suivi d'un espace de réponse quadrillé.
Pied de page et numéros de page sur chaque page sauf la couverture. Licence : GPL v3.
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CONTENUS = ("texte", "diapo")                  # texte dit, texte de la diapositive
NOTES = ("aucune", "marge", "dessous")


def _typo(t: str, langue: str) -> str:
    """Espaces insécables du français (comme le lecteur) ; rien pour une autre langue."""
    if not isinstance(t, str) or not langue.startswith("fr"):
        return t
    t = re.sub(r"[   ]+([;!?])", " \\1", t)
    t = re.sub(r"[   ]+:(?!/)", " :", t)
    t = re.sub(r"«[   ]*", "« ", t)
    return re.sub(r"[   ]*»", " »", t)


def _e(t, langue: str = "fr") -> str:
    return html.escape(_typo(str(t or ""), langue))


def _tr(obj: dict, cle: str, langue: str, src: str) -> str:
    """Texte traduit d'un titre ou d'un objectif (``tr`` des données du lecteur), sinon le texte source."""
    if langue != src:
        t = ((obj.get("tr") or {}).get(langue) or {}).get(cle)
        if t:
            return t
    return obj.get(cle) or ""


def _image_finale(q: dict, langue: str) -> str | None:
    """Image d'un pas dans son dernier état (dernière apparition), dans la langue demandée s'il y a lieu."""
    f = q.get("fond")
    for a in sorted(q.get("apparitions") or [], key=lambda a: a[0] or 0):
        f = a[1] or f
    return ((q.get("fonds_tr") or {}).get(langue) or {}).get(f, f) if f else None


def _incrustes(q: dict, ecran: dict) -> str:
    """Vidéos insérées du pas, posées sur l'image finale : leur dernière image (la première si « rembobiner »),
    rien avec « masquer » (l'image posée à leur place sur la diapositive tient la zone)."""
    L, H = float(ecran.get("largeur") or 1920), float(ecran.get("hauteur") or 1080)
    out = []
    for v in q.get("incrustes") or []:
        im = None if v.get("m") else (v.get("af") if v.get("r") else v.get("fi"))
        if not im or not v.get("cadre"):
            continue
        x, y, l, h = v["cadre"]
        out.append(f'<img class="incruste" src="{html.escape(im)}" alt="" style="left:{100 * x / L:.3f}%;top:{100 * y / H:.3f}%;'
                   f'width:{100 * l / L:.3f}%;height:{100 * h / H:.3f}%">')
    return "".join(out)


def _texte_dit(q: dict, langue: str, src: str) -> str:
    phrases = [p[2] for p in q.get("phrases") or []]
    if langue != src:
        tr = (q.get("trad") or {}).get(langue) or []
        phrases = [tr[k] if k < len(tr) and tr[k] else t for k, t in enumerate(phrases)]
    return " ".join(p for p in phrases if p) or ((q.get("texte_tr") or {}).get(langue) if langue != src else None) \
        or (q.get("texte") or "")


_LIENS_LANGUE: dict = {}          # adresses des liens dans la langue du PDF (traduction du cours), posées par page()


def _u(url: str) -> str:
    return _LIENS_LANGUE.get(url, url)


def _liens(t: str, liens, langue: str) -> str:
    """Texte échappé, chaque texte lié devenu un lien."""
    morceaux, reste = [], t
    ok = [l for l in liens or [] if l[0] and re.match(r"(https?:|mailto:)", l[1] or "", re.I)]
    while reste:
        mieux = min(((reste.find(l[0]), l) for l in ok if l[0] in reste), default=None, key=lambda x: x[0])
        if not mieux:
            morceaux.append(_e(reste, langue))
            break
        i, l = mieux
        morceaux.append(_e(reste[:i], langue))
        morceaux.append(f'<a href="{html.escape(_u(l[1]))}">{_e(l[0], langue)}</a>')
        reste = reste[i + len(l[0]):]
    return "".join(morceaux)


def _balises(t: str, b: dict, langue: str) -> str:
    """Texte d'un paragraphe de diapositive avec ses balises de style (``<1>…</1>``) rendues : gras, italique,
    souligné, couleur, et lien pour un passage balisé et lié ; sans balise : les liens retrouvés dans le texte."""
    styles, urls = b.get("s") or {}, b.get("u") or {}
    if not re.search(r"<\d+>", t):
        return _liens(re.sub(r"</?\d+>", "", t), b.get("l"), langue)
    out, pos = [], 0
    css = {"g": "font-weight:700", "i": "font-style:italic", "s": "text-decoration:underline", "c": "color:#9A5A1E"}
    for m in re.finditer(r"<(\d+)>(.*?)</\1>", t, re.S):
        out.append(_liens(re.sub(r"</?\d+>", "", t[pos:m.start()]), b.get("l"), langue))
        st = ";".join(css[c] for c in styles.get(m.group(1), "") if c in css)
        corps = re.sub(r"</?\d+>", "", m.group(2))
        if urls.get(m.group(1)):
            out.append(f'<a href="{html.escape(_u(urls[m.group(1)]))}" style="{st}">{_e(corps, langue)}</a>')
        else:
            out.append(f'<span style="{st}">{_liens(corps, b.get("l"), langue)}</span>')
        pos = m.end()
    out.append(_liens(re.sub(r"</?\d+>", "", t[pos:]), b.get("l"), langue))
    return "".join(out)


def _liens_image(im: str, donnees: dict) -> str:
    """Liens de la diapositive posés sur son image (zones relevées à l'export) : cliquables dans le PDF."""
    out = []
    for x, y, l, h, url in (donnees.get("liens_images") or {}).get(im) or []:
        out.append(f'<a class="lien-img" href="{html.escape(_u(url))}" title="{html.escape(_u(url))}" '
                   f'style="left:{100 * x:.3f}%;top:{100 * y:.3f}%;width:{100 * l:.3f}%;height:{100 * h:.3f}%"></a>')
    return "".join(out)


def _diapo(q: dict, langue: str, src: str) -> str:
    out = []
    for b in q.get("diapo") or []:
        x = ((b.get("tr") or {}).get(langue) if langue != src else None) or b["x"]
        if b["k"] == "f":
            out.append(f'<div class="df">\\[{html.escape(b["x"])}\\]</div>')
        elif b["k"] == "c":
            lignes = "".join("<tr>" + "".join(f"<td>{_e(c, langue)}</td>" for c in l) + "</tr>" for l in x)
            out.append(f"<table>{lignes}</table>")
        else:
            style = f' style="margin-left:{1.2 * b["n"]}em"' if b.get("n") else ""
            out.append(f'<div class="{"dt" if b["k"] == "t" else "dp"}"{style}>{_balises(x, b, langue)}</div>')
    return "".join(out)


# --------------------------------------------------------------------------- ordre du plan, étages, exercices

ETAGES = {"vue": "Vue d'ensemble", "pratique": "Pratique", "approfondissement": "Approfondissement"}
ETAGES_EN = {"vue": "Overview", "pratique": "Practice", "approfondissement": "Further reading"}


def _plan_chapitre():
    try:
        import plan_chapitre as PC
    except ImportError:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "commun"))
        import plan_chapitre as PC
    return PC


def _a_imprimer(s: dict) -> bool:
    return bool(s.get("pas") or s.get("exercice"))


def deroule(donnees: dict, langue: str, src: str) -> list[dict]:
    """Ordre d'impression : la lecture immersive du plan (``plan_chapitre``). Renvoie une liste d'éléments
    ``{"k": "partie"|"section"|"debut"|"fin"|"renvoi", ...}`` ; ``etage`` vaut vue, pratique ou approfondissement.

    Après chaque section du fil viennent les parties qu'elle appelle (récursivement) ; un appel déjà imprimé plus haut
    devient un renvoi. Les parties que le plan n'atteint pas suivent, à part, sans étage du fil.
    """
    parties = donnees.get("parties") or []
    par_id = {p.get("id"): p for p in parties}
    neutres = [{"id": p.get("id"), "titre": _tr(p, "titre", langue, src), "type": p.get("type") or "tronc",
                "place": p.get("place") or "libre", "lettre": p.get("nom"), "duree_s": None,
                "sections": [{"id": s.get("id"), "titre": _tr(s, "titre", langue, src), "duree_s": s.get("duree_s"),
                              "partielle": False, "annexes": list(s.get("annexes") or [])} for s in p.get("sections") or []]}
               for p in parties]
    lectures = [{"id": c.get("id"), "titre": c.get("titre") or c.get("id"), "annexes": c.get("annexes") or "a_la_demande",
                 "exercices": bool(c.get("exercices"))} for c in donnees.get("parcours") or [] if c.get("id")] or None
    try:
        g = _plan_chapitre().graphe(neutres, lectures)
    except Exception:
        g = None
    if not g or not g.get("fil"):                     # plan illisible : ordre des parties, comme avant
        out = []
        for p in parties:
            secs = [s for s in p.get("sections") or [] if _a_imprimer(s)]
            if secs:
                out.append({"k": "partie", "p": p, "etage": "vue" if p.get("type") == "tronc" else "approfondissement"})
                out += [{"k": "section", "p": p, "s": s, "etage": "vue" if p.get("type") == "tronc" else "approfondissement",
                         "prof": 0} for s in secs]
        return out
    fil_secs = [(fp["id"], s["id"]) for fp in g["fil"] for s in par_id.get(fp["id"], {}).get("sections") or [] if _a_imprimer(s)]
    suivante = {fil_secs[k]: (fil_secs[k + 1] if k + 1 < len(fil_secs) else None) for k in range(len(fil_secs))}
    vus, out = set(), []

    def appels_de(noeud: dict) -> dict:
        return {x.get("id"): x.get("appels") or [] for x in noeud.get("sections") or []}

    def appel(n: dict, prof: int, retour):
        p = par_id.get(n.get("id"))
        if not p:
            return
        etage = "pratique" if n.get("type") == "pratique" else "approfondissement"
        if n.get("renvoi") or p.get("id") in vus:
            out.append({"k": "renvoi", "p": p, "etage": etage, "prof": prof})
            return
        vus.add(p.get("id"))
        secs = [s for s in p.get("sections") or [] if _a_imprimer(s)]
        out.append({"k": "debut", "p": p, "etage": etage, "prof": prof, "retour": retour})
        ap = appels_de(n)
        for s in secs:
            out.append({"k": "section", "p": p, "s": s, "etage": etage, "prof": prof})
            for a in ap.get(s.get("id")) or []:
                appel(a, prof + 1, retour)
        if prof == 1:                                  # un seul retour au fil, à la fin de l'appel le plus extérieur
            out.append({"k": "fin", "p": p, "etage": etage, "prof": prof, "retour": retour})

    for fp in g["fil"]:
        p = par_id.get(fp["id"])
        if not p:
            continue
        vus.add(p.get("id"))
        secs = [s for s in p.get("sections") or [] if _a_imprimer(s)]
        if not secs:
            continue
        out.append({"k": "partie", "p": p, "etage": "vue"})
        ap = appels_de(fp)
        for s in secs:
            out.append({"k": "section", "p": p, "s": s, "etage": "vue", "prof": 0})
            for a in ap.get(s.get("id")) or []:
                appel(a, 1, suivante.get((p["id"], s["id"])))
    reste = [p for p in parties if p.get("id") not in vus and any(_a_imprimer(s) for s in p.get("sections") or [])]
    for p in reste:
        etage = "pratique" if p.get("type") == "exercice" else "approfondissement"
        out.append({"k": "partie", "p": p, "etage": etage, "hors": True})
        out += [{"k": "section", "p": p, "s": s, "etage": etage, "prof": 0} for s in p.get("sections") or [] if _a_imprimer(s)]
    return out


def _ancre_p(p: dict) -> str:
    return "p-" + re.sub(r"[^\w-]", "_", str(p.get("id")))


def _ancre_s(p: dict, s: dict) -> str:
    return "s-" + re.sub(r"[^\w-]", "_", f"{p.get('id')}-{s.get('id')}")


def _rep(x: dict) -> str:
    return x.get("repere") or x.get("nom") or ""


_FORMES = {"vue": '<circle cx="6" cy="6" r="5"/>',
           "pratique": '<rect x="1.2" y="1.2" width="9.6" height="9.6" rx="2.6"/>',
           "approfondissement": '<rect x="1.9" y="1.9" width="8.2" height="8.2" rx="2" transform="rotate(45 6 6)"/>'}


def _marque(etage: str, taille: float = 3.2) -> str:
    """Marque de l'étage (rond, carré arrondi, losange arrondi, comme les pastilles du lecteur)."""
    return (f'<svg class="marque m-{etage}" viewBox="0 0 12 12" style="width:{taille}mm;height:{taille}mm">'
            f'{_FORMES.get(etage, _FORMES["vue"])}</svg>')


def _riche(t, langue: str) -> str:
    """Texte d'une fiche d'exercice : formules ``$…$`` / ``$$…$$`` gardées pour MathJax, balises simples gardées,
    valeurs calculées ``{=…}`` (tirées au hasard en ligne) remplacées par « … »."""
    t = re.sub(r"\{=[^{}]*(?:\{[^{}]*\}[^{}]*)*\}", "…", str(t or ""))
    out = []
    for m in re.split(r"(\$\$.+?\$\$|\$.+?\$)", t, flags=re.S):
        if m.startswith("$$") and m.endswith("$$") and len(m) > 4:
            out.append("\\[" + html.escape(m[2:-2]) + "\\]")
        elif m.startswith("$") and m.endswith("$") and len(m) > 2:
            out.append("\\(" + html.escape(m[1:-1]) + "\\)")
        else:
            x = _e(m, langue)
            x = re.sub(r"&lt;(/?)(b|i|u|em|strong|sub|sup)&gt;", r"<\1\2>", x)
            out.append(re.sub(r"&lt;br\s*/?&gt;", "<br>", x))
    return "".join(out)


def _exercice(s: dict, langue: str) -> tuple[str, bool]:
    """Énoncé imprimable d'un exercice ExoForge (``impression`` posé à la construction) et son espace de réponse ;
    renvoie ``(html, formules)``."""
    ex = s.get("exercice") or {}
    im = ex.get("impression") or {}
    base = ex.get("base") or ""
    out, n_q = ['<div class="exo">'], 0
    r = im.get("enonce") or {}
    if r:
        out.append(f'<div class="exo-enonce"><div class="exo-titre">{_riche(r.get("titre") or "Énoncé", langue)}</div>')
        for k in r.get("ordre") or ["texte", "image", "formules", "tableau"]:
            if k == "texte" and r.get("texte"):
                out.append(f'<p>{_riche(r["texte"], langue)}</p>')
            elif k == "image" and r.get("image"):
                out.append(f'<img class="exo-img" src="{html.escape(base + r["image"])}" alt="">')
            elif k == "formules" and r.get("formules"):
                out += [f'<div class="df">\\[{html.escape(f)}\\]</div>' for f in r["formules"]]
            elif k == "tableau" and r.get("tableau"):
                T = r["tableau"]
                t = "<tr>" + "".join(f"<th>{_riche(x, langue)}</th>" for x in T.get("entetes") or []) + "</tr>"
                t += "".join("<tr>" + "".join(f"<td>{_riche(c, langue)}</td>" for c in l) + "</tr>" for l in T.get("lignes") or [])
                out.append(f"<table>{t}</table>")
        out.append("</div>")
    qs = im.get("questions") or []
    if qs:
        out.append('<ol class="exo-questions">')
        for q in qs:
            n_q += 1
            fois = f' <span class="exo-fois">(×{q["fois"]})</span>' if q.get("fois", 1) > 1 else ""
            t = f'<b>{_riche(q.get("titre"), langue)}</b>{fois}'
            if q.get("enonce"):
                t += f'<br>{_riche(q["enonce"], langue)}'
            if q.get("options"):
                t += '<ul class="exo-options">' + "".join(f"<li>{chr(97 + k)}) {_riche(o, langue)}</li>"
                                                         for k, o in enumerate(q["options"])) + "</ul>"
            out.append(f"<li>{t}</li>")
        out.append("</ol>")
    if im.get("variantes"):
        out.append('<p class="exo-note">Les valeurs « … » sont tirées au hasard dans l\'exercice en ligne, et certaines '
                   'questions dépendent des choix faits en ligne : l\'énoncé ci-dessus suit le premier choix proposé.</p>')
    if not r and not qs:
        out.append('<p class="exo-note">Exercice à faire dans la capsule en ligne.</p>')
    hauteur = max(50, min(150, 22 * max(n_q, 2)))
    out.append(f'<div class="exo-reponse" style="height:{hauteur}mm"><span>Brouillon et réponses</span></div></div>')
    h = "".join(out)
    return h, ("\\(" in h or "\\[" in h)




def page(donnees: dict, langue: str | None = None, contenu=("texte",), notes: str = "aucune") -> tuple[str, bool]:
    """Écrit la page imprimable (HTML) d'une capsule à partir des données du lecteur ; renvoie ``(html, formules)``."""
    L = donnees.get("langues") or {}
    src = L.get("source") or "fr"
    langue = langue if langue in [src] + list(L.get("autres") or []) else src
    hab = dict(donnees.get("habillage") or {})
    hab.update(((hab.get("tr") or {}).get(langue)) or {})          # titre du cours, mentions… dans la langue
    _LIENS_LANGUE.clear()
    _LIENS_LANGUE.update(((donnees.get("liens_tr") or {}).get(langue)) or {})
    couleurs = hab.get("couleurs") or {}
    principal = couleurs.get("navy") or "#14213D"
    E = donnees.get("etages") or {}
    ev, evc = E.get("etage_vue") or principal, E.get("etage_vue_clair") or "#D3DDEC"
    ep, epc = E.get("etage_pratique") or "#B26B00", E.get("etage_pratique_clair") or "#F6E7CF"
    ea, eac = E.get("etage_approfondissement") or "#5B7DB1", E.get("etage_approfondissement_clair") or "#E3EAF5"
    titre = _tr(donnees, "titre", langue, src) or "Capsule"
    formules = "diapo" in contenu and any(b.get("k") == "f" or b.get("m") for p in donnees["parties"] for s in p["sections"]
                                          for q in s["pas"] for b in q.get("diapo") or [])
    corps = []
    # couverture
    c = ['<section class="couverture">']
    if hab.get("logo"):
        c.append(f'<img class="logo" src="{html.escape(hab["logo"])}" alt="">')
    c.append(f"<h1>{_e(titre, langue)}</h1>")
    for k in ("cours", "ligne", "enseignant"):
        if hab.get(k):
            c.append(f'<p class="{k}">{_e(hab[k], langue)}</p>')
    if hab.get("mentions"):
        c.append(f'<p class="mentions">{_e(hab["mentions"], langue)}</p>')
    if hab.get("licence"):
        c.append(f'<p class="mentions">{_e(hab["licence"], langue)}</p>')
    c.append("</section>")
    corps.append("".join(c))
    en = not langue.startswith("fr")
    noms_e = ETAGES_EN if en else ETAGES
    M = {"plan": "Contents" if en else "Plan", "passer": "Skip to" if en else "Passer à",
         "retour": "Back to the overview:" if en else "Retour à la vue d'ensemble :",
         "fin": "end of the chapter" if en else "fin du chapitre", "voir": "see" if en else "voir",
         "hors": "Not in any reading path" if en else "Hors des parcours",
         "legende": ("Follow the circles for the overview; the links at the start of each practice or further-reading "
                     "block skip it.") if en else
                    ("Suivez les ronds pour la Vue d'ensemble ; au début de chaque pratique ou approfondissement, un lien "
                     "permet de le passer.")}
    elements = deroule(donnees, langue, src)
    par_id = {p.get("id"): p for p in donnees["parties"]}

    def lien_retour(r) -> str:
        if not r:
            return f'<span>{M["fin"]}</span>'
        pp = par_id.get(r[0]) or {}
        ss = next((x for x in pp.get("sections") or [] if x.get("id") == r[1]), {})
        return (f'<a href="#{_ancre_s(pp, ss)}">{_e(_rep(ss))} {_e(_tr(ss, "titre", langue, src), langue)}</a>')

    # plan (table des matières) : ordre immersif, liens internes, pas de numéros de page
    t = [f'<section class="plan"><h1>{M["plan"]}</h1><p class="legende">'
         + " ".join(f'{_marque(k)} {noms_e[k]}' for k in ("vue", "pratique", "approfondissement"))
         + f'</p><p class="legende">{M["legende"]}</p>']
    for el in elements:
        p, k = el["p"], el["k"]
        if k == "partie":
            hors = f'<span class="hors">{M["hors"]}</span> ' if el.get("hors") else ""
            t.append(f'<div class="tp">{hors}<a href="#{_ancre_p(p)}">{_e(_rep(p))} · {_e(_tr(p, "titre", langue, src), langue)}</a></div>')
        elif k == "section" and el["etage"] == "vue" and not el.get("prof"):
            t.append(f'<div class="ts">{_marque("vue", 2.6)} <a href="#{_ancre_s(p, el["s"])}">{_e(_rep(el["s"]))} '
                     f'{_e(_tr(el["s"], "titre", langue, src), langue)}</a></div>')
        elif k == "section" and el.get("prof") == 0:
            t.append(f'<div class="ts">{_marque(el["etage"], 2.6)} <a href="#{_ancre_s(p, el["s"])}">{_e(_rep(el["s"]))} '
                     f'{_e(_tr(el["s"], "titre", langue, src), langue)}</a></div>')
        elif k in ("debut", "renvoi"):
            ret = f' <span class="tr">({M["voir"]} plus haut)</span>' if k == "renvoi" else ""
            t.append(f'<div class="ta" style="margin-left:{6 + 5 * el["prof"]}mm">{_marque(el["etage"], 2.6)} '
                     f'<a href="#{_ancre_p(p)}">{_e(_rep(p))} {_e(_tr(p, "titre", langue, src), langue)}</a>{ret}</div>')
    t.append("</section>")
    corps.append("".join(t))

    for el in elements:
        p, k, etage = el["p"], el["k"], el["etage"]
        if k == "partie":
            hors = f' <span class="annexe">{M["hors"]}</span>' if el.get("hors") else ""
            corps.append(f'<h1 class="partie" id="{_ancre_p(p)}">{_e(_rep(p))} — {_e(_tr(p, "titre", langue, src), langue)}'
                         f'{hors}</h1>')
            continue
        if k == "renvoi":
            corps.append(f'<p class="renvoi e-{etage}">{_marque(etage)} {noms_e[etage]} {_e(_rep(p))} : {M["voir"]} '
                         f'<a href="#{_ancre_p(p)}">{_e(_tr(p, "titre", langue, src), langue)}</a></p>')
            continue
        if k == "debut":
            corps.append(f'<div class="bandeau e-{etage}" id="{_ancre_p(p)}">{_marque(etage, 4)} <b>{noms_e[etage]} '
                         f'{_e(_rep(p))}</b> — {_e(_tr(p, "titre", langue, src), langue)}'
                         f'<span class="passer">{M["passer"]} {lien_retour(el.get("retour"))} →</span></div>')
            continue
        if k == "fin":
            corps.append(f'<div class="retour e-{etage}">↩ {M["retour"]} {lien_retour(el.get("retour"))}</div>')
            continue
        s = el["s"]
        cls = f"sec e-{etage}" + (" app" if el.get("prof") or etage != "vue" else "")
        corps.append(f'<div class="{cls}"><h2 id="{_ancre_s(p, s)}">{_marque(etage)} <span class="rep">{_e(_rep(s))}</span> '
                     f'{_e(_tr(s, "titre", langue, src), langue)}<span class="etage">{noms_e[etage]}</span></h2>')
        obj = _tr(s, "objectif", langue, src)
        if obj:
            corps.append(f'<p class="objectif">{_e(obj, langue)}</p>')
        if s.get("exercice"):
            h, f = _exercice(s, langue)
            formules = formules or f
            corps.append(h + "</div>")
            continue
        for q in s["pas"]:
            bloc = []
            im = _image_finale(q, langue)
            if im:
                bloc.append(f'<div class="scene"><img class="diapo" src="{html.escape(im)}" alt="">'
                            + _incrustes(q, donnees.get("ecran") or {}) + _liens_image(im, donnees) + '</div>')
            if "diapo" in contenu and q.get("diapo"):
                bloc.append(f'<div class="texte-diapo">{_diapo(q, langue, src)}</div>')
            if "texte" in contenu:
                tx = _texte_dit(q, langue, src)
                if tx:
                    bloc.append(f'<p class="dit">{_e(tx, langue)}</p>')
            if not bloc:
                continue
            if notes == "marge":
                corps.append(f'<div class="pas marge"><div>{"".join(bloc)}</div><div class="lignes"></div></div>')
            elif notes == "dessous":
                corps.append(f'<div class="pas">{"".join(bloc)}<div class="lignes dessous"></div></div>')
            else:
                corps.append(f'<div class="pas">{"".join(bloc)}</div>')
        corps.append("</div>")
    pied = hab.get("pied") or titre
    css_str = lambda t: '"' + str(t).replace("\\", "\\\\").replace('"', '\\"') + '"'
    police = f'"{hab["police_texte"]}", ' if hab.get("police_texte") else ""
    police_t = f'"{hab["police_titres"]}", ' if hab.get("police_titres") else police
    style = f"""
@page {{ size: A4; margin: 16mm 15mm 18mm;
  @bottom-left {{ content: {css_str(pied)}; font: 8pt {police}Verdana, sans-serif; color: #666; }}
  @bottom-right {{ content: counter(page) " / " counter(pages); font: 8pt {police}Verdana, sans-serif; color: #666; }} }}
@page :first {{ @bottom-left {{ content: none; }} @bottom-right {{ content: none; }} }}
* {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ font-family: {police}Verdana, Arial, sans-serif; font-size: 10.5pt; line-height: 1.5; color: #1d1d1d; margin: 0; }}
h1, h2 {{ font-family: {police_t}Verdana, Arial, sans-serif; color: {principal}; }}
.couverture {{ height: 255mm; display: flex; flex-direction: column; justify-content: center; align-items: center;
  text-align: center; gap: 4mm; break-after: page; }}
.couverture .logo {{ max-height: 30mm; max-width: 80mm; margin-bottom: 8mm; }}
.couverture h1 {{ font-size: 26pt; margin: 0; }}
.couverture .cours {{ font-size: 14pt; margin: 0; }}
.couverture .ligne, .couverture .enseignant {{ font-size: 12pt; margin: 0; color: #333; }}
.couverture .mentions {{ font-size: 9pt; color: #555; margin: 0; }}
h1.partie {{ break-before: page; font-size: 17pt; border-bottom: 2px solid {ev}; padding-bottom: 2mm; }}
h1.partie .annexe {{ font-size: 10pt; color: #666; font-weight: normal; }}
h2 {{ font-size: 13pt; margin: 6mm 0 2mm; break-after: avoid; display: flex; align-items: center; gap: 2mm; }}
h2 .etage {{ margin-left: auto; font-size: 8pt; font-weight: normal; color: #666; text-transform: uppercase; letter-spacing: .05em; }}
svg.marque {{ flex: none; vertical-align: -0.4mm; }}
.m-vue {{ fill: {ev}; }} .m-pratique {{ fill: {ep}; }} .m-approfondissement {{ fill: {ea}; }}
.sec.app {{ padding-left: 4mm; }}
.sec.e-pratique {{ border-left: 2.5mm solid {epc}; }}
.sec.e-approfondissement {{ border-left: 2.5mm solid {eac}; }}
.sec.e-pratique h2 {{ color: {ep}; }} .sec.e-approfondissement h2 {{ color: {ea}; }}
.bandeau {{ margin: 8mm 0 2mm; padding: 2mm 3mm; border-radius: 2mm; font-size: 10pt; break-after: avoid;
  display: flex; align-items: center; gap: 2mm; flex-wrap: wrap; }}
.bandeau.e-pratique {{ background: {epc}; }} .bandeau.e-approfondissement {{ background: {eac}; }}
.bandeau .passer {{ margin-left: auto; font-size: 9pt; }}
.retour {{ margin: 2mm 0 8mm; padding: 1.5mm 3mm; font-size: 9pt; border-radius: 2mm; background: {evc}; }}
.renvoi {{ font-size: 9.5pt; color: #444; margin: 2mm 0 4mm 4mm; }}
.plan {{ break-after: page; }}
.plan h1 {{ font-size: 20pt; margin: 0 0 3mm; }}
.plan .legende {{ font-size: 9pt; color: #444; margin: 0 0 2mm; }}
.plan .tp {{ font-weight: bold; color: {ev}; margin: 4mm 0 1mm; font-size: 11.5pt; }}
.plan .ts {{ margin: 0.6mm 0 0.6mm 3mm; }}
.plan .ta {{ font-size: 9.5pt; margin-top: 0.4mm; margin-bottom: 0.4mm; color: #333; }}
.plan .hors {{ font-size: 8.5pt; font-weight: normal; color: #666; }}
.plan a, .bandeau a, .retour a, .renvoi a {{ text-decoration: none; }}
.objectif {{ color: #444; margin: 0 0 4mm; }}
.exo {{ margin: 2mm 0 6mm; }}
.exo-enonce {{ border: 1px solid #d8d8d8; border-radius: 2mm; padding: 2mm 4mm; break-inside: avoid; }}
.exo-titre {{ font-weight: bold; margin-bottom: 1mm; }}
.exo-img {{ max-width: 70%; max-height: 60mm; display: block; margin: 2mm auto; }}
.exo table, .exo td, .exo th {{ border: 1px solid #ccc; padding: 0.5mm 2mm; font-size: 9pt; }}
.exo-questions {{ margin: 3mm 0; padding-left: 6mm; }}
.exo-questions li {{ margin: 0 0 2mm; break-inside: avoid; }}
.exo-options {{ list-style: none; padding: 0; margin: 1mm 0 0; display: flex; flex-wrap: wrap; gap: 0.5mm 7mm; }}
.exo-fois {{ color: #666; font-weight: normal; }}
.exo-note {{ font-size: 8.5pt; color: #555; font-style: italic; }}
.exo-reponse {{ position: relative; border: 1px solid #bbb; border-radius: 2mm; break-inside: avoid;
  background-image: linear-gradient(#e4e4e4 1px, transparent 1px), linear-gradient(90deg, #e4e4e4 1px, transparent 1px);
  background-size: 5mm 5mm; }}
.exo-reponse span {{ position: absolute; top: 1mm; left: 2mm; font-size: 7.5pt; color: #888; background: #fff; padding: 0 1mm; }}
.pas {{ break-inside: avoid; margin: 0 0 7mm; }}
.pas img.diapo {{ width: 100%; border: 1px solid #d8d8d8; display: block; }}
.pas .scene {{ position: relative; }}
.pas .scene img.incruste {{ position: absolute; display: block; }}
.pas .scene a.lien-img {{ position: absolute; display: block; }}
.marge {{ display: grid; grid-template-columns: 64% 1fr; gap: 5mm; }}
.lignes {{ background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='10' preserveAspectRatio='none'%3E%3Cline x1='0' y1='9.7' x2='10' y2='9.7' stroke='%23999999' stroke-width='0.8' vector-effect='non-scaling-stroke'/%3E%3C/svg%3E");
  background-size: 100% 7.5mm; background-repeat: repeat-y; min-height: 40mm; }}
.lignes.dessous {{ height: 45mm; margin-top: 2mm; }}
.dit {{ margin: 2mm 0 0; }}
.texte-diapo {{ margin: 2mm 0 0; padding: 1mm 3mm; border-left: 3px solid #d0d7e3; }}
.texte-diapo .dt {{ font-weight: bold; }}
.texte-diapo table {{ border-collapse: collapse; margin: 1mm 0; }}
.texte-diapo td {{ border: 1px solid #ccc; padding: 0.5mm 2mm; }}
a {{ color: inherit; }}
"""
    tete = [f'<!DOCTYPE html><html lang="{html.escape(langue)}"><head><meta charset="utf-8"><title>{_e(titre, langue)}</title>']
    if hab.get("polices_url"):
        tete.append(f'<link rel="stylesheet" href="{html.escape(hab["polices_url"])}">')
    tete.append(f"<style>{style}</style>")
    if formules:
        macros = json.dumps(donnees.get("latex_macros") or {}, ensure_ascii=False).replace("</", "<\\/")
        coul = json.dumps(donnees.get("latex_couleurs") or {}).replace("</", "<\\/")
        tete.append("""<script>window.MathJax = { tex: { packages: { "[+]": ["ams", "color"] }, macros: %s },
  svg: { fontCache: "global" }, startup: { typeset: false, ready() { MathJax.startup.defaultReady();
    const c = %s; const defs = Object.entries(c).map(([n, h]) => `\\\\definecolor{${n}}{RGB}{${parseInt(h.slice(1, 3), 16)},${parseInt(h.slice(3, 5), 16)},${parseInt(h.slice(5, 7), 16)}}`).join("");
    MathJax.startup.promise.then(() => { if (defs) MathJax.tex2svg(defs); return MathJax.typesetPromise(); }); } } };</script>
<script src="lecteur/mathjax.js"></script>""" % (macros, coul))
    tete.append("</head><body>")
    return "".join(tete) + "\n".join(corps) + "</body></html>", formules


def navigateur() -> str | None:
    """Edge ou Chrome (ou Chromium) installé, pour imprimer sans fenêtre ; variable ``FORGE_NAVIGATEUR`` d'abord."""
    if os.environ.get("FORGE_NAVIGATEUR") and Path(os.environ["FORGE_NAVIGATEUR"]).is_file():
        return os.environ["FORGE_NAVIGATEUR"]
    cands = []
    if sys.platform == "win32":
        for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"), os.environ.get("LOCALAPPDATA")):
            if base:
                cands += [Path(base) / "Microsoft/Edge/Application/msedge.exe", Path(base) / "Google/Chrome/Application/chrome.exe"]
    for c in cands:
        if c.is_file():
            return str(c)
    for nom in ("msedge", "microsoft-edge", "google-chrome", "chrome", "chromium", "chromium-browser"):
        w = shutil.which(nom)
        if w:
            return w
    return None


def imprimer(page_html: Path, pdf: Path, journal=print, attente_ms: int = 20000) -> bool:
    """Imprime la page en PDF avec Edge ou Chrome sans fenêtre ; renvoie vrai si le PDF est écrit."""
    nav = navigateur()
    if not nav:
        journal(f"  PDF : ni Edge ni Chrome trouvé ; ouvrir {page_html.name} et l'imprimer en PDF (Ctrl+P)")
        return False
    if pdf.exists():
        pdf.unlink()
    cmd = [nav, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--hide-scrollbars",
           f"--virtual-time-budget={attente_ms}", "--run-all-compositor-stages-before-draw",
           f"--print-to-pdf={pdf}", page_html.resolve().as_uri()]
    if sys.platform != "win32":
        cmd.insert(1, "--no-sandbox")
    try:
        subprocess.run(cmd, capture_output=True, timeout=180)
    except (OSError, subprocess.TimeoutExpired) as exc:
        journal(f"  PDF : l'impression a échoué ({type(exc).__name__}) ; ouvrir {page_html.name} et l'imprimer en PDF")
        return False
    if pdf.is_file() and pdf.stat().st_size > 1000:
        return True
    journal(f"  PDF : le navigateur n'a rien écrit ; ouvrir {page_html.name} et l'imprimer en PDF (Ctrl+P)")
    return False


def ecrire(donnees: dict, sortie: Path, nom: str, langue: str | None = None, contenu=("texte",), notes: str = "aucune",
           journal=print, dossier: str = "") -> Path | None:
    """Écrit ``<sortie>/imprimer.html`` puis ``<sortie>/<dossier>/<nom>.pdf`` ; renvoie le chemin du PDF, ou ``None``."""
    sortie = Path(sortie)
    texte, _ = page(donnees, langue, contenu, notes)
    p = sortie / "imprimer.html"
    p.write_text(texte, encoding="utf-8")
    (sortie / dossier).mkdir(parents=True, exist_ok=True)
    pdf = sortie / dossier / f"{nom}.pdf"
    if imprimer(p, pdf, journal):
        journal(f"  PDF : {pdf} ({pdf.stat().st_size / 1e6:.1f} Mo)")
        return pdf
    return None


# --------------------------------------------------------------------------- versions du PDF d'une capsule
#
# Un PDF se fait à partir du lecteur construit (``<sortie>/lecteur.json``), sans refaire la capsule. Chaque réglage
# (langue, contenu, notes) donne sa propre version, au nom explicite, dans ``<sortie>/pdf/``. Les versions faites sont
# notées dans ``_pdf.yaml`` du dossier de la capsule (hors empreinte) ; celles cochées « dans le paquet » (une par
# langue au plus) sont refaites à chaque construction, jointes aux paquets SCORM et ouvertes par le bouton PDF du
# lecteur dans la langue des sous-titres.

CONTENU_PDF = {"diapos": (), "texte": ("texte",), "diapo": ("diapo",), "texte,diapo": ("texte", "diapo")}
NOMS_CONTENU = {"diapos": "diapos", "texte": "texte", "diapo": "diapo", "texte,diapo": "texte-diapo"}


def norme(v: dict, src: str) -> dict:
    """Version complétée et contrôlée : ``{langue, contenu, notes, paquet}``."""
    contenu = v.get("contenu") or "texte"
    if contenu not in CONTENU_PDF:
        raise ValueError(f"contenu du PDF « {contenu} » inconnu (diapos, texte, diapo, texte,diapo)")
    notes = v.get("notes") or "aucune"
    if notes not in NOTES:
        raise ValueError(f"place des notes « {notes} » inconnue (aucune, marge, dessous)")
    return {"langue": v.get("langue") or src, "contenu": contenu, "notes": notes, "paquet": bool(v.get("paquet"))}


def cle(v: dict) -> str:
    return f"{v['langue']}_{NOMS_CONTENU[v['contenu']]}" + ("" if v["notes"] == "aucune" else f"_{v['notes']}")


def fichier(v: dict, nom: str) -> str:
    """Chemin de la version, relatif au dossier du lecteur construit."""
    return f"pdf/{nom}_{cle(v)}.pdf"


def lire_versions(dossier: Path, src: str) -> list[dict]:
    import yaml
    f = Path(dossier) / "_pdf.yaml"
    if not f.is_file():
        return []
    out = []
    for v in (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("versions") or []:
        try:
            out.append(norme(v, src))
        except ValueError:
            continue
    return out


def ecrire_versions(dossier: Path, versions: list[dict]) -> None:
    import yaml
    f = Path(dossier) / "_pdf.yaml"
    entete = "# Versions du PDF de la capsule (capsuleforge pdf, carte « 6. PDF » de l'atelier)\n"
    f.write_text(entete + yaml.safe_dump({"versions": versions}, allow_unicode=True, sort_keys=False), encoding="utf-8")


def noter_version(dossier: Path, v: dict, src: str, paquet: bool | None = None) -> list[dict]:
    """Ajoute ou met à jour une version ; ``paquet`` vrai la met dans le paquet (et en retire l'autre de sa langue)."""
    vs = [x for x in lire_versions(dossier, src) if cle(x) != cle(v)]
    v = dict(v, paquet=bool(v.get("paquet")) if paquet is None else paquet)
    if v["paquet"]:
        for x in vs:
            if x["langue"] == v["langue"]:
                x["paquet"] = False
    vs.append(v)
    vs.sort(key=lambda x: (x["langue"], cle(x)))
    ecrire_versions(dossier, vs)
    return vs


def empreinte_lecteur(sortie: Path) -> str | None:
    """Empreinte de ce que montre le lecteur construit : ``lecteur.json`` et ses images (nom et taille).

    Un PDF est périmé si le lecteur dont il vient a changé de contenu ; une reconstruction à l'identique ne le
    périme pas (la date des fichiers n'entre pas en compte)."""
    import hashlib
    sortie = Path(sortie)
    j = sortie / "lecteur.json"
    if not j.is_file():
        return None
    h = hashlib.sha256(j.read_bytes())
    im = sortie / "images"
    if im.is_dir():
        for f in sorted(im.rglob("*")):
            if f.is_file():
                h.update(f"{f.relative_to(im).as_posix()}:{f.stat().st_size}\n".encode())
    return h.hexdigest()[:16]


def origine(pdf: Path) -> Path:
    """Fichier qui note de quel lecteur vient un PDF (``<pdf>.json`` : ``{"lecteur": empreinte}``)."""
    return Path(pdf).with_suffix(".json")


def perime(pdf: Path) -> bool:
    """Le PDF vient-il d'un lecteur dont le contenu a changé depuis ? (sans fichier d'origine : comparaison des dates)."""
    import json
    pdf = Path(pdf)
    sortie = pdf.parent.parent
    o = origine(pdf)
    if o.is_file():
        try:
            return json.loads(o.read_text(encoding="utf-8")).get("lecteur") != empreinte_lecteur(sortie)
        except (OSError, ValueError):
            pass
    i = sortie / "index.html"
    return i.is_file() and i.stat().st_mtime > pdf.stat().st_mtime + 1


def faire(donnees: dict, sortie: Path, nom: str, v: dict, journal=print) -> Path | None:
    """Fait la version ``v`` du PDF à partir des données du lecteur ; renvoie son chemin, ou ``None``.
    Note à côté l'empreinte du lecteur dont il vient (``perime``)."""
    import json
    f = fichier(v, nom)
    pdf = ecrire(donnees, sortie, Path(f).stem, v["langue"], CONTENU_PDF[v["contenu"]], v["notes"], journal, dossier="pdf")
    if pdf:
        origine(pdf).write_text(json.dumps({"lecteur": empreinte_lecteur(sortie)}), encoding="utf-8")
    return pdf
