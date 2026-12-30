#!/bin/bash
# Tourne un épisode 3D : tourne.sh PLAN.json SON.wav SORTIE.mp4 [processus=4]
set -e
ICI=$(cd $(dirname $0) && pwd); PLAN=$(realpath $1); SON=$2; OUT=$3; N=${4:-4}
F=/tmp/studio3d-frames; rm -rf $F; mkdir -p $F
D=$(python3 -c "import json;p=json.load(open('$PLAN'));print(json.load(open(p['minutage']))['duree'])")
T=$(python3 -c "import math;print(math.ceil($D*30))"); PART=$(( (T + N - 1) / N ))
for i in $(seq 0 $((N-1))); do NODE_PATH=$(npm root -g) node $ICI/rendu.js $PLAN $F $((i*PART))-$(((i+1)*PART)) & done; wait
ffmpeg -y -loglevel error -framerate 30 -i $F/%05d.jpg -i $SON -c:v libx264 -pix_fmt yuv420p -crf 24 -preset medium -c:a aac -b:a 160k -shortest "$OUT"
rm -rf $F; echo "ok $OUT"
