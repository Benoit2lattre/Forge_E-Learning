"""Lecture simple de fichiers BibTeX, sans bibliothèque externe.

Utilisé par les autres scripts du skill. Suffisant pour les fichiers écrits par le skill
(une entrée par bloc @type{clé, champ = {valeur}, … }) ; pas un analyseur BibTeX complet.
"""
import pathlib
import re
import unicodedata

DEBUT = re.compile(r'^@(\w+)\s*\{\s*([^,\s]+)\s*,', re.M)
CONVENTION = re.compile(r'^[a-z]+(\d{4}|sd)[b-z]?$')
DOI = re.compile(r'^10\.\d{4,9}/\S+$')


class Entree:
    def __init__(self, type_, cle, texte, ligne):
        self.type, self.cle, self.texte, self.ligne = type_.lower(), cle, texte, ligne
        self.champs, self.erreur = {}, None
        self._lire_champs()

    def _lire_champs(self):
        t = self.texte
        i = t.index('{') + 1
        i = t.index(',', i) + 1
        prof = t.count('{') - t.count('}')
        if prof != 0:
            self.erreur = 'accolades déséquilibrées'
            return
        n = len(t)
        while i < n:
            m = re.compile(r'\s*([A-Za-z][\w-]*)\s*=\s*').match(t, i)
            if not m:
                break
            nom, i = m.group(1).lower(), m.end()
            if t[i] == '{':
                p, j = 0, i
                while j < n:
                    if t[j] == '{':
                        p += 1
                    elif t[j] == '}':
                        p -= 1
                        if p == 0:
                            break
                    j += 1
                val, i = t[i + 1:j], j + 1
            elif t[i] == '"':
                j = t.index('"', i + 1)
                val, i = t[i + 1:j], j + 1
            else:
                m2 = re.compile(r'[^,}\s]+').match(t, i)
                val, i = m2.group(0), m2.end()
            self.champs[nom] = val.strip()
            m3 = re.compile(r'\s*,?').match(t, i)
            i = m3.end()

    def get(self, nom, defaut=''):
        return self.champs.get(nom, defaut)


def lire(chemin):
    """Renvoie (entrées dans l'ordre du fichier, lignes de commentaire d'en-tête)."""
    t = pathlib.Path(chemin).read_text(encoding='utf-8-sig')
    pos = list(DEBUT.finditer(t))
    entete = [l for l in t[:pos[0].start() if pos else len(t)].splitlines() if l.startswith('%')]
    entrees = []
    for k, m in enumerate(pos):
        fin = pos[k + 1].start() if k + 1 < len(pos) else len(t)
        bloc = t[m.start():fin].rstrip()
        # retirer les commentaires qui suivent l'accolade finale
        dernier = bloc.rfind('}')
        bloc = bloc[:dernier + 1]
        entrees.append(Entree(m.group(1), m.group(2), bloc, t.count('\n', 0, m.start()) + 1))
    return entrees, entete


def sans_accolades(s):
    return re.sub(r'[{}]', '', s).strip()


def norm_titre(s):
    s = unicodedata.normalize('NFKD', sans_accolades(s)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def norm_doi(s):
    s = s.strip().lower()
    return re.sub(r'^(https?://(dx\.)?doi\.org/|doi:)', '', s)


def base_cle(cle):
    """'smith2020c' -> ('smith2020', 'c') ; 'smith2020' -> ('smith2020', '')."""
    m = re.fullmatch(r'(.*\d)([a-z])', cle)
    return (m.group(1), m.group(2)) if m else (cle, '')
