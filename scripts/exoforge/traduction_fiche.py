"""ExoForge — traduction d'une fiche d'exercice.

La traduction d'une fiche ``m01_s04_rotation.yaml`` vit à côté d'elle, dans ``m01_s04_rotation.en.yaml`` : un élément
par texte affiché (chemin dans la fiche, texte source, traduction, relu oui/non). La fiche n'est jamais modifiée.

- :func:`preparer` crée ou complète ce fichier (textes nouveaux ou modifiés ; un texte qui n'est qu'une formule est
  recopié ; ``depuis`` reprend les traductions faites dans une capsule) ;
- :func:`page_traduite` applique la traduction à la page construite (textes de la fiche, phrases de son code,
  interface du moteur) ;
- les phrases fabriquées par le code de la fiche (``donnees.calculs``, expressions ``{=…}`` des textes) sont des
  éléments ``code/<chemin>/<numéro>`` (voir :mod:`textes_code`) : traduites d'un bloc, valeurs verrouillées ;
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

import textes_code as TC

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
            elif k == "lignes" and isinstance(v, list):    # tableau écrit comme une liste : chaque case
                for i, ligne in enumerate(v):
                    for j, x in enumerate(ligne if isinstance(ligne, list) else [ligne]):
                        if isinstance(x, str) and x.strip():
                            yield (f"{c}/{i}/{j}" if isinstance(ligne, list) else f"{c}/{i}"), x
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


def chaines(obj, chemin: str = ""):
    """Produit ``(chemin, texte)`` de chaque chaîne de la fiche (hors ``latex``)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k != "latex":
                yield from chaines(v, f"{chemin}/{k}" if chemin else str(k))
    elif isinstance(obj, list):
        for i, x in enumerate(obj):
            yield from chaines(x, f"{chemin}/{i}")
    elif isinstance(obj, str):
        yield chemin, obj


def phrases_code(cfg: dict):
    """Produit ``(chemin, phrase)`` des phrases fabriquées par le code de la fiche : ``code/donnees/calculs/<nom>/<n>``
    pour un calcul, ``code/<chemin du texte>/<i>/<n>`` pour l'expression ``{=…}`` n° ``i`` d'un texte."""
    calculs = (cfg.get("donnees") or {}).get("calculs") or {}
    for k, code in calculs.items():
        if isinstance(code, str):
            for n, t in enumerate(TC.phrases(code)):
                if t:
                    yield f"code/donnees/calculs/{k}/{n}", t
    for chemin, texte in chaines(cfg):
        if chemin.startswith("donnees/calculs/"):
            continue
        if LIGNES.search(chemin):                        # lignes d'un tableau : une expression, comme un calcul
            for n, t in enumerate(TC.phrases(texte)):
                if t:
                    yield f"code/{chemin}/0/{n}", t
            continue
        for i, e in enumerate(TC.chips(texte)):
            for n, t in enumerate(TC.phrases(e)):
                if t:
                    yield f"code/{chemin}/{i}/{n}", t


#: lignes d'un tableau écrites comme une expression (``tableau.lignes``) : leur résultat s'affiche, comme un calcul
LIGNES = re.compile(r"(^|/)tableau/lignes$")

#: séparateur décimal de chaque langue (la fiche est écrite à la française : virgule)
DECIMALE = {"en": "."}


def codes_affiches(cfg: dict):
    """``(chemin, code)`` des expressions dont le résultat s'affiche : calculs, lignes de tableau, ``{=…}`` des
    textes (``chemin`` d'un ``{=…}`` : ``<chemin du texte>/{=<i>}``)."""
    for k, code in ((cfg.get("donnees") or {}).get("calculs") or {}).items():
        if isinstance(code, str):
            yield f"donnees/calculs/{k}", code
    for chemin, texte in chaines(cfg):
        if chemin.startswith("donnees/calculs/"):
            continue
        if LIGNES.search(chemin):
            yield chemin, texte
            continue
        for i, e in enumerate(TC.chips(texte)):
            yield f"{chemin}/{{={i}}}", e


def _nombres(cfg: dict, decimale: str) -> int:
    """Écrit avec ``decimale`` les nombres des valeurs sans mot (:func:`textes_code.sans_mot`) de ce qui s'affiche :
    chaînes des calculs, des lignes de tableau et des ``{=…}``, textes sans mot (recopiés tels quels : option
    « 0,5 », case d'un tableau écrit comme une liste). Les textes avec des mots passent par la traduction. Renvoie le nombre de valeurs changées."""
    n = 0
    calculs = (cfg.get("donnees") or {}).get("calculs") or {}
    for k, code in list(calculs.items()):
        if isinstance(code, str):
            calculs[k] = TC.nombres(code, decimale)
            n += calculs[k] != code
    for chemin, t in list(chaines(cfg)):
        if chemin.startswith("donnees/calculs/"):
            continue
        if LIGNES.search(chemin):
            t2 = TC.nombres(t, decimale)
        else:
            t2 = re.sub(r"\{=([^{}]*)\}", lambda m: "{=" + TC.nombres(m.group(1), decimale) + "}", t)
        if t2 != t:
            poser(cfg, chemin, t2)
            n += 1
    for chemin, t in list(textes_fiche(cfg)):           # textes sans mot (recopiés sans traduction) : option « 0,5 »,
        if TC.sans_mot(t) and TC.DECIMALE_FR.search(t):  # case de tableau…
            poser(cfg, chemin, TC.DECIMALE_FR.sub(decimale, t))
            n += 1
    return n


def decimales_restantes(cfg: dict) -> list[str]:
    """Chemins des textes affichés qui écrivent encore un nombre à la française (hors formules) : à corriger dans la
    traduction (la fiche est en français)."""
    out = [c for c, t in textes_fiche(cfg) if TC.DECIMALE_FR.search(PROTEGE.sub(" ", t))]
    out += [c for c, code in codes_affiches(cfg) if TC.decimales_fr(code)]
    return out


def nombres_sans_fmt(cfg: dict) -> list[tuple[str, str]]:
    """``(chemin, extrait)`` des nombres mis en texte par le code de la fiche sans ``fmt`` (:func:`textes_code.sans_fmt`)."""
    return [(c, x) for c, code in codes_affiches(cfg) for x in TC.sans_fmt(code)]


def lire_chemin(obj, chemin: str):
    for p in chemin.split("/"):
        obj = obj[int(p)] if isinstance(obj, list) else obj[p]
    return obj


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
    try:
        rel = fiche.resolve().relative_to(Path(__file__).resolve().parents[2]).as_posix()
    except ValueError:
        rel = fiche.as_posix()
    tete = (f"# Traduction {doc.get('source', 'fr')} → {langue} de la fiche ExoForge « {fiche.name} ».\n"
            f"# Relire avec :  python scripts/exoforge/traduire.py {rel} --langue {langue}\n"
            f"# La fiche n'est pas modifiée ; « build.py {fiche.name} --langue {langue} » construit la version traduite.\n")
    texte = tete + yaml.dump(doc, allow_unicode=True, sort_keys=False, width=110)
    if f.is_file() and f.read_text(encoding="utf-8") == texte:
        return f                                         # rien ne change : fichier (et sa date) intact
    if sauvegarde and f.is_file():
        d = fiche.parent / "_traductions"
        d.mkdir(exist_ok=True)
        shutil.copy2(f, d / f"{f.stem}_{time.strftime('%Y%m%d_%H%M%S')}.yaml")
    f.write_text(texte, encoding="utf-8")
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

    def etat(x, e):                                      # texte retouché à la main, traduction proposée : gardés
        if e and x["cible"] and x["cible"] == e.get("cible") and not x["relu"]:
            x.update({k: e[k] for k in ("retouche", "propose") if e.get(k)})
        return x
    for chemin, texte in textes_fiche(cfg):
        src = normal(texte)
        e = par_chemin.get(chemin)
        if e and normal(e.get("source")) == src:
            x = {"chemin": chemin, "source": src, "cible": e.get("cible") or "", "relu": bool(e.get("relu"))}
            etat(x, e)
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
    n_code = 0
    par_phrase = {}                                     # même phrase ailleurs dans le même calcul ou texte
    for e in ancien.get("elements") or []:
        if str(e.get("chemin", "")).startswith("code/") and e.get("cible"):
            par_phrase[(e["chemin"].rsplit("/", 1)[0], e.get("source"))] = e
    for chemin, texte in phrases_code(cfg):            # phrases du code : texte gardé tel quel (espaces comprises)
        e = par_chemin.get(chemin)
        if e and e.get("source") == texte:
            x = {"chemin": chemin, "source": texte, "cible": e.get("cible") or "", "relu": bool(e.get("relu"))}
            etat(x, e)
        else:
            v = par_phrase.get((chemin.rsplit("/", 1)[0], texte))
            x = {"chemin": chemin, "source": texte, "cible": (v or {}).get("cible") or "", "relu": bool((v or {}).get("relu"))}
        n_code += 1
        elts.append(x)
    doc = {"source": "fr", "langue": langue, "fiche": fiche.name, "elements": elts}
    f = ecrire(fiche, langue, doc)
    journal(f"  {f.name} : {len(elts)} texte(s), {sum(1 for x in elts if x['cible'])} traduit(s), "
            f"{sum(1 for x in elts if x['relu'])} relu(s)"
            + (f" ; {n_cap} repris de la capsule" if n_cap else "") + (f" ; {n_copie} formule(s) seule(s) recopiée(s)" if n_copie else "")
            + (f" ; {n_perime} texte(s) modifié(s) dans la fiche, à relire" if n_perime else "")
            + (f" ; dont {n_code} phrase(s) fabriquée(s) par le code de la fiche" if n_code else ""))
    return f


def traductions(fiche: Path, langue: str) -> dict:
    """``{chemin: élément}`` des textes traduits (``cible`` non vide) de la fiche."""
    return {e["chemin"]: e for e in lire(fiche, langue).get("elements") or [] if e.get("cible")}


def liens_fiche(fiche: Path, langue: str) -> dict:
    """Table des liens des cours qui contiennent la fiche (traduction du cours : adresses dans la langue)."""
    try:
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "commun"))
        import trad_cours
        return trad_cours.pour_fichier(fiche, langue)["liens"]
    except Exception:
        return {}


def page_traduite(code: str, d: dict, langue: str, perimes: list | None = None, manquants: list | None = None,
                  liens: dict | None = None, decimales: list | None = None) -> str | None:
    """Renvoie la page construite traduite (textes de la fiche, interface du moteur), ou ``None`` sans traduction.

    ``d`` : ``{chemin: élément}`` (``source``, ``cible``). Un texte modifié dans la fiche depuis sa traduction garde
    son texte d'origine (ajouté à ``perimes``). Les phrases du code de la fiche sont réécrites (:mod:`textes_code`) ;
    une phrase sans traduction (ou dont la traduction a perdu une valeur) reste en français (ajoutée à ``manquants``).
    Les sons du commentaire (langue source) sont retirés. ``liens`` : table des liens du cours (adresse d'origine →
    adresse dans la langue), appliquée à tous les textes. Les nombres des valeurs sans mot suivent la langue
    (:data:`DECIMALE`) ; ``decimales`` reçoit les chemins des textes qui écrivent encore un nombre à la française.
    """
    m = re.search(r'(<script id="config" type="application/json">)(.*?)(</script>)', code, re.S)
    if not m:
        return None
    cfg = json.loads(m.group(2))
    origine = json.loads(m.group(2))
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
    n += _traduire_code(cfg, origine, d, manquants)
    if not n:
        return None
    if DECIMALE.get(langue, ",") != ",":
        _nombres(cfg, DECIMALE[langue])
        if decimales is not None:
            decimales.extend(decimales_restantes(cfg))
    if liens:
        for chemin, t in list(chaines(cfg)):
            t2 = _liens_texte(t, liens)
            if t2 != t:
                poser(cfg, chemin, t2)
    for k in ("audios", "transcriptions", "reperes"):
        if k in cfg:
            cfg[k] = {}
    js = json.dumps(cfg, ensure_ascii=False, indent=1).replace("</", "<\\/")
    page = code[:m.start(2)] + js + code[m.end(2):]
    for a, b in UI.get(langue, []):
        page = page.replace(a, b)
    return page


def _liens_texte(t: str, liens: dict) -> str:
    for a in sorted(liens, key=len, reverse=True):
        t = re.sub(re.escape(a) + r"(?=[\"'\s<>)\]]|$)", liens[a].replace("\\", "\\\\"), t)
    return t


def _cibles_code(prefixe: str, code: str, d: dict) -> dict:
    """``{numéro: traduction}`` des phrases d'un code dont la source n'a pas changé ; une traduction qui porte une
    accolade hors de ses ``{=…}`` est écartée (elle casserait l'expression qui la contient)."""
    out = {}
    for n, t in enumerate(TC.phrases(code)):
        e = d.get(f"{prefixe}/{n}")
        if e and t and e.get("source") == t and e.get("cible") and not re.search(r"[{}]", re.sub(r"\{=[^{}]*\}", "", e["cible"])):
            out[n] = e["cible"]
    return out


def _traduire_code(cfg: dict, origine: dict, d: dict, manquants: list | None) -> int:
    """Réécrit dans ``cfg`` les phrases du code (calculs, expressions ``{=…}`` des textes déjà traduits) ;
    renvoie le nombre de phrases traduites."""
    n = 0
    calculs = (cfg.get("donnees") or {}).get("calculs") or {}
    for k, code in list(calculs.items()):
        if not isinstance(code, str):
            continue
        c = TC.Code(code)
        tr, manques = _cibles_code(f"code/donnees/calculs/{k}", code, d), []
        calculs[k] = c.reecrire(tr, manques=manques)
        n += len(tr)
        if manquants is not None:
            manquants.extend(f"code/donnees/calculs/{k}/{x}" for x in manques)
    for chemin, src in list(chaines(origine)):
        if LIGNES.search(chemin):                        # lignes d'un tableau écrites comme une expression
            tr, manques = _cibles_code(f"code/{chemin}/0", src, d), []
            poser(cfg, chemin, TC.Code(src).reecrire(tr, manques=manques))
            n += len(tr)
            if manquants is not None:
                manquants.extend(f"code/{chemin}/0/{x}" for x in manques)
            continue
        if chemin.startswith("donnees/calculs/") or "{=" not in src:
            continue
        sources = TC.chips(src)
        if not any(TC.phrases(e) for e in sources):
            continue
        final = lire_chemin(cfg, chemin)
        libres = list(range(len(sources)))

        def remplacer(m):
            nonlocal n
            e = m.group(1)
            i = next((j for j in libres if normal(sources[j]) == normal(e)), None)     # le texte traduit a ses espaces
            if i is None or not TC.phrases(sources[i]):                                  # réduites : on compare ainsi
                return m.group(0)
            libres.remove(i)
            e = sources[i]
            tr, manques = _cibles_code(f"code/{chemin}/{i}", e, d), []
            n += len(tr)
            if manquants is not None:
                manquants.extend(f"code/{chemin}/{i}/{x}" for x in manques)
            return "{=" + TC.Code(e).reecrire(tr, manques=manques) + "}"
        poser(cfg, chemin, re.sub(r"\{=([^{}]*)\}", remplacer, final))
    return n


def construire_traduction(fiche: Path, langue: str, sortie_fr: Path) -> Path | None:
    """Version traduite d'un exercice déjà construit dans ``sortie_fr`` (``dist/exoforge/<id>/``) :
    ``dist/exoforge/<id>_<langue>/`` et ``<id>_<langue>_scorm12.zip``. Renvoie le paquet, ou ``None`` sans traduction."""
    import zipfile
    from html import escape
    cfg = yaml.safe_load(fiche.read_text(encoding="utf-8")) or {}
    d = traductions(fiche, langue)
    perimes: list = []
    manquants: list = []
    decimales: list = []
    page = page_traduite((sortie_fr / "index.html").read_text(encoding="utf-8"), d, langue, perimes, manquants,
                         liens_fiche(fiche, langue), decimales)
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
    if manquants:
        print(f"  {len(manquants)} phrase(s) fabriquée(s) par le code de la fiche sans traduction : restées en français "
              f"(à traduire avec traduire.py) : {', '.join(manquants[:4])}{' …' if len(manquants) > 4 else ''}")
    if decimales:
        print(f"  {len(decimales)} texte(s) écrivent encore un nombre à la française (0,5 au lieu de "
              f"{'0' + DECIMALE[langue] + '5'}) : à corriger dans la traduction : "
              f"{', '.join(decimales[:4])}{' …' if len(decimales) > 4 else ''}")
    if a_relire:
        print(f"  {a_relire} texte(s) de la traduction pas encore relu(s)")
    return paquet
