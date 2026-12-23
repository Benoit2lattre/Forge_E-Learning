"""QuizForge — relecture et saisie de la traduction d'un classeur, dans le navigateur.

``python quizforge.py traduire m01_tenseurs.xlsx --langue en`` ouvre une page locale : une question par écran, le français
et la traduction côte à côte, formules affichées par MathJax. Dans la traduction, chaque formule est une étiquette
verrouillée : on ne traduit que le texte autour, jamais le LaTeX. Un texte qui n'est qu'une formule est recopié tel quel.

La traduction vit dans le classeur lui-même, dans les colonnes « Question EN », « Option 1 EN »… que QuizForge lit
déjà (fichiers ``_EN`` pour Moodle, banque YAML pour les capsules). La colonne « Relu EN » marque les questions relues ;
la conversion l'ignore. Les colonnes manquantes sont ajoutées à droite de chaque onglet, une copie du classeur est faite
au premier enregistrement, et rien n'est écrit tant que le classeur est ouvert dans Excel (le message le dit).

``--depuis <traductions/en.yaml>`` reprend, pour les cases vides, la traduction faite dans une capsule (clés
``question/<banque>/<titre>/<chemin>``) ; elle arrive « à relire ».

Une question marquée relue propose ses traductions aux questions non relues qui disent la même chose (``coherence.py``).
Le classeur n'a pas de place pour le dire : les cases proposées, et celles retouchées à la main (jamais remplacées), sont
notées à côté, dans ``<classeur>.<langue>.relecture.json``.

Licence : GPL v3.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import threading
import time
from pathlib import Path

import quizforge as Q

ICI = Path(__file__).resolve().parent
MATHJAX = ICI.parent / "exoforge" / "moteur" / "vendor" / "mathjax-tex-svg-full.js"
PAGE = ICI / "traduire.html"
sys.path.insert(0, str(ICI.parent / "capsuleforge"))
import serveur_local as SL  # noqa: E402  (petit serveur local commun aux écrans de Forge)
import glossaire as GL  # noqa: E402  (glossaire du cours : termes et écarts)
import coherence as COH  # noqa: E402  (même texte ailleurs : proposé, ou signalé s'il est traduit autrement)
import pretraduire as PT  # noqa: E402  (première traduction des textes vides, par Argos)

# colonnes de texte à traduire (en-têtes normalisés) ; réponses, valeurs, codes, étiquettes et images ne se traduisent pas
TRADUISIBLE = re.compile(r"question|retroaction( generale)?|feedback( general| juste| faux)?|unite|reponse attendue"
                         r"|(option|feedback|retroaction|choix|leurre|mot) ?(option )?(\d+|[a-j])"
                         r"|(feedback|retroaction) erreur ?\d+|indice ?\d+")


def _libelle(h: str) -> str:
    """Nom lisible d'une colonne (en-tête normalisé) pour la page."""
    m = re.fullmatch(r"(option|choix) ?(\d+|[a-j])", h)
    if m:
        return f"Option {m.group(2)}"
    m = re.fullmatch(r"(feedback|retroaction) ?(option )?(\d+|[a-j])", h)
    if m:
        return f"Rétroaction de l'option {m.group(3)}"
    m = re.fullmatch(r"(feedback|retroaction) erreur ?(\d+)", h)
    if m:
        return f"Rétroaction de l'erreur {m.group(2)}"
    m = re.fullmatch(r"indice ?(\d+)", h)
    if m:
        return f"Indice {m.group(1)}"
    return {"question": "Énoncé", "retroaction": "Rétroaction générale", "retroaction generale": "Rétroaction générale",
            "feedback": "Rétroaction générale", "feedback general": "Rétroaction générale", "feedback juste": "Si juste",
            "feedback faux": "Si faux", "unite": "Unité", "reponse attendue": "Réponse attendue"}.get(h, h)


def _entetes(ws):
    """Ligne d'en-tête d'un onglet : ``(numéro de ligne, [en-têtes normalisés], [cellules])``, ou ``None``."""
    for i, r in enumerate(ws.iter_rows(min_row=1, max_row=12), start=1):
        H = [Q.corriger_entete(Q.norm(c.value))[0] for c in r]
        if "question" in H:
            return i, H, list(r)
    return None


def colonnes(ws, langue: str, creer: bool = False) -> dict | None:
    """Colonnes de traduction d'un onglet : ``{"ligne": n, "paires": [(col_fr, col_tr, en-tête)], "relu": col}``.

    Indices de colonne à partir de 1. Avec ``creer``, les colonnes manquantes (« Option 1 EN »…, « Relu EN ») sont
    ajoutées à droite, avec le style de l'en-tête d'origine.
    """
    from copy import copy
    e = _entetes(ws)
    if not e:
        return None
    ih, H, cell = e
    suf = " " + langue
    paires, fin = [], max(j for j, h in enumerate(H, start=1) if h) if any(H) else 0

    def ajouter(titre, modele):
        nonlocal fin
        fin += 1
        c = ws.cell(row=ih, column=fin, value=titre)
        if modele is not None and modele.has_style:
            c.font, c.fill, c.border, c.alignment = copy(modele.font), copy(modele.fill), copy(modele.border), copy(modele.alignment)
        ws.column_dimensions[c.column_letter].width = 40
        return fin
    for j, h in enumerate(H, start=1):
        if not h or not TRADUISIBLE.fullmatch(h):
            continue
        if h.endswith(tuple(" " + l for l in Q.LANGUES)):
            continue
        jt = H.index(h + suf) + 1 if (h + suf) in H else None
        if jt is None and creer:
            jt = ajouter(f"{Q.txt(cell[j - 1].value)} {langue.upper()}", cell[j - 1])
        if jt:
            paires.append((j, jt, h))
    jr = H.index("relu" + suf) + 1 if ("relu" + suf) in H else None
    if jr is None and creer:
        jr = ajouter(f"Relu {langue.upper()}", cell[0])
    return {"ligne": ih, "paires": paires, "relu": jr}


FORMULE = re.compile(r"\\\(.*?\\\)|\\\[.*?\\\]|\$\$.*?\$\$|\$[^$\n]+\$|<[^>]+>", re.S)


def formule_seule(texte: str) -> bool:
    """Vrai si le texte n'est fait que de formules (et de ponctuation) : il n'y a rien à traduire."""
    return bool(FORMULE.search(texte)) and not re.search(r"[^\W\d_]", FORMULE.sub("", texte))


def _chemins_capsule(h: str, q: dict) -> list[str]:
    """Chemins de la traduction d'une capsule (``choix/0/texte``…) qui correspondent à une colonne."""
    m = re.fullmatch(r"(option|choix) ?(\d+)", h)
    if m:
        return [f"choix/{int(m.group(2)) - 1}/texte"]
    m = re.fullmatch(r"(feedback|retroaction) ?(option )?(\d+)", h)
    if m:
        return [f"choix/{int(m.group(3)) - 1}/feedback"]
    m = re.fullmatch(r"(feedback|retroaction) erreur ?(\d+)", h)
    if m:
        return [f"erreurs/{int(m.group(2)) - 1}/feedback"]
    m = re.fullmatch(r"indice ?(\d+)", h)
    if m:
        return [f"indices/{int(m.group(1)) - 1}"]
    return {"question": ["question"], "unite": ["unite"], "feedback juste": ["feedback_juste"], "feedback faux": ["feedback_faux"]}.get(
        h, ["feedback"] if h in ("retroaction", "retroaction generale", "feedback", "feedback general") else [])


class Seance:
    """Le classeur ouvert : lecture des questions, enregistrement des traductions."""

    def __init__(self, classeur: Path, langue: str, depuis: Path | None = None):
        self.f, self.langue = classeur, langue.lower()
        self.verrou = threading.Lock()
        self.copie = None
        self.depuis = depuis
        self.glo = GL.pour_fichier(classeur, self.langue)      # None sans glossaire du cours
        self.glo_fichier = GL.rel(classeur)
        self.f_etat = classeur.with_name(f"{classeur.stem}.{self.langue}.relecture.json")
        self._lus = (0, [])

    # ------------------------------------------------------------------ même texte ailleurs
    def _etat(self) -> dict:
        try:
            return json.loads(self.f_etat.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def _elements(self, wb) -> list[dict]:
        """Textes du classeur pour :mod:`coherence` (``cle`` : ``onglet:ligne/en-tête``), avec leur état noté."""
        etat, out = self._etat(), []
        for ws in wb.worksheets:
            c = colonnes(ws, self.langue)
            if not c:
                continue
            for r in range(c["ligne"] + 1, ws.max_row + 1):
                relu = bool(c["relu"] and Q.txt(ws.cell(r, c["relu"]).value))
                for jf, jtr, h in c["paires"]:
                    fr, tr = Q.txt(ws.cell(r, jf).value), Q.txt(ws.cell(r, jtr).value)
                    if not fr or formule_seule(fr):
                        continue
                    x = {"cle": f"{ws.title}:{r}/{h}", "source": fr, "cible": tr, "relu": relu, "case": (ws.title, r, jtr)}
                    e = etat.get(x["cle"]) or {}
                    if e.get("fr") == fr and e.get("tr") == tr and not relu:      # sinon : case ou ligne changée depuis
                        x.update({k: e[k] for k in ("retouche", "propose") if e.get(k)})
                    out.append(x)
        return out

    def _noter(self, els: list[dict]) -> None:
        d = {x["cle"]: {"fr": x["source"], "tr": x["cible"], **{k: x[k] for k in ("retouche", "propose") if x.get(k)}}
             for x in els if not x["relu"] and (x.get("retouche") or x.get("propose"))}
        if d:
            self.f_etat.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        elif self.f_etat.is_file():
            self.f_etat.write_text("{}", encoding="utf-8")

    def ailleurs(self, data: dict) -> dict:
        """Autres textes du classeur qui disent la même chose que ceux affichés (``{textes: [{cle, cible}]}``)."""
        with self.verrou:
            m = self.f.stat().st_mtime_ns
            if self._lus[0] != m:
                self._lus = (m, self._elements(self._ouvrir()))
            return {"ok": True, "textes": COH.ailleurs_lot(self._lus[1], data.get("textes"))}

    def pretraduire(self, data: dict) -> dict:
        """Lot suivant de la première traduction automatique (``{sautes: [clés]}``) : ne remplit que les cases vides."""
        with self.verrou:
            els = self._elements(self._ouvrir())
        r = PT.lot(els, self.langue, data.get("sautes"))
        if not r["ok"]:
            return r
        with self.verrou:                                 # relu ici : une saisie a pu arriver entre-temps
            wb = self._ouvrir()
            els, faits = self._elements(wb), []
            for x in els:
                if x["cle"] in r["cibles"] and not x["cible"]:
                    o, l, col = x["case"]
                    x["cible"] = r["cibles"][x["cle"]]
                    wb[o].cell(l, col, x["cible"])
                    faits.append(x)
            if faits:
                err = self._sauver(wb)
                if err:
                    return {"ok": False, "message": err}
                self._lus = (self.f.stat().st_mtime_ns, els)
        return {"ok": True, "perdus": r["perdus"], "reste": r["reste"],
                "textes": [{"cle": x["cle"], "cible": x["cible"]} for x in faits]}

    # ------------------------------------------------------------------ classeur
    def _ouvrir(self):
        import openpyxl
        return openpyxl.load_workbook(self.f)

    def _sauver(self, wb) -> str | None:
        """Enregistre le classeur (copie de sécurité la première fois) ; renvoie un message d'erreur ou ``None``."""
        try:
            if self.copie is None:
                self.copie = self.f.with_name(f"{self.f.stem}_avant_traduction_{time.strftime('%Y%m%d_%H%M%S')}{self.f.suffix}")
                shutil.copy2(self.f, self.copie)
            wb.save(self.f)
            return None
        except PermissionError:
            return (f"Le classeur « {self.f.name} » est ouvert dans Excel : fermez-le, puis enregistrez de nouveau. "
                    "Vos modifications restent dans la page.")

    def preparer(self) -> list[str]:
        """Ajoute les colonnes de traduction manquantes et, avec ``depuis``, remplit les cases vides ; renvoie le journal."""
        journal = []
        wb = self._ouvrir()
        avant = {ws.title: ws.max_column for ws in wb.worksheets}
        cles = {}
        if self.depuis:
            import yaml
            for e in (yaml.safe_load(self.depuis.read_text(encoding="utf-8")) or {}).get("elements") or []:
                m = re.fullmatch(r"question/[^/]+/([^/]+)/(.+)", str(e.get("cle", "")))
                if m and e.get("cible"):
                    cles[(m.group(1), m.group(2))] = e["cible"]
        n_rempli = n_copie = 0
        for ws in wb.worksheets:
            c = colonnes(ws, self.langue, creer=True)
            if not c:
                continue
            e = _entetes(ws)
            jt = e[1].index("titre") + 1 if "titre" in e[1] else None
            for r in range(c["ligne"] + 1, ws.max_row + 1):
                titre = Q.txt(ws.cell(r, jt).value) if jt else ""
                if not titre or not Q.txt(ws.cell(r, e[1].index("question") + 1).value):
                    continue
                for jf, jtr, h in c["paires"]:
                    if Q.txt(ws.cell(r, jtr).value) or not Q.txt(ws.cell(r, jf).value):
                        continue
                    if formule_seule(Q.txt(ws.cell(r, jf).value)):      # rien à traduire : recopiée
                        ws.cell(r, jtr, Q.txt(ws.cell(r, jf).value)); n_copie += 1
                        continue
                    for ch in _chemins_capsule(h, {}):
                        if (titre, ch) in cles:
                            ws.cell(r, jtr, cles[(titre, ch)]); n_rempli += 1
                            break
        ajoutees = {t: ws.max_column - avant[t] for t, ws in ((w.title, w) for w in wb.worksheets) if ws.max_column > avant[t]}
        if ajoutees or n_rempli or n_copie:
            err = self._sauver(wb)
            if err:
                raise SystemExit(err)
            for t, n in ajoutees.items():
                journal.append(f"  onglet {t} : {n} colonne(s) de traduction ajoutée(s)")
            if n_copie:
                journal.append(f"  {n_copie} case(s) qui ne sont qu'une formule : recopiée(s) telle(s) quelle(s)")
            if n_rempli:
                journal.append(f"  {n_rempli} case(s) reprise(s) de {self.depuis.name} (à relire)")
            journal.append(f"  copie de sécurité : {self.copie.name}")
        return journal

    def lire(self) -> dict:
        """Questions du classeur pour la page : contexte (type, réponse, étiquettes) et textes à traduire."""
        rapport: list = []
        qs = {re.sub(r"\s+", " ", q["source"].split("›", 1)[1]).strip(): q for q in Q.lire_excel(self.f, rapport=rapport)}
        wb = self._ouvrir()
        prop = {x["cle"]: x["propose"] for x in self._elements(wb) if x.get("propose")}
        out = []
        for ws in wb.worksheets:
            c = colonnes(ws, self.langue)
            if not c:
                continue
            for r in range(c["ligne"] + 1, ws.max_row + 1):
                q = qs.get(f"{ws.title} › ligne {r}")
                if not q:
                    continue
                champs = []
                for jf, jtr, h in c["paires"]:
                    fr = Q.txt(ws.cell(r, jf).value)
                    if fr:
                        champs.append({"col": jtr, "nom": _libelle(h), "cle": h, "fr": fr, "tr": Q.txt(ws.cell(r, jtr).value),
                                       "propose": prop.get(f"{ws.title}:{r}/{h}")})
                section = next((t for t in q.get("tags") or [] if re.fullmatch(r"m\d+-s\d+", str(t))), "")
                out.append({"id": f"{ws.title}:{r}", "onglet": ws.title, "ligne": r, "titre": q.get("titre"), "type": q["type"],
                            "section": section, "relu": bool(c["relu"] and Q.txt(ws.cell(r, c["relu"]).value)),
                            "reponse": _reponse(q), "champs": champs})
        ecarts = GL.compter(self.glo, "quiz", self.glo_fichier,
                            [(f"{q['titre']}/{c['cle']}", c["fr"], c["tr"]) for q in out for c in q["champs"] if c["tr"]])
        for q in out:
            for c in q["champs"]:
                c["glo"] = ecarts.get(f"{q['titre']}/{c['cle']}", 0)   # écarts au glossaire sans réponse
        return {"ok": True, "classeur": self.f.name, "langue": self.langue, "questions": out}

    def enregistrer(self, data: dict) -> dict:
        """Écrit les traductions d'une question (``{id, champs: {col: texte}, relu}``) dans le classeur."""
        with self.verrou:
            wb = self._ouvrir()
            onglet, ligne = str(data["id"]).rsplit(":", 1)
            ws = wb[onglet]
            r = int(ligne)
            c = colonnes(ws, self.langue)
            permises = {jt for _, jt, _ in c["paires"]}
            avant = {x["cle"]: x for x in self._elements(wb)}
            change = False                                # rien ne change : classeur (et sa date) intact
            for col, texte in (data.get("champs") or {}).items():
                col = int(col)
                if col in permises:
                    t = " ".join(str(texte or "").split()) or None
                    if (ws.cell(r, col).value or None) != t:
                        ws.cell(r, col, t)
                        change = True
            if "relu" in data and c["relu"]:
                v = "oui" if data["relu"] else None
                if (ws.cell(r, c["relu"]).value or None) != v:
                    ws.cell(r, c["relu"], v)
                    change = True
            els, proposes = self._elements(wb), {}
            for x in els:
                a = avant.get(x["cle"]) or {}
                if x["relu"]:
                    continue
                if x["cible"] != a.get("cible"):          # changée dans la page : retouchée à la main
                    x["retouche"] = True
                else:
                    x.update({k: a[k] for k in ("retouche", "propose") if a.get(k)})
            if data.get("relu"):
                for x in [x for x in els if x["case"][:2] == (onglet, r)]:
                    proposes.update((y["cle"], y) for y in COH.proposer(els, x["cle"], self.langue))
                for y in proposes.values():
                    o, l, col = y["case"]
                    wb[o].cell(l, col, y["cible"])
                    change = True
            if not change:
                return {"ok": True, "message": "inchangé"}
            err = self._sauver(wb)
            if err:
                return {"ok": False, "message": err}
            self._noter(els)
            self._lus = (self.f.stat().st_mtime_ns, els)
            return {"ok": True, "message": "enregistré",
                    "proposes": [{"cle": k, "cible": y["cible"], "propose": y["propose"]} for k, y in proposes.items()]}


def _reponse(q: dict) -> str:
    """La bonne réponse en clair, pour situer la question (elle ne se traduit pas)."""
    if q["type"] == "vf":
        return "Vrai" if q.get("reponse") else "Faux"
    if q["type"] == "qcm":
        return "bonne(s) option(s) : " + ", ".join(str(i + 1) for i, c in enumerate(q.get("choix") or []) if c.get("correct"))
    if q["type"] == "numerique":
        tol = f" ± {q['tolerance']:g}" if q.get("tolerance") else ""
        return f"{q.get('valeur'):g}{tol} {q.get('unite') or ''}".strip() if isinstance(q.get("valeur"), (int, float)) else str(q.get("valeur"))
    return q["type"]


def ouvrir(classeur: Path, langue: str = "en", port: int = 8777, navigateur: bool = True, depuis: Path | None = None):
    """Prépare les colonnes, puis sert la page jusqu'à sa fermeture (bouton « Quitter ») ou Ctrl+C."""
    s = Seance(classeur, langue, depuis)
    for l in s.preparer():
        print(l)
    arret = {}

    class G(SL.Gestionnaire):
        server_version = "QuizForge"

        def get(self, chemin, url):
            if chemin in ("/", "/index.html"):
                return self._envoyer(200, GL.avec_bloc(PAGE.read_bytes()), "text/html; charset=utf-8")
            if chemin == "/mathjax.js":
                return self._fichier(MATHJAX, cache=True)
            if chemin == "/api/donnees":
                return self._json(s.lire())
            self._introuvable()

        def post(self, chemin, corps):
            d = json.loads(corps or b"{}")
            if chemin == "/api/enregistrer":
                return self._json(s.enregistrer(d))
            if chemin == "/api/ailleurs":
                return self._json(s.ailleurs(d))
            if chemin == "/api/pretraduire":
                return self._json(s.pretraduire(d))
            if chemin == "/api/quitter":
                self._json({"ok": True})
                return threading.Thread(target=arret["srv"].shutdown).start()
            r = GL.api(s.glo, "quiz", s.glo_fichier, chemin[5:], d) if chemin.startswith("/api/") else None
            if r is not None:                                       # glossaire : termes d'un texte, réponse à un écart
                return self._json(r)
            self._introuvable()
    srv, adresse = SL.demarrer(G, port)
    arret["srv"] = srv
    print(f"Traduction {langue.upper()} de « {classeur.name} » : {adresse}")
    print("Laisser cette fenêtre ouverte ; bouton « Quitter » de la page, ou Ctrl+C, pour finir.")
    SL.servir(srv, adresse, navigateur)
    print("Traduction terminée.")
