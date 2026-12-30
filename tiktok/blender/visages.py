# Visages des persos en blocs (style des comptes « Dans cette ville ») : yeux en amande à blanc, pupille,
# paupière noire épaisse, sourcils en barre. PNG transparents 512x512, un par expression.
# python3 visages.py DOSSIER
import sys, os, math
from PIL import Image, ImageDraw
OUT = sys.argv[1] if len(sys.argv) > 1 else 'visages'; os.makedirs(OUT, exist_ok=True)
S = 4; W = 512 * S
NOIR = '#16110f'

def courbe(cx, cy, L, h, tilt, n=40, bas=False):
    """Points d'une courbe de paupière de largeur L, bombée de h, inclinée (tilt en px : + = côté extérieur plus bas)."""
    pts = []
    for i in range(n + 1):
        u = i / n; x = cx - L / 2 + L * u
        y = cy + (h if bas else -h) * math.sin(math.pi * u) ** 0.8 + tilt * (u - 0.5)
        pts.append((x, y))
    return pts

def oeil(im, cx, cy, cote, e):
    d = ImageDraw.Draw(im)
    L = 132 * S * e.get('larg', 1); ht = 62 * S * e.get('ouv', 1); hb = 40 * S * e.get('ouv_bas', 1)
    tilt = e.get('pli', 0) * 2.6 * S * cote  # paupière : + = extérieur plus bas (triste), - = extérieur plus haut (colère)
    if e.get('ferme'):
        pts = courbe(cx, cy + 10 * S, L * 0.9, 26 * S, 0, bas=e.get('ferme') == 'heureux')
        d.line(pts, fill=NOIR, width=13 * S, joint='curve'); return
    haut = courbe(cx, cy, L, ht, tilt); bas = courbe(cx, cy, L, hb, 0, bas=True)
    if e.get('heureux'):  # paupière basse remontée en arc (sourire des yeux)
        bas = [(x, y - 26 * S * math.sin(math.pi * i / 40)) for i, (x, y) in enumerate(bas)]
    masque = Image.new('L', im.size, 0); dm = ImageDraw.Draw(masque); dm.polygon(haut + bas[::-1], fill=255)
    blanc = Image.new('RGBA', im.size, (255, 255, 255, 255)); im.paste(blanc, (0, 0), masque)
    # pupille (coupée par le blanc)
    rp = 31 * S * e.get('pupille', 1); px = cx + e.get('regard', (0, 0))[0] * 26 * S * cote ** 0 + 6 * S * cote * 0; py = cy - 4 * S + e.get('regard', (0, 0))[1] * 18 * S
    pup = Image.new('RGBA', im.size, (0, 0, 0, 0)); dp = ImageDraw.Draw(pup)
    dp.ellipse([px - rp, py - rp, px + rp, py + rp], fill=NOIR)
    hr = 13 * S * rp / (31 * S); dp.ellipse([px - rp * 0.15 - hr, py - rp * 0.45 - hr, px - rp * 0.15 + hr, py - rp * 0.45 + hr], fill='white')
    hr2 = hr * 0.45; dp.ellipse([px + rp * 0.35 - hr2, py + rp * 0.3 - hr2, px + rp * 0.35 + hr2, py + rp * 0.3 + hr2], fill='white')
    im.paste(pup, (0, 0), Image.composite(pup.split()[3], Image.new('L', im.size, 0), masque))
    d = ImageDraw.Draw(im)
    d.line(haut, fill=NOIR, width=15 * S, joint='curve')  # paupière haute épaisse
    x1, y1 = haut[-1] if cote > 0 else haut[0]; d.line([(x1, y1), (x1 + 16 * S * cote, y1 - 6 * S)], fill=NOIR, width=12 * S)  # petite queue
    d.line(bas, fill=NOIR, width=5 * S, joint='curve')

def sourcil(d, cx, cy, cote, e):
    L = 120 * S; k = e.get('sa', 0) * S; y = cy - e.get('sh', 0) * S; ep = 22 * S
    # k > 0 : intérieur baissé (colère) ; k < 0 : intérieur relevé (triste)
    xi, xo = cx - cote * L / 2, cx + cote * L / 2
    yi, yo = y + k, y - k * 0.3
    d.polygon([(xi, yi - ep / 2), (xo, yo - ep / 2 - 3 * S), (xo, yo + ep / 2 - 6 * S), (xi, yi + ep / 2)], fill=NOIR)

def bouche(d, f):
    SB = S * 1.35; cx, cy = 256 * S, 396 * S
    if f == 'plat': d.line([cx - 34 * SB, cy, cx + 34 * SB, cy], fill=NOIR, width=int(10 * SB))
    elif f == 'sourire': d.arc([cx - 52 * SB, cy - 44 * SB, cx + 52 * SB, cy + 20 * SB], 25, 155, fill=NOIR, width=int(10 * SB))
    elif f == 'grand':
        d.chord([cx - 62 * SB, cy - 34 * SB, cx + 62 * SB, cy + 58 * SB], 0, 180, fill='#3b1414'); d.chord([cx - 50 * SB, cy - 30 * SB, cx + 50 * SB, cy + 2 * SB], 0, 180, fill='white')
        d.ellipse([cx - 26 * SB, cy + 22 * SB, cx + 26 * SB, cy + 50 * SB], fill='#c4505a')
    elif f == 'triste': d.arc([cx - 40 * SB, cy + 4 * SB, cx + 40 * SB, cy + 50 * SB], 205, 335, fill=NOIR, width=int(10 * SB))
    elif f == 'o': d.ellipse([cx - 18 * SB, cy - 16 * SB, cx + 18 * SB, cy + 24 * SB], fill='#3b1414')
    elif f == 'ouvert': d.chord([cx - 34 * SB, cy - 22 * SB, cx + 34 * SB, cy + 30 * SB], 0, 180, fill='#3b1414')
    elif f == 'dents':
        d.rounded_rectangle([cx - 50 * SB, cy - 16 * SB, cx + 50 * SB, cy + 22 * SB], int(10 * SB), fill='white', outline=NOIR, width=int(7 * SB))
        d.line([cx - 50 * SB, cy + 3 * SB, cx + 50 * SB, cy + 3 * SB], fill=NOIR, width=int(5 * SB))
    elif f == 'tremble':
        pts = [(cx - 44 * SB + i * 11 * SB, cy + 14 * SB + (6 if i % 2 else -6) * SB) for i in range(9)]; d.line(pts, fill=NOIR, width=int(9 * SB), joint='curve')
    elif f == 'pleure': d.chord([cx - 42 * SB, cy - 8 * SB, cx + 42 * SB, cy + 46 * SB], 180, 360, fill='#3b1414')

EXPR = {
    'neutre':    dict(b='plat'),
    'sourire':   dict(b='sourire', heureux=True, sh=6, joues=True),
    'rire':      dict(b='grand', ferme='heureux', sh=10, joues=True),
    'triste':    dict(b='triste', sa=-18, sh=4, pli=18, ouv=0.8, regard=(0, 0.5)),
    'pleure':    dict(b='pleure', sa=-22, sh=6, pli=20, ouv=0.7, larmes=True, regard=(0, 0.4)),
    'surpris':   dict(b='o', sh=26, ouv=1.25, ouv_bas=1.2, pupille=0.75),
    'peur':      dict(b='tremble', sa=-16, sh=22, ouv=1.2, ouv_bas=1.1, pupille=0.6),
    'colere':    dict(b='dents', sa=22, sh=-2, pli=-22, ouv=0.75),
    'determine': dict(b='plat', sa=14, pli=-12, ouv=0.8),
    'emu':       dict(b='sourire', sa=-14, sh=6, heureux=True, larmes=True, joues=True),
    'yeux_fermes': dict(b='sourire', ferme='heureux', joues=True),
    'parle':     dict(b='ouvert'),
    'parle_triste': dict(b='ouvert', sa=-18, sh=4, pli=18, ouv=0.8, regard=(0, 0.5)),
    'parle_colere': dict(b='ouvert', sa=22, sh=-2, pli=-22, ouv=0.75),
    'pensif':    dict(b='plat', sa=-6, sh=10, regard=(0.6, -0.5)),
    'inquiet':   dict(b='tremble', sa=-14, sh=12, ouv=1.05),
}
for nom, e in EXPR.items():
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if e.get('joues'):
        for cx in (128, 384): d.ellipse([cx * S - 46 * S, 318 * S, cx * S + 46 * S, 350 * S], fill=(255, 110, 110, 80))
    for cx, cote in ((150 * S, -1), (362 * S, 1)):
        oeil(im, cx, 250 * S, cote, e); sourcil(ImageDraw.Draw(im), cx, 150 * S, cote, e)
    d = ImageDraw.Draw(im)
    if e.get('larmes'):
        for cx in (150, 362):
            d.rounded_rectangle([cx * S - 12 * S, 292 * S, cx * S + 12 * S, 400 * S], 12 * S, fill=(110, 185, 255, 235))
            d.ellipse([cx * S - 16 * S, 392 * S, cx * S + 16 * S, 420 * S], fill=(110, 185, 255, 235))
    bouche(d, e['b'])
    im.resize((512, 512), Image.LANCZOS).save(f'{OUT}/{nom}.png')
print(len(EXPR), 'visages')
