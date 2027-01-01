# Un signe, une histoire

Vidéo d'environ 100 s sur UN signe, avec voix : chaque phrase est une action dans un lieu, avec lui et toi à l'image.

1. Texte : `textes/SIGNE.json`. Voix : `DEBUT=0.05 FIN=0.5 python3 ../voix/voix_eleven2.py VOIX_ID DOSSIER textes/SIGNE.json`
2. Musique et bruitages : `python3 sons.py DOSSIER`
3. Contrôle : `node rendu.js DOSSIER planche.jpg 0,5,10` ; vidéo : `NB=4 node rendu.js DOSSIER sortie.mp4` (2 min)

Les scènes (`scenes.js`) sont écrites pour le Capricorne. Autre signe : nouvelles scènes, mais on garde les décors (salon, rue, balcon, cartons), les points 1 à 5 et la fin.
Recette mesurée : accroche avec le nom du signe avant 4 s, voix dès la première image, 145 à 216 mots/min, cadeau dit après l'histoire seulement, puis question.
Le mois de l'amour dépend de la date de naissance : ne jamais en annoncer un par signe.
