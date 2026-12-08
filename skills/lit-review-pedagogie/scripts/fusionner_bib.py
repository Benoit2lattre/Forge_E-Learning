"""Fusion de nouvelles références dans une bibliographie existante.

Usage :
    python3 fusionner_bib.py existant.bib nouveau.bib [autre.bib ...] -o sortie.bib
                             [--garder-note] [--entete "% ligne d'en-tête" ...]

Les entrées de existant.bib sont reprises telles quelles. Les nouvelles perdent leur champ
note (informations de travail : priorité de téléchargement, accès, source du DOI), sauf avec
--garder-note. Le résultat est trié par clé ; son en-tête reprend celui de existant.bib,
suivi des lignes --entete. Le script refuse une clé déjà prise (lancer renommer_cles.py) et
un DOI déjà présent. Il n'écrase pas existant.bib : choisir une sortie distincte, la relire,
puis la mettre à la place de l'ancienne.
"""
import collections
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _bib  # noqa: E402


def sans_note(texte):
    lignes = texte.split('\n')
    garde, i = [], 0
    while i < len(lignes):
        l = lignes[i]
        if re.match(r'\s*note\s*=', l, re.I):
            prof = l.count('{') - l.count('}')
            while prof > 0 and i + 1 < len(lignes):
                i += 1
                prof += lignes[i].count('{') - lignes[i].count('}')
            i += 1
            continue
        garde.append(l)
        i += 1
    t = '\n'.join(garde)
    return re.sub(r',(\s*\n\})$', r'\1', t)


def main(argv):
    if not argv or argv[0] in ('-h', '--help') or '-o' not in argv:
        print(__doc__)
        return 0
    sortie, entete_plus, sources = None, [], []
    j = 0
    while j < len(argv):
        x = argv[j]
        if x == '-o':
            sortie, j = pathlib.Path(argv[j + 1]), j + 2
        elif x == '--entete':
            v = argv[j + 1]
            entete_plus.append(v if v.startswith('%') else '% ' + v)
            j += 2
        elif x.startswith('--'):
            j += 1
        else:
            sources.append(x)
            j += 1
    existant, nouveaux = pathlib.Path(sources[0]), sources[1:]
    if sortie.resolve() == existant.resolve():
        print('La sortie doit être distincte de la bibliographie existante.')
        return 1

    ex, entete = _bib.lire(existant)
    tout = {e.cle: e.texte for e in ex}
    dois = {_bib.norm_doi(e.get('doi')): e.cle for e in ex if e.get('doi')}
    erreurs, ajout = [], 0
    for n in nouveaux:
        for e in _bib.lire(n)[0]:
            if e.erreur:
                erreurs.append(f'{e.cle} ({n}) : {e.erreur}')
            elif e.cle in tout:
                erreurs.append(f'{e.cle} ({n}) : clé déjà prise')
            elif e.get('doi') and _bib.norm_doi(e.get('doi')) in dois:
                erreurs.append(f'{e.cle} ({n}) : DOI déjà présent sous {dois[_bib.norm_doi(e.get("doi"))]}')
            else:
                tout[e.cle] = e.texte if '--garder-note' in argv else sans_note(e.texte)
                if e.get('doi'):
                    dois[_bib.norm_doi(e.get('doi'))] = e.cle
                ajout += 1
    if erreurs:
        print('Fusion refusée :')
        for x in erreurs:
            print('  ' + x)
        return 1

    texte = '\n'.join(entete + entete_plus) + '\n\n' + '\n\n'.join(tout[k] for k in sorted(tout)) + '\n'
    sortie.write_text(texte, encoding='utf-8')
    relu, _ = _bib.lire(sortie)
    cles = collections.Counter(e.cle for e in relu)
    print(f'{existant.name} : {len(ex)} ; ajoutées : {ajout} ; {sortie} : {len(relu)} entrées, '
          f'{len(cles)} clés distinctes')
    print('accolades équilibrées :', texte.count('{') == texte.count('}'))
    if '--garder-note' not in argv:
        print('champs note dans les entrées ajoutées : retirés')
    return 0 if len(relu) == len(cles) == len(ex) + ajout else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
