"""Étiquettes réservées de QuizForge : section, objectif, placement en capsule.

Formats imposés (le reste des étiquettes est libre) :

- ``mxx-syy`` : la section du module (une seule par question), ex. ``m01-s02`` ;
- ``obj-xx.yy`` : un objectif du cours (une ou plusieurs), ex. ``obj-01.02`` ;
- ``cap-mxx-syy`` : la question est retenue pour la capsule de cette section (la même que sa section).

Ajoutées automatiquement à la conversion : le type (``VF``, ``QCM``…, selon le profil), le module ``mxx`` déduit de la
section, la séance ``Snn`` (colonne Séance). Ces étiquettes servent aux tirages Moodle (catégorie + étiquettes),
aux questions de fin de section de CapsuleForge (``etiquette: cap-m01-s02``) et à la fiche de relecture.
"""
from __future__ import annotations

import re

TYPES = ("VF", "QCM", "Appariement", "Numerique", "ReponseCourte", "Essai", "Schema", "Trous")   # ajoutés selon l'onglet
SECTION = re.compile(r"m(\d{2})-s(\d{2})")
OBJECTIF = re.compile(r"obj-(\d{2})\.(\d{2})")
CAPSULE = re.compile(r"cap-(m\d{2}-s\d{2})")
MODULE = re.compile(r"m\d{2}")
SEANCE = re.compile(r"S\d{2}")
# ce qui ressemble à une étiquette réservée mal écrite (m1-s2, obj-1.1, cap-s02…)
PRESQUE = {"section": re.compile(r"(?i)m\d+[-_ ]?s\d+"), "objectif": re.compile(r"(?i)obj(ectif)?[-_ ]?(\d+([.,_-]\d+)?|ar([.,_-]?\d+)?)"),
           "capsule": re.compile(r"(?i)cap(sule)?[-_ ].*")}
PROVISOIRE = re.compile(r"(?i)obj-ar\.\d+")   # objectif de la trame qui attend encore son module
DE = {"section": "de section", "objectif": "d'objectif", "capsule": "de capsule"}
ATTENDU = {"section": "mxx-syy (ex. m01-s02)", "objectif": "obj-xx.yy (ex. obj-01.02)",
           "capsule": "cap-mxx-syy (ex. cap-m01-s02)"}


def lire(tags, automatiques=()) -> dict:
    """Range les étiquettes d'une question : section, module, objectifs, capsule, séance, libres.

    ``automatiques`` : étiquettes ajoutées par QuizForge (noms des types, onglet, classeur), qui ne sont pas « libres ».
    """
    auto = {a.lower() for a in automatiques}
    r = {"sections": [], "module": None, "objectifs": [], "capsules": [], "seances": [], "libres": [], "mal_ecrites": []}
    for t in tags or []:
        if SECTION.fullmatch(t):
            r["sections"].append(t)
        elif OBJECTIF.fullmatch(t):
            r["objectifs"].append(t)
        elif CAPSULE.fullmatch(t):
            r["capsules"].append(CAPSULE.fullmatch(t).group(1))
        elif MODULE.fullmatch(t):
            r["module"] = t
        elif SEANCE.fullmatch(t):
            r["seances"].append(t)
        elif t.lower() in auto:
            continue
        elif any(p.fullmatch(t) for p in PRESQUE.values()):
            r["mal_ecrites"].append(t)
        else:
            r["libres"].append(t)
    r["section"] = r["sections"][0] if r["sections"] else None
    return r


def objectif_lisible(t: str) -> str:
    """``obj-01.02`` → ``1.2`` (comme sur les diapositives)."""
    m = OBJECTIF.fullmatch(t)
    return f"{int(m.group(1))}.{int(m.group(2))}" if m else t


def completer(tags: list) -> list:
    """Ajoute le module ``mxx`` déduit de la section ``mxx-syy`` s'il manque (sans doublon)."""
    out = list(tags)
    for t in tags:
        m = SECTION.fullmatch(t)
        if m and f"m{m.group(1)}" not in out:
            out.append(f"m{m.group(1)}")
    return out


def controler(qs: list, automatiques=()) -> list:
    """Contrôle les étiquettes réservées ; renvoie ``[(poids, source, message)]``.

    Ne dit rien d'un classeur qui n'utilise aucune étiquette réservée (banque sans sections).
    """
    lus = [(q, lire(q.get("tags"), automatiques)) for q in qs]
    if not any(r["sections"] or r["objectifs"] or r["capsules"] or r["mal_ecrites"] for _, r in lus):
        return []
    out = []
    for q, r in lus:
        src = q.get("source", q.get("titre", ""))
        for t in r["mal_ecrites"]:
            if PROVISOIRE.fullmatch(t):
                out.append((3, src, f"étiquette « {t} » : numéro provisoire d'un objectif sans module ; range l'objectif dans un "
                                    "module (Trame du cours, Compléter le fonds), puis reprends ici son numéro définitif"))
                continue
            quoi = next(k for k, p in PRESQUE.items() if p.fullmatch(t))
            out.append((3, src, f"étiquette « {t} » : une étiquette {DE[quoi]} s'écrit {ATTENDU[quoi]}"))
        if not r["sections"]:
            out.append((2, src, "pas d'étiquette de section mxx-syy : la question ne sera rangée dans aucune section"))
        elif len(r["sections"]) > 1:
            out.append((2, src, f"plusieurs sections ({', '.join(r['sections'])}) : une question appartient à une seule section"))
        for c in r["capsules"]:
            if c not in r["sections"]:
                out.append((3, src, f"cap-{c} alors que la question est en {r['section'] or 'aucune section'} : "
                                    "une question ne va que dans la capsule de sa section"))
        if r["sections"] and not r["objectifs"]:
            out.append((1, src, "pas d'objectif obj-xx.yy : dire quel objectif la question vérifie"))
    return out
