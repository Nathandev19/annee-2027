#!/bin/bash
# Génère les 12 vidéos de la série + le classement avec une voix ElevenLabs : serie/tout_eleven.sh VOIX_ID SORTIE [signe...]
set -e
V=$1; OUT=$2; shift 2; ICI=$(cd $(dirname $0) && pwd)
python3 $ICI/signes.py /tmp/serie-scripts
mkdir -p $OUT
LISTE=${@:-$(cd /tmp/serie-scripts && ls *.json | sed 's/\.json$//') classement}
for n in $LISTE; do
  W=/tmp/sv-eleven/$n
  if [ $n = classement ]; then f=$ICI/../voix/script.json; page=$ICI/../voix/anim.html; sortie="$OUT/video-voix-5-signes-2027.mp4"
  else f=/tmp/serie-scripts/$n.json; page=$ICI/anim.html; sortie="$OUT/tu-es-$n-2027.mp4"; fi
  python3 $ICI/../voix/voix_eleven.py $V $W $f > /dev/null
  rm -rf $W/frames; node $ICI/../voix/render.js $W/minutage.json $W/frames "" $page
  ffmpeg -y -loglevel error -framerate 30 -i $W/frames/%05d.jpg -i $W/voix.wav -c:v libx264 -pix_fmt yuv420p -crf 20 -preset veryfast -c:a aac -b:a 160k -shortest "$sortie"
  rm -rf $W/frames; echo "ok $n"
done
