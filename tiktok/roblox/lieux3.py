# Lieux et accessoires de l'épisode 7 « Cent douze jours » : la maison du plombier figé, le dentiste, la boucherie, la piscine du maire,
# le pont sur le canal ; statues de pierre, poteau indicateur, albums de photos, ciseaux, montre.
# Unités : studs. Une devanture a son seuil en (0, 0), sa face vers -Y (voir lieux2.devanture).
import bpy, math, random
from paris import mat, hexc, boite, cylindre, M
import paris as P, jouet as J, accessoires as A, lieux2 as X2
from accessoires import _vide, _sphere, _mat_im, _police, _maillage


# ------------------------------------------------------------------ statues
def rendre_petrifiable(Pj):
    """Chaque matériau du perso apprend à devenir pierre : un mélange piloté par la propriété « fige » de l'objet (0 = normal, 1 = pierre).
    Un matériau partagé avec le décor ne change pas : seuls les objets qui portent la propriété virent au gris."""
    Pj['pierre'] = 0.0
    for o in Pj['col'].all_objects:
        o['fige'] = 0.0
        for m in (o.data.materials if o.type in ('MESH', 'FONT') else ()):
            if not m or not m.use_nodes or m.get('petrifiable'): continue
            nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not b: continue
            m['petrifiable'] = True; e = b.inputs['Base Color']
            at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'fige'
            gris = nt.nodes.new('ShaderNodeRGBToBW'); rampe = nt.nodes.new('ShaderNodeValToRGB'); mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
            r = rampe.color_ramp.elements; r[0].position, r[0].color = 0.0, (0.055, 0.065, 0.085, 1); r[1].position, r[1].color = 0.75, (0.56, 0.61, 0.68, 1); c = r.new(0.12); c.color = (0.30, 0.335, 0.39, 1)
            if e.links: src = e.links[0].from_socket; nt.links.new(src, gris.inputs[0]); nt.links.new(src, mix.inputs[6])
            else: gris.inputs[0].default_value = e.default_value; mix.inputs[6].default_value = e.default_value
            nt.links.new(gris.outputs[0], rampe.inputs['Fac']); nt.links.new(rampe.outputs['Color'], mix.inputs[7]); nt.links.new(at.outputs['Fac'], mix.inputs[0]); nt.links.new(mix.outputs[2], e)


# ------------------------------------------------------------------ objets tenus
def ciseaux(Pj, quoi):
    """Grands ciseaux d'inauguration, pointes vers l'avant quand le bras est levé devant."""
    B = Pj['parts']['Right Arm']; nom = f"{Pj['nom']}_{quoi}"; R = _vide(nom, (0, 0, -1.1), parent=B); R.rotation_euler = (math.radians(180), 0, 0)
    acier = mat('cis_acier', hexc('#e4e9f0'), 0.18, 1.0); rouge = mat('cis_rouge', hexc('#d8453a'), 0.35, spec=0.6)
    for s in (-1, 1):
        V = _vide(f'{nom}_l{s}', (0, 0, 0.75), parent=R); V.rotation_euler = (0, math.radians(13 * s), 0)
        boite(f'{nom}_lame{s}', (0.26, 0.08, 1.9), (0, s * 0.05, 0.95), acier, parent=V, biseau=0.03); boite(f'{nom}_tige{s}', (0.2, 0.1, 0.6), (0, s * 0.05, -0.3), rouge, parent=V, biseau=0.03)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.09, location=(0, 0, -0.8), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.name = f'{nom}_anneau{s}'; o.data.materials.append(rouge); o.parent = V
    cylindre(nom + '_vis', 0.1, 0.24, (0, 0, 0.75), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), 12, rot=(math.radians(90), 0, 0), parent=R); return R


def index(Pj, quoi):
    """Un index tendu au bout du bras droit (les avatars n'ont pas de doigts)."""
    B = Pj['parts']['Right Arm']; nom = f"{Pj['nom']}_{quoi}"; R = _vide(nom, (0, 0, -1.3), parent=B); m = mat(f"{Pj['nom']}_index", Pj['peau'], 0.5)
    cylindre(nom + '_d', 0.17, 0.62, (0, 0.1, -0.3), m, 14, parent=R); _sphere(nom + '_b', 0.17, (0, 0.1, -0.61), m, parent=R, seg=12); return R


def miroir(Pj, quoi):
    """Petit miroir de dentiste."""
    B = Pj['parts']['Right Arm']; nom = f"{Pj['nom']}_{quoi}"; R = _vide(nom, (0, 0, -1.1), parent=B); acier = mat('cis_acier', hexc('#e4e9f0'), 0.18, 1.0)
    cylindre(nom + '_m', 0.06, 1.5, (0, 0, -0.65), acier, 10, parent=R); cylindre(nom + '_g', 0.3, 0.07, (0, 0.05, -1.55), acier, 24, rot=(math.radians(60), 0, 0), parent=R); return R


def telephone(Pj, quoi):
    B = Pj['parts']['Right Arm']; nom = f"{Pj['nom']}_{quoi}"; R = _vide(nom, (0, 0, -1.25), parent=B)
    boite(nom + '_t', (0.5, 0.16, 0.95), (0, 0.2, -0.1), mat('tel_noir', hexc('#1c1d24'), 0.25, spec=0.7), parent=R, biseau=0.07); return R


OBJETS = {'ciseaux': ciseaux, 'index': index, 'miroir': miroir, 'telephone': telephone}


def montre(Pj):
    """Montre au poignet gauche de Zoé, cadran vers le haut quand elle lève le bras devant elle."""
    B = Pj['parts']['Left Arm']; nom = Pj['nom'] + '_montre'; R = _vide(nom, (0, 0, -0.62), parent=B); r = mat('montre_bracelet', hexc('#f2c230'), 0.5)
    boite(nom + '_br', (1.2, 1.2, 0.3), (0, 0, 0), r, parent=R, biseau=0.08); cylindre(nom + '_c', 0.42, 0.14, (0, 0.64, 0), mat('montre_or', hexc('#d8a640'), 0.25, metal=1.0), 24, rot=(math.radians(90), 0, 0), parent=R)
    cylindre(nom + '_f', 0.35, 0.16, (0, 0.65, 0), mat('montre_blanc', hexc('#ffffff'), 0.4), 24, rot=(math.radians(90), 0, 0), parent=R); n = mat('montre_noir', hexc('#1c1d24'), 0.5)
    boite(nom + '_a1', (0.05, 0.05, 0.26), (0, 0.75, -0.1), n, parent=R); boite(nom + '_a2', (0.05, 0.05, 0.18), (0.07, 0.75, 0.05), n, rot=(0, math.radians(60), 0), parent=R); return R


# ------------------------------------------------------------------ accessoires posés
def poteau(nom, pos, fleches, t=1.0):
    """Poteau indicateur de la ville ; chaque flèche tourne autour du poteau (0 = pointe vers +X, texte lisible des deux côtés)."""
    from PIL import Image, ImageDraw
    R = _vide(nom, pos); R.scale = (t, t, t); vert = mat('reverbere_#1f4f47', hexc('#1f4f47'), 0.35, 0.3, spec=0.6); or_ = mat('reverbere_or', hexc('#d9a441'), 0.28, 1.0)
    cylindre(nom + '_pied', 0.55, 0.6, (0, 0, 0.3), vert, 16, r2=0.34, parent=R); cylindre(nom + '_fut', 0.17, 8.4, (0, 0, 4.2), vert, 12, parent=R); _sphere(nom + '_boule', 0.32, (0, 0, 8.55), or_, parent=R); out = []
    for k, (texte, coul, ang) in enumerate(fleches):
        V = _vide(f'{nom}_f{k}', (0, 0, 7.55 - k * 1.3), parent=R); L, h = 3.9, 1.1; im = Image.new('RGB', (900, 254), coul); d = ImageDraw.Draw(im); px = 150
        while d.textlength(texte, font=_police(px)) > 800: px -= 6
        d.text((450, 122), texte, font=_police(px), fill='#ffffff', anchor='mm'); m = _mat_im(f'{nom}_im{k}', im, 0.18); c = mat('poteau_' + coul, hexc(coul), 0.45)
        pts = [(-0.7, -h / 2), (L, -h / 2), (L + 0.75, 0), (L, h / 2), (-0.7, h / 2)]; v = [(x, y, z) for y in (-0.24, -0.34) for x, z in pts]; n = 5
        _maillage(f'{nom}_pl{k}', v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], c, V)
        for s, y in ((1, -0.36), (-1, -0.22)):
            q = [(0.24, y, -h / 2 + 0.06), (L + 0.1, y, -h / 2 + 0.06), (L + 0.1, y, h / 2 - 0.06), (0.24, y, h / 2 - 0.06)]   # texte à côté du poteau, jamais caché derrière
            o = _maillage(f'{nom}_tx{k}{s}', q, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], m, V); uv = o.data.uv_layers.new(); co = {0: (0, 0), 1: (1, 0), 2: (1, 1), 3: (0, 1)} if s > 0 else {0: (1, 0), 1: (0, 0), 2: (0, 1), 3: (1, 1)}
            for li in o.data.polygons[0].loop_indices: uv.data[li].uv = co[o.data.loops[li].vertex_index]
        out.append((V, ang))
    return out


def manteau(nom, pos, cap=0, t=1.0, couleur='#c2185b'):
    """Manteau pendu par le col : épaules, deux pans, manches qui tombent, boutons."""
    R = _vide(nom, pos, cap); R.scale = (t, t, t); m = mat('mant_' + couleur, hexc(couleur), 0.9, grain=0.06, noise_scale=6); f = mat('mant_f_' + couleur, tuple(c * 0.6 for c in hexc(couleur)), 0.9); o_ = mat('laiton', hexc('#d8a640'), 0.25, metal=1.0)
    boite(nom + '_corps', (1.9, 0.75, 3.0), (0, 0, -1.7), m, parent=R, biseau=0.22); boite(nom + '_ep', (2.3, 0.85, 0.7), (0, 0, -0.45), m, parent=R, biseau=0.26); boite(nom + '_col', (1.2, 1.0, 0.4), (0, 0, -0.08), f, parent=R, biseau=0.14)
    for s in (-1, 1): boite(f'{nom}_man{s}', (0.6, 0.65, 2.4), (s * 1.2, 0, -1.65), m, rot=(0, math.radians(-7 * s), 0), parent=R, biseau=0.2)
    for k in range(4): cylindre(f'{nom}_b{k}', 0.1, 0.08, (0.1, -0.4, -0.8 - k * 0.55), o_, 12, rot=(math.radians(90), 0, 0), parent=R)
    return R


def albums(nom, pos, n=6, cap=0):
    """Pile d'albums de photos de vacances."""
    R = _vide(nom, pos, cap); rnd = random.Random(3); z = 0
    for k in range(n):
        c = ('#2f6fb5', '#d8453a', '#57a773', '#f2c230', '#8e63c7', '#3aa0c0')[k % 6]; V = _vide(f'{nom}_a{k}', (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.1, 0.1), z), rnd.uniform(-14, 14), R)
        boite(f'{nom}_c{k}', (2.3, 1.7, 0.5), (0, 0, 0.25), mat('album_' + c, hexc(c), 0.55), parent=V, biseau=0.06); boite(f'{nom}_p{k}', (2.2, 1.72, 0.34), (0.08, -0.05, 0.25), mat('album_pages', hexc('#fbf6ea'), 0.8), parent=V); z += 0.52
    return R


def _im_vichy():
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (1200, 860), '#2b2f3a'); d = ImageDraw.Draw(im)
    d.text((600, 84), 'VICHY 1992', font=_police(120), fill='#ffffff', anchor='mm')
    for k, (x, y, a) in enumerate(((70, 180, 0), (640, 190, 0), (90, 520, 0), (650, 530, 0))):
        w, h = 480, 290; d.rectangle((x - 12, y - 12, x + w + 12, y + h + 30), fill='#ffffff'); d.rectangle((x, y, x + w, y + h), fill=('#8fd0f5', '#a8dcf2', '#7cc3ef', '#b5e0f5')[k]); d.rectangle((x, y + h * 0.7, x + w, y + h), fill=('#58b06a', '#3d9bd0', '#e6d5a5', '#58b06a')[k])
        cx = x + w * (0.34 if k % 2 else 0.6); d.ellipse((cx - 44, y + 78, cx + 44, y + 166), fill='#f3cba6'); d.pieslice((cx - 54, y + 56, cx + 54, y + 160), 180, 360, fill='#d9dbe2'); d.ellipse((cx - 30, y + 108, cx - 4, y + 132), outline='#22242b', width=6); d.ellipse((cx + 4, y + 108, cx + 30, y + 132), outline='#22242b', width=6); d.arc((cx - 20, y + 128, cx + 20, y + 152), 10, 170, fill='#22242b', width=5)
        d.rounded_rectangle((cx - 56, y + 166, cx + 56, y + h), 24, fill=('#b98ad0', '#e06a7a', '#5a86c8', '#e0a040')[k])
        if k == 0: d.rectangle((x + 60, y + 90, x + 170, y + 205), fill='#f4ead2'); d.polygon([(x + 44, y + 92), (x + 115, y + 40), (x + 186, y + 92)], fill='#c4553f')
        if k == 1: d.ellipse((x + 350, y + 40, x + 420, y + 110), fill='#ffd84a')
        if k == 2: d.rectangle((x + 60, y + 60, x + 84, y + 210), fill='#8a5a34'); d.ellipse((x + 10, y + 20, x + 140, y + 130), fill='#3f9a5a')
        if k == 3: d.polygon([(x + 300, y + 200), (x + 460, y + 200), (x + 420, y + 240), (x + 330, y + 240)], fill='#d8453a'); d.polygon([(x + 380, y + 60), (x + 380, y + 190), (x + 450, y + 190)], fill='#ffffff')
    return im


def album_ouvert(nom, pos, cap=0, t=1.0, incl=40):
    """Grand album ouvert, incliné vers le lecteur (texte lisible depuis -Y local, un peu au-dessus)."""
    R0 = _vide(nom, pos, cap); R = _vide(nom + '_i', parent=R0); R.scale = (t, t, t); R.rotation_euler = (math.radians(incl), 0, 0); m = _mat_im(nom + '_im', _im_vichy(), 0.12)
    boite(nom + '_couv', (4.5, 3.3, 0.16), (0, 0, -0.1), mat('album_#2f6fb5', hexc('#2f6fb5'), 0.55), parent=R, biseau=0.05)
    o = _maillage(nom + '_page', [(-2.1, -1.5, 0.02), (2.1, -1.5, 0.02), (2.1, 1.5, 0.02), (-2.1, 1.5, 0.02)], [(0, 1, 2, 3)], m, R); uv = o.data.uv_layers.new()
    for li, c in zip(o.data.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = c
    return R0


def caisse_outils(nom, pos, cap=0):
    R = _vide(nom, pos, cap); r = mat('caisse_rouge', hexc('#d8453a'), 0.4, spec=0.5); a = mat('cis_acier', hexc('#e4e9f0'), 0.18, 1.0)
    boite(nom + '_c', (2.0, 1.0, 0.9), (0, 0, 0.47), r, parent=R, biseau=0.08); boite(nom + '_p', (1.2, 0.18, 0.16), (0, 0, 1.4), a, parent=R, biseau=0.05)
    for s in (-1, 1): boite(f'{nom}_m{s}', (0.14, 0.16, 0.6), (s * 0.55, 0, 1.15), a, parent=R)
    boite(nom + '_cle', (0.22, 0.14, 1.9), (0.75, 0.2, 1.2), a, rot=(0, math.radians(24), 0), parent=R, biseau=0.04); return R


def ruban_inaug(nom, pos, larg=15.0):
    """Ruban rouge d'inauguration tendu en travers, avec son gros nœud."""
    R = _vide(nom, pos); m = mat('ruban_rouge', hexc('#e0322b'), 0.35, spec=0.6)
    for s in (-1, 1):
        n = 10; pts = [(s * larg / 2 * k / n, 0, -0.5 * (1 - (k / n) ** 2) * 1.0) for k in range(n + 1)]; h = 0.34
        v = [(x, 0, z - h) for x, _, z in pts] + [(x, 0, z + h) for x, _, z in pts]; o = _maillage(f'{nom}_r{s}', v, [(k, k + 1, k + n + 2, k + n + 1) for k in range(n)], m, R); o.modifiers.new('e', 'SOLIDIFY').thickness = 0.08
        _sphere(f'{nom}_b{s}', 0.62, (s * 0.62, -0.15, -0.4), m, (1.0, 0.42, 0.62), R); boite(f'{nom}_q{s}', (0.42, 0.08, 1.5), (s * 0.36, -0.12, -1.35), m, rot=(0, math.radians(-14 * s), 0), parent=R)
    _sphere(nom + '_n', 0.3, (0, -0.24, -0.42), m, parent=R); return R


def viande(nom, R, pos, genre):
    x, y, z = pos; rose = mat('via_rose', hexc('#e2808a'), 0.4); gras = mat('via_gras', hexc('#fbe9dc'), 0.5); rouge = mat('via_rouge', hexc('#a8322f'), 0.5)
    if genre == 0: _sphere(nom + '_j', 0.62, (x, y, z), rose, (1.1, 0.9, 0.9), R); cylindre(nom + '_o', 0.11, 0.6, (x + 0.8, y, z + 0.2), gras, 10, rot=(0, math.radians(70), 0), parent=R)
    elif genre == 1:
        for k in range(3): cylindre(f'{nom}_s{k}', 0.2, 1.3, (x, y - 0.3 + k * 0.4, z - 0.3 + (k == 1) * 0.3), rouge, 14, rot=(0, math.radians(90), 0), parent=R)
    else:
        cylindre(nom + '_r', 0.5, 1.4, (x, y, z), rouge, 20, rot=(0, math.radians(90), 0), parent=R)
        for k in range(4): cylindre(f'{nom}_f{k}', 0.52, 0.06, (x - 0.5 + k * 0.33, y, z), gras, 20, rot=(0, math.radians(90), 0), parent=R)


def jambon_entier(nom, pos, t=1.0):
    """Le gros jambon que le boucher tient à deux mains."""
    R = _vide(nom, pos); R.scale = (t, t, t); R.rotation_euler = (0, math.radians(-24), 0); c = mat('jambon_couenne', hexc('#b4533a'), 0.32, spec=0.6); gras = mat('via_gras', hexc('#fbe9dc'), 0.5); fic = mat('jambon_ficelle', hexc('#f4ead2'), 0.8)
    _sphere(nom + '_c', 0.62, (-0.15, 0, 0), c, (1.08, 0.88, 0.95), R); cylindre(nom + '_m', 0.52, 0.85, (0.5, 0, 0), c, 24, r2=0.17, rot=(0, math.radians(90), 0), parent=R)
    cylindre(nom + '_o', 0.1, 0.5, (1.1, 0, 0), gras, 12, rot=(0, math.radians(90), 0), parent=R); _sphere(nom + '_o1', 0.15, (1.36, 0, 0.09), gras, parent=R, seg=12); _sphere(nom + '_o2', 0.15, (1.36, 0, -0.09), gras, parent=R, seg=12)
    for k, (x, r) in enumerate(((-0.42, 0.535), (-0.1, 0.6), (0.22, 0.535))): cylindre(f'{nom}_f{k}', r, 0.05, (x, 0, 0), fic, 28, rot=(0, math.radians(90), 0), parent=R)
    return R


# ------------------------------------------------------------------ devantures
SONNETTE = (3.75, -0.62, 4.55)      # centre du bouton de la sonnette
def maison_lou():
    X2.devanture('maison_lou', mur='#eaeef0', etage='#7db3d6', porte='#2f6b8f', plaque='N° 12', graine=35); x, y, z = SONNETTE
    boite('ml_son', (0.62, 0.16, 1.05), (x, y + 0.2, z), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), biseau=0.08); cylindre('ml_bouton', 0.2, 0.2, (x, y + 0.1, z), mat('son_blanc', hexc('#ffffff'), 0.3), 20, rot=(math.radians(90), 0, 0))
    boite('ml_paillasson', (3.6, 1.7, 0.12), (0, -2.9, 0.28), mat('paillasson', hexc('#8a6a48'), 0.98, grain=0.12, noise_scale=9), biseau=0.03)


def dentiste():
    X2.devanture('dentiste', mur='#e6eef2', etage='#9cc7de', porte='#1f7f96', enseigne='DENTISTE', toile='#1f6f9a', graine=45)
    b = mat('dent_blanche', hexc('#ffffff'), 0.2, spec=0.8, emission=(hexc('#ffffff'), 0.12)); R = _vide('dent', (6.8, -2.3, 14.6)); fer = mat('fonte_noire', hexc('#1c1d20'), 0.4, metal=0.7)   # grosse dent suspendue
    for s in (-1, 1): _sphere(f'dent_c{s}', 0.95, (s * 0.62, 0, 0.5), b, (1.0, 0.8, 1.0), R); cylindre(f'dent_r{s}', 0.52, 1.6, (s * 0.62, 0, -0.95), b, 18, r2=0.2, parent=R).rotation_euler = (math.pi, 0, 0)
    boite('dent_m', (1.5, 1.3, 1.1), (0, 0, 0.1), b, parent=R, biseau=0.3); boite('dent_bras', (0.16, 2.6, 0.16), (0, 1.2, 1.9), fer, parent=R); cylindre('dent_ch', 0.05, 0.6, (0, 0, 1.6), fer, 8, parent=R)
    boite('dt_paillasson', (3.6, 1.7, 0.12), (0, -2.9, 0.28), mat('paillasson_b', hexc('#3f7f96'), 0.98, grain=0.12, noise_scale=9), biseau=0.03)


def boucherie():
    X2.devanture('boucherie', mur='#eef1ee', etage='#8fb9d0', porte='#9c2f2c', enseigne='BOUCHERIE', toile='#a92c2a', vitrine='viandes', graine=55)


# ------------------------------------------------------------------ la piscine
def piscine():
    """La piscine municipale, prête depuis longtemps : arche blanche et ruban à l'entrée (y = 0), bassin turquoise, plongeoir, cabines rayées."""
    carre = mat('pis_dalle', hexc('#e3eef4'), 0.5, grain=0.02); blanc = mat('pis_blanc', hexc('#ffffff'), 0.35); bleu = mat('pis_bleu', hexc('#1f7fc4'), 0.45); roug = mat('pis_rouge', hexc('#e0322b'), 0.4)
    J.paves('pis_sol', -34, -26, 34, 8.0, rnd=random.Random(4), long=(1.6, 1.7), prof=1.6, palette=['#dfeaf2', '#d2e2ee', '#e9f1f6', '#c6dbea'])
    X0, X1, Y0, Y1 = -13.0, 13.0, 10.0, 42.0
    for nm, d, c in (('g', (21, 36, 0.4), (X0 - 10.5, 26, 0.02)), ('d', (21, 36, 0.4), (X1 + 10.5, 26, 0.02)), ('f', (68, 10, 0.4), (0, Y1 + 5, 0.02))): boite('pis_plage_' + nm, d, c, carre)
    for nm, d, c in (('a', (28, 1.4, 0.7), (0, Y0 - 0.7, 0.2)), ('b', (28, 1.4, 0.7), (0, Y1 + 0.7, 0.2)), ('g', (1.4, 34, 0.7), (X0 - 0.7, 26, 0.2)), ('d', (1.4, 34, 0.7), (X1 + 0.7, 26, 0.2))): boite('pis_bord_' + nm, d, c, blanc, biseau=0.12)
    eau = mat('pis_eau', hexc('#22b6dc'), 0.05, spec=1.0, emission=(hexc('#35c6ea'), 0.22)); boite('pis_eau', (26, 32, 0.2), (0, 26, -0.1), eau)
    nt = eau.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 0.55; vo.feature = 'DISTANCE_TO_EDGE'; ra = nt.nodes.new('ShaderNodeValToRGB')   # mailles de lumière au fond de l'eau
    ra.color_ramp.elements[0].color = (0.42, 0.86, 0.95, 1); ra.color_ramp.elements[0].position = 0.0; ra.color_ramp.elements[1].color = (*hexc('#1ea6d2'), 1); ra.color_ramp.elements[1].position = 0.10
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector']); nt.links.new(vo.outputs['Distance'], ra.inputs['Fac']); nt.links.new(ra.outputs['Color'], b.inputs['Base Color']); nt.links.new(ra.outputs['Color'], b.inputs['Emission Color'])
    for k, x in enumerate((-6.5, 0.0, 6.5)):
        for j in range(20): _sphere(f'pis_bouee{k}{j}', 0.32, (x, Y0 + 0.9 + j * 1.6, 0.12), roug if j % 2 else blanc, parent=None, seg=8)
    for s in (-1, 1):   # échelles et plongeoir
        for y in (13.0, 38.0):
            for q in (0, 1.3): cylindre(f'pis_ech{s}{y}{q}', 0.1, 2.4, (s * 13.1, y + q, 1.2), mat('cis_acier', hexc('#e4e9f0'), 0.18, 1.0), 10)
    boite('pis_pl1', (2.6, 3.4, 5.0), (0, Y1 + 4.0, 2.6), blanc, biseau=0.1); boite('pis_pl2', (1.8, 9.0, 0.28), (0, Y1 + 1.4, 5.3), bleu, biseau=0.06)
    for s in (-1, 1): cylindre(f'pis_plr{s}', 0.08, 2.0, (s * 1.2, Y1 + 5.2, 6.2), blanc, 8)
    for k in range(9):   # cabines rayées
        x = -30 + k * 7.5; c = ('#1f7fc4', '#ffffff')
        for q in range(8): boite(f'pis_cab{k}{q}', (0.86, 5.0, 9.0), (x - 3.0 + q * 0.86, Y1 + 13.0, 4.5), mat('pis_ray' + c[q % 2], hexc(c[q % 2]), 0.5))
        _maillage(f'pis_toit{k}', [(x - 3.9, Y1 + 10.0, 9.0), (x + 3.9, Y1 + 10.0, 9.0), (x, Y1 + 10.0, 12.2), (x - 3.9, Y1 + 16, 9.0), (x + 3.9, Y1 + 16, 9.0), (x, Y1 + 16, 12.2)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (2, 1, 4, 5)], mat('pis_toit', hexc('#f2c230'), 0.5)); boite(f'pis_porte{k}', (2.4, 0.2, 6.0), (x, Y1 + 10.4, 3.2), mat('pis_porte', hexc('#f4f7fa'), 0.4), biseau=0.05)
    for k, (x, y, c) in enumerate(((-18.5, 16, '#e0322b'), (18.5, 20, '#f2c230'), (-19.5, 31, '#1f7fc4'), (19.5, 35, '#e0322b'))):   # parasols et transats
        cylindre(f'pis_par{k}', 0.13, 8.0, (x, y, 4.0), blanc, 10)
        for q in range(8):
            a0, a1 = q * math.pi / 4, (q + 1) * math.pi / 4; _maillage(f'pis_parv{k}{q}', [(x, y, 8.6), (x + 4.0 * math.cos(a0), y + 4.0 * math.sin(a0), 6.9), (x + 4.0 * math.cos(a1), y + 4.0 * math.sin(a1), 6.9)], [(0, 1, 2)], mat('pis_toile' + (c if q % 2 else 'b'), hexc(c if q % 2 else '#ffffff'), 0.7))
        boite(f'pis_tr{k}', (1.9, 4.6, 0.3), (x + 2.2, y, 1.0), mat('pis_tr' + c, hexc(c), 0.7), biseau=0.1); boite(f'pis_trd{k}', (1.9, 0.3, 2.4), (x + 2.2, y + 2.6, 2.0), mat('pis_tr' + c, hexc(c), 0.7), rot=(math.radians(-28), 0, 0), biseau=0.1)
    for s in (-1, 1):   # clôture et arche d'entrée
        boite(f'pis_mur{s}', (24, 1.0, 5.4), (s * 21.0, 2.0, 2.7), mat('pis_mur', hexc('#f3f8fb'), 0.6), biseau=0.1); boite(f'pis_murb{s}', (24, 1.1, 1.0), (s * 21.0, 2.0, 0.5), bleu)
        for q in range(7): cylindre(f'pis_pot{s}{q}', 0.62, 1.55, (s * 8.2, 0.9, 0.78 + q * 1.55), bleu if q % 2 else blanc, 20)
        _sphere(f'pis_boule{s}', 0.85, (s * 8.2, 0.9, 11.5), mat('pis_toit', hexc('#f2c230'), 0.5)); A.pot_buis(f'pis_buis{s}', (s * 10.6, -0.8, 0.2), 1.1)
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (1500, 300), '#1f7fc4'); d = ImageDraw.Draw(im); d.rounded_rectangle((12, 12, 1488, 288), 50, outline='#ffffff', width=12); d.text((750, 146), 'PISCINE', font=_police(210), fill='#ffffff', anchor='mm')
    boite('pis_ens', (15.2, 0.3, 3.0), (0, 0.8, 11.6), _mat_im('pis_ens_im', im, 0.2), biseau=0.0); boite('pis_ensc', (15.6, 0.24, 3.4), (0, 0.9, 11.6), blanc, biseau=0.1)
    A.fanions('pis_fan', (-8.2, 0.7, 10.2), (8.2, 0.7, 10.2), fleche=1.0, n=13)


# ------------------------------------------------------------------ le pont sur le canal
def pont():
    """Le vieux pont : on joue sur le tablier (z = 0) ; derrière le parapet (y = 4,6), le canal file entre deux rangées de maisons."""
    rnd = random.Random(6); J.paves('pont_sol', -26, -20.0, 26, 4.4, rnd=random.Random(7), palette=['#cfd6de', '#c2cbd6', '#dbe1e7', '#b6c1ce', '#d5dade'])
    p = mat('pont_pierre', hexc('#dfe3e4'), 0.75, grain=0.05, noise_scale=1.4); f = mat('pont_fonce', hexc('#b4bfca'), 0.8); boite('pont_para', (54, 1.0, 2.5), (0, 5.0, 1.25), p, biseau=0.08); boite('pont_chap', (54, 1.5, 0.4), (0, 5.0, 2.65), f, biseau=0.1)
    for k in range(-5, 6):
        boite(f'pont_pil{k}', (1.3, 1.4, 3.2), (k * 5.2, 5.0, 1.6), p, biseau=0.08); _sphere(f'pont_b{k}', 0.5, (k * 5.2, 5.0, 3.6), f, seg=12)
    eau = mat('canal_eau', hexc('#2c8fbd'), 0.08, spec=1.0, emission=(hexc('#3aa3d2'), 0.14)); boite('canal_eau', (18, 130, 0.2), (0, 70, -7.0), eau)
    nt = eau.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.7; nz.inputs['Detail'].default_value = 2; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.5, 2.2, 1); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.35
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    cols = ['#6f9fc0', '#e8e2d2', '#5fa9a0', '#8fb8d8', '#d98a70', '#9fbd88', '#cfd9e2', '#7a9fc9']
    for s in (-1, 1):
        boite(f'canal_quai{s}', (12, 130, 7.0), (s * 15.0, 70.6, -3.7), f); boite(f'canal_bord{s}', (1.0, 130, 0.5), (s * 9.4, 70.6, 0.0), p, biseau=0.08); y = 7.0
        for i, (larg, et) in enumerate(((7, 3), (8, 4), (7, 2), (8, 4)) if s < 0 else ((8, 4), (7, 3), (8, 5), (7, 3))):
            y += larg * M / 2; P.facade(f'cn{s}{i}', s * 15.5, y, larg * M, etages=et, couleur=cols[(i * 3 + (s > 0) * 4) % 8], cap=-90 * s, rnd=random.Random(120 + i * 2 + s), boutique=i % 2 == 0, store=('#1f6f9a', '#f3ece0')); y += larg * M / 2 + 0.05 * M
        for i in range(3): J.reverbere(f'canal_lamp{s}{i}', s * 10.6, 14 + i * 24)
        J.reverbere(f'pont_lamp{s}', s * 8.6, 3.4)
    P.facade('cnf', 0, 118, 40, etages=4, couleur='#8fb8d8', cap=0, rnd=random.Random(131), boutique=False)
    for k, (x, y, c, a) in enumerate(((-4.6, 20, '#d8453a', 6), (4.8, 40, '#f4f7fa', -8), (-4.4, 64, '#1f7fc4', 4))):   # barques
        B = _vide(f'barque{k}', (x, y, -6.9), a); m = mat('barque_' + c, hexc(c), 0.5); N = 9; v, fa = [], []
        for i in range(N):
            u = -1 + 2 * i / (N - 1); w = 1.7 * (1 - abs(u) ** 3) + 0.12; v += [(-w, u * 5, 1.5 + 0.4 * u * u), (-w * 0.6, u * 4.6, 0.0), (w * 0.6, u * 4.6, 0.0), (w, u * 5, 1.5 + 0.4 * u * u)]
        for i in range(N - 1):
            for q in range(3): j = i * 4 + q; fa.append((j, j + 4, j + 5, j + 1))
        o = _maillage(f'barque_c{k}', v, fa, m, B, lisse=True); o.modifiers.new('e', 'SOLIDIFY').thickness = 0.16
        for q in (-2.0, 1.4): boite(f'barque_b{k}{q}', (2.9, 0.8, 0.16), (0, q, 1.0), mat('cl_bois_clair', hexc('#d9b27a'), 0.4), parent=B)
    J.banc('pont_banc', 0.0, 3.2, cap=0); A.guirlande_lumineuse('pont_guir', (-8.6, 3.4, 10.4), (8.6, 3.4, 10.4), fleche=1.6, n=14)
    for o in bpy.context.scene.collection.all_objects:
        if o.name.startswith('cn') : o.visible_shadow = False


CONSTRUIRE = {'maison_lou': maison_lou, 'dentiste': dentiste, 'boucherie': boucherie, 'piscine': piscine, 'pont': pont}
