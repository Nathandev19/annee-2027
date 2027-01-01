# Lieux et accessoires de l'épisode 9 « Sur ton front » : le papier collé sur le front (texte, vierge, qui arrive en volant, qui tombe), le bonnet,
# les chapeaux des papis, croissant, bol, perceuse, fourchette, sac de billes ; la boulangerie ; nuée de papiers, neige, grand miroir, assiette d'épinards.
# Repère de la tête : centre du crâne, sommet vers z = 0,6, rayon 0,62, le visage regarde +Y (comme accessoires.coiffe). Unités : studs.
import bpy, math, random, hashlib
from paris import mat, hexc, boite, cylindre, M
import paris as P, jouet as J, accessoires as A, lieux2 as X2
from accessoires import _vide, _sphere, _mat_im, _police, _maillage

PAPIER = (1.20, 0.80)   # largeur, hauteur


def image_papier(texte, W=940, H=621):
    """Feuille blanche, bande adhésive rouge en haut, texte au feutre (lignes séparées par « | », police la plus grosse qui tient)."""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (W, H), '#fffdf6'); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 74), fill='#e0322b'); L = [l for l in texte.split('|') if l]
    if L:
        px = 40
        while px < 260:
            f = _police(px + 4)
            if max(d.textlength(l, font=f) for l in L) > W - 64 or len(L) * (px + 4) * 1.08 > H - 74 - 46: break
            px += 4
        f = _police(px); h = px * 1.08; y = 74 + (H - 74 - h * len(L)) / 2 - px * 0.12
        for l in L: d.text(((W - d.textlength(l, font=f)) / 2, y), l, fill='#1b1b26', font=f); y += h
    return im


_IM = {}
def _mat_papier(texte):   # nom tiré du texte : plusieurs processus écrivent leurs images dans le même /tmp
    if texte not in _IM: _IM[texte] = _mat_im('papier_' + hashlib.md5(texte.encode()).hexdigest()[:10], image_papier(texte), 0.28)
    return _IM[texte]


def feuille(nom, texte, parent=None, t=1.0):
    """La feuille seule ; origine au milieu du bord haut (l'adhésif), face écrite vers +Y."""
    R = _vide(nom, parent=parent); l, h = PAPIER[0] * t, PAPIER[1] * t
    boite(nom + '_f', (l, 0.03 * t, h), (0, 0, -h / 2), _mat_papier(texte), parent=R); return R


FRONTS = {'dad': (0.96, 1.02), 'principal': (1.24, 0.98), 'mayor': (1.86, 0.92), 'pizza_guy': (1.10, 1.0)}   # avatar : (hauteur du bord haut, avancée) quand la coiffure ou le couvre-chef dépasse
def front(Pj, texte, avatar=''):
    z, y = FRONTS.get(avatar, (0.96, 0.86)); R = feuille(f"{Pj['nom']}_front{len(Pj.get('fronts', {}))}", texte, Pj['parts']['Head']); R['z0'] = z; R['y0'] = y; R.location = (0, y, z); return R


def animer_front(R, d, t, t0, t1, f):
    """« front_vient »: frac = il arrive en volant et se colle ; « front_tombe »: frac = il se décolle et tombe en se balançant."""
    x, y, z = 0.0, d.get('front_y', R['y0']), R['z0']; vu0 = f >= d.get('front_des', 0.0)
    rx = 7 + 3 * math.sin(t * 5.1); ry = rz = 0.0; vu = True; D = t1 - t0
    if 'front_vient' in d:
        u = (t - t0 - d['front_vient'] * D) / 0.42 + 1   # 1 = collé
        if u < 0: vu = False
        elif u < 1: q = 1 - u; x, y, z = 1.6 * q * math.cos(5 * q), y + 5.0 * q, z + 3.2 * q * q + 0.4 * q; rx = 7 + 60 * q * math.sin(9 * q); rz = 70 * q
        elif u < 2: rx = 7 + 34 * math.exp(-4 * (u - 1)) * math.cos(14 * (u - 1))
    if 'front_tombe' in d:
        v = t - t0 - d['front_tombe'] * D
        if v > 0: b = min(v, 1.6); x = 0.75 * math.sin(b * 4.6); y += 0.35 + 0.5 * min(1.0, b * 2); z -= 4.1 * (b / 1.6) ** 1.25; rx = 7 + 70 * min(1, b * 1.6); ry = 26 * math.cos(b * 4.6); rz = 30 * b
    R.location = (x, y, z); R.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz)); return vu and vu0


# ------------------------------------------------------------------ couvre-chefs amovibles ("chapeau": genre, "leve": 0 à 1)
def chapeau(Pj, genre):
    T = Pj['parts']['Head']; nom = f"{Pj['nom']}_chap_{genre}"; R = _vide(nom, parent=T)
    if genre.startswith('bonnet'):
        c = genre[6:] or '#d6336c'; m = mat('bonnet_' + c, hexc(c), 0.95, grain=0.1, noise_scale=9); b = mat('bonnet_b', hexc('#fff3e6'), 0.95, grain=0.08, noise_scale=9)
        o = _sphere(nom + '_c', 0.93, (0, -0.03, 0.44), m, (1.0, 1.0, 0.95), R, 24); cylindre(nom + '_b', 0.95, 0.36, (0, -0.03, 0.42), b, 32, parent=R)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data); bas = min(v.co.z for v in bm.verts); haut = max(v.co.z for v in bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < (bas + haut) / 2 - 0.12 * (haut - bas)], context='VERTS'); bm.to_mesh(o.data); bm.free()   # demi-calotte : les yeux restent visibles sous le revers
        for k in range(20): a = k * math.pi / 10; boite(f'{nom}_p{k}', (0.12, 0.06, 0.36), (0.95 * math.sin(a), -0.03 + 0.95 * math.cos(a), 0.42), b, rot=(0, 0, -a), parent=R, biseau=0.03)
        _sphere(nom + '_pp', 0.34, (0, -0.05, 1.42), b, parent=R, seg=14)
    else:   # chapeau de papi : feutre#couleur ou béret#couleur
        g, c = genre.split('#'); m = mat('chap_' + c, hexc('#' + c), 0.85, grain=0.05)
        if g == 'beret': _sphere(nom + '_c', 0.95, (0.08, -0.04, 0.72), m, (1.05, 1.05, 0.36), R, 24); cylindre(nom + '_q', 0.05, 0.2, (0.08, -0.04, 1.1), m, 8, parent=R)
        else: cylindre(nom + '_bord', 1.12, 0.09, (0, 0, 0.62), m, 32, parent=R); cylindre(nom + '_c', 0.76, 0.66, (0, 0, 0.96), m, 28, r2=0.66, parent=R); cylindre(nom + '_r', 0.775, 0.18, (0, 0, 0.74), mat('chap_ruban', hexc('#2b2b33'), 0.6), 28, parent=R)
    return R


# ------------------------------------------------------------------ objets tenus
def _main(Pj, quoi, dz=-1.1): return _vide(f"{Pj['nom']}_{quoi}", (0, 0, dz), parent=Pj['parts']['Right Arm'])
def _croissant(nom, parent, t=1.0, pos=(0, 0, 0), rot=(0, 0, 0)):
    R = _vide(nom, pos, parent=parent); R.rotation_euler = [math.radians(a) for a in rot]; m = mat('croissant', hexc('#d98a35'), 0.5, grain=0.09, noise_scale=3); f = mat('croissant_f', hexc('#b8661f'), 0.55)
    for k in range(-4, 5):
        a = k * 0.33; r = 0.36 * (1 - (abs(k) / 5.2) ** 1.7); _sphere(f'{nom}_{k}', r * t, (0.78 * t * math.sin(a), 0.78 * t * (math.cos(a) - 0.6), 0), m if k % 2 else f, (0.75, 1.1, 0.95), R, 14)
    return R
def croissant(Pj, q): R = _main(Pj, q); _croissant(R.name + 'c', R, 1.0, (0, 0.25, -0.35), (90, 0, 0)); return R
def _bol(nom, parent=None, pos=(0, 0, 0), t=1.0):
    R = _vide(nom, pos, parent=parent); b = mat('bol_bleu', hexc('#3f8fc4'), 0.25, spec=0.7); w = mat('bol_blanc', hexc('#ffffff'), 0.3)
    cylindre(nom + '_c', 0.34 * t, 0.56 * t, (0, 0, 0), b, 28, r2=0.62 * t, parent=R); cylindre(nom + '_l', 0.63 * t, 0.1 * t, (0, 0, 0.26 * t), w, 28, parent=R); cylindre(nom + '_k', 0.54 * t, 0.03 * t, (0, 0, 0.315 * t), mat('cafe', hexc('#6b4226'), 0.2), 28, parent=R); return R
def bol(Pj, q): R = _main(Pj, q); R.rotation_euler = (math.radians(-70), 0, 0); _bol(R.name + 'b', R, (-0.35, 0.1, 0.45), 1.1); return R
def perceuse(Pj, q):
    R = _main(Pj, q); j = mat('perc_jaune', hexc('#f2b90f'), 0.35, spec=0.6); n = mat('perc_noir', hexc('#22242c'), 0.5); a = mat('cis_acier', hexc('#e4e9f0'), 0.18, 1.0)   # bras à l'horizontale devant (x = 80) : le foret suit le bras
    boite(R.name + '_c', (0.6, 0.72, 1.5), (0, 0.62, -0.3), j, parent=R, biseau=0.14); boite(R.name + '_m', (0.42, 0.9, 0.5), (0, 0.0, -0.1), n, parent=R, biseau=0.1); boite(R.name + '_b', (0.7, 0.42, 0.85), (0, -0.5, -0.1), n, parent=R, biseau=0.1)
    cylindre(R.name + '_d', 0.24, 0.4, (0, 0.62, -1.2), n, 16, parent=R); cylindre(R.name + '_f', 0.09, 1.2, (0, 0.62, -1.9), a, 10, r2=0.05, parent=R); return R
def fourchette(Pj, q):
    R = _main(Pj, q); a = mat('cis_acier', hexc('#e4e9f0'), 0.18, 1.0); v = mat('epinard', hexc('#2f7d32'), 0.7, grain=0.15, noise_scale=5)
    cylindre(R.name + '_m', 0.07, 1.4, (0, 0.55, 0), a, 10, rot=(math.radians(-90), 0, 0), parent=R)
    for k in range(5): _sphere(f'{R.name}_e{k}', 0.3, (0.18 * math.cos(k * 1.3), 1.3 + 0.16 * math.sin(k * 1.3), 0.12 * (k % 3)), v, (1, 1, 0.75), R, 10)
    return R
def sac_billes(Pj, q):
    """Sac ouvert qui déborde de billes, droit quand le bras est à l'horizontale devant (x = 75) ; un sac fermé se lisait comme un ballon."""
    R = _main(Pj, q, -1.2); R.rotation_euler = (math.radians(-75), 0, 0); V = _vide(R.name + '_v', (0, 0.42, 0.05), parent=R); n = V.name
    m = mat('sac_billes', hexc('#a9743f'), 0.95, grain=0.1, noise_scale=6); cylindre(n + '_f', 0.52, 0.34, (0, 0, -0.42), m, 24, r2=0.68, parent=V); cylindre(n + '_c', 0.68, 0.42, (0, 0, -0.05), m, 24, r2=0.6, parent=V)
    cylindre(n + '_l', 0.63, 0.1, (0, 0, 0.14), mat('lien_or', hexc('#f2c230'), 0.6), 24, parent=V); cylindre(n + '_r', 0.62, 0.14, (0, 0, 0.25), m, 24, r2=0.74, parent=V)
    coul = [mat(f'bille_{c}', hexc('#' + c), 0.12, spec=0.8) for c in ('e23b3b', '2f7de0', 'f5c518', '2fae5b', 'f07ab5', '35c4d0', 'ff8a2a')]; k = 0
    for nb, r, z in ((9, 0.5, 0.36), (6, 0.31, 0.55), (3, 0.13, 0.72)):
        for a in range(nb): t = a * 2 * math.pi / nb + z * 3; _sphere(f'{n}_b{k}', 0.185, (r * math.cos(t), r * math.sin(t), z), coul[(k * 3 + nb) % 7], parent=V, seg=14); k += 1
    return R
OBJETS = {'croissant': croissant, 'bol': bol, 'perceuse': perceuse, 'fourchette': fourchette, 'sac_billes': sac_billes}


# ------------------------------------------------------------------ accessoires de plan
def bol_pose(nom, pos, t=1.0): return _bol(nom, None, pos, t)
def croissant_pose(nom, pos, t=1.0): return _croissant(nom, None, t, pos, (90, 0, 0))
def epinards(nom, pos, t=1.0):
    """Une montagne d'épinards dans une assiette, sur une petite table."""
    R = _vide(nom, pos); R.scale = (t, t, t); v = mat('epinard', hexc('#2f7d32'), 0.7, grain=0.15, noise_scale=5); v2 = mat('epinard2', hexc('#3f9a3c'), 0.7, grain=0.15, noise_scale=5); rnd = random.Random(4)
    cylindre(nom + '_a', 1.0, 0.16, (0, 0, 0.08), mat('bol_blanc', hexc('#ffffff'), 0.3), 32, r2=1.45, parent=R)
    for k in range(34):
        z = k / 34; r = 1.12 * (1 - z) ** 0.8; a = k * 2.4; _sphere(f'{nom}_e{k}', rnd.uniform(0.3, 0.44), (r * math.cos(a), r * math.sin(a), 0.3 + 1.5 * z), v if k % 3 else v2, (1, 1, 0.7), R, 9)
    cylindre(nom + '_t', 2.3, 0.2, (0, 0, -0.1), mat('cl_bois_clair', hexc('#d9b27a'), 0.4), 36, parent=R); cylindre(nom + '_tp', 0.3, 3.4, (0, 0, -1.9), mat('cl_bois', hexc('#8a5a34'), 0.5, grain=0.08, noise_scale=1.5), 16, parent=R); return R
def feuille_volante(nom, texte, pos, t=1.0): R = feuille(nom, texte, t=t); R.location = pos; return R
def miroir_pied(nom, pos, cap=180, larg=3.3, haut=6.6):
    """Miroir sur pied : cadre doré, fond clair très en arrière ; le reflet est un « clone » du perso placé derrière le cadre."""
    R = _vide(nom, pos, cap); o_ = mat('mir_or', hexc('#e0ad45'), 0.35, 0.6); f = mat('mir_fond', hexc('#bcd8ea'), 0.6, emission=(hexc('#cfe6f5'), 0.55)); s_ = mat('mir_sol', hexc('#a9c4d6'), 0.6, emission=(hexc('#bcd6e6'), 0.35))
    for s in (-1, 1): boite(f'{nom}_m{s}', (0.36, 0.5, haut + 0.36), (s * (larg / 2 + 0.18), 0, 0.5 + haut / 2), o_, parent=R, biseau=0.1); boite(f'{nom}_c{s}', (0.06, 3.4, haut), (s * (larg / 2 + 0.03), -1.7, 0.5 + haut / 2), f, parent=R)
    for z in (0.32, 0.68 + haut): boite(f'{nom}_h{z:.0f}', (larg + 0.72, 0.5, 0.36), (0, 0, z), o_, parent=R, biseau=0.1)
    boite(nom + '_f', (larg, 0.06, haut), (0, -3.4, 0.5 + haut / 2), f, parent=R); boite(nom + '_s', (larg, 3.4, 0.05), (0, -1.7, 0.12), s_, parent=R); boite(nom + '_p', (larg, 3.4, 0.05), (0, -1.7, 0.5 + haut), f, parent=R); return R


def nuee(nom, centre, dims, n=40, taille=1.0, graine=1, vitesse=3.2, genre='papier'):
    """Papiers qui tombent du ciel en tournoyant, ou flocons de neige : boîte dims centrée au sol sur centre, chute sans fin."""
    rnd = random.Random(graine); L = []
    if genre == 'neige': ms = [mat('flocon', hexc('#ffffff'), 0.6, emission=(hexc('#ffffff'), 0.5))]
    else: ms = [mat('nuee_blanc', hexc('#fffdf6'), 0.7, emission=(hexc('#fffdf6'), 0.3)), mat('nuee_rouge', hexc('#e0322b'), 0.7)]
    if genre == 'neige': base = _sphere(nom + '_m', 0.07 * taille, (0, 0, 0), ms[0], seg=6).data; bpy.data.objects.remove(bpy.data.objects[nom + '_m'], do_unlink=True)
    else:
        l, h = PAPIER[0] * taille, PAPIER[1] * taille; b = h * 0.11; base = bpy.data.meshes.new(nom + '_m')
        base.from_pydata([(-l / 2, 0, -h / 2), (l / 2, 0, -h / 2), (l / 2, 0, h / 2 - b), (-l / 2, 0, h / 2 - b), (l / 2, 0, h / 2), (-l / 2, 0, h / 2)], [], [(0, 1, 2, 3), (3, 2, 4, 5)]); [base.materials.append(m) for m in ms]; base.polygons[1].material_index = 1
    for k in range(n):
        o = bpy.data.objects.new(f'{nom}_{k}', base); bpy.context.scene.collection.objects.link(o); o.visible_shadow = genre != 'neige' and k % 3 == 0
        L.append((o, rnd.uniform(-0.5, 0.5) * dims[0] + centre[0], rnd.uniform(-0.5, 0.5) * dims[1] + centre[1], rnd.random(), rnd.uniform(0.75, 1.3) * vitesse, rnd.uniform(0, 6.28), rnd.uniform(1.6, 3.4)))
    return dict(L=L, H=dims[2], z=centre[2], genre=genre)
def animer_nuee(N, t):
    for o, x, y, h0, v, ph, w in N['L']:
        z = N['z'] + (h0 * N['H'] - v * t) % N['H']
        if N['genre'] == 'neige': o.location = (x + 0.5 * math.sin(t * 1.3 + ph), y + 0.4 * math.cos(t * 1.1 + ph), z)
        else: o.location = (x + 0.9 * math.sin(t * w + ph), y + 0.6 * math.cos(t * w * 0.8 + ph), z); o.rotation_euler = (0.9 * math.sin(t * w + ph + 1), 0.7 * math.cos(t * w + ph), ph + 0.8 * math.sin(t * w * 0.6))


def boulangerie():
    X2.devanture('boulangerie', mur='#f4e6cc', etage='#8fc4d8', porte='#2f6b8f', enseigne='BOULANGERIE', toile='#2f6b8f', vitrine='pains', graine=65)
CONSTRUIRE = {'boulangerie': boulangerie}
