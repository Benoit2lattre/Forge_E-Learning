"""Contrôle d'un fichier .bib produit par une revue de littérature.

Usage :
    python3 verifier_bib.py nouveau.bib [--contre existant.bib ...]

Contrôles : fichier lisible, accolades équilibrées, clés uniques et conformes à la convention
(nom du premier auteur en minuscules ASCII, particule comprise, puis l'année, puis b, c…),
champs author, title, year présents, DOI au bon format, doublons de DOI et de titre (dans le
fichier et contre les bibliographies existantes), clés déjà prises ailleurs. Les entrées sans
DOI sont listées. Code de sortie 1 s'il y a une erreur.
"""
import collections
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _bib  # noqa: E402


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    fichier = argv[0]
    contre = []
    if '--contre' in argv:
        contre = argv[argv.index('--contre') + 1:]
    erreurs, avertissements = [], []
    entrees, _ = _bib.lire(fichier)
    if not entrees:
        print(f'{fichier} : aucune entrée lue.')
        return 1

    cles = collections.Counter(e.cle for e in entrees)
    for k, n in cles.items():
        if n > 1:
            erreurs.append(f'clé en double : {k} (×{n})')
    for e in entrees:
        if e.erreur:
            erreurs.append(f'{e.cle} (ligne {e.ligne}) : {e.erreur}')
            continue
        if not _bib.CONVENTION.match(e.cle):
            avertissements.append(f'{e.cle} : clé hors convention (nom puis année, puis b, c…)')
        if _bib.base_cle(e.cle)[1] == 'a':
            avertissements.append(f'{e.cle} : suffixe « a » (la première clé reste sans lettre)')
        for c in ('author', 'title', 'year'):
            if c not in e.champs and not (c == 'author' and 'editor' in e.champs):
                erreurs.append(f'{e.cle} : champ {c} absent')
        d = e.get('doi')
        if d and not _bib.DOI.match(_bib.norm_doi(d)):
            erreurs.append(f'{e.cle} : DOI mal formé ({d})')

    # doublons dans le fichier
    par_doi, par_titre = collections.defaultdict(list), collections.defaultdict(list)
    for e in entrees:
        if e.get('doi'):
            par_doi[_bib.norm_doi(e.get('doi'))].append(e.cle)
        par_titre[(_bib.norm_titre(e.get('title')), e.get('year'))].append(e.cle)
    for d, ks in par_doi.items():
        if len(ks) > 1:
            erreurs.append(f'même DOI {d} : {", ".join(ks)}')
    for (t, y), ks in par_titre.items():
        if len(ks) > 1 and t:
            avertissements.append(f'même titre et même année : {", ".join(ks)}')

    # contre les bibliographies existantes
    for autre in contre:
        ex, _ = _bib.lire(autre)
        nom = pathlib.Path(autre).name
        ex_cles = {e.cle for e in ex}
        ex_doi = {_bib.norm_doi(e.get('doi')): e.cle for e in ex if e.get('doi')}
        ex_tit = {(_bib.norm_titre(e.get('title')), e.get('year')): e.cle for e in ex}
        for e in entrees:
            if e.cle in ex_cles:
                erreurs.append(f'{e.cle} : clé déjà prise dans {nom} (renommer_cles.py)')
            d = _bib.norm_doi(e.get('doi')) if e.get('doi') else None
            if d and d in ex_doi:
                erreurs.append(f'{e.cle} : déjà dans {nom} sous la clé {ex_doi[d]} (même DOI)')
            elif (_bib.norm_titre(e.get('title')), e.get('year')) in ex_tit:
                avertissements.append(f'{e.cle} : même titre et même année que {ex_tit[(_bib.norm_titre(e.get("title")), e.get("year"))]} dans {nom}')

    sans_doi = [e.cle for e in entrees if not e.get('doi')]
    print(f'{fichier} : {len(entrees)} entrées, {len(cles)} clés distinctes, {len(sans_doi)} sans DOI.')
    if sans_doi:
        print('Sans DOI : ' + ', '.join(sans_doi))
    for a in avertissements:
        print('  avertissement — ' + a)
    for x in erreurs:
        print('  ERREUR — ' + x)
    print('Aucune erreur.' if not erreurs else f'{len(erreurs)} erreur(s).')
    return 1 if erreurs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
