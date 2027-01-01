# Deux personnes, un seul signe

« Verseau de janvier, ou Verseau de février ? » : vidéo de 85 s environ, voix, personnages découpés et cadeau dit à voix haute.

1. Textes et réglages des scènes : `textes.py` écrit `textes/SIGNE.json`.
2. Voix : `python3 ../voix/voix_eleven2.py VOIX_ID DOSSIER textes/SIGNE.json`
3. Son : `python3 sons.py DOSSIER`
4. Images de contrôle : `node rendu.js DOSSIER planche.jpg 2,8,15` ; vidéo : `node rendu.js DOSSIER sortie.mp4`

Le mois de l'amour dépend de la date de naissance : la vidéo le dit et n'en annonce jamais un par signe.
Personnages : `../portrait/perso.js`. Un accessoire apparaît sur le mot indiqué dans `textes.py` ; un mot trop tardif laisse l'image vide.
