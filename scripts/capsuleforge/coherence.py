"""Cohérence d'une traduction : ne traduire qu'une fois ce qui est dit plusieurs fois.

Commun aux trois relecteurs (capsules, exercices, quiz). La même phrase est souvent dans la voix et dans une bulle. Les textes sont rapprochés par leur contenu (pas par
l'animation) : chaque texte est coupé en morceaux (phrases, citations), comparés sans majuscules, guillemets, ponctuation
finale ni balises de style ; formules et expressions ``{=…}`` ne sont jamais coupées et se comparent telles quelles.

- :func:`proposer` : une traduction validée est proposée aux textes non relus qui contiennent le même morceau. Ils
  restent « à relire » ; un texte relu, ou retouché à la main, n'est jamais modifié.
- :func:`ailleurs` : pour un texte, les autres textes qui disent la même chose, et ceux dont la traduction diffère.
- :func:`composer` : traduction d'un texte dont tous les morceaux sont déjà traduits ailleurs (avant d'appeler le moteur).

Un morceau de moins de trois mots n'est rapproché que s'il est tout le texte (un titre). Le remplacement demande que le
texte et sa traduction aient le même nombre de morceaux, et pas de balise au milieu du morceau ; sinon rien n'est proposé.
Licence : GPL v3.
"""
from __future__ import annotations

import difflib
import re

_BAL = r"</?(?:\d+|[a-zA-Z][^<>]*)>"                         # balise de style numérotée, ou HTML (<br>, <b>…)
BALISE = re.compile(_BAL)
FORMULE = re.compile(r"\\\(.*?\\\)|\\\[.*?\\\]|\$\$.*?\$\$|\$[^$\n]+\$|\{=[^{}]*\}", re.S)
_B = rf"(?:\s|{_BAL})"
# coupure : ponctuation suivie d'un blanc, d'un guillemet, d'une balise ou de la fin, ou guillemet
_COUPE = re.compile(rf"{_B}*(?:[.!?…:]+(?=[\s«»“”\"<]|$)|[«»“”\"])(?:{_B}|[«»“”\"]|[.!?…:]+(?=[\s«»“”\"<]|$))*")
_BORD_G, _BORD_D = re.compile(rf"^{_B}+"), re.compile(rf"{_B}+$")
MOTS_MIN, PROCHE = 3, 0.75


def _masquer(t: str) -> str:
    """Formules remplacées par autant de caractères neutres : leur ponctuation ne coupe pas le texte."""
    return FORMULE.sub(lambda m: "\ue000" * len(m.group(0)), t)


def morceaux(texte) -> list[tuple[int, int]]:
    """Place (début, fin) des morceaux du texte, sans la ponctuation, les guillemets et les balises qui les bordent."""
    t, out, pos = _masquer(str(texte or "")), [], 0
    for a, b in [m.span() for m in _COUPE.finditer(t)] + [(len(t), len(t))]:
        s = t[pos:a]
        g, d = _BORD_G.match(s), _BORD_D.search(s)
        i, j = pos + (g.end() if g else 0), pos + (d.start() if d else len(s))
        if i < j:
            out.append((i, j))
        pos = b
    return out


def cle_texte(t) -> str:
    """Forme comparée : sans balises, majuscules, guillemets ni ponctuation finale."""
    formules: list[str] = []

    def garder(m):
        formules.append(" ".join(m.group(0).split()))
        return f"\ue000{len(formules) - 1}\ue001"
    t = BALISE.sub("", FORMULE.sub(garder, str(t or ""))).replace("’", "'").lower()
    t = re.sub(r"[.!?…:;,]+(?=\s|$)", " ", re.sub(r"[«»“”\"]", " ", t))
    return re.sub("\ue000(\\d+)\ue001", lambda m: formules[int(m.group(1))], " ".join(t.split()))


def _cles(texte) -> list[str]:
    t = str(texte or "")
    return [cle_texte(t[a:b]) for a, b in morceaux(t)]


def _utile(cle: str, seul: bool) -> bool:
    mots = re.findall(r"[^\W\d_][\w'\-]*", FORMULE.sub(" ", cle))       # une formule seule ne se traduit pas
    return bool(mots) and (seul or len(mots) >= MOTS_MIN)


def paires(e: dict) -> dict[str, str]:
    """Morceaux d'un élément et leur traduction ; vide si la source et la cible ne se coupent pas pareil."""
    s, c = str(e.get("source") or ""), str(e.get("cible") or "")
    ms, mc = morceaux(s), morceaux(c)
    if not ms or len(ms) != len(mc):
        return {}
    return {k: BALISE.sub("", c[x:y]).strip(" ,;") for (a, b), (x, y) in zip(ms, mc)
            if _utile(k := cle_texte(s[a:b]), len(ms) == 1)}


def _casse(t: str, fr_modele: str) -> str:
    """Première lettre comme dans le morceau d'origine : « Comme… » → « Just as… », « comme… » → « just as… »."""
    f = next((x for x in fr_modele if x.isalpha()), "")
    if not t or not t[0].isalpha() or not f:
        return t
    if f.isupper():
        return t[0].upper() + t[1:]
    mot = re.match(r"\w+", t).group(0)
    return t if len(mot) == 1 or mot.isupper() else t[0].lower() + t[1:]


def _virgule(t: str) -> str:
    """Virgule ou point-virgule qui termine un morceau : celle du texte qui reçoit la traduction."""
    return re.search(r"[,;]?$", t.rstrip()).group(0)


def touche(e: dict) -> bool:
    """Vrai si une personne a déjà validé ou retouché ce texte."""
    return bool(e.get("relu") or e.get("retouche")) or "relecture" in str(e.get("moteur") or "")


def _remplacer(e: dict, trad: dict[str, str]) -> str | None:
    """Cible de ``e`` où les morceaux connus prennent la traduction de ``trad`` ; ``None`` si rien ne change."""
    s, c = str(e.get("source") or ""), str(e.get("cible") or "")
    ms, mc = morceaux(s), morceaux(c)
    if not ms or len(ms) != len(mc):
        return None
    out, change = c, False
    for (a, b), (x, y) in reversed(list(zip(ms, mc))):
        k = cle_texte(s[a:b])
        if not _utile(k, len(ms) == 1) or k not in trad or BALISE.search(c[x:y]) or BALISE.search(s[a:b]):
            continue
        if cle_texte(trad[k]) != cle_texte(c[x:y]):
            out, change = out[:x] + _casse(trad[k], s[a:b]) + _virgule(c[x:y]) + out[y:], True
    return out if change else None


def proposer(elements: list[dict], cle: str, langue: str = "en") -> list[dict]:
    """Propose la traduction de l'élément ``cle`` aux textes non relus qui disent la même chose ; renvoie ceux qui
    changent (modifiés sur place : ``cible``, ``propose: {de, avant}``)."""
    e = next((x for x in elements if x.get("cle") == cle), None)
    if not e or not e.get("cible"):
        return []
    trad, faits, connus = paires(e), [], None
    for x in elements:
        if x is e or touche(x):
            continue
        if x.get("source") == e.get("source"):
            n = e["cible"] if x.get("cible") != e["cible"] else None
        elif x.get("cible"):
            n = _remplacer(x, trad)
        elif trad and cles_utiles(x.get("source")) & set(trad):       # texte vide : composé si tout le reste est relu
            if connus is None:
                connus = {**memoire([y for y in elements if y.get("relu")]), **trad}
            n = composer(str(x["source"]), connus, langue)
        else:
            n = None
        if n is None:
            continue
        x["propose"] = {"de": cle, "avant": (x.get("propose") or {}).get("avant", x.get("cible") or "")}
        x["cible"], x["relu"] = n, False
        faits.append(x)
    return faits


def _groupe(cle: str) -> str:
    m = re.match(r"(?:pas|diapo|objet)/([^/]+)/", str(cle))
    return m.group(1) if m else ""


def ailleurs(elements: list[dict], cle: str, cible: str | None = None) -> list[dict]:
    """Autres textes qui disent la même chose que ``cle`` : ``{cle, fr, en, relu, differe, reprise, proche}``.
    ``reprise`` : ce que deviendrait la traduction de ``cle`` en reprenant celle-là (vide si elle ne se pose pas
    toute seule). À défaut, le texte le plus ressemblant de la même diapositive (``proche``)."""
    e = next((x for x in elements if x.get("cle") == cle), None)
    if not e:
        return []
    e = dict(e, cible=e.get("cible") if cible is None else cible)
    ks = _cles(e["source"])
    utiles, tout, out = {k for k in ks if _utile(k, len(ks) == 1)}, cle_texte(e["source"]), []
    ici = paires(e)
    for x in elements:
        if x.get("cle") == cle or not x.get("cible"):
            continue
        kx = _cles(x["source"])
        communs = utiles & {k for k in kx if _utile(k, len(kx) == 1)}
        entier = cle_texte(x["source"]) == tout
        if not communs and not entier:
            continue
        la = paires(x)
        if entier:
            differe = cle_texte(x["cible"]) != cle_texte(e["cible"])
        else:
            differe = any(k in ici and k in la and cle_texte(ici[k]) != cle_texte(la[k]) for k in communs)
        reprise = ""
        if differe:
            reprise = x["cible"] if x["source"] == e["source"] else _remplacer(e, {k: la[k] for k in communs if k in la}) or ""
        s, c = str(x["source"]), str(x["cible"])
        k = next((k for k in communs if k in la), None)
        fr = s if entier or k is None else next(s[a:b] for a, b in morceaux(s) if cle_texte(s[a:b]) == k)
        out.append({"cle": x["cle"], "fr": BALISE.sub("", fr), "en": BALISE.sub("", c if entier or k is None else la[k]),
                    "relu": bool(x.get("relu")), "differe": bool(differe and e["cible"]), "reprise": reprise, "proche": False})
    if not out and _groupe(cle) and len(tout) >= 25:
        note = [(difflib.SequenceMatcher(None, tout, cle_texte(x["source"])).ratio(), x) for x in elements
                if x.get("cle") != cle and x.get("cible") and _groupe(x["cle"]) == _groupe(cle)]
        r, x = max(note, key=lambda t: t[0], default=(0, None))
        if r >= PROCHE:
            out.append({"cle": x["cle"], "fr": BALISE.sub("", x["source"]), "en": BALISE.sub("", x["cible"]),
                        "relu": bool(x.get("relu")), "differe": False, "reprise": "", "proche": True})
    return sorted(out, key=lambda x: (not x["differe"], not x["relu"]))


def ailleurs_lot(elements: list[dict], textes: list[dict]) -> dict[str, list]:
    """:func:`ailleurs` pour plusieurs textes affichés ensemble (``[{cle, cible}]``) ; seulement ceux qui en ont."""
    out = {t.get("cle"): ailleurs(elements, t.get("cle"), t.get("cible")) for t in textes or []}
    return {k: v for k, v in out.items() if v}


def memoire(elements: list[dict]) -> dict[str, str]:
    """Traduction connue de chaque morceau ; une traduction relue l'emporte sur une autre."""
    m: dict[str, str] = {}
    for relu in (True, False):
        for e in elements:
            if bool(e.get("relu")) == relu and e.get("cible"):
                for k, v in paires(e).items():
                    m.setdefault(k, v)
    return m


def _nom(t: str) -> bool:
    return bool(re.fullmatch(r"[A-ZÀ-Ý][\w\-]+", t))


def cles_utiles(source) -> set[str]:
    """Morceaux d'un texte qui serviront à composer les suivants."""
    ks = _cles(source)
    return {k for k in ks if _utile(k, len(ks) == 1)}


def composable(source: str, connus) -> bool:
    """Vrai si tous les morceaux du texte sont connus (un prénom seul reste tel quel) et sans balise au milieu."""
    ms = morceaux(source)
    ts = [source[a:b] for a, b in ms]
    return bool(ts) and any(cle_texte(t) in connus for t in ts) and all(
        not BALISE.search(t) and (cle_texte(t) in connus or (len(ts) > 1 and _nom(t))) for t in ts)


def composer(source: str, connus: dict[str, str], langue: str) -> str | None:
    """Traduction de ``source`` faite des morceaux déjà traduits ; ``None`` s'il en manque un."""
    if not composable(source, connus):
        return None
    out, pos = "", 0

    def entre(t):                                          # ponctuation et guillemets de la langue d'arrivée
        if langue != "en":
            return t
        t = re.sub(r"\s+((?:</?\d+>)*[:;!?])", r"\1", t)
        return re.sub(r"\s*»", '"', re.sub(r"«\s*", '"', t))
    for a, b in morceaux(source):
        t = source[a:b]
        out += entre(source[pos:a]) + (_casse(connus[cle_texte(t)], t) + _virgule(t) if cle_texte(t) in connus else t)
        pos = b
    return out + entre(source[pos:])
