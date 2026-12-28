"""TrameForge — ce qui existe pour chaque module, et si chaque objectif a vraiment sa place dans la capsule.

Leçon du module 1 : ses questions portaient l'étiquette de l'objectif 1.4 (« valeurs propres et invariants »), mais
aucune section ne parlait des invariants. Une étiquette ne prouve rien ; ce contrôle lit donc le contenu.

- Chaque objectif est découpé en **éléments** (« valeurs propres », « invariants »). La découpe s'écrit dans
  ``trame/elements.yaml`` ; sans elle, les mots importants de l'énoncé servent d'éléments (indice plus grossier).
- Un élément est cherché dans les titres, la voix et le texte des diapositives de chaque section, dans les questions
  et dans les exercices. Trouver un mot ne prouve pas que la notion est enseignée : le contrôle montre où regarder et,
  surtout, ce dont rien ne parle.

Ne modifie aucun fichier. Commande : ``python scripts/trameforge/couverture.py <cours> [<module>] [--chapitre <fichier>]``

Licence : GPL v3.
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

import yaml

ICI = Path(__file__).resolve().parent
for _d in (ICI, ICI.parent / "commun"):
    sys.path.insert(0, str(_d))
import chemins  # noqa: E402

VIDES = set("""avec dans pour sans leur leurs deux entre autre autres dont elle elles cette comme plus depuis vers
donne donnee donnees donner choisir calculer ecrire expliquer utiliser appliquer etablir enoncer decrire definir
montrer verifier retrouver exprimer interpreter determiner reconnaitre effectuer decomposer passer faire partir
exploiter introduire reconstruire construire modeliser delimiter remplacer recenser qu'un qu'une ainsi etre chaque
champ systeme cas partie parties equivalent associe associee commode meme representation ordre deduire
objet n'est independant representent""".split())


def _plat(t) -> str:
    t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9']+", " ", t.replace("’", "'"))


def _motif(mot: str):
    """« valeur propre » trouve « valeurs propres » ; un mot se compare à partir de son début."""
    mots = [re.escape(re.sub(r"(s|x|es)$", "", m) if len(m) > 4 else m) for m in _plat(mot).split()]
    return re.compile(r"\b" + r"\w{0,3} ".join(mots) + r"\w{0,3}\b")


def _fr(x) -> str:
    return str(x.get("fr") or next(iter(x.values()), "")) if isinstance(x, dict) else str(x or "")


def _textes(x) -> str:
    """Tous les textes d'un exercice, à plat."""
    if isinstance(x, dict):
        return " ".join(_textes(v) for v in x.values())
    if isinstance(x, list):
        return " ".join(_textes(v) for v in x)
    return x if isinstance(x, str) else ""


def elements(o: dict, ecrits: dict) -> tuple[list, bool]:
    """Éléments d'un objectif : [(nom, motifs)], et s'ils ont été écrits à la main."""
    if ecrits.get(o["id"]):
        return [(e["nom"], [_motif(m) for m in e.get("mots") or [e["nom"]]]) for e in ecrits[o["id"]]], True
    mots = dict.fromkeys(m for m in re.findall(r"[a-z']+", _plat(re.sub(r"\(.*?\)", "", o.get("texte", ""))))
                         if len(re.sub(r"^[a-z]'", "", m)) > 4 and m not in VIDES)
    return [(re.sub(r"^[a-z]'", "", m), [_motif(re.sub(r"^[a-z]'", "", m))]) for m in mots], False


def _sections(chap: dict) -> list:
    sortie = []
    for p in chap.get("parties") or []:
        for s in p.get("sections") or []:
            t = [_fr(p.get("titre")), _fr(s.get("titre"))]
            for pas in s.get("pas") or []:
                t += [_fr(f.get("texte")) for f in pas.get("phrases") or []]
                t += [_fr(f.get("texte")) for f in pas.get("texte_diapo") or []]
            sortie.append({"id": s["id"], "titre": _fr(s.get("titre")), "annexe": p.get("type") != "tronc", "fin": p.get("place") == "fin", "texte": _plat(" ".join(t)),
                           "etiquettes": [q.get("etiquette") for q in s.get("questions") or []]})
    return sortie


def _questions(f: Path) -> list:
    import openpyxl
    sortie = []
    wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
    for ws in wb:
        lignes = ws.iter_rows(values_only=True)
        tete = [str(c or "") for c in next(lignes, ())]
        if "Tags" not in tete or "Question" not in tete:
            continue
        francais = [i for i, c in enumerate(tete) if c and not c.endswith(" EN") and c not in ("Num", "Titre", "Tags")]
        for r in lignes:
            if r and r[tete.index("Question")]:
                sortie.append({"titre": r[tete.index("Titre")] if "Titre" in tete else None,
                               "tags": [t.strip() for t in str(r[tete.index("Tags")] or "").split(";") if t.strip()],
                               "texte": _plat(" ".join(str(r[i]) for i in francais if i < len(r) and r[i]))})
    wb.close()
    return sortie


def _liste(p: Path, suffixe: str) -> list:
    """Une source est un dossier ou un fichier seul."""
    return sorted(p.glob("*" + suffixe)) if p.is_dir() else [p] if p.is_file() and p.suffix == suffixe else []


def _sources(cours: str) -> dict:
    """Fichiers du cours par module, d'après les sources de ``cours.yaml`` et le numéro dans leur nom (« m01 »)."""
    d = next((r / "cours" / cours for r in (chemins.DATA, chemins.DONNEES) if (r / "cours" / cours / "cours.yaml").is_file()), None)
    if not d:
        return {}
    src = (yaml.safe_load((d / "cours.yaml").read_text(encoding="utf-8")) or {}).get("sources") or {}
    module = lambda nom: (re.search(r"(?:^|_)(m\d\d)(?=_|\.|$)", nom) or [None, None])[1]
    sortie = {}

    def ajouter(cle, f):
        if module(f.name):
            sortie.setdefault(module(f.name), {}).setdefault(cle, []).append(f)

    for motif in src.get("capsules") or []:
        for f in sorted(chemins.RACINE.glob(motif)):
            if (f / "chapitre.yaml").is_file():
                ajouter("capsules", f)
    for dos in src.get("questions") or []:
        for f in _liste(chemins.RACINE / dos, ".xlsx"):
            if "_avant_" not in f.name and not f.name.startswith("~"):
                ajouter("questions", f)
    for dos in src.get("exercices") or []:
        for f in _liste(chemins.RACINE / dos, ".yaml"):
            if not re.search(r"\.[a-z]{2}\.yaml$", f.name):
                ajouter("exercices", f)
    for f in sorted((d / "fiches").glob("m*.tex")):
        ajouter("fiches", f)
    return sortie


def controler(module: dict, sections: list, questions: list, exercices: list, ecrits: dict) -> dict:
    """Un module : pour chaque objectif, où chaque élément est abordé ; puis les signalements."""
    objectifs, signaux = [], []
    for o in module.get("objectifs") or []:
        els, main = elements(o, ecrits)
        tags = [q for q in questions if o["id"] in q["tags"]]
        lignes = []
        for nom, motifs in els:
            n = lambda t: sum(len(m.findall(t)) for m in motifs)
            ou = [{"section": s["id"], "titre": s["titre"], "annexe": s["annexe"], "fois": n(s["texte"])}
                  for s in sections if n(s["texte"])]
            lignes.append({"nom": nom, "sections": ou, "questions": sum(1 for q in questions if n(q["texte"])),
                           "exercices": [t for t, x in exercices if n(x)]})
        objectifs.append({"id": o["id"], "texte": o.get("texte"), "exigible": bool(o.get("exigible")), "ecrits": main,
                          "elements": lignes, "questions": len(tags)})
        num = o.get("num") or o["id"]
        for e in lignes:
            niveau = "manque" if main and o.get("exigible") else "indice"
            if not e["sections"]:
                signaux.append({"niveau": niveau, "objectif": o["id"], "texte": f"{num} : aucune section ne parle de « {e['nom']} »"
                                + (f", alors que {len(tags)} questions portent l'étiquette de l'objectif" if tags else "")})
            elif main and all(s["annexe"] for s in e["sections"]):
                signaux.append({"niveau": "attention" if o.get("exigible") else "indice", "objectif": o["id"],
                                "texte": f"{num} : « {e['nom']} » n'est abordé qu'en approfondissement"
                                         f" ({', '.join(s['titre'] for s in e['sections'])})"})
            elif main and sum(s["fois"] for s in e["sections"]) <= 2:
                signaux.append({"niveau": "attention", "objectif": o["id"],
                                "texte": f"{num} : « {e['nom']} » n'est cité que {sum(s['fois'] for s in e['sections'])} fois ("
                                         f"{', '.join(s['titre'] for s in e['sections'])}) : cité ou enseigné ?"})
            if main and not e["questions"] and not e["exercices"]:
                signaux.append({"niveau": "attention", "objectif": o["id"], "texte": f"{num} : ni question ni exercice sur « {e['nom']} »"})
        if o.get("exigible") and not tags:
            signaux.append({"niveau": "attention", "objectif": o["id"], "texte": f"{num} : aucune question ne porte son étiquette"})
    ids = {o["id"] for o in module.get("objectifs") or []}
    for q in questions:
        for t in q["tags"]:
            if t.startswith("obj-") and t not in ids:
                signaux.append({"niveau": "attention", "objectif": t, "texte": f"question « {q['titre']} » : l'objectif {t} n'est pas dans ce module"})
    for s in sections:
        if not s["etiquettes"] and not s["annexe"] and not s["fin"]:
            signaux.append({"niveau": "indice", "objectif": None, "texte": f"section « {s['titre']} » : aucune question de fin de section"})
    ordre = {"manque": 0, "attention": 1, "indice": 2}
    signaux.sort(key=lambda x: ordre[x["niveau"]])
    return {"objectifs": objectifs, "signaux": signaux}


def couvrir(cours: str, seulement: str | None = None, chapitre: Path | None = None) -> dict:
    """Pour chaque module du fonds : ce qui existe et, s'il y a une capsule, la couverture de ses objectifs."""
    import trame
    d, fonds, _, versions, _ = trame.charger(cours)      # avec les ajouts au fonds, et l'introduction (module 0)
    fonds = trame.avec_introduction(versions, fonds)[1]
    ecrits = (trame._yaml(d / "elements.yaml") or {}).get("objectifs") or {}
    sources, sortie = _sources(cours), []
    for m in fonds["modules"]:
        if m["id"] == "histoire" or (seulement and m["id"] != seulement):
            continue
        src, erreurs = sources.get(m["id"], {}), []

        def lire(f, fonction):
            try:
                return fonction(f)
            except Exception as e:  # noqa: BLE001 — un fichier illisible est signalé, il n'arrête pas les autres
                erreurs.append({"niveau": "attention", "objectif": None, "texte": f"{f.name} n'a pas pu être lu ({type(e).__name__})"})
                return []
        ouvrir = lambda f: yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        # un squelette (capsule sans aucun pas, exercice « a_ecrire ») est un fichier préparé, pas un contenu
        prets = []

        def plan(f):
            chap = ouvrir(f)
            if not chapitre and not any(x.get("pas") for q in chap.get("parties") or [] for x in q.get("sections") or []):
                prets.append("capsule")
                return []
            return _sections(chap)

        def exercice(f):
            e = ouvrir(f)
            if e.get("a_ecrire"):
                prets.append("exercice")
                return []
            return [(_fr(e.get("titre")) or f.stem, _plat(_textes(e)))]
        plans = [chapitre] if chapitre else [f / "chapitre.yaml" for f in src.get("capsules", [])]
        sections = [s for f in plans for s in lire(f, plan)]
        questions = [q for f in src.get("questions", []) for q in lire(f, _questions)]
        exercices = [x for f in src.get("exercices", [])
                     for x in lire(f, exercice)]
        if src.get("questions") and not questions:
            prets.append("questions")
        c = controler(m, sections, questions, exercices, ecrits) if sections else {"objectifs": [], "signaux": []}
        sortie.append({"module": m["id"], "titre": m["titre"], "capsule": len(sections), "questions": len(questions),
                       "exercices": [t for t, _ in exercices], "fiche": bool(src.get("fiches")), "a_remplir": sorted(set(prets)),
                       "nobj": len(m.get("objectifs") or []), "objectifs": c["objectifs"], "signaux": erreurs + c["signaux"]})
    return {"ok": True, "modules": sortie}


def main(argv: list) -> int:
    if not argv:
        print(__doc__)
        return 1
    chap = None
    if "--chapitre" in argv:
        i = argv.index("--chapitre")
        chap = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if chap and len(argv) < 2:
        print("--chapitre demande aussi le module")
        return 1
    for m in couvrir(argv[0], argv[1] if len(argv) > 1 else None, chap)["modules"]:
        if not (m["capsule"] or m["questions"] or m["exercices"] or m["fiche"]):
            continue
        print(f"{m['module']} {m['titre']} : {m['capsule']} sections, {m['questions']} questions, "
              f"{len(m['exercices'])} exercices, fiche {'oui' if m['fiche'] else 'non'}")
        for s in m["signaux"]:
            print(f"  [{s['niveau']}] {s['texte']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
