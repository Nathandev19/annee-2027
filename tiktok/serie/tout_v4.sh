#!/bin/bash
# 12 vidéos de la série + classement : voix ElevenLabs v4 en une prise + bruitages. serie/tout_v4.sh VOIX_ID SORTIE [signe... | classement]
set -e
V=$1; OUT=$2; shift 2; ICI=$(cd $(dirname $0) && pwd)
python3 $ICI/signes.py /tmp/serie-scripts
mkdir -p $OUT
LISTE=${@:-$(cd /tmp/serie-scripts && ls *.json | sed 's/\.json$//') classement}
for n in $LISTE; do
  W=/tmp/sv-v4/$n
  if [ $n = classement ]; then f=$ICI/../voix/script.json; page=$ICI/../voix/anim.html; sortie="$OUT/video-voix-5-signes-2027.mp4"
  else f=/tmp/serie-scripts/$n.json; page=$ICI/anim.html; sortie="$OUT/tu-es-$n-2027.mp4"; fi
  python3 $ICI/../voix/voix_eleven2.py $V $W $f > /dev/null
  python3 $ICI/../voix/bruitages.py $W > /dev/null
  rm -rf $W/frames; node $ICI/../voix/render.js $W/minutage.json $W/frames "" $page
  ffmpeg -y -loglevel error -framerate 30 -i $W/frames/%05d.jpg -i $W/voix_sfx.wav -c:v libx264 -pix_fmt yuv420p -crf 20 -preset veryfast -c:a aac -b:a 160k -shortest /tmp/v4-out.mp4
  cp /tmp/v4-out.mp4 "$sortie"; rm -rf $W/frames; echo "ok $n"
done
echo FIN
