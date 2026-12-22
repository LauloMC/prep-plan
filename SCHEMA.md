# Carnet d'entraînement — v2 : fonctionnement et format

Page unique `index.html` (GitHub Pages), aucune dépendance, aucun appel réseau. Données dans le `localStorage` du navigateur (clé `fge.log.v1`), programme intégré dans la page (`<script id="program-data">`) ou chargé depuis un `program.json` (clé `fge.program.v2`).

## Fichiers du dépôt
- `program.json` — le programme (source de vérité, éditable à la main ou par une IA). **C'est le seul fichier à modifier au quotidien.**
- `template.html` — le code de l'app (HTML + JS), avec les marqueurs `__V2_CSS__` et `__PROGRAM_JSON__`.
- `v2.css` — le style (palette chaude, Poiret One / Josefin Sans). `fonts/` — les deux polices (woff2, licence OFL), intégrées en base64.
- `sw.src.js`, `manifest.json`, `icon-192.png`, `icon-512.png` — l'app installable (PWA) : hors-ligne, icône, bannière « nouvelle version ».
- `build.py` — assemble `index.html` et `sw.js` à partir des fichiers ci-dessus. Lancé automatiquement par GitHub Actions à chaque push (`.github/workflows/pages.yml`) ; en local : `python3 build.py`.
- `index.html`, `sw.js` — générés. Ne pas éditer à la main.
- `SCHEMA.md` (ce fichier), `PLAN.md` (contexte et décisions), `PROMPT.md` (comment demander une mise à jour à une IA).

## Déploiement
- GitHub → Settings → Pages → Source : **GitHub Actions** (plus « Deploy from a branch »).
- Chaque push sur `main` reconstruit et publie en 1–2 min. Onglet Actions pour voir le résultat.
- Sur le téléphone : l'app détecte la nouvelle version et affiche « Recharger ». Les données ne sont pas touchées.
- Mise à jour du programme sans ordinateur : github.com → `program.json` → crayon → coller → Commit. L'Action fait le reste.

## program.json
```
version      "2.0.0-AAAA-MM-JJ" (affiché dans Plus)
start        lundi de la semaine 1 (numérotation S01…)
profile      clé du profil actif
profiles     { clé: { name, pattern, note } }
pattern      motif hebdo par défaut : { "1": "A", "2": "HYROX", … "0": "REST" }  (0 = dimanche)
templates    { clé: { title, type, duration, goal, blocks:[{title, items:[…]}], notes:[…] } }
state        { clé_prog: prescription }   ← prescriptions de départ
rules        [ {key, text} ]  règles de progression affichées dans Bilan
goals        [ {test, target, label} ]   cibles affichées dans Objectifs
tests        [ noms des mesures du test ]
glossary     { id: {name, how, cues:[…], why} }   fiches ⓘ
nutrition    [ lignes ]
history      [ {from, to, text} ]  journal du programme
```
`type` d'un template : `strength` | `short` | `hyrox` | `run` | `walk` | `rest` (rest = pas une séance, un tap la coche).

### Exercice (item)
```
{ "id": "row",            clé du glossaire (fiche ⓘ)
  "ex": "Rowing 1 bras",  texte affiché
  "sets": "{row}",        texte, ou {clé} remplacé par la prescription courante
  "rest": "75 s",         crée le chrono ⏱ ("90 s", "2 min")
  "note": "…",
  "prog": "row" }         facultatif : lie l'exercice à state[row] → compteur de séries, bouton « ! », progression
```
Si `sets` contient une durée ("3 × 40 s", "1 × 30 min"), un chrono d'effort ▶ apparaît.

### Prescription (state[clé])
- kind `reps` : `sets, reps, minReps, maxReps, minSets, maxSets`
- kind `load` : idem + `load, step, maxLoad?`
- kind `time` : `sets, secs, minSecs, maxSecs, stepSecs, minSets, maxSets`
- `label`, `unit` pour l'affichage.
Les ajustements de l'utilisatrice sont dans `log.state[clé]` (surcharge partielle). « Remettre les prescriptions au départ » vide `log.state`.

## Progression (onglet Bilan)
Chaque dimanche (ou plus tard), l'app regarde la dernière semaine passée contenant une séance v2 faite et propose, par exercice lié :
- toutes les séries faites (compteur au max) sans « ! » → +1 rep (`reps`, `load`), +stepSecs (`time`) ;
- au maxReps : +1 série et retour à minReps (`reps`) ; charge +step et retour à minReps si la semaine précédente était aussi complète (`load`) ;
- « ! » → inchangé ; « ! » deux semaines de suite → −1 série ou −1 cran de charge ;
- séries incomplètes ou séance non faite → inchangé ;
- 4 semaines de suite à ≥ 4 séances → proposition de semaine légère (−1 série partout, `deloadFrom` mémorisé ; « Terminer et reprendre » restaure).
Chaque ligne est cochable ; « Valider le bilan » écrit `log.state` et `log.reviews[lundi]`. Les séances enregistrées avec l'ancien plan (sans `tpl`) sont ignorées par la progression.

## Export (log)
```
sessions  { "AAAA-MM-JJ": { status: "done"|"skip", tpl, items:{idx: n|true}, flags:{idx:true}, rpe, dur, km, kg, note, doneDate } }
extras    [ {id, date, type, title, dur, km, kg, rpe, note} ]   séances ajoutées
swaps     [ [dateA, dateB] ]       échanges de séances (contenus permutés)
patterns  [ {from: lundi, pattern} ]   motifs hebdo modifiés, appliqués à partir de `from`
state     { clé: {sets, reps, load, secs, deloadFrom?} }
reviews   { lundi: {at, deloaded} }
tests     [ {date, week, values:{nom: valeur}} ]
weights   [ {date, kg} ]
profile   clé du profil choisi
```
`items[idx]` : index de l'exercice dans l'ordre des blocs (0 = premier de l'échauffement). Un nombre = séries faites ; `true` = coché (exercice sans séries).

## Modifier le programme sans IA
- Changer une charge ou un schéma : Bilan → « Ajuster une prescription à la main ».
- Changer les jours : Semaine → « Modifier le motif hebdo » (à partir de cette semaine ou de la prochaine).
- Remplacer une séance ponctuellement : dans la fiche, « Remplacer aujourd'hui par ».
- Ajouter un exercice ou une séance type : éditer `program.json` (templates, state, glossary), `python3 build.py`, push. Ou charger le `program.json` depuis Plus sans pousser.
