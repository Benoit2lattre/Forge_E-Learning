"""ExoForge — traduction d'une fiche d'exercice.

La traduction d'une fiche ``m01_s04_rotation.yaml`` vit à côté d'elle, dans ``m01_s04_rotation.en.yaml`` : un élément
par texte affiché (chemin dans la fiche, texte source, traduction, relu oui/non). La fiche n'est jamais modifiée.

- :func:`preparer` crée ou complète ce fichier (textes nouveaux ou modifiés ; un texte qui n'est qu'une formule est
  recopié ; ``depuis`` reprend les traductions faites dans une capsule) ;
- :func:`page_traduite` applique la traduction à la page construite (textes de la fiche et interface du moteur) ;
- ``build.py <fiche> --langue en`` construit la version anglaise, ``traduire.py`` ouvre le relecteur.

Les chemins (``etapes/2/options/1/retour``) suivent la structure de la fiche ; ce sont aussi ceux de la configuration
incluse dans la page construite, et les clés ``exercice/<id>/<chemin>`` des fichiers de traduction des capsules.

Licence : GPL v3.
"""
from __future__ import annotations

import json
import re
import shutil
import time
from pathlib import Path

import yaml

#: clés d'une fiche dont la valeur est un texte affiché (traduisible) ; ``entetes`` et ``options`` : listes de textes
TEXTES_FICHE = {"titre", "cours", "message", "texte", "enonce", "indice", "solution", "retour", "retour_juste",
                "retour_faux", "explication", "etiquette", "alt", "entetes", "options", "bouton", "exemple", "recommencer"}

#: formules, expressions de tirage ``{=…}`` et balises : jamais traduites
PROTEGE = re.compile(r"\\\(.*?\\\)|\\\[.*?\\\]|\$\$.*?\$\$|\$[^$\n]+\$|\{=[^{}]*\}|<[^>]+>", re.S)

#: textes de l'interface du moteur (littéraux du code de la page), par langue ; le reste reste en français
UI = {"en": [
    ("'Valider'", "'Check'"), ("'Vérifier'", "'Check'"), ("'Continuer'", "'Continue'"), ("'Exact.'", "'Correct.'"),
    ("'Ce n’est pas la bonne réponse.'", "'This is not the right answer.'"),
    ("'Ce n’est pas la bonne valeur.'", "'This is not the right value.'"),
    ("'La bonne réponse est indiquée en vert.'", "'The right answer is shown in green.'"),
    ("'Une partie seulement de votre réponse est juste.'", "'Only part of your answer is correct.'"),
    ("'Plusieurs réponses possibles.'", "'Several answers possible.'"),
    ("'Entrez un nombre.'", "'Enter a number.'"),
    ("'Entrez un nombre ou une fraction, par exemple 0,25 ou 1/4.'", "'Enter a number or a fraction, for example 0.25 or 1/4.'"),
    ("'Votre réponse (ex. 0,25 ou 1/4)'", "'Your answer (e.g. 0.25 or 1/4)'"), ("'Votre réponse'", "'Your answer'"),
    ("'Besoin d’un rappel de méthode ?'", "'Need a reminder of the method?'"),
    ("'Recommencer avec de nouvelles données'", "'Start again with new data'"),
    ("'Tout afficher sans écouter'", "'Show everything without listening'"), ("'Tout afficher'", "'Show everything'"),
    ("'Description textuelle du graphique'", "'Text description of the graph'"),
    ("'Lire la courbe pour une valeur donnée'", "'Read the curve at a given value'"),
    ("'Se complète au fil des questions.'", "'Fills in as you answer the questions.'"),
    ("'Écouter (synthèse vocale)'", "'Listen (speech synthesis)'"), ("'Écouter ce commentaire'", "'Listen to this commentary'"),
    ("'Écouter le commentaire'", "'Listen to the commentary'"), ("'Transcription du commentaire'", "'Commentary transcript'"),
    ("'Avancement du commentaire'", "'Commentary progress'"), ("'↺ Réécouter'", "'↺ Listen again'"),
    ("'▶ Écouter'", "'▶ Listen'"), ("'🔊 Écouter'", "'🔊 Listen'"), ("'Réécouter la partie '", "'Listen again to part '"),
    ("`${nbT} essais.`", "`${nbT} attempts.`"), ("'Partie')", "'Part')"), ("'Lire')", "'Read')"),
    ("'Modèle'", "'Model'"), ("'Valeur'", "'Value'"), ("' mégapascals'", "' megapascals'"),
    ("'<b>Correction</b> : '", "'<b>Solution</b>: '"), ("'<br><i>Indice</i> : '", "'<br><i>Hint</i>: '"),
    ("`Essai ${essai} sur ${nbT} : réessayez.`", "`Attempt ${essai} of ${nbT}: try again.`"),
    ("`Score : ${Math.round(pc)} / 100`", "`Score: ${Math.round(pc)} / 100`"),
    ("`Score retenu (meilleur passage) : ${Math.round(avant)} / 100`", "`Score kept (best run): ${Math.round(avant)} / 100`"),
    ("`Tentatives : ${nbT}`", "`Attempts: ${nbT}`"), ("`Tentatives restantes : ${reste}`", "`Attempts left: ${reste}`"),
    ("'Sons : '", "'Sounds: '"), ("'oui' : 'non'", "'on' : 'off'"),
    ("toLocaleString('fr-FR'", "toLocaleString('en-GB'"),          # nombres affichés : 1.73 et non 1,73
    ('<html lang="fr">', '<html lang="en">'),
]}


def textes_fiche(obj, chemin: str = ""):
    """Produit ``(chemin, texte)`` pour chaque texte affiché d'une fiche (clés de :data:`TEXTES_FICHE`)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "latex":
                continue
            c = f"{chemin}/{k}" if chemin else str(k)
            if k in TEXTES_FICHE and isinstance(v, str) and v.strip():
                yield c, v
            elif k in ("entetes", "options") and isinstance(v, list):
                for i, x in enumerate(v):
                    if isinstance(x, str) and x.strip():
                        yield f"{c}/{i}", x
                    else:
                        yield from textes_fiche(x, f"{c}/{i}")
            elif isinstance(v, (dict, list)):
                yield from textes_fiche(v, c)
    elif isinstance(obj, list):
        for i, x in enumerate(obj):
            yield from textes_fiche(x, f"{chemin}/{i}")


def poser(obj, chemin: str, valeur) -> None:
    """Remplace la valeur au bout de ``chemin`` (``etapes/2/options/1/retour``) dans ``obj``."""
    parties = chemin.split("/")
    for p in parties[:-1]:
        obj = obj[int(p)] if isinstance(obj, list) else obj[p]
    dernier = parties[-1]
    if isinstance(obj, list):
        obj[int(dernier)] = valeur
    else:
        obj[dernier] = valeur


def normal(t: str) -> str:
    return " ".join(str(t or "").split())


def a_traduire(texte: str) -> bool:
    """Faux pour un texte fait seulement de formules, d'expressions et de ponctuation : il se recopie."""
    return bool(re.search(r"[^\W\d_]", PROTEGE.sub("", texte)))


def fichier_traduction(fiche: Path, langue: str) -> Path:
    return fiche.with_name(f"{fiche.stem}.{langue}.yaml")


def lire(fiche: Path, langue: str) -> dict:
    """Le fichier de traduction de la fiche (``{}`` s'il n'existe pas)."""
    f = fichier_traduction(fiche, langue)
    return (yaml.safe_load(f.read_text(encoding="utf-8")) or {}) if f.is_file() else {}


def ecrire(fiche: Path, langue: str, doc: dict, sauvegarde: bool = True) -> Path:
    """Écrit le fichier de traduction (copie horodatée de l'ancien dans ``_traductions/``)."""
    f = fichier_traduction(fiche, langue)
    if sauvegarde and f.is_file():
        d = fiche.parent / "_traductions"
        d.mkdir(exist_ok=True)
        shutil.copy2(f, d / f"{f.stem}_{time.strftime('%Y%m%d_%H%M%S')}.yaml")
    try:
        rel = fiche.resolve().relative_to(Path(__file__).resolve().parents[2]).as_posix()
    except ValueError:
        rel = fiche.as_posix()
    tete = (f"# Traduction {doc.get('source', 'fr')} → {langue} de la fiche ExoForge « {fiche.name} ».\n"
            f"# Relire avec :  python scripts/exoforge/traduire.py {rel} --langue {langue}\n"
            f"# La fiche n'est pas modifiée ; « build.py {fiche.name} --langue {langue} » construit la version traduite.\n")
    f.write_text(tete + yaml.dump(doc, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
    return f


def preparer(fiche: Path, langue: str, depuis: Path | None = None, journal=print) -> Path:
    """Crée ou complète la traduction de la fiche ; renvoie le chemin du fichier.

    Un texte inchangé garde sa traduction et son état relu ; un texte modifié garde l'ancienne traduction, à relire ;
    un texte qui n'est qu'une formule est recopié ; ``depuis`` (``traductions/<langue>.yaml`` d'une capsule) remplit
    les traductions manquantes (clés ``exercice/<id>/<chemin>``), à relire.
    """
    cfg = yaml.safe_load(fiche.read_text(encoding="utf-8")) or {}
    ident = str(cfg.get("id") or fiche.stem)
    ancien = lire(fiche, langue)
    par_chemin = {e["chemin"]: e for e in ancien.get("elements") or []}
    par_texte = {normal(e.get("source")): e for e in ancien.get("elements") or [] if e.get("cible")}
    capsule = {}
    if depuis and depuis.is_file():
        for e in (yaml.safe_load(depuis.read_text(encoding="utf-8")) or {}).get("elements") or []:
            m = re.fullmatch(rf"exercice/{re.escape(ident)}/(.+)", str(e.get("cle", "")))
            if m and e.get("cible"):
                capsule[m.group(1)] = e
    elts, n_cap, n_copie, n_perime = [], 0, 0, 0
    for chemin, texte in textes_fiche(cfg):
        src = normal(texte)
        e = par_chemin.get(chemin)
        if e and normal(e.get("source")) == src:
            x = {"chemin": chemin, "source": src, "cible": e.get("cible") or "", "relu": bool(e.get("relu"))}
        elif e or src in par_texte:                       # texte modifié, ou déplacé : ancienne traduction, à relire
            v = par_texte.get(src) or e
            x = {"chemin": chemin, "source": src, "cible": v.get("cible") or "", "relu": bool(v.get("relu")) and src in par_texte}
            n_perime += 0 if src in par_texte else 1
        else:
            x = {"chemin": chemin, "source": src, "cible": "", "relu": False}
        if not x["cible"] and not a_traduire(src):
            x["cible"] = src; n_copie += 1
        if not x["cible"] and chemin in capsule and normal(capsule[chemin].get("source")) == src:
            x["cible"] = capsule[chemin]["cible"]; n_cap += 1
        elts.append(x)
    doc = {"source": "fr", "langue": langue, "fiche": fiche.name, "elements": elts}
    f = ecrire(fiche, langue, doc)
    journal(f"  {f.name} : {len(elts)} texte(s), {sum(1 for x in elts if x['cible'])} traduit(s), "
            f"{sum(1 for x in elts if x['relu'])} relu(s)"
            + (f" ; {n_cap} repris de la capsule" if n_cap else "") + (f" ; {n_copie} formule(s) seule(s) recopiée(s)" if n_copie else "")
            + (f" ; {n_perime} texte(s) modifié(s) dans la fiche, à relire" if n_perime else ""))
    return f


def traductions(fiche: Path, langue: str) -> dict:
    """``{chemin: élément}`` des textes traduits (``cible`` non vide) de la fiche."""
    return {e["chemin"]: e for e in lire(fiche, langue).get("elements") or [] if e.get("cible")}


def page_traduite(code: str, d: dict, langue: str, perimes: list | None = None) -> str | None:
    """Renvoie la page construite traduite (textes de la fiche, interface du moteur), ou ``None`` sans traduction.

    ``d`` : ``{chemin: élément}`` (``source``, ``cible``). Un texte modifié dans la fiche depuis sa traduction garde
    son texte d'origine (ajouté à ``perimes``). Les sons du commentaire (langue source) sont retirés.
    """
    m = re.search(r'(<script id="config" type="application/json">)(.*?)(</script>)', code, re.S)
    if not m:
        return None
    cfg = json.loads(m.group(2))
    n = 0
    for chemin, texte in list(textes_fiche(cfg)):
        e = d.get(chemin)
        if not e:
            continue
        if normal(e.get("source")) != normal(texte):
            if perimes is not None:
                perimes.append(chemin)
            continue
        poser(cfg, chemin, e["cible"])
        n += 1
    if not n:
        return None
    for k in ("audios", "transcriptions", "reperes"):
        if k in cfg:
            cfg[k] = {}
    js = json.dumps(cfg, ensure_ascii=False, indent=1).replace("</", "<\\/")
    page = code[:m.start(2)] + js + code[m.end(2):]
    for a, b in UI.get(langue, []):
        page = page.replace(a, b)
    return page


def construire_traduction(fiche: Path, langue: str, sortie_fr: Path) -> Path | None:
    """Version traduite d'un exercice déjà construit dans ``sortie_fr`` (``dist/exoforge/<id>/``) :
    ``dist/exoforge/<id>_<langue>/`` et ``<id>_<langue>_scorm12.zip``. Renvoie le paquet, ou ``None`` sans traduction."""
    import zipfile
    from html import escape
    cfg = yaml.safe_load(fiche.read_text(encoding="utf-8")) or {}
    d = traductions(fiche, langue)
    perimes: list = []
    page = page_traduite((sortie_fr / "index.html").read_text(encoding="utf-8"), d, langue, perimes)
    if not page:
        print(f"Pas de traduction {langue} pour {fiche.name} (préparez-la avec traduire.py)")
        return None
    t_fr, t_tr = str(cfg.get("titre") or ""), (d.get("titre") or {}).get("cible") or str(cfg.get("titre") or "")
    m = re.search(r'<script id="config" type="application/json">.*?</script>', page, re.S)
    page = page[:m.start()].replace(escape(t_fr), escape(t_tr)) + page[m.start():m.end()] + page[m.end():].replace(escape(t_fr), escape(t_tr))
    sortie = sortie_fr.with_name(f"{sortie_fr.name}_{langue}")
    shutil.copytree(sortie_fr, sortie, dirs_exist_ok=True)     # rien n'est supprimé : les fichiers sont remplacés
    (sortie / "index.html").write_text(page, encoding="utf-8")
    man = (sortie / "imsmanifest.xml").read_text(encoding="utf-8")
    ident = str(cfg.get("id") or fiche.stem)
    man = man.replace(f"<title>{escape(t_fr)}</title>", f"<title>{escape(t_tr)}</title>").replace(f"_{ident}\"", f"_{ident}_{langue}\"")
    (sortie / "imsmanifest.xml").write_text(man, encoding="utf-8")
    paquet = sortie.with_name(f"{sortie.name}_scorm12.zip")
    with zipfile.ZipFile(paquet, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(sortie.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(sortie).as_posix())
    a_relire = sum(1 for e in lire(fiche, langue).get("elements") or [] if not e.get("relu"))
    print(f"OK : {sortie / 'index.html'}  (version {langue})")
    print(f"OK : {paquet}")
    if perimes:
        print(f"  {len(perimes)} texte(s) modifié(s) dans la fiche depuis la traduction : restés en français ({', '.join(perimes[:5])}…)")
    if a_relire:
        print(f"  {a_relire} texte(s) de la traduction pas encore relu(s)")
    return paquet
