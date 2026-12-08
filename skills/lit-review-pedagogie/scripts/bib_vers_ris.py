"""Conversion d'un fichier .bib en .ris (import dans Zotero, Mendeley, EndNote…).

Usage :
    python3 verifier_bib.py revue.bib            # d'abord
    python3 bib_vers_ris.py revue.bib [revue.ris]

Le .ris est toujours régénéré depuis le .bib, jamais écrit à part. Les mots-clés (keywords)
deviennent des étiquettes (KW) ; la clé de citation va dans ID et dans une note
« Citation Key: … » (reprise par Zotero dans le champ Extra).
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _bib  # noqa: E402

TYPES = {'article': 'JOUR', 'inproceedings': 'CONF', 'conference': 'CONF', 'book': 'BOOK',
         'incollection': 'CHAP', 'inbook': 'CHAP', 'phdthesis': 'THES', 'mastersthesis': 'THES',
         'techreport': 'RPRT', 'report': 'RPRT', 'online': 'ELEC', 'misc': 'GEN'}

ACCENTS = {r"\'e": 'é', r'\`e': 'è', r'\^e': 'ê', r'\"e': 'ë', r"\'a": 'á', r'\`a': 'à',
           r'\^a': 'â', r'\"a': 'ä', r'\"o': 'ö', r'\^o': 'ô', r'\"u': 'ü', r'\^i': 'î',
           r'\"i': 'ï', r'\c c': 'ç', r'\c{c}': 'ç', r'\&': '&', r'\%': '%', r'\_': '_'}


def propre(s):
    for a, b in ACCENTS.items():
        s = s.replace('{' + a + '}', b).replace(a, b)
    return re.sub(r'\s+', ' ', _bib.sans_accolades(s)).strip()


def convertir(e):
    lignes = [f'TY  - {TYPES.get(e.type, "GEN")}']
    for a in re.split(r'\s+and\s+', e.get('author') or e.get('editor')):
        a = propre(a)
        if a and a.lower() != 'others':
            lignes.append(f'AU  - {a}')
    lignes.append(f'TI  - {propre(e.get("title"))}')
    revue = e.get('journal') or e.get('booktitle')
    if revue:
        lignes.append(f'T2  - {propre(revue)}')
    if e.get('year'):
        lignes.append(f'PY  - {e.get("year")}')
    for champ, tag in (('volume', 'VL'), ('number', 'IS'), ('publisher', 'PB'),
                       ('school', 'PB'), ('institution', 'PB'), ('address', 'CY')):
        if e.get(champ):
            lignes.append(f'{tag}  - {propre(e.get(champ))}')
    if e.get('pages'):
        p = re.split(r'-+|–', propre(e.get('pages')))
        lignes.append(f'SP  - {p[0].strip()}')
        if len(p) > 1 and p[1].strip():
            lignes.append(f'EP  - {p[1].strip()}')
    if e.get('doi'):
        lignes.append(f'DO  - {_bib.norm_doi(e.get("doi"))}')
    if e.get('url'):
        lignes.append(f'UR  - {e.get("url")}')
    if e.get('abstract'):
        lignes.append(f'AB  - {propre(e.get("abstract"))}')
    for k in (x.strip() for x in e.get('keywords').split(',')):
        if k:
            lignes.append(f'KW  - {k}')
    lignes.append(f'ID  - {e.cle}')
    lignes.append(f'N1  - Citation Key: {e.cle}')
    lignes.append('ER  - ')
    return '\n'.join(lignes)


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    src = pathlib.Path(argv[0])
    dst = pathlib.Path(argv[1]) if len(argv) > 1 else src.with_suffix('.ris')
    entrees, _ = _bib.lire(src)
    mauvaises = [e.cle for e in entrees if e.erreur]
    if mauvaises:
        print('Entrées illisibles (lancer verifier_bib.py) : ' + ', '.join(mauvaises))
        return 1
    dst.write_text('\n\n'.join(convertir(e) for e in entrees) + '\n', encoding='utf-8')
    n = dst.read_text(encoding='utf-8').count('\nER  - ') + dst.read_text(encoding='utf-8').startswith('ER  - ')
    print(f'{dst} : {n} références (le .bib en a {len(entrees)}).')
    return 0 if n == len(entrees) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
