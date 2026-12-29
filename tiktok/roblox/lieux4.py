# Lieux et accessoires de l'épisode 8 « En vu » : la chambre de Zoé (mur du fond à y = +9, on filme vers +Y ou au ras du sol), le salon de mamie,
# la maison de Zoé dont la porte laisse un jour en bas ; téléphone posé ou tenu, écran dessiné, touches en relief ; gomme, petit pois, bille, main au pouce levé.
# Unités : studs. Les personnages minuscules sont de vrais avatars à petite échelle dans ces décors à taille normale.
import bpy, math, random
from paris import mat, hexc, boite, cylindre, M
import paris as P, jouet as J, accessoires as A, lieux2 as X2
from accessoires import _vide, _sphere, _mat_im, _police, _maillage


def _uv4(o):
    uv = o.data.uv_layers.new()
    for li, c in zip(o.data.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = c


# ------------------------------------------------------------------ téléphone
LT, HT, EP = 0.94, 1.86, 0.075            # largeur, hauteur, épaisseur
LE, HE = 0.86, 1.72                       # écran
RANGS = ('azertyuiop', 'qsdfghjklm', 'wxcvbn')
CLAVIER_H = 0.62                          # hauteur du clavier en bas de l'écran
def touche(c):
    """Centre (x, y) d'une touche dans le repère du téléphone (y vers le haut de l'écran) et sa taille."""
    pas = LE / 10; ph = CLAVIER_H / 4.35
    if c == ' ': return (0.0, -HE / 2 + ph * 0.55, pas * 4.6, ph * 0.86)
    for r, l in enumerate(RANGS):
        if c in l: return ((l.index(c) - (len(l) - 1) / 2) * pas, -HE / 2 + ph * (3.55 - r), pas * 0.86, ph * 0.86)
    raise SystemExit('touche inconnue ' + c)


def _bulle(d, x0, y, x1, texte, px, fond, coul, droite):
    """Bulle de message ; renvoie le bas."""
    f = _police(px); lignes, l = [], ''; larg = (x1 - x0) * 0.80
    for mot in texte.split(' '):
        if l and d.textlength(l + ' ' + mot, font=f) > larg - 60: lignes.append(l); l = mot
        else: l = (l + ' ' + mot).strip()
    lignes.append(l); w = max(d.textlength(t, font=f) for t in lignes) + 60; h = len(lignes) * (px + 14) + 42
    x = x1 - w if droite else x0; d.rounded_rectangle((x, y, x + w, y + h), 40, fill=fond)
    for k, t in enumerate(lignes): d.text((x + 30, y + 18 + k * (px + 14)), t, font=f, fill=coul)
    return y + h, x, x + w


COUL = {'Zoé': '#2f8f8a', 'Lou': '#b3271f', 'Tom': '#2f8f6b', 'Léa': '#a77fd0', 'Ben': '#3f8fc4', 'Dex': '#d8453a', 'Malo': '#2f5391', 'Rémy': '#57a773', 'Nora': '#e0a52e', 'Théo': '#d9703a'}
def _rond(d, cx, cy, r, nom):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=COUL.get(nom, '#7a5ab0')); d.text((cx, cy), nom[0], font=_police(int(r * 1.15)), fill='#ffffff', anchor='mm')


def image_ecran(v):
    """v : {"titre", "sous", "messages": [[qui, texte], ...] (qui = "moi" ou un prénom), "vu": texte sous le dernier message, "saisie": texte du champ,
    "liste": [prénoms] (qui a vu), "entoure": prénom, "ecrit": n (Tom est en train d'écrire, n points allumés), "clavier": bool, "px": taille}."""
    from PIL import Image, ImageDraw
    W, H = 1032, 2064; im = Image.new('RGB', (W, H), '#101a33'); d = ImageDraw.Draw(im); px = v.get('px', 70)
    d.rectangle((0, 0, W, 210), fill='#1c2a4d'); d.line((0, 210, W, 210), fill='#34487a', width=5)
    _rond(d, 110, 112, 70, v.get('titre', 'Zoé')); d.text((215, 62 if v.get('sous') else 80), v.get('titre', 'Zoé'), font=_police(66), fill='#ffffff')
    if v.get('sous'): d.text((217, 140), v['sous'], font=_police(40), fill='#9fb3dc')
    bas = H - (int(CLAVIER_H / HE * H) + 150 if v.get('clavier') else 40); y = 262
    if v.get('liste'):
        d.text((50, y), v.get('vu', 'Vu par 26'), font=_police(92), fill='#ff6a5e'); y += 140
        for k, n in enumerate(v['liste']):
            cx = 60 + (k % 2) * 480; yy = y + (k // 2) * 142
            if yy > H - 150: break
            if n == v.get('entoure'): d.rounded_rectangle((cx - 26, yy - 12, cx + 440, yy + 122), 40, fill='#5a1f2c', outline='#ff4a3d', width=12)
            _rond(d, cx + 55, yy + 55, 48, n); d.text((cx + 125, yy + 22), n, font=_police(64), fill='#ffffff')
        return im
    if v.get('heure'): d.text((W / 2, y + 18), v['heure'], font=_police(44), fill='#8fa3cf', anchor='mm'); y += 66
    for qui, texte in v.get('messages', ()):
        moi = qui == 'moi'
        if not moi and v.get('groupe'): _rond(d, 80, y + 62, 46, qui); d.text((152, y - 4), qui, font=_police(42), fill='#7fe0d6'); y += 52
        b, xa, xb = _bulle(d, 150 if (v.get('groupe') and not moi) else 40, y, W - 40, texte, px, '#1f86ff' if moi else '#2e4274', '#ffffff', moi); y = b + 34
    if v.get('vu'):
        f = _police(v.get('px_vu', 74)); w = d.textlength(v['vu'], font=f); d.text((W - 50 - w, y - 8), v['vu'], font=f, fill=v.get('coul_vu', '#ff5a4a')); y += 110
    if 'ecrit' in v:
        yb = bas - (150 if v.get('clavier') else 190); d.rounded_rectangle((30, yb, 250, yb + 118), 56, fill='#2e4274')
        for k in range(3): r = 21 if k == v['ecrit'] else 14; d.ellipse((85 + k * 55 - r, yb + 59 - r, 85 + k * 55 + r, yb + 59 + r), fill='#ffffff' if k == v['ecrit'] else '#8fa3cf')
        d.text((275, yb - 4), 'Tom est en train', font=_police(76), fill='#ffd23c'); d.text((275, yb + 82), "d'écrire…", font=_police(76), fill='#ffd23c')
    if v.get('clavier'):
        d.rectangle((0, bas, W, H), fill='#1a2747'); d.rectangle((0, bas, W, bas + 150), fill='#1c2a4d'); d.rounded_rectangle((30, bas + 18, W - 170, bas + 132), 56, outline='#5b78b8', width=6, fill='#101a33')
        s = v.get('saisie', ''); f = _police(80); d.text((70, bas + 26), s, font=f, fill='#ffffff'); x = 78 + d.textlength(s, font=f); d.rectangle((x, bas + 34, x + 8, bas + 118), fill='#1f7fe8')
        d.ellipse((W - 142, bas + 20, W - 30, bas + 132), fill='#1f7fe8'); d.polygon([(W - 112, bas + 50), (W - 52, bas + 76), (W - 112, bas + 102)], fill='#ffffff')
    return im


def smartphone(nom, pos, cap=0, t=1.0, vues=((0, {}),), couleur='#8e63c7', debout=0.0, touches=None):
    """Téléphone posé à plat, haut de l'écran vers +Y local ; « debout » = angle en degrés (90 : écran vertical, face à -Y). Renvoie (racine, écrans, touches).
    vues = [[frac, vue], ...] : écrans successifs. touches=True : clavier en relief, sinon le clavier est dessiné à plat."""
    R0 = _vide(nom, pos, cap); R = _vide(nom + '_i', parent=R0); R.rotation_euler = (math.radians(debout), 0, 0); R.scale = (t, t, t)
    boite(nom + '_coque', (LT + 0.05, HT + 0.05, EP), (0, 0, EP / 2 - 0.004), mat('tel_coque_' + couleur, hexc(couleur), 0.4, spec=0.6), parent=R, biseau=0.035)
    boite(nom + '_verre', (LT - 0.02, HT - 0.02, 0.012), (0, 0, EP), mat('tel_verre', hexc('#121319'), 0.12, spec=0.9), parent=R, biseau=0.004); z = EP + 0.0075; ecrans = []
    for k, (f, v) in enumerate(vues):
        o = _maillage(f'{nom}_ecran{k}', [(-LE / 2, -HE / 2, z), (LE / 2, -HE / 2, z), (LE / 2, HE / 2, z), (-LE / 2, HE / 2, z)], [(0, 1, 2, 3)], _mat_im(f'{nom}_im{k}', image_ecran(v), 0.55, 0.5), R); _uv4(o); o.visible_shadow = False; ecrans.append((o, f))
    T = {}
    if any(v.get('clavier') for _, v in vues):
        from PIL import Image, ImageDraw
        for l in RANGS:
            for c in l:
                x, y, w, h = touche(c); V = _vide(f'{nom}_t_{c}', (x, y, z), parent=R); T[c] = V
                boite(f'{nom}_tb_{c}', (w, h, 0.02), (0, 0, 0.008), mat('touche', hexc('#3d568f'), 0.35, emission=(hexc('#3d568f'), 0.25)), parent=V, biseau=0.006)
                im = Image.new('RGB', (160, 256), '#3d568f'); ImageDraw.Draw(im).text((80, 120), c.upper(), font=_police(124), fill='#ffffff', anchor='mm')
                q = _maillage(f'{nom}_tl_{c}', [(-w * .42, -h * .42, 0.0186), (w * .42, -h * .42, 0.0186), (w * .42, h * .42, 0.0186), (-w * .42, h * .42, 0.0186)], [(0, 1, 2, 3)], _mat_im('touche_' + c, im, 0.3, 0.4), V); _uv4(q); q.visible_shadow = False
        x, y, w, h = touche(' '); boite(nom + '_esp', (w, h, 0.02), (x, y, z + 0.008), mat('touche', hexc('#3d568f'), 0.35, emission=(hexc('#3d568f'), 0.25)), parent=R, biseau=0.006)
    return R0, ecrans, T


def allume(nom, tel, c, coul='#ffd23c'):
    """Touche éclairée (posée par-dessus la vraie) : jaune quand on saute dessus, rouge quand elle manque."""
    x, y, w, h = touche(c); from PIL import Image, ImageDraw
    im = Image.new('RGB', (160, 256), coul); ImageDraw.Draw(im).text((80, 120), c.upper(), font=_police(130), fill='#ffffff' if coul != '#ffd23c' else '#1c1d24', anchor='mm'); V = tel[2][c]
    o = boite(nom + '_f', (w * 1.1, h * 1.08, 0.021), (0, 0, 0.0082), mat('touche_a_' + coul, hexc(coul), 0.4, emission=(hexc(coul), 0.7)), parent=V, biseau=0.006)
    q = _maillage(nom, [(-w * .46, -h * .46, 0.0194), (w * .46, -h * .46, 0.0194), (w * .46, h * .46, 0.0194), (-w * .46, h * .46, 0.0194)], [(0, 1, 2, 3)], _mat_im(nom + '_i', im, 0.5, 0.4), V); _uv4(q); return [o, q]


# ------------------------------------------------------------------ petits objets
def gomme(nom, pos, cap=0, t=1.0):
    R = _vide(nom, pos, cap); R.scale = (t, t, t); boite(nom + '_b', (0.95, 0.46, 0.24), (0.0, 0, 0.12), mat('gomme_blanche', hexc('#fbf6ea'), 0.8), parent=R, biseau=0.05)
    boite(nom + '_e', (0.62, 0.48, 0.255), (-0.18, 0, 0.12), mat('gomme_bleue', hexc('#2f6fd0'), 0.45), parent=R, biseau=0.02); boite(nom + '_r', (0.1, 0.484, 0.257), (0.02, 0, 0.12), mat('gomme_rouge', hexc('#e0322b'), 0.45), parent=R, biseau=0.01); return R


def pois(nom, pos, t=1.0):
    R = _vide(nom, pos); R.scale = (t, t, t); _sphere(nom + '_p', 1.0, (0, 0, 1.0), mat('pois_vert', hexc('#5fb83a'), 0.35, spec=0.6, grain=0.05, noise_scale=1.5), parent=R, seg=32); cylindre(nom + '_q', 0.12, 0.35, (0, 0, 2.05), mat('pois_queue', hexc('#3f8a2a'), 0.6), 12, parent=R, rot=(0.3, 0.2, 0)); return R


def bille(nom, pos, t=1.0):
    R = _vide(nom, pos); R.scale = (t, t, t); _sphere(nom + '_v', 1.0, (0, 0, 0), mat('bille_v', hexc('#2f9fe0'), 0.05, spec=1.0, emission=(hexc('#2f9fe0'), 0.15)), parent=R, seg=32)
    for k, c in enumerate(('#ffffff', '#f2c230', '#e0322b')):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.985, minor_radius=0.07, major_segments=40, minor_segments=8, location=(0, 0, 0), rotation=(math.radians(62 + 14 * k), math.radians(20 * k), 0)); o = bpy.context.object; o.name = f'{nom}_t{k}'; o.data.materials.append(mat('bille_' + c, hexc(c), 0.1, spec=1.0)); o.parent = R
    return R


def main_pouce(nom, pos, cap=0, t=1.0, peau='#f0c39a', manche='#b3271f', paume=False):
    """Main fermée au pouce levé vue de près (le dessus du pouce est à z = 1,55 x t) ; paume=True : main ouverte à plat, dessus à z = 0."""
    R = _vide(nom, pos, cap); R.scale = (t, t, t); p = mat('main_' + peau, hexc(peau), 0.55); s = mat('manche_' + manche, hexc(manche), 0.85, grain=0.06, noise_scale=6)
    from importer import _rond as rd
    if paume:
        rd(boite(nom + '_p', (1.5, 1.7, 0.42), (0, 0, -0.21), p, parent=R, biseau=0.16), 3)
        for k in range(4): rd(boite(f'{nom}_d{k}', (0.33, 1.25, 0.32), (-0.57 + k * 0.38, 1.3 + (0.12 if k in (1, 2) else 0), -0.2), p, parent=R, biseau=0.14), 3)
        rd(boite(nom + '_po', (1.0, 0.4, 0.36), (1.05, 0.0, -0.16), p, rot=(0, 0, math.radians(35)), parent=R, biseau=0.16), 3); rd(boite(nom + '_m', (1.75, 1.6, 0.8), (0, -1.55, -0.3), s, parent=R, biseau=0.2), 3); return R
    rd(boite(nom + '_p', (1.15, 1.35, 1.0), (0, 0, 0), p, parent=R, biseau=0.28), 4)
    for k in range(4): rd(boite(f'{nom}_d{k}', (0.62, 0.36, 0.3), (-0.36, -0.52 + 0 * k, 0.36 - k * 0.25), p, parent=R, biseau=0.13), 3)
    rd(boite(nom + '_po', (0.46, 0.5, 1.25), (0.12, 0.05, 0.92), p, parent=R, biseau=0.2), 4); rd(boite(nom + '_ong', (0.28, 0.06, 0.34), (0.12, -0.2, 1.28), mat('ongle', hexc('#fbe2cf'), 0.3), parent=R, biseau=0.05), 2)
    rd(boite(nom + '_m', (1.6, 1.4, 1.35), (1.25, 0.1, -0.1), s, parent=R, biseau=0.25), 3); return R


def boite_ouverte(nom, pos, cap=180, t=1.0):
    """Grosse boîte aux lettres jaune à fente large : un facteur minuscule en dépasse. Face vers +Y local ; la fente va de z = 0,18 à 0,72, x de -0,8 à 0,8."""
    R = _vide(nom, pos, cap); R.scale = (t, t, t); j = mat('bal_jaune', hexc('#f2b90f'), 0.35, spec=0.5); b = mat('bal_bleu', hexc('#24457a'), 0.4); n = mat('bal_noir', hexc('#1a1a1e'), 0.5)
    boite(nom + '_dos', (2.2, 0.2, 2.6), (0, -0.7, 0), j, parent=R, biseau=0.05); boite(nom + '_bas', (2.2, 1.0, 1.48), (0, -0.2, -0.56), j, parent=R, biseau=0.06); boite(nom + '_haut', (2.2, 1.0, 0.58), (0, -0.2, 1.01), j, parent=R, biseau=0.06)
    for s in (-1, 1): boite(f'{nom}_c{s}', (0.3, 1.0, 0.7), (s * 0.95, -0.2, 0.45), j, parent=R)
    boite(nom + '_fond', (1.7, 0.05, 0.6), (0, -0.58, 0.45), n, parent=R); boite(nom + '_toit', (2.45, 1.25, 0.26), (0, -0.15, 1.4), b, parent=R, biseau=0.08); boite(nom + '_levre', (1.75, 0.1, 0.08), (0, 0.33, 0.15), b, parent=R, biseau=0.02)
    im, _ = A._im_texte([('LETTRES', 120, '#24457a')], (600, 200), '#f2b90f'); q = _maillage(nom + '_txt', [(0.75, 0.31, -0.85), (-0.75, 0.31, -0.85), (-0.75, 0.31, -0.35), (0.75, 0.31, -0.35)], [(0, 1, 2, 3)], _mat_im(nom + '_img', im), R); _uv4(q); return R


def regle(nom, pos, haut=0.6):
    """Règle d'écolier debout, un trait par centimètre : la taille de Lou se lit d'un coup d'œil."""
    R = _vide(nom, pos); k = haut / 13.0; j = mat('regle_jaune', hexc('#f2c230'), 0.4, spec=0.6); n = mat('regle_trait', hexc('#2a2a33'), 0.5); boite(nom + '_b', (k * 2.4, k * 0.3, haut * 1.08), (0, 0, haut * 0.54), j, parent=R, biseau=k * 0.1)
    for q in range(1, 14): boite(f'{nom}_t{q}', (k * (1.2 if q % 5 else 1.9), k * 0.06, k * 0.13), (-k * (0.55 if q % 5 else 0.2), -k * 0.17, q * k), n, parent=R)
    return R


def ombre(nom, pos, r=1.3):
    """Grand disque invisible à l'image qui projette son ombre : quelque chose d'énorme passe au-dessus."""
    R = _vide(nom, pos); boite(nom + '_o', (r * 1.5, r * 2.6, 0.1), (0, 0, 0), mat('ombre_n', hexc('#222222'), 0.9), parent=R, biseau=0.04); return R


def poteau_boite(nom, pos, haut=3.4):
    R = _vide(nom, pos); v = mat('reverbere_#1f4f47', hexc('#1f4f47'), 0.35, 0.3, spec=0.6); cylindre(nom + '_f', 0.2, haut, (0, 0, haut / 2), v, 14, parent=R); cylindre(nom + '_p', 0.6, 0.4, (0, 0, 0.3), v, 16, r2=0.3, parent=R); return R


# ------------------------------------------------------------------ la chambre de Zoé
TEL = (0.6, -1.6, 0.17)      # téléphone de Zoé, posé sur le parquet (centre)
def chambre_zoe():
    """Chambre vue de la porte : fond à y = 9, x de -10 à 10, plafond à 11. Lit à gauche, bureau à droite, grande fenêtre au fond, tapis rond ; le parquet reste libre au milieu."""
    import lieux as X
    from importer import mat_tissu, _rond as rd
    rnd = random.Random(12); LX, Y0, Y1, H = 10.0, -14.0, 9.0, 11.0; creme = mat('cl_creme', hexc('#fbf4e2'), 0.55); bois = mat('cz_bois', hexc('#d9b27a'), 0.42, grain=0.05, noise_scale=1.5); bl = mat('cz_blanc', hexc('#fbf8f2'), 0.45)
    X.plancher('cz_sol', -LX, Y0, LX, Y1, rnd, palette=('#c99a66', '#bd8d5a', '#d2a572', '#c4945f', '#b98856', '#d6ab7a'))
    papier = mat('cz_papier', hexc('#7fb2e0'), 0.85); bande = mat('cz_bande', hexc('#b9d7f0'), 0.85); soub = mat('cz_soub', hexc('#4fa3a0'), 0.6)
    for nm, lg, pos, cap in (('cz_mf', 2 * LX, (0, Y1, 0), 0), ('cz_mg', Y1 - Y0, (-LX, (Y0 + Y1) / 2, 0), 90), ('cz_md', Y1 - Y0, (LX, (Y0 + Y1) / 2, 0), -90), ('cz_mp', 2 * LX, (0, Y0, 0), 180)):
        R = _vide(nm, pos, cap); boite(nm + 'm', (lg, 0.2, H), (0, 0.1, H / 2), papier, parent=R); boite(nm + 's', (lg, 0.14, 3.0), (0, -0.05, 1.5), soub, parent=R); boite(nm + 'c', (lg, 0.24, 0.22), (0, -0.1, 3.05), creme, parent=R, biseau=0.05); boite(nm + 'p', (lg, 0.2, 0.5), (0, -0.1, 0.35), creme, parent=R, biseau=0.05)
        for k in range(int(lg / 1.6)): boite(f'{nm}b{k}', (0.5, 0.02, H - 3.1), (-lg / 2 + 0.8 + k * 1.6, -0.005, 3.1 + (H - 3.1) / 2), bande, parent=R)
    boite('cz_plaf', (2 * LX, Y1 - Y0, 0.3), (0, (Y0 + Y1) / 2, H + 0.15), mat('cl_plafond', hexc('#f7f2e6'), 0.9))
    for s in (-1, 1): boite(f'cz_corn{s}', (0.4, Y1 - Y0, 0.4), (s * (LX - 0.2), (Y0 + Y1) / 2, H - 0.2), creme, biseau=0.08)
    boite('cz_cornf', (2 * LX, 0.4, 0.4), (0, Y1 - 0.2, H - 0.2), creme, biseau=0.08)
    for o in bpy.context.scene.collection.objects:
        if o.name.startswith(('cz_m', 'cz_plaf', 'cz_corn')): o.visible_shadow = False
    # fenêtre du fond, rideaux
    V = _vide('cz_fenR', (0, Y1 - 0.12, 0)); J.fenetre_arche('cz_fen', V, -0.6, 3.9, 4.6, 9.6, y=0.0, lum=2.4)
    for s in (-1, 1): rd(boite(f'cz_rid{s}', (1.3, 0.5, 7.4), (2.0 + s * 3.3, Y1 - 0.6, 6.2), mat_tissu('cz_rideau', hexc('#f2c14e'), grain=0.06), biseau=0.2), 2)
    boite('cz_tr', (8.6, 0.16, 0.16), (2.0, Y1 - 0.6, 10.0), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0))
    # lit
    bx, by = -6.7, 3.6; rd(boite('cz_lit', (5.0, 9.2, 1.0), (bx, by, 1.3), bl, biseau=0.12), 2); rd(boite('cz_mat', (4.7, 8.8, 0.8), (bx, by, 2.0), mat_tissu('cz_drap', hexc('#fbf6ea'), grain=0.03), biseau=0.3), 3)
    rd(boite('cz_couette', (5.1, 6.2, 0.95), (bx, by - 1.35, 2.25), mat_tissu('cz_couette', hexc('#8e7ac8'), grain=0.07), biseau=0.4), 4); rd(boite('cz_oreil', (3.6, 1.8, 0.8), (bx, by + 3.2, 2.75), mat_tissu('cz_oreiller', hexc('#ffffff'), grain=0.03), biseau=0.35), 4)
    boite('cz_tete', (5.2, 0.3, 4.6), (bx, by + 4.65, 2.5), bl, biseau=0.12)
    for sx in (-1, 1):
        for yy in (-4.3, 4.3): cylindre(f'cz_pied{sx}{yy}', 0.2, 0.85, (bx + sx * 2.2, by + yy, 0.45), bois, 14)
    A.peluche('cz_nounours', (bx + 0.9, by + 2.2, 2.75), 200, 0.8)
    # bureau, chaise, étagère, affiche
    boite('cz_bur', (2.8, 6.0, 0.25), (8.4, 3.6, 3.6), bois, biseau=0.06)
    for dy in (-2.8, 2.8): boite(f'cz_burp{dy}', (2.5, 0.22, 3.5), (8.4, 3.6 + dy, 1.75), bl, biseau=0.04)
    for k, c in enumerate(('#e76f51', '#2a9d8f', '#e9c46a', '#5b7fbd', '#b56576')): boite(f'cz_liv{k}', (1.1, 0.32, 1.5 + 0.1 * (k % 3)), (8.9, 5.4 - k * 0.36, 4.5), mat('cl_cahier_' + c, hexc(c), 0.6), biseau=0.03)
    cylindre('cz_lampe', 0.45, 0.12, (8.7, 1.6, 3.8), mat('cz_l', hexc('#e0322b'), 0.35), 20); cylindre('cz_lampe2', 0.06, 1.6, (8.7, 1.6, 4.6), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), 8); cylindre('cz_lampe3', 0.65, 0.75, (8.7, 1.6, 5.5), mat('cz_l', hexc('#e0322b'), 0.35), 24, r2=0.3)
    A.affiche('cz_aff', A._im_dessin(), (-4.4, Y1 - 0.3, 6.6), cap=180, larg=2.0, cadre='#8a5a34')
    # tapis à franges, jouets par terre : repères de taille pour les minuscules
    for k, (rr, c) in enumerate(((4.0, '#e9698a'), (3.2, '#fbf4e2'), (2.4, '#f2c230'))): cylindre(f'cz_tap{k}', rr, 0.07, (2.6, 4.2, 0.17 + k * 0.015), mat_tissu('cz_tap_' + c, hexc(c), grain=0.12), 48)
    for k, (x, y, c, a) in enumerate(((-1.9, -0.6, '#e0322b', 20), (-2.35, 0.5, '#2f6fd0', -35), (2.9, -0.9, '#f2c230', 55))):   # briques de jeu
        V = _vide(f'cz_bq{k}', (x, y, 0.13), a); m = mat('brique_' + c, hexc(c), 0.25, spec=0.7); boite(f'cz_bq{k}b', (0.62, 0.32, 0.26), (0, 0, 0.13), m, parent=V, biseau=0.012)
        for q in range(8): cylindre(f'cz_bq{k}t{q}', 0.052, 0.05, (-0.225 + (q % 4) * 0.15, -0.075 + (q // 4) * 0.15, 0.28), m, 14, parent=V)
    V = _vide('cz_cray', (-0.75, -2.7, 0.21), 68); cylindre('cz_cr1', 0.075, 1.9, (0, 0, 0), mat('cl_crayon', hexc('#f2c230'), 0.4), 6, rot=(0, math.radians(90), 0), parent=V); cylindre('cz_cr2', 0.075, 0.26, (1.08, 0, 0), mat('cz_cb', hexc('#f0d3a4'), 0.7), 6, r2=0.02, rot=(0, math.radians(90), 0), parent=V); cylindre('cz_cr3', 0.078, 0.2, (-1.03, 0, 0), mat('via_rose', hexc('#e2808a'), 0.4), 12, rot=(0, math.radians(90), 0), parent=V)
    b = A.ballon_jeu('cz_ballon', (4.9, -0.2, 0.95), 0.8); S = __import__('souliers'); S.chaussure('cz_ch', (-3.6, -2.2, 0.14), 35, 0.8, '#2f8f8a')
    # porte d'entrée de la chambre, côté caméra (vue quand on regarde vers -Y)
    boite('cz_porte', (4.6, 0.25, 8.6), (0, Y0 + 0.35, 4.75), mat('cz_porte', hexc('#fbf8f2'), 0.4), biseau=0.06); _sphere('cz_poi', 0.22, (1.8, Y0 + 0.7, 4.2), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), seg=14)
    boite('cz_jour', (4.5, 0.1, 0.4), (0, Y0 + 0.24, 0.3), mat('cz_jour', hexc('#fff0c8'), 0.6, emission=(hexc('#fff0c8'), 4.0)))
    X2._aire('cz_n1', (0, -2, 10.4), 900, 9.0, couleur='#fff4e4'); X2._aire('cz_n2', (2.0, Y1 - 1.4, 7.0), 2900, 4.0, rot=(-62, 0, 0), couleur='#fff2dc', ombre=True); X2._aire('cz_n3', (-5, -9, 8), 750, 5.0, rot=(48, 0, -25), couleur='#dbe8ff')


# ------------------------------------------------------------------ le salon de mamie
def salon():
    import lieux as X
    from importer import mat_tissu, _rond as rd
    rnd = random.Random(9); LX, Y0, Y1, H = 12.0, -14.0, 6.0, 12.0; creme = mat('cl_creme', hexc('#fbf4e2'), 0.55)
    X.plancher('sa_sol', -LX, Y0, LX, Y1, rnd); mur = mat('sa_mur', hexc('#8fc4b4'), 0.85); mot = mat('sa_motif', hexc('#a9d6c8'), 0.85)
    for nm, lg, pos, cap in (('sa_mf', 2 * LX, (0, Y1, 0), 0), ('sa_mg', Y1 - Y0, (-LX, (Y0 + Y1) / 2, 0), 90), ('sa_md', Y1 - Y0, (LX, (Y0 + Y1) / 2, 0), -90)):
        R = _vide(nm, pos, cap); boite(nm + 'm', (lg, 0.2, H), (0, 0.1, H / 2), mur, parent=R); boite(nm + 'c', (lg, 0.24, 0.22), (0, -0.1, 3.2), creme, parent=R, biseau=0.05); boite(nm + 's', (lg, 0.12, 3.1), (0, -0.04, 1.6), creme, parent=R)
        for k in range(int(lg / 2)): boite(f'{nm}b{k}', (0.8, 0.02, H - 3.3), (-lg / 2 + 1 + k * 2, -0.005, 3.3 + (H - 3.3) / 2), mot, parent=R)
    boite('sa_plaf', (2 * LX, Y1 - Y0, 0.3), (0, (Y0 + Y1) / 2, H + 0.15), mat('cl_plafond', hexc('#f7f2e6'), 0.9))
    for o in bpy.context.scene.collection.objects:
        if o.name.startswith(('sa_m', 'sa_plaf')): o.visible_shadow = False
    v = mat_tissu('sa_velours', hexc('#c8553d'), grain=0.05); w = mat_tissu('sa_velours2', hexc('#d8694e'), grain=0.05); bois = mat('cl_bois', hexc('#8a5a34'), 0.5, grain=0.08, noise_scale=1.5)
    # canapé : trois places, dossier contre le mur ; assise à z = 2,1, coussins séparés par des creux où l'on se perd
    rd(boite('sa_base', (12.4, 4.4, 1.3), (0, 2.6, 1.05), v, biseau=0.25), 3); rd(boite('sa_dos', (12.4, 1.3, 5.0), (0, 4.6, 3.0), v, biseau=0.45), 4)
    for s in (-1, 1): rd(boite(f'sa_bras{s}', (1.3, 4.8, 3.5), (s * 6.2, 2.5, 1.95), v, biseau=0.5), 4)
    for k in range(3): rd(boite(f'sa_as{k}', (3.55, 3.7, 0.85), (-3.7 + k * 3.7, 2.0, 1.95), w, biseau=0.32), 4); rd(boite(f'sa_dc{k}', (3.5, 1.0, 3.0), (-3.7 + k * 3.7, 3.65, 3.8), w, biseau=0.42), 4)
    for sx in (-1, 1):
        for y in (0.8, 4.4): cylindre(f'sa_p{sx}{y}', 0.22, 0.6, (sx * 5.6, y, 0.3), bois, 12)
    rd(boite('sa_c1', (2.2, 0.8, 2.2), (4.6, 2.7, 3.3), mat_tissu('sa_cj', hexc('#f2c230'), grain=0.07), rot=(0.25, 0.1, -0.2), biseau=0.35), 4)
    cylindre('sa_tapis', 6.0, 0.06, (0, -2.6, 0.15), mat_tissu('sa_tap', hexc('#34507f'), grain=0.1), 48); cylindre('sa_tapis2', 5.0, 0.06, (0, -2.6, 0.17), mat_tissu('sa_tap2', hexc('#f0d9a4'), grain=0.1), 48)
    A.affiche('sa_cad1', A._im_dessin(), (-3.4, Y1 - 0.3, 8.4), cap=180, larg=2.4, cadre='#8a5a34'); X.horloge('sa_horl', _vide('sa_hR'), 3.2, Y1 - 0.5, 8.8, r=1.2)
    boite('sa_gue', (2.4, 2.4, 0.2), (9.2, 3.8, 3.4), bois, biseau=0.06); cylindre('sa_gu2', 0.3, 3.3, (9.2, 3.8, 1.7), bois, 14); cylindre('sa_la', 0.16, 1.5, (9.2, 3.8, 4.2), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), 12); cylindre('sa_ab', 1.1, 1.4, (9.2, 3.8, 5.5), mat('sa_abj', hexc('#ffe2a4'), 0.8, emission=(hexc('#ffd48a'), 1.8)), 24, r2=0.7)
    A.pot_buis('sa_pl', (-9.6, 4.0, 0.1), 1.3); X2._aire('sa_n1', (0, -4, 11), 2100, 9.0, couleur='#fff0d8'); X2._aire('sa_n2', (-8, -9, 9), 1300, 5.0, rot=(48, 0, -35), couleur='#fff6ea', ombre=True)


def maison_zoe():
    """La maison de Zoé : même gabarit que les autres, porte lilas ; un jour de lumière passe sous le battant (0,2 stud), assez pour un Lou de 3 cm."""
    X2.devanture('maison_zoe', mur='#f2e3ea', etage='#b9a2dc', porte='#6f54b0', plaque='ZOÉ', graine=61); V = X2.PORTES['maison_zoe']; V.location.z += 0.36; V.scale.z = 0.955
    boite('mz_paillasson', (3.6, 1.7, 0.12), (0, -2.9, 0.28), mat('paillasson', hexc('#8a6a48'), 0.98, grain=0.12, noise_scale=9), biseau=0.03)
    boite('mz_lueur', (5.0, 0.05, 0.5), (0, 1.6, 0.72), mat('mz_lueur', hexc('#ffe2a0'), 0.6, emission=(hexc('#ffd98a'), 3.0)))


CONSTRUIRE = {'chambre_zoe': chambre_zoe, 'salon': salon, 'maison_zoe': maison_zoe}
