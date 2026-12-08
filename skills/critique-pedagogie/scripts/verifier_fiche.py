"""Contrôle d'une fiche de lecture : en-tête YAML lisible, champs attendus, règles complètes,
réserves graduées, renvois aux pages présents. Usage : python3 verifier_fiche.py fiche.md [...]"""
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
ok = True
if yaml is None:
    print('(pyyaml absent : contrôle simplifié de l\'en-tête)')
for a in sys.argv[1:]:
    pb = verifier(pathlib.Path(a)); ok &= not pb
    print(f"{a} : {'ok' if not pb else ''}"); [print('  -', x) for x in pb]
sys.exit(0 if ok else 1)
