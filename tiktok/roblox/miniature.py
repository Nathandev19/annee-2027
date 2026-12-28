# Miniature d'épisode (1080x1920) : image rendue sans sous-titres, assombrie en haut, bandeau « BRUMEVILLE · ÉPISODE N » en jaune,
# titre Montserrat Black en blanc cassé, mot(s) clé(s) en jaune (ou COULEUR_CLE=#hex).
#   python3 miniature.py IMAGE.png SORTIE.jpg N "LIGNE 1|LIGNE 2|LIGNE 3" "mot clé 1,mot clé 2" [y_titre=480]
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

src, out, num, titre = sys.argv[1:5]
cles = [c.strip().upper() for c in (sys.argv[5] if len(sys.argv) > 5 else '').split(',') if c.strip()]
Y0 = int(sys.argv[6]) if len(sys.argv) > 6 else 480
POLICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio3d', 'fonts', 'Montserrat.ttf')
BLANC, JAUNE = (244, 241, 234), (255, 201, 60)
CLE = tuple(int(os.environ['COULEUR_CLE'].lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) if os.environ.get('COULEUR_CLE') else JAUNE   # couleur des mots clés (COULEUR_CLE=#ff6fae)


def police(taille):
    f = ImageFont.truetype(POLICE, taille)
    try: f.set_variation_by_name('Black')
    except Exception:
        try: f.set_variation_by_axes([900])
        except Exception: pass
    return f


im = Image.open(src).convert('RGB').resize((1080, 1920), Image.LANCZOS)
# assombrissement progressif du haut (lisibilité du titre)
voile = Image.new('L', (1, 1920))
if Y0 > 960:  # titre en bas de l'image : on assombrit le bas (le visage reste clair en haut)
    for y in range(1920): voile.putpixel((0, y), int(max(0, min(1, (y - (Y0 - 380)) / 640)) * 185))
else:
    for y in range(1920): voile.putpixel((0, y), int(max(0, 1 - y / (Y0 + 620)) * 190))
voile = voile.resize((1080, 1920))
im = Image.composite(Image.new('RGB', im.size, (8, 10, 20)), im, voile)
d = ImageDraw.Draw(im)

# bandeau
fb = police(44); texte_b = f'BRUMEVILLE  •  ÉPISODE {num}'
w = d.textlength(texte_b, font=fb); d.text(((1080 - w) / 2, Y0 - 100), texte_b, font=fb, fill=JAUNE)

# titre : lignes centrées, mots clés en jaune, contour sombre
ft = police(96); y = Y0
for ligne in titre.upper().split('|'):
    mots = ligne.split(' ')
    larg = [d.textlength(m + ' ', font=ft) for m in mots]
    x = (1080 - sum(larg)) / 2
    for m, lw in zip(mots, larg):
        coul = CLE if any(m.strip('.,!?') == c or (len(c.split()) > 1 and m.strip('.,!?') in c.split()) for c in cles) else BLANC
        d.text((x, y), m, font=ft, fill=coul, stroke_width=6, stroke_fill=(10, 10, 20))
        x += lw
    y += 112
im.save(out, quality=92)
print(out, im.size)
