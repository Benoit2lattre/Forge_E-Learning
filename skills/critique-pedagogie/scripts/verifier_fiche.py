"""Contrôle d'une fiche de lecture : en-tête YAML lisible, champs attendus, règles complètes,
réserves graduées, renvois aux pages présents ; avertissement pour les sigles non expliqués.

Usage : python3 verifier_fiche.py fiche.md [...] [--page] [--lexique lexique.md]
  --page     : page de synthèse (pas d'en-tête ni de sections de fiche) : seuls les sigles sont contrôlés
  --lexique  : lexique dont les termes comptent comme définis ; par défaut, un fichier lexique.md
               cherché dans le dossier de la fiche et ses parents (et dans reference/)
Un sigle est expliqué s'il est développé entre parenthèses à sa première apparition (« question à
choix multiple (QCM) » ou « QCM (question à choix multiple) »), ou relié au lexique, ou défini dans
le lexique. Les sigles non expliqués sont des avertissements : ils ne font pas échouer le contrôle."""
import re, sys, pathlib
try:
    import yaml
except ImportError:  # contrôle simplifié de l'en-tête, sans bibliothèque à installer
    yaml = None


def lire_entete(texte):
    """Lecture minimale de l'en-tête : clés de premier niveau et champs des règles."""
    h, regles, dans_regles = {}, [], False
    for l in texte.splitlines():
        m = re.match(r'^([A-Za-z_]\w*):\s*(.*)$', l)
        if m:
            h[m.group(1)] = m.group(2) or None
            dans_regles = m.group(1) == 'regles'
            continue
        if dans_regles:
            m = re.match(r'^\s*-\s+(\w+):\s*(.*)$', l)
            if m:
                regles.append({})
            else:
                m = re.match(r'^\s+(\w+):\s*(.*)$', l)
            if m and regles:
                regles[-1][m.group(1)] = m.group(2).strip().strip('"\'') or '…'
    if 'regles' in h:
        h['regles'] = regles
    return h
CHAMPS = ['cle', 'reference', 'axe', 'type_etude', 'public', 'lecture', 'regles']
NIVEAUX = {'A', 'B', 'C', 'D'}
def verifier(p):
    t = p.read_text(encoding='utf-8'); pb = []
    m = re.match(r'^---\n(.*?)\n---\n', t, re.S)
    if not m: return ['en-tête YAML absent']
    if yaml is None:
        h = lire_entete(m.group(1))
    else:
        try: h = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError as e: return [f'en-tête YAML illisible : {e}']
    pb += [f'champ manquant : {c}' for c in CHAMPS if c not in h]
    for i, r in enumerate(h.get('regles') or [], 1):
        for c in ('outil', 'regle', 'niveau'):
            if not r.get(c): pb.append(f'règle {i} : champ {c} vide')
        if r.get('niveau') and str(r['niveau']) not in NIVEAUX: pb.append(f"règle {i} : niveau {r['niveau']} hors A à D")
    corps = t[m.end():]
    for s in ('En une phrase', 'Avis critique'):
        if s not in corps: pb.append(f'section absente : {s}')
    if not re.search(r'\*\*(Majeure|Importante|Mineure)\*\*', corps): pb.append('aucune réserve graduée (Majeure, Importante, Mineure)')
    renvoi = re.search(r'\bpp?\.\s?\d|§\s?[\dIVXLA-Z]|\b(?i:tableau|table|figure|fig\.)\s?[\dIVXL]\b', corps)
    sans_pagination = 'sans pagination' in str(h.get('lecture', '')) and re.search(r'section|«', corps)
    if not (renvoi or sans_pagination): pb.append('aucun renvoi à une page, un tableau ou une section')
    return pb
COURANTS = set('DOI PDF URL HTML YAML CSV XML JSON ISBN ISSN OK UK USA US EU IA AI CNRS ERIC HAL OSF ACM IEEE ASEE SAGE APA AERA BMC MDPI JSTOR NSF PLOS MIT ETS PMC CC BY ORCID GPT ET OU HTML5 CSS AND OR NOT README PsycINFO PsycARTICLES MEDLINE EMBASE CINAHL Scopus WoS'.split())
SIGLE = re.compile(r'(?<![\w/#.-])([A-Z][A-Za-z0-9]*[A-Z0-9](?:/[A-Z]+)?|\d[A-Z]/[A-Z]+)(?![\w/-])')
CODE = re.compile(r'^(?:[A-P]\d{1,2}|[LM]\d|[IVXL]+|[A-Z]\d{1,2}[a-z]?|Q\d+|N\d|FF\d|VP\d|PS\d|NP\d|S\d+)$')

def termes_lexique(chemin):
    if not chemin or not chemin.exists():
        return set()
    t = chemin.read_text(encoding='utf-8')
    noms = set()
    for m in re.finditer(r'<a id="[^"]+"></a>\*\*([^*]+)\*\*', t):
        for morceau in re.split(r'[,—()]| et ', m.group(1)):
            noms |= set(SIGLE.findall(morceau))
    return noms

def trouver_lexique(p):
    for d in [p.parent, *p.parents]:
        for c in (d / 'lexique.md', d / 'reference' / 'lexique.md'):
            if c.exists():
                return c
    return None

def sigles_non_expliques(texte, connus):
    texte = re.sub(r'^---\n.*?\n---\n', '', texte, flags=re.S)
    texte = re.sub(r'^## La source\n.*?(?=^## )', '', texte, flags=re.S | re.M)  # équipes, financeurs, supports
    texte = re.sub(r'`[^`]*`|\]\([^)]*\)|https?://\S+', ' ', texte)
    vus, manquants = set(), []
    for m in SIGLE.finditer(texte):
        s = m.group(1)
        if s in vus or CODE.match(s) or not re.search(r'[A-Z].*[A-Z]', s) \
                or s in COURANTS or s in connus or all(x in COURANTS or x in connus for x in s.split('/')):
            continue
        vus.add(s)
        autour = texte[max(0, m.start() - 3):m.end() + 3]
        apres = texte[m.end():m.end() + 3]
        if re.search(r'\(\s*' + re.escape(s) + r'\s*[),;]', autour) or apres.lstrip().startswith('(') \
                or texte[max(0, m.start() - 2):m.start()] == '[':
            continue
        manquants.append(s)
    return manquants

ok = True
args = [a for a in sys.argv[1:]]
page = '--page' in args
lex = None
if '--lexique' in args:
    lex = pathlib.Path(args[args.index('--lexique') + 1])
    args.remove(str(lex)); args.remove('--lexique')
args = [a for a in args if a != '--page']
if yaml is None:
    print('(pyyaml absent : contrôle simplifié de l\'en-tête)')
for a in args:
    p = pathlib.Path(a)
    pb = [] if page else verifier(p); ok &= not pb
    connus = termes_lexique(lex or trouver_lexique(p))
    av = sigles_non_expliques(p.read_text(encoding='utf-8'), connus)
    print(f"{a} : {'ok' if not pb else ''}"); [print('  -', x) for x in pb]
    if av:
        print('  avertissement — sigles sans explication à leur première apparition : ' + ', '.join(av))
sys.exit(0 if ok else 1)
