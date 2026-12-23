"""Glossaire d'un cours (``data/cours/<cours>/glossaire.yaml``, format ``forge-glossaire/1``) et écarts de traduction.

Les relecteurs de traduction (capsule, exercices, questions) montrent, sous chaque texte, les termes du glossaire
qu'il contient et leur traduction retenue. Un **écart** est signalé quand la traduction contient moins de formes
admises du terme que le texte n'a de fois le terme, ou contient une forme interdite. Un écart n'est pas une faute : le relecteur y répond

- « normal ici » : accepté pour ce texte, tant que le texte (français et traduction) ne change pas ; ne compte pas ;
- « à revoir pour le glossaire » : gardé avec son contexte jusqu'à ce que l'enseignant le classe, depuis l'écran
  Cours de l'Atelier (ajouter une traduction, créer une entrée, noter, ou ne rien changer).

Ces réponses vivent dans ``glossaire_ecarts.yaml``, à côté du glossaire.

Recherche :

- formes françaises : majuscules, pluriel (-s, -x sur chaque mot), féminin (-e, -es ; -eux → -euse, -if → -ive,
  -el → -elle, -en → -enne, -on → -onne, -er → -ère, -et → -ette), élision (l', d'), trait d'union ou espace :
  une entrée s'écrit au masculin singulier (« contracté » trouve « contractée », « contractés ») ;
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


FEMININS = (("eux", "euse"), ("if", "ive"), ("el", "elle"), ("en", "enne"), ("on", "onne"), ("er", "ère"), ("et", "ette"))


def _mot(m: str, pluriel: str, feminin: bool) -> str:
    """Motif d'un mot : tel quel, au pluriel, et (français) au féminin."""
    if not re.fullmatch(r"[^\W\d_]{3,}", m):
        return re.escape(m)
    if not feminin:
        return re.escape(m) + pluriel
    alts = [re.escape(m) + "(?:e?(?:s|x)?)"]
    alts += [re.escape(m[:-len(a)]) + b + "s?" for a, b in FEMININS if m.lower().endswith(a) and len(m) > len(a) + 1]
    return "(?:" + "|".join(alts) + ")"


def _motif(forme: str, pluriel: str, feminin: bool = False) -> re.Pattern:
    mots = str(forme).replace("’", "'").split()
    parts = [_mot(m, pluriel, feminin) for m in mots]
    return re.compile(r"(?<!\w)" + r"[\s\-]+".join(parts) + r"(?!\w)", re.I)


def _compter(motifs: list, texte: str) -> int:
    """Nombre de passages de ``texte`` qui suivent un des motifs (« frame of reference » compte une fois, pas deux)."""
    pris = []
    for a, b in sorted({m.span() for p in motifs for m in p.finditer(texte)}, key=lambda x: (x[0] - x[1], x[0])):
        if not any(a < y and x < b for x, y in pris):
            pris.append((a, b))
    return len(pris)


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
            e["_fr"] = [_motif(f, "(?:s|x)?", feminin=True) for f in e["fr"]]
            e["_en"] = [_motif(f, "(?:s|es)?") for f in e["en"]]
            e["_int"] = [_motif(f, "") for f in e["interdit"]]
            self.termes.append(e)

    def analyser(self, source, cible) -> list[dict]:
        """Termes du glossaire présents dans ``source`` (l'expression la plus longue l'emporte), chacun avec son état
        dans ``cible`` : ``{terme, trouve (forme française), admises, interdits, note, ok, ecart, fois, traduits}``.
        ``fois`` : nombre de fois où le terme est dans ``source`` ; ``traduits`` : nombre de formes admises dans
        ``cible``. Écart si
        ``traduits < fois`` : un terme répété doit être traduit chaque fois. Sans traduction (``cible`` vide), les
        termes sont donnés sans écart."""
        s, c = normal(source), normal(cible)
        trouves = []
        for e in self.termes:
            if e["controle"]:
                for m_ in e["_fr"]:
                    trouves += [(m.start(), m.end(), e, m.group(0)) for m in m_.finditer(s)]
        trouves.sort(key=lambda x: (-(x[1] - x[0]), x[0]))
        pris, vus, fois = [], {}, {}
        for a, b, e, f in trouves:
            if any(a < y and x < b for x, y in pris):
                continue
            pris.append((a, b))
            fois[e["id"]] = fois.get(e["id"], 0) + 1
            if e["id"] not in vus or a < vus[e["id"]][0]:
                vus[e["id"]] = (a, e, f)
        termes = [x[1:] for x in sorted(vus.values(), key=lambda x: x[0])]
        couvert = [(m.start(), m.end()) for e, _ in termes for p in e["_en"] for m in p.finditer(c)]
        out = []
        for e, f in termes:
            n, k = fois[e["id"]], _compter(e["_en"], c)
            ok = k >= n
            inter = sorted({m.group(0) for p in e["_int"] for m in p.finditer(c)
                            if not any(x <= m.start() and m.end() <= y for x, y in couvert)})
            out.append({"terme": e["id"], "trouve": f, "admises": e["en"], "interdits": inter, "note": e["note"],
                        "fois": n, "traduits": min(k, n),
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
BLOCS = [Path(__file__).resolve().with_name(n) for n in ("glossaire_relecteur.html", "ailleurs_relecteur.html",
                                                         "pretraduire_relecteur.html")]


def avec_bloc(page) -> bytes:
    """Page d'un relecteur avec les blocs communs (styles et scripts ``Glossaire`` et ``Ailleurs``) avant ``</body>``."""
    t = page.decode("utf-8") if isinstance(page, bytes) else str(page)
    b = "".join(f.read_text(encoding="utf-8") for f in BLOCS if f.is_file())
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


# --------------------------------------------------------------------------------------------- révision du glossaire
# Le glossaire est un fichier écrit à la main (une entrée par ligne, commentaires) : on le modifie à l'endroit voulu,
# sans le réécrire, puis on vérifie qu'il se relit comme prévu ; sinon rien n'est écrit. Une copie est faite avant.
def _fin_valeur(t: str, i: int) -> int:
    """Fin de la valeur YAML (style « flow ») qui commence en ``i`` : chaîne, liste, ou mot jusqu'à , } ou ]."""
    n = len(t)
    while i < n and t[i] in " \t\r\n":
        i += 1
    if i < n and t[i] in "\"'":
        q, j = t[i], i + 1
        while j < n:
            if q == '"' and t[j] == "\\":
                j += 2
                continue
            if t[j] == q:
                if q == "'" and j + 1 < n and t[j + 1] == "'":
                    j += 2
                    continue
                return j + 1
            j += 1
        return n
    prof, j = 0, i
    while j < n:
        c = t[j]
        if c in "\"'" and prof:
            j = _fin_valeur(t, j)
            continue
        if c in "[{":
            prof += 1
        elif c in "]}":
            if prof == 0:
                return j
            prof -= 1
            if prof == 0 and t[i] in "[{":
                return j + 1
        elif c == "," and prof == 0:
            return j
        j += 1
    return n


def _entree(t: str, ident_: str) -> tuple[int, int]:
    """Position ``{ … }`` de l'entrée ``ident_`` dans le texte du glossaire."""
    m = re.search(r"-\s*\{\s*id:\s*['\"]?" + re.escape(ident_) + r"['\"]?\s*,", t)
    if not m:
        raise ValueError(f"entrée « {ident_} » introuvable dans le glossaire")
    a = t.index("{", m.start())
    return a, _fin_valeur(t, a)


def _champs(t: str, a: int, b: int) -> dict:
    """``{clé: (début, fin)}`` des valeurs de l'entrée ``t[a:b]`` (``{clé: valeur, …}``)."""
    out, i = {}, a + 1
    while i < b - 1:
        m = re.compile(r"\s*([\w-]+)\s*:\s*").match(t, i)
        if not m:
            break
        d = m.end()
        f = _fin_valeur(t, d)
        out[m.group(1)] = (d, f)
        i = f + 1 if f < b and t[f] == "," else f
    return out


def _yaml_mot(v: str) -> str:
    """Valeur YAML courte : telle quelle si c'est sans danger, sinon entre guillemets."""
    v = " ".join(str(v).split())
    if v and re.fullmatch(r"[^\s,:\[\]{}#&*!|>'\"%@`-][^,:\[\]{}#]*", v) and v.lower() not in ("oui", "non", "yes", "no", "true", "false", "null", "on", "off"):
        return v.rstrip()
    return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _sauver(dossier_cours: Path, texte: str, verifier) -> None:
    """Écrit le glossaire si ``verifier(doc)`` accepte le texte relu ; copie l'ancien dans ``_sauvegardes/``."""
    f = fichier(dossier_cours)
    doc = _yaml().safe_load(texte) or {}
    verifier(doc)
    d = Path(dossier_cours) / "_sauvegardes"
    d.mkdir(exist_ok=True)
    (d / f"glossaire_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml").write_bytes(f.read_bytes())
    f.write_bytes(texte.encode("utf-8"))
    _CACHE.pop(str(f.resolve()), None)


def _lire_texte(dossier_cours: Path) -> tuple[str, str]:
    raw = fichier(dossier_cours).read_bytes().decode("utf-8")
    return raw.replace("\r\n", "\n"), ("\r\n" if "\r\n" in raw else "\n")


def _terme(doc: dict, ident_: str) -> dict:
    t = next((x for x in doc.get("termes") or [] if str(x.get("id")) == ident_), None)
    if t is None:
        raise ValueError("le glossaire relu ne contient plus l'entrée " + ident_)
    return t


def ajouter_liste(dossier_cours: Path, ident_: str, champ: str, valeur: str) -> None:
    """Ajoute ``valeur`` à la liste ``champ`` (``en``, ``fr``, ``interdit``) de l'entrée ``ident_``."""
    valeur = " ".join(str(valeur or "").split())
    if not valeur:
        raise ValueError("rien à ajouter")
    t, nl = _lire_texte(dossier_cours)
    a, b = _entree(t, ident_)
    ch = _champs(t, a, b)
    if champ in ch:
        d, f = ch[champ]
        v = t[d:f].rstrip()
        if v.startswith("["):
            k = d + v.rindex("]")
            sep = "" if not v[1:-1].strip() else ", "
            t = t[:k] + sep + _yaml_mot(valeur) + t[k:]
        else:                                              # valeur seule : devient une liste
            t = t[:d] + "[" + v + ", " + _yaml_mot(valeur) + "]" + t[d + len(v):]
    else:
        k = ch["en"][1] if "en" in ch else ch["fr"][1] if "fr" in ch else b - 1
        t = t[:k] + f", {champ}: [{_yaml_mot(valeur)}]" + t[k:]

    def verifier(doc):
        x = _terme(doc, ident_)
        if valeur not in _liste(x.get(champ)):
            raise ValueError("modification non relue : rien n'est écrit")
    _sauver(dossier_cours, t.replace("\n", nl), verifier)


def ajouter_note(dossier_cours: Path, ident_: str, note: str) -> None:
    """Complète la note de l'entrée (« ancienne note ; nouvelle »), ou la crée."""
    note = " ".join(str(note or "").split())
    if not note:
        raise ValueError("note vide")
    t, nl = _lire_texte(dossier_cours)
    a, b = _entree(t, ident_)
    ch = _champs(t, a, b)
    doc = _yaml().safe_load(t) or {}
    ancienne = str(_terme(doc, ident_).get("note") or "")
    texte = (ancienne + " ; " + note) if ancienne else note
    v = '"' + texte.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if "note" in ch:
        d, f = ch["note"]
        t = t[:d] + v + t[f:]
    else:
        k = b - 1
        while t[k - 1] in " \n":
            k -= 1
        t = t[:k] + f", note: {v}" + t[k:]

    def verifier(doc):
        if str(_terme(doc, ident_).get("note") or "") != texte:
            raise ValueError("modification non relue : rien n'est écrit")
    _sauver(dossier_cours, t.replace("\n", nl), verifier)


def _slug(t: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40] or "terme"


def creer_entree(dossier_cours: Path, fr: list, en: list, note: str = "", domaine: str = "commun", interdit: list | None = None) -> str:
    """Ajoute une entrée à la fin du glossaire ; renvoie son identifiant."""
    fr, en = [" ".join(x.split()) for x in fr if str(x).strip()], [" ".join(x.split()) for x in en if str(x).strip()]
    interdit = [" ".join(x.split()) for x in interdit or [] if str(x).strip()]
    if not fr or not en:
        raise ValueError("une entrée a besoin d'au moins une forme française et une traduction")
    if domaine not in ("math", "meca", "phy", "commun"):
        raise ValueError("domaine inconnu")
    t, nl = _lire_texte(dossier_cours)
    doc = _yaml().safe_load(t) or {}
    pris = {str(x.get("id")) for x in doc.get("termes") or []}
    base = _slug(fr[0])
    ident_, k = base, 2
    while ident_ in pris:
        ident_, k = f"{base}-{k}", k + 1
    liste = lambda xs: "[" + ", ".join(_yaml_mot(x) for x in xs) + "]"
    ligne = (f"  - {{id: {ident_}, fr: {liste(fr)}, en: {liste(en)}" + (f", interdit: {liste(interdit)}" if interdit else "")
             + f", domaine: {domaine}, source: révision, relu: true"
             + (', note: "' + " ".join(note.split()).replace("\\", "\\\\").replace('"', '\\"') + '"' if note.strip() else "") + "}")
    t = t.rstrip("\n") + "\n" + ligne + "\n"

    def verifier(doc):
        x = _terme(doc, ident_)
        if _liste(x.get("fr")) != fr or _liste(x.get("en")) != en:
            raise ValueError("entrée non relue : rien n'est écrit")
    _sauver(dossier_cours, t.replace("\n", nl), verifier)
    return ident_


def resume(dossier_cours: Path) -> dict:
    """Pour l'écran Cours : glossaire présent, nombre d'entrées, écarts à revoir (avec l'entrée qu'ils citent)."""
    gl = charger(dossier_cours)
    if not gl:
        return {"present": fichier(dossier_cours).is_file(), "termes": 0, "a_revoir": [], "fichier": rel(fichier(dossier_cours))}
    par = {t["id"]: t for t in gl.termes}
    ecarts = []
    for e in a_revoir(dossier_cours):
        t = par.get(e.get("terme"), {})
        ecarts.append({**{k: e.get(k) for k in ("id", "terme", "outil", "fichier", "cle", "fr", "en", "date")},
                       "formes": t.get("fr", []), "admises": t.get("en", []), "interdits": t.get("interdit", []), "note": t.get("note", ""),
                       "domaine": t.get("domaine", ""), "trouves": gl.analyser(e.get("fr"), e.get("en"))})
    return {"present": True, "termes": len(gl.termes), "a_revoir": ecarts, "fichier": rel(fichier(dossier_cours))}


def reviser(dossier_cours: Path, p: dict) -> dict:
    """Révision d'un écart (écran Cours) : ``{id, choix, …}`` ; ``choix`` : ``traduction`` (``valeur`` ajoutée aux
    traductions admises de l'entrée), ``interdit`` (``valeur`` ajoutée aux formes interdites), ``note`` (``valeur``),
    ``entree`` (``fr``, ``en``, ``interdit``, ``note``, ``domaine`` : nouvelle entrée), ``rien``. L'écart est ensuite classé."""
    e = next((x for x in a_revoir(dossier_cours) if x.get("id") == p.get("id")), None)
    if not e:
        raise ValueError("écart inconnu ou déjà classé")
    choix, v = p.get("choix"), " ".join(str(p.get("valeur") or "").split())
    decoupe = lambda x: [s for s in re.split(r"\s*[;,\n]\s*", str(x or "")) if s.strip()]   # « a ; b » ou « a, b »
    if choix == "traduction":
        ajouter_liste(dossier_cours, e["terme"], "en", v)
        suite = f"traduction admise ajoutée à {e['terme']} : {v}"
    elif choix == "interdit":
        if not decoupe(v):
            raise ValueError("rien à ajouter")
        for x in decoupe(v):
            ajouter_liste(dossier_cours, e["terme"], "interdit", x)
        suite = f"forme interdite ajoutée à {e['terme']} : {v}"
    elif choix == "note":
        ajouter_note(dossier_cours, e["terme"], v)
        suite = f"note ajoutée à {e['terme']} : {v}"
    elif choix == "entree":
        n = creer_entree(dossier_cours, decoupe(p.get("fr")), decoupe(p.get("en")), str(p.get("note") or ""), str(p.get("domaine") or "commun"),
                         decoupe(p.get("interdit")))
        suite = f"entrée créée : {n}"
    elif choix == "rien":
        suite = "rien à changer" + (f" ({v})" if v else "")
    else:
        raise ValueError("choix inconnu")
    classer(dossier_cours, e["id"], suite)
    return {"ok": True, "suite": suite}


def reviser_lot(dossier_cours: Path, choix: list) -> dict:
    """Plusieurs révisions (:func:`reviser`), dans l'ordre ; une révision refusée n'arrête pas les suivantes.
    Renvoie ``{resultats: [{id, ok, suite | message}]}``."""
    out = []
    for p in choix or []:
        try:
            out.append({"id": p.get("id"), **reviser(dossier_cours, p)})
        except (ValueError, KeyError, OSError) as e:
            out.append({"id": p.get("id"), "ok": False, "message": str(e)})
    return {"ok": True, "resultats": out}
