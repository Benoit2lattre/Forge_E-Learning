"""CapsuleForge — voix de synthèse d'un chapitre (format 2).

Utilisation : ::

    capsuleforge voix <chapitre> --langue en [--moteur piper|edge] [--voix NOM] [--vitesse 1.0] [--sections a,b] [--refaire]

La voix est fabriquée phrase par phrase, à partir des phrases du pas (texte dans la langue demandée), puis mise
bout à bout avec des silences proches de ceux de l'original. On connaît donc exactement l'instant de chaque phrase
dans le nouveau son : sous-titres, apparitions et objets (spots, pointeurs…) sont recalés phrase à phrase.

Deux usages :

- une autre langue que la langue source : le son est rangé dans ``pas.voix.<langue>`` (audio, duree_s, phrases =
  instants [début, fin] de chaque phrase) ; le son d'origine n'est pas touché ;
- la langue source, pour un pas sans enregistrement (diapositive neuve) ou déjà synthétisé : le son devient le son
  du pas (``audio``, ``duree_s``, instants des phrases), marqué ``source.voix: synthese`` ; une narration sans phrases est
  d'abord découpée en phrases. Un pas qui a un enregistrement n'est jamais remplacé.

Un pas déjà synthétisé n'est refait que si son texte a changé (ou avec --refaire).

Moteurs (gratuits) : « piper » (voix neuronale sur cet ordinateur, ``pip install piper-tts`` ; modèle téléchargé à la première
utilisation dans ``data/capsuleforge/_voix/``), « edge » (voix neuronales de Microsoft Edge, en ligne, sans clé :
``pip install edge-tts`` ; le texte part chez Microsoft). Moteur ``essai`` : voix factice pour les tests (durée selon le nombre de mots). Autres moteurs (payants) : à brancher dans ``MOTEURS``.
Licence : GPL v3.
"""
from __future__ import annotations

import hashlib
import re
import shutil
import time
from pathlib import Path

import numpy as np

import calage as CAL
import format_chapitre as F
import sons as S

VOIX_DEFAUT = {
    "piper": {"fr": "fr_FR-tom-medium", "en": "en_GB-alan-medium", "es": "es_ES-davefx-medium", "de": "de_DE-thorsten-medium"},
    "edge": {"fr": "fr-FR-HenriNeural", "en": "en-GB-RyanNeural", "es": "es-ES-AlvaroNeural", "de": "de-DE-ConradNeural"},
}
TAUX = 22050


# --------------------------------------------------------------------------- moteurs : texte -> (échantillons float32, taux)

class Piper:
    """Moteur Piper (voix neuronale locale) ; le modèle ``<nom>.onnx`` est téléchargé dans ``dossier`` s'il manque.

    Pour un modèle à plusieurs locuteurs, ``nom`` s'écrit ``modèle:locuteur`` (``fr_FR-upmc-medium:pierre``) ;
    sans locuteur, Piper prend le premier (numéro 0).
    """

    def __init__(self, nom: str, dossier: Path, vitesse: float = 1.0):
        try:
            from piper import PiperVoice, SynthesisConfig
        except ImportError:
            raise SystemExit("La voix Piper demande piper-tts :  uv pip install piper-tts")
        dossier.mkdir(parents=True, exist_ok=True)
        base, _, locuteur = nom.partition(":")
        modele = dossier / f"{base}.onnx"
        if not modele.is_file():
            from piper.download_voices import download_voice
            print(f"Téléchargement de la voix « {base} » dans {dossier}…")
            download_voice(base, dossier)
        self.voix = PiperVoice.load(str(modele))
        reglages = {"length_scale": 1.0 / max(0.5, vitesse)}
        if locuteur:
            reglages["speaker_id"] = numero_locuteur(modele, locuteur)
        self.config = SynthesisConfig(**reglages)

    def dire(self, texte: str):
        """Synthétise ``texte`` et renvoie ``(échantillons float32, taux d'échantillonnage)``."""
        morceaux = [c.audio_int16_array for c in self.voix.synthesize(texte, syn_config=self.config)]
        a = np.concatenate(morceaux) if morceaux else np.zeros(0, np.int16)
        return a.astype(np.float32) / 32768.0, self.voix.config.sample_rate


class Edge:
    """Moteur Edge (voix neuronales en ligne de Microsoft, via ``edge-tts``)."""

    def __init__(self, nom: str, dossier: Path, vitesse: float = 1.0):
        try:
            import edge_tts  # noqa: F401
        except ImportError:
            raise SystemExit("La voix Edge demande edge-tts :  uv pip install edge-tts")
        self.nom, self.vitesse, self.tmp = nom, vitesse, dossier / "_tmp_edge.mp3"
        dossier.mkdir(parents=True, exist_ok=True)

    def dire(self, texte: str):
        """Synthétise ``texte`` (MP3 temporaire décodé) et renvoie ``(échantillons float32, taux)``."""
        import asyncio
        import edge_tts
        taux = f"{round((self.vitesse - 1) * 100):+d}%"
        asyncio.run(edge_tts.Communicate(texte, self.nom, rate=taux).save(str(self.tmp)))
        return _decoder(self.tmp)


class Essai:
    """Moteur factice (essais sans voix installée) : un son dont la durée suit le nombre de mots."""
    def __init__(self, nom: str, dossier: Path, vitesse: float = 1.0):
        self.vitesse = vitesse

    def dire(self, texte: str):
        """Renvoie un son sinusoïdal de 220 Hz, d'environ 160 mots par minute (au moins 0,6 s)."""
        d = max(0.6, len(texte.split()) * 60 / 160 / self.vitesse)
        t = np.arange(int(d * TAUX)) / TAUX
        return (0.1 * np.sin(2 * np.pi * 220 * t)).astype(np.float32), TAUX


MOTEURS = {"piper": Piper, "edge": Edge, "essai": Essai}


def locuteurs(modele: Path) -> dict:
    """Locuteurs d'un modèle Piper (``{nom: numéro}``, lus dans ``<modèle>.onnx.json``) ; vide s'il n'en a qu'un."""
    import json
    try:
        cfg = json.loads(Path(str(modele) + ".json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return dict(cfg.get("speaker_id_map") or {}) if (cfg.get("num_speakers") or 1) > 1 else {}


def numero_locuteur(modele: Path, locuteur: str) -> int:
    """Numéro d'un locuteur, donné par son nom (``pierre``) ou son numéro (``1``)."""
    noms = locuteurs(modele)
    if locuteur in noms:
        return int(noms[locuteur])
    if locuteur.isdigit() and int(locuteur) in noms.values():
        return int(locuteur)
    raise SystemExit(f"Locuteur « {locuteur} » inconnu pour {modele.stem} : " + (", ".join(noms) or "un seul locuteur"))


def _table_langue(d: dict, langue: str) -> dict:
    """Table d'une langue (``fr-FR`` puis ``fr``) dans un dictionnaire ``{langue: {mot: dit}}``."""
    d = d or {}
    return dict(d.get(langue) or d.get(langue.split("-")[0]) or {})


def _yaml(f: Path) -> dict:
    import yaml
    try:
        return yaml.safe_load(f.read_text(encoding="utf-8")) or {} if f.is_file() else {}
    except (OSError, yaml.YAMLError) as e:
        print(f"  prononciation : {f} illisible ({e}), ignoré")
        return {}


def cours_de(dossier: Path) -> list[Path]:
    """Dossiers des cours (``data/cours/<nom>/cours.yaml``) dont les sources citent cette capsule."""
    data = dossier.resolve().parents[1]                      # data/capsuleforge/<capsule> → data
    racine = data.parent
    out = []
    for c in sorted((data / "cours").glob("*/cours.yaml")):
        caps = ((_yaml(c).get("sources") or {}).get("capsules")) or []
        cible = dossier.resolve()
        for x in map(str, caps):                             # chemin relatif au dépôt, absolu, ou motif (mmc_*)
            vus = [Path(x)] if Path(x).is_absolute() else (list(racine.glob(x)) if any(ch in x for ch in "*?[") else [racine / x])
            if any(v.resolve() == cible for v in vus):
                out.append(c.parent)
                break
    return out


def table_prononciation(yaml_chap: Path, chap: dict, langue: str) -> tuple[dict, list[str]]:
    """Table de prononciation d'une capsule et ses origines, de la plus générale à la plus précise (la dernière l'emporte) :

    1. ``data/capsuleforge/_voix/prononciation.yaml`` : toutes les capsules (noms propres, abréviations…) ;
    2. ``data/cours/<cours>/prononciation.yaml`` : chaque cours dont ``cours.yaml`` cite la capsule dans ses sources ;
    3. la clé ``prononciation`` de ``chapitre.yaml`` : la capsule seule.
    Chaque fichier est rangé par langue : ``{fr: {Hamilton: Hamiltonne}, en: {…}}``.
    """
    dossier = yaml_chap.parent
    table, origines = {}, []
    fichiers = [("toutes les capsules", dossier.parent / "_voix" / "prononciation.yaml")] + \
        [(f"cours {c.name}", c / "prononciation.yaml") for c in cours_de(dossier)]
    for nom, f in fichiers:
        t = _table_langue(_yaml(f), langue)
        if t:
            table.update(t); origines.append(f"{nom} ({len(t)})")
    t = _table_langue(chap.get("prononciation"), langue)
    if t:
        table.update(t); origines.append(f"chapitre ({len(t)})")
    return table, origines


def prononcer(texte: str, table: dict) -> str:
    """Remplace, pour la voix seulement, les mots mal prononcés (``{"Mathis": "Matisse"}``) ; mots entiers, casse comprise.

    Les mots les plus longs passent d'abord, pour qu'une expression l'emporte sur un mot qu'elle contient.
    """
    for mot, dit in sorted((table or {}).items(), key=lambda x: -len(str(x[0]))):
        texte = re.sub(rf"(?<!\w){re.escape(str(mot))}(?!\w)", str(dit), texte)
    return texte


def _decoder(f: Path):
    import av
    with av.open(str(f)) as e:
        p = e.streams.audio[0]
        r = av.AudioResampler(format="flt", layout="mono", rate=p.rate)
        a = [t.to_ndarray().reshape(-1) for tr in e.decode(p) for t in r.resample(tr)]
        return (np.concatenate(a) if a else np.zeros(0, np.float32)).astype(np.float32), p.rate


# --------------------------------------------------------------------------- un pas

def _textes(pas: dict, langue: str) -> list[str] | None:
    """Renvoie les textes des phrases du pas dans cette langue (``None`` si une phrase n'est pas traduite)."""
    res = []
    for ph in pas.get("phrases") or []:
        v = ph.get("texte")
        t = v.get(langue) if isinstance(v, dict) else v if langue is None else None
        if not t:
            return None
        res.append(" ".join(str(t).replace("**", "").split()))
    return res


def _silences(pas: dict, n: int) -> tuple[float, list[float], float]:
    """Renvoie les silences avant la première phrase, entre les phrases et après la dernière, proches de l'original."""
    ph = pas.get("phrases") or []
    borne = lambda x, a, b: max(a, min(b, x))
    if len(ph) == n and all(p.get("debut_s") is not None and p.get("fin_s") is not None for p in ph):
        avant = borne(ph[0]["debut_s"], 0.3, 1.0)
        entre = [borne(ph[k + 1]["debut_s"] - ph[k]["fin_s"], 0.25, 1.2) for k in range(n - 1)]
        apres = borne((pas.get("duree_s") or ph[-1]["fin_s"]) - ph[-1]["fin_s"], 0.6, 1.5)
        return avant, entre, apres
    return 0.5, [0.4] * max(0, n - 1), 0.8


def silences_pas(pas: dict, chap: dict, n: int, langue: str, src: str) -> tuple[float, list[float], float]:
    """Silences de la voix d'un pas : la pause de chaque phrase (``pause_s``, sinon celle du chapitre).

    Langue source : avant la première phrase et entre les phrases, les réglages de calage ; après la dernière, sa
    pause si elle est plus longue que la fin habituelle. Autre langue : les silences de la voix d'origine, sauf
    là où une pause est donnée (elle est rendue telle quelle).
    """
    reg = CAL.reglages(chap)
    pauses = [ph.get("pause_s") for ph in (pas.get("phrases") or [])][:n]
    pauses += [None] * (n - len(pauses))
    if langue == src:
        avant = float(reg["avant_s"])
        entre = [float(p) if p is not None else float(reg["pause_s"]) for p in pauses[:max(0, n - 1)]]
        apres = 0.8
    else:
        avant, entre, apres = _silences(pas, n)
        entre = [float(pauses[k]) if pauses[k] is not None else e for k, e in enumerate(entre)]
    if n and pauses[-1] is not None:
        apres = max(apres, float(pauses[-1]))
    return avant, entre, apres


def _pauses(pas: dict, chap: dict) -> str:
    """Pauses qui comptent dans l'empreinte d'une voix (vide s'il n'y en a pas : les anciennes voix restent bonnes)."""
    p = [ph.get("pause_s") for ph in pas.get("phrases") or []]
    defaut = (chap.get("calage") or {}).get("pause_s")
    return "" if all(x is None for x in p) and defaut is None else f"|pauses:{p}|{defaut}"


def synthetiser(textes: list[str], moteur, silences) -> tuple[np.ndarray, int, list[list[float]]]:
    """Synthétise les phrases une à une et les met bout à bout, séparées par les silences donnés.

    ``silences`` : ``(avant, [entre…], après)`` en secondes. Renvoie le son, son taux d'échantillonnage et,
    pour chaque phrase, ses instants ``[début, fin]`` en secondes.
    """
    avant, entre, apres = silences
    morceaux, temps, t, taux = [], [], avant, None
    for k, txt in enumerate(textes):
        a, r = moteur.dire(txt)
        taux = taux or r
        a = S.reechantillonner(a, r, taux)
        d = len(a) / taux
        temps.append([round(t, 2), round(t + d, 2)])
        morceaux.append(a)
        t += d + (entre[k] if k < len(entre) else 0)
    taux = taux or TAUX
    tout = [np.zeros(int(avant * taux), np.float32)]
    for k, a in enumerate(morceaux):
        tout.append(a)
        tout.append(np.zeros(int((entre[k] if k < len(entre) else apres) * taux), np.float32))
    return np.concatenate(tout), taux, temps


def _empreinte(textes: list[str], moteur: str, nom: str, vitesse: float, pauses: str = "") -> str:
    return hashlib.sha1(("\n".join(textes) + f"|{moteur}|{nom}|{vitesse}" + pauses).encode("utf-8")).hexdigest()[:12]


def reglage(chap: dict, langue: str) -> dict:
    """Voix de la capsule dans une langue : ``{moteur, nom, vitesse, origine}``.

    Celle que le chapitre a retenue (``voix.<langue>``, écrite à chaque passage), sinon celle de la plupart de
    ses pas, sinon la voix par défaut du moteur (``origine`` : ``capsule``, ``pas`` ou ``defaut``)."""
    r = (chap.get("voix") or {}).get(langue)
    if isinstance(r, dict) and r.get("nom"):
        return {"moteur": r.get("moteur") or "piper", "nom": r["nom"], "vitesse": float(r.get("vitesse") or 1.0), "origine": "capsule"}
    src = (chap.get("langues") or {}).get("source") or "fr"
    compte: dict = {}
    for p in chap.get("parties") or []:
        for s in p.get("sections") or []:
            for q in s.get("pas") or []:
                if langue == src:
                    x = q.get("source") or {}
                    cle = (x.get("voix_moteur"), x.get("voix_nom"), x.get("voix_vitesse")) if x.get("voix") == "synthese" else None
                else:
                    x = (q.get("voix") or {}).get(langue) or {}
                    cle = (x.get("moteur"), x.get("nom"), x.get("vitesse")) if x.get("nom") else None
                if cle and cle[1]:
                    compte[cle] = compte.get(cle, 0) + 1
    if compte:
        m, n, v = max(compte, key=compte.get)
        return {"moteur": m or "piper", "nom": n, "vitesse": float(v or 1.0), "origine": "pas"}
    return {"moteur": "piper", "nom": VOIX_DEFAUT["piper"].get(langue.split("-")[0]), "vitesse": 1.0, "origine": "defaut"}


def melange(chap: dict, langue: str) -> dict:
    """Voix des pas dans une langue : ``{nom de voix: nombre de pas}`` (voix de synthèse seulement)."""
    src = (chap.get("langues") or {}).get("source") or "fr"
    out: dict = {}
    for p in chap.get("parties") or []:
        for s in p.get("sections") or []:
            for q in s.get("pas") or []:
                if q.get("ecarte"):
                    continue
                x = (q.get("source") or {}) if langue == src else ((q.get("voix") or {}).get(langue) or {})
                n = (x.get("voix_nom") if x.get("voix") == "synthese" else None) if langue == src else x.get("nom")
                if n:
                    out[n] = out.get(n, 0) + 1
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


def voix_chapitre(yaml_chap: Path, langue: str, moteur: str = "piper", nom: str | None = None, vitesse: float = 1.0,
                  sections: set | None = None, refaire: bool = False, journal=print, prevoir: bool = False):
    """Synthétise la voix des pas d'un chapitre dans une langue et renvoie le nombre de pas synthétisés.

    ``nom`` : voix du moteur (défaut : ``VOIX_DEFAUT``) ; ``sections`` : identifiants de parties ou de sections
    à traiter (toutes par défaut). Un pas est refait si son texte, la voix, la vitesse ou ses pauses ont changé
    (empreinte), ou avec ``refaire``. Chaque son est écrit sous un nom qui porte son empreinte
    (``audio/voix/<pas>.<langue>.<empreinte>.wav``) et le chapitre est réécrit après chaque pas (copie de l'ancien
    dans ``sauvegardes/`` au premier) : une tâche arrêtée laisse des pas faits et des pas à faire, jamais un son qui
    ne correspond pas au chapitre. Le son précédent d'un pas est gardé ; les plus anciens sont effacés.
    La voix de la capsule (``voix.<langue>`` : moteur, nom, vitesse) est notée quand le passage porte sur tout le
    chapitre, ou quand la capsule n'en a pas encore : un passage sur quelques sections ne la change pas.

    Avec ``prevoir``, rien n'est fait : renvoie ``{refaits, raisons: {raison: nombre}, inchanges, ignores, manque,
    reglage}`` (ce que ferait la tâche, d'après les mêmes empreintes).
    """
    chap = F.lire(yaml_chap)
    dossier = yaml_chap.parent
    src = (chap.get("langues") or {}).get("source") or "fr"
    nom = nom or VOIX_DEFAUT.get(moteur, {}).get(langue.split("-")[0])
    if moteur != "essai" and not nom:
        raise SystemExit(f"Pas de voix par défaut pour {langue} avec {moteur} : la donner avec --voix")
    avant = reglage(chap, langue)
    retenir = not sections or not (chap.get("voix") or {}).get(langue)   # voix de la capsule : passage complet ou première voix
    m = None if prevoir else MOTEURS[moteur](nom, dossier.parent / "_voix", vitesse)
    table, origines = table_prononciation(yaml_chap, chap, langue)
    if origines and not prevoir:
        journal(f"  prononciation : {len(table)} mot(s) — " + " ; ".join(origines))
    n, manque, raisons, inchanges, ignores = 0, [], {}, 0, 0
    copie = [False]

    def ecrire():
        if not copie[0]:
            (dossier / "sauvegardes").mkdir(exist_ok=True)
            shutil.copy2(yaml_chap, dossier / "sauvegardes" / f"chapitre_{time.strftime('%Y%m%d_%H%M%S')}.yaml")
            copie[0] = True
        F.ecrire(chap, yaml_chap)

    for p in chap.get("parties") or []:
        for s in p.get("sections") or []:
            if sections and p.get("id") not in sections and s.get("id") not in sections:
                continue
            for q in s.get("pas") or []:
                if q.get("ecarte"):
                    continue
                textes = []
                source = q.setdefault("source", {}) if langue == src else None
                if langue == src:
                    if q.get("audio") and source.get("voix") != "synthese":
                        ignores += 1
                        continue                                # enregistrement de l'auteur : jamais remplacé
                    if not q.get("phrases") and F.texte(q.get("narration"), src).strip():
                        if prevoir:
                            textes = F.decouper_phrases(F.texte(q.get("narration"), src))
                        else:
                            q["phrases"] = [{"texte": t} for t in F.decouper_phrases(F.texte(q.get("narration"), src))]
                    if not prevoir or q.get("phrases"):
                        textes = [F.texte(ph.get("texte"), src) for ph in q.get("phrases") or []]
                    textes = [" ".join(t.replace("**", "").split()) for t in textes]
                    ancien_nom = source.get("voix_nom")
                else:
                    textes = _textes(q, langue)
                    ancien_nom = ((q.get("voix") or {}).get(langue) or {}).get("nom")
                if not textes or not all(textes):
                    if langue != src and q.get("phrases"):
                        manque.append(q.get("id"))
                    continue
                textes = [prononcer(t, table) for t in textes]   # sous-titres inchangés : seule la voix entend la correction
                emp = _empreinte(textes, moteur, nom or "", vitesse, _pauses(q, chap))
                deja = q.get("audio") if langue == src else ((q.get("voix") or {}).get(langue) or {}).get("audio")
                ancienne = source.get("voix_empreinte") if langue == src else ((q.get("voix") or {}).get(langue) or {}).get("empreinte")
                if deja and (dossier / deja).is_file() and ancienne == emp and not refaire:
                    inchanges += 1
                    continue
                raison = ("pas encore de voix" if not deja or not (dossier / deja).is_file() else
                          "voix changée" if ancien_nom and ancien_nom != (nom or moteur) else
                          "texte, vitesse ou pauses changés" if ancienne != emp else "refaire demandé")
                raisons[raison] = raisons.get(raison, 0) + 1
                if prevoir:
                    continue
                sil = silences_pas(q, chap, len(textes), langue, src)
                a, taux, temps = synthetiser(textes, m, sil)
                rel = f"audio/voix/{q['id']}.{langue}.{emp}.wav"           # nom propre à ce son (empreinte)
                S.ecrire_wav(dossier / rel, a, taux)
                duree = round(len(a) / taux, 2)
                avant_pas = _etat_voix(q, langue, src)              # gardé pour « revenir à la voix précédente »
                if langue == src:
                    if avant_pas:
                        source["voix_precedente"] = avant_pas
                    q["audio"], q["duree_s"] = rel, duree
                    for ph, (d, f) in zip(q["phrases"], temps):
                        ph["debut_s"], ph["fin_s"] = d, f
                    CAL.appliquer_pas(q, chap)                  # les objets accrochés suivent la nouvelle voix
                    q.pop("narration", None)
                    source.update({"voix": "synthese", "voix_moteur": moteur, "voix_nom": nom or moteur,
                                   "voix_vitesse": vitesse, "voix_empreinte": emp})
                else:
                    q.setdefault("voix", {})[langue] = {"audio": rel, "duree_s": duree, "phrases": temps, "moteur": moteur,
                                                         "nom": nom or moteur, "vitesse": vitesse, "empreinte": emp,
                                                         "date": time.strftime("%Y-%m-%d")}
                    if avant_pas:
                        q["voix"][langue]["precedente"] = avant_pas
                if retenir:
                    chap.setdefault("voix", {})[langue] = {"moteur": moteur, "nom": nom or moteur, "vitesse": vitesse}
                ecrire()                                        # après chaque pas : une tâche arrêtée ne laisse rien de faux
                _menage(dossier, q["id"], langue, garder={rel, deja})
                n += 1
                journal(f"  {q['id']} ({langue}) : {len(textes)} phrase(s), {duree:.1f} s")
    if prevoir:
        return {"refaits": sum(raisons.values()), "raisons": raisons, "inchanges": inchanges, "ignores": ignores,
                "manque": len(manque), "reglage": avant, "voulu": {"moteur": moteur, "nom": nom or moteur, "vitesse": vitesse},
                "retenue": retenir, "melange": melange(chap, langue)}
    if manque:
        journal(f"  {len(manque)} pas sans traduction complète en {langue} (non faits) : {', '.join(manque[:10])}"
                + (" …" if len(manque) > 10 else "") + f" — « capsuleforge traduire {dossier.name} --langue {langue} »")
    voulu = {"moteur": moteur, "nom": nom or moteur, "vitesse": vitesse}
    if retenir and (chap.get("voix") or {}).get(langue) != voulu and not n and inchanges:   # tout était déjà fait avec cette voix
        chap.setdefault("voix", {})[langue] = voulu
        ecrire()
    journal(f"  {n} pas synthétisé(s) en {langue} ({moteur}{' · ' + nom if nom else ''}, vitesse {vitesse:g})")
    return n


def _texte_pas(q: dict, langue: str, src: str) -> str:
    """Empreinte du texte dit d'un pas dans une langue (une voix précédente ne revient que sur le même texte)."""
    if langue == src:
        t = [F.texte(ph.get("texte"), src) for ph in q.get("phrases") or []]
    else:
        t = _textes(q, langue) or []
    return hashlib.sha1("\n".join(" ".join(str(x or "").split()) for x in t).encode("utf-8")).hexdigest()[:12]


def _etat_voix(q: dict, langue: str, src: str) -> dict | None:
    """Voix actuelle d'un pas dans une langue (son, durée, instants des phrases, voix, empreinte, texte), ou ``None``."""
    e = _etat_voix_(q, langue, src)
    if e:
        e["texte"] = _texte_pas(q, langue, src)
    return e


def _etat_voix_(q: dict, langue: str, src: str) -> dict | None:
    if langue == src:
        x = q.get("source") or {}
        if x.get("voix") != "synthese" or not q.get("audio"):
            return None
        return {"audio": q["audio"], "duree_s": q.get("duree_s"),
                "phrases": [[ph.get("debut_s"), ph.get("fin_s")] for ph in q.get("phrases") or []],
                "moteur": x.get("voix_moteur"), "nom": x.get("voix_nom"), "vitesse": x.get("voix_vitesse"),
                "empreinte": x.get("voix_empreinte")}
    v = (q.get("voix") or {}).get(langue) or {}
    if not v.get("audio"):
        return None
    return {k: v.get(k) for k in ("audio", "duree_s", "phrases", "moteur", "nom", "vitesse", "empreinte", "date")}


def revenir(yaml_chap: Path, langue: str, sections: set | None = None, journal=print, prevoir: bool = False):
    """Remet chaque pas (dans ``sections``, ou partout) sur sa voix précédente, gardée au dernier passage : son,
    durée, instants des phrases (les objets accrochés suivent), voix et empreinte. La voix actuelle devient à son
    tour la précédente : revenir deux fois rétablit la voix d'avant. Un pas sans voix précédente, ou dont le son
    précédent n'existe plus, ne change pas. Renvoie le nombre de pas remis ; avec ``prevoir`` :
    ``{revenus, voix: {nom: nombre}, sans}`` sans rien changer."""
    chap = F.lire(yaml_chap)
    dossier = yaml_chap.parent
    src = (chap.get("langues") or {}).get("source") or "fr"
    n, sans, voix_ = 0, 0, {}
    copie = [False]
    for p in chap.get("parties") or []:
        for s in p.get("sections") or []:
            if sections and p.get("id") not in sections and s.get("id") not in sections:
                continue
            for q in s.get("pas") or []:
                if q.get("ecarte"):
                    continue
                actuel = _etat_voix(q, langue, src)
                prec = ((q.get("source") or {}).get("voix_precedente") if langue == src
                        else ((q.get("voix") or {}).get(langue) or {}).get("precedente"))
                if not actuel:
                    continue
                if not prec or not prec.get("audio") or not (dossier / prec["audio"]).is_file() \
                        or prec.get("texte") != _texte_pas(q, langue, src):
                    sans += 1                                   # rien de gardé, ou texte changé depuis
                    continue
                voix_[prec.get("nom") or "?"] = voix_.get(prec.get("nom") or "?", 0) + 1
                if prevoir:
                    continue
                if langue == src:
                    x = q["source"]
                    q["audio"], q["duree_s"] = prec["audio"], prec.get("duree_s")
                    for ph, (d, f) in zip(q["phrases"], prec.get("phrases") or []):
                        ph["debut_s"], ph["fin_s"] = d, f
                    CAL.appliquer_pas(q, chap)
                    x.update({"voix_moteur": prec.get("moteur"), "voix_nom": prec.get("nom"),
                              "voix_empreinte": prec.get("empreinte"), "voix_precedente": actuel})
                    if prec.get("vitesse") is not None:
                        x["voix_vitesse"] = prec["vitesse"]
                    else:
                        x.pop("voix_vitesse", None)
                else:
                    q["voix"][langue] = {k: v for k, v in prec.items() if v is not None}
                    q["voix"][langue]["precedente"] = actuel
                if not copie[0]:
                    (dossier / "sauvegardes").mkdir(exist_ok=True)
                    shutil.copy2(yaml_chap, dossier / "sauvegardes" / f"chapitre_{time.strftime('%Y%m%d_%H%M%S')}.yaml")
                    copie[0] = True
                F.ecrire(chap, yaml_chap)                       # après chaque pas, comme la synthèse
                n += 1
                journal(f"  {q.get('id')} ({langue}) : {actuel.get('nom')} → {prec.get('nom')}")
    if prevoir:
        return {"revenus": sum(voix_.values()), "voix": voix_, "sans": sans}
    if n and not sections:                                       # tout le chapitre : la voix de la capsule suit
        chap.setdefault("voix", {}).pop(langue, None)
        r = reglage(chap, langue)
        if r["origine"] == "pas":
            chap["voix"][langue] = {"moteur": r["moteur"], "nom": r["nom"], "vitesse": r["vitesse"]}
        F.ecrire(chap, yaml_chap)
    journal(f"  {n} pas revenu(s) à leur voix précédente en {langue}" + (f" ; {sans} sans voix précédente" if sans else ""))
    return n


def _menage(dossier: Path, pas: str, langue: str, garder: set) -> None:
    """Efface les sons d'un pas dans une langue, sauf le nouveau et le précédent (gardé pour revenir en arrière)."""
    for f in (dossier / "audio" / "voix").glob(f"{pas}.{langue}.*wav"):
        rel = f"audio/voix/{f.name}"
        if rel not in garder and (f.name == f"{pas}.{langue}.wav" or re.fullmatch(re.escape(f"{pas}.{langue}.") + r"[0-9a-f]{12}\.wav", f.name)):
            try:
                f.unlink()
            except OSError:
                pass


def recaler(t: float, src: list[list[float]], cible: list[list[float]], d_src: float, d_cible: float) -> float:
    """Convertit un instant du son d'origine en instant du son traduit (linéaire par morceaux entre les bornes des phrases)."""
    ax = [0.0] + [x for d, f in src for x in (d, f)] + [d_src]
    ay = [0.0] + [y for d, f in cible for y in (d, f)] + [d_cible]
    # bornes croissantes (phrases qui se chevauchent dans l'original)
    for i in range(1, len(ax)):
        ax[i], ay[i] = max(ax[i], ax[i - 1]), max(ay[i], ay[i - 1])
    return float(np.interp(t, ax, ay))
