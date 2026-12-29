# Fiche complète d'un signe (80 à 90 s)

Format repris de la niche : tout ce qu'on sait d'un signe, une carte par ligne, puis la fiche entière à enregistrer.

- `textes/SIGNE.json` : le texte dit (une scène par `id`) et les bruitages propres au signe
- `signes/SIGNE.js` : sa couleur, sa mascotte, les lignes de sa fiche et ses scènes à lui
- `scenes.js` : les scènes communes (dates, planètes, jour, couleurs, pierre, métal, compatibilités, métiers, ciel, fin)
- `dessins.js` : outils de dessin et symboles des signes

1. `python3 ../voix/voix_eleven2.py VOIX_ID DOSSIER textes/capricorne.json` : voix et minutage de chaque mot
2. `python3 sons.py DOSSIER` : bruitages et musique (`../portrait/musique.py`)
3. `node rendu.js DOSSIER planche.jpg 3.6,8.7,25` : images de contrôle
4. `node rendu.js DOSSIER fiche.mp4` : vidéo complète (environ 2 min)

Pour un autre signe : nouveau JSON, nouveau fichier dans `signes/` (et sa ligne dans `fiche.html`), ses mots dans `MOTS` (`sons.py`), son symbole dans `GLYPHES`. Vérifier les dates du ciel (pleine lune, éclipse, planètes) avec `ephem`, à l'heure de Paris, avant de les écrire.
