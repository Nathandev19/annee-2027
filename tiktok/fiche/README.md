# Fiche complète d'un signe (environ 80 s)

Format repris de la niche : tout ce qu'on sait d'un signe, une carte par ligne, puis la fiche entière à enregistrer. Texte dans `scorpion.json`, une scène par `id`.

1. `python3 ../voix/voix_eleven2.py VOIX_ID DOSSIER scorpion.json` : voix et minutage de chaque mot
2. `python3 sons.py DOSSIER` : bruitages et musique (`../portrait/musique.py`)
3. `node rendu.js DOSSIER planche.jpg 3.6,8.7,25` : images de contrôle
4. `node rendu.js DOSSIER fiche.mp4` : vidéo complète (moins de 2 min)

Pour un autre signe : nouveau JSON, sa mascotte dans `dessins.js`, ses lignes dans `scenes.js`. Vérifier les dates du ciel (pleine lune, planètes) avec `ephem` avant de les écrire.
