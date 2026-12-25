# Décor « jouet » en vraie géométrie, façon Moussa City : pavés 3D bombés, murs en blocs de pierre biseautés,
# arches, auvents festonnés, lettres dorées en relief. Tout est en studs (M = 3,4 studs par mètre).
# Chaque constructeur renvoie un objet (un seul maillage par élément, couleurs par sommet) : rapide à rendre.
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix
from paris import M, mat, hexc, boite, cylindre, ICI

_mats = {}


def mat_sommets(nom, rough=0.6, spec=0.5, relief=0.0, echelle=6.0, metal=0.0):
    """Matériau dont la couleur vient de l'attribut de couleur « Col » du maillage (une teinte par pierre/bloc)."""
    if nom in _mats: return _mats[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
    nt.links.new(vc.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    try: b.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    if relief > 0:  # grain fin de pierre
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = echelle; nz.inputs['Detail'].default_value = 5
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = relief
        nt.links.new(nz.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    _mats[nom] = m; return m


def _objet(nom, verts, faces, cols, m, parent=None, lisse=True):
    """Maillage unique avec une couleur par sommet (cols : une couleur RGB linéaire par sommet)."""
    me = bpy.data.meshes.new(nom); me.from_pydata(verts, [], faces); me.update()
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    flat = []
    for c in cols: flat.extend((c[0], c[1], c[2], 1.0))
    ca.data.foreach_set('color', flat)
    if lisse:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(m)
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


def _teinte(base, rnd, var=0.08, chaud=0.0):
    k = 1 + rnd.uniform(-var, var); w = rnd.uniform(-chaud, chaud)
    return (min(1, base[0] * k * (1 + w)), min(1, base[1] * k), min(1, base[2] * k * (1 - w)))


# ------------------------------------------------------------------ pavés
PAVES = ['#bcae98', '#a69a8b', '#c6a892', '#cdc1ab', '#958b80', '#b8aa94', '#b49786', '#c9bca4', '#d2c4ad', '#a89180']


def _pierre(verts, faces, cols, cx, cy, a, b, h, c, rot, col, z0=0.0, tilt=(0.0, 0.0)):
    """Ajoute une pierre bombée (octogone arrondi, 4 anneaux) centrée en (cx, cy), demi-tailles a × b, hauteur h, chanfrein c."""
    i0 = len(verts); ca, sa = math.cos(rot), math.sin(rot); r = min(a, b) * 0.2
    anneaux = ((0.0, 0.0), (h * 0.62, 0.0), (h * 0.9, c * 0.45), (h, c))
    for z, d in anneaux:
        aa, bb, rr = a - d, b - d, max(r - d * 0.3, 0.01)
        for x, y in ((aa - rr, -bb), (aa, -bb + rr), (aa, bb - rr), (aa - rr, bb), (-aa + rr, bb), (-aa, bb - rr), (-aa, -bb + rr), (-aa + rr, -bb)):
            zz = z0 + z + (x * tilt[0] + y * tilt[1] if z > 0 else 0)
            verts.append((cx + x * ca - y * sa, cy + x * sa + y * ca, zz)); cols.append(col)
    for k in range(3):
        for j in range(8):
            j2 = (j + 1) % 8; faces.append((i0 + k * 8 + j, i0 + k * 8 + j2, i0 + (k + 1) * 8 + j2, i0 + (k + 1) * 8 + j))
    faces.append(tuple(i0 + 24 + j for j in range(8)))


def paves(nom, x0, y0, x1, y1, rnd=None, long=(1.05, 1.6), prof=0.95, joint=0.075, h=0.22, palette=PAVES, parent=None, cercle=None):
    """Pavés 3D en rangées décalées sur le rectangle (x0,y0)-(x1,y1). cercle=(cx, cy, r) : rosace de pavés en anneaux autour d'un point."""
    rnd = rnd or random.Random(4); verts, faces, cols = [], [], []
    pal = [hexc(c) for c in palette]
    y = y0; rang = 0
    while y < y1:
        p = prof * rnd.uniform(0.92, 1.08); x = x0 - rnd.uniform(0, long[1])
        while x < x1:
            l = rnd.uniform(*long); cx, cy = x + l / 2, y + p / 2
            dans_cercle = cercle and (cx - cercle[0]) ** 2 + (cy - cercle[1]) ** 2 < cercle[2] ** 2
            if not dans_cercle:
                _pierre(verts, faces, cols, cx, cy, l / 2 - joint / 2, p / 2 - joint / 2, h * rnd.uniform(0.85, 1.1), 0.07, rnd.uniform(-0.02, 0.02),
                        _teinte(rnd.choice(pal), rnd, 0.09, 0.03), tilt=(rnd.uniform(-0.018, 0.018), rnd.uniform(-0.018, 0.018)))
            x += l
        y += p; rang += 1
    if cercle:
        cx0, cy0, R = cercle; r = 0.9
        _pierre(verts, faces, cols, cx0, cy0, 0.75, 0.75, h, 0.13, 0, _teinte(pal[3], rnd))
        while r < R:
            p = prof * 0.95; n = max(6, int(2 * math.pi * (r + p / 2) / 1.25))
            for k in range(n):
                a = 2 * math.pi * (k + (0.5 if int(r * 10) % 2 else 0)) / n; l = 2 * math.pi * (r + p / 2) / n
                _pierre(verts, faces, cols, cx0 + math.cos(a) * (r + p / 2), cy0 + math.sin(a) * (r + p / 2), p / 2 - joint / 2, l / 2 - joint / 2, h * rnd.uniform(0.85, 1.1), 0.07, a,
                        _teinte(rnd.choice(pal), rnd, 0.07, 0.02))
            r += p
    o = _objet(nom, verts, faces, cols, mat_sommets('paves3d', rough=0.5, spec=0.5, relief=0.25, echelle=5.0), parent)
    # fond des joints (terre sombre)
    f = boite(nom + '_joints', (x1 - x0 + 4, y1 - y0 + 4, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, 0.02), mat('joints_paves', hexc('#4a3f36'), 0.95), parent=parent)
    return o


# ------------------------------------------------------------------ mur en blocs
def _bloc(verts, faces, cols, x0, z0, x1, z1, ep, c, col, y=0.0):
    """Bloc de pierre dont la face avant (vers -Y) est biseautée. Rectangle (x0,z0)-(x1,z1), épaisseur ep."""
    i0 = len(verts)
    for d, yy in ((0.0, y), (0.0, y - ep + c), (c, y - ep)):
        for x, z in ((x0 + d, z0 + d), (x1 - d, z0 + d), (x1 - d, z1 - d), (x0 + d, z1 - d)):
            verts.append((x, yy, z)); cols.append(col)
    for k in range(2):
        for j in range(4):
            j2 = (j + 1) % 4; faces.append((i0 + k * 4 + j, i0 + k * 4 + j2, i0 + (k + 1) * 4 + j2, i0 + (k + 1) * 4 + j))
    faces.append((i0 + 8, i0 + 9, i0 + 10, i0 + 11))


def mur_blocs(nom, larg, haut, ouvertures=(), couleur='#efe3c9', bloc=(2.3, 1.05), ep=0.5, joint=0.07, rnd=None, parent=None, pos=(0, 0, 0), cap=0, fond='#c9b999', var=0.05, lisse=False):
    """Mur en blocs de pierre biseautés (appareil décalé), face vers -Y, coin bas-gauche à l'origine du repère local.
    ouvertures : [(x0, z0, x1, z1, arche)] ; arche=True = dessus en demi-cercle (z1 = sommet de l'arc)."""
    rnd = rnd or random.Random(7); verts, faces, cols = [], [], []; base = hexc(couleur)

    def interdits(z0, z1):
        """Intervalles en x occupés par une ouverture sur le rang [z0, z1] (les blocs sont COUPÉS au ras de l'ouverture, jamais sautés)."""
        res = []; bouche = []
        for ox0, oz0, ox1, oz1, arche in ouvertures:
            if z1 <= oz0 + 0.01 or z0 >= oz1 - 0.01: continue
            if arche:
                r = (ox1 - ox0) / 2; zc = oz1 - r; cx = (ox0 + ox1) / 2
                if z0 < zc: res.append((ox0, ox1))
                else:
                    hw = math.sqrt(max(0.0, r * r - (z0 - zc) ** 2)); res.append((cx - hw, cx + hw))
            else:
                res.append((ox0, ox1))
                if z1 > oz1 + 0.15: bouche.append((ox0, ox1, oz1, z1))   # petit rang au-dessus du linteau
            if z0 < oz0 - 0.15: bouche.append((ox0, ox1, z0, oz0))       # petit rang sous l'appui
        return sorted(res), bouche

    def rang_de_blocs(xa, xb, z0, z1, x_depart):
        """Pose des blocs de xa à xb ; joints verticaux pris sur la trame du rang (x_depart + k * longueur), sans chute de moins de 0,45."""
        if xb - xa < 0.12 or z1 - z0 < 0.12: return
        coupes = [xa]; x = x_depart
        while x < xb:
            if x > xa + 0.45 and x < xb - 0.45: coupes.append(x)
            x += bloc[0] * rnd.uniform(0.85, 1.15)
        coupes.append(xb)
        for a, b in zip(coupes[:-1], coupes[1:]):
            _bloc(verts, faces, cols, a + joint / 2, z0 + joint / 2, b - joint / 2, z1 - joint / 2, ep, 0.09, _teinte(base, rnd, var, 0.015))

    z = 0.0; rang = 0
    while z < haut - 0.01:
        hb = min(bloc[1], haut - z); x_dep = -(bloc[0] / 2 if rang % 2 else 0.0) - rnd.uniform(0, 0.2)
        inter, bouche = interdits(z, z + hb); x = 0.0
        for a, b in inter:
            if a > x: rang_de_blocs(x, min(a, larg), z, z + hb, x_dep)
            x = max(x, b)
        if x < larg: rang_de_blocs(x, larg, z, z + hb, x_dep)
        for a, b, za, zb in bouche: rang_de_blocs(a, b, za, zb, x_dep)
        z += hb; rang += 1
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = pos; R.rotation_euler = (0, 0, math.radians(cap))
    if parent: R.parent = parent
    _objet(nom + '_blocs', verts, faces, cols, mat_sommets('pierre_blocs', rough=0.7, spec=0.3, relief=0.12, echelle=3.0), R, lisse=lisse)
    # fond (mortier) : un panneau par zone pleine (on laisse les ouvertures libres) = simple plan derrière les blocs, ouvertures découpées en bandes
    mf = mat('mortier_' + fond, hexc(fond), 0.9)
    xs = sorted({0.0, larg} | {o[0] for o in ouvertures} | {o[2] for o in ouvertures})
    for a, b in zip(xs[:-1], xs[1:]):
        zs = [(0.0, haut)]
        for ox0, oz0, ox1, oz1, arche in ouvertures:
            if ox0 <= a and ox1 >= b:
                zs = [seg for z0_, z1_ in zs for seg in ((z0_, min(z1_, oz0)), (max(z0_, oz1 if not arche else oz1 - (ox1 - ox0) / 2), z1_)) if seg[1] - seg[0] > 0.01]
        for z0_, z1_ in zs:
            boite(nom + f'_fond{a:.1f}_{z0_:.1f}', (b - a, 0.2, z1_ - z0_), ((a + b) / 2, -0.12 + 0.1 - ep * 0 + 0.0, (z0_ + z1_) / 2), mf, parent=R)
    return R


def arche(nom, parent, x0, z0, x1, z1, ep=0.6, prof=0.75, couleur='#f6efdf', claveaux=True, rnd=None, y=0.0):
    """Encadrement d'une ouverture en arc : deux jambages + arc de claveaux biseautés, en saillie sur le mur (vers -Y)."""
    rnd = rnd or random.Random(3); r = (x1 - x0) / 2; zc = z1 - r; cx = (x0 + x1) / 2; base = hexc(couleur)
    verts, faces, cols = [], [], []
    # jambages en blocs
    z = z0
    while z < zc - 0.01:
        hb = min(1.1, zc - z)
        for xa, xb in ((x0 - ep, x0), (x1, x1 + ep)):
            _bloc(verts, faces, cols, xa + 0.03, z + 0.03, xb - 0.03, z + hb - 0.03, prof, 0.08, _teinte(base, rnd, 0.03), y=y)
        z += hb
    o = _objet(nom + '_jambages', verts, faces, cols, mat_sommets('pierre_blocs', rough=0.7, spec=0.3, relief=0.12, echelle=3.0), parent, lisse=False)
    # claveaux : secteurs d'anneau
    n = max(7, int(math.pi * (r + ep / 2) / 0.95)); n += (n + 1) % 2
    v2, f2, c2 = [], [], []
    for k in range(n):
        a0 = math.pi * k / n + 0.012; a1 = math.pi * (k + 1) / n - 0.012; col = _teinte(base, rnd, 0.035); i0 = len(v2)
        cle = 1.25 if k == n // 2 else 1.0
        for d, yy in ((0.0, y), (0.0, y - prof * cle + 0.08), (0.07, y - prof * cle)):
            for rr, aa in ((r + d, a0 + d * 0.05), (r + ep * cle - d, a0 + d * 0.05), (r + ep * cle - d, a1 - d * 0.05), (r + d, a1 - d * 0.05)):
                v2.append((cx + math.cos(aa) * rr, yy, zc + math.sin(aa) * rr)); c2.append(col)
        for kk in range(2):
            for j in range(4):
                j2 = (j + 1) % 4; f2.append((i0 + kk * 4 + j, i0 + kk * 4 + j2, i0 + (kk + 1) * 4 + j2, i0 + (kk + 1) * 4 + j))
        f2.append((i0 + 8, i0 + 9, i0 + 10, i0 + 11))
    _objet(nom + '_arc', v2, f2, c2, mat_sommets('pierre_blocs', rough=0.7, spec=0.3, relief=0.12, echelle=3.0), parent, lisse=False)
    return o


def demi_disque(nom, parent, cx, zc, r, y, m, ep=0.08, n=24):
    """Demi-disque vertical (imposte vitrée, fond d'arche) face à -Y."""
    verts = [(cx, y, zc)] + [(cx + math.cos(math.pi * k / n) * r, y, zc + math.sin(math.pi * k / n) * r) for k in range(n + 1)]
    faces = [(0, k + 2, k + 1) for k in range(n)]
    me = bpy.data.meshes.new(nom); me.from_pydata(verts, [], faces); me.update(); me.materials.append(m)
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o.parent = parent
    return o


def porte_arche(nom, parent, x0, x1, z1, couleur='#2f5d50', y=0.35, vitree=True, bois2=None, poignee=True):
    """Porte à deux vantaux dans une arche : vantaux à panneaux moulurés, imposte vitrée rayonnante, poignées en laiton."""
    r = (x1 - x0) / 2; zc = z1 - r; cx = (x0 + x1) / 2
    bois = mat('porte_' + couleur, hexc(couleur), 0.45, spec=0.5); fonce = mat('porte_f_' + couleur, tuple(c * 0.55 for c in hexc(couleur)), 0.5)
    laiton = mat('laiton', hexc('#d8a640'), 0.25, metal=1.0)
    for s in (-1, 1):
        xm = cx + s * r / 2
        boite(f'{nom}_vantail{s}', (r - 0.06, 0.22, zc - 0.05), (xm, y, zc / 2), bois, parent=parent, biseau=0.03)
        for zz, hh in ((zc * 0.27, zc * 0.36), (zc * 0.72, zc * 0.4)):
            boite(f'{nom}_pan{s}{zz:.1f}', (r - 0.55, 0.1, hh), (xm, y - 0.13, zz), fonce, parent=parent, biseau=0.04)
            boite(f'{nom}_pan2{s}{zz:.1f}', (r - 0.85, 0.1, hh - 0.3), (xm, y - 0.17, zz), bois, parent=parent, biseau=0.04)
        if poignee:
            cylindre(f'{nom}_poignee{s}', 0.09, 0.3, (cx + s * 0.22, y - 0.25, zc * 0.5), laiton, 12, rot=(math.radians(90), 0, 0), parent=parent)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, location=(cx + s * 0.22, y - 0.42, zc * 0.5), segments=12, ring_count=8); k = bpy.context.object
            k.name = f'{nom}_bouton{s}'; k.data.materials.append(laiton); k.parent = parent
            for p in k.data.polygons: p.use_smooth = True
    boite(nom + '_traverse', (2 * r, 0.3, 0.22), (cx, y - 0.02, zc), bois, parent=parent, biseau=0.03)
    # imposte : verre + rayons
    verre = mat('verre_imposte', (0.55, 0.7, 0.82), 0.08, metal=0.4, spec=0.9)
    demi_disque(nom + '_imposte', parent, cx, zc, r, y + 0.02, verre)
    for k in range(1, 6):
        a = math.pi * k / 6
        boite(f'{nom}_rayon{k}', (0.09, 0.12, r - 0.1), (cx + math.cos(a) * r / 2, y - 0.05, zc + math.sin(a) * r / 2), bois, rot=(0, math.radians(90) - a, 0), parent=parent)
    cylindre(nom + '_moyeu', 0.32, 0.14, (cx, y - 0.06, zc + 0.05), bois, 16, rot=(math.radians(90), 0, 0), parent=parent)


def fenetre_arche(nom, parent, x0, z0, x1, z1, y=0.3, cadre='#fbf6ea', volets=None, rideau='#f3e9d8', lum=0.0):
    """Fenêtre cintrée : vitre bleutée (ou éclairée), croisillons, appui, volets optionnels (couleur)."""
    r = (x1 - x0) / 2; zc = z1 - r; cx = (x0 + x1) / 2; mc = mat('cadre_' + cadre, hexc(cadre), 0.5)
    verre = mat('verre_fen', (0.5, 0.66, 0.8), 0.08, metal=0.45, spec=0.9) if not lum else mat(f'verre_lum{lum}', hexc('#ffd58a'), 0.4, emission=(hexc('#ffc56a'), lum))
    boite(nom + '_vitre', (2 * r, 0.06, zc - z0), (cx, y, (z0 + zc) / 2), verre, parent=parent)
    demi_disque(nom + '_vitre_h', parent, cx, zc, r, y - 0.03, verre)
    boite(nom + '_montant', (0.12, 0.14, z1 - z0 - 0.1), (cx, y - 0.06, (z0 + z1) / 2), mc, parent=parent)
    for zz in (z0 + (zc - z0) * 0.5, zc):
        boite(nom + f'_trav{zz:.1f}', (2 * r, 0.14, 0.12), (cx, y - 0.06, zz), mc, parent=parent)
    boite(nom + '_appui', (2 * r + 0.7, 0.75, 0.22), (cx, -0.25, z0 - 0.1), mc, parent=parent, biseau=0.05)
    if volets:
        mv = mat('volet_' + volets, hexc(volets), 0.55)
        for s in (-1, 1):
            boite(f'{nom}_volet{s}', (r * 0.95, 0.14, zc - z0 + r * 0.55), (cx + s * (r + r * 0.5 + 0.1), -0.58, (z0 + zc) / 2 + r * 0.25), mv, parent=parent, biseau=0.03)
            for k in range(5):
                boite(f'{nom}_lame{s}{k}', (r * 0.75, 0.06, 0.1), (cx + s * (r + r * 0.5 + 0.1), -0.67, z0 + 0.4 + k * (zc - z0 + r * 0.3) / 5), mat('volet_f_' + volets, tuple(c * 0.75 for c in hexc(volets)), 0.6), parent=parent)


# ------------------------------------------------------------------ lettres et auvent
def lettres(nom, texte, taille, pos, parent=None, couleur='#e0b24a', rot=(90, 0, 0), ep=0.1, metal=1.0, rough=0.28, police='Montserrat.ttf', emission=0.0, espacement=1.05):
    """Lettres en relief (dorées par défaut), centrées sur pos, face à -Y."""
    c = bpy.data.curves.new(nom + '_c', type='FONT'); c.body = texte; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.size = taille; c.space_character = espacement
    try: c.font = bpy.data.fonts.load(os.path.join(ICI, '..', 'studio3d', 'fonts', police), check_existing=True)
    except Exception: pass
    c.extrude = ep; c.bevel_depth = taille * 0.02; c.bevel_resolution = 2
    o = bpy.data.objects.new(nom, c); bpy.context.scene.collection.objects.link(o); o.location = pos; o.rotation_euler = tuple(math.radians(a) for a in rot)
    o.data.materials.append(mat(f'lettres_{couleur}_{metal}_{emission}', hexc(couleur), rough, metal=metal, emission=(hexc(couleur), emission) if emission else None))
    if parent: o.parent = parent
    return o


def auvent(nom, parent, x0, x1, z, prof=3.2, couleur='#1f6f6b', texte=None, bandeau=1.0, pente=22, lettres_c='#f0c860', festons=True, y=0.0, liseré='#e9c46a'):
    """Auvent en toile : pan incliné + bandeau frontal (texte en relief) + festons pointus + liseré + deux hampes en laiton."""
    larg = x1 - x0; cx = (x0 + x1) / 2; mt = mat('toile_' + couleur, hexc(couleur), 0.8); ml = mat('lisere_' + liseré, hexc(liseré), 0.4, metal=0.6)
    dz = math.tan(math.radians(pente)) * prof; yf = y - prof
    # pan incliné
    L = math.hypot(prof, dz)
    boite(nom + '_pan', (larg, L, 0.12), (cx, y - prof / 2, z + dz / 2), mt, rot=(math.radians(pente), 0, 0), parent=parent)
    for s in (-1, 1):  # joues triangulaires
        v = [(cx + s * larg / 2, y, z), (cx + s * larg / 2, y, z + dz), (cx + s * larg / 2, yf, z)]
        me = bpy.data.meshes.new(nom + f'_joue{s}'); me.from_pydata(v, [], [(0, 1, 2)]); me.materials.append(mt)
        o = bpy.data.objects.new(nom + f'_joue{s}', me); bpy.context.scene.collection.objects.link(o); o.parent = parent
    # bandeau frontal
    boite(nom + '_bandeau', (larg + 0.1, 0.14, bandeau), (cx, yf, z - bandeau / 2 + 0.08), mt, parent=parent)
    boite(nom + '_lisere_h', (larg + 0.14, 0.17, 0.08), (cx, yf, z + 0.06), ml, parent=parent)
    boite(nom + '_lisere_b', (larg + 0.14, 0.17, 0.07), (cx, yf, z - bandeau + 0.1), ml, parent=parent)
    if festons:
        n = max(3, int(larg / 0.95)); w = larg / n; verts, faces = [], []
        for k in range(n):
            xa = x0 + k * w; i0 = len(verts); zb = z - bandeau + 0.08
            verts += [(xa + 0.02, yf, zb), (xa + w - 0.02, yf, zb), (xa + w - 0.02, yf, zb - 0.25), (xa + w / 2, yf, zb - 0.62), (xa + 0.02, yf, zb - 0.25)]
            faces.append((i0, i0 + 1, i0 + 2, i0 + 3, i0 + 4))
        me = bpy.data.meshes.new(nom + '_festons'); me.from_pydata(verts, [], faces); me.materials.append(mt)
        o = bpy.data.objects.new(nom + '_festons', me); bpy.context.scene.collection.objects.link(o); o.parent = parent
        so = o.modifiers.new('ep', 'SOLIDIFY'); so.thickness = 0.1; so.offset = 0
    if texte:
        lettres(nom + '_txt', texte, bandeau * 0.62, (cx, yf - 0.1, z - bandeau / 2 + 0.08), parent, lettres_c, ep=0.06)
    laiton = mat('laiton', hexc('#d8a640'), 0.25, metal=1.0)
    for s in (-1, 1):
        cylindre(nom + f'_hampe{s}', 0.07, z - 0.2, (cx + s * (larg / 2 - 0.25), yf + 0.15, (z - 0.2) / 2), laiton, 10, parent=parent)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(cx + s * (larg / 2 - 0.25), yf + 0.15, 0.22), segments=12, ring_count=8); k = bpy.context.object
        k.name = nom + f'_pied{s}'; k.data.materials.append(laiton); k.parent = parent


def lampe_murale(nom, parent, x, z, y=0.0, allumee=0.0, taille=1.0):
    """Lanterne murale en fonte noire à vitres chaudes (allumée : émission + petite lumière)."""
    fonte = mat('fonte_noire', hexc('#1c1d20'), 0.4, metal=0.7); t = taille
    verre = mat(f'verre_lampe{allumee}', hexc('#ffe7b0'), 0.3, emission=(hexc('#ffc978'), 1.2 + 9 * allumee))
    boite(nom + '_bras', (0.1 * t, 0.9 * t, 0.1 * t), (x, y - 0.45 * t, z + 0.75 * t), fonte, parent=parent)
    boite(nom + '_corps', (0.5 * t, 0.5 * t, 0.75 * t), (x, y - 0.9 * t, z + 0.15 * t), verre, parent=parent, biseau=0.03)
    cylindre(nom + '_toit', 0.5 * t, 0.35 * t, (x, y - 0.9 * t, z + 0.7 * t), fonte, 4, r2=0.06, rot=(0, 0, math.radians(45)), parent=parent)
    boite(nom + '_base', (0.4 * t, 0.4 * t, 0.1 * t), (x, y - 0.9 * t, z - 0.27 * t), fonte, parent=parent)
    for a in range(4):
        boite(nom + f'_mont{a}', (0.05 * t, 0.05 * t, 0.75 * t), (x + (0.25 if a % 2 else -0.25) * t, y - 0.9 * t + (0.25 if a < 2 else -0.25) * t, z + 0.15 * t), fonte, parent=parent)
    if allumee:
        l = bpy.data.lights.new(nom + '_lum', 'POINT'); l.energy = 60 * allumee; l.color = (1.0, 0.75, 0.42); l.shadow_soft_size = 0.4
        lo = bpy.data.objects.new(nom + '_lum', l); bpy.context.scene.collection.objects.link(lo); lo.parent = parent; lo.location = (x, y - 0.9 * t, z + 0.15 * t)


def reverbere(nom, x, y, h=3.3 * M, couleur='#1f4f47', allume=1.5, parent=None):
    """Réverbère façon jouet : socle à gradins, fût vert sombre, bagues dorées, lanterne hexagonale chaude, chapeau et boule dorée."""
    vert = mat('reverbere_' + couleur, hexc(couleur), 0.35, 0.3, spec=0.6); or_ = mat('reverbere_or', hexc('#d9a441'), 0.28, 1.0)
    verre = mat(f'reverbere_verre_{allume}', hexc('#fff0c8'), 0.2, emission=(hexc('#ffcf7a'), allume))
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = (x, y, 0)
    if parent: R.parent = parent
    cylindre(nom + '_socle1', 0.2 * M, 0.14 * M, (0, 0, 0.07 * M), vert, 16, parent=R)
    cylindre(nom + '_socle2', 0.15 * M, 0.5 * M, (0, 0, 0.39 * M), vert, 12, r2=0.1 * M, parent=R)
    cylindre(nom + '_bague1', 0.115 * M, 0.06 * M, (0, 0, 0.66 * M), or_, 16, parent=R)
    cylindre(nom + '_fut', 0.06 * M, h - 1.0 * M, (0, 0, 0.66 * M + (h - 1.0 * M) / 2), vert, 12, r2=0.045 * M, parent=R)
    cylindre(nom + '_bague2', 0.085 * M, 0.05 * M, (0, 0, h - 0.36 * M), or_, 16, parent=R)
    cylindre(nom + '_coupe', 0.07 * M, 0.12 * M, (0, 0, h - 0.28 * M), vert, 6, r2=0.17 * M, parent=R)
    cylindre(nom + '_verre', 0.15 * M, 0.42 * M, (0, 0, h - 0.01 * M), verre, 6, r2=0.2 * M, parent=R)
    cylindre(nom + '_chapeau', 0.27 * M, 0.2 * M, (0, 0, h + 0.3 * M), vert, 6, r2=0.05 * M, parent=R)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06 * M, segments=12, ring_count=8, location=(0, 0, h + 0.44 * M)); o = bpy.context.object; o.name = nom + '_boule'; o.data.materials.append(or_); o.parent = R
    for p in o.data.polygons: p.use_smooth = True
    return R


def banc(nom, x, y, cap=0, larg=1.9 * M, couleur='#1f4f47', parent=None):
    """Banc façon jouet : grosses lattes de bois arrondies, pieds et accoudoirs vert sombre, boules dorées. Assise à 0,475 M ; on s'assoit vers -Y local."""
    vert = mat('banc_' + couleur, hexc(couleur), 0.35, 0.3, spec=0.6); bois = mat('banc_latte', hexc('#b9814f'), 0.4, grain=0.07, noise_scale=1.2); or_ = mat('reverbere_or', hexc('#d9a441'), 0.28, 1.0)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = (x, y, 0); R.rotation_euler = (0, 0, math.radians(cap))
    if parent: R.parent = parent
    for k in range(3): boite(nom + f'_a{k}', (larg, 0.17 * M, 0.07 * M), (0, -0.2 * M + k * 0.19 * M, 0.44 * M), bois, parent=R, biseau=0.022 * M)
    for k in range(2): boite(nom + f'_d{k}', (larg, 0.06 * M, 0.17 * M), (0, 0.27 * M + k * 0.02 * M, 0.68 * M + k * 0.21 * M), bois, rot=(math.radians(-8), 0, 0), parent=R, biseau=0.02 * M)
    for sx in (-1, 1):
        xx = sx * (larg / 2 - 0.12 * M)
        boite(nom + f'_pa{sx}', (0.09 * M, 0.09 * M, 0.62 * M), (xx, -0.24 * M, 0.31 * M), vert, parent=R, biseau=0.015 * M)
        boite(nom + f'_pb{sx}', (0.09 * M, 0.09 * M, 1.0 * M), (xx, 0.3 * M, 0.5 * M), vert, parent=R, biseau=0.015 * M)
        boite(nom + f'_acc{sx}', (0.11 * M, 0.66 * M, 0.07 * M), (xx, 0.02 * M, 0.64 * M), vert, parent=R, biseau=0.02 * M)
        boite(nom + f'_tr{sx}', (0.07 * M, 0.5 * M, 0.07 * M), (xx, 0.02 * M, 0.2 * M), vert, parent=R, biseau=0.015 * M)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055 * M, segments=12, ring_count=8, location=(xx, 0.3 * M, 1.03 * M)); o = bpy.context.object; o.name = nom + f'_b{sx}'; o.data.materials.append(or_); o.parent = R
        for p in o.data.polygons: p.use_smooth = True
    return R
