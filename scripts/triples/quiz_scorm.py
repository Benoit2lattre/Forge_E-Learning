"""Quiz « Plutôt Mathis, Mériem ou Phil ? » : paquet SCORM 1.2 pour Moodle.

Sept situations du cours, trois façons de s'y prendre (une par triplé),
l'ordre des réponses mélangé à chaque passage. Aucune note : à la fin,
l'étudiant voit son profil (trois barres), le message qui lui correspond,
le mot du prof et l'invitation à poser des questions.

Moodle enregistre, pour chaque étudiant :
  - les 7 réponses (interactions q1 à q7 : mathis, meriem ou phil) ;
  - le profil (interaction « profil », par exemple mathis2-meriem4-phil1).
Le rapport « Interactions » de l'activité s'exporte en CSV ; analyse_quiz.py
en tire l'analyse pour la promotion.

Le texte (situations, conseils, mot du prof) est dans donnees/quiz_profil.json :
c'est la seule source, partagée avec analyse_quiz.py.

    python scripts/triples/quiz_scorm.py --avatars <dossier des avatars> \
        --profil profils/Autre/BD_Green_ColorScheme.tex -o quiz_triples_scorm.zip

N'utilise que la bibliothèque standard de Python (les têtes restent en SVG).
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
DONNEES = ICI / "donnees"

TRIPLES = ["mathis", "meriem", "phil"]
NOMS = {"mathis": "Mathis", "meriem": "Mériem", "phil": "Phil"}
ROLES = {"mathis": "roleMath", "meriem": "roleMeca", "phil": "rolePhy"}
ATTITUDE_RESULTAT = "satisfaction"


def lire_quiz():
    return json.loads((DONNEES / "quiz_profil.json").read_text(encoding="utf-8"))


def couleurs_profil(fichier):
    """Couleurs hexadécimales des triplés (et de la couleur du cours), lues dans le profil LaTeX."""
    texte = Path(fichier).read_text(encoding="utf-8")
    definies = {}
    for nom, r, g, b in re.findall(r"\\definecolor\{(\w+)\}\{rgb\}\{([\d.]+),([\d.]+),([\d.]+)\}", texte):
        definies[nom] = "#%02X%02X%02X" % tuple(round(float(x) * 255) for x in (r, g, b))
    for nom, base in re.findall(r"\\colorlet\{(\w+)\}\{(\w+)\}", texte):
        if base in definies:
            definies[nom] = definies[base]
    voulus = list(ROLES.values()) + ["roleMC"]
    manquants = [r for r in voulus if r not in definies]
    if manquants:
        raise SystemExit(f"Rôles absents du profil : {', '.join(manquants)}")
    couleurs = {q: definies[ROLES[q]] for q in TRIPLES}
    couleurs["cours"] = definies["roleMC"]
    return couleurs


def classer(compte):
    """Règle du résultat, la même que dans le quiz.

    compte : {triplé: nombre de réponses}, total 7.
    Renvoie (genre, triplés) : ("plutot", [a]) si un triplé a 4 réponses ou plus ;
    ("entre", [a, b, autre]) si deux triplés ont 3 ; ("equilibre", [a]) pour 3-2-2.
    """
    ordre = sorted(TRIPLES, key=lambda q: -compte[q])
    a, b, c = ordre
    if compte[a] >= 4:
        return "plutot", [a]
    if compte[b] == 3:
        return "entre", [a, b, c]
    return "equilibre", [a]


MANIFESTE = """<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="forge-triples-quiz-profil" version="1.0"
  xmlns="http://www.imsproject.org/xsd/imscp_rootv1p1p2"
  xmlns:adlcp="http://www.adlnet.org/xsd/adlcp_rootv1p2"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.imsproject.org/xsd/imscp_rootv1p1p2 imscp_rootv1p1p2.xsd http://www.imsglobal.org/xsd/imsmd_rootv1p2p1 imsmd_rootv1p2p1.xsd http://www.adlnet.org/xsd/adlcp_rootv1p2 adlcp_rootv1p2.xsd">
  <metadata><schema>ADL SCORM</schema><schemaversion>1.2</schemaversion></metadata>
  <organizations default="org">
    <organization identifier="org">
      <title>{titre}</title>
      <item identifier="item_quiz" identifierref="res_quiz"><title>{titre}</title></item>
    </organization>
  </organizations>
  <resources>
    <resource identifier="res_quiz" type="webcontent" adlcp:scormtype="sco" href="index.html">
{fichiers}
    </resource>
  </resources>
</manifest>
"""

PAGE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITRE__</title>
<style>
  :root { --cours: __COURS__; --encre: #1F2A30; --doux: #5B6870; --fond: #F4F6F5; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: "Segoe UI", Helvetica, Arial, sans-serif; color: var(--encre);
         background: #fff; line-height: 1.45; }
  main { max-width: 760px; margin: 0 auto; padding: 24px 20px 40px; }
  h1 { color: var(--cours); font-size: 1.5rem; margin: 0 0 12px; }
  h2 { color: var(--cours); font-size: 1.15rem; margin: 28px 0 8px; }
  .avance { color: var(--doux); font-size: .9rem; margin-bottom: 6px; }
  .jauge { height: 6px; background: #E3E8E6; border-radius: 3px; margin-bottom: 20px; }
  .jauge > div { height: 6px; background: var(--cours); border-radius: 3px; width: 0; }
  .situation { font-size: 1.15rem; font-weight: 600; margin: 0 0 16px; }
  .choix { display: block; width: 100%; text-align: left; font: inherit; color: inherit;
           background: #fff; border: 1.5px solid #C9D2CE; border-radius: 10px;
           padding: 14px 16px; margin: 0 0 10px; cursor: pointer; }
  .choix:hover, .choix:focus-visible { border-color: var(--cours); background: var(--fond); outline: none; }
  .choix[aria-pressed="true"] { border-color: var(--cours); background: var(--fond); box-shadow: inset 4px 0 0 var(--cours); }
  .boutons { display: flex; gap: 10px; margin-top: 16px; flex-wrap: wrap; }
  .bouton { font: inherit; border-radius: 8px; padding: 9px 16px; cursor: pointer;
            border: 1.5px solid var(--cours); background: #fff; color: var(--cours); }
  .bouton.plein { background: var(--cours); color: #fff; }
  .bouton:disabled { opacity: .4; cursor: default; }
  .ligne { display: grid; grid-template-columns: 64px 80px 1fr 48px; align-items: center; gap: 12px; margin: 8px 0; }
  .ligne img { width: 64px; height: 64px; }
  .ligne .nom { font-weight: 600; }
  .barre { height: 18px; background: #EEF1F0; border-radius: 4px; }
  .barre > div { height: 18px; border-radius: 4px; }
  .nombre { text-align: right; font-variant-numeric: tabular-nums; color: var(--doux); }
  .message { font-size: 1.15rem; font-weight: 600; margin: 18px 0 6px; }
  .message:focus, .situation:focus { outline: none; }
  .encart { padding: 10px 14px; border-left: 4px solid var(--cours); background: var(--fond); border-radius: 0 6px 6px 0; }
  .mot p { margin: 0 0 10px; }
  .note { color: var(--doux); font-size: .9rem; }
  .cache { display: none; }
</style>
</head>
<body>
<main>
  <h1>__TITRE__</h1>

  <section id="accueil">
    <p id="consigne"></p>
    <div class="boutons"><button class="bouton plein" id="commencer">Commencer</button></div>
  </section>

  <section id="quiz" class="cache" aria-live="polite">
    <div class="avance" id="avance"></div>
    <div class="jauge" aria-hidden="true"><div id="jauge"></div></div>
    <p class="situation" id="situation" tabindex="-1"></p>
    <div id="reponses" role="group" aria-labelledby="situation"></div>
    <div class="boutons"><button class="bouton" id="precedent">Situation précédente</button></div>
  </section>

  <section id="resultat" class="cache">
    <h2>Votre profil</h2>
    <div id="barres"></div>
    <p class="message" id="message"></p>
    <p id="conseil"></p>
    <p class="note" id="fiche"></p>
    <h2>Le mot du prof</h2>
    <div class="encart mot" id="mot"></div>
    <h2>Une question ?</h2>
    <p id="invitation"></p>
    <div class="boutons"><button class="bouton" id="refaire">Refaire le quiz</button></div>
    <p class="note" id="etat"></p>
  </section>
</main>

<script>
const QUIZ = __QUIZ__;
const COULEURS = __COULEURS__;
const TRIPLES = ["mathis", "meriem", "phil"];
const NOMS = {mathis: "Mathis", meriem: "Mériem", phil: "Phil"};

/* ---------- SCORM 1.2 ---------- */
function trouverAPI(w) {
  let n = 0;
  while (w && n < 20) {
    if (w.API) return w.API;
    if (w.parent === w) break;
    w = w.parent; n++;
  }
  return null;
}
const API = trouverAPI(window) || (window.opener && trouverAPI(window.opener));
let scormOuvert = false;
if (API) { try { scormOuvert = API.LMSInitialize("") === "true"; } catch (e) { scormOuvert = false; } }
function lire(cle) { return scormOuvert ? API.LMSGetValue(cle) : ""; }
function ecrire(cle, val) { if (scormOuvert) API.LMSSetValue(cle, String(val)); }
function fermer() {
  if (!scormOuvert) return;
  scormOuvert = false;
  try { API.LMSCommit(""); API.LMSFinish(""); } catch (e) {}
}
window.addEventListener("pagehide", fermer);
window.addEventListener("beforeunload", fermer);

/* ---------- Règle du résultat (la même que analyse_quiz.py) ---------- */
function classer(c) {
  const o = TRIPLES.slice().sort((x, y) => c[y] - c[x]);
  if (c[o[0]] >= 4) return {genre: "plutot", t: [o[0]]};
  if (c[o[1]] === 3) return {genre: "entre", t: o};
  return {genre: "equilibre", t: [o[0]]};
}

/* ---------- Déroulé ---------- */
const N = QUIZ.questions.length;
let reponses = new Array(N).fill(null);
let ordres = [];
let i = 0;

function melanger() {
  ordres = QUIZ.questions.map(() => {
    const t = TRIPLES.slice();
    for (let k = t.length - 1; k > 0; k--) { const j = Math.floor(Math.random() * (k + 1)); [t[k], t[j]] = [t[j], t[k]]; }
    return t;
  });
}

function montrer(id) {
  for (const s of ["accueil", "quiz", "resultat"]) document.getElementById(s).classList.toggle("cache", s !== id);
  window.scrollTo(0, 0);
}

function afficherQuestion() {
  const q = QUIZ.questions[i];
  document.getElementById("avance").textContent = "Situation " + (i + 1) + " sur " + N;
  document.getElementById("jauge").style.width = (100 * i / N) + "%";
  document.getElementById("situation").textContent = q.texte;
  const zone = document.getElementById("reponses");
  zone.replaceChildren();
  for (const t of ordres[i]) {
    const b = document.createElement("button");
    b.className = "choix";
    b.textContent = q.reponses[t];
    b.setAttribute("aria-pressed", reponses[i] === t ? "true" : "false");
    b.addEventListener("click", () => choisir(t));
    zone.appendChild(b);
  }
  document.getElementById("precedent").disabled = (i === 0);
  document.getElementById("situation").focus({preventScroll: true});
}

function choisir(t) {
  reponses[i] = t;
  if (i < N - 1) { i++; afficherQuestion(); }
  else terminer();
}

function compter(r) {
  const c = {mathis: 0, meriem: 0, phil: 0};
  for (const t of r) if (t) c[t]++;
  return c;
}

function terminer() {
  const c = compter(reponses);
  QUIZ.questions.forEach((q, k) => {
    ecrire("cmi.interactions." + k + ".id", q.id);
    ecrire("cmi.interactions." + k + ".type", "choice");
    ecrire("cmi.interactions." + k + ".student_response", reponses[k]);
    ecrire("cmi.interactions." + k + ".result", "neutral");
  });
  ecrire("cmi.interactions." + N + ".id", "profil");
  ecrire("cmi.interactions." + N + ".type", "fill-in");
  ecrire("cmi.interactions." + N + ".student_response", "mathis" + c.mathis + "-meriem" + c.meriem + "-phil" + c.phil);
  ecrire("cmi.interactions." + N + ".result", "neutral");
  ecrire("cmi.suspend_data", JSON.stringify({r: reponses}));
  ecrire("cmi.core.lesson_status", "completed");
  if (scormOuvert) API.LMSCommit("");
  afficherResultat(reponses);
}

function afficherResultat(r) {
  const c = compter(r);
  const barres = document.getElementById("barres");
  barres.replaceChildren();
  for (const t of TRIPLES) {
    const ligne = document.createElement("div");
    ligne.className = "ligne";
    const img = document.createElement("img");
    img.src = "images/" + t + ".svg"; img.alt = "";
    const nom = document.createElement("span");
    nom.className = "nom"; nom.textContent = NOMS[t];
    const barre = document.createElement("div");
    barre.className = "barre";
    const plein = document.createElement("div");
    plein.style.width = (100 * c[t] / N) + "%";
    plein.style.background = COULEURS[t];
    barre.appendChild(plein);
    const nombre = document.createElement("span");
    nombre.className = "nombre"; nombre.textContent = c[t] + " / " + N;
    ligne.append(img, nom, barre, nombre);
    barres.appendChild(ligne);
  }
  const k = classer(c);
  let message, conseil;
  if (k.genre === "plutot") {
    message = "Vous êtes plutôt " + NOMS[k.t[0]] + ".";
    conseil = QUIZ.conseils[k.t[0]];
  } else if (k.genre === "entre") {
    message = "Vous êtes entre " + NOMS[k.t[0]] + " et " + NOMS[k.t[1]] + ".";
    conseil = QUIZ.regard[k.t[2]];
  } else {
    message = "Plutôt " + NOMS[k.t[0]] + ", mais les trois regards vous sont familiers.";
    conseil = QUIZ.conseils[k.t[0]];
  }
  document.getElementById("message").textContent = message;
  document.getElementById("conseil").textContent = conseil;
  document.getElementById("fiche").textContent = QUIZ.fiche;
  const mot = document.getElementById("mot");
  mot.replaceChildren();
  for (const p of QUIZ.mot_du_prof) { const e = document.createElement("p"); e.textContent = p; mot.appendChild(e); }
  document.getElementById("invitation").textContent = QUIZ.invitation;
  document.getElementById("etat").textContent = API
    ? "Vos réponses sont enregistrées ; seul votre enseignant les voit."
    : "Aperçu hors de Moodle : rien n'est enregistré.";
  montrer("resultat");
  document.getElementById("message").setAttribute("tabindex", "-1");
  document.getElementById("message").focus({preventScroll: true});
}

function demarrer() {
  reponses = new Array(N).fill(null);
  i = 0; melanger(); montrer("quiz"); afficherQuestion();
}

document.getElementById("consigne").textContent = QUIZ.consigne;
document.getElementById("commencer").addEventListener("click", demarrer);
document.getElementById("refaire").addEventListener("click", demarrer);
document.getElementById("precedent").addEventListener("click", () => { if (i > 0) { i--; afficherQuestion(); } });

/* Retour sur l'activité : on remontre le dernier résultat. */
try {
  const s = JSON.parse(lire("cmi.suspend_data") || "null");
  if (s && Array.isArray(s.r) && s.r.length === N && s.r.every(t => TRIPLES.includes(t))) {
    reponses = s.r; afficherResultat(reponses);
  }
} catch (e) {}
if (lire("cmi.core.lesson_status") === "not attempted") ecrire("cmi.core.lesson_status", "incomplete");
</script>
</body>
</html>
"""


def page_html(quiz, couleurs):
    def js(objet):
        return json.dumps(objet, ensure_ascii=False).replace("</", "<\\/")
    return (PAGE.replace("__TITRE__", quiz["titre"])
                .replace("__COURS__", couleurs["cours"])
                .replace("__QUIZ__", js(quiz))
                .replace("__COULEURS__", js({q: couleurs[q] for q in TRIPLES})))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--avatars", required=True, help="dossier des avatars SVG (sous-dossier tete/)")
    p.add_argument("--profil", required=True, help="jeu de couleurs LaTeX du profil")
    p.add_argument("-o", "--sortie", default="quiz_triples_scorm.zip", help="paquet SCORM à écrire")
    p.add_argument("--apercu", help="dossier où écrire aussi la page dépliée, pour la relire dans un navigateur")
    a = p.parse_args()

    quiz = lire_quiz()
    couleurs = couleurs_profil(a.profil)
    tetes = {q: Path(a.avatars) / "tete" / f"{q}_{ATTITUDE_RESULTAT}.svg" for q in TRIPLES}
    for f in tetes.values():
        if not f.exists():
            raise SystemExit(f"Avatar introuvable : {f} (lancez d'abord triples.py)")
    page = page_html(quiz, couleurs)
    fichiers = ["index.html"] + [f"images/{q}.svg" for q in TRIPLES]
    manifeste = MANIFESTE.format(titre=quiz["titre"], fichiers="\n".join(
        f'      <file href="{f}"/>' for f in fichiers))

    sortie = Path(a.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(sortie, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("imsmanifest.xml", manifeste)
        z.writestr("index.html", page)
        for q, f in tetes.items():
            z.write(f, f"images/{q}.svg")
    print(f"Écrit : {sortie}")
    if a.apercu:
        d = Path(a.apercu)
        (d / "images").mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page, encoding="utf-8")
        for q, f in tetes.items():
            (d / "images" / f"{q}.svg").write_bytes(f.read_bytes())
        print(f"Aperçu : {d / 'index.html'}")


if __name__ == "__main__":
    main()
