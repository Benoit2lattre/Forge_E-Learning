"""Glossaire d'un cours (``data/cours/<cours>/glossaire.yaml``, format ``forge-glossaire/1``) et écarts de traduction.

Les relecteurs de traduction (capsule, exercices, questions) montrent, sous chaque texte, les termes du glossaire
qu'il contient et leur traduction retenue. Un **écart** est signalé quand la traduction ne contient aucune forme
admise du terme, ou contient une forme interdite. Un écart n'est pas une faute : le relecteur y répond

- « normal ici » : accepté pour ce texte, tant que le texte (français et traduction) ne change pas ; ne compte pas ;
- « à revoir pour le glossaire » : gardé avec son contexte jusqu'à ce que l'enseignant le classe, depuis l'écran
  Cours de l'Atelier (ajouter une traduction, créer une entrée, noter, ou ne rien changer).

Ces réponses vivent dans ``glossaire_ecarts.yaml``, à côté du glossaire.

Recherche :

- formes françaises : majuscules, pluriel (-s, -x sur chaque mot), élision (l', d'), trait d'union ou espace ;
- traductions admises : majuscules, pluriel (-s, -es) ; une forme interdite est cherchée telle quelle ;
- **l'expression la plus longue l'emporte** : dans « optimisation sous contraintes » (si elle a son entrée), l'entrée
  « contrainte » ne s'applique pas ; une forme interdite comprise dans une traduction admise d'un autre terme du
  texte ne compte pas ;
- formules (``$…$``), expressions ``{=…}``, balises (``<1>``, ``<b>``) ignorées ; ``controle: non`` : jamais cherchée.

    import glossaire as GL
    ctx = GL.pour_fichier(chemin_du_chapitre, "en")          # None : pas de glossaire pour ce fichier ou cette langue
    ctx.termes(src, cible, outil="capsule", fichier=f, cle="pas/d03/phrase/2")   # pour le relecteur
    GL.decider(ctx.cours, {...})                              # réponse à un écart

Licence : GPL v3.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import re
import threading
from pathlib import Path

import chemins

FORMAT = "forge-glossaire/1"
FORMAT_ECARTS = "forge-glossaire-ecarts/1"
DECISIONS = ("normal", "a_revoir")
_VERROU = threading.Lock()
_CACHE: dict = {}


def _yaml():
    import yaml
    return yaml


def _cours():
    import sys
    sys.path.insert(0, str(chemins.SCRIPTS / "forge"))
    import cours as K
    return K


def rel(p) -> str:
    try:
        return Path(p).resolve().relative_to(chemins.RACINE.resolve()).as_posix()
    except (ValueError, AttributeError):
        return Path(p).as_posix()


# --------------------------------------------------------------------------------------------- recherche
def normal(t) -> str:
    """Texte où chercher : espaces insécables, apostrophe typographique ; formules, ``{=…}`` et balises retirées."""
    t = str(t or "").replace(" ", " ").replace(" ", " ").replace("’", "'")
    return re.sub(r"\$\$.*?\$\$|\$[^$\n]*\$|\\\(.*?\\\)|\{=[^{}]*\}|</?\d+>|<[^>]+>", " ", t, flags=re.S)


def _motif(forme: str, pluriel: str) -> re.Pattern:
    mots = str(forme).replace("’", "'").split()
    parts = [re.escape(m) + (pluriel if re.fullmatch(r"[^\W\d_]{3,}", m) else "") for m in mots]
    return re.compile(r"(?<!\w)" + r"[\s\-]+".join(parts) + r"(?!\w)", re.I)


def _liste(v) -> list[str]:
    if v is None:
        return []
    return [str(x) for x in (v if isinstance(v, list) else [v]) if str(x).strip()]


class Glossaire:
    def __init__(self, doc: dict, chemin: Path | None = None):
        self.chemin = chemin
        self.langues = [str(x) for x in doc.get("langues") or ["fr", "en"]]
        self.termes = []
        for t in doc.get("termes") or []:
            if not isinstance(t, dict) or not t.get("id"):
                continue
            e = {"id": str(t["id"]), "fr": _liste(t.get("fr")), "en": _liste(t.get("en")), "interdit": _liste(t.get("interdit")),
                 "note": str(t.get("note") or ""), "domaine": str(t.get("domaine") or ""),
                 "controle": str(t.get("controle", "oui")).lower() not in ("non", "false", "no", "0")}
            e["_fr"] = [_motif(f, "(?:s|x)?") for f in e["fr"]]
            e["_en"] = [_motif(f, "(?:s|es)?") for f in e["en"]]
            e["_int"] = [_motif(f, "") for f in e["interdit"]]
            self.termes.append(e)

    def analyser(self, source, cible) -> list[dict]:
        """Termes du glossaire présents dans ``source`` (l'expression la plus longue l'emporte), chacun avec son état
        dans ``cible`` : ``{terme, trouve (forme française), admises, interdits, note, ok, ecart}``. Sans traduction
        (``cible`` vide), les termes sont donnés sans écart."""
        s, c = normal(source), normal(cible)
        trouves = []
        for e in self.termes:
            if e["controle"]:
                for m_ in e["_fr"]:
                    trouves += [(m.start(), m.end(), e, m.group(0)) for m in m_.finditer(s)]
        trouves.sort(key=lambda x: (-(x[1] - x[0]), x[0]))
        pris, vus = [], {}
        for a, b, e, f in trouves:
            if any(a < y and x < b for x, y in pris):
                continue
            pris.append((a, b))
            vus.setdefault(e["id"], (a, e, f))
        termes = [x[1:] for x in sorted(vus.values(), key=lambda x: x[0])]
        couvert = [(m.start(), m.end()) for e, _ in termes for p in e["_en"] for m in p.finditer(c)]
        out = []
        for e, f in termes:
            ok = any(p.search(c) for p in e["_en"])
            inter = sorted({m.group(0) for p in e["_int"] for m in p.finditer(c)
                            if not any(x <= m.start() and m.end() <= y for x, y in couvert)})
            out.append({"terme": e["id"], "trouve": f, "admises": e["en"], "interdits": inter, "note": e["note"],
                        "ok": ok and not inter, "ecart": bool(c.strip()) and (not ok or bool(inter))})
        return out


def fichier(dossier_cours: Path) -> Path:
    return Path(dossier_cours) / "glossaire.yaml"


def fichier_ecarts(dossier_cours: Path) -> Path:
    return Path(dossier_cours) / "glossaire_ecarts.yaml"


def charger(dossier_cours: Path) -> Glossaire | None:
    """Glossaire du cours (gardé en mémoire tant que le fichier ne change pas), ou ``None``."""
    f = fichier(dossier_cours)
    if not f.is_file():
        return None
    cle, mt = str(f.resolve()), f.stat().st_mtime
    if _CACHE.get(cle, (None, None))[0] != mt:
        doc = _yaml().safe_load(f.read_text(encoding="utf-8")) or {}
        _CACHE[cle] = (mt, Glossaire(doc, f) if str(doc.get("format", "")).startswith("forge-glossaire/1") else None)
    return _CACHE[cle][1]


# --------------------------------------------------------------------------------------------- écarts
def _maintenant() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


def empreinte(source, cible) -> str:
    return hashlib.md5(f"{' '.join(str(source or '').split())}\n{' '.join(str(cible or '').split())}".encode("utf-8")).hexdigest()[:10]


def ident(outil: str, fichier_: str, cle: str, terme: str) -> str:
    return "e" + hashlib.md5(f"{outil}|{fichier_}|{cle}|{terme}".encode("utf-8")).hexdigest()[:10]


def lire_ecarts(dossier_cours: Path) -> list[dict]:
    f = fichier_ecarts(dossier_cours)
    if not f.is_file():
        return []
    return list((_yaml().safe_load(f.read_text(encoding="utf-8")) or {}).get("ecarts") or [])


def ecrire_ecarts(dossier_cours: Path, ecarts: list[dict]) -> None:
    f = fichier_ecarts(dossier_cours)
    tete = ("# Écarts au glossaire relevés en relecture de traduction (voir scripts/commun/glossaire.py).\n"
            "# decision : normal (accepté pour ce texte tant qu'il ne change pas) | a_revoir (à revoir pour le glossaire)\n"
            "# | classe (revu : voir « suite »). Révision depuis l'écran Cours de l'Atelier.\n")
    texte = tete + _yaml().safe_dump({"format": FORMAT_ECARTS, "ecarts": ecarts}, allow_unicode=True, sort_keys=False, width=110)
    if f.is_file() and f.read_text(encoding="utf-8") == texte:
        return
    f.write_text(texte, encoding="utf-8", newline="\n")


def decider(dossier_cours: Path, x: dict) -> dict:
    """Réponse à un écart : ``x`` = ``{outil, fichier, cle, terme, source, cible, decision}`` ; ``decision`` :
    ``normal``, ``a_revoir`` ou ``aucune`` (retire la réponse). Renvoie l'écart enregistré (ou ``{}``)."""
    d = str(x.get("decision") or "")
    if d not in DECISIONS + ("aucune",):
        raise ValueError("décision inconnue")
    i = ident(x["outil"], x["fichier"], x["cle"], x["terme"])
    with _VERROU:
        ecarts = [e for e in lire_ecarts(dossier_cours) if e.get("id") != i or e.get("decision") == "classe"]
        if d == "aucune":
            ecrire_ecarts(dossier_cours, ecarts)
            return {}
        e = {"id": i, "terme": x["terme"], "decision": d, "date": _maintenant(), "outil": x["outil"], "fichier": x["fichier"],
             "cle": x["cle"], "fr": " ".join(str(x.get("source") or "").split()), "en": " ".join(str(x.get("cible") or "").split()),
             "empreinte": empreinte(x.get("source"), x.get("cible"))}
        ecarts.append(e)
        ecrire_ecarts(dossier_cours, ecarts)
        return e


def a_revoir(dossier_cours: Path) -> list[dict]:
    """Écarts à revoir pour le glossaire (les seuls qui comptent)."""
    return [e for e in lire_ecarts(dossier_cours) if e.get("decision") == "a_revoir"]


def classer(dossier_cours: Path, ident_: str, suite: str) -> dict:
    """Écart revu : gardé pour mémoire (``decision: classe``, avec ce qui en a été fait)."""
    with _VERROU:
        ecarts = lire_ecarts(dossier_cours)
        for e in ecarts:
            if e.get("id") == ident_ and e.get("decision") == "a_revoir":
                e.update(decision="classe", suite=str(suite or "")[:300], classe_le=_maintenant())
                ecrire_ecarts(dossier_cours, ecarts)
                return e
    raise ValueError("écart inconnu ou déjà classé")


# --------------------------------------------------------------------------------------------- pour un relecteur
class Contexte:
    """Glossaire d'un cours vu depuis un fichier relu (chapitre, fiche, classeur), dans une langue."""

    def __init__(self, cours: str, dossier: Path, gl: Glossaire, langue: str):
        self.cours, self.dossier, self.gl, self.langue = cours, Path(dossier), gl, langue
        self._decisions = None

    def decisions(self) -> dict:
        if self._decisions is None:
            self._decisions = {e["id"]: e for e in lire_ecarts(self.dossier) if e.get("decision") in DECISIONS}
        return self._decisions

    def termes(self, source, cible, outil: str, fichier_: str, cle: str) -> list[dict]:
        """Termes d'un texte pour le relecteur ; chaque écart porte la réponse déjà donnée (``reponse`` : ``normal``,
        valable tant que le texte n'a pas changé, ou ``a_revoir``) ; ``a_repondre`` : écart sans réponse."""
        out = self.gl.analyser(source, cible)
        dec = self.decisions()
        emp = empreinte(source, cible)
        for t in out:
            e = dec.get(ident(outil, fichier_, cle, t["terme"]))
            r = None
            if e and t["ecart"]:
                r = e["decision"] if (e["decision"] == "a_revoir" or e.get("empreinte") == emp) else None
            t["reponse"] = r
            t["a_repondre"] = t["ecart"] and r is None
        return out

    def decider(self, x: dict) -> dict:
        self._decisions = None
        return decider(self.dossier, x)


def pour_cours(nom: str, langue: str) -> Contexte | None:
    try:
        K = _cours()
        d = K.dossier_cours(K.trouver(nom))
    except Exception:
        return None
    gl = charger(d)
    if not gl or langue not in gl.langues or langue == gl.langues[0]:
        return None
    return Contexte(nom, d, gl, langue)


def pour_fichier(chemin, langue: str) -> Contexte | None:
    """Glossaire du premier cours qui contient ``chemin`` et en a un pour ``langue`` ; ``None`` sinon."""
    try:
        noms = _cours().Index().de(chemin)
    except Exception:
        return None
    for nom in noms:
        c = pour_cours(nom, langue)
        if c:
            return c
    return None


def compte(nom: str) -> int:
    """Nombre d'écarts à revoir pour le glossaire du cours ``nom``."""
    try:
        K = _cours()
        return len(a_revoir(K.dossier_cours(K.trouver(nom))))
    except Exception:
        return 0


# --------------------------------------------------------------------------------------------- relecteurs (serveurs locaux)
BLOC = Path(__file__).resolve().with_name("glossaire_relecteur.html")


def avec_bloc(page) -> bytes:
    """Page d'un relecteur avec le bloc « glossaire » (styles et script ``Glossaire``) avant ``</body>``."""
    t = page.decode("utf-8") if isinstance(page, bytes) else str(page)
    b = BLOC.read_text(encoding="utf-8") if BLOC.is_file() else ""
    i = t.rfind("</body>")
    return (t[:i] + b + t[i:] if i >= 0 else t + b).encode("utf-8")


def api(ctx: Contexte | None, outil: str, fichier_: str, nom: str, data: dict) -> dict | None:
    """Requêtes ``POST /api/glossaire`` (termes d'un texte) et ``/api/glossaire_decider`` (réponse à un écart) d'un
    relecteur ; ``None`` pour une autre requête. Sans glossaire : ``{ok, absent}``."""
    if nom not in ("glossaire", "glossaire_decider"):
        return None
    if ctx is None:
        return {"ok": True, "absent": True, "termes": []}
    cle, src, cib = str(data.get("cle") or ""), str(data.get("source") or ""), str(data.get("cible") or "")
    try:
        if nom == "glossaire_decider":
            ctx.decider({"outil": outil, "fichier": fichier_, "cle": cle, "terme": str(data.get("terme") or ""),
                         "source": src, "cible": cib, "decision": data.get("decision")})
        return {"ok": True, "termes": ctx.termes(src, cib, outil, fichier_, cle), "a_revoir": len(a_revoir(ctx.dossier))}
    except (ValueError, KeyError, OSError) as e:
        return {"ok": False, "message": str(e)}


def compter(ctx: Contexte | None, outil: str, fichier_: str, textes) -> dict:
    """``{clé: nombre d'écarts sans réponse}`` pour ``textes`` = ``[(clé, source, cible)]`` (liste du relecteur)."""
    if ctx is None:
        return {}
    out = {}
    for cle, src, cib in textes:
        n = sum(1 for t in ctx.termes(src, cib, outil, fichier_, cle) if t["a_repondre"])
        if n:
            out[cle] = n
    return out
