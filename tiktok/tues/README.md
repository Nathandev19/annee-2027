# « Tu es [signe] », affiche pleine page

Portrait complet d'un signe, environ 1 min 50, un dessin plein cadre toutes les 2 secondes. `W` = dossier de travail.

1. Texte : `taureau.txt`, un paragraphe par ligne, `{repère}` au début de chaque plan. Puis `python3 decoupe.py json taureau.txt W.json`
2. Voix : `DEBUT=0.05 FIN=0.5 python3 ../voix/voix_eleven2.py VOIX_ID W W.json`
3. Silences raccourcis : `python3 serrer.py W .24`, puis plans : `python3 decoupe.py plans taureau.txt W`
4. Son : `python3 sons.py W`
5. Contrôle : `node rendu.js W planche.jpg 0,5,10` ; vidéo : `NB=4 node rendu.js W sortie.mp4` (4 min), puis réencoder (`hqdn3d=3:2:3:3`, crf 25) car le grain alourdit le fichier

Autre signe : nouveau texte, nouveau personnage (`taureau.js`) et nouveaux plans (`scenes.js`) ; `outils.js` et `tues.html` resservent.
Vérifier les dates du ciel avec `ephem`. Ne jamais annoncer un mois de l'amour par signe. Une seule demande, à la fin.
