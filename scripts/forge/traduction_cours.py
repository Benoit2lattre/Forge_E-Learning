#!/usr/bin/env python3
"""Traduction d'un cours : ses textes propres et la table de ses liens, partagées par tous les outils.

Certains textes n'appartiennent ni à une capsule, ni à une question, ni à un exercice : le **titre du cours**, sa
description, ses objectifs, et les textes de ses éditions (mentions, pied de page, licence). Et une traduction change
les mots, jamais les **adresses** : un lien vers une page Wikipédia en français reste en français. La traduction d'un
cours (``data/cours/<cours>/traductions/<langue>.yaml``) réunit les deux, relue une fois, et chaque outil l'applique à
sa version traduite : couverture du PDF, accueil et crédits du lecteur, champ ``{cours}`` des diapositives traduites,
liens des capsules (volet « Texte », zones cliquables, PDF), des questions et des exercices.

Éléments du fichier (comme les autres fichiers de traduction de Forge) :

- ``cours/titre``, ``cours/description``, ``cours/objectifs/<i>`` ; ``edition/<texte>`` pour un texte d'édition ;
- ``lien/<n>`` : ``source`` = adresse d'origine, ``cible`` = adresse dans la langue (vide : la même), ``textes`` =
  les textes qui portent le lien et où (pour la relecture), ``proposition`` = la page équivalente que propose
  Wikipédia (lien entre langues de l'article ; une ancre ``#section`` n'est pas reprise).

    python scripts/forge/traduction_cours.py preparer mmc --langue en [--sans-wikipedia]
    python scripts/forge/traduction_cours.py montrer mmc --langue en

Licence : GPL v3.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI.parent / "commun"))
import chemins                    # noqa: E402

LIEN = re.compile(r"""href\s*=\s*["'](https?://[^"'\s<>]+|mailto:[^"'\s<>]+)["']""", re.I)


def _yaml():
    import yaml
    return yaml


def normal(t) -> str:
    return " ".join(str(t or "").split())


def fichier(dossier: Path, langue: str) -> Path:
    return Path(dossier) / "traductions" / f"{langue}.yaml"


def lire(dossier: Path, langue: str) -> dict:
    f = fichier(dossier, langue)
    return (_yaml().safe_load(f.read_text(encoding="utf-8")) or {}) if f.is_file() else {}


def ecrire(dossier: Path, langue: str, doc: dict, sauvegarde: bool = True) -> Path:
    f = fichier(dossier, langue)
    f.parent.mkdir(parents=True, exist_ok=True)
    tete = (f"# Traduction {doc.get('source', 'fr')} → {langue} du cours « {doc.get('cours', '')} » : ses textes et ses liens.\n"
            f"# Relire avec l'Atelier (écran Cours, « Traduire le cours ») ou :  python scripts/forge/traduire_cours.py "
            f"{doc.get('cours', '')} --langue {langue}\n")
    texte = tete + _yaml().dump(doc, allow_unicode=True, sort_keys=False, width=110)
    if f.is_file() and f.read_text(encoding="utf-8") == texte:
        return f                                         # rien ne change : fichier (et sa date) intact
    if sauvegarde and f.is_file():
        shutil.copy2(f, f.with_name(f"{langue}_{time.strftime('%Y%m%d_%H%M%S')}.yaml.bak"))
    f.write_text(texte, encoding="utf-8")
    return f


# --------------------------------------------------------------------------------------------- ce qui se traduit
def textes_cours(c: dict) -> list[tuple[str, str]]:
    """``[(clé, texte)]`` des textes propres du cours."""
    out = [("cours/titre", str(c.get("titre") or ""))]
    if normal(c.get("description")):
        out.append(("cours/description", str(c["description"])))
    for i, o in enumerate(c.get("objectifs") or []):
        t = o.get("texte") if isinstance(o, dict) else o
        if normal(t):
            out.append((f"cours/objectifs/{i}", str(t)))
    return [(k, t) for k, t in out if normal(t)]


def textes_editions(c: dict) -> list[str]:
    """Textes des éditions du cours (mentions, pied de page) tels que l'habillage les écrit, sans doublon."""
    out = []
    try:
        sys.path.insert(0, str(ICI.parent / "capsuleforge"))
        import habillage as HB
        specs = [c["nom"]] + [f"{c['nom']}:{d.get('nom')}/{e.get('nom')}" for d in c.get("declinaisons") or []
                              for e in d.get("editions") or [] if d.get("nom") and e.get("nom")]
        for s in specs:
            try:
                h = HB.pour_cours(s)
            except Exception:
                continue
            for t in (h.get("mentions"), h.get("pied")):
                if normal(t) and normal(t) not in out and re.search(r"[^\W\d_]{2,}", t):
                    out.append(normal(t))
    except Exception:
        pass
    return out


def _sources(c: dict, type_: str) -> list[Path]:
    """Fichiers d'un type désignés par le cours (motifs ``mmc_*`` compris)."""
    import cours as K
    out = []
    for m in (c.get("sources") or {}).get(type_) or []:
        p = K.absolu(str(m))
        vus = sorted(p.parent.glob(p.name)) if any(x in str(m) for x in "*?[") else [p]
        out += [v for v in vus if v.exists()]                    # source absente : ignorée (le cours le signale)
    return out


def liens_cours(c: dict) -> dict[str, list[str]]:
    """``{adresse: [« texte » — où…]}`` des liens trouvés dans les sources du cours : texte des diapositives des
    capsules, questions (classeurs), exercices (fiches)."""
    out: dict[str, list[str]] = {}

    def noter(url: str, texte: str, ou: str):
        url = url.strip()
        if not re.match(r"(https?:|mailto:)", url, re.I):
            return
        lst = out.setdefault(url, [])
        x = f"« {normal(texte)[:80]} » — {ou}" if normal(texte) else ou
        if x not in lst and len(lst) < 6:
            lst.append(x)
    y = _yaml()
    for d in _sources(c, "capsules"):
        f = d / "chapitre.yaml" if d.is_dir() else d
        if not f.is_file():
            continue
        try:
            ch = y.safe_load(f.read_text(encoding="utf-8")) or {}
        except Exception:
            continue
        for p in ch.get("parties") or []:
            for s in p.get("sections") or []:
                for q in s.get("pas") or []:
                    for b in q.get("texte_diapo") or []:
                        for li in b.get("liens") or []:
                            ts = s.get("titre")
                            ts = ts.get(ch.get("langues", {}).get("source") or "fr") if isinstance(ts, dict) else ts
                            noter(li.get("url") or "", li.get("texte") or "",
                                  f"capsule {d.name}, section « {ts or s.get('id')} »")
    for d in _sources(c, "exercices"):
        for f in (sorted(d.rglob("*.yaml")) if d.is_dir() else [d]):
            if re.search(r"\.[a-z]{2}\.ya?ml$", f.name) or f.name.startswith("_") or "_traductions" in f.parts:
                continue
            t = f.read_text(encoding="utf-8", errors="replace")
            for m in LIEN.finditer(t):
                noter(m.group(1), "", f"exercice {f.stem}")
    for d in _sources(c, "questions"):
        for f in (sorted(d.rglob("*.xlsx")) if d.is_dir() else [d]):
            if f.name.startswith("~$") or "_avant_" in f.name:
                continue
            try:
                import openpyxl
                wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
                for ws in wb.worksheets:
                    for row in ws.iter_rows(values_only=True):
                        for v in row:
                            if isinstance(v, str) and "href" in v:
                                for m in LIEN.finditer(v):
                                    noter(m.group(1), re.sub(r"<[^>]+>", "", v), f"questions {f.stem} › {ws.title}")
            except Exception:
                continue
    return out


def proposer_wikipedia(url: str, langue: str, attente: float = 6.0) -> str | None:
    """Page équivalente d'un article Wikipédia dans ``langue`` (lien entre langues de l'article), ou ``None``.
    L'ancre ``#section`` de l'adresse d'origine n'est pas reprise : la section n'a pas le même nom."""
    m = re.match(r"https?://([a-z\-]+)\.(?:m\.)?wikipedia\.org/wiki/([^#?]+)", url)
    if not m or m.group(1) == langue:
        return None
    src, titre = m.group(1), urllib.parse.unquote(m.group(2))
    api = (f"https://{src}.wikipedia.org/w/api.php?action=query&format=json&redirects=1&prop=langlinks"
           f"&lllang={urllib.parse.quote(langue)}&titles={urllib.parse.quote(titre)}")
    try:
        req = urllib.request.Request(api, headers={"User-Agent": "Forge-E-Learning/1.0 (traduction de cours)"})
        with urllib.request.urlopen(req, timeout=attente) as r:
            d = json.loads(r.read().decode("utf-8"))
    except Exception:
        return None
    for p in (d.get("query") or {}).get("pages", {}).values():
        for ll in p.get("langlinks") or []:
            t = ll.get("*")
            if t:
                return f"https://{langue}.wikipedia.org/wiki/" + urllib.parse.quote(t.replace(" ", "_"))
    return None


# --------------------------------------------------------------------------------------------- préparation
def preparer(nom: str, langue: str, wikipedia: bool = True, journal=print) -> Path:
    """Crée ou complète la traduction du cours ``nom`` : textes du cours et des éditions, liens des sources.
    Une traduction existante est gardée (et son état relu si le texte n'a pas changé)."""
    import cours as K
    c = K.trouver(nom)
    dossier = K.dossier_cours(c)
    ancien = lire(dossier, langue)
    par_cle = {e.get("cle"): e for e in ancien.get("elements") or []}
    par_lien = {e.get("source"): e for e in ancien.get("elements") or [] if str(e.get("cle", "")).startswith("lien/")}
    elts = []
    for cle, t in textes_cours(c):
        e = par_cle.get(cle)
        same = e and normal(e.get("source")) == normal(t)
        elts.append({"cle": cle, "source": normal(t), "cible": (e or {}).get("cible") or "", "relu": bool(same and e.get("relu"))})
    for t in textes_editions(c):
        cle = "edition/" + t
        e = par_cle.get(cle)
        elts.append({"cle": cle, "source": t, "cible": (e or {}).get("cible") or "", "relu": bool(e and e.get("relu"))})
    liens = liens_cours(c)
    n_prop = 0
    for i, (url, textes) in enumerate(sorted(liens.items())):
        e = par_lien.get(url) or {}
        x = {"cle": f"lien/{i}", "source": url, "cible": e.get("cible") or "", "relu": bool(e.get("relu")), "textes": textes}
        prop = e.get("proposition")
        if wikipedia and not prop and not x["cible"]:
            prop = proposer_wikipedia(url, langue)
        if prop:
            x["proposition"] = prop
            n_prop += 1
        elts.append(x)
    doc = {"source": "fr", "langue": langue, "cours": c["nom"], "elements": elts}
    f = ecrire(dossier, langue, doc)
    nt = sum(1 for e in elts if not e["cle"].startswith("lien/"))
    journal(f"  {f} : {nt} texte(s) du cours, {len(liens)} lien(s)" + (f" ({n_prop} proposition(s) de Wikipédia)" if n_prop else "")
            + f" ; {sum(1 for e in elts if e['relu'])} relu(s)")
    return f


# --------------------------------------------------------------------------------------------- application
def table(dossier: Path, langue: str) -> dict:
    """``{"textes": {texte source: traduction}, "liens": {adresse: adresse}}`` (traductions non vides)."""
    out = {"textes": {}, "liens": {}}
    for e in lire(dossier, langue).get("elements") or []:
        if not e.get("cible"):
            continue
        if str(e.get("cle", "")).startswith("lien/"):
            if e["cible"].strip() != e["source"]:
                out["liens"][e["source"]] = e["cible"].strip()
        else:
            out["textes"][normal(e["source"])] = e["cible"]
    return out


_CACHE: dict = {}


def pour_cours(nom: str | None, langue: str) -> dict:
    """Table de traduction (voir :func:`table`) du cours ``nom`` ; vide sans cours ou sans traduction."""
    if not nom:
        return {"textes": {}, "liens": {}}
    if (nom, langue) not in _CACHE:
        try:
            import cours as K
            _CACHE[(nom, langue)] = table(K.dossier_cours(K.trouver(nom)), langue)
        except Exception:
            _CACHE[(nom, langue)] = {"textes": {}, "liens": {}}
    return _CACHE[(nom, langue)]


def module():
    """Ce module, pour les outils qui ne voient pas ``scripts/forge`` (``import`` par leur chemin)."""
    return sys.modules[__name__]


def pour_fichier(chemin, langue: str) -> dict:
    """Table de traduction réunie des cours qui contiennent ``chemin`` (une fiche, un classeur, une capsule)."""
    out = {"textes": {}, "liens": {}}
    try:
        import cours as K
        for nom in K.Index().de(chemin):
            t = pour_cours(nom, langue)
            out["textes"].update(t["textes"])
            out["liens"].update(t["liens"])
    except Exception:
        pass
    return out


def traduire_texte(t, tab: dict):
    """Traduction d'un texte du cours ou d'une édition s'il est dans la table, sinon le texte tel quel."""
    return tab["textes"].get(normal(t), t) if t else t


def traduire_liens(texte, liens: dict):
    """Remplace dans un texte (HTML, Markdown, adresse seule) chaque adresse de la table par celle de la langue."""
    if not texte or not liens or not isinstance(texte, str):
        return texte
    for a in sorted(liens, key=len, reverse=True):          # la plus longue d'abord (adresse avec ancre)
        texte = re.sub(re.escape(a) + r"(?=[\"'\s<>)\]]|$)", liens[a].replace("\\", "\\\\"), texte)
    return texte


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Traduction d'un cours : textes et liens.")
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("preparer"); p.add_argument("cours"); p.add_argument("-l", "--langue", default="en")
    p.add_argument("--sans-wikipedia", action="store_true")
    m = sp.add_parser("montrer"); m.add_argument("cours"); m.add_argument("-l", "--langue", default="en")
    a = ap.parse_args(argv)
    if a.cmd == "preparer":
        preparer(a.cours, a.langue, not a.sans_wikipedia)
    else:
        import cours as K
        print(json.dumps(table(K.dossier_cours(K.trouver(a.cours)), a.langue), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
