# Portraits de signe animés (~55 s)

Voix off + une image par phrase, personnages en papier découpé. Texte dans `gemeaux.json`, une scène par `id`.

1. `python3 ../voix/voix_eleven2.py VOIX_ID DOSSIER gemeaux.json` : voix et minutage de chaque mot
2. `python3 sons.py DOSSIER` : bruitages calés sur les mots et fond musical original (`musique.py`)
3. `node planche.js DOSSIER/minutage.json planche.jpg 2.6,5.3,7.6` : images de contrôle
4. `node rendu.js DOSSIER sortie.mp4` : vidéo complète (environ 1 min 30)

Personnages dans `perso.js` (tenues, expressions, position des mains), décors et scènes dans `scenes.js`. Pour un autre signe : nouveau JSON et nouvelles scènes, les personnages se réutilisent. Polices Fraunces et Nunito (licence OFL).

Avant de livrer : `python3 mesures.py sortie.mp4`, à comparer aux vidéos qui marchent dans la niche.
