"""CapsuleForge — traduction d'un chapitre (format 2), en deux temps, quel que soit le moteur.

1. ``capsuleforge traduire <chapitre> --langue en [--moteur aucun|argos|deepl]``
   écrit ou complète ``<chapitre>/traductions/<langue>.yaml`` : un élément par texte à traduire (clé, source, cible,
   relu). Le moteur pré-remplit les cibles vides ; « aucun » les laisse vides (traduction à la main, par un
   collègue ou par un assistant d'IA). Une cible déjà écrite n'est jamais remplacée.
   ``--sections a,b`` limite le moteur à ces parties ou sections (les autres cibles vides restent vides) ;
   ``--estimer`` dit seulement combien de textes (et de caractères) le moteur aurait à traduire. Le moteur
   travaille par lots et le fichier est écrit après chaque lot : une traduction interrompue reprend où elle
   s'était arrêtée. Une phrase présente dans plusieurs textes (voix et bulle) n'est traduite qu'une fois
   (``coherence.py``). ``--relire`` ouvre l'écran de relecture (sans moteur), limité aux mêmes sections.
2. ``capsuleforge traduire <chapitre> --langue en --importer``
   recopie les cibles dans ``chapitre.yaml`` : le texte devient ``{fr: …, en: …}``. Une cible dont la source a changé
   depuis (phrase corrigée dans la relecture) est signalée et laissée de côté.

Textes traduits : titre du chapitre, titres des parties, titre / objectif / ouverture des sections, texte des diapositives, phrases dites
(sous-titres et voix de synthèse), narration d'un pas sans phrases, texte des bulles et textes posés sur l'image ;
textes des questions QuizForge posées en fin de section (énoncé, options, rétroactions, indices, unité) et textes
affichés des exercices ExoForge du chapitre. Ces deux dernières traductions restent dans ``traductions/<langue>.yaml``
(la banque et la fiche ne sont pas modifiées) et sont prises à la construction du lecteur ; « importer » ne les
recopie pas dans ``chapitre.yaml``.
Moteurs : « aucun » (gratuit), « argos » (Argos Translate, gratuit, hors ligne : ``pip install argostranslate``, modèle
téléchargé à la première utilisation), « deepl » (API DeepL ; clé dans la variable ``DEEPL_AUTH_KEY`` ; l'offre
« API Free » a un quota gratuit).
Licence : GPL v3.
"""
from __future__ import annotations

import re
import json
import os
import shutil
import time
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

import coherence as COH
import format_chapitre as F

MOTEURS = ("aucun", "argos", "deepl")


def _source(valeur, langue: str) -> str:
    if isinstance(valeur, dict):
        return str(valeur.get(langue) or "")
    return str(valeur or "")


PARCOURS_STANDARD = ("Vue d'ensemble", "Lecture détaillée", "Lecture immersive")   # titres de nouvelle.PARCOURS


def _brut(valeur) -> str:
    """Texte d'un champ, quelle que soit sa forme (chaîne, ou dictionnaire par langue : sa première valeur)."""
    return str(next(iter(valeur.values()), "") if isinstance(valeur, dict) else valeur or "")


BALISE = re.compile(r"</?(\d+)>")
_SEP = re.compile(r"[:·]")


def sans_balises(texte) -> str:
    """Texte sans ses balises de style (``<1>…</1>``, posées à la lecture du diaporama)."""
    return BALISE.sub("", str(texte or ""))


def balises(texte) -> list[str]:
    """Numéros des balises ouvrantes d'un texte, dans l'ordre."""
    return re.findall(r"<(\d+)>", str(texte or ""))


def balises_ok(source, cible) -> bool:
    """Vrai si la traduction porte chaque balise de la source une fois, ouverte puis fermée (ordre libre)."""
    s, c = sorted(balises(source)), str(cible or "")
    return sorted(balises(c)) == s and all(c.count(f"</{n}>") == 1 and c.index(f"<{n}>") < c.index(f"</{n}>") for n in s)


def placer_balises(source: str, cible: str) -> str | None:
    """Pose dans ``cible`` les balises de style de ``source`` quand leur place est sûre ; ``None`` sinon.

    Une balise est sûre si son texte se retrouve une seule fois dans la traduction (prénom, symbole, titre non
    traduit), ou si c'est une étiquette en tête de paragraphe (« <1>Question éclair :</1> … », « <1>Mathis</1> · … ») ou
    le reste après une étiquette (« … : <1>la suite</1> ») : elle se coupe au même séparateur (« : » ou « · »). Les
    anciennes balises de la traduction sont d'abord retirées. Sans balise dans la source : la traduction sans balise.
    """
    out = sans_balises(cible)
    nums = balises(source)
    if not nums:
        return out
    plat = sans_balises(source)
    for n in nums:
        m = re.search(rf"<{n}>(.*?)</{n}>", source)
        if not m:
            return None
        contenu = sans_balises(m.group(1)).strip()
        avant = sans_balises(source[:m.start()]).strip()
        apres = sans_balises(source[m.end():]).strip()
        libre = sans_balises(out)
        if contenu and libre.count(contenu) == 1 and out.count(contenu) == 1:          # même texte dans les deux langues
            i = out.index(contenu)
            out = out[:i] + f"<{n}>{contenu}</{n}>" + out[i + len(contenu):]
            continue
        if not avant and (_SEP.search(contenu[-1:]) or _SEP.match(apres[:1] or "x")) and _SEP.search(out) \
                and not out.lstrip().startswith("<"):                          # étiquette en tête
            j = _SEP.search(out).start()
            fin = j + 1 if _SEP.search(contenu[-1:]) else len(out[:j].rstrip())
            debut = len(out) - len(out.lstrip())
            out = out[:debut] + f"<{n}>" + out[debut:fin] + f"</{n}>" + out[fin:]
            continue
        if not apres and _SEP.search(avant[-1:] or "x") and _SEP.search(out):      # la suite après l'étiquette
            j = _SEP.search(out).end()
            k = j + len(out[j:]) - len(out[j:].lstrip())
            if "<" not in out[k:]:
                out = out[:k] + f"<{n}>" + out[k:].rstrip() + f"</{n}>"
                continue
        return None
    return out if balises_ok(source, out) else None


def elements(chap: dict):
    """Produit le triplet ``(clé, objet parent, champ)`` de chaque texte traduisible du chapitre, dans l'ordre du fichier."""
    yield "chapitre/titre", chap, "titre"
    for c in chap.get("parcours") or []:
        if isinstance(c.get("titre"), str) and c["titre"] in PARCOURS_STANDARD:
            continue                                    # « Vue d'ensemble »… : traduits par le lecteur lui-même
        yield f"parcours/{c.get('id')}/titre", c, "titre"
    for p in chap.get("parties") or []:
        yield f"partie/{p.get('id')}/titre", p, "titre"
        for s in p.get("sections") or []:
            for champ in ("titre", "objectif", "ouverture"):
                if s.get(champ):
                    yield f"section/{p.get('id')}/{s.get('id')}/{champ}", s, champ
            for q in s.get("pas") or []:
                if q.get("ecarte"):
                    continue
                if q.get("phrases"):
                    for k, ph in enumerate(q["phrases"]):
                        yield f"pas/{q.get('id')}/phrase/{k}", ph, "texte"
                elif q.get("narration"):
                    yield f"pas/{q.get('id')}/narration", q, "narration"
                for o in q.get("objets") or []:
                    if o.get("type") in ("bulle", "texte") and o.get("texte"):
                        yield f"objet/{q.get('id')}/{o.get('id')}/texte", o, "texte"
                for k, b in enumerate(q.get("texte_diapo") or []):     # texte de la diapositive (volet Texte)
                    if b.get("texte") and _a_traduire(_brut(b["texte"])):
                        yield f"diapo/{q.get('id')}/{k}", b, "texte"
                    for i, l in enumerate(b.get("cellules") or []):
                        for j, c in enumerate(l):
                            if c.get("texte") and _a_traduire(_brut(c["texte"])):
                                yield f"diapo/{q.get('id')}/{k}/{i}/{j}", c, "texte"


def _a_traduire(texte) -> bool:
    """Vrai si le texte contient des mots (au moins deux lettres) : « 4,75 », « β » ou « 2 » ne se traduisent pas."""
    return len(re.findall(r"[^\W\d_]", re.sub(r"\\[A-Za-z]+|<[^>]*>|\{=[^}]*\}", "", str(texte or "")))) >= 2


def elements_questions(chap: dict, dossier: Path, langue: str | None = None):
    """Produit ``(clé, texte, contexte)`` pour chaque texte des questions QuizForge posées par le chapitre.

    Clés ``question/<banque>/<titre>/<chemin>`` ; une question posée par plusieurs sections n'apparaît qu'une fois.
    Avec ``langue``, les questions déjà traduites dans la banque (colonnes « … EN » du classeur, relues avec
    ``quizforge traduire``) sont laissées de côté : la banque fait foi. Les autres se traduisent dans le fichier du
    chapitre, qui sert à la construction ; la banque n'est pas modifiée.
    """
    import construire_chapitre as CH
    N = F.noms(chap)
    cache, vus = {}, set()
    for p in chap.get("parties") or []:
        for s in p.get("sections") or []:
            gs = f"{N.get(('section', p.get('id'), s.get('id')), '')} {F.texte(s.get('titre'))}".strip()
            for ref in s.get("questions") or []:
                if not isinstance(ref, dict) or not ref.get("banque"):
                    continue
                for x in CH.questions_ref(ref, dossier, cache, journal=lambda *a: None, sec_id=s.get("id")) or []:
                    if langue and langue in (x.get("tr_banque") or {}):
                        continue
                    for chemin, texte in CH.textes_question(x):
                        cle = f"{x['cle_tr']}/{chemin}"
                        if cle in vus or not _a_traduire(texte):
                            continue
                        vus.add(cle)
                        quoi = {"question": "énoncé", "feedback": "rétroaction générale", "feedback_juste": "rétroaction si juste",
                                "feedback_faux": "rétroaction si faux", "unite": "unité"}.get(chemin)
                        if not quoi:
                            k = chemin.split("/")
                            quoi = (f"option {int(k[1]) + 1}" + (" (rétroaction)" if k[2] == "feedback" else "")) if k[0] == "choix" else \
                                   f"rétroaction de l'erreur {int(k[1]) + 1}" if k[0] == "erreurs" else f"indice {int(k[1]) + 1}"
                        yield cle, texte, {"groupe": gs, "quoi": f"question « {x.get('titre')} » : {quoi}"}


def elements_exercices(chap: dict, dossier: Path, langue: str | None = None):
    """Produit ``(clé, texte, contexte)`` pour chaque texte affiché des fiches ExoForge appelées par le chapitre.

    Clés ``exercice/<id>/<chemin>`` (chemins de :func:`construire_chapitre.textes_fiche`). La fiche n'est pas modifiée :
    à la construction, une page traduite de l'exercice est produite à côté de l'originale.
    """
    import construire_chapitre as CH
    vus = set()
    for p in chap.get("parties") or []:
        refs = p.get("exercice") or []
        for ref in [refs] if isinstance(refs, dict) else refs:
            if not isinstance(ref, dict) or not ref.get("fiche"):
                continue
            fiche = CH.fiche_exoforge(ref["fiche"], dossier)
            if not fiche:
                continue
            if langue and CH._traduction_fiche().fichier_traduction(fiche, langue).is_file():
                continue                                  # traduite avec ExoForge, à côté de la fiche : elle fait foi
            cfg = yaml.safe_load(fiche.read_text(encoding="utf-8")) or {}
            ident = cfg.get("id") or fiche.stem
            if ident in vus:
                continue
            vus.add(ident)
            titre = F.texte(cfg.get("titre")) or ident
            for chemin, texte in CH.textes_fiche({k: v for k, v in cfg.items() if k != "latex"}):
                if not _a_traduire(texte):
                    continue
                yield f"exercice/{ident}/{chemin}", texte, {"groupe": f"Exercice « {titre} »", "quoi": chemin.replace("/", " › ")}


def portees(chap: dict, dossier: Path, langue: str | None = None) -> dict:
    """Renvoie ``{clé: {partie, section}}`` pour les textes qui appartiennent à une partie ou à une section ;
    les textes du chapitre entier (titre, parcours) n'y sont pas."""
    out = {}
    for p in chap.get("parties") or []:
        out[f"partie/{p.get('id')}/titre"] = {p.get("id")}
        for s in p.get("sections") or []:
            ids = {p.get("id"), s.get("id")}
            un = {"parties": [dict(p, sections=[s])]}
            for cle, _, _ in elements(un):
                if not cle.startswith(("chapitre/", "partie/")):
                    out[cle] = ids
            if s.get("questions"):
                for cle, _, _ in elements_questions(un, dossier, langue):
                    out.setdefault(cle, set()).update(ids)      # question posée par plusieurs sections : chacune
        for cle, _, _ in elements_exercices({"parties": [p]}, dossier, langue):
            out.setdefault(cle, set()).add(p.get("id"))
    return out


def dans_portee(cle: str, sections, carte: dict) -> bool:
    """Le texte ``cle`` est-il dans la portée (``sections`` : identifiants de parties ou de sections ; vide : tout) ?"""
    return not sections or bool(carte.get(cle, set()) & set(sections))


def _pas_de(cle: str) -> str | None:
    return cle.split("/")[1] if cle.startswith(("pas/", "objet/", "diapo/")) else None


# --------------------------------------------------------------------------- moteurs

def _argos(textes: list[str], src: str, cible: str) -> list[str]:
    try:
        import argostranslate.package
        import argostranslate.translate
    except ImportError:
        raise SystemExit("Argos Translate n'est pas installé :  uv pip install argostranslate  (le modèle de langue se télécharge ensuite au premier usage)")
    installes = argostranslate.translate.get_installed_languages()
    if not any(l.code == src and any(t.to_lang.code == cible for t in l.translations_from) for l in installes):
        argostranslate.package.update_package_index()
        pq = next((x for x in argostranslate.package.get_available_packages()
                   if x.from_code == src and x.to_code == cible), None)
        if not pq:
            raise SystemExit(f"Argos : pas de modèle {src} → {cible}")
        print(f"Argos : téléchargement du modèle {src} → {cible}…")
        argostranslate.package.install_from_path(pq.download())
    return [argostranslate.translate.translate(t, src, cible) for t in textes]


def _deepl(textes: list[str], src: str, cible: str) -> list[str]:
    cle = os.environ.get("DEEPL_AUTH_KEY")
    if not cle:
        raise SystemExit("DeepL : mettre la clé de l'API dans la variable d'environnement DEEPL_AUTH_KEY")
    hote = "https://api-free.deepl.com" if cle.endswith(":fx") else "https://api.deepl.com"
    code = {"en": "EN-GB"}.get(cible, cible.upper())
    res = []
    for i in range(0, len(textes), 40):
        corps = urllib.parse.urlencode([("source_lang", src.upper()), ("target_lang", code)]
                                       + [("text", t) for t in textes[i:i + 40]]).encode()
        req = urllib.request.Request(hote + "/v2/translate", data=corps,
                                     headers={"Authorization": "DeepL-Auth-Key " + cle})
        with urllib.request.urlopen(req, timeout=60) as r:
            res += [t["text"] for t in json.loads(r.read().decode("utf-8"))["translations"]]
    return res


# formules et symboles que les moteurs abîment (soulignés retirés, ⊗ perdus) : remplacés par des jetons, puis remis
_PROTEGE = re.compile(r"</?\d+>|\\\(.*?\\\)|\\\[.*?\\\]|\$\$.*?\$\$|\$[^$\n]+\$|[⊗∧∑·ᵢⱼₖₗᵗᵉ₀₁₂₃λθαβγδσΩ]+", re.S)


def _masquer(texte: str) -> tuple[str, list[str]]:
    """Remplace formules et symboles par des jetons « ZQ0Z », « ZQ1Z »… ; renvoie le texte et les morceaux retirés."""
    morceaux: list[str] = []

    def jeton(m):
        morceaux.append(m.group(0))
        return f"ZQ{len(morceaux) - 1}Z"
    return _PROTEGE.sub(jeton, texte), morceaux


def _demasquer(texte: str, morceaux: list[str]) -> str | None:
    """Remet les morceaux à la place de leurs jetons ; ``None`` si un jeton a été perdu ou abîmé par le moteur."""
    for i, m in enumerate(morceaux):
        j = re.search(rf"ZQ\s*{i}\s*Z", texte, re.I)
        if not j:
            return None
        texte = texte[:j.start()] + m + texte[j.end():]
    return texte


def _traduire(textes: list[str], src: str, cible: str, moteur: str) -> list[str]:
    """Traduit par le moteur, formules et symboles protégés. Un texte dont une formule n'a pas survécu reste vide
    (à traduire à la main)."""
    if moteur not in ("argos", "deepl"):
        return [""] * len(textes)
    masques = [_masquer(t) for t in textes]
    bruts = (_argos if moteur == "argos" else _deepl)([m[0] for m in masques], src, cible)
    res = [_demasquer(b, m[1]) for b, m in zip(bruts, masques)]
    perdus = sum(1 for r in res if r is None)
    if perdus:
        print(f"  {perdus} texte(s) laissé(s) vide(s) : une formule ou un symbole n'a pas survécu au moteur")
    return [r or "" for r in res]


# --------------------------------------------------------------------------- les deux temps

def preparer(yaml_chap: Path, langue: str, moteur: str = "aucun", journal=print, sections=None, estimer: bool = False,
             lot: int = 20):
    """Écrit ou complète ``traductions/<langue>.yaml`` et renvoie son chemin.

    Les cibles existantes sont gardées (retrouvées par clé, ou par texte source si la phrase a été découpée) ;
    le moteur ne remplit que les cibles vides, et seulement dans ``sections`` (parties ou sections) si elles sont
    données. Il travaille par lots de ``lot`` textes, le fichier étant écrit après chaque lot : une traduction
    interrompue reprend où elle s'était arrêtée. L'ancien fichier est d'abord copié en ``.yaml.bak`` horodaté.
    Avec ``estimer``, rien n'est écrit : renvoie ``{textes, caracteres, vides, total}`` (ce que le moteur traduirait).
    """
    chap = F.lire(yaml_chap)
    src = (chap.get("langues") or {}).get("source") or "fr"
    if langue == src:
        raise SystemExit(f"« {langue} » est la langue source du chapitre")
    fichier = yaml_chap.parent / "traductions" / f"{langue}.yaml"
    ancien = (yaml.safe_load(fichier.read_text(encoding="utf-8")) or {}) if fichier.is_file() else {}
    par_cle = {e["cle"]: e for e in ancien.get("elements") or []}
    par_texte = {(_pas_de(e["cle"]), e.get("source")): e for e in ancien.get("elements") or [] if e.get("cible")}
    par_brut = {(_pas_de(e["cle"]), sans_balises(e.get("source"))): e for e in ancien.get("elements") or [] if e.get("cible")}
    memoire: dict = {}                                       # même texte ailleurs dans le chapitre : traduction relue d'abord
    for e in ancien.get("elements") or []:
        if e.get("cible") and (e.get("source") not in memoire or (e.get("relu") and not memoire[e["source"]].get("relu"))):
            memoire[e["source"]] = e
    elts = []
    balises_revues = [0, 0]                                # balises posées sûrement / traductions remises à relire
    for cle, parent, champ in elements(chap):
        source = " ".join(_source(parent.get(champ), src).split())
        if not source:
            continue
        deja = parent.get(champ).get(langue) if isinstance(parent.get(champ), dict) else None
        e = par_cle.get(cle)
        if not e or e.get("source") != source:             # phrase corrigée, découpée ou déplacée : on cherche par le texte,
            e = par_texte.get((_pas_de(cle), source)) or memoire.get(source)   # dans le pas, puis dans tout le chapitre
        if not e and BALISE.search(source):                # seules les balises de style ont changé : traduction gardée
            e = par_brut.get((_pas_de(cle), sans_balises(source)))
            if e:
                pose = placer_balises(source, e.get("cible") or "")
                e = dict(e, cible=pose or sans_balises(e.get("cible")), relu=bool(e.get("relu")) and pose is not None)
                balises_revues[0 if pose is not None else 1] += 1
        x = {"cle": cle, "source": source, "cible": (e or {}).get("cible") or deja or "",
             "relu": bool((e or {}).get("relu")) or bool(deja and not e)}
        if x["cible"] and BALISE.search(source) and not balises_ok(source, x["cible"]):
            x["relu"] = False                              # balises à placer par celui qui traduit
        if e and e.get("moteur"):
            x["moteur"] = e["moteur"]
        if e and e.get("propose") and not x["relu"]:
            x["propose"] = e["propose"]
        elts.append(x)
    for cle, texte, _ in list(elements_questions(chap, yaml_chap.parent, langue)) + list(elements_exercices(chap, yaml_chap.parent, langue)):
        source = " ".join(texte.split())
        e = par_cle.get(cle)
        x = {"cle": cle, "source": source, "cible": (e or {}).get("cible") or "", "relu": bool((e or {}).get("relu"))}
        if e and e.get("source") != source:          # question modifiée dans la banque : à retraduire
            x["cible"], x["relu"] = "", False
        if e and e.get("moteur") and x["cible"]:
            x["moteur"] = e["moteur"]
        elts.append(x)
    carte = portees(chap, yaml_chap.parent, langue) if sections else {}
    vides = [x for x in elts if not x["cible"] and dans_portee(x["cle"], sections, carte)]
    if estimer:
        return {"textes": len(vides), "caracteres": sum(len(x["source"]) for x in vides),
                "vides": sum(1 for x in elts if not x["cible"]), "total": len(elts)}
    copie = [False]

    def ecrire():                                          # après chaque lot : rien de perdu si la tâche s'arrête
        fichier.parent.mkdir(exist_ok=True)
        nouveau = tete_ + yaml.dump({"source": src, "langue": langue, "elements": elts}, allow_unicode=True, sort_keys=False, width=110)
        if fichier.is_file() and fichier.read_text(encoding="utf-8") == nouveau:
            return False
        if fichier.is_file() and not copie[0]:
            shutil.copy2(fichier, fichier.with_name(f"{langue}_{time.strftime('%Y%m%d_%H%M%S')}.yaml.bak"))
            copie[0] = True
        fichier.write_text(nouveau, encoding="utf-8")
        return True

    tete_ = (f"# Traduction {src} → {langue} du chapitre « {F.texte(chap.get('titre'), src)} ».\n"
             f"# Remplir « cible » (ou corriger celle du moteur), passer « relu » à true, puis :\n"
             f"#   capsuleforge traduire {yaml_chap.parent.name} --langue {langue} --importer\n")
    if vides and moteur != "aucun":
        journal(f"  {len(vides)} texte(s) à traduire par {moteur} ({sum(len(x['source']) for x in vides)} caractères)"
                + (f", sections {', '.join(sections)}" if sections else "") + "…")
        fait, vus, seuls, repris = 0, set(COH.memoire(elts)), [], []     # une phrase déjà traduite, ou déjà dans la
        for x in vides:                                                  # liste, n'est pas renvoyée au moteur
            if COH.composable(x["source"], vus):
                repris.append(x)
            else:
                seuls.append(x)
                vus |= COH.cles_utiles(x["source"])

        def reprendre(xs):
            """Compose les textes déjà traduits par morceaux ; renvoie ceux qui restent au moteur."""
            m, reste = COH.memoire(elts), []
            for x in xs:
                t = COH.composer(x["source"], m, langue)
                if t and balises_ok(x["source"], t):
                    x["cible"], x["moteur"], x["relu"] = t, "reprise", False
                else:
                    reste.append(x)
            return reste
        a_faire = list(seuls)
        while a_faire or repris:
            if not a_faire:                                              # moteur passé : on compose le reste
                n0, a_faire, repris = len(repris), reprendre(repris), []
                if n0 > len(a_faire):
                    fait += n0 - len(a_faire)
                    ecrire()
                    journal(f"  repris de textes déjà traduits : {n0 - len(a_faire)}")
                continue
            paquet, a_faire = a_faire[:lot], a_faire[lot:]
            for x, t in zip(paquet, _traduire([x["source"] for x in paquet], src, langue, moteur)):
                x["cible"], x["moteur"], x["relu"] = t, moteur, False
            fait += len(paquet)
            ecrire()
            journal(f"  traduits : {fait}/{len(vides)}")
    elif moteur != "aucun":
        journal("  rien à traduire" + (f" dans les sections {', '.join(sections)}" if sections else "")
                + " : toutes les cibles sont remplies")
    fichier.parent.mkdir(exist_ok=True)
    tete_ = (f"# Traduction {src} → {langue} du chapitre « {F.texte(chap.get('titre'), src)} ».\n"
             f"# Remplir « cible » (ou corriger celle du moteur), passer « relu » à true, puis :\n"
             f"#   capsuleforge traduire {yaml_chap.parent.name} --langue {langue} --importer\n")
    if not ecrire() and not copie[0]:
        journal(f"  {fichier} : {len(elts)} texte(s), inchangé")      # rien ne change : fichier (et sa date) intact
        return fichier
    n = sum(1 for x in elts if x["cible"])
    journal(f"  {fichier} : {len(elts)} texte(s), {n} traduit(s), {sum(1 for x in elts if x['relu'])} relu(s)")
    if any(balises_revues):
        journal(f"  balises de style : posées dans {balises_revues[0]} traduction(s) relue(s) ; "
                f"{balises_revues[1]} traduction(s) remise(s) à relire pour les placer")
    return fichier


def importer(yaml_chap: Path, langue: str, journal=print) -> int:
    """Recopie les cibles de ``traductions/<langue>.yaml`` dans ``chapitre.yaml`` et renvoie le nombre de textes posés.

    Une cible dont la source a changé depuis la traduction est signalée et laissée de côté. Si un texte est posé,
    le chapitre est sauvegardé dans ``sauvegardes/`` et la langue ajoutée à ``langues.autres``.
    """
    fichier = yaml_chap.parent / "traductions" / f"{langue}.yaml"
    if not fichier.is_file():
        raise SystemExit(f"Pas de fichier de traduction : {fichier} (lancer d'abord « traduire » sans --importer)")
    trad = yaml.safe_load(fichier.read_text(encoding="utf-8")) or {}
    par_cle = {e["cle"]: e for e in trad.get("elements") or [] if e.get("cible")}
    chap = F.lire(yaml_chap)
    src = (chap.get("langues") or {}).get("source") or "fr"
    n, ecartes = 0, []
    for cle, parent, champ in elements(chap):
        e = par_cle.get(cle)
        if not e:
            continue
        source = " ".join(_source(parent.get(champ), src).split())
        if e.get("source") != source:
            ecartes.append(cle)
            continue
        v = parent.get(champ)
        v = dict(v) if isinstance(v, dict) else {src: v}
        if v.get(langue) != e["cible"]:
            v[langue] = e["cible"]
            parent[champ] = v
            n += 1
    if ecartes:
        journal(f"  {len(ecartes)} texte(s) dont la source a changé depuis la traduction (non importés) : "
                + ", ".join(ecartes[:8]) + (" …" if len(ecartes) > 8 else ""))
        journal("  relancer « traduire » sans --importer pour les remettre dans le fichier")
    if n:
        langues = chap.setdefault("langues", {"source": src})
        autres = langues.get("autres") or []
        if langue not in autres:
            langues["autres"] = autres + [langue]
        (yaml_chap.parent / "sauvegardes").mkdir(exist_ok=True)
        shutil.copy2(yaml_chap, yaml_chap.parent / "sauvegardes" / f"chapitre_{time.strftime('%Y%m%d_%H%M%S')}.yaml")
        F.ecrire(chap, yaml_chap)
    nonrelus = sum(1 for e in par_cle.values() if not e.get("relu"))
    journal(f"  {n} texte(s) {langue} posé(s) dans {yaml_chap.name}" + (f" ({nonrelus} non relu(s))" if nonrelus else ""))
    sans = [e["cle"] for e in par_cle.values() if BALISE.search(e.get("source") or "") and not balises_ok(e["source"], e["cible"])]
    if sans:
        journal(f"  {len(sans)} traduction(s) sans leurs balises de style (le style dominant sera appliqué) : "
                + ", ".join(sans[:8]) + (" …" if len(sans) > 8 else ""))
    return n


# --------------------------------------------------------------------------- écran de relecture des traductions

def _contextes(chap: dict, langue: str, dossier: Path | None = None) -> dict:
    """Renvoie, pour chaque clé, le contexte affiché : groupe (section), diapositive à l'instant de la phrase, son d'origine, voix traduite."""
    N = F.noms(chap)
    ctx = {"chapitre/titre": {"groupe": "Chapitre", "quoi": "titre du chapitre"}}
    for c in chap.get("parcours") or []:
        ctx[f"parcours/{c.get('id')}/titre"] = {"groupe": "Chapitre", "quoi": "titre d'un parcours"}
    for p in chap.get("parties") or []:
        gp = f"{N.get(('partie', p.get('id')), '')} {F.texte(p.get('titre'))}".strip()
        ctx[f"partie/{p.get('id')}/titre"] = {"groupe": gp, "quoi": "titre de la partie"}
        for s in p.get("sections") or []:
            gs = f"{N.get(('section', p.get('id'), s.get('id')), '')} {F.texte(s.get('titre'))}".strip()
            for champ in ("titre", "objectif", "ouverture"):
                ctx[f"section/{p.get('id')}/{s.get('id')}/{champ}"] = {"groupe": gs, "quoi": f"{champ} de la section"}
            for q in s.get("pas") or []:
                objets = q.get("objets") or []
                def image(t):
                    f = q.get("fond")
                    for o in sorted((o for o in objets if o.get("type") == "apparition" and o.get("fichier")),
                                    key=lambda o: o.get("debut_s") or 0):
                        if (o.get("debut_s") or 0) <= t + 0.05:
                            f = o["fichier"]
                    return f
                v = (q.get("voix") or {}).get(langue) or {}
                for k, ph in enumerate(q.get("phrases") or []):
                    d = ph.get("debut_s")
                    c = {"groupe": gs, "quoi": f"{N.get(('pas', q.get('id')), q.get('id'))} · phrase {k + 1}",
                         "image": image(d or 0), "audio": q.get("audio"), "debut_s": d, "fin_s": ph.get("fin_s")}
                    if v.get("audio") and k < len(v.get("phrases") or []):
                        c["voix"] = {"audio": v["audio"], "debut_s": v["phrases"][k][0], "fin_s": v["phrases"][k][1]}
                    ctx[f"pas/{q.get('id')}/phrase/{k}"] = c
                ctx[f"pas/{q.get('id')}/narration"] = {"groupe": gs, "quoi": "narration du pas", "image": q.get("fond")}
                for o in objets:
                    ctx[f"objet/{q.get('id')}/{o.get('id')}/texte"] = {"groupe": gs, "quoi": f"texte de l'objet {o.get('id')}", "image": q.get("fond")}
                nom_q = N.get(("pas", q.get("id")), q.get("id"))
                for k, b in enumerate(q.get("texte_diapo") or []):
                    quoi = f"{nom_q} · {'titre' if b.get('titre') else 'texte'} de la diapositive"
                    ctx[f"diapo/{q.get('id')}/{k}"] = {"groupe": gs, "quoi": quoi, "image": q.get("fond")}
                    if b.get("styles"):                        # style de chaque balise (relecteur : rendu côté original)
                        ctx[f"diapo/{q.get('id')}/{k}"]["styles"] = b["styles"]
                    for i, l in enumerate(b.get("cellules") or []):
                        for j, c in enumerate(l):
                            ctx[f"diapo/{q.get('id')}/{k}/{i}/{j}"] = {"groupe": gs, "quoi": f"{nom_q} · tableau de la diapositive, ligne {i + 1}", "image": q.get("fond")}
                            if c.get("styles"):
                                ctx[f"diapo/{q.get('id')}/{k}/{i}/{j}"]["styles"] = c["styles"]
    if dossier is not None:
        for cle, _, c in list(elements_questions(chap, dossier)) + list(elements_exercices(chap, dossier)):
            ctx[cle] = c
    return ctx


def _seance_traduction(yaml_chap: Path, langue: str, sections=None):
    """Renvoie la séance de l'écran de relecture des traductions (actions « enregistrer » et « importer »)."""
    import relecture

    class SeanceTraduction(relecture.SeanceRelecture):
        PAGE = "traduction.html"
        GLOSSAIRE = True

        def __init__(self):
            super().__init__(yaml_chap)
            self.langue = langue
            import glossaire as GL
            self.GL = GL
            self.glo = GL.pour_fichier(yaml_chap, langue)           # glossaire du cours (None sans glossaire)
            self.glo_fichier = GL.rel(yaml_chap)
            self.fichier = yaml_chap.parent / "traductions" / f"{langue}.yaml"
            self.copie_faite = False
            self._lus = (0, [])                                     # éléments déjà lus, tant que le fichier ne change pas

        def _elements(self) -> list:
            m = self.fichier.stat().st_mtime_ns
            if self._lus[0] != m:
                self._lus = (m, self._lire_fichier()[1].get("elements") or [])
            return self._lus[1]

        def _lire_fichier(self):
            texte = self.fichier.read_text(encoding="utf-8")
            return "".join(l for l in texte.splitlines(True) if l.startswith("#")), yaml.safe_load(texte) or {}

        def lire(self) -> dict:
            chap = F.lire(self.yaml)
            _, trad = self._lire_fichier()
            ctx = _contextes(chap, self.langue, self.dossier)
            elts = [dict(e, **{"contexte": ctx.get(e["cle"], {"groupe": "", "quoi": e["cle"]})}) for e in trad.get("elements") or []]
            if sections:                                             # relecture limitée aux sections choisies
                carte = portees(chap, self.dossier, self.langue)
                elts = [e for e in elts if dans_portee(e["cle"], sections, carte)]
            ecarts = self.GL.compter(self.glo, "capsule", self.glo_fichier,
                                     [(e["cle"], e.get("source"), e.get("cible")) for e in elts if e.get("cible")])
            for e in elts:
                e["glo"] = ecarts.get(e["cle"], 0)                   # écarts au glossaire sans réponse
            return {"ok": True, "titre": F.texte(chap.get("titre")), "dossier": self.dossier.name,
                    "source": trad.get("source"), "langue": self.langue, "elements": elts,
                    "portee": [F.noms(chap).get(k) for k in _cles_sections(chap, sections)] if sections else []}

        def action(self, nom: str, data: dict) -> dict:
            r = self.GL.api(self.glo, "capsule", self.glo_fichier, nom, data)
            if r is not None:                                       # glossaire : termes d'un texte, réponse à un écart
                return r
            with self.verrou:
                if nom == "enregistrer":
                    tete, trad = self._lire_fichier()
                    par_cle = {e["cle"]: e for e in trad.get("elements") or []}
                    n = 0
                    for m in data.get("elements") or []:
                        e = par_cle.get(m.get("cle"))
                        if not e:
                            continue
                        cible = " ".join(str(m.get("cible") or "").split())
                        if cible != e.get("cible"):
                            e["cible"] = cible
                            e.pop("propose", None)
                            e["moteur"] = (e.get("moteur") + " + relecture") if e.get("moteur") and "relecture" not in e["moteur"] else e.get("moteur") or "relecture"
                        e["relu"] = bool(m.get("relu"))
                        if e["relu"]:
                            e.pop("propose", None)
                        n += 1
                    proposes = {}                                   # traduction validée : proposée aux textes non relus
                    for m in data.get("elements") or []:            # qui disent la même chose
                        if m.get("fait") and m.get("relu"):
                            proposes.update((x["cle"], x) for x in COH.proposer(trad.get("elements") or [], m.get("cle"), self.langue))
                    if n:
                        if not self.copie_faite:
                            shutil.copy2(self.fichier, self.fichier.with_name(f"{self.langue}_{time.strftime('%Y%m%d_%H%M%S')}.yaml.bak"))
                            self.copie_faite = True
                        self.fichier.write_text(tete + yaml.dump(trad, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
                    glo = self.GL.compter(self.glo, "capsule", self.glo_fichier,
                                          [(k, x.get("source"), x.get("cible")) for k, x in proposes.items()]) if proposes else {}
                    return {"ok": True, "message": f"{n} enregistré(s)",
                            "proposes": [{"cle": k, "cible": x["cible"], "propose": x["propose"], "glo": glo.get(k, 0)}
                                         for k, x in proposes.items()]}
                if nom == "ailleurs":                               # autres textes qui disent la même chose
                    return {"ok": True, "textes": COH.ailleurs_lot(self._elements(), data.get("textes"))}
                if nom == "importer":
                    lignes = []
                    k = importer(self.yaml, self.langue, journal=lignes.append)
                    return {"ok": True, "message": " ".join(l.strip() for l in lignes), "poses": k}
            return {"ok": False, "message": f"action inconnue : {nom}"}

    return SeanceTraduction()


def _cles_sections(chap: dict, ids) -> list:
    """Clés de ``format_chapitre.noms`` des parties et sections choisies, dans l'ordre du chapitre."""
    out = []
    for p in chap.get("parties") or []:
        if p.get("id") in ids:
            out.append(("partie", p.get("id")))
        out += [("section", p.get("id"), s.get("id")) for s in p.get("sections") or [] if s.get("id") in ids]
    return out


def relire_traduction(yaml_chap: Path, langue: str, port: int = 8776, navigateur: bool = True, moteur: str = "aucun",
                      sections=None):
    """Prépare (ou met à jour) ``traductions/<langue>.yaml`` puis ouvre l'écran de relecture des traductions.

    ``moteur`` pré-remplit les cibles vides (« argos », « deepl ») ; « aucun » les laisse vides.

    Le serveur local tourne jusqu'à la fermeture de la page (ou Ctrl+C).
    """
    import relecture
    import serveur_local
    preparer(yaml_chap, langue, moteur, sections=sections)
    srv, adresse = relecture.demarrer(yaml_chap, port, seance=_seance_traduction(yaml_chap, langue, sections))
    print(f"Relecture de la traduction {langue} de « {yaml_chap.parent.name} » : {adresse}")
    print("Laisser cette fenêtre ouverte. Elle se libère quand la page est fermée (ou bouton « Quitter », ou Ctrl+C).")
    serveur_local.servir(srv, adresse, navigateur)
    print("Relecture de la traduction terminée.")
