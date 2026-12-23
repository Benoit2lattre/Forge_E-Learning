#!/usr/bin/env python3
"""ExoForge — relecture et saisie de la traduction d'une fiche d'exercice, dans le navigateur.

Usage :
    python scripts/exoforge/traduire.py data/exoforge/mmc/m01_s04_rotation.yaml [--langue en]
           [--depuis data/capsuleforge/<capsule>/traductions/en.yaml] [--port 8778] [--sans-navigateur]

Une page locale montre l'exercice étape par étape : les textes de l'étape en français et dans la langue cible, côte à
côte, formules affichées (étiquettes verrouillées : on ne traduit que le texte autour, jamais le LaTeX ni les expressions
de tirage ``{=…}``), et à droite l'exercice réel, construit dans la langue cible avec un tirage de valeurs, ouvert sur
la même étape et résolu (aperçu complet du moteur : options, bonnes réponses, retours, erreurs, indices, solutions).

La traduction s'écrit dans ``<fiche>.<langue>.yaml``, à côté de la fiche (qui n'est jamais modifiée).
``build.py <fiche> --langue en`` construit ensuite la version traduite pour Moodle ; les capsules la reprennent.

Licence : GPL v3.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import threading
from pathlib import Path

import yaml

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "commun"))
sys.path.insert(0, str(ICI.parent / "capsuleforge"))
import chemins  # noqa: E402
import serveur_local as SL  # noqa: E402  (petit serveur local commun aux écrans de Forge)
import traduction_fiche as T  # noqa: E402
import glossaire as GL  # noqa: E402  (glossaire du cours : termes et écarts)
import coherence as COH  # noqa: E402  (même texte ailleurs : proposé, ou signalé s'il est traduit autrement)
import pretraduire as PT  # noqa: E402  (première traduction des textes vides, par Argos)

PAGE = ICI / "traduire.html"
MOTEUR = ICI / "moteur" / "exercice.html"
MATHJAX = ICI / "moteur" / "vendor" / "mathjax-tex-svg-full.js"

NOMS = {"titre": "Titre", "cours": "Cours", "enonce": "Énoncé", "texte": "Texte", "indice": "Indice", "solution": "Solution",
        "explication": "Explication", "retour": "Retour", "retour_juste": "Si juste", "retour_faux": "Si faux",
        "message": "Message", "etiquette": "Étiquette", "alt": "Texte de remplacement", "bouton": "Bouton",
        "exemple": "Exemple de saisie", "recommencer": "Bouton « recommencer »", "lignes": "Lignes"}


def libelle(chemin: str) -> str:
    """Nom lisible d'un chemin de la fiche (``etapes/2/options/1/retour`` → « Option 2 › Retour »)."""
    if chemin.startswith("code/donnees/calculs/"):                 # phrase fabriquée par un calcul
        k, n = chemin.split("/")[3], chemin.split("/")[-1]
        return f"Phrase calculée {int(n) + 1} (calcul {k})"
    if chemin.startswith("code/"):                                  # phrase d'une expression {=…} d'un texte
        p = chemin.split("/")
        return libelle("/".join(p[1:-2])) + f" › phrase calculée {int(p[-1]) + 1}"
    p = chemin.split("/")
    if p[0] == "etapes":
        p = p[2:]
    out = []
    i = 0
    while i < len(p):
        k = p[i]
        nxt = p[i + 1] if i + 1 < len(p) else None
        if k in ("options", "erreurs", "contenu", "entetes", "formules", "lignes") and nxt and nxt.isdigit():
            out.append({"options": "Option", "erreurs": "Erreur", "contenu": "Bloc", "entetes": "En-tête",
                        "formules": "Formule", "lignes": "Ligne"}[k] + f" {int(nxt) + 1}")
            i += 2
            if k == "lignes" and i < len(p) and p[i].isdigit():          # case d'un tableau écrit comme une liste
                out[-1] += f", colonne {int(p[i]) + 1}"
                i += 1
            continue
        out.append({"rappel": "Encadré", "aide": "Rappel de méthode", "tableau": "Tableau", "conclusion": "Conclusion",
                    "donnees": "Données"}.get(k, NOMS.get(k, k)))
        i += 1
    return " › ".join(out)


class Seance:
    def __init__(self, fiche: Path, langue: str):
        self.fiche, self.langue = fiche, langue
        self.verrou = threading.Lock()
        self.cfg = yaml.safe_load(fiche.read_text(encoding="utf-8")) or {}
        self.ident = str(self.cfg.get("id") or fiche.stem)
        self.sortie = chemins.SORTIES / "exoforge" / self.ident
        self.glo = GL.pour_fichier(fiche, langue)               # None sans glossaire du cours
        self.glo_fichier = GL.rel(fiche)

    def construire_fr(self, force: bool = False) -> None:
        """Construit l'exercice (version d'origine) s'il manque ou si la fiche ou le moteur sont plus récents."""
        page = self.sortie / "index.html"
        if force or not page.is_file() or page.stat().st_mtime < max(self.fiche.stat().st_mtime, MOTEUR.stat().st_mtime):
            import build
            build.construire(self.fiche)

    def lire(self) -> dict:
        doc = T.lire(self.fiche, self.langue)
        etapes = self.cfg.get("etapes") or []
        groupes, ordre = {}, []
        for e in doc.get("elements") or []:
            p = e["chemin"].split("/")
            if p[0] == "code":                                      # phrase du code : à l'étape qui l'affiche
                p = p[1:-2] if p[1] != "donnees" else self._etape_du_calcul(p[3])
            if p[0] == "etapes":
                k = int(p[1])
                et = etapes[k] if k < len(etapes) else {}
                g = f"etape-{k}"
                tt = re.sub(r"\{=[^{}]*\}", "…", str(et.get("titre") or et.get("id") or ""))     # expressions de tirage : « … »
                info = {"id": g, "nom": f"Étape {k + 1} · {tt}".strip(" ·"),
                        "ancre": f"etape-{et.get('id', k)}", "type": et.get("type", "")}
            elif p[0] == "conclusion":
                g, info = "conclusion", {"id": "conclusion", "nom": "Conclusion", "ancre": "etape-conclusion", "type": ""}
            else:
                g, info = "debut", {"id": "debut", "nom": "Titre et encadré", "ancre": "", "type": ""}
            if g not in groupes:
                groupes[g] = dict(info, champs=[])
                ordre.append(g)
            groupes[g]["champs"].append({"chemin": e["chemin"], "nom": libelle(e["chemin"]), "fr": e.get("source") or "",
                                         "tr": e.get("cible") or "", "relu": bool(e.get("relu")), "propose": e.get("propose")})
        ecarts = GL.compter(self.glo, "exercice", self.glo_fichier,
                            [(c["chemin"], c["fr"], c["tr"]) for g in groupes.values() for c in g["champs"] if c["tr"]])
        for g in groupes.values():
            for c in g["champs"]:
                c["glo"] = ecarts.get(c["chemin"], 0)                # écarts au glossaire sans réponse
        rang = {"debut": -1, "conclusion": 10 ** 6}
        ordre.sort(key=lambda g: rang.get(g, int(g.split("-")[1]) if g.startswith("etape-") else 0))
        return {"ok": True, "fiche": self.fiche.name, "titre": self.cfg.get("titre", ""), "langue": self.langue,
                "groupes": [groupes[g] for g in ordre]}

    def _etape_du_calcul(self, nom: str) -> list:
        """Chemin (découpé) de la première étape dont un texte utilise le calcul ``nom``, directement ou par un autre
        calcul qui s'en sert (``P1 = G(…)``) ; sinon le début."""
        calculs = (self.cfg.get("donnees") or {}).get("calculs") or {}
        noms, avant = {nom}, None
        while noms != avant:
            avant = set(noms)
            noms |= {k for k, c in calculs.items() if isinstance(c, str) and any(re.search(rf"\b{re.escape(x)}\b", c) for x in avant)}
        motif = re.compile(r"\{=[^{}]*\b(" + "|".join(map(re.escape, sorted(noms))) + r")\b")
        for k, et in enumerate(self.cfg.get("etapes") or []):
            if any(motif.search(t) for _, t in T.chaines(et)):
                return ["etapes", str(k)]
        if any(motif.search(t) for _, t in T.chaines(self.cfg.get("conclusion") or {})):
            return ["conclusion"]
        return ["donnees"]

    @staticmethod
    def _elements(doc: dict) -> list[dict]:
        """Textes de la fiche pour :mod:`coherence` (``cle`` : le chemin)."""
        for e in doc.get("elements") or []:
            e["cle"] = e["chemin"]
        return doc.get("elements") or []

    def ailleurs(self, data: dict) -> dict:
        """Autres textes de la fiche qui disent la même chose que ceux affichés (``{textes: [{cle, cible}]}``)."""
        return {"ok": True, "textes": COH.ailleurs_lot(self._elements(T.lire(self.fiche, self.langue)), data.get("textes"))}

    def enregistrer(self, data: dict) -> dict:
        """``{champs: {chemin: texte}, relu: bool, groupe: [chemins]}`` → fichier de traduction de la fiche.

        Une étape marquée relue propose ses traductions aux textes non relus qui disent la même chose (``proposes``)."""
        with self.verrou:
            doc = T.lire(self.fiche, self.langue)
            par = {e["chemin"]: e for e in doc.get("elements") or []}
            for ch, texte in (data.get("champs") or {}).items():
                if ch in par:                                       # phrase du code : espaces gardées (« ' ; puis… »)
                    t = texte if ch.startswith("code/") else T.normal(texte)
                    if t != (par[ch].get("cible") or ""):
                        par[ch]["cible"], par[ch]["retouche"] = t, True
                        par[ch].pop("propose", None)
            if "relu" in data:
                for ch in data.get("groupe") or []:
                    if ch in par:
                        par[ch]["relu"] = bool(data["relu"])
                        if par[ch]["relu"]:
                            par[ch].pop("propose", None)
            proposes = {}
            if data.get("relu"):
                els = self._elements(doc)
                for ch in data.get("groupe") or []:
                    proposes.update((x["cle"], x) for x in COH.proposer(els, ch, self.langue))
                for e in els:
                    e.pop("cle", None)
            T.ecrire(self.fiche, self.langue, doc, sauvegarde=not getattr(self, "copie", False))
            self.copie = True
            glo = GL.compter(self.glo, "exercice", self.glo_fichier,
                             [(k, x.get("source"), x.get("cible")) for k, x in proposes.items()]) if proposes else {}
            return {"ok": True, "message": "enregistré",
                    "proposes": [{"cle": k, "cible": x["cible"], "propose": x["propose"], "glo": glo.get(k, 0)} for k, x in proposes.items()]}

    def pretraduire(self, data: dict) -> dict:
        """Lot suivant de la première traduction automatique (``{sautes: [clés]}``) : ne remplit que les textes vides."""
        r = PT.lot(self._elements(T.lire(self.fiche, self.langue)), self.langue, data.get("sautes"))
        if not r["ok"]:
            return r
        with self.verrou:                                           # relu ici : une saisie a pu arriver entre-temps
            doc, faits = T.lire(self.fiche, self.langue), []
            for e in doc.get("elements") or []:
                if e["chemin"] in r["cibles"] and not e.get("cible"):
                    e["cible"], e["relu"] = r["cibles"][e["chemin"]], False
                    faits.append(e)
            T.ecrire(self.fiche, self.langue, doc, sauvegarde=not getattr(self, "copie", False))
            self.copie = True
        glo = GL.compter(self.glo, "exercice", self.glo_fichier, [(e["chemin"], e["source"], e["cible"]) for e in faits])
        return {"ok": True, "perdus": r["perdus"], "reste": r["reste"],
                "textes": [{"cle": e["chemin"], "cible": e["cible"], "glo": glo.get(e["chemin"], 0)} for e in faits]}

    def apercu(self, langue: str) -> str:
        """Page de l'exercice construite, traduite (``langue`` cible) ou d'origine (``fr``), pour le cadre d'aperçu."""
        self.construire_fr()
        code = (self.sortie / "index.html").read_text(encoding="utf-8")
        if langue != "fr":
            t = T.page_traduite(code, T.traductions(self.fiche, langue), langue, liens=T.liens_fiche(self.fiche, langue))
            code = t or code
        return code


def ouvrir(fiche: Path, langue: str = "en", port: int = 8778, navigateur: bool = True, depuis: Path | None = None):
    T.preparer(fiche, langue, depuis)
    s = Seance(fiche, langue)
    s.construire_fr()
    arret = {}

    class G(SL.Gestionnaire):
        server_version = "ExoForge"

        def get(self, chemin, url):
            if chemin in ("/", "/index.html"):
                return self._envoyer(200, GL.avec_bloc(PAGE.read_bytes()), "text/html; charset=utf-8")
            if chemin == "/mathjax.js":
                return self._fichier(MATHJAX, cache=True)
            if chemin == "/api/donnees":
                return self._json(s.lire())
            m = re.fullmatch(r"/apercu/(\w+)/(.*)", chemin)
            if m:
                lg, rel = m.groups()
                if rel in ("", "index.html"):
                    return self._envoyer(200, s.apercu(lg).encode("utf-8"), "text/html; charset=utf-8")
                f = (s.sortie / rel).resolve()
                if s.sortie.resolve() in f.parents and f.is_file():
                    return self._fichier(f)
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
            r = GL.api(s.glo, "exercice", s.glo_fichier, chemin[5:], d) if chemin.startswith("/api/") else None
            if r is not None:                                       # glossaire : termes d'un texte, réponse à un écart
                return self._json(r)
            self._introuvable()
    srv, adresse = SL.demarrer(G, port)
    arret["srv"] = srv
    print(f"Traduction {langue.upper()} de « {fiche.name} » : {adresse}")
    print("Laisser cette fenêtre ouverte ; bouton « Quitter » de la page, ou Ctrl+C, pour finir.")
    SL.servir(srv, adresse, navigateur)
    print("Traduction terminée. Version traduite pour Moodle :  python scripts/exoforge/build.py "
          f"{fiche.name} --langue {langue}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Relire et saisir la traduction d'une fiche ExoForge dans le navigateur.")
    ap.add_argument("fiche")
    ap.add_argument("-l", "--langue", default="en")
    ap.add_argument("--depuis", default=None, help="traductions/<langue>.yaml d'une capsule : reprendre ses traductions des exercices")
    ap.add_argument("--port", type=int, default=8778)
    ap.add_argument("--sans-navigateur", action="store_true")
    a = ap.parse_args()
    f = Path(a.fiche)
    if not f.exists() and f.with_name(f.name + ".yaml").exists():
        f = f.with_name(f.name + ".yaml")
    if not f.is_file():
        sys.exit(f"Fiche introuvable : {a.fiche}")
    ouvrir(f.resolve(), a.langue.lower(), a.port, not a.sans_navigateur, Path(a.depuis) if a.depuis else None)
