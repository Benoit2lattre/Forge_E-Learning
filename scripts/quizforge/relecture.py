"""Fiche de relecture d'une banque QuizForge : une page HTML, une carte par question, formules affichées.

Les questions sont rangées par section (étiquette ``mxx-syy``) ; chaque carte montre le titre, l'objectif, le placement
(capsule + banque ou banque seule), les étiquettes libres et l'onglet et la ligne du classeur (où corriger). Le type
n'est pas répété : l'onglet le dit. MathJax (celui d'ExoForge) est embarqué si une question contient une formule
``\\( … \\)`` : la page s'ouvre hors ligne.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

import etiquettes as E

MATHJAX = Path(__file__).resolve().parents[1] / "exoforge" / "moteur" / "vendor" / "mathjax-tex-svg-full.js"
NB = " "

CSS = """
body{font-family:system-ui,sans-serif;max-width:900px;margin:24px auto;padding:0 16px;color:#1f2d2b;background:#f4f1ea;line-height:1.5}
h1{font-size:1.4em} h2{margin-top:32px;font-size:1.1em;color:#2b4f4a;border-bottom:2px solid #2b4f4a}
.carte{background:#fff;border:1px solid #cfc8b8;border-left:6px solid #a8c4d6;border-radius:8px;padding:12px 16px;margin:14px 0;break-inside:avoid}
.carte.cap{border-left-color:#2b4f4a}
header{display:flex;gap:14px;flex-wrap:wrap;font-size:.85em;color:#555;margin-bottom:6px} header b{color:#1f2d2b}
.ou{font-weight:600;color:#2b4f4a} .src{margin-left:auto;color:#888}
.enonce{font-weight:600;font-size:1.05em} .choix{list-style:none;padding:0}
.choix li{padding:6px 8px;margin:4px 0;border-radius:6px} .ok{background:#e3efe6} .ko{background:#f6e7e2}
.mark{display:inline-block;min-width:1.6em;font-weight:700}
.code{font-size:.8em;background:#ede4cc;color:#6b5418;border-radius:4px;padding:1px 6px;margin-left:6px}
.fb{font-size:.92em;color:#333;margin:4px 0 0 1.6em} p.fb{margin-left:0} .gen{background:#eef3f5;padding:6px 8px;border-radius:6px;font-size:.95em}
.lib{background:#e4edf2;border-radius:4px;padding:0 6px}.img img{max-width:100%;max-height:340px;display:block;margin:4px 0}.mal{background:#f3c9b8;color:#7a2d0f;border-radius:4px;padding:0 6px}"""


def _t(s) -> str:
    """Texte échappé, typographie française (espace insécable avant ; : ! ? » et après «) ; formules laissées à MathJax."""
    s = re.sub(r"[   ]+([;:!?»])", NB + r"\1", str(s if s is not None else ""))
    s = re.sub(r"«[   ]*", "«" + NB, s)
    return html.escape(s, quote=False)


def _nombre(x) -> str:
    """Nombre à la française : 3 et non 3.0, virgule décimale."""
    return ("%g" % x).replace(".", ",") if isinstance(x, (int, float)) and not isinstance(x, bool) else _t(x)


def _ordre(q):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", str(q.get("titre", "")))]


def _image(q, dossier) -> str:
    """Balise ``<img>`` de l'image de la question, embarquée (data:), ou un avertissement si elle manque."""
    if not q.get("image"):
        return ""
    f = Path(q["_image_src"]) if q.get("_image_src") else (Path(dossier) / q["image"] if dossier else None)
    if not f or not f.is_file():
        return f"<p class='mal'>Image introuvable{NB}: {_t(q['image'])}</p>"
    import base64, mimetypes
    mime = mimetypes.guess_type(f.name)[0] or "image/png"
    return f"<p class='img'><img alt='Figure de la question' src='data:{mime};base64,{base64.b64encode(f.read_bytes()).decode()}'></p>"


def _corps(q, dossier=None) -> list:
    c = [f"<p class='enonce'>{_t(q.get('question'))}</p>", _image(q, dossier)]
    if q["type"] == "vf":
        c.append(f"<p class='cle'>Réponse{NB}: <b>{'Vrai' if q.get('reponse') else 'Faux'}</b></p>")
        for k, nom in (("feedback_juste", "Si juste"), ("feedback_faux", "Si faux")):
            if q.get(k):
                c.append(f"<p class='fb'><i>{nom}{NB}:</i> {_t(q[k])}</p>")
    elif q["type"] == "qcm":
        li = []
        for ch in q.get("choix") or []:
            ok = ch.get("correct")
            code = f"<span class='code'>{_t(ch['erreur'])}</span>" if ch.get("erreur") else ""
            fb = f"<div class='fb'>{_t(ch['feedback'])}</div>" if ch.get("feedback") else ""
            li.append(f"<li class='{'ok' if ok else 'ko'}'><span class='mark'>{'✓' if ok else '✗'}</span> {_t(ch.get('texte'))} {code}{fb}</li>")
        c.append("<ul class='choix'>" + "".join(li) + "</ul>")
    elif q["type"] == "numerique":
        tol = f" ± {_nombre(q['tolerance'])}" if q.get("tolerance") else ""
        c.append(f"<p class='cle'>Réponse{NB}: <b>{_nombre(q.get('valeur'))}</b>{tol} {_t(q.get('unite') or '')}</p>")
        if q.get("feedback_juste"):
            c.append(f"<p class='fb'><i>Si juste{NB}:</i> {_t(q['feedback_juste'])}</p>")
        li = [f"<li class='ko'><span class='mark'>{_nombre(e.get('valeur'))}</span> "
              + (f"<span class='code'>{_t(e['code'])}</span>" if e.get("code") else "")
              + f"<div class='fb'>{_t(e.get('feedback'))}</div></li>" for e in q.get("erreurs") or []]
        if li:
            c.append("<ul class='choix'>" + "".join(li) + "</ul>")
        if q.get("feedback_faux"):
            c.append(f"<p class='fb'><i>Autre réponse fausse{NB}:</i> {_t(q['feedback_faux'])}</p>")
        for i in q.get("indices") or []:
            c.append(f"<p class='fb'><i>Indice{NB}:</i> {_t(i)}</p>")
    else:                                    # autres types : l'énoncé et la rétroaction suffisent pour relire le texte
        c.append(f"<p class='fb'><i>Type {_t(q['type'])}{NB}: réponses à relire dans le classeur.</i></p>")
    if q.get("feedback"):
        c.append(f"<p class='gen'><i>Rétroaction générale{NB}:</i> {_t(q['feedback'])}</p>")
    return c


def ecrire(qs: list, chemin: Path, titre: str, automatiques=(), dossier=None) -> Path:
    """Écrit la fiche de relecture de ``qs`` dans ``chemin`` et le renvoie."""
    groupes: dict = {}
    for q in sorted(qs, key=_ordre):
        r = E.lire(q.get("tags"), automatiques)
        groupes.setdefault(r["section"] or "", []).append((q, r))
    cartes = []
    for sec in sorted(groupes, key=lambda s: (s == "", s)):
        cartes.append(f"<h2>{'Section ' + _t(sec) if sec else 'Sans section'}</h2>")
        for q, r in groupes[sec]:
            cap = sec and sec in r["capsules"]
            obj = ", ".join(E.objectif_lisible(o) for o in r["objectifs"]) or "?"
            libres = "".join(f"<span class='lib'>{_t(x)}</span>" for x in r["libres"] + r["seances"])
            mal = "".join(f"<span class='mal'>{_t(x)}</span>" for x in r["mal_ecrites"])
            src = str(q.get("source", "")).split("›", 1)[-1].strip()
            cartes.append(f"<section class='carte{' cap' if cap else ''}'><header><b>{_t(q.get('titre'))}</b>"
                          f"<span>objectif {_t(obj)}</span><span class='ou'>{'capsule + banque' if cap else 'banque seule'}</span>"
                          f"{libres}{mal}<span class='src'>{_t(src)}</span></header>{''.join(_corps(q, dossier))}</section>")
    formules = any("\\(" in str(v) or "\\[" in str(v) for q in qs for v in _textes(q))
    mj = ("<script>window.MathJax={tex:{packages:{'[+]':['ams']}},svg:{fontCache:'global'}};</script>"
          f"<script>{MATHJAX.read_text(encoding='utf-8')}</script>") if formules and MATHJAX.exists() else ""
    n_cap = sum(1 for g in groupes.values() for q, r in g if r["section"] and r["section"] in r["capsules"])
    page = (f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><title>Relecture — {_t(titre)}</title>"
            f"<style>{CSS}</style>{mj}</head><body><h1>Relecture de la banque {_t(titre)}</h1>"
            f"<p>{len(qs)} questions, dont {n_cap} pour les capsules. Liseré foncé{NB}: capsule + banque{NB}; liseré clair{NB}: "
            f"banque seule. À droite{NB}: l'onglet (le type de question) et la ligne du classeur, où corriger.</p>"
            + "".join(cartes) + "</body></html>")
    chemin.write_text(page, encoding="utf-8")
    return chemin


def _textes(q):
    yield from (q.get(k) for k in ("question", "feedback", "feedback_juste", "feedback_faux"))
    for c in q.get("choix") or []:
        yield c.get("texte"); yield c.get("feedback")
    for e in q.get("erreurs") or []:
        yield e.get("feedback")
    yield from q.get("indices") or []
