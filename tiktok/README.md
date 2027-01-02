Générateur des posts TikTok (diaporamas 1080x1920 et vidéos texte à l'écran).
Copier ce dossier dans /tmp/tk avec pdf1.png et pdf6.png (pages du PDF exemple), puis `node render.js [post|videos]`.
Les vidéos : images dans out/frames-*, assemblées avec ffmpeg (30 i/s, libx264).

Classements « Les 3 signes » : `node tiktok/classement.js v_page2027 SORTIE.mp4` rend la vidéo finie de 20 s, musique comprise (environ 1 min). Un classement de plus = une entrée `classement(...)` dans `gen.html`. Titre : 860 px de large au maximum, sinon il passe à la ligne.
