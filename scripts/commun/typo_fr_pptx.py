r"""Espaces insécables de la typographie française dans un .pptx (dossier dézippé ou fichier).

PowerPoint coupe la ligne sur une espace ordinaire : un « ? », un « : » ou un guillemet fermant peut
alors se retrouver seul en début de ligne, surtout après un changement de modèle ou de police.
Ce script remplace, dans le texte des diapositives :
  - l'espace avant : ; ? ! et » par une espace insécable (U+00A0) ;
  - l'espace après « par une espace insécable.
Il travaille paragraphe par paragraphe, à travers les découpages en « runs » de PowerPoint.
Le texte des formules IguanaTeX (attributs descr, étiquettes) n'est pas touché.

Usage : python typo_fr_pptx.py entree.pptx sortie.pptx      (ou : python typo_fr_pptx.py dossier_dezippe)
"""
import re, shutil, sys, tempfile, zipfile
from pathlib import Path

NBSP = " "
AVANT = re.compile(r"[  ](?=[:;?!»])")
APRES = re.compile(r"(?<=«)[  ]")
T = re.compile(r"(<a:t>)(.*?)(</a:t>)|<a:br\b[^>]*/>", re.S)


def paragraphe(p: str) -> tuple[str, int]:
    morceaux = list(T.finditer(p))
    textes = [m.group(2) if m.group(1) else "\n" for m in morceaux]
    tout = "".join(textes)
    neuf = APRES.sub(NBSP, AVANT.sub(NBSP, tout))
    if neuf == tout:
        return p, 0
    n = sum(a != b for a, b in zip(tout, neuf))
    out, pos, k = [], 0, 0
    for m, t in zip(morceaux, textes):
        seg = neuf[k:k + len(t)]; k += len(t)
        out.append(p[pos:m.start()])
        out.append(m.group(1) + seg + m.group(3) if m.group(1) else m.group(0))
        pos = m.end()
    out.append(p[pos:])
    return "".join(out), n


def fichier(f: Path) -> int:
    x = f.read_text(encoding="utf-8")
    total = 0
    def rep(m):
        nonlocal total
        s, n = paragraphe(m.group(0)); total += n; return s
    y = re.sub(r"<a:p>.*?</a:p>", rep, x, flags=re.S)
    if total:
        f.write_text(y, encoding="utf-8")
    return total


def dossier(d: Path) -> dict:
    return {f.name: n for f in sorted((d / "ppt/slides").glob("slide*.xml")) if (n := fichier(f))}


if __name__ == "__main__":
    src = Path(sys.argv[1])
    if src.is_dir():
        print(dossier(src))
    else:
        with tempfile.TemporaryDirectory() as tmp:
            zipfile.ZipFile(src).extractall(tmp)
            r = dossier(Path(tmp))
            out = Path(sys.argv[2])
            with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
                for p in sorted(Path(tmp).rglob("*")):
                    if p.is_file():
                        z.write(p, p.relative_to(tmp).as_posix())
            print(r)
