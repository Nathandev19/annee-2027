# Visages v3, dans l'esprit des comptes de référence : œil = amande blanche, paupière haute épaisse, pupille ronde sombre avec
# un petit reflet, sourcil épais séparé, petite bouche. Simples, lisibles, mignons. Décalque 1024x1024 avec alpha, posé sur la tête.
#   python3 visages.py            -> génère visages/<expr>.png (+ <expr>_b.png = même visage, yeux fermés, pour les clignements)
import os, math
from PIL import Image, ImageDraw, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ICI, 'visages')
S = 3      # suréchantillonnage
N = 1024
TRAIT = (38, 24, 20, 255)      # brun très sombre (plus doux que le noir)
BLANC = (253, 252, 248, 255)
PUPILLE = (30, 20, 18, 255)
BOUCHE = (86, 30, 34, 255)
LANGUE = (226, 110, 110, 255)

# Par expression :
#   sourcil = (hauteur en plus, angle : + = intérieur relevé (triste), - = froncé, courbure)
#   oeil    = (ouverture 0..1.6, taille pupille, regard dx, dy, paupière haute abaissée 0..1, forme 'amande'|'rond'|'arc_joie'|'ferme')
#   bouche  = (type, largeur, ouverture)
EXPR = {
    'neutre':     dict(sourcil=(0.0, 0, 0.3), oeil=(1.0, 1.0, 0, 0, 0, 'amande'), bouche=('ligne', 0.13, 0)),
    'sourire':    dict(sourcil=(0.012, 3, 0.5), oeil=(1.0, 1.0, 0, 0, 0, 'amande'), bouche=('sourire', 0.2, 0)),
    'joie':       dict(sourcil=(0.03, 4, 0.7), oeil=(1.0, 1.0, 0, 0, 0, 'arc_joie'), bouche=('rire', 0.24, 0.8)),
    'rire':       dict(sourcil=(0.035, 6, 0.7), oeil=(1.0, 1.0, 0, 0, 0, 'arc_joie'), bouche=('rire', 0.3, 1.0)),
    'emerveille': dict(sourcil=(0.05, 6, 0.7), oeil=(1.45, 1.25, 0, -0.04, 0, 'rond'), bouche=('rire', 0.2, 0.55), etoiles=True),
    'triste':     dict(sourcil=(0.012, 19, 0.25), oeil=(0.92, 1.0, 0, 0.2, 0.0, 'amande'), bouche=('triste', 0.15, 0)),
    'pleure':     dict(sourcil=(0.02, 26, 0.2), oeil=(0.85, 1.0, 0, 0.2, 0.12, 'amande'), bouche=('triste', 0.2, 0.3), larmes=True),
    'inquiet':    dict(sourcil=(0.03, 16, 0.2), oeil=(1.1, 0.85, 0.1, 0.0, 0, 'amande'), bouche=('ondule', 0.15, 0), goutte=True),
    'peur':       dict(sourcil=(0.06, 20, 0.3), oeil=(1.5, 0.6, 0, 0, 0, 'rond'), bouche=('ondule', 0.2, 0.3)),
    'choc':       dict(sourcil=(0.075, 4, 0.8), oeil=(1.55, 0.62, 0, 0, 0, 'rond'), bouche=('o', 0.085, 0.75)),
    'colere':     dict(sourcil=(-0.03, -20, 0.0), oeil=(0.85, 0.95, 0, 0, 0.3, 'amande'), bouche=('triste', 0.18, 0.1)),
    'furieux':    dict(sourcil=(-0.035, -26, 0.0), oeil=(0.8, 0.9, 0, 0, 0.38, 'amande'), bouche=('cri', 0.22, 0.7)),
    'determine':  dict(sourcil=(-0.018, -13, 0.0), oeil=(0.95, 1.0, 0, 0, 0.2, 'amande'), bouche=('sourire_coin', 0.15, 0)),
    'pensif':     dict(sourcil=(0.015, 5, 0.4), oeil=(1.0, 1.0, 0.13, -0.12, 0, 'amande'), bouche=('ligne_cote', 0.09, 0)),
    'parle':      dict(sourcil=(0.01, 0, 0.4), oeil=(1.0, 1.0, 0, 0, 0, 'amande'), bouche=('o', 0.09, 0.45)),
    'parle_triste': dict(sourcil=(0.012, 19, 0.25), oeil=(0.92, 1.0, 0, 0.2, 0.0, 'amande'), bouche=('o', 0.075, 0.35)),
    'parle_colere': dict(sourcil=(-0.03, -20, 0.0), oeil=(0.85, 0.95, 0, 0, 0.3, 'amande'), bouche=('cri', 0.18, 0.5)),
    'gene':       dict(sourcil=(0.02, 14, 0.2), oeil=(0.95, 1.0, 0.12, 0.12, 0.1, 'amande'), bouche=('ondule', 0.13, 0), rougeur=True),
    'malicieux':  dict(sourcil=(-0.005, -8, 0.3), oeil=(0.9, 1.0, 0.1, 0, 0.42, 'amande'), bouche=('sourire_coin', 0.19, 0)),
    'endormi':    dict(sourcil=(0.0, 3, 0.3), oeil=(1.0, 1.0, 0, 0, 0, 'ferme'), bouche=('ligne', 0.08, 0)),
    'clin':       dict(sourcil=(0.012, 3, 0.5), oeil=(1.0, 1.0, 0, 0, 0, 'amande'), bouche=('sourire', 0.21, 0), clin=True),
    'timide':     dict(sourcil=(0.02, 10, 0.4), oeil=(1.0, 1.0, 0, 0.1, 0, 'amande'), bouche=('sourire', 0.13, 0), rougeur=True),
    # v5 : le jeu passe par des états intermédiaires (espoir, surprise légère, soupir, yeux serrés, ébloui, fier, curieux)
    'espoir':     dict(sourcil=(0.05, 12, 0.6), oeil=(1.3, 1.1, 0, -0.1, 0, 'rond'), bouche=('sourire', 0.12, 0)),
    'surpris':    dict(sourcil=(0.06, 4, 0.7), oeil=(1.35, 0.8, 0, 0, 0, 'rond'), bouche=('o', 0.06, 0.5)),
    'soupir':     dict(sourcil=(0.008, 16, 0.2), oeil=(0.9, 1.0, 0, 0.22, 0.45, 'amande'), bouche=('triste', 0.11, 0)),
    'concentre':  dict(sourcil=(-0.02, -14, 0.0), oeil=(1.0, 1.0, 0, 0, 0, 'ferme'), bouche=('ligne', 0.1, 0)),
    'ebloui':     dict(sourcil=(0.05, 8, 0.7), oeil=(1.0, 1.0, 0, 0, 0, 'ferme'), bouche=('o', 0.1, 0.7)),
    'fier':       dict(sourcil=(0.02, 4, 0.6), oeil=(1.0, 1.0, 0, 0, 0, 'ferme'), bouche=('sourire', 0.24, 0)),
    'siffle':     dict(sourcil=(0.035, 4, 0.6), oeil=(1.0, 1.0, 0.13, -0.13, 0, 'amande'), bouche=('o', 0.042, 0.3)),   # l'air de rien : les yeux au plafond, la bouche en rond
    # ép. 7 : la bouche grande ouverte de Tom devant le dentiste, puis la même qui rigole
    'beant':      dict(sourcil=(0.075, 8, 0.8), oeil=(1.45, 0.62, 0, 0, 0, 'rond'), bouche=('gueule', 0.21, 1.0)),
    'beant_rire': dict(sourcil=(0.05, 6, 0.8), oeil=(1.0, 1.0, 0, 0, 0, 'arc_joie'), bouche=('gueule', 0.21, 1.0)),
    'curieux':    dict(sourcil=(0.035, 2, 0.6), oeil=(1.15, 1.0, 0, 0, 0, 'amande'), bouche=('o', 0.05, 0.4)),
}
# Regards : « expr-g », « expr-d », « expr-h », « expr-bas », « expr-hg »… = la même expression, pupilles tournées
# (g / d = vers la gauche / la droite de l'image quand le perso nous fait face). Fichiers créés à la demande par chemin().
REGARDS = {'g': (-0.2, 0.0), 'd': (0.2, 0.0), 'h': (0.0, -0.15), 'bas': (0.0, 0.17), 'hg': (-0.16, -0.12), 'hd': (0.16, -0.12), 'bg': (-0.16, 0.14), 'bd': (0.16, 0.14)}

# géométrie (fractions de la largeur du décalque)
ECART = 0.150      # demi-distance entre les centres des yeux
CY = 0.535         # hauteur des yeux (un peu bas : la frange ne les cache pas)
EW, EH = 0.215, 0.15    # largeur / hauteur d'un œil ouvert normal
BY = 0.215         # bouche : distance sous les yeux


def _lentille(cx, cy, w, h, haut=0.6, n=48):
    """Contour en amande : arc haut plus bombé que l'arc bas, coins légèrement pointus."""
    pts = []
    for i in range(n + 1):
        t = i / n; pts.append((cx - w / 2 + w * t, cy - h * haut * math.sin(math.pi * t) ** 0.78))
    for i in range(n + 1):
        t = 1 - i / n; pts.append((cx - w / 2 + w * t, cy + h * (1 - haut) * math.sin(math.pi * t) ** 0.9))
    return pts


def _trait(d, pts, w, fill=TRAIT):
    """Polyligne à bouts ronds."""
    d.line(pts, fill=fill, width=int(w), joint='curve')
    for x, y in (pts[0], pts[-1]): d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=fill)


def _arc(cx, cy, w, h, n=24, bas=True):
    """Arc (sourire si bas=True) de largeur w et flèche h."""
    return [(cx - w / 2 + w * i / n, cy + (1 if bas else -1) * h * math.sin(math.pi * i / n)) for i in range(n + 1)]


def dessiner(expr, taille=N, yeux_fermes=False, regard=(0.0, 0.0)):
    p = EXPR[expr]; W = taille * S; u = W
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ouv, pr, dx, dy, paup, forme = p['oeil']; dx += regard[0]; dy += regard[1]
    cy = CY * u; ew = EW * u; eh = EH * u * ouv
    for cote, cx in ((-1, (0.5 - ECART) * u), (1, (0.5 + ECART) * u)):
        f = forme
        if yeux_fermes and f not in ('arc_joie',): f = 'ferme'
        if p.get('clin') and cote == 1: f = 'arc_joie'
        if f == 'ferme':
            _trait(d, _arc(cx, cy + eh * 0.05, ew * 0.92, eh * 0.26, bas=True), 0.02 * u); continue
        if f == 'arc_joie':
            _trait(d, _arc(cx, cy + eh * 0.12, ew * 0.95, EH * u * 0.42, bas=False), 0.024 * u); continue
        if f == 'rond':
            w2 = ew * 0.92; poly = [(cx + math.cos(a) * w2 / 2, cy + math.sin(a) * eh / 2) for a in [2 * math.pi * k / 64 for k in range(64)]]
            ins = [(cx + (x - cx) * 0.9, cy + (y - cy) * 0.9 + eh * 0.012) for x, y in poly]
        else:
            poly = _lentille(cx, cy, ew, eh)
            ins = [(cx + (x - cx) * 0.93, cy + (y - cy) * (0.80 if y < cy else 0.9) + eh * 0.035) for x, y in poly]
        ylid = None
        if paup > 0:  # paupière haute abaissée : l'œil est coupé à plat (peau au-dessus), trait de paupière épais
            ytop = min(y for _, y in ins); ybot = max(y for _, y in ins); ylid = ytop + (ybot - ytop) * paup
            contour = Image.new('RGBA', (W, W), (0, 0, 0, 0)); dc = ImageDraw.Draw(contour); dc.polygon(poly, fill=TRAIT)
            dc.rectangle([0, 0, W, ylid], fill=(0, 0, 0, 0)); im.alpha_composite(contour); d = ImageDraw.Draw(im)
        else:
            d.polygon(poly, fill=TRAIT)
        masque = Image.new('L', (W, W), 0); dm = ImageDraw.Draw(masque); dm.polygon(ins, fill=255)
        if ylid is not None: dm.rectangle([0, 0, W, ylid], fill=0)
        oeil = Image.new('RGBA', (W, W), (0, 0, 0, 0)); do = ImageDraw.Draw(oeil)
        do.rectangle([cx - ew, cy - eh * 2, cx + ew, cy + eh * 2], fill=BLANC)
        r = EH * u * 0.37 * pr
        px, py = cx + dx * ew, cy + dy * eh - eh * 0.04 + (0 if f == 'rond' else 0)
        do.ellipse([px - r, py - r, px + r, py + r], fill=PUPILLE)
        hr = r * 0.34
        do.ellipse([px - r * 0.52 - hr / 2, py - r * 0.5 - hr / 2, px - r * 0.52 + hr * 1.2, py - r * 0.5 + hr * 1.2], fill=(255, 255, 255, 255))
        if p.get('etoiles'):
            do.ellipse([px + r * 0.25, py + r * 0.2, px + r * 0.6, py + r * 0.55], fill=(255, 255, 255, 235))
        import numpy as np
        a = np.minimum(np.array(oeil.split()[3]), np.array(masque)); oeil.putalpha(Image.fromarray(a)); im.alpha_composite(oeil); d = ImageDraw.Draw(im)
        if ylid is not None:
            xs = [x for x, y in poly if abs(y - ylid) < eh * 0.06] or [cx - ew / 2, cx + ew / 2]
            _trait(d, [(min(xs) - ew * 0.02, ylid), (max(xs) + ew * 0.02, ylid)], 0.022 * u)
        # cil : petite pointe au coin externe
        ex = cx + cote * ew * 0.5; _trait(d, [(ex - cote * ew * 0.04, cy - eh * 0.1), (ex + cote * ew * 0.07, cy - eh * 0.22)], 0.013 * u)
    # sourcils
    sh, sang, courbe = p['sourcil']
    for cote, cx in ((-1, (0.5 - ECART) * u), (1, (0.5 + ECART) * u)):
        by = cy - EH * u * (0.6 * max(ouv, 0.9)) - 0.05 * u - sh * u
        L = EW * u * 1.02; ang = math.radians(sang)
        xi, xo = cx - cote * L * 0.5, cx + cote * L * 0.5  # intérieur, extérieur
        yi, yo = by - math.sin(ang) * L * 0.5, by + math.sin(ang) * L * 0.5
        xm, ym = (xi + xo) / 2, (yi + yo) / 2 - courbe * 0.022 * u
        pts = []
        for k in range(13):
            t = k / 12; x = (1 - t) ** 2 * xi + 2 * (1 - t) * t * xm + t * t * xo; y = (1 - t) ** 2 * yi + 2 * (1 - t) * t * ym + t * t * yo; pts.append((x, y))
        # épais à l'intérieur, effilé à l'extérieur
        for k in range(12):
            w = 0.036 * u * (1.0 - 0.45 * (k / 11))
            d.line([pts[k], pts[k + 1]], fill=TRAIT, width=int(w))
            d.ellipse([pts[k][0] - w / 2, pts[k][1] - w / 2, pts[k][0] + w / 2, pts[k][1] + w / 2], fill=TRAIT)
    # bouche
    typ, bw, bo = p['bouche']; mx, my = 0.5 * u, cy + BY * u; bw *= u; lw = 0.017 * u
    if typ == 'ligne':
        _trait(d, [(mx - bw / 2, my), (mx + bw / 2, my)], lw)
    elif typ == 'ligne_cote':
        _trait(d, [(mx + 0.02 * u, my + 0.004 * u), (mx + 0.02 * u + bw, my - 0.006 * u)], lw)
    elif typ == 'sourire':
        _trait(d, _arc(mx, my - 0.012 * u, bw, bw * 0.3), lw)
        _trait(d, [(mx + bw / 2 - 0.004 * u, my - 0.022 * u), (mx + bw / 2 + 0.012 * u, my - 0.016 * u)], lw * 0.8)
    elif typ == 'sourire_coin':
        pts = [(mx - bw * 0.45, my + 0.004 * u), (mx - bw * 0.1, my + 0.012 * u), (mx + bw * 0.3, my + 0.002 * u), (mx + bw * 0.55, my - 0.028 * u)]
        _trait(d, pts, lw)
    elif typ == 'triste':
        _trait(d, _arc(mx, my + 0.014 * u, bw, bw * 0.28, bas=False), lw)
        if bo > 0.2: _trait(d, [(mx - bw * 0.2, my + 0.03 * u), (mx + bw * 0.2, my + 0.03 * u)], lw * 0.7)
    elif typ == 'ondule':
        pts = [(mx - bw / 2 + bw * k / 16, my + math.sin(k / 16 * math.pi * 2.6) * 0.008 * u * (1 + bo * 2)) for k in range(17)]
        _trait(d, pts, lw)
    elif typ == 'o':
        rw = bw / 2; rh = bw * (0.42 + bo * 0.7)
        d.ellipse([mx - rw - lw * 0.5, my - rh - lw * 0.5, mx + rw + lw * 0.5, my + rh + lw * 0.5], fill=TRAIT)
        d.ellipse([mx - rw + lw * 0.3, my - rh + lw * 0.3, mx + rw - lw * 0.3, my + rh - lw * 0.3], fill=BOUCHE)
    elif typ == 'rire':
        h = bw * (0.28 + 0.36 * bo); top = my - 0.022 * u
        forme_b = [(mx - bw / 2, top)] + [(mx - bw / 2 + bw * k / 24, top + h * math.sin(math.pi * k / 24) ** 0.75) for k in range(25)] + [(mx + bw / 2, top)]
        d.polygon(forme_b, fill=TRAIT)
        ins = [(mx + (x - mx) * 0.9, top + (y - top) * 0.88 + lw * 0.45) for x, y in forme_b]
        b = Image.new('RGBA', (W, W), (0, 0, 0, 0)); db = ImageDraw.Draw(b); mk = Image.new('L', (W, W), 0); ImageDraw.Draw(mk).polygon(ins, fill=255)
        db.rectangle([mx - bw, top - h, mx + bw, top + h * 2], fill=BOUCHE)
        db.ellipse([mx - bw * 0.32, top + h * 0.55, mx + bw * 0.32, top + h * 1.5], fill=LANGUE)
        db.rectangle([mx - bw, top - h, mx + bw, top + lw * 0.45 + h * 0.2], fill=(250, 250, 248, 255))
        import numpy as np
        b.putalpha(Image.fromarray(np.minimum(np.array(b.split()[3]), np.array(mk)))); im.alpha_composite(b); d = ImageDraw.Draw(im)
        _trait(d, [(mx - bw / 2 - lw * 0.2, top), (mx + bw / 2 + lw * 0.2, top)], lw)
    elif typ == 'gueule':    # grande bouche ouverte, comme chez le dentiste : deux rangées de dents, la langue
        rw = bw / 2; rh = bw * 0.62; my += 0.03 * u
        d.rounded_rectangle([mx - rw - lw * 0.6, my - rh - lw * 0.6, mx + rw + lw * 0.6, my + rh + lw * 0.6], radius=rw * 0.95, fill=TRAIT); d.rounded_rectangle([mx - rw, my - rh, mx + rw, my + rh], radius=rw * 0.9, fill=BOUCHE)
        d.ellipse([mx - rw * 0.62, my + rh * 0.1, mx + rw * 0.62, my + rh * 0.86], fill=LANGUE)
        for s, w_ in ((-1, 0.62), (1, 0.5)): y0 = my + s * rh * 0.86; d.rounded_rectangle([mx - rw * w_, min(y0, y0 - s * rh * 0.26), mx + rw * w_, max(y0, y0 - s * rh * 0.26)], radius=rh * 0.08, fill=(250, 250, 248, 255))
    elif typ == 'cri':
        rw = bw / 2; rh = bw * (0.3 + bo * 0.5)
        forme_b = [(mx - rw, my - rh * 0.5), (mx + rw, my - rh * 0.5), (mx + rw * 0.72, my + rh), (mx - rw * 0.72, my + rh)]
        d.polygon(forme_b, fill=TRAIT)
        d.polygon([(mx + (x - mx) * 0.86, my + (y - my) * 0.84 + lw * 0.2) for x, y in forme_b], fill=BOUCHE)
        d.rectangle([mx - rw * 0.8, my - rh * 0.5 + lw * 0.6, mx + rw * 0.8, my - rh * 0.5 + lw * 1.7], fill=(250, 250, 248, 255))
    # extras
    if p.get('larmes'):
        for cote in (-1, 1):
            lx = (0.5 + cote * ECART) * u + cote * ew * 0.12; ly = cy + eh * 0.5
            d.rounded_rectangle([lx - 0.011 * u, ly, lx + 0.011 * u, ly + 0.11 * u], radius=0.011 * u, fill=(120, 190, 245, 235))
            d.ellipse([lx - 0.017 * u, ly + 0.085 * u, lx + 0.017 * u, ly + 0.125 * u], fill=(120, 190, 245, 245))
    if p.get('goutte'):
        gx, gy = (0.5 + ECART) * u + ew * 0.95, cy - EH * u * 1.25
        d.polygon([(gx, gy - 0.03 * u), (gx + 0.016 * u, gy + 0.006 * u), (gx - 0.016 * u, gy + 0.006 * u)], fill=(120, 190, 245, 240))
        d.ellipse([gx - 0.017 * u, gy - 0.006 * u, gx + 0.017 * u, gy + 0.026 * u], fill=(120, 190, 245, 240))
    if p.get('rougeur'):
        for cote in (-1, 1):
            bx = (0.5 + cote * (ECART + 0.045)) * u; byy = cy + EH * u * 0.95
            blush = Image.new('RGBA', (W, W), (0, 0, 0, 0)); db = ImageDraw.Draw(blush)
            db.ellipse([bx - 0.06 * u, byy, bx + 0.06 * u, byy + 0.05 * u], fill=(240, 105, 115, 150))
            im.alpha_composite(blush.filter(ImageFilter.GaussianBlur(0.012 * u))); d = ImageDraw.Draw(im)
    return im.resize((taille, taille), Image.LANCZOS)


def chemin(nom, dossier=OUT):
    """Fichier du visage « nom » ; un regard tourné (« sourire-g ») est dessiné la première fois qu'on le demande."""
    f = os.path.join(dossier, nom + '.png')
    if not os.path.exists(f) and '-' in nom:
        base, r = nom.split('-', 1); dessiner(base, regard=REGARDS[r]).save(f)
    elif not os.path.exists(f) and nom in EXPR:
        dessiner(nom).save(f); dessiner(nom, yeux_fermes=True).save(os.path.join(dossier, nom + '_b.png'))
    return f


def generer(dossier=OUT, exprs=None):
    os.makedirs(dossier, exist_ok=True)
    for e in exprs or EXPR:
        dessiner(e).save(os.path.join(dossier, e + '.png'))
        dessiner(e, yeux_fermes=True).save(os.path.join(dossier, e + '_b.png'))
    return dossier


if __name__ == '__main__':
    generer()
    noms = list(EXPR); cols = 6; rows = (len(noms) + cols - 1) // cols
    pl = Image.new('RGB', (cols * 300, rows * 300), (232, 190, 150)); dd = ImageDraw.Draw(pl)
    for i, e in enumerate(noms):
        im = Image.open(os.path.join(OUT, e + '.png')).resize((300, 300), Image.LANCZOS)
        pl.paste(im, ((i % cols) * 300, (i // cols) * 300), im); dd.text(((i % cols) * 300 + 8, (i // cols) * 300 + 6), e, fill=(60, 30, 20))
    pl.save(os.path.join(OUT, '_planche.jpg'), quality=90)
