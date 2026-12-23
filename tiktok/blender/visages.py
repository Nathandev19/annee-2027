# Visages des persos en blocs (style « Dans cette ville ») : PNG transparents 512x512, un par expression.
# python3 visages.py DOSSIER
import sys, os, math
from PIL import Image, ImageDraw
OUT = sys.argv[1] if len(sys.argv) > 1 else 'visages'; os.makedirs(OUT, exist_ok=True)
S = 4; W = 512 * S
def oeil(d, cx, cy, ouv=1.0, regard=(0, 0), larme=False, ferme=False, cil=False):
    rx, ry = 40 * S, 54 * S * ouv
    if ferme:
        d.arc([cx - rx, cy - 20 * S, cx + rx, cy + 30 * S], 200, 340, fill='#1b1412', width=9 * S); return
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill='#1b1412')
    hx, hy = cx - 12 * S + regard[0] * 10 * S, cy - 18 * S * ouv + regard[1] * 8 * S
    d.ellipse([hx - 11 * S, hy - 13 * S, hx + 11 * S, hy + 13 * S], fill='white')
    d.ellipse([cx + 8 * S, cy + 14 * S * ouv, cx + 16 * S, cy + 22 * S * ouv], fill='white')
def sourcil(d, cx, cy, angle, cote, h=0):
    # angle < 0 : intérieur relevé (triste) ; angle > 0 : intérieur baissé (colère)
    L = 44 * S; k = -angle * 2.6 * S; y = cy - h * S
    pts = [(cx - L, y), (cx + L, y - k)] if cote < 0 else [(cx - L, y - k), (cx + L, y)]
    d.line(pts[0] + pts[1], fill='#2a1d18', width=14 * S)
    for x, yy in pts: d.ellipse([x - 7 * S, yy - 7 * S, x + 7 * S, yy + 7 * S], fill='#2a1d18')
def bouche(d, forme):
    cx, cy = 256 * S, 372 * S
    if forme == 'sourire': d.arc([cx - 46 * S, cy - 40 * S, cx + 46 * S, cy + 22 * S], 20, 160, fill='#3a1e1a', width=11 * S)
    elif forme == 'grand': d.chord([cx - 52 * S, cy - 30 * S, cx + 52 * S, cy + 46 * S], 0, 180, fill='#5a1f1f'); d.chord([cx - 40 * S, cy - 26 * S, cx + 40 * S, cy + 0], 0, 180, fill='white')
    elif forme == 'triste': d.arc([cx - 40 * S, cy + 0, cx + 40 * S, cy + 50 * S], 205, 335, fill='#3a1e1a', width=11 * S)
    elif forme == 'o': d.ellipse([cx - 16 * S, cy - 14 * S, cx + 16 * S, cy + 22 * S], fill='#5a1f1f')
    elif forme == 'plat': d.line([cx - 30 * S, cy + 6 * S, cx + 30 * S, cy + 6 * S], fill='#3a1e1a', width=11 * S)
    elif forme == 'serre': d.line([cx - 34 * S, cy + 10 * S, cx + 34 * S, cy + 2 * S], fill='#3a1e1a', width=11 * S)
EXPR = {  # sourcils (angle, hauteur), yeux (ouverture), bouche, larmes, joues
    'neutre':   dict(sa=0, sh=0, ouv=1.0, b='plat'),
    'sourire':  dict(sa=-4, sh=4, ouv=0.95, b='sourire', joues=True),
    'rire':     dict(sa=-6, sh=8, ouv=1, b='grand', joues=True, ferme=True),
    'triste':   dict(sa=-16, sh=6, ouv=0.85, b='triste'),
    'pleure':   dict(sa=-20, sh=8, ouv=0.8, b='triste', larmes=True),
    'surpris':  dict(sa=0, sh=22, ouv=1.15, b='o'),
    'peur':     dict(sa=-18, sh=18, ouv=1.1, b='o'),
    'colere':   dict(sa=20, sh=-4, ouv=0.8, b='serre'),
    'determine':dict(sa=14, sh=-2, ouv=0.85, b='plat'),
    'emu':      dict(sa=-14, sh=8, ouv=0.85, b='sourire', joues=True, larmes=True),
    'yeux_fermes': dict(sa=-4, sh=4, ouv=1, b='sourire', ferme=True, joues=True),
    'parle':    dict(sa=0, sh=4, ouv=1.0, b='o'),
}
for nom, e in EXPR.items():
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if e.get('joues'):
        for cx in (150, 362): d.ellipse([cx * S - 40 * S, 300 * S, cx * S + 40 * S, 330 * S], fill=(255, 120, 120, 90))
    for cx, cote in ((186 * S, -1), (326 * S, 1)):
        oeil(d, cx, 250 * S, e['ouv'], ferme=e.get('ferme', False))
        sourcil(d, cx, 170 * S, e['sa'], cote, e['sh'])
    if e.get('larmes'):
        for cx in (186, 326): d.rounded_rectangle([cx * S - 10 * S, 290 * S, cx * S + 10 * S, 380 * S], 10 * S, fill=(120, 190, 255, 230))
    bouche(d, e['b'])
    im.resize((512, 512), Image.LANCZOS).save(f'{OUT}/{nom}.png')
print(len(EXPR), 'visages')
