# Planche de comparaison : notre image à gauche, la référence à droite, même hauteur.
#   python3 comparer.py NOTRE.png REF.jpg SORTIE.jpg "titre gauche" "titre droite"
import sys, os
from PIL import Image, ImageDraw, ImageFont

a, b, out = sys.argv[1:4]
tg = sys.argv[4] if len(sys.argv) > 4 else 'Brumeville (nous)'
td = sys.argv[5] if len(sys.argv) > 5 else 'Moussa City (référence)'
H = 1280
ims = []
for p in (a, b):
    im = Image.open(p).convert('RGB'); im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS); ims.append(im)
W = ims[0].width + ims[1].width + 24
pl = Image.new('RGB', (W, H + 70), (18, 18, 20)); d = ImageDraw.Draw(pl)
try: f = ImageFont.truetype(os.path.join(os.path.dirname(__file__), '..', 'studio3d', 'fonts', 'Montserrat.ttf'), 36); f.set_variation_by_name('Bold')
except Exception: f = ImageFont.load_default()
x = 0
for im, t in zip(ims, (tg, td)):
    pl.paste(im, (x, 70)); d.text((x + 16, 18), t, fill=(240, 240, 240), font=f); x += im.width + 24
pl.save(out, quality=90)
print(out, pl.size)
