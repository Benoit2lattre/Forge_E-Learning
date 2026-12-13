"""Accès à la traduction des cours (``scripts/forge/traduction_cours.py``) depuis n'importe quel outil de Forge.

    import trad_cours
    tab = trad_cours.pour_cours("mmc", "en")        # {"textes": {…}, "liens": {…}}

Licence : GPL v3.
"""
from __future__ import annotations

import sys

import chemins

sys.path.insert(0, str(chemins.SCRIPTS / "forge"))
import traduction_cours as _T  # noqa: E402

pour_cours = _T.pour_cours
pour_fichier = _T.pour_fichier
traduire_texte = _T.traduire_texte
traduire_liens = _T.traduire_liens
normal = _T.normal


def liens_profond(x, liens: dict):
    """Applique la table des liens à toutes les chaînes d'une structure (dictionnaires, listes)."""
    if not liens:
        return x
    if isinstance(x, str):
        return traduire_liens(x, liens)
    if isinstance(x, list):
        return [liens_profond(v, liens) for v in x]
    if isinstance(x, dict):
        return {k: liens_profond(v, liens) for k, v in x.items()}
    return x
