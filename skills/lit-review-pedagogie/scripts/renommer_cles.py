"""Alignement des clés d'un .bib sur la convention : la première clé d'un nom et d'une année
reste sans lettre, les suivantes prennent b, c… (jamais a).

Usage :
    python3 renommer_cles.py nouveau.bib [--reference existant.bib ...] [--dans dossier ...] [--appliquer]

Sont renommées : les clés de nouveau.bib déjà prises dans une bibliographie de référence, et
les clés en « a ». Une clé conforme et libre garde son nom. Le remplacement est simultané
(aucun renommage en chaîne) et porte sur nouveau.bib et sur les fichiers .md, .bib, .tex, .csv
et .txt des dossiers donnés avec --dans (les bibliographies de référence ne sont jamais
modifiées) ; une fiche <ancienne clé>.md est renommée aussi. Sans --appliquer, le script
n'écrit rien : il affiche le plan. Faire une sauvegarde avant d'appliquer, et reporter les
renommages dans le gestionnaire de références (champ Extra « Citation Key: … » de Zotero).
"""
import collections
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _bib  # noqa: E402

SUFFIXES = 'bcdefghijklmnopqrstuvwxyz'
EXT = {'.md', '.bib', '.tex', '.csv', '.txt'}


def options(argv, nom):
    if nom not in argv:
        return []
    res = []
    for x in argv[argv.index(nom) + 1:]:
        if x.startswith('--'):
            break
        res.append(x)
    return res


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    bib = pathlib.Path(argv[0]).resolve()
    refs = [pathlib.Path(x).resolve() for x in options(argv, '--reference')]
    dossiers = [pathlib.Path(x).resolve() for x in options(argv, '--dans')]
    appliquer = '--appliquer' in argv

    nouv, _ = _bib.lire(bib)
    doubles = [k for k, n in collections.Counter(e.cle for e in nouv).items() if n > 1]
    if doubles:
        print('Clés en double dans le fichier, à corriger à la main d\'abord : ' + ', '.join(doubles))
        return 1
    pris = set()
    for r in refs:
        pris |= {e.cle for e in _bib.lire(r)[0]}

    groupes = collections.defaultdict(list)
    for e in nouv:
        groupes[_bib.base_cle(e.cle)[0]].append(e.cle)
    plan = {}
    occupe = set(pris)
    for base, ks in groupes.items():
        a_renommer = []
        for k in sorted(ks, key=lambda k: _bib.base_cle(k)[1]):
            if _bib.base_cle(k)[1] != 'a' and k not in occupe:
                occupe.add(k)
            else:
                a_renommer.append(k)
        for k in a_renommer:
            nv = next(c for c in [base] + [base + s for s in SUFFIXES] if c not in occupe)
            occupe.add(nv)
            plan[k] = nv

    print(f'{bib.name} : {len(nouv)} clés ; références : {len(pris)} clés ; renommages : {len(plan)}')
    for a, n in sorted(plan.items()):
        print(f'  {a:30} -> {n}')
    if not plan:
        return 0
    ambigues = sorted(k for k in plan if k in pris)
    if ambigues:
        print('\nATTENTION : ces clés existent aussi dans une bibliographie de référence. Dans les dossiers'
              ' --dans, chaque renvoi sera remplacé : ne donner que les dossiers de la nouvelle revue,'
              ' et relire les renvois qui visaient l\'entrée existante : ' + ', '.join(ambigues))

    motif = re.compile(r'(?<![\w-])(' + '|'.join(sorted(map(re.escape, plan), key=len, reverse=True)) + r')(?![\w])')
    cibles = {bib}
    for d in dossiers:
        cibles |= {p for p in d.rglob('*') if p.is_file() and p.suffix in EXT}
    cibles -= set(refs)
    occ = collections.Counter()
    for p in sorted(cibles):
        t = p.read_text(encoding='utf-8-sig' if p.suffix == '.csv' else 'utf-8', errors='replace')
        u, n = motif.subn(lambda m: plan[m.group(0)], t)
        if n:
            occ[p] = n
            if appliquer:
                p.write_text(u, encoding='utf-8-sig' if p.suffix == '.csv' else 'utf-8')
    print('\nFichiers touchés :')
    for p, n in sorted(occ.items()):
        print(f'  {p} : {n} remplacement(s)')
    fiches = [(p, p.with_name(plan[p.stem] + '.md')) for d in dossiers for p in d.rglob('*.md') if p.stem in plan]
    for a, n in fiches:
        if n.exists():
            print(f'  ATTENTION : {n} existe déjà, {a.name} n\'est pas renommée')
            continue
        print(f'  fiche {a.name} -> {n.name}')
        if appliquer:
            a.rename(n)
    print('\nAppliqué.' if appliquer else '\nÀ blanc : rien n\'est écrit. Relancer avec --appliquer.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
