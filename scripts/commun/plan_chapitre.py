"""Forge — plan d'un chapitre : le fil, ce que chaque section appelle, et ce que voit chaque lecture.

Un seul calcul, partagé par les outils : l'écran « Organiser la capsule » en tire son schéma, et le lecteur et
le PDF en tireront leurs pastilles et leur table des matières.

- Le **fil** est fait des parties du tronc, rangées comme le lecteur les range (début, parties libres, fin),
  numérotées 1, 2, 3… ; leurs sections sont numérotées 2.1, 2.2…
- Ce qu'une section **appelle** (exercice : « pratique » ; annexe : « approfondissement ») reçoit un repère pris
  dans la partie du fil d'où on l'atteint, dans l'ordre de passage de la lecture immersive : 2a, 2b… Un
  approfondissement peut appeler à son tour : son exercice prend le repère suivant (2c appelle 2d).
- Rien de tout cela n'est enregistré : les repères suivent quand on réorganise. Les lettres de partie
  (A, B…) de ``format_chapitre.noms`` restent les noms de travail des outils.
- Les **durées** peuvent manquer (trame en conception) : chaque lecture donne la durée connue et le nombre
  d'éléments sans durée.

Entrée neutre (``graphe``) : une liste de parties ``{id, titre, type, place, lettre, duree_s, sections}`` dont les
sections sont ``{id, titre, duree_s, partielle, annexes}``. ``depuis_chapitre`` la construit à partir de
``chapitre.yaml`` ; l'écran Organiser l'envoie depuis son plan en cours, avant même l'enregistrement.

Commande : ``python scripts/commun/plan_chapitre.py <dossier de capsule ou chapitre.yaml>`` écrit le plan des
trois lectures et les signalements.

Licence : GPL v3.
"""
from __future__ import annotations

import sys
from pathlib import Path

ORDRE_PLACE = {"debut": 0, "libre": 1, "fin": 2}
LETTRES = "abcdefghijklmnopqrstuvwxyz"
LECTURES_PAR_DEFAUT = [
    {"id": "ensemble", "titre": "Vue d'ensemble", "annexes": "aucune", "exercices": False},
    {"id": "detaillee", "titre": "Lecture détaillée", "annexes": "a_la_demande", "exercices": False},
    {"id": "immersive", "titre": "Lecture immersive", "annexes": "integrees", "exercices": True},
]
# rôles de couleur des étages (charte.roles du profil) et valeur sans rôle
ROLES_ETAGES = {
    "etage_vue": None,                              # sans rôle : le rôle « principal »
    "etage_vue_clair": None,                        # sans rôle : le rôle « principal_clair »
    "etage_pratique": "#B26B00",
    "etage_pratique_clair": "#F6E7CF",
    "etage_approfondissement": "#5B7DB1",
    "etage_approfondissement_clair": "#E3EAF5",
}
REPLI = {"etage_vue": ("principal", "#14213D"), "etage_vue_clair": ("principal_clair", "#D3DDEC")}


def _lettre_repere(i: int) -> str:
    """0 → a, 25 → z, 26 → aa."""
    s, i = "", i + 1
    while i:
        i, r = divmod(i - 1, 26)
        s = LETTRES[r] + s
    return s


def _cle(p: dict) -> str:
    return str(p.get("id") or p.get("cle") or "")


# --------------------------------------------------------------------------- entrée

def depuis_chapitre(chap: dict, langue: str | None = None) -> list[dict]:
    """Parties de ``chapitre.yaml`` sous la forme neutre attendue par ``graphe``."""
    import format_chapitre as F
    N = F.noms(chap)
    largeur = (chap.get("ecran") or {}).get("largeur") or 1920
    out = []
    for p in chap.get("parties") or []:
        ex = p.get("exercice") or {}
        secs = []
        for s in p.get("sections") or []:
            actifs = [q for q in s.get("pas") or [] if not q.get("ecarte")]
            d = F.duree_section_s(s, langue, largeur) if actifs else None
            secs.append({"id": s.get("id"), "titre": F.texte(s.get("titre"), langue), "duree_s": d,
                         "partielle": False, "annexes": list(s.get("annexes") or [])})
        out.append({"id": p.get("id"), "titre": F.texte(p.get("titre"), langue), "type": p.get("type") or "tronc",
                    "place": p.get("place") or "libre", "lettre": N.get(("partie", p.get("id"))),
                    "duree_s": float(ex["duree_min"]) * 60 if ex.get("duree_min") else None, "sections": secs})
    return out


def lectures_du_chapitre(chap: dict) -> list[dict]:
    """Les lectures (parcours) du chapitre, ou les trois lectures par défaut."""
    ps = [p for p in chap.get("parcours") or [] if p.get("id")]
    if not ps:
        return [dict(x) for x in LECTURES_PAR_DEFAUT]
    import format_chapitre as F
    return [{"id": p["id"], "titre": F.texte(p.get("titre")) or p["id"], "annexes": p.get("annexes") or "a_la_demande",
             "exercices": bool(p.get("exercices"))} for p in ps]


# --------------------------------------------------------------------------- calcul

def graphe(parties: list[dict], lectures: list[dict] | None = None) -> dict:
    """Calcule le fil, les repères, l'ordre et la durée de chaque lecture, et les signalements.

    Renvoie ``{"fil": [...], "reperes": {id: repère}, "lectures": [...], "signalements": [...]}``. Chaque appel du
    fil est un nœud ``{id, type: "pratique"|"approfondissement", repere, titre, lettre, duree_s, appele_par,
    profondeur, sections}`` ; un nœud déjà rencontré plus haut est rendu ``{"renvoi": True, ...}`` sans ses sections.
    """
    lectures = lectures or [dict(x) for x in LECTURES_PAR_DEFAUT]
    par_id = {_cle(p): p for p in parties if _cle(p)}
    fil = sorted([p for p in parties if (p.get("type") or "tronc") == "tronc"],
                 key=lambda p: ORDRE_PLACE.get(p.get("place") or "libre", 1))          # tri stable
    reperes, appelants, signal, places = {}, {}, [], {}
    for p in parties:
        for s in p.get("sections") or []:
            for a in s.get("annexes") or []:
                appelants.setdefault(a, []).append((p, s))

    def nom_section(p, s):
        return places.get(id(s)) or f"{p.get('lettre') or '+'} {s.get('titre') or ''}".strip()

    def section(p, s, rep, part, compteur, chemin, prof):
        places[id(s)] = rep
        appels = []
        for a in s.get("annexes") or []:
            cible = par_id.get(a)
            if not cible or cible.get("type") not in ("annexe", "exercice"):
                signal.append(f"La section {rep} « {s.get('titre')} » appelle « {a} », qui n'est pas un exercice ni un approfondissement.")
                continue
            appels.append(noeud(cible, rep, part, compteur, chemin, prof))
        return {"id": s.get("id"), "repere": rep, "titre": s.get("titre") or "", "duree_s": s.get("duree_s"),
                "partielle": bool(s.get("partielle")), "appels": appels}

    def noeud(q, appelant, part, compteur, chemin, prof):
        k = _cle(q)
        typ = "pratique" if q.get("type") == "exercice" else "approfondissement"
        base = {"id": k, "type": typ, "titre": q.get("titre") or "", "lettre": q.get("lettre"), "appele_par": appelant,
                "profondeur": prof}
        if k in chemin:
            signal.append(f"{q.get('titre')} s'appelle lui-même par une chaîne d'approfondissements.")
            return {**base, "renvoi": True, "repere": reperes.get(k, "?"), "duree_s": None, "sections": []}
        if k in reperes:                                   # déjà rencontré : renvoi, sans compter deux fois
            return {**base, "renvoi": True, "repere": reperes[k], "duree_s": q.get("duree_s"), "sections": []}
        rep = f"{part}{_lettre_repere(compteur[0])}"
        compteur[0] += 1
        reperes[k] = rep
        secs = q.get("sections") or []
        sous = [section(q, s, rep if len(secs) == 1 else f"{rep}.{i}", part, compteur, chemin | {k}, prof + 1)
                for i, s in enumerate(secs, 1)]
        duree = q.get("duree_s")
        if typ == "approfondissement" and secs:
            connues = [s.get("duree_s") for s in secs if s.get("duree_s")]
            duree = sum(connues) if len(connues) == len(secs) else None
        return {**base, "renvoi": False, "repere": rep, "duree_s": duree, "sections": sous}

    sortie = []
    for i, p in enumerate(fil, 1):
        reperes[_cle(p)] = str(i)
        compteur = [0]
        secs = [section(p, s, f"{i}.{j}", i, compteur, {_cle(p)}, 1) for j, s in enumerate(p.get("sections") or [], 1)]
        if not secs:
            signal.append(f"La partie {i} « {p.get('titre')} » n'a aucune section.")
        sortie.append({"id": _cle(p), "repere": str(i), "titre": p.get("titre") or "", "lettre": p.get("lettre"),
                       "place": p.get("place") or "libre", "sections": secs})

    for q in parties:                                      # appels : jamais, plusieurs fois
        if q.get("type") not in ("annexe", "exercice"):
            continue
        k, quoi = _cle(q), "L'exercice" if q.get("type") == "exercice" else "L'approfondissement"
        n = len(appelants.get(k, []))
        if not n:
            signal.append(f"{quoi} « {q.get('titre')} » n'est appelé par aucune section.")
        elif n > 1:
            signal.append(f"{quoi} {reperes.get(k, '')} « {q.get('titre')} » est appelé par plusieurs sections : "
                          + ", ".join(nom_section(p, s) for p, s in appelants[k]) + ".")
        elif k not in reperes:
            p, s = appelants[k][0]
            signal.append(f"{quoi} « {q.get('titre')} » n'est appelé que depuis « {s.get('titre')} », hors du fil.")

    return {"fil": sortie, "reperes": reperes, "lectures": [_lecture(sortie, l) for l in lectures], "signalements": signal}


def _visible(noeud: dict, regles: dict) -> str:
    """« on » (dans le parcours), « demande » (proposé à la fin de la section) ou « off »."""
    if noeud["type"] == "pratique":
        return "on" if regles.get("exercices") else "off"
    return {"integrees": "on", "a_la_demande": "demande"}.get(regles.get("annexes"), "off")


def _lecture(fil: list[dict], regles: dict) -> dict:
    """Ordre de passage, durée connue et éléments sans durée d'une lecture."""
    ordre, etat = [], {"connu": 0.0, "sans": 0, "n": 0, "demande_s": 0.0, "pratique": 0, "approfondissement": 0}

    def compter(d):
        etat["n"] += 1
        if d:
            etat["connu"] += d
        else:
            etat["sans"] += 1

    def appels(liste, dans_parcours):
        for a in liste:
            if a.get("renvoi"):
                continue
            v = _visible(a, regles) if dans_parcours else "off"
            if v == "demande":
                etat["demande_s"] += a.get("duree_s") or 0
                etat[a["type"]] += 1
            if v != "on":
                continue
            etat[a["type"]] += 1
            ordre.append(a["repere"])
            if a["type"] == "pratique" or not a["sections"]:
                compter(a.get("duree_s"))
            for s in a["sections"]:
                if a["type"] == "approfondissement":
                    compter(s.get("duree_s"))
                if len(a["sections"]) > 1:
                    ordre.append(s["repere"])
                appels(s["appels"], True)

    for p in fil:
        for s in p["sections"]:
            ordre.append(s["repere"])
            compter(s.get("duree_s"))
            appels(s["appels"], True)
    return {"id": regles.get("id"), "titre": regles.get("titre") or regles.get("id"), "annexes": regles.get("annexes"),
            "exercices": bool(regles.get("exercices")), "ordre": ordre, "duree_s": etat["connu"] if etat["n"] > etat["sans"] else None,
            "sans_duree": etat["sans"], "elements": etat["n"], "a_la_demande_s": etat["demande_s"] or None,
            "pratiques": etat["pratique"], "approfondissements": etat["approfondissement"]}


# --------------------------------------------------------------------------- couleurs

def couleurs_etages(nom_profil: str | None = None) -> dict:
    """Couleurs des étages (``#rrggbb``) selon les rôles du profil ; sans profil ou sans rôle, valeurs génériques."""
    import yaml
    import chemins
    fichiers = list(chemins.fichiers_profils())
    choisi = None
    for f in fichiers:
        if nom_profil and chemins.nom_profil(f) == nom_profil:
            choisi = f
            break
    if not choisi:
        for f in fichiers:
            try:
                if (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("defaut"):
                    choisi = f
                    break
            except Exception:
                continue
    charte = {}
    if choisi:
        try:
            charte = (yaml.safe_load(choisi.read_text(encoding="utf-8")) or {}).get("charte") or {}
        except Exception:
            charte = {}
    couleurs, roles = charte.get("couleurs") or {}, charte.get("roles") or {}

    def hexa(v):
        v = couleurs.get(v, v)
        v = str(v or "").lstrip("#")
        return "#" + v.upper() if len(v) == 6 and all(c in "0123456789abcdefABCDEF" for c in v) else None

    out = {}
    for role, generique in ROLES_ETAGES.items():
        v = hexa(roles[role]) if role in roles else None
        if not v and role in REPLI:
            r, defaut = REPLI[role]
            v = (hexa(roles[r]) if r in roles else None) or defaut
        out[role] = v or generique
    return out


# --------------------------------------------------------------------------- commande

def _minsec(s) -> str:
    if not s:
        return "durée à venir"
    s = round(s)
    return f"{s // 60} min {s % 60:02d}"


def lignes(g: dict) -> list[str]:
    """Plan lisible : le fil avec ses appels, puis chaque lecture et les signalements."""
    out = []

    def appels(liste, retrait):
        for a in liste:
            nom = "pratique" if a["type"] == "pratique" else "approfondissement"
            if a.get("renvoi"):
                out.append(f"{retrait}↳ {a['repere']}  {a['titre']} ({nom}, déjà appelé plus haut)")
                continue
            out.append(f"{retrait}↳ {a['repere']}  {a['titre']} ({nom}, {_minsec(a.get('duree_s'))})")
            for s in a["sections"]:
                if len(a["sections"]) > 1:
                    out.append(f"{retrait}    {s['repere']}  {s['titre']} ({_minsec(s.get('duree_s'))})")
                appels(s["appels"], retrait + "    ")

    for p in g["fil"]:
        out.append(f"{p['repere']}  {p['titre']}" + (f"   [partie {p['lettre']}]" if p.get("lettre") else ""))
        for s in p["sections"]:
            out.append(f"   {s['repere']}  {s['titre']} ({_minsec(s.get('duree_s'))})")
            appels(s["appels"], "        ")
    out.append("")
    for l in g["lectures"]:
        d = _minsec(l["duree_s"]) if l["duree_s"] else "durée à venir"
        sans = f", {l['sans_duree']} élément(s) sans durée" if l["sans_duree"] and l["duree_s"] else ""
        dem = f", plus {_minsec(l['a_la_demande_s'])} à la demande" if l.get("a_la_demande_s") else ""
        out.append(f"{l['titre']} : {d}{sans}{dem} — " + " · ".join(l["ordre"]))
    out += [""] + (["Signalements :"] + [f"  - {x}" for x in g["signalements"]] if g["signalements"] else ["Rien à signaler."])
    return out


def main(argv=None) -> int:
    ici = Path(__file__).resolve().parent
    sys.path.insert(0, str(ici))
    sys.path.insert(0, str(ici.parent / "capsuleforge"))
    import format_chapitre as F
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 1
    c = Path(argv[0])
    if c.is_dir():
        c = c / "chapitre.yaml"
    chap = F.lire(c)
    langue = (chap.get("langues") or {}).get("source")
    print("\n".join(lignes(graphe(depuis_chapitre(chap, langue), lectures_du_chapitre(chap)))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
