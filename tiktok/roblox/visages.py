# Visages expressifs façon « Dans cette ville » : yeux en amande à sclère blanche, gros iris sombre avec reflet
# en fenêtre, sourcils épais, petite bouche. Décalque 1024x1024 avec alpha, posé sur la tête Roblox.
#   python3 visages.py            -> génère visages/<expr>.png pour toutes les expressions
import os, math
from PIL import Image, ImageDraw, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ICI, 'visages')
S = 2  # suréchantillonnage
N = 1024

# paramètres par expression : sourcil (hauteur, angle intérieur en degrés, épaisseur), yeux (ouverture 0-1, iris r,
# regard dx dy, paupière basse), bouche (type, largeur, ouverture), extras
EXPR = {
    'neutre':    dict(sourcil=(0.0, 0, 1.0), oeil=(1.0, 1.0, 0, 0, 0), bouche=('ligne', 0.26, 0.0)),
    'sourire':   dict(sourcil=(0.02, -4, 1.0), oeil=(0.95, 1.0, 0, 0, 0.1), bouche=('sourire', 0.32, 0.3)),
    'joie':      dict(sourcil=(0.05, -8, 1.0), oeil=(0.75, 1.0, 0, 0.1, 0.35), bouche=('sourire', 0.4, 0.8)),
    'triste':    dict(sourcil=(0.02, 22, 1.0), oeil=(0.9, 1.05, 0, 0.1, 0.0), bouche=('triste', 0.26, 0.2), larme=True),
    'pleure':    dict(sourcil=(0.03, 28, 1.0), oeil=(0.6, 1.05, 0, 0.15, 0.0), bouche=('triste', 0.3, 0.5), larme=True, larme2=True),
    'inquiet':   dict(sourcil=(0.06, 18, 0.95), oeil=(1.0, 0.95, 0.04, 0, 0), bouche=('ligne_tordue', 0.24, 0.0), goutte=True),
    'peur':      dict(sourcil=(0.1, 20, 0.95), oeil=(1.15, 0.8, 0, -0.05, 0), bouche=('o', 0.18, 0.45)),
    'choc':      dict(sourcil=(0.12, 6, 1.0), oeil=(1.25, 0.75, 0, 0, 0), bouche=('o', 0.2, 0.6)),
    'colere':    dict(sourcil=(-0.03, -22, 1.2), oeil=(0.8, 0.95, 0, 0, 0), bouche=('colere', 0.3, 0.25)),
    'furieux':   dict(sourcil=(-0.05, -28, 1.3), oeil=(0.7, 0.9, 0, 0, 0), bouche=('cri', 0.34, 0.7)),
    'determine': dict(sourcil=(-0.02, -14, 1.15), oeil=(0.85, 1.0, 0, 0, 0.05), bouche=('ligne', 0.28, 0.0)),
    'pensif':    dict(sourcil=(0.0, 6, 1.0), oeil=(0.9, 1.0, 0.12, -0.06, 0.1), bouche=('ligne_petite', 0.16, 0.0)),
    'parle':     dict(sourcil=(0.0, 0, 1.0), oeil=(1.0, 1.0, 0, 0, 0), bouche=('o', 0.2, 0.35)),
    'parle_triste': dict(sourcil=(0.02, 22, 1.0), oeil=(0.9, 1.05, 0, 0.1, 0.0), bouche=('o', 0.18, 0.3), larme=True),
    'parle_colere': dict(sourcil=(-0.03, -22, 1.2), oeil=(0.8, 0.95, 0, 0, 0), bouche=('cri', 0.3, 0.5)),
    'gene':      dict(sourcil=(0.04, 14, 0.95), oeil=(0.9, 1.0, 0.1, 0.08, 0.15), bouche=('sourire', 0.22, 0.1), rougeur=True),
    'malicieux': dict(sourcil=(-0.01, -12, 1.05), oeil=(0.7, 1.0, 0.08, 0, 0.25), bouche=('sourire_coin', 0.3, 0.2)),
    'endormi':   dict(sourcil=(0.02, 4, 0.95), oeil=(0.0, 1.0, 0, 0, 0), bouche=('ligne_petite', 0.14, 0.0)),
    'clin':      dict(sourcil=(0.0, -4, 1.0), oeil=(1.0, 1.0, 0, 0, 0), bouche=('sourire', 0.3, 0.2), clin=True),
}

NOIR = (24, 20, 22, 255)
BLANC = (250, 250, 248, 255)


def amande(cx, cy, w, h, ouverture, cote):
    """Polygone d'œil en amande : coin externe pointu, coin interne arrondi. cote = -1 (gauche) / 1 (droite)."""
    pts = []
    n = 40
    for i in range(n + 1):
        t = i / n
        a = math.pi * t  # paupière haute
        x = cx - w / 2 + w * t
        pts.append((x, cy - h * ouverture * 0.55 * math.sin(a) ** 0.85))
    for i in range(n + 1):
        t = 1 - i / n
        a = math.pi * t
        x = cx - w / 2 + w * t
        pts.append((x, cy + h * 0.45 * math.sin(a) ** 1.3))
    # pointe externe : on étire légèrement le coin externe vers l'extérieur et le haut
    out = []
    for x, y in pts:
        u = (x - cx) / (w / 2) * cote  # 1 = côté externe
        if u > 0.3:
            x += cote * (u - 0.3) * w * 0.12; y -= (u - 0.3) * h * 0.08
        out.append((x, y))
    return out


def dessiner(expr, taille=N):
    p = EXPR[expr]
    W = taille * S
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = W / 1024.0  # unité
    # géométrie de base
    ecart = 0.175 * 1024 * u
    cy = 0.49 * 1024 * u
    ew, eh = 0.37 * 1024 * u, 0.28 * 1024 * u
    ouv, ir, dx, dy, paup = p['oeil']
    for cote, cx in ((-1, W / 2 - ecart), (1, W / 2 + ecart)):
        ferme = (ouv <= 0.05) or (p.get('clin') and cote == 1)
        if ferme:
            # trait de paupière fermée
            d.line([(cx - ew / 2, cy + eh * 0.15), (cx, cy + eh * 0.3), (cx + ew / 2, cy + eh * 0.15)], fill=NOIR, width=int(18 * u), joint='curve')
            continue
        poly = amande(cx, cy, ew, eh, ouv, cote)
        # contour épais : on dessine la forme en noir agrandie puis le blanc
        contour = int(14 * u)
        d.polygon(poly, fill=NOIR)
        # masque interne pour iris
        inner = Image.new('L', (W, W), 0); di = ImageDraw.Draw(inner)
        poly_in = [(cx + (x - cx) * (1 - contour / (ew / 2)), cy + (y - cy) * (1 - contour / (eh / 2) * 0.9)) for x, y in poly]
        di.polygon(poly_in, fill=255)
        oeil = Image.new('RGBA', (W, W), (0, 0, 0, 0)); do = ImageDraw.Draw(oeil)
        do.polygon(poly_in, fill=BLANC)
        # iris : gros disque sombre
        r = eh * 0.47 * ir
        icx, icy = cx + dx * ew + cote * 0.0, cy + dy * eh + eh * 0.04
        do.ellipse([icx - r, icy - r, icx + r, icy + r], fill=(30, 24, 26, 255))
        do.ellipse([icx - r * 0.86, icy - r * 0.86, icx + r * 0.86, icy + r * 0.86], fill=(22, 18, 20, 255))
        # reflet en fenêtre (4 carreaux) en haut à gauche de l'iris
        rx, ry, rw = icx - r * 0.35, icy - r * 0.4, r * 0.42
        do.rounded_rectangle([rx - rw / 2, ry - rw / 2, rx + rw / 2, ry + rw / 2], radius=rw * 0.12, fill=(236, 240, 248, 255))
        do.line([(rx, ry - rw / 2), (rx, ry + rw / 2)], fill=(22, 18, 20, 255), width=int(5 * u))
        do.line([(rx - rw / 2, ry), (rx + rw / 2, ry)], fill=(22, 18, 20, 255), width=int(5 * u))
        # petit reflet secondaire
        do.ellipse([icx + r * 0.3, icy + r * 0.25, icx + r * 0.48, icy + r * 0.43], fill=(230, 232, 240, 255))
        # paupière basse (sourire) : on remonte le bas de l'œil avec de la peau = on masque
        if paup > 0:
            dm = ImageDraw.Draw(inner)
            dm.polygon([(cx - ew, cy + eh * (0.5 - paup * 0.6)), (cx + ew, cy + eh * (0.5 - paup * 0.6)), (cx + ew, cy + eh), (cx - ew, cy + eh)], fill=0)
            # trait de paupière
            d.line([(cx - ew * 0.45, cy + eh * (0.5 - paup * 0.6)), (cx + ew * 0.45, cy + eh * (0.5 - paup * 0.6))], fill=NOIR, width=int(10 * u))
        oeil.putalpha(Image.fromarray(__import__('numpy').minimum(__import__('numpy').array(oeil.split()[3]), __import__('numpy').array(inner))))
        im.alpha_composite(oeil)
        d = ImageDraw.Draw(im)
    # sourcils : barres épaisses, légèrement effilées à l'intérieur
    sh, sang, sep = p['sourcil']
    for cote, cx in ((-1, W / 2 - ecart), (1, W / 2 + ecart)):
        by = cy - eh * 0.82 - sh * 1024 * u
        ang = math.radians(sang) * cote  # positif = intérieur plus haut (tristesse)
        L = ew * 1.0; th = 48 * u * sep
        x0, x1 = cx - cote * L * 0.5, cx + cote * L * 0.5  # x0 = côté interne
        y0, y1 = by - math.sin(ang) * L * 0.5 * -1, by + math.sin(ang) * L * 0.5 * -1
        # polygone effilé : plus épais à l'extérieur
        nx, ny = -(y1 - y0), (x1 - x0); ln = math.hypot(nx, ny); nx, ny = nx / ln, ny / ln
        pts = [(x0 + nx * th * 0.35, y0 + ny * th * 0.35), (x1 + nx * th * 0.6, y1 + ny * th * 0.6),
               (x1 - nx * th * 0.6, y1 - ny * th * 0.6), (x0 - nx * th * 0.35, y0 - ny * th * 0.35)]
        d.polygon(pts, fill=NOIR)
    # bouche
    typ, bw, bo = p['bouche']
    mx, my = W / 2, cy + eh * 1.1 + 0.03 * 1024 * u
    bw *= 1024 * u * 1.4; lw = int(16 * u)
    if typ == 'ligne':
        d.line([(mx - bw / 2, my), (mx + bw / 2, my)], fill=NOIR, width=lw)
    elif typ == 'ligne_petite':
        d.line([(mx - bw / 2, my), (mx + bw / 2, my + 2 * u)], fill=NOIR, width=lw)
    elif typ == 'ligne_tordue':
        d.line([(mx - bw / 2, my + 6 * u), (mx - bw / 6, my - 6 * u), (mx + bw / 6, my + 6 * u), (mx + bw / 2, my - 6 * u)], fill=NOIR, width=lw, joint='curve')
    elif typ == 'sourire':
        d.arc([mx - bw / 2, my - bw * 0.5 - bo * 40 * u, mx + bw / 2, my + bw * (0.25 + bo * 0.3)], 15, 165, fill=NOIR, width=lw)
        if bo > 0.5:  # bouche ouverte
            d.chord([mx - bw / 2, my - bw * 0.2, mx + bw / 2, my + bw * 0.5], 0, 180, fill=(40, 20, 26, 255))
            d.chord([mx - bw / 2 + 6 * u, my - bw * 0.05, mx + bw / 2 - 6 * u, my + bw * 0.12], 0, 180, fill=(245, 245, 245, 255))
    elif typ == 'sourire_coin':
        d.arc([mx - bw / 2, my - bw * 0.6, mx + bw / 2 + bw * 0.2, my + bw * 0.2], 30, 150, fill=NOIR, width=lw)
    elif typ == 'triste':
        d.arc([mx - bw / 2, my - 4 * u, mx + bw / 2, my + bw * (0.6 + bo)], 200, 340, fill=NOIR, width=lw)
    elif typ == 'o':
        rh = bw * (0.5 + bo * 0.9); rw = bw * 0.5
        d.ellipse([mx - rw, my - rh * 0.5, mx + rw, my + rh * 0.5], fill=NOIR)
        d.ellipse([mx - rw + 7 * u, my - rh * 0.5 + 7 * u, mx + rw - 7 * u, my + rh * 0.5 - 7 * u], fill=(48, 22, 28, 255))
    elif typ == 'colere':
        d.line([(mx - bw / 2, my + 4 * u), (mx - bw / 6, my - 8 * u), (mx + bw / 6, my - 8 * u), (mx + bw / 2, my + 4 * u)], fill=NOIR, width=lw, joint='curve')
    elif typ == 'cri':
        rh = bw * (0.4 + bo * 0.8); rw = bw * 0.5
        d.polygon([(mx - rw, my - rh * 0.2), (mx + rw, my - rh * 0.2), (mx + rw * 0.7, my + rh * 0.6), (mx - rw * 0.7, my + rh * 0.6)], fill=NOIR)
        d.polygon([(mx - rw + 8 * u, my - rh * 0.2 + 8 * u), (mx + rw - 8 * u, my - rh * 0.2 + 8 * u), (mx + rw * 0.7 - 6 * u, my + rh * 0.6 - 8 * u), (mx - rw * 0.7 + 6 * u, my + rh * 0.6 - 8 * u)], fill=(48, 22, 28, 255))
        d.rectangle([mx - rw + 10 * u, my - rh * 0.2 + 9 * u, mx + rw - 10 * u, my - rh * 0.2 + 26 * u], fill=(245, 245, 245, 255))
    # extras
    if p.get('larme'):
        lx = W / 2 + ecart + ew * 0.1; ly = cy + eh * 0.55
        d.ellipse([lx - 9 * u, ly, lx + 9 * u, ly + 34 * u], fill=(140, 200, 245, 235))
        d.ellipse([lx - 5 * u, ly + 4 * u, lx + 1 * u, ly + 12 * u], fill=(240, 250, 255, 255))
        if p.get('larme2'):
            lx = W / 2 - ecart - ew * 0.1
            d.ellipse([lx - 9 * u, ly + 10 * u, lx + 9 * u, ly + 44 * u], fill=(140, 200, 245, 235))
    if p.get('goutte'):
        gx, gy = W / 2 + ecart + ew * 0.7, cy - eh * 1.0
        d.polygon([(gx, gy - 26 * u), (gx + 14 * u, gy + 6 * u), (gx - 14 * u, gy + 6 * u)], fill=(140, 200, 245, 235))
        d.ellipse([gx - 15 * u, gy - 6 * u, gx + 15 * u, gy + 22 * u], fill=(140, 200, 245, 235))
    if p.get('rougeur'):
        for cx in (W / 2 - ecart - ew * 0.15, W / 2 + ecart + ew * 0.15):
            blush = Image.new('RGBA', (W, W), (0, 0, 0, 0)); db = ImageDraw.Draw(blush)
            db.ellipse([cx - 60 * u, cy + eh * 0.75, cx + 60 * u, cy + eh * 0.75 + 46 * u], fill=(235, 110, 120, 120))
            im.alpha_composite(blush.filter(ImageFilter.GaussianBlur(14 * u)))
            d = ImageDraw.Draw(im)
    return im.resize((taille, taille), Image.LANCZOS)


def generer(dossier=OUT, exprs=None):
    os.makedirs(dossier, exist_ok=True)
    for e in exprs or EXPR:
        dessiner(e).save(os.path.join(dossier, e + '.png'))
    return dossier


if __name__ == '__main__':
    generer()
    # planche de contrôle
    noms = list(EXPR); cols = 5; rows = (len(noms) + cols - 1) // cols
    pl = Image.new('RGB', (cols * 300, rows * 300), (216, 170, 135)); dd = ImageDraw.Draw(pl)
    for i, e in enumerate(noms):
        im = Image.open(os.path.join(OUT, e + '.png')).resize((300, 300), Image.LANCZOS)
        pl.paste(im, ((i % cols) * 300, (i // cols) * 300), im); dd.text(((i % cols) * 300 + 8, (i // cols) * 300 + 6), e, fill=(60, 30, 20))
    pl.save(os.path.join(OUT, '_planche.jpg'), quality=88)
