# Accessoires de décor et effets de mise en scène (v4, « un accessoire nouveau à chaque plan » comme les comptes de référence).
# Décor : fanions, guirlandes lumineuses, pigeons, feuilles d'automne, ballons, affiches, tableau de liège, buis en pot, ardoise,
# boîte aux lettres, cartables, ballon, peluche, réveil.  Effets par plan : bulle de parole, croix rouge, éclat, cœurs / confettis /
# feuilles qui volent, onde de lumière au sol, enveloppe.
# Conventions : unités en studs ; un objet « plat » montre sa face vers -Y local (comme bulle_pensee), sauf affiche() (face vers +Y local,
# cap 180 = regarde vers -Y, comme le calendrier).
import bpy, math, os, random
from mathutils import Vector
from paris import mat, hexc, boite, cylindre, M

ICI = os.path.dirname(os.path.abspath(__file__))
FANIONS = ['#e2574c', '#f2c230', '#3f8fc4', '#57a773', '#f3ece0', '#e58cb0']
FEUILLES = ['#d9822b', '#e9b23a', '#b5532a', '#c9972f', '#8f5a2a']
CONFETTIS = ['#e2574c', '#f2c230', '#3f8fc4', '#57a773', '#e58cb0', '#ffffff']


# ------------------------------------------------------------------ outils
def _vide(nom, pos=(0, 0, 0), cap=0.0, parent=None):
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = pos; R.rotation_euler = (0, 0, math.radians(cap))
    if parent: R.parent = parent
    return R


def _maillage(nom, verts, faces, m, parent=None, lisse=False, ombre=True):
    me = bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); me.materials.append(m)
    if lisse:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = ombre
    if parent: o.parent = parent
    return o


def _sphere(nom, r, pos, m, ech=(1, 1, 1), parent=None, seg=16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=max(6, seg // 2), location=pos); o = bpy.context.object; o.name = nom; o.scale = ech
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o


def _fonce(h, k=0.6): return tuple(c * k for c in hexc(h))


def _police(px):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(ICI, '..', 'studio3d', 'fonts', 'Montserrat-Black.ttf'), px)


def _mat_im(nom, im, emission=0.0, rough=0.8):
    chemin = os.path.join('/tmp', nom + '.png'); im.save(chemin)
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(chemin, check_existing=False)
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    try: b.inputs['Specular IOR Level'].default_value = 0.1
    except Exception: pass
    if emission: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emission
    return m


def _im_texte(lignes, taille=(600, 800), fond='#f4efe4', bord=None):
    """Image texte centrée : lignes = [(texte, px, couleur), ...] (une ligne vide réserve de la place pour un dessin)."""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', taille, fond); d = ImageDraw.Draw(im)
    if bord: d.rectangle((14, 14, taille[0] - 15, taille[1] - 15), outline=bord, width=10)
    y = (taille[1] - (sum(px + 14 for _, px, _ in lignes) - 14)) / 2 - 8
    for t, px, col in lignes:
        if t:
            f = _police(px); w = d.textlength(t, font=f); d.text(((taille[0] - w) / 2, y), t, fill=col, font=f)
        y += px + 14
    return im, d


def _coeur_pts(cx, cy, s, n=60):
    return [(cx + 16 * math.sin(a) ** 3 * s / 17, cy - (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * s / 17) for a in [2 * math.pi * k / n for k in range(n)]]


def _corde(p0, p1, fleche, n):
    p0, p1 = Vector(p0), Vector(p1)
    return [p0.lerp(p1, k / n) - Vector((0, 0, fleche * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]


def _fil(nom, pts, r=0.03, couleur='#5a5a5a', parent=None):
    c = bpy.data.curves.new(nom, 'CURVE'); c.dimensions = '3D'; sp = c.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts): q.co = (p[0], p[1], p[2], 1)
    c.bevel_depth = r; c.bevel_resolution = 1; c.materials.append(mat('fil_' + couleur, hexc(couleur), 0.6))
    o = bpy.data.objects.new(nom, c); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
    if parent: o.parent = parent
    return o


# ------------------------------------------------------------------ décor de rue
def fanions(nom, p0, p1, fleche=1.4, n=16, larg=0.95, haut=1.2, couleurs=FANIONS):
    """Ribambelle de fanions triangulaires sur une corde qui pend entre p0 et p1."""
    pts = _corde(p0, p1, fleche, n * 2); _fil(nom + '_fil', pts)
    d = Vector(p1) - Vector(p0); u = Vector((d.x, d.y, 0)).normalized(); par = {}
    for k in range(n):
        c = pts[2 * k + 1]; col = couleurs[k % len(couleurs)]; vs, fs = par.setdefault(col, ([], []))
        i = len(vs); vs += [c - u * larg / 2, c + u * larg / 2, c - Vector((0, 0, haut))]; fs.append((i, i + 1, i + 2))
    for col, (vs, fs) in par.items(): _maillage(f'{nom}_{col}', vs, fs, mat('fanion2_' + col, hexc(col), 0.75), ombre=False)


def guirlande_lumineuse(nom, p0, p1, fleche=1.0, n=12, r=0.17, force=6.0):
    """Guirlande d'ampoules chaudes (allumées : elles brillent au crépuscule et restent jolies de jour)."""
    pts = _corde(p0, p1, fleche, n + 1); _fil(nom + '_fil', pts, 0.025, '#2a2a30')
    m = mat(f'ampoule_fete_{force}', hexc('#ffe7b0'), 0.3, emission=(hexc('#ffc56a'), force))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(0, 0, 0)); src = bpy.context.object; me = src.data; me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    bpy.data.objects.remove(src, do_unlink=True)
    for k in range(1, n + 1):
        o = bpy.data.objects.new(f'{nom}_a{k}', me); bpy.context.scene.collection.objects.link(o); o.location = pts[k] - Vector((0, 0, r * 1.2)); o.visible_shadow = False


def mat_fete(nom, x, y, h=13.0):
    """Mât de fête (vert sombre, boule dorée) pour accrocher les fanions autour de la place."""
    vert = mat('reverbere_#1f4f47', hexc('#1f4f47'), 0.35, 0.3, spec=0.6); or_ = mat('reverbere_or', hexc('#d9a441'), 0.28, 1.0)
    cylindre(nom + '_socle', 0.5, 0.5, (x, y, 0.25), vert, 14, r2=0.32); cylindre(nom + '_fut', 0.16, h, (x, y, h / 2), vert, 10, r2=0.11)
    _sphere(nom + '_boule', 0.26, (x, y, h + 0.2), or_, seg=12)


def pigeon(nom, pos, cap=0, t=1.0, couleur='#8d95a4'):
    """Pigeon façon jouet (regarde vers +Y local)."""
    R = _vide(nom, pos, cap); gris = mat('pigeon_' + couleur, hexc(couleur), 0.7); fonce = mat('pigeon_fonce', hexc('#5d6472'), 0.7)
    bec = mat('pigeon_bec', hexc('#e79a3c'), 0.5); noir = mat('pigeon_oeil', hexc('#16161a'), 0.3); cou = mat('pigeon_cou', hexc('#6d9c92'), 0.45)
    _sphere(nom + '_corps', 0.34 * t, (0, 0, 0.46 * t), gris, (0.85, 1.35, 0.95), R)
    _sphere(nom + '_poitrine', 0.27 * t, (0, 0.22 * t, 0.54 * t), cou, (0.9, 0.9, 1.0), R)
    _sphere(nom + '_tete', 0.19 * t, (0, 0.36 * t, 0.86 * t), gris, parent=R)
    cylindre(nom + '_bec', 0.055 * t, 0.16 * t, (0, 0.57 * t, 0.84 * t), bec, 8, rot=(math.radians(-90), 0, 0), r2=0.005, parent=R)
    for s in (-1, 1):
        _sphere(nom + f'_oeil{s}', 0.035 * t, (s * 0.15 * t, 0.44 * t, 0.9 * t), noir, parent=R, seg=8)
        _sphere(nom + f'_aile{s}', 0.3 * t, (s * 0.24 * t, -0.08 * t, 0.5 * t), fonce, (0.3, 1.25, 0.7), R)
        cylindre(nom + f'_patte{s}', 0.022 * t, 0.2 * t, (s * 0.1 * t, 0.02 * t, 0.1 * t), bec, 6, parent=R)
    boite(nom + '_queue', (0.3 * t, 0.5 * t, 0.06 * t), (0, -0.56 * t, 0.42 * t), fonce, rot=(math.radians(12), 0, 0), biseau=0.02 * t, parent=R)
    return R


def feuilles_sol(nom, zone, n=80, graine=3, z=0.25, t=0.6):
    """Feuilles d'automne posées sur les pavés (zone = x0, y0, x1, y1)."""
    rnd = random.Random(graine); par = {}
    for k in range(n):
        col = FEUILLES[k % 5]; vs, fs = par.setdefault(col, ([], []))
        x, y = rnd.uniform(zone[0], zone[2]), rnd.uniform(zone[1], zone[3]); a = rnd.uniform(0, 6.28); s = t * rnd.uniform(0.7, 1.3); i = len(vs); dz = rnd.uniform(0, 0.04)
        for lx, ly, lz in ((0, -0.5, 0), (0.24, 0, 0.07), (0, 0.5, 0.02), (-0.24, 0, 0.07)):
            vs.append((x + (lx * math.cos(a) - ly * math.sin(a)) * s, y + (lx * math.sin(a) + ly * math.cos(a)) * s, z + lz * s + dz))
        fs += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
    for col, (vs, fs) in par.items(): _maillage(f'{nom}_{col}', vs, fs, mat('feuille_' + col, hexc(col), 0.7), ombre=False)


def ballons(nom, pos, couleurs=('#e2574c', '#f2c230', '#3f8fc4'), h=3.6, graine=1):
    """Bouquet de ballons attachés en pos (ils flottent au-dessus, au bout de leur ficelle)."""
    rnd = random.Random(graine); R = _vide(nom, pos)
    for k, c in enumerate(couleurs):
        a = 2 * math.pi * k / len(couleurs) + rnd.uniform(-0.3, 0.3); d = rnd.uniform(0.6, 1.0); p = Vector((math.cos(a) * d, math.sin(a) * d, h + rnd.uniform(-0.5, 0.5)))
        m = mat('ballon_' + c, hexc(c), 0.22, spec=0.6)
        _sphere(f'{nom}_b{k}', 0.62, p, m, (1, 1, 1.18), R, 20)
        cylindre(f'{nom}_n{k}', 0.1, 0.16, p - Vector((0, 0, 0.78)), m, 8, r2=0.03, parent=R)
        _fil(f'{nom}_f{k}', [Vector((0, 0, 0)), p - Vector((0, 0, 0.84))], 0.012, '#e8e4dc', R)
    return R


def pot_buis(nom, pos, t=1.0, boules=2):
    """Buis taillé en boules dans un pot de terre cuite (de chaque côté de la porte)."""
    R = _vide(nom, pos); terre = mat('pot_terre', hexc('#c0703f'), 0.8, grain=0.04); vert = mat('buis', hexc('#4f8f3e'), 0.9, grain=0.1, noise_scale=6)
    cylindre(nom + '_pot', 0.55 * t, 1.0 * t, (0, 0, 0.5 * t), terre, 16, r2=0.75 * t, parent=R)
    cylindre(nom + '_bord', 0.8 * t, 0.16 * t, (0, 0, 1.0 * t), terre, 16, parent=R)
    cylindre(nom + '_tronc', 0.08 * t, 1.0 * t, (0, 0, 1.5 * t), mat('tronc', hexc('#6a4a34'), 0.85), 8, parent=R)
    _sphere(nom + '_b0', 0.85 * t, (0, 0, 2.3 * t), vert, parent=R)
    if boules > 1: _sphere(nom + '_b1', 0.6 * t, (0, 0, 3.45 * t), vert, parent=R)
    return R


def affiche(nom, im, pos, cap=180, larg=2.2, cadre=None, emission=0.0):
    """Affiche / tableau plat (image PIL) ; face visible vers +Y local (cap 180 = regarde vers -Y). pos = centre."""
    R = _vide(nom, pos, cap); h = larg * im.size[1] / im.size[0]
    if cadre: boite(nom + '_cadre', (larg + 0.24, 0.12, h + 0.24), (0, 0, 0), mat('aff_cadre_' + cadre, hexc(cadre), 0.6), parent=R, biseau=0.04)
    boite(nom + '_face', (larg, 0.05, h), (0, 0.06, 0), _mat_im(nom + '_img', im, emission), parent=R)
    return R


def _im_lanterne(d, cx, cy, s=1.0):
    d.rectangle((cx - 52 * s, cy - 62 * s, cx + 52 * s, cy + 78 * s), fill='#ffd76a', outline='#e0a52e', width=int(12 * s))
    d.polygon([(cx - 74 * s, cy - 62 * s), (cx, cy - 122 * s), (cx + 74 * s, cy - 62 * s)], fill='#e0a52e'); d.rectangle((cx - 66 * s, cy + 78 * s, cx + 66 * s, cy + 98 * s), fill='#e0a52e')


def _im_fete():
    im, d = _im_texte([('FÊTE DES', 84, '#fff3da'), ('LANTERNES', 84, '#ffd76a'), ('', 290, '#000'), ('SAMEDI SOIR', 58, '#fff3da')], (600, 840), '#24457a', '#ffd76a')
    cx, cy = 300, 470; d.ellipse((cx - 140, cy - 140, cx + 140, cy + 140), fill='#3a5c9a'); _im_lanterne(d, cx, cy + 10); return im


def _im_rentree():
    return _im_texte([("C'EST LA", 70, '#3a2f25'), ('RENTRÉE !', 100, '#d8382c'), ('', 50, '#000'), ('BIENVENUE', 66, '#24457a'), ('AUX NOUVEAUX', 56, '#24457a')], (600, 760), '#fff3da', '#d8382c')[0]


def _im_dessin():
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (700, 500), '#fff8e8'); d = ImageDraw.Draw(im)
    d.rectangle((0, 380, 700, 500), fill='#bfe3a8'); d.ellipse((540, 40, 650, 150), fill='#f2b90f')
    d.rectangle((70, 210, 250, 380), fill='#e2574c'); d.polygon([(50, 210), (160, 110), (270, 210)], fill='#8a4a2f'); d.rectangle((140, 300, 185, 380), fill='#3f8fc4')
    _im_lanterne(d, 400, 270, 0.9); d.polygon(_coeur_pts(560, 300, 44), fill='#e0352b')
    return im


def _im_liege():
    """Tableau de liège de l'école : dessins d'enfants épinglés."""
    from PIL import Image, ImageDraw
    rnd = random.Random(7); W, H = 900, 620; im = Image.new('RGB', (W, H), '#b98a57'); d = ImageDraw.Draw(im)
    for _ in range(1400): d.point((rnd.randrange(W), rnd.randrange(H)), fill=rnd.choice(['#a87a4a', '#c79a66', '#9c6f42']))
    papiers = [((40, 50, 300, 290), '#fff8e8', 'soleil'), ((330, 40, 590, 250), '#dff0ff', 'maison'), ((620, 60, 860, 300), '#ffe6ee', 'coeur'),
               ((60, 330, 330, 580), '#eaf7e2', 'lanterne'), ((370, 290, 600, 570), '#fff3c8', 'texte'), ((640, 340, 860, 570), '#f1e9ff', 'bonhomme')]
    for (x0, y0, x1, y1), col, motif in papiers:
        d.rectangle((x0, y0, x1, y1), fill=col, outline='#d8cdb8', width=3); cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        if motif == 'soleil':
            d.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), fill='#f2b90f')
            for k in range(8):
                a = k * math.pi / 4; d.line((cx + math.cos(a) * 66, cy + math.sin(a) * 66, cx + math.cos(a) * 96, cy + math.sin(a) * 96), fill='#f2b90f', width=10)
        elif motif == 'maison':
            d.rectangle((cx - 60, cy - 10, cx + 60, cy + 70), fill='#e2574c'); d.polygon([(cx - 80, cy - 10), (cx, cy - 80), (cx + 80, cy - 10)], fill='#8a4a2f'); d.rectangle((cx - 16, cy + 26, cx + 16, cy + 70), fill='#3f8fc4')
        elif motif == 'coeur': d.polygon(_coeur_pts(cx, cy, 75), fill='#e0352b')
        elif motif == 'lanterne': _im_lanterne(d, cx, cy + 10, 0.8)
        elif motif == 'texte':
            f = _police(40)
            for k, tx in enumerate(('FÊTE', 'DES', 'LANTERNES')):
                w = d.textlength(tx, font=f); d.text((cx - w / 2, y0 + 56 + k * 58), tx, fill='#24457a', font=f)
        else:
            d.ellipse((cx - 28, cy - 80, cx + 28, cy - 24), outline='#3a2f25', width=8); d.line((cx, cy - 24, cx, cy + 40), fill='#3a2f25', width=8); d.line((cx - 44, cy, cx + 44, cy), fill='#3a2f25', width=8)
            d.line((cx, cy + 40, cx - 34, cy + 90), fill='#3a2f25', width=8); d.line((cx, cy + 40, cx + 34, cy + 90), fill='#3a2f25', width=8)
        d.ellipse((cx - 10, y0 + 6, cx + 10, y0 + 26), fill=rnd.choice(['#e0352b', '#3f8fc4', '#57a773']))
    return im


def ardoise(nom, pos, cap, lignes):
    """Ardoise de trottoir en A (texte à la craie sur la face +Y locale)."""
    R = _vide(nom, pos, cap); bois = mat('ardoise_bois', hexc('#b9814f'), 0.5, grain=0.07); im, _ = _im_texte(lignes, (500, 700), '#2f4a3f')
    for s in (-1, 1):
        A = _vide(nom + f'_p{s}', (0, s * 0.5, 0), parent=R); A.rotation_euler = (math.radians(s * 14), 0, 0)
        boite(nom + f'_cadre{s}', (1.9, 0.12, 2.9), (0, 0, 1.45), bois, parent=A, biseau=0.04)
        boite(nom + f'_face{s}', (1.6, 0.05, 2.3), (0, s * 0.07, 1.55), _mat_im(nom + '_img', im) if s == 1 else mat('ardoise_dos', hexc('#2f4a3f'), 0.8), parent=A)
    return R


def boite_lettres(nom, pos, cap=180):
    R = _vide(nom, pos, cap); j = mat('bal_jaune', hexc('#f2b90f'), 0.35, spec=0.5)
    boite(nom + '_corps', (1.6, 0.8, 2.0), (0, 0.4, 0), j, parent=R, biseau=0.1)
    boite(nom + '_toit', (1.8, 0.95, 0.22), (0, 0.42, 1.08), mat('bal_bleu', hexc('#24457a'), 0.4), parent=R, biseau=0.06)
    boite(nom + '_fente', (1.1, 0.04, 0.14), (0, 0.81, 0.45), mat('bal_noir', hexc('#1a1a1e'), 0.5), parent=R)
    im, _ = _im_texte([('LETTRES', 120, '#24457a')], (600, 200), '#f2b90f'); boite(nom + '_txt', (1.2, 0.03, 0.4), (0, 0.815, -0.25), _mat_im(nom + '_img', im), parent=R)
    return R


def _sac(nom, couleur, parent=None, pos=(0, 0, 0), rot=(0, 0, 0), t=1.0):
    """Cartable : coque arrondie, rabat, poche, boucle dorée, poignée. Le dos du sac (côté porteur) est à +Y local."""
    S = _vide(nom, pos, parent=parent); S.rotation_euler = rot; S.scale = (t, t, t)
    m = mat('sac_' + couleur, hexc(couleur), 0.7, grain=0.05, noise_scale=4); f = mat('sac_f_' + couleur, _fonce(couleur, 0.62), 0.7); or_ = mat('reverbere_or', hexc('#d9a441'), 0.28, 1.0)
    boite(nom + '_corps', (1.5, 0.7, 1.55), (0, 0, 0), m, parent=S, biseau=0.14)
    boite(nom + '_rabat', (1.56, 0.76, 0.62), (0, -0.02, 0.5), f, parent=S, biseau=0.12)
    boite(nom + '_poche', (1.0, 0.16, 0.56), (0, -0.4, -0.38), f, parent=S, biseau=0.06)
    boite(nom + '_boucle', (0.24, 0.08, 0.2), (0, -0.41, 0.24), or_, parent=S, biseau=0.02)
    boite(nom + '_poignee', (0.5, 0.12, 0.14), (0, 0.1, 0.84), f, parent=S, biseau=0.04)
    return S


def cartable(Pj, couleur):
    """Cartable sur le dos d'un perso (le torse R6 fait 2 x 1 x 2 ; le perso regarde vers +Y, le sac est donc à -Y)."""
    return _sac(Pj['nom'] + '_cartable', couleur, Pj['parts']['Torso'], (0, -0.9, -0.22))


def ballon_jeu(nom, pos, r=0.55):
    R = _vide(nom, pos); _sphere(nom + '_b', r, (0, 0, r), mat('ballon_jeu', hexc('#e2574c'), 0.35, spec=0.5), parent=R, seg=20)
    _sphere(nom + '_bande', r * 1.005, (0, 0, r), mat('ballon_jeu_b', hexc('#f8f1e1'), 0.35, spec=0.5), (1, 1, 0.26), R, 20)
    return R


def peluche(nom, pos, cap=0, t=1.0, couleur='#b07a4a'):
    """Ours en peluche assis (regarde vers +Y local)."""
    R = _vide(nom, pos, cap); m = mat('peluche_' + couleur, hexc(couleur), 0.95, grain=0.12, noise_scale=8); clair = mat('peluche_clair', hexc('#e8cfa6'), 0.95); noir = mat('pigeon_oeil', hexc('#16161a'), 0.3)
    _sphere(nom + '_corps', 0.5 * t, (0, 0, 0.5 * t), m, (1, 0.9, 1.1), R)
    _sphere(nom + '_ventre', 0.32 * t, (0, 0.28 * t, 0.48 * t), clair, (1, 0.6, 1.1), R)
    _sphere(nom + '_tete', 0.42 * t, (0, 0.05 * t, 1.22 * t), m, parent=R)
    _sphere(nom + '_museau', 0.18 * t, (0, 0.4 * t, 1.14 * t), clair, (1, 0.8, 0.8), R)
    _sphere(nom + '_nez', 0.06 * t, (0, 0.54 * t, 1.19 * t), noir, parent=R, seg=8)
    for s in (-1, 1):
        _sphere(nom + f'_or{s}', 0.16 * t, (s * 0.32 * t, 0, 1.58 * t), m, (1, 0.6, 1), R)
        _sphere(nom + f'_oeil{s}', 0.05 * t, (s * 0.16 * t, 0.39 * t, 1.32 * t), noir, parent=R, seg=8)
        _sphere(nom + f'_bras{s}', 0.2 * t, (s * 0.5 * t, 0.12 * t, 0.7 * t), m, (0.8, 0.9, 1.5), R)
        _sphere(nom + f'_jambe{s}', 0.22 * t, (s * 0.3 * t, 0.42 * t, 0.2 * t), m, (0.9, 1.5, 0.9), R)
    return R


def reveil(nom, pos, cap=180, texte='21:00', t=1.0):
    """Réveil rouge à cloches, chiffres lumineux (face vers +Y local)."""
    R = _vide(nom, pos, cap); rouge = mat('reveil_rouge', hexc('#d8453a'), 0.35, spec=0.6); laiton = mat('laiton', hexc('#d8a640'), 0.25, metal=1.0)
    boite(nom + '_corps', (1.1 * t, 0.5 * t, 0.75 * t), (0, 0, 0.45 * t), rouge, parent=R, biseau=0.12 * t)
    im, _ = _im_texte([(texte, 190, '#ffd76a')], (520, 300), '#1b1d26'); boite(nom + '_ecran', (0.86 * t, 0.04 * t, 0.5 * t), (0, 0.25 * t, 0.46 * t), _mat_im(nom + '_img', im, emission=2.2), parent=R)
    for s in (-1, 1):
        _sphere(nom + f'_cloche{s}', 0.16 * t, (s * 0.3 * t, 0, 0.9 * t), laiton, (1, 1, 0.7), R, 12); cylindre(nom + f'_pied{s}', 0.04 * t, 0.12 * t, (s * 0.35 * t, 0, 0.05 * t), laiton, 8, parent=R)
    return R


# ------------------------------------------------------------------ habillage des lieux
def habiller_place():
    """Tout ce qui rend la place vivante : affiches et tableau sur le mur de l'école, buis, ardoise, cartables, ballon, pigeons,
    feuilles d'automne, ballons aux réverbères, fanions autour de la place, guirlandes lumineuses sur la façade et sous l'auvent."""
    yw = 6.16
    affiche('aff_fete', _im_fete(), (-8.15, yw, 6.2), larg=1.6, cadre='#3a2a1a'); affiche('aff_rentree', _im_rentree(), (8.15, yw, 6.2), larg=1.6, cadre='#3a2a1a')
    affiche('aff_liege', _im_liege(), (16.5, yw, 6.6), larg=2.7, cadre='#8a5a34'); boite_lettres('bal', (25.4, 6.3, 5.6))
    for s in (-1, 1): pot_buis(f'buis{s}', (s * 5.3, 5.0, 0.5), 0.8)
    ardoise('ardoise', (-8.4, 2.6, 0.2), 168, [('BIENVENUE', 76, '#fff8e0'), ("À L'ÉCOLE", 70, '#ffd76a'), ('DE', 50, '#fff8e0'), ('BRUMEVILLE', 62, '#fff8e0')])
    _sac('sac_pose1', '#d8453a', None, (7.1, 5.3, 1.0), (math.radians(-8), 0, math.radians(190))); _sac('sac_pose2', '#3f8fc4', None, (8.9, 5.2, 1.0), (math.radians(-10), 0, math.radians(165)))
    _sac('sac_pose3', '#f2c230', None, (8.0, 4.0, 0.62), (math.radians(-90), 0, math.radians(200)))
    ballon_jeu('ballon', (10.6, 2.0, 0.2))
    for k, (x, y, c) in enumerate(((-11.4, 2.4, 120), (-10.3, 1.5, 245), (4.2, 3.6, 200), (13.2, 0.6, 150))): pigeon(f'pigeon_sol{k}', (x, y, 0.22 if k != 2 else 0.5), c, 1.0 if k % 2 else 0.9)
    for k, (x, c) in enumerate(((-3.2, 185), (-2.1, 150), (10.4, 200), (-12.5, 170))): pigeon(f'pigeon_toit{k}', (x, 6.25, 17.72), c, 0.95)
    feuilles_sol('feuilles_place', (-30, -46, 30, 4), n=120, graine=3); feuilles_sol('feuilles_mur', (-26, 1.5, 26, 5.6), n=34, graine=8)
    LG, LD = (-22.44, -4.42, 12.35), (22.44, -4.42, 12.35)
    for s, L in ((-1, LG), (1, LD)):
        ballons(f'ballons{s}', (L[0] - s * 0.25, L[1], 7.4), graine=5 + s, couleurs=('#e2574c', '#f2c230', '#3f8fc4') if s < 0 else ('#57a773', '#e58cb0', '#f2c230'))
        mat_fete(f'mat_fete{s}', s * 21.5, -46.0)
        fanions(f'fan_cote{s}', L, (s * 21.5, -46.0, 13.0), fleche=2.2, n=30)
        guirlande_lumineuse(f'guir_diag{s}', (s * 7.6, 5.75, 17.3), L, fleche=1.6, n=14)
    fanions('fan_fond', (-21.5, -46.0, 13.0), (21.5, -46.0, 13.0), fleche=2.4, n=32)
    guirlande_lumineuse('guir_auvent', (-6.9, 2.08, 12.8), (6.9, 2.08, 12.8), fleche=0.5, n=13, r=0.19)   # sous les festons de l'auvent, d'une hampe à l'autre
    for k, (a, b) in enumerate(((-21.0, -12.0), (-12.0, -3.4), (3.4, 12.0), (12.0, 21.0))):
        guirlande_lumineuse(f'guir_facade{k}', (a, 6.5, 19.0), (b, 6.5, 19.0), fleche=0.9, n=8)


def habiller_grenier():
    """Chambre de Lou : ours en peluche sur l'oreiller, réveil sur la table de nuit, dessin encadré au-dessus du lit."""
    bx, Y1 = -1.55 * M, 2.6 * M
    o = peluche('gr_peluche', (bx + 1.32, 6.35, 2.9), 0, 0.85); o.rotation_euler = (math.radians(70), 0, math.radians(180))
    reveil('gr_reveil', (bx + 0.98 * M + 0.62, Y1 - 0.6 - 0.3 * M - 0.42, 0.62 * M), 192, '21:00', 0.72)
    affiche('gr_dessin', _im_dessin(), (bx - 0.2, Y1 - 0.42, 5.15), larg=1.5, cadre='#b98a5a', emission=0.25)


# ------------------------------------------------------------------ effets par plan
def _plaque(nom, larg, haut, r, ep, m, parent, y=0.0, n=7):
    """Plaque à coins arrondis (face vers -Y local), centrée."""
    r = min(r, larg / 2 - 0.001, haut / 2 - 0.001); pts = []
    for cx, cz, a0 in ((larg / 2 - r, haut / 2 - r, 0), (-(larg / 2 - r), haut / 2 - r, 90), (-(larg / 2 - r), -(haut / 2 - r), 180), (larg / 2 - r, -(haut / 2 - r), 270)):
        for k in range(n + 1):
            an = math.radians(a0 + 90 * k / n); pts.append((cx + r * math.cos(an), cz + r * math.sin(an)))
    N = len(pts); vs = [(0, y - ep / 2, 0), (0, y + ep / 2, 0)] + [(x, y - ep / 2, z) for x, z in pts] + [(x, y + ep / 2, z) for x, z in pts]; fs = []
    for k in range(N):
        j = (k + 1) % N; fs += [(0, 2 + j, 2 + k), (1, 2 + N + k, 2 + N + j), (2 + k, 2 + j, 2 + N + j, 2 + N + k)]
    return _maillage(nom, vs, fs, m, parent=parent, ombre=False)


def bulle_parole(nom, texte, pos, larg=2.6, queue=1, couleur='#2a2a33', px=150, emission=0.4):
    """Bulle de parole blanche très arrondie, fin liseré sombre, pointe vers le bas (queue = -1 : pointe à gauche vue de face, +1 : à droite).
    Face vers -Y local ; pos = centre de la bulle ; larg = largeur de la bulle (un texte court donne une bulle au moins 1,7 fois plus large que haute).
    emission : 0.4 de jour ; 0.1 au crépuscule, sinon le halo délave le texte."""
    from PIL import Image, ImageDraw
    R = _vide(nom, pos); f = _police(px); d0 = ImageDraw.Draw(Image.new('RGB', (10, 10))); bb = d0.textbbox((0, 0), texte, font=f)
    H = px + 150; W = max((bb[2] - bb[0]) + 190, int(1.7 * H)); im = Image.new('RGB', (W, H), '#ffffff'); d = ImageDraw.Draw(im)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], (H - (bb[3] - bb[1])) / 2 - bb[1]), texte, fill=couleur, font=f)
    h = larg * H / W; blanc = mat(f'bulle_parole_blanc_{emission}', hexc('#ffffff'), 0.6, emission=(hexc('#ffffff'), emission)); noir = mat('bulle_parole_bord', hexc('#2a2a33'), 0.6)
    b = 0.07 + 0.02 * larg; r = h * 0.46
    _plaque(nom + '_bord', larg + 2 * b, h + 2 * b, r + b, 0.08, noir, R, y=0.07)
    _plaque(nom + '_fond', larg, h, r, 0.12, blanc, R, y=0.0)
    boite(nom + '_face', (larg - 1.1 * r, 0.03, h * 0.72), (0, -0.07, 0), _mat_im(nom + '_img', im.crop((int(W * 0.55 * r / larg), int(H * 0.14), W - int(W * 0.55 * r / larg), int(H * 0.86))), emission=emission), parent=R)
    x = queue * larg * 0.2; z = -h / 2; q = 0.16 * larg ** 0.5
    for nomp, m, e, y in (('_pointe', blanc, 0.0, 0.0), ('_pointe_bord', noir, b * 1.25, 0.07)):
        vs = [(x - 1.6 * q - e, y - 0.05, z + 0.06 + 0.5 * q), (x + 1.6 * q + e, y - 0.05, z + 0.06 + 0.5 * q), (x + queue * 2.0 * q, y - 0.05, z - 3.2 * q - e * 1.7),
              (x - 1.6 * q - e, y + 0.05, z + 0.06 + 0.5 * q), (x + 1.6 * q + e, y + 0.05, z + 0.06 + 0.5 * q), (x + queue * 2.0 * q, y + 0.05, z - 3.2 * q - e * 1.7)]
        _maillage(nom + nomp, vs, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], m, parent=R, ombre=False)
    return R


def croix(nom, pos, t=1.0, couleur='#e0352b'):
    """Croix rouge à liseré blanc (« ça ne marche pas »), face vers -Y local."""
    R = _vide(nom, pos); m = mat('croix_' + couleur, hexc(couleur), 0.4, emission=(hexc(couleur), 0.9)); b = mat('croix_blanc', hexc('#ffffff'), 0.5, emission=(hexc('#ffffff'), 0.5))
    for s in (-1, 1):
        boite(nom + f'_b{s}', (1.5 * t, 0.2 * t, 0.36 * t), (0, 0, 0), m, rot=(0, math.radians(45 * s), 0), parent=R, biseau=0.07 * t)
        boite(nom + f'_c{s}', (1.74 * t, 0.12 * t, 0.58 * t), (0, 0.07 * t, 0), b, rot=(0, math.radians(45 * s), 0), parent=R, biseau=0.09 * t)
    return R


def eclat(nom, pos, t=1.0):
    """Étoile à 4 branches (un « ting » lumineux), face vers -Y local."""
    R, r = 0.9 * t, 0.17 * t; vs = [(0, 0, 0)]
    for k in range(8):
        a = k * math.pi / 4; rr = R if k % 2 == 0 else r; vs.append((math.sin(a) * rr, 0, math.cos(a) * rr))
    o = _maillage(nom, vs, [(0, 1 + k, 1 + (k + 1) % 8) for k in range(8)], mat('eclat', hexc('#fff6cf'), 0.4, emission=(hexc('#ffe9a0'), 12.0)), ombre=False)
    o.location = pos; return o


def _coeur_mesh(nom, n=28, ep=0.14):
    pts = [(16 * math.sin(a) ** 3 / 34, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a) + 2.5) / 34) for a in [2 * math.pi * k / n for k in range(n)]]
    vs = [(0, -ep / 2, 0), (0, ep / 2, 0)] + [(x, -ep / 2, z) for x, z in pts] + [(x, ep / 2, z) for x, z in pts]; fs = []
    for k in range(n):
        j = (k + 1) % n; fs += [(0, 2 + j, 2 + k), (1, 2 + n + k, 2 + n + j), (2 + k, 2 + j, 2 + n + j, 2 + n + k)]
    me = bpy.data.meshes.new(nom); me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons: p.use_smooth = False
    return me


def particules(nom, forme, centre, dims=(1.6, 0.6, 3.5), n=8, taille=0.5, graine=1, depart=0.0):
    """Petits objets qui volent : forme = 'coeur' (ils sortent d'un point et montent, après `depart` secondes de plan),
    'confetti' ou 'feuille' (ils tombent en tournoyant dans une boîte dims = largeur, profondeur, hauteur posée sur `centre`)."""
    rnd = random.Random(graine); R = _vide(nom, centre); pts = []
    if forme == 'coeur':
        me = _coeur_mesh(nom + '_m'); me.materials.append(mat('coeur_rose', hexc('#ff4f7a'), 0.4, emission=(hexc('#ff3d6e'), 2.4))); meshes = [me]
    elif forme == 'confetti':
        meshes = []
        for c in CONFETTIS:
            me = bpy.data.meshes.new(nom + '_m' + c); me.from_pydata([(-0.5, 0, -0.3), (0.5, 0, -0.3), (0.5, 0, 0.3), (-0.5, 0, 0.3)], [], [(0, 1, 2, 3)]); me.update()
            me.materials.append(mat('confetti_' + c, hexc(c), 0.5, emission=(hexc(c), 0.4))); meshes.append(me)
    else:
        meshes = []
        for c in FEUILLES:
            me = bpy.data.meshes.new(nom + '_m' + c)   # feuille pointue pliée le long de la nervure, avec sa queue
            me.from_pydata([(0, 0.5, 0), (0.2, 0.26, 0.06), (0.27, 0, 0.081), (0.2, -0.26, 0.06), (0, -0.42, 0), (-0.2, -0.26, 0.06), (-0.27, 0, 0.081), (-0.2, 0.26, 0.06),
                            (0.018, -0.64, 0), (-0.018, -0.64, 0), (0.018, -0.42, 0), (-0.018, -0.42, 0)], [], [(0, 1, 2, 3, 4), (0, 4, 5, 6, 7), (10, 8, 9, 11)]); me.update()
            me.materials.append(mat('feuille_' + c, hexc(c), 0.7)); meshes.append(me)
    for k in range(n):
        o = bpy.data.objects.new(f'{nom}_{k}', meshes[k % len(meshes)]); bpy.context.scene.collection.objects.link(o); o.parent = R; o.visible_shadow = False
        pts.append(dict(o=o, x=rnd.uniform(-0.5, 0.5) * dims[0], y=rnd.uniform(-0.5, 0.5) * dims[1], z0=(k + rnd.uniform(0, 0.6)) / n, ph=rnd.uniform(0, 6.28), v=rnd.uniform(0.8, 1.2), s=taille * rnd.uniform(0.75, 1.25)))
    L = dict(root=R, pts=pts, h=dims[2], forme=forme, depart=depart); animer_particules(L, 0.0, 0.0); return L


def animer_particules(L, t, t0=0.0):
    """t = temps de l'épisode (s), t0 = début du plan."""
    h = L['h']; forme = L['forme']; vit = {'coeur': 2.3, 'confetti': 2.8, 'feuille': 1.25}[forme]
    for p in L['pts']:
        o = p['o']
        if forme == 'coeur':
            d = (t - t0 - L['depart']) * vit * p['v'] - p['z0'] * h          # chaque cœur sort de la source l'un après l'autre
            if d < 0: o.scale = (0, 0, 0); continue
            z = d % h; k = p['s'] * min(1.0, z / (0.16 * h)) * (1.0 if z < 0.72 * h else max(0.0, (h - z) / (0.28 * h)))
            o.location = (p['x'] * (0.25 + 0.75 * z / h) + 0.16 * math.sin(t * 3.0 + p['ph']), p['y'], z); o.scale = (k, k, k); o.rotation_euler = (0, 0.3 * math.sin(t * 2.4 + p['ph']), 0)
        else:
            z = h - ((t * vit * p['v'] + p['z0'] * h) % h); k = p['s']; w = 5.0 if forme == 'confetti' else 1.7
            o.location = (p['x'] + 0.5 * math.sin(t * 1.4 + p['ph']), p['y'] + 0.4 * math.cos(t * 1.1 + p['ph'] * 1.3), z); o.scale = (k, k, k)
            o.rotation_euler = (t * w * p['v'] + p['ph'], t * w * 0.7 + p['ph'] * 2, p['ph'])


def onde(nom, pos):
    """Anneau de lumière posé au sol (rayon 1, à agrandir par l'échelle) : l'onde qui part des pieds quand la lanterne s'embrase."""
    n = 72; vs = []; fs = []
    for k in range(n):
        a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a); vs += [(c * 0.88, s * 0.88, 0), (c, s, 0)]; j = (k + 1) % n; fs.append((2 * k, 2 * k + 1, 2 * j + 1, 2 * j))
    m = bpy.data.materials.new(nom + '_m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, 0.85, 0.5, 1)
    b.inputs['Emission Color'].default_value = (1.0, 0.76, 0.34, 1); b.inputs['Emission Strength'].default_value = 0.0
    o = _maillage(nom, vs, fs, m, ombre=False); o.location = pos; o.scale = (0, 0, 0); return o


def animer_onde(o, f, v):
    f0, f1, rmax, force = v; g = (f - f0) / max(1e-6, f1 - f0)
    if g < 0 or g > 1: o.scale = (0, 0, 0); return
    r = rmax * (0.1 + 0.9 * (1 - (1 - g) ** 2)); o.scale = (r, r, 1)
    o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = force * (1 - g) ** 1.4


def enveloppe(nom, pos, t=1.0):
    """Enveloppe crème scellée d'un cœur rouge (« envoie cette vidéo »), face vers -Y local."""
    from PIL import Image, ImageDraw
    W, H = 600, 400; im = Image.new('RGB', (W, H), '#fff4dc'); d = ImageDraw.Draw(im)
    d.line((0, 0, W // 2, int(H * 0.56), W, 0), fill='#d2b98a', width=12); d.line((0, H, int(W * 0.37), int(H * 0.41)), fill='#e2cfa6', width=8); d.line((W, H, int(W * 0.63), int(H * 0.41)), fill='#e2cfa6', width=8)
    d.rectangle((0, 0, W - 1, H - 1), outline='#d2b98a', width=10); d.polygon(_coeur_pts(W // 2, int(H * 0.56), 64), fill='#e0352b')
    R = _vide(nom, pos); larg = 1.9 * t; h = larg * H / W
    boite(nom + '_dos', (larg + 0.12 * t, 0.1 * t, h + 0.12 * t), (0, 0.04 * t, 0), mat('env_bord', hexc('#e9d9b8'), 0.6, emission=(hexc('#e9d9b8'), 0.3)), parent=R, biseau=0.05 * t)
    boite(nom + '_face', (larg, 0.04 * t, h), (0, -0.03 * t, 0), _mat_im(nom + '_img', im, emission=0.35), parent=R)
    return R


# ------------------------------------------------------------------ accessoires v5 (plans larges, inserts)
def coeur(nom, pos, t=1.0, couleur='#ff4f7a', emission=2.4):
    """Un seul cœur (face vers -Y local) : il vole d'un perso à une lanterne ("trajet"), ou se pose sur une case du calendrier."""
    me = _coeur_mesh(nom + '_m'); me.materials.append(mat(f'coeur_{couleur}_{emission}', hexc(couleur), 0.4, emission=(hexc(couleur), emission)))
    for v in me.vertices: v.co *= t   # taille dans le maillage : l'échelle de l'objet reste libre pour « apparait »
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o.location = pos; o.visible_shadow = False
    return o


def lune(nom, pos, r=8.0, emission=3.2):
    """Pleine lune dans le ciel (disque lumineux avec halo), face vers -Y local."""
    from PIL import Image, ImageDraw, ImageFilter
    n = 512; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((n * 0.06, n * 0.06, n * 0.94, n * 0.94), fill=(150, 175, 255, 70)); im = im.filter(ImageFilter.GaussianBlur(n * 0.05)); d = ImageDraw.Draw(im)
    d.ellipse((n * 0.2, n * 0.2, n * 0.8, n * 0.8), fill=(250, 246, 226, 255))
    for cx, cy, rr in ((0.4, 0.38, 0.06), (0.58, 0.52, 0.085), (0.45, 0.62, 0.045), (0.63, 0.34, 0.035)): d.ellipse((n * (cx - rr), n * (cy - rr), n * (cx + rr), n * (cy + rr)), fill=(226, 222, 204, 255))
    m = _mat_im(nom + '_img', im, emission)
    for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
        try: setattr(m, attr, val)
        except Exception: pass
    import lieux as X
    o = X._disque_image(nom, r, m); o.location = pos; o.visible_shadow = False
    nt = m.node_tree; tex = next((x for x in nt.nodes if x.type == 'TEX_IMAGE'), None); b = nt.nodes.get('Principled BSDF')
    if tex and b: nt.links.new(tex.outputs['Alpha'], b.inputs['Alpha'])
    return o


def lucarne(nom, pos, cap=0.0, t=1.0, allumee=6.0, pan=None):
    """Lucarne sur un toit, avec une fenêtre ronde éclairée de l'intérieur (la chambre de Lou vue de la rue). Face vitrée vers -Y local."""
    R = _vide(nom, pos, cap); bleu = mat('lucarne_mur', hexc('#51688c'), 0.8, grain=0.03); creme = mat('gr_creme', hexc('#efe6d2'), 0.55)
    toit = mat('lucarne_toit', hexc('#8a4a3a'), 0.6); verre = mat(f'lucarne_verre_{allumee}', hexc('#ffe2a8'), 0.3, emission=(hexc('#ffc46a'), allumee))
    L, P_, H = 6.4 * t, 5.0 * t, 5.2 * t
    boite(nom + '_corps', (L, P_, H), (0, P_ / 2, H / 2), bleu, parent=R, biseau=0.06 * t)
    for s in (-1, 1): boite(nom + f'_pan{s}', (L * 0.74, P_ + 0.9 * t, 0.36 * t), (s * L * 0.25, P_ / 2 - 0.2 * t, H + L * 0.21), toit, rot=(0, s * math.radians(40), 0), parent=R, biseau=0.05 * t)
    _maillage(nom + '_pignon', [(-L / 2, -0.01, H), (L / 2, -0.01, H), (0, -0.01, H + L * 0.42)], [(0, 1, 2)], bleu, R)
    cylindre(nom + '_cadre', 2.05 * t, 0.3 * t, (0, -0.1 * t, H * 0.56), creme, 36, rot=(math.radians(90), 0, 0), parent=R)
    cylindre(nom + '_vitre', 1.75 * t, 0.34 * t, (0, -0.14 * t, H * 0.56), verre, 36, rot=(math.radians(90), 0, 0), parent=R)
    boite(nom + '_cv', (0.16 * t, 0.2 * t, 3.5 * t), (0, -0.3 * t, H * 0.56), creme, parent=R); boite(nom + '_ch', (3.5 * t, 0.2 * t, 0.16 * t), (0, -0.3 * t, H * 0.56), creme, parent=R)
    boite(nom + '_appui', (3.6 * t, 0.6 * t, 0.2 * t), (0, -0.35 * t, H * 0.56 - 2.1 * t), creme, parent=R, biseau=0.04 * t)
    if pan:   # pan de toit en tuiles derrière la lucarne : (largeur, profondeur, hauteur), posé au ras de la corniche
        Lt, Pt, Ht = pan; tu = mat('lucarne_tuiles', hexc('#a8543f'), 0.7, grain=0.05)
        _maillage(nom + '_toit', [(-Lt / 2, 0.5 * t, -0.2), (Lt / 2, 0.5 * t, -0.2), (Lt / 2, 0.5 * t + Pt, Ht), (-Lt / 2, 0.5 * t + Pt, Ht)], [(0, 1, 2, 3)], tu, R)
        n = int(Ht / 1.5)
        for k in range(1, n):   # rangs de tuiles en relief
            u = k / n; boite(nom + f'_rang{k}', (Lt, 0.34, 0.2), (0, 0.5 * t + Pt * u - 0.1, Ht * u - 0.2 + 0.08), tu, rot=(math.atan2(Ht, Pt), 0, 0), parent=R, biseau=0.04)
        boite(nom + '_faite', (Lt + 0.6, 0.7, 0.7), (0, 0.5 * t + Pt, Ht), mat('lucarne_toit', hexc('#8a4a3a'), 0.6), parent=R, biseau=0.1)
    li = bpy.data.lights.new(nom + '_lum', 'POINT'); li.energy = 420 * t * t * allumee / 6.0; li.color = hexc('#ffc27a'); li.shadow_soft_size = 1.2 * t; li.use_shadow = False
    lo = bpy.data.objects.new(nom + '_lum', li); bpy.context.scene.collection.objects.link(lo); lo.parent = R; lo.location = (0, -1.6 * t, H * 0.56)
    return R


def calendrier_soirs(nom, pos, cap=180, larg=2.7, titre='SEPTEMBRE', jours=9, emission=0.55):
    """Calendrier mural en hauteur (format portrait, 3 cases par rangée) : on pose un cœur sur chaque soir où Lou a pensé à Malo.
    Renvoie (objet, cases) : cases[j] = (dx, dz) du centre de la case j par rapport au centre du calendrier, dx vers la droite de l'image."""
    from PIL import Image, ImageDraw
    Wp, Hp = 600, 760; im = Image.new('RGB', (Wp, Hp), '#f6f1e6'); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, Wp, 128), fill='#c0392b'); f = _police(66); w = d.textlength(titre, font=f); d.text(((Wp - w) / 2, 28), titre, fill='white', font=f)
    for x in (150, 300, 450): d.ellipse((x - 13, 6, x + 13, 32), fill='#3a2f25')
    cols = 3; rangs = (jours + cols - 1) // cols; cw, ch = (Wp - 60) / cols, (Hp - 128 - 50) / rangs; f2 = _police(40); cases = []
    for j in range(jours):
        x0, y0 = 30 + (j % cols) * cw, 128 + 26 + (j // cols) * ch
        d.rounded_rectangle((x0 + 6, y0 + 6, x0 + cw - 6, y0 + ch - 6), radius=14, outline='#b9ab95', width=5, fill='#fffaf0'); d.text((x0 + 20, y0 + 14), str(j + 1), fill='#6a5d50', font=f2)
        cases.append((((x0 + cw / 2) - Wp / 2) / Wp * larg, -((y0 + ch / 2 + 12) - Hp / 2) / Wp * larg))
    return affiche(nom, im, pos, cap, larg, cadre='#8a5a34', emission=emission), cases
