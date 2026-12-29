"""TrameForge — le modèle Excel à remplir pour démarrer la trame d'un cours, et sa lecture.

Le modèle a cinq onglets : Mode d'emploi (avec un petit exemple), Cadres, Modules, Objectifs, Carte du fonds. Le strict
nécessaire est une ligne de cadre et quelques modules avec leur statut. La carte du fonds est facultative : elle sert
quand le cours part d'une source découpée en sections (un livre, un polycopié) et qu'on veut décider section par section.

Les colonnes de version portent le nom des cadres : il s'écrit une seule fois, dans l'onglet Cadres.

``import_carte.py`` appelle ``importer`` quand il reconnaît ce modèle ; les fichiers écrits sont les mêmes.

Commande : ``python scripts/trameforge/modele_carte.py <fichier.xlsx>`` (n'écrase jamais un fichier existant).

Licence : GPL v3.
"""
from __future__ import annotations

import re
import sys
from collections import OrderedDict
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_carte as I  # noqa: E402
from statuts import STATUTS, section_de, statut_module  # noqa: E402

NB_CADRES = 6
LIGNES = 300
CADRES = [("Cadre", "nom"), ("École", "ecole"), ("Séances", "seances"), ("Cours par séance (h)", "cours_par_seance_h"),
          ("TD par séance (h)", "td_par_seance_h"), ("Volume en séance (h)", "volume_seances_h"), ("Crédits ECTS", "ects"),
          ("Charge totale (h)", "charge_h"), ("Cours précédents", "avant"), ("Cours suivants", "apres"),
          ("Remarques", "remarques")]
MODULES = ["N°", "Module", "Sections de la source", "Prérequis", "Un rappel suffit pour", "Outils mathématiques supposés maîtrisés",
           "Réutilisé dans", "Remarques", "Partie du cours"]
OBJECTIFS = ["Module", "N°", "Objectif", "Exigible", "Section de la source", "Remarques"]
CARTE = ["Réf.", "Titre", "Page", "Remarques"]

MODE = [
    ("Démarrer la trame d'un cours", "titre"),
    ("Remplissez les onglets dans l'ordre, puis importez le classeur. Vous pouvez vous arrêter après l'onglet Objectifs.", None),
    ("", None),
    ("1. Cadres — une ligne par version du cours", "h"),
    ("Un cadre est un cours donné dans une école : ses séances, son volume, ce qui vient avant et après. Seul le nom est obligatoire. "
     f"Six cadres au plus ; leur nom devient tout seul le titre d'une colonne dans les onglets Modules et Carte du fonds.", None),
    ("2. Modules — ce que l'on peut enseigner", "h"),
    ("Un module est un morceau de cours qui se tient (de l'ordre d'une capsule). Numérotez-les 1, 2, 3… Dans « Prérequis », "
     "écrivez les numéros séparés par des points-virgules : « 1 ; 3 ». « 2 ou 4 » veut dire que l'un des deux suffit.", None),
    ("Dans « Un rappel suffit pour », répétez les prérequis qu'un simple rappel remplace.", None),
    ("Dans la colonne de chaque cadre, choisissez le statut du module. Une case vide veut dire « absent de cette version ».", None),
    ("3. Objectifs — ce que l'étudiant saura faire", "h"),
    ("Numérotez-les 1.1, 1.2… (module, puis rang). Commencez par un verbe : « Calculer… », « Expliquer… ».", None),
    ("4. Carte du fonds — facultatif", "h"),
    ("À remplir si le cours part d'un livre ou d'un polycopié et que vous voulez décider section par section. Une ligne par section "
     "(réf. « 1.2 » ou « II.3 »). Dans l'onglet Modules, citez alors ces sections : « 1.1–1.4, 2.3 ». Le statut du module se déduit "
     "de ses sections, et la colonne du cadre dans l'onglet Modules peut rester vide. Si les deux sont remplis, la carte l'emporte et l'import le signale.", None),
    ("", None),
    ("Les huit statuts", "h"),
    ("cours, TD : traité en séance.", None),
    ("autonomie programmée : une ressource à travailler avant ou après une séance précise.", None),
    ("autonomie libre, exigible / non exigible : l'étudiant choisit quand ; à l'examen ou non.", None),
    ("survolé : présenté sans être travaillé. évoqué : cité, un simple rappel.", None),
    ("impasse : volontairement laissé de côté dans cette version.", None),
    ("", None),
    ("Un petit exemple (onglet Modules)", "h"),
]
EXEMPLE = [["N°", "Module", "Prérequis", "Licence 3", "Remise à niveau"],
           [1, "Statique du solide", None, "cours magistral", "autonomie programmée"],
           [2, "Traction simple", "1", "cours magistral", "cours magistral"],
           [3, "Flexion des poutres", "1 ; 2", "TD", "impasse"]]
FIN = ["", "Ensuite", "Enregistrez le classeur dans data/cours/<cours>/, fermez-le, puis lancez :",
       "python scripts/trameforge/import_carte.py data/cours/<cours>/<classeur>.xlsx",
       "L'import liste ce qu'il n'a pas su lire. Il ne remplace jamais une trame déjà écrite : une fois importée, la trame fait foi."]


# --- écrire le modèle ----------------------------------------------------------------------------------------

def creer(chemin: Path) -> Path:
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter as L
    from openpyxl.worksheet.datavalidation import DataValidation

    if chemin.exists():
        raise SystemExit(f"{chemin} existe déjà : rien n'est écrasé.")
    bleu, blanc = PatternFill("solid", fgColor="1F3A5F"), Font(bold=True, color="FFFFFF")
    aide, haut = PatternFill("solid", fgColor="EEF2F7"), Alignment(wrap_text=True, vertical="top")
    wb = openpyxl.Workbook()

    def onglet(nom, entetes, largeurs):
        ws = wb.create_sheet(nom)
        for i, (t, w) in enumerate(zip(entetes, largeurs), 1):
            c = ws.cell(1, i, t)
            c.font, c.fill, c.alignment = blanc, bleu, Alignment(wrap_text=True, vertical="center")
            ws.column_dimensions[L(i)].width = w
        ws.row_dimensions[1].height = 34
        for r in range(2, 41):
            for i in range(1, len(entetes) + 1):
                ws.cell(r, i).alignment = haut
        return ws

    def liste(ws, plage, valeurs, message):
        dv = DataValidation(type="list", formula1=valeurs, allow_blank=True, showErrorMessage=True,
                            errorTitle="Valeur à choisir dans la liste", error=message)
        ws.add_data_validation(dv)
        dv.add(plage)

    ws = wb.active
    ws.title = "Mode d'emploi"
    ws.column_dimensions["A"].width = 14
    for c, w in zip("BCDE", (34, 16, 22, 26)):
        ws.column_dimensions[c].width = w

    def texte(r, t, style):
        c = ws.cell(r, 1, t)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
        c.alignment = haut
        c.font = Font(bold=bool(style), size=15 if style == "titre" else 12 if style else 11, color="1F3A5F" if style else "000000")
        ws.row_dimensions[r].height = 24 if style == "titre" else 15.5 * max(1, -(-len(t) // 105))
    r = 0
    for t, style in MODE:
        r += 1
        texte(r, t, style)
    for k, ligne in enumerate(EXEMPLE):
        r += 1
        for i, v in enumerate(ligne, 1):
            c = ws.cell(r, i, v)
            c.fill, c.font = (bleu, blanc) if k == 0 else (aide, Font())
            c.alignment = Alignment(vertical="top")
    for t in FIN:
        r += 1
        texte(r, t, "h" if t == "Ensuite" else None)

    onglet("Cadres", [t for t, _ in CADRES], [24, 16, 10, 12, 12, 12, 10, 12, 24, 24, 40]).freeze_panes = "B2"
    noms = [f'=IF(Cadres!A{k}="","",Cadres!A{k})' for k in range(2, NB_CADRES + 2)]
    listes = wb.create_sheet("Listes")
    for k, s in enumerate(STATUTS, 1):
        listes.cell(k, 1, s)
    listes.sheet_state = "hidden"
    source = f"Listes!$A$1:$A${len(STATUTS)}"
    couleurs = {"cours magistral": "C9D5E6", "TD": "D6E4F7", "autonomie programmée": "C9E8E4", "autonomie libre, exigible": "D3EED4",
                "autonomie libre, non exigible": "E8F6E9", "survolé": "FBE6C6", "évoqué": "FDF3E3", "impasse": "E3E3E3"}
    for nom, tete, largeurs in (("Modules", MODULES, [6, 40, 22, 14, 14, 26, 26, 36, 24]), ("Carte du fonds", CARTE, [10, 46, 8, 40])):
        w = onglet(nom, tete + noms, largeurs + [20] * NB_CADRES)
        plage = f"{L(len(tete) + 1)}2:{L(len(tete) + NB_CADRES)}{LIGNES}"
        liste(w, plage, source, "Choisissez un des huit statuts, ou laissez vide si le module est absent de cette version.")
        coin = f"{L(len(tete) + 1)}2"
        for s, c in couleurs.items():
            w.conditional_formatting.add(plage, FormulaRule(formula=[f'{coin}="{s}"'], fill=PatternFill("solid", bgColor=c)))
        w.freeze_panes = "C2"
        # texte, pour que « 1.10 » ou « 3-4 » ne deviennent pas un nombre ou une date
        for col in ((3, 4, 5) if nom == "Modules" else (1,)):
            for k in range(2, LIGNES + 1):
                w.cell(k, col).number_format = "@"
    w = onglet("Objectifs", OBJECTIFS, [9, 9, 80, 11, 20, 40])
    for k in range(2, LIGNES + 1):
        w.cell(k, 2).number_format = w.cell(k, 5).number_format = "@"
    liste(w, f"D2:D{LIGNES}", '"oui,non"', "Répondez oui ou non.")
    w.freeze_panes = "C2"
    wb._sheets = [wb[n] for n in ("Mode d'emploi", "Cadres", "Modules", "Objectifs", "Carte du fonds", "Listes")]
    chemin.parent.mkdir(parents=True, exist_ok=True)
    for ws in wb:   # à l'impression : la largeur tient sur une page
        ws.page_setup.orientation, ws.page_setup.paperSize = "landscape", 9
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
    wb.save(chemin)
    return chemin


# --- lire le modèle rempli -----------------------------------------------------------------------------------

def _entetes(ws) -> dict:
    out = {}
    for i, c in enumerate(next(ws.iter_rows(min_row=1, max_row=1, values_only=True), ())):
        c = I.propre(c)
        if c is not None:
            out.setdefault(str(c), i)
    return out


def _table(ws):
    """Lignes non vides : (numéro de ligne, {en-tête: valeur})."""
    tete = _entetes(ws)
    for k, r in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        r = {t: I.propre(r[i]) if i < len(r) else None for t, i in tete.items()}
        if any(v is not None for v in r.values()):
            yield k, r


def _entier(v):
    return int(v) if re.fullmatch(r"\d+", str(v if v is not None else "").strip()) else None


def importer(chemin: Path, wb):
    sig, cadres = [], []
    for k, r in _table(wb["Cadres"]):
        if not r.get("Cadre"):
            sig.append(f"Cadres, ligne {k} : pas de nom, ligne laissée de côté")
            continue
        c = OrderedDict(id=I.slug(r["Cadre"]))
        if c["id"] in {x["id"] for x in cadres}:
            sig.append(f"Cadres, ligne {k} : « {r['Cadre']} » est déjà pris, ligne laissée de côté")
            continue
        c.update((cle, r[t]) for t, cle in CADRES if r.get(t) is not None)
        c["nom"] = str(c["nom"])
        nombres = [c.get(x) for x in ("seances", "cours_par_seance_h", "td_par_seance_h")]
        if c.get("volume_seances_h") is None and nombres[0] and any(nombres[1:]) and all(isinstance(x, (int, float, type(None))) for x in nombres):
            c["volume_seances_h"] = nombres[0] * ((nombres[1] or 0) + (nombres[2] or 0))
        cadres.append(c)
    if not cadres:
        raise SystemExit(f"{chemin.name} : l'onglet Cadres est vide. Donnez au moins le nom d'une version du cours.")
    noms = [c["nom"] for c in cadres]

    def colonnes(ws, connues):
        tete = _entetes(ws)
        if not any(n in tete for n in noms):
            raise SystemExit(f"{chemin.name}, onglet {ws.title} : aucune colonne au nom d'un cadre ({', '.join(noms)}). Si le classeur "
                             f"n'a jamais été ouvert dans Excel, ouvrez-le et enregistrez-le : les titres de colonnes se calculent là.")
        for n in noms:
            if n not in tete:
                sig.append(f"{ws.title} : pas de colonne pour le cadre « {n} »")
        for t in tete:
            if t not in noms and t not in connues:
                sig.append(f"{ws.title} : colonne « {t} » non reconnue"
                           + (", gardée comme support" if ws.title == "Carte du fonds" else ", laissée de côté"))
        return [n for n in noms if n in tete]

    def statut(v, ou):
        v = I.ANCIENS_NOMS.get(v, v)
        if v is None or v in STATUTS:
            return v
        proche = {s.lower(): s for s in STATUTS}.get(str(v).strip().lower())
        if not proche:
            sig.append(f"{ou} : statut inconnu « {v} », case laissée vide")
        return proche

    # carte : facultative
    notions, st_notions = OrderedDict(), {n: OrderedDict() for n in noms}
    lignes = list(_table(wb["Carte du fonds"])) if "Carte du fonds" in wb.sheetnames else []
    if lignes:
        cols = colonnes(wb["Carte du fonds"], CARTE)
        for k, r in lignes:
            ref = str(r.get("Réf.") or "").strip()
            if not ref or ref in notions:
                sig.append(f"Carte du fonds, ligne {k} : " + (f"« {ref} » est en double" if ref else "pas de référence") + ", ligne laissée de côté")
                continue
            n = OrderedDict(ref=ref, titre=r.get("Titre"))
            for t, cle in (("Page", "page"), ("Remarques", "remarques")):
                if r.get(t) is not None:
                    n[cle] = r[t]
            sup = OrderedDict((t, v) for t, v in r.items() if t not in CARTE and t not in noms and v is not None)
            if sup:
                n["supports"] = sup
            notions[ref] = n
            for c in cols:
                s = statut(r.get(c), f"Carte du fonds, {ref}, {c}")
                if s:
                    st_notions[c][ref] = s

    # modules
    cols = colonnes(wb["Modules"], MODULES)
    modules, directs, cites = [], {n: {} for n in noms}, set()
    for k, r in _table(wb["Modules"]):
        num, titre = _entier(r.get("N°")), r.get("Module")
        if num is None or not titre or any(m["num"] == num for m in modules):
            sig.append(f"Modules, ligne {k} : " + ("il manque un numéro entier" if num is None else "il manque un titre" if not titre
                                                   else f"le numéro {num} est déjà pris") + ", ligne laissée de côté")
            continue
        m = OrderedDict(id=I.id_module(num), num=num, titre=str(titre))
        texte = r.get("Sections de la source")
        refs, reste = I.lire_references(str(texte), list(notions), []) if texte is not None else ([], [])
        if texte is not None:
            m["source"] = str(texte)
        m["notions"] = refs
        if reste:
            m["notions_non_lues"] = reste
            sig.append(f"Modules, {m['id']} : « {', '.join(reste)} » n'est pas dans la carte du fonds")
        cites.update(section_de(x) for x in refs)
        for t, cle in (("Prérequis", "prerequis"), ("Un rappel suffit pour", "un_rappel_suffit_pour"),
                       ("Outils mathématiques supposés maîtrisés", "outils_maths"), ("Réutilisé dans", "reutilise_dans"), ("Remarques", "remarques"), ("Partie du cours", "partie")):
            if r.get(t) is not None:
                m[cle] = str(r[t])
        m["objectifs"] = []
        modules.append(m)
        for c in cols:
            s = statut(r.get(c), f"Modules, {m['id']}, {c}")
            if s:
                directs[c][m["id"]] = s
    nums = {m["num"] for m in modules}
    for m in modules:
        for cle in ("prerequis", "un_rappel_suffit_pour"):
            for n in re.findall(r"\b\d+\b", m.get(cle, "")):
                if int(n) not in nums or int(n) == m["num"]:
                    sig.append(f"Modules, {m['id']} : " + ("un module ne peut pas être son propre prérequis" if int(n) == m["num"]
                                                           else f"prérequis {n} : pas de module de ce numéro"))
    for ref in notions:
        if ref not in cites:
            sig.append(f"Carte du fonds, {ref} : notion rattachée à aucun module")

    # objectifs
    par_num, vus = {m["num"]: m for m in modules}, set()
    for k, r in _table(wb["Objectifs"]):
        num = str(r.get("N°") if r.get("N°") is not None else "").strip().replace(",", ".")
        texte = r.get("Objectif")
        p = re.fullmatch(r"(\d+)\.(\d+)", num)
        pb = ("il manque l'objectif" if not texte else f"numéro « {num} » illisible (attendu : 1.1)" if not p
              else f"pas de module {p.group(1)}" if int(p.group(1)) not in par_num else f"le numéro {num} est déjà pris" if I.id_objectif(num) in vus else None)
        if pb:
            sig.append(f"Objectifs, ligne {k} : {pb}, ligne laissée de côté")
            continue
        vus.add(I.id_objectif(num))
        if _entier(r.get("Module")) not in (None, int(p.group(1))):
            sig.append(f"Objectifs, ligne {k} : la colonne Module dit {r['Module']}, le numéro dit {p.group(1)} ; c'est le numéro qui compte")
        exig = str(r.get("Exigible") or "oui").strip().lower()
        o = OrderedDict(id=I.id_objectif(num), num=num, texte=str(texte), exigible=exig not in ("non", "n"))
        for t, cle in (("Section de la source", "source"), ("Remarques", "remarques")):
            if r.get(t) is not None:
                o[cle] = str(r[t])
        o["origine"] = "fonds"
        par_num[int(p.group(1))]["objectifs"].append(o)
    for m in modules:
        m["objectifs"].sort(key=lambda o: o["id"])
        if not m["objectifs"]:
            sig.append(f"Modules, {m['id']} : aucun objectif dans l'onglet Objectifs")

    # versions
    versions = {}
    for c in cadres:
        v = OrderedDict(format="forge-version/1", id=c["id"], cadre=c["id"], titre=c["nom"], facon=None,
                        origine=f"colonne « {c['nom']} » du classeur {chemin.name}", modules=[], notions=st_notions[c["nom"]])
        for m in modules:
            principal, detail = statut_module(m["notions"], v["notions"])
            direct = directs[c["nom"]].get(m["id"])
            if principal and direct and direct != principal:
                sig.append(f"Version {c['nom']}, {m['id']} : l'onglet Modules dit « {direct} », la carte donne « {principal} » ; la carte l'emporte")
            if principal or direct:
                e = OrderedDict(module=m["id"], statut=principal or direct)
                if detail:
                    e["sauf"] = detail
                v["modules"].append(e)
        if v["modules"]:
            versions[v["id"]] = v
        else:
            sig.append(f"Version {c['nom']} : aucun statut rempli, version non écrite")
    fonds = OrderedDict(format="forge-fonds/1", origine=f"import de {chemin.name}", sources=[], statuts=STATUTS,
                        notions=list(notions.values()), modules=modules)
    return fonds, OrderedDict(format="forge-cadres/1", cadres=cadres), versions, sig


def main(argv: list) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 1
    f = Path(argv[0])
    print(f"Modèle écrit : {creer(f if f.suffix.lower() == '.xlsx' else f.with_suffix('.xlsx'))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
