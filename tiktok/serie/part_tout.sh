#!/bin/bash
# Série « partenaire parfait 2027 » : serie/part_tout.sh VOIX_ID SORTIE [signe...]
set -e
V=$1; OUT=$2; shift 2; ICI=$(cd $(dirname $0) && pwd)
python3 $ICI/partenaire.py /tmp/part
mkdir -p "$OUT"
LISTE=${@:-$(cd /tmp/part && ls *.json | sed 's/\.json$//')}
for n in $LISTE; do
  W=/tmp/sv-p/$n
  [ -f $W/voix_sfx.wav ] || { python3 $ICI/../voix/voix_eleven2.py $V $W /tmp/part/$n.json > /dev/null; python3 $ICI/../voix/bruitages.py $W > /dev/null; }
  rm -rf $W/frames; node $ICI/../voix/render.js $W/minutage.json $W/frames "" $ICI/partenaire.html
  ffmpeg -y -loglevel error -framerate 30 -i $W/frames/%05d.jpg -i $W/voix_sfx.wav -c:v libx264 -pix_fmt yuv420p -crf 20 -preset veryfast -c:a aac -b:a 160k -shortest /tmp/p-out.mp4
  cp /tmp/p-out.mp4 "$OUT/partenaire-2027-$n.mp4"; rm -rf $W/frames; echo "ok $n"
done
echo FIN
