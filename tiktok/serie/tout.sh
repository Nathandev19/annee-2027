#!/bin/bash
# Génère les 12 vidéos de la série : serie/tout.sh PIPER_DIR SORTIE
set -e
P=$1; OUT=$2; ICI=$(cd $(dirname $0) && pwd)
python3 $ICI/signes.py /tmp/serie-scripts
mkdir -p $OUT
for f in /tmp/serie-scripts/*.json; do
  n=$(basename $f .json); W=/tmp/sv/$n
  python3 $ICI/../voix/voix.py $P/piper/piper $P/voice/fr-siwis-medium.onnx $W $f > /dev/null
  rm -rf $W/frames; node $ICI/../voix/render.js $W/minutage.json $W/frames "" $ICI/anim.html
  ffmpeg -y -loglevel error -framerate 30 -i $W/frames/%05d.jpg -i $W/voix.wav -c:v libx264 -pix_fmt yuv420p -crf 20 -preset veryfast -c:a aac -b:a 160k -shortest "$OUT/tu-es-$n-2027.mp4"
  rm -rf $W/frames; echo "ok $n"
done
