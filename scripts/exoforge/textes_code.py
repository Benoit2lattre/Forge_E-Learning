"""ExoForge — phrases écrites dans le code d'une fiche (calculs, expressions ``{=…}``), pour la traduction.

Une fiche peut fabriquer du texte par son code : ``'Dans les parenthèses : ' + p.o + ' + ' + q.o + …`` dans
``donnees.calculs``, ou ``{=['Défaillance : R < C', 'Sécurité : R > C'][j]}`` dans un texte. Ce texte ne passe pas
par la traduction des textes de la fiche : ce module le repère et le remplace.

Une **phrase** est une suite de chaînes et de valeurs réunies par ``+`` (ou une chaîne modèle ```…${x}…```) dont
au moins une chaîne est du texte (des mots, pas un code comme ``'loinG'`` ni du LaTeX). Elle se traduit d'un bloc :
les valeurs calculées y sont des ``{=…}`` verrouillés que l'on peut déplacer (ou omettre, un pluriel par exemple).
Dans la page traduite, la phrase est réécrite ``('' + 'texte' + (valeur) + …)``, entre parenthèses : le reste du
code n'est pas touché. Une phrase dans une valeur d'une autre phrase (une alternative ``a ? 'x' : 'y'``) est une
phrase à part.

Une valeur ne fait partie de la phrase que si cela ne change pas le calcul : ``a * 2 + ' kg'`` garde ``a * 2`` hors
de la phrase (seule `` ' kg'`` est réécrite). Les expressions régulières du JavaScript ne sont pas reconnues.

Licence : GPL v3.
"""
from __future__ import annotations

import re

IDENT = re.compile(r"[A-Za-z_$][\w$]*|\d+(?:\.\d+)?")
SURS_AVANT = set("(,=:?[{;&|<>") | {"\n"}               # avant une valeur : elle est entière (pas « a * b »)
SURS_APRES = set(")],;:?}=&|<>!") | {"\n"}               # après une valeur


def _decoder(s: str) -> str:
    """Texte d'une chaîne JavaScript (séquences ``\\'``, ``\\n``, ``\\u00e9``…)."""
    def r(m):
        c = m.group(1)
        if c[0] == "u":
            return chr(int(c[1:], 16))
        if c[0] == "x":
            return chr(int(c[1:], 16))
        return {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v", "0": "\0"}.get(c, c)
    return re.sub(r"\\(u[0-9a-fA-F]{4}|x[0-9a-fA-F]{2}|.)", r, s, flags=re.S)


def chaine_js(s: str) -> str:
    """Chaîne JavaScript entre apostrophes."""
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n").replace("\r", "\\r") + "'"


def est_texte(s: str) -> bool:
    """Vrai pour du texte à traduire : des mots, avec une espace ou une lettre accentuée ; faux pour un code
    (``'loinG'``, ``'ijklmnpq'``), du LaTeX (``'\\\\underline{e}_'``) ou de la ponctuation."""
    nettoye = re.sub(r"\\[A-Za-z]+|[{}_^$\\]", " ", s)
    if not re.search(r"[^\W\d_]{2,}", nettoye):
        return False
    if re.fullmatch(r"\s*[A-Za-z_$][\w$]*\s*", s):
        return False
    return bool(re.search(r"\S\s+\S", s) or re.search(r"[^\x00-\x7f]", s))


class Code:
    def __init__(self, code: str):
        self.code = code
        self.lits = self._litteraux()
        self.par_debut = {a: x for x in self.lits for a in [x[0]]}
        self.par_fin = {x[1]: x for x in self.lits}
        self.phrases = self._phrases()

    # ---------------------------------------------------------------- lecture
    def _fin_accolade(self, j: int) -> int:
        """Position de l'accolade fermante d'un ``${`` (``j`` : position de ``{``)."""
        prof, k = 0, j
        while k < len(self.code):
            c = self.code[k]
            if c in "'\"`":
                k = self._fin_chaine(k)
                continue
            if c == "{":
                prof += 1
            elif c == "}":
                prof -= 1
                if prof == 0:
                    return k
            k += 1
        return len(self.code) - 1

    def _fin_chaine(self, i: int) -> int:
        """Position juste après la chaîne qui commence en ``i``."""
        q, j, n = self.code[i], i + 1, len(self.code)
        while j < n and self.code[j] != q:
            if self.code[j] == "\\":
                j += 2
            elif q == "`" and self.code.startswith("${", j):
                j = self._fin_accolade(j + 1) + 1
            elif q != "`" and self.code[j] == "\n":
                break
            else:
                j += 1
        return min(j + 1, n)

    def _litteraux(self) -> list:
        """``[(début, fin, morceaux)]`` des chaînes du code ; morceaux : ``("t", texte)`` ou ``("e", début, fin)``."""
        out, i, c, n = [], 0, self.code, len(self.code)
        while i < n:
            if c.startswith("//", i):
                j = c.find("\n", i)
                i = n if j < 0 else j
                continue
            if c.startswith("/*", i):
                j = c.find("*/", i + 2)
                i = n if j < 0 else j + 2
                continue
            if c[i] in "'\"":
                f = self._fin_chaine(i)
                out.append((i, f, [("t", _decoder(c[i + 1:f - 1]))]))
                i = f
                continue
            if c[i] == "`":
                f, j, morceaux, cur = self._fin_chaine(i), i + 1, [], i + 1
                while j < f - 1:
                    if c[j] == "\\":
                        j += 2
                    elif c.startswith("${", j):
                        if j > cur:
                            morceaux.append(("t", _decoder(c[cur:j])))
                        k = self._fin_accolade(j + 1)
                        morceaux.append(("e", j + 2, k))
                        j = cur = k + 1
                    else:
                        j += 1
                if f - 1 > cur:
                    morceaux.append(("t", _decoder(c[cur:f - 1])))
                out.append((i, f, morceaux))
                i = f
                continue
            i += 1
        return out

    def _apparier_avant(self, j: int) -> int:
        """``j`` sur ( ou [ : position juste après la fermante."""
        prof, k, c = 0, j, self.code
        while k < len(c):
            if k in self.par_debut:
                k = self.par_debut[k][1]
                continue
            if c[k] in "([{":
                prof += 1
            elif c[k] in ")]}":
                prof -= 1
                if prof == 0:
                    return k + 1
            k += 1
        return len(c)

    def _apparier_arriere(self, j: int) -> int:
        """``j`` sur ) ou ] : position de l'ouvrante."""
        prof, k, c = 0, j, self.code
        while k >= 0:
            if k + 1 in self.par_fin:
                k = self.par_fin[k + 1][0] - 1
                continue
            if c[k] in ")]}":
                prof += 1
            elif c[k] in "([{":
                prof -= 1
                if prof == 0:
                    return k
            k -= 1
        return 0

    def _blanc_avant(self, j: int) -> int:
        while j < len(self.code) and self.code[j] in " \t":
            j += 1
        return j

    def _blanc_arriere(self, j: int) -> int:
        while j >= 0 and self.code[j] in " \t":
            j -= 1
        return j

    def _valeur_avant(self, j: int):
        """Valeur qui commence en ``j`` (après un +) : ``(début, fin, chaîne?)`` ou ``None``."""
        c = self.code
        if j in self.par_debut:
            return j, self.par_debut[j][1], True
        k = j
        if k < len(c) and c[k] == "(":
            k = self._apparier_avant(k)
        else:
            m = IDENT.match(c, k)
            if not m:
                return None
            k = m.end()
        while k < len(c):                                   # .x, (…), […]
            if c[k] == "." and IDENT.match(c, k + 1):
                k = IDENT.match(c, k + 1).end()
            elif c[k] in "([":
                k = self._apparier_avant(k)
            else:
                break
        return j, k, False

    def _valeur_arriere(self, j: int):
        """Valeur qui finit en ``j`` inclus (avant un +) : ``(début, fin, chaîne?)`` ou ``None``."""
        c = self.code
        if j + 1 in self.par_fin:
            return self.par_fin[j + 1][0], j + 1, True
        k = j
        debut = None
        while k >= 0:
            if c[k] in ")]":
                k = self._apparier_arriere(k)
                debut = k
                k -= 1
            elif re.match(r"[\w$]", c[k]):
                while k >= 0 and re.match(r"[\w$]", c[k]):
                    k -= 1
                debut = k + 1
                if k >= 0 and c[k] == ".":
                    k -= 1
                    continue
                break
            else:
                break
            if k >= 0 and c[k] == ".":
                k -= 1
                continue
            if k >= 0 and re.match(r"[\w$)\]]", c[k]):     # appel : f(…), t[…]
                continue
            break
        if debut is None or debut > j:
            return None
        return debut, j + 1, False

    def _plus(self, j: int) -> bool:
        c = self.code
        return 0 <= j < len(c) and c[j] == "+" and c[j - 1:j] != "+" and c[j + 1:j + 2] not in ("+", "=")

    def _phrases(self) -> list:
        """``[{debut, fin, morceaux}]`` des phrases du code (voir le module)."""
        c, pris, out = self.code, set(), []
        for a, b, _ in self.lits:
            if a in pris:
                continue
            valeurs = [(a, b, True)]
            # à droite : + valeur, tant que le calcul n'en dépend pas
            while True:
                k = self._blanc_avant(valeurs[-1][1])
                if not self._plus(k):
                    break
                v = self._valeur_avant(self._blanc_avant(k + 1))
                if not v:
                    break
                apres = self._blanc_avant(v[1])
                if not (apres >= len(c) or c[apres] in SURS_APRES or self._plus(apres) or c[apres] in "-\r"):
                    break                                      # « 'x' + a * 2 » : a ne fait pas partie de la phrase
                valeurs.append(v)
            # à gauche
            while True:
                k = self._blanc_arriere(valeurs[0][0] - 1)
                if not self._plus(k):
                    break
                v = self._valeur_arriere(self._blanc_arriere(k - 1))
                if not v:
                    break
                avant = self._blanc_arriere(v[0] - 1)
                ok = avant < 0 or c[avant] in SURS_AVANT or self._plus(avant) or c[max(0, avant - 5):avant + 1] == "return"
                if not ok:
                    break
                valeurs.insert(0, v)
            morceaux = []
            for d, f, lit in valeurs:
                if lit:
                    pris.add(d)
                    for m in self.par_debut[d][2]:
                        morceaux.append(m)
                else:
                    morceaux.append(("e", d, f))
            if any(m[0] == "t" and est_texte(m[1]) for m in morceaux):
                out.append({"debut": valeurs[0][0], "fin": valeurs[-1][1], "morceaux": morceaux})
        return sorted(out, key=lambda p: p["debut"])

    # ---------------------------------------------------------------- affichage et réécriture
    def expression(self, m) -> str:
        return " ".join(self.code[m[1]:m[2]].split())

    def affichage(self, p: dict) -> str | None:
        """Texte de la phrase, valeurs en ``{=…}`` ; ``None`` si une valeur contient une accolade (non affichable)."""
        out = []
        for m in p["morceaux"]:
            if m[0] == "t":
                out.append(m[1])
            else:
                e = self.expression(m)
                if "{" in e or "}" in e:
                    return None
                out.append("{=" + e + "}")
        return "".join(out)

    def reecrire(self, traductions: dict, a: int = 0, b: int | None = None, manques: list | None = None) -> str:
        """Code de ``[a, b)`` où chaque phrase traduite (``{numéro: texte}``, numéros de :attr:`phrases`) est
        réécrite ; une phrase non traduite ou mal traduite (valeur inconnue) reste telle quelle (ajoutée à ``manques``)."""
        b = len(self.code) if b is None else b
        dedans = [(n, p) for n, p in enumerate(self.phrases) if p["debut"] >= a and p["fin"] <= b]
        hautes = [(n, p) for n, p in dedans if not any(q is not p and q["debut"] <= p["debut"] and p["fin"] <= q["fin"]
                                                      for _, q in dedans)]
        out, pos = [], a
        for n, p in hautes:
            out.append(self.code[pos:p["debut"]])
            out.append(self._phrase(n, p, traductions, manques))
            pos = p["fin"]
        out.append(self.code[pos:b])
        return "".join(out)

    def _phrase(self, n: int, p: dict, traductions: dict, manques) -> str:
        vals = {}                                               # expression affichée → code (phrases internes réécrites)
        for m in p["morceaux"]:
            if m[0] == "e":
                vals[self.expression(m)] = self.reecrire(traductions, m[1], m[2], manques)
        t = traductions.get(n)
        affiche = self.affichage(p)
        if t is None or affiche is None:
            if manques is not None and affiche is not None:
                manques.append(n)
            return self._sans_traduction(p, vals)
        morceaux, pos = [], 0
        for m in re.finditer(r"\{=([^{}]*)\}", t):
            if m.start() > pos:
                morceaux.append(chaine_js(t[pos:m.start()]))
            e = " ".join(m.group(1).split())
            if e not in vals:                                   # valeur inventée ou abîmée : phrase d'origine
                if manques is not None:
                    manques.append(n)
                return self._sans_traduction(p, vals)
            morceaux.append("(" + vals[e] + ")")
            pos = m.end()
        if pos < len(t):
            morceaux.append(chaine_js(t[pos:]))
        return "(" + " + ".join(["''"] + morceaux) + ")"

    def _sans_traduction(self, p: dict, vals: dict) -> str:
        """La phrase d'origine (ses phrases internes réécrites)."""
        if not any(m[0] == "e" for m in p["morceaux"]):
            return self.code[p["debut"]:p["fin"]]
        morceaux = [chaine_js(m[1]) if m[0] == "t" else "(" + vals[self.expression(m)] + ")" for m in p["morceaux"]]
        return "(" + " + ".join(["''"] + morceaux) + ")"


def phrases(code: str) -> list[str | None]:
    """Textes des phrases d'un code, dans l'ordre (``None`` : phrase non affichable)."""
    c = Code(code)
    return [c.affichage(p) for p in c.phrases]


def chips(texte: str) -> list[str]:
    """Expressions ``{=…}`` d'un texte de la fiche, dans l'ordre."""
    return re.findall(r"\{=([^{}]*)\}", str(texte or ""))


# ------------------------------------------------------------------------------------------- nombres écrits
DECIMALE_FR = re.compile(r"(?<=\d),(?=\d)")             # « 0,866 » : en typographie française, toujours un décimal


def sans_mot(t: str) -> bool:
    """Vrai pour une valeur faite de chiffres et de symboles, sans mot ni LaTeX (« √3/2 ≈ 0,866 », « 30° »)."""
    return not re.search(r"[^\W\d_]", t) and not re.search(r"[\\_{}$^]", t)


def nombres(code: str, decimale: str = ".") -> str:
    """Le code où chaque chaîne sans mot (:func:`sans_mot`) écrit ses nombres décimaux avec ``decimale`` :
    ``'√3/2 ≈ 0,866'`` → ``'√3/2 ≈ 0.866'``. Les chaînes qui contiennent des mots passent par la traduction."""
    c = Code(code)
    out, pos = [], 0
    for a, b, morceaux in c.lits:
        if c.code[a] == "`" or len(morceaux) != 1 or morceaux[0][0] != "t":
            continue
        t = morceaux[0][1]
        if sans_mot(t) and DECIMALE_FR.search(t):
            out += [c.code[pos:a], chaine_js(DECIMALE_FR.sub(decimale, t))]
            pos = b
    return "".join(out) + c.code[pos:] if out else code


def decimales_fr(code: str) -> list[str]:
    """Textes des chaînes du code qui écrivent encore un nombre à la française (hors LaTeX ``$…$``)."""
    c = Code(code)
    return [m[1] for _, _, morceaux in c.lits for m in morceaux
            if m[0] == "t" and DECIMALE_FR.search(re.sub(r"\$[^$]*\$", "", m[1]))]


ENVELOPPES_NOMBRE = ("Number", "parseFloat", "round")             # fmt(x.toFixed(2)) reste une chaîne : signalé


def sans_fmt(code: str) -> list[str]:
    """Mises en texte d'un nombre par le code sans passer par ``fmt`` : ``x.toFixed(3)``, ``x.toPrecision(4)``. Le
    navigateur écrit alors toujours un point décimal (« 0.5 » dans un exercice en français). Ne compte pas : un
    résultat remis en nombre (``Number(x.toPrecision(4))``, ``parseFloat(…)``)."""
    out = []
    cache = Code(code)
    dans_chaine = [(a, b) for a, b, _ in cache.lits]
    for m in re.finditer(r"\.(toFixed|toPrecision)\s*\(", code):
        if any(a <= m.start() < b for a, b in dans_chaine):
            continue
        prof, k = 0, m.start() - 1                      # parenthèse ouvrante qui contient l'appel
        while k >= 0:
            ch = code[k]
            if ch == ")":
                prof += 1
            elif ch == "(":
                if prof == 0:
                    break
                prof -= 1
            k -= 1
        avant = code[:k].rstrip() if k >= 0 else ""
        if k >= 0 and avant.endswith(ENVELOPPES_NOMBRE):
            continue
        debut = max(0, m.start() - 30)
        out.append(" ".join(code[debut:m.end() + 10].split()))
    return out
