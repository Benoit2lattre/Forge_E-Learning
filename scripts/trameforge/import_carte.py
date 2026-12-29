"""TrameForge — import ponctuel d'une carte du fonds (classeur Excel) vers les fichiers de la trame.

Le classeur est la forme que l'enseignant sait relire et remplir (voir `_pilotage/trameforge_plan_attaque.md`).
L'import le lit une fois et écrit, dans un dossier ``trame/`` à côté de ``cours.yaml`` :

- ``fonds.yaml``   : le fonds du cours — notions (une par section de la source), modules, objectifs, relations ;
- ``cadres.yaml``  : les cadres d'école (séances, volumes, HANP, crédits, cours avant et après) ;
- ``versions/<cadre>.yaml`` : pour chaque colonne de cadre de la carte, la version correspondante — statut de
  chaque notion, et statut de chaque module qui s'en déduit ; pour la trame détaillée d'un onglet « Trame … »,
  les modalités, séances, signalements et réponses de l'enseignant.

Rien n'est recopié d'un niveau à l'autre : une version cite les notions, modules et objectifs du fonds par leur
identifiant. Ce que l'import ne sait pas lire (référence de section libre, module sans notion…) est écrit dans
la liste des signalements au lieu d'être deviné.

Deux formes de classeur sont lues : la carte du cours de MMC, et le modèle à remplir écrit par ``modele_carte.py``
(onglets Cadres, Modules, Objectifs, et Carte du fonds si l'on part d'une source découpée en sections). Dans le modèle,
une version peut donner le statut de chaque module directement dans l'onglet Modules.

Commande : ``python scripts/trameforge/import_carte.py <classeur.xlsx> [<dossier de sortie>]``
(sortie par défaut : ``trame/`` à côté du classeur). Ne sert qu'à démarrer une trame :
une fois écrite, c'est elle qui fait foi, et l'import refuse de la remplacer.

Licence : GPL v3.
"""
from __future__ import annotations

import re
import sys
import time
import unicodedata
from collections import OrderedDict
from pathlib import Path

import openpyxl
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from statuts import STATUTS, section_de, statut_module  # noqa: E402

EXIGIBLE = {"cours magistral": True, "TD": True, "autonomie programmée": True, "autonomie libre, exigible": True,
            "autonomie libre, non exigible": False, "évoqué": False, "survolé": None, "impasse": False}

# noms de statut des anciens classeurs
ANCIENS_NOMS = {"cours": "cours magistral"}

ROMAINS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]


def slug(texte: str) -> str:
    t = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_")


def propre(v):
    if v is None:
        return None
    if isinstance(v, float) and v.is_integer():
        return int(v)
    if isinstance(v, str):
        v = v.strip()
        return v or None
    return v


def lignes(ws, debut=2):
    for r in ws.iter_rows(min_row=debut, values_only=True):
        if any(c is not None and str(c).strip() for c in r):
            yield [propre(c) for c in r]


def id_objectif(num: str) -> str:
    m, o = str(num).split(".")
    return f"obj-{int(m):02d}.{int(o):02d}"


def id_module(num) -> str:
    return f"m{int(num):02d}"


# --- références de section libres (« II.1–5, II.7 », « V.3.5–3.7 », « IX, VIII.7 », « Annexe I ») ---------------

def lire_references(texte: str, notions: list[str], sous_sections: list[str]):
    """Rend (références reconnues, reste non reconnu). Une référence est une section (II.3) ou une sous-section
    (V.3.5) de la carte ; un chapitre seul (« IX ») donne toutes ses sections."""
    if not texte:
        return [], []
    connues = set(notions) | set(sous_sections)
    refs, reste = [], []
    morceaux = re.split(r"\s*(?:,|;|\bet\b)\s*", str(texte))
    for m in morceaux:
        m = m.strip()
        if not m:
            continue
        note = None
        p = re.match(r"^(.*?)\s*\((.*)\)\s*$", m)
        if p:
            m, note = p.group(1).strip(), p.group(2)
        if m.lower().startswith("annexe"):
            nom = "Annexe " + m.split()[-1]
            (refs if nom in connues else reste).append(nom)
            continue
        if m in ROMAINS:  # chapitre entier
            sec = [n for n in notions if n.split(".")[0] == m]
            refs.extend(sec) if sec else reste.append(m)
            continue
        m = re.sub(r"^([IVX]+|\d+)\.(\d+)\s*(?:[–-]|à)\s*\1\.(\d+)$", r"\1.\2–\3", m)      # « 1.1–1.4 » = « 1.1–4 »
        if m in connues:        # la référence telle qu'elle est écrite dans la carte passe avant tout découpage
            refs.append(m)
            continue
        r = re.match(r"^([IVX]+|\d+)\.(\d+(?:\.\d+)?)\s*[–-]\s*(\d+(?:\.\d+)?)$", m)
        if r:
            chap, a, b = r.groups()
            if "." in b and "." not in a:       # d'un chapitre à l'autre (« 1.4–2.2 ») : à écrire en deux morceaux
                reste.append(m)
                continue
            if "." in a:  # V.3.5–3.7
                s, d = a.split(".")
                f = b.split(".")[-1]
                cand = [f"{chap}.{s}.{k}" for k in range(int(d), int(f) + 1)]
            else:  # II.1–5
                cand = [f"{chap}.{k}" for k in range(int(a), int(b) + 1)]
            for c in cand:
                (refs if c in connues else reste).append(c)
            continue
        reste.append(m if not note else f"{m} ({note})")
    # note libre gardée en clair
    return refs, reste


VIDES = {"du", "de", "des", "en", "au", "la", "le", "et", "ou"}


def _cle(texte: str, n: int | None = None) -> str:
    mots = [w for w in slug(texte).split("_") if w and w not in VIDES]
    return "_".join(mots[:n] if n else mots)


def lire_choix(texte: str, objectifs: list, champ: str):
    """« Lagrangienne (plus simple…) ; eulérienne (utile…) » → options {nom, remarque, prefere, notions, objectifs}.
    Les objectifs sont rattachés quand leur colonne Approche / Variante nomme l'option (« eulérienne et/ou
    lagrangienne » va aux deux) ; les sous-sections restent à attribuer (la carte ne le dit pas)."""
    opts = []
    for morceau in str(texte).split(";"):
        morceau = morceau.strip()
        if not morceau:
            continue
        p = re.match(r"^(.*?)\s*\((.*)\)\s*$", morceau)
        nom, rem = (p.group(1), p.group(2)) if p else (morceau, None)
        o = OrderedDict(nom=nom[0].upper() + nom[1:])
        if rem:
            o["remarque"] = rem
        if rem and ("préférée" in rem or "choisi" in rem):
            o["prefere"] = True
        mot = _cle(nom, 2)
        o["objectifs"] = [ob["id"] for ob in objectifs if mot and mot in _cle(ob.get(champ, ""))]
        o["notions"] = []
        opts.append(o)
    return opts


# --- lecture du classeur ------------------------------------------------------------------------------------

def ouvrir(chemin: Path):
    """Ouvre le classeur et refuse, avec une explication, ce qui ne peut pas être une carte."""
    if not chemin.is_file():
        raise SystemExit(f"Classeur introuvable : {chemin}")
    wb = openpyxl.load_workbook(chemin, data_only=True)
    absents = [n for n in ("Cadres", "Modules", "Objectifs") if n not in wb.sheetnames]
    if absents:
        raise SystemExit(f"{chemin.name} : onglet(s) absent(s) : {', '.join(absents)}. Partez du modèle "
                         f"(python scripts/trameforge/modele_carte.py).")
    return wb


def importer(chemin: Path):
    wb = ouvrir(chemin)
    if "Moumni (poly MS101)" not in [propre(c) for ws in wb if ws.title == "Carte du fonds"
                                    for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]:
        import modele_carte
        return modele_carte.importer(chemin, wb)
    sig = []

    # Carte du fonds : une ligne par notion ; colonnes de cadres puis colonnes de sources
    ws = wb["Carte du fonds"]
    entete = [propre(c) for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
    i_cadres = list(range(4, entete.index("Moumni (poly MS101)")))
    i_sources = list(range(entete.index("Moumni (poly MS101)"), entete.index("Sous-sections")))
    cadres_carte = [entete[i] for i in i_cadres]
    notions = OrderedDict()
    statuts_par_cadre = {c: OrderedDict() for c in cadres_carte}
    for r in lignes(ws):
        ref = r[0]
        if not ref:
            continue
        n = OrderedDict(ref=ref, titre=r[1], tome=r[2], page=r[3])
        sup = OrderedDict((entete[i], r[i]) for i in i_sources if r[i])
        if sup:
            n["supports"] = sup
        if r[entete.index("Remarques")]:
            n["remarques"] = r[entete.index("Remarques")]
        pc = r[entete.index("Sous-sections") + 2] if len(r) > entete.index("Sous-sections") + 2 else None
        if isinstance(pc, (int, float)):
            n["part_petits_caracteres"] = round(float(pc), 2)
        notions[ref] = n
        for i, c in zip(i_cadres, cadres_carte):
            v = r[i]
            if v:
                v = ANCIENS_NOMS.get(v, v)
                if v not in STATUTS:
                    sig.append(f"Carte du fonds, {ref}, cadre {c} : statut inconnu « {v} »")
                statuts_par_cadre[c][ref] = v

    # Sous-sections : rattachées à leur notion
    ws = wb["Sous-sections"]
    sous = []
    for r in lignes(ws):
        ref, titre, sec, mots, petits, part, lecture = (r + [None] * 7)[:7]
        if not ref:
            continue
        sous.append(ref)
        if sec in notions:
            notions[sec].setdefault("sous_sections", []).append(
                OrderedDict((k, v) for k, v in [("ref", ref), ("titre", titre), ("lecture", lecture),
                                                 ("mots", mots), ("mots_petits_caracteres", petits)] if v is not None))
        else:
            sig.append(f"Sous-sections, {ref} : section « {sec} » absente de la carte")

    # Objectifs, groupés par module
    ws = wb["Objectifs"]
    objectifs = {}
    for r in lignes(ws):
        mod, num, texte, statut, exig, sal, rem, variante, approche = (r + [None] * 9)[:9]
        if not num:
            continue
        o = OrderedDict(id=id_objectif(num), num=str(num), texte=texte)
        if statut:
            o["statut"] = statut
        if exig:
            o["exigible"] = exig == "oui"
        for k, v in [("source", sal), ("remarques", rem), ("variante", variante), ("approche", approche)]:
            if v:
                o[k] = v
        o["origine"] = "fonds"
        objectifs.setdefault(str(num).split(".")[0], []).append(o)

    # Modules
    ws = wb["Modules"]
    entm = [propre(c) for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
    col = {k: entm.index(k) for k in entm if k}
    modules = []
    notion_modules = {}
    for r in lignes(ws):
        num, titre = r[0], r[1]
        if not titre:
            continue
        histoire = not isinstance(num, int)
        mid = "histoire" if histoire else id_module(num)
        m = OrderedDict(id=mid, num=None if histoire else num, titre=titre)
        sal = r[col["Salençon"]]
        refs, reste = lire_references(sal, list(notions), sous)
        m["source"] = sal
        m["notions"] = refs
        if reste and sal != "hors Salençon":
            m["notions_non_lues"] = reste
            sig.append(f"Modules, {mid} : référence non lue « {', '.join(reste)} » (colonne Salençon : « {sal} »)")
        for ref in refs:
            notion_modules.setdefault(section_de(ref), []).append(mid)
        for cle, nom in [("prerequis", "Prérequis"), ("un_rappel_suffit_pour", "Un rappel suffit pour"),
                         ("autre_demonstration_de", "Autre démonstration de"), ("reutilise_dans", "Réutilisé dans"),
                         ("remarques", "Remarques"), ("source_reference", "Source de référence"),
                         ("reserves_sources", "Réserves sur les sources"),
                         ("outils_maths", "Outils mathématiques supposés maîtrisés")]:
            v = r[col[nom]] if nom in col else None
            if v is not None:
                m[cle] = v
        if not histoire:
            m["objectifs"] = objectifs.get(str(num), [])
            for cle, nom in [("approches", "Approches"), ("variantes", "Variantes")]:
                texte = r[col[nom]] if nom in col else None
                if texte:
                    m[cle] = lire_choix(texte, m["objectifs"], cle[:-1])
                    sig.append(f"Modules, {mid} : {len(m[cle])} {cle} ({', '.join(o['nom'] for o in m[cle])}) — "
                               f"sous-sections de Salençon à attribuer à chacune ; la version choisit la sienne")
            if not m["objectifs"]:
                sig.append(f"Modules, {mid} : aucun objectif dans l'onglet Objectifs")
        modules.append(m)
    for ref in notions:
        if ref not in notion_modules and not ref.startswith("H."):
            sig.append(f"Carte du fonds, {ref} : notion rattachée à aucun module")

    # Cadres
    ws = wb["Cadres"]
    entc = [propre(c) for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
    noms = {"Cadre": "nom", "École": "ecole", "Séances": "seances", "Cours par séance (h)": "cours_par_seance_h",
            "TD par séance (h)": "td_par_seance_h", "Volume en séance (h)": "volume_seances_h",
            "Examens (h)": "examens_h", "Volume total (h)": "volume_total_h", "Poly de référence": "poly",
            "À confirmer / remarques": "remarques", "HANP officielles (h)": "hanp_officielles_h",
            "HANP estimées (h)": "hanp_estimees_h", "Crédits ECTS": "ects", "Charge totale (h)": "charge_h",
            "Heures par crédit": "heures_par_credit", "Écart estimé − officiel (h)": "ecart_hanp_h",
            "Cours précédents": "avant", "Cours suivants": "apres"}
    cadres = []
    for r in lignes(ws):
        c = OrderedDict(id=slug(r[0]))
        for k, v in zip(entc, r):
            if k in noms and v is not None:
                c[noms[k]] = v
        cadres.append(c)
    ids_cadres = {c["nom"]: c["id"] for c in cadres}

    # Versions : une par colonne de cadre de la carte
    versions = {}
    grain = set()
    for c in cadres_carte:
        st = statuts_par_cadre[c]
        if not st:
            continue
        v = OrderedDict(format="forge-version/1", id=ids_cadres.get(c, slug(c)), cadre=ids_cadres.get(c),
                        titre=c, facon=None, origine="colonne « %s » de la carte du fonds" % c)
        if not v["cadre"]:
            sig.append(f"Carte du fonds : colonne de cadre « {c} » absente de l'onglet Cadres")
        mods = []
        for m in modules:
            if m["id"] == "histoire":
                continue
            grain.update((m["id"], ref) for ref in m["notions"] if ref != section_de(ref))
            principal, detail = statut_module(m["notions"], st)
            if principal is None:
                continue
            e = OrderedDict(module=m["id"], statut=principal)
            if detail:
                e["sauf"] = detail
            for cle in ("approche", "variante"):
                if m.get(cle + "s"):
                    pref = [o["nom"] for o in m[cle + "s"] if o.get("prefere")]
                    e[cle] = None  # à choisir par la version ; l'import ne devine pas
                    if pref:
                        e[cle + "_preferee_du_fonds"] = pref[0]
            mods.append(e)
        v["modules"] = mods
        v["notions"] = OrderedDict(st)
        versions[v["id"]] = v

    if grain:
        par_mod = OrderedDict()
        for mid, ref in sorted(grain):
            par_mod.setdefault(mid, []).append(ref)
        for mid, refs in par_mod.items():
            sig.append(f"Modules, {mid} : cite des sous-sections ({', '.join(refs)}) alors que la carte donne les "
                       f"statuts par section : statut déduit de la section entière, à vérifier dans chaque version")

    # Trames détaillées (onglets « Trame … »)
    for ws in wb:
        if not ws.title.startswith("Trame "):
            continue
        nom = ws.title[len("Trame "):]
        cible = next((k for k in versions if k.endswith(slug(nom))), None)
        rows = list(lignes(ws, 1))
        tete = next(i for i, r in enumerate(rows) if r[0] == "N°")
        detail = []
        for r in rows[tete + 1:]:
            num, mod, statut, modalite, exig, seance, prer, signal, reponse = (r + [None] * 9)[:9]
            e = OrderedDict(module=id_module(num) if isinstance(num, int) else str(num), titre=mod)
            for k, val in [("statut_deduit", statut), ("modalite", modalite), ("exigible", exig),
                           ("seance", seance), ("prerequis_non_traites", prer), ("signalement", signal),
                           ("reponse", reponse)]:
                if val not in (None, "—"):
                    e[k] = val
            detail.append(e)
        if cible:
            versions[cible]["trame_detaillee"] = OrderedDict(source=f"onglet « {ws.title} »", modules=detail)
        else:
            sig.append(f"Onglet « {ws.title} » : aucun cadre correspondant")

    fonds = OrderedDict(
        format="forge-fonds/1",
        origine=f"import de {chemin.name}",
        sources=[OrderedDict(id="salencon", titre="Salençon, Mécanique du continu (tomes 1 à 3)", role="colonne vertébrale")],
        statuts=STATUTS,
        notions=list(notions.values()),
        modules=modules,
    )
    return fonds, OrderedDict(format="forge-cadres/1", cadres=cadres), versions, sig


# --- écriture ----------------------------------------------------------------------------------------------

def _repr_od(dumper, data):
    return dumper.represent_mapping("tag:yaml.org,2002:map", data.items())


yaml.SafeDumper.add_representer(OrderedDict, _repr_od)


def ecrire(chemin: Path, entete: str, donnees):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    texte = yaml.safe_dump(donnees, allow_unicode=True, sort_keys=False, width=110)
    chemin.write_text(entete + texte, encoding="utf-8")
    print(f"  écrit : {chemin}")
    return True


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 1
    src = Path(args[0])
    sortie = Path(args[1]) if len(args) > 1 else src.parent / "trame"
    if (sortie / "fonds.yaml").exists():
        sys.exit("ce cours a déjà une trame : elle fait foi, l'import ne la remplace pas")
    fonds, cadres, versions, sig = importer(src)
    tete = "# Ce fichier fait foi. La page « Trame du cours » le lit et l'écrit ; tu peux aussi le modifier à la main.\n"
    note = [OrderedDict(le=time.strftime("%Y-%m-%d"), note=f"commencé à partir du classeur {src.name}")]
    fonds.pop("origine", None)
    fonds["historique"] = note
    for m in fonds["modules"]:
        for o in m.get("objectifs", []):
            o.pop("origine", None)
    for v in versions.values():
        v.pop("origine", None)
        v["historique"] = note
    ecrire(sortie / "fonds.yaml", tete, fonds)
    ecrire(sortie / "cadres.yaml", tete, cadres)
    for vid, v in versions.items():
        ecrire(sortie / "versions" / f"{vid}.yaml", tete, v)
    for s in sig:
        print("  à vérifier :", s)
    n_obj = sum(len(m.get("objectifs", [])) for m in fonds["modules"])
    print(f"{len(fonds['notions'])} notions, {len(fonds['modules'])} modules, {n_obj} objectifs, "
          f"{len(cadres['cadres'])} cadres, {len(versions)} versions, {len(sig)} signalements")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
