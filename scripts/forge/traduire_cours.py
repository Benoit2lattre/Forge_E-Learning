#!/usr/bin/env python3
"""Forge — relecture de la traduction d'un cours (ses textes et ses liens), dans le navigateur.

Usage :
    python scripts/forge/traduire_cours.py mmc [--langue en] [--sans-wikipedia] [--port 8779] [--sans-navigateur]

La page montre les textes propres du cours (titre, description, objectifs, textes des éditions), puis chaque lien
trouvé dans ses capsules, questions et exercices : les textes qui le portent, l'adresse d'origine, la page équivalente
que propose Wikipédia s'il y a lieu, et l'adresse à utiliser dans la langue (vide : la même). Tout s'écrit dans
``data/cours/<cours>/traductions/<langue>.yaml`` (voir ``traduction_cours.py``) ; les outils l'appliquent à leurs
versions traduites à la prochaine construction.

Licence : GPL v3.
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI.parent / "commun"))
sys.path.insert(0, str(ICI.parent / "capsuleforge"))
import serveur_local as SL        # noqa: E402
import traduction_cours as TC     # noqa: E402

PAGE = ICI / "traduire_cours.html"


def ouvrir(nom: str, langue: str = "en", port: int = 8779, navigateur: bool = True, wikipedia: bool = True):
    import cours as K
    TC.preparer(nom, langue, wikipedia)
    c = K.trouver(nom)
    dossier = K.dossier_cours(c)
    verrou = threading.Lock()
    etat = {"copie": False}
    arret = {}

    class G(SL.Gestionnaire):
        server_version = "Forge"

        def get(self, chemin, url):
            if chemin in ("/", "/index.html"):
                return self._fichier(PAGE)
            if chemin == "/api/donnees":
                doc = TC.lire(dossier, langue)
                return self._json({"ok": True, "cours": c["nom"], "titre": str(c.get("titre") or c["nom"]),
                                   "langue": langue, "elements": doc.get("elements") or []})
            self._introuvable()

        def post(self, chemin, corps):
            d = json.loads(corps or b"{}")
            if chemin == "/api/enregistrer":                 # {elements: [{cle, cible, relu}]}
                with verrou:
                    doc = TC.lire(dossier, langue)
                    par = {e["cle"]: e for e in doc.get("elements") or []}
                    for x in d.get("elements") or []:
                        e = par.get(x.get("cle"))
                        if e is None:
                            continue
                        if "cible" in x:
                            e["cible"] = str(x["cible"]).strip() if e["cle"].startswith("lien/") else TC.normal(x["cible"])
                        if "relu" in x:
                            e["relu"] = bool(x["relu"])
                    TC.ecrire(dossier, langue, doc, sauvegarde=not etat["copie"])
                    etat["copie"] = True
                return self._json({"ok": True})
            if chemin == "/api/quitter":
                self._json({"ok": True})
                return threading.Thread(target=arret["srv"].shutdown).start()
            self._introuvable()
    srv, adresse = SL.demarrer(G, port)
    arret["srv"] = srv
    print(f"Traduction {langue.upper()} du cours « {c['nom']} » : {adresse}")
    print("Laisser cette fenêtre ouverte ; bouton « Quitter » de la page, ou Ctrl+C, pour finir.")
    SL.servir(srv, adresse, navigateur)
    print("Traduction du cours enregistrée : elle s'applique à la prochaine construction des capsules, questions et exercices.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Relire la traduction d'un cours (textes et liens) dans le navigateur.")
    ap.add_argument("cours")
    ap.add_argument("-l", "--langue", default="en")
    ap.add_argument("--sans-wikipedia", action="store_true", help="ne pas demander à Wikipédia les pages équivalentes")
    ap.add_argument("--port", type=int, default=8779)
    ap.add_argument("--sans-navigateur", action="store_true")
    a = ap.parse_args()
    ouvrir(a.cours, a.langue.lower(), a.port, not a.sans_navigateur, not a.sans_wikipedia)
