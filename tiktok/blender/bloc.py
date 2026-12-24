# Studio Blender « persos en blocs » (style des comptes « Dans cette ville »).
# Bibliothèque : décors simples texturés + persos en blocs avec visages interchangeables.
import bpy, math, os
ICI = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(ICI, '..', 'studio3d', 'tex')
VIS = os.path.join(ICI, 'visages')

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils; addon_utils.enable('cycles')

def mat(nom, couleur, rough=0.6, img=None, rep=(1, 1), emission=None, teinte=None):
    m = bpy.data.materials.new(nom); m.use_nodes = True
    n = m.node_tree.nodes; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*couleur, 1) if couleur else (1, 1, 1, 1)
    b.inputs['Roughness'].default_value = rough
    if img:
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True)
        if rep != (1, 1):
            tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (rep[0], rep[1], 1)
            m.node_tree.links.new(tc.outputs['UV'], mp.inputs['Vector']); m.node_tree.links.new(mp.outputs['Vector'], t.inputs['Vector'])
        src = t.outputs['Color']
        if teinte:  # façade colorée : texture multipliée par une couleur vive
            mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 0.85
            m.node_tree.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*teinte, 1); src = mx.outputs[2]
        m.node_tree.links.new(src, b.inputs['Base Color'])
    if emission:
        b.inputs['Emission Color'].default_value = (*emission[0], 1); b.inputs['Emission Strength'].default_value = emission[1]
    return m

def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def boite(nom, dims, pos, m, parent=None, biseau=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = nom
    o.scale = dims; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.location = pos
    bpy.context.view_layer.update()
    if biseau:
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = biseau; bv.segments = 3
        bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    if parent: bpy.context.view_layer.update(); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def pivot(nom, pos, parent=None):
    e = bpy.data.objects.new(nom, None); e.location = pos; bpy.context.collection.objects.link(e)
    if parent: bpy.context.view_layer.update(); e.parent = parent; e.matrix_parent_inverse = parent.matrix_world.inverted()
    return e

def uv_boite(o, taille=1.0):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=taille); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)

# ---------------- persos ----------------
import random
def touffe(nom, dims, pos, rot, m, parent, biseau=0.03):
    o = boite(nom, dims, pos, m, None, biseau); o.rotation_euler = rot
    bpy.context.view_layer.update(); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted(); return o

def boule(nom, r, pos, m, parent):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=pos, segments=12, ring_count=8); o = bpy.context.object; o.name = nom
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted(); return o

def cheveux_touffes(nom, coiffure, cou, m, hz, hd, k):
    rnd = random.Random(nom)
    top = hz + hd * 0.5
    # calotte
    touffe(nom + '_calotte', (hd * 1.13, hd * 1.08, hd * 0.26), (0, 0.015 * k, top - hd * 0.04), (0, 0, 0), m, cou, 0.08 * k)
    touffe(nom + '_nuque', (hd * 1.12, hd * 0.42, hd * 0.62), (0, hd * 0.34, hz + hd * 0.12), (0, 0, 0), m, cou, 0.07 * k)
    for c in (-1, 1): touffe(nom + f'_tempe{c}', (hd * 0.14, hd * 0.75, hd * 0.42), (c * hd * 0.55, hd * 0.06, hz + hd * 0.22), (0, 0, 0), m, cou, 0.04 * k)
    if coiffure == 'boucles':
        for i in range(34):
            u = rnd.uniform(-1, 1); v = rnd.uniform(-0.6, 1); r = hd * rnd.uniform(0.14, 0.2)
            boule(nom + f'_b{i}', r, (u * hd * 0.55, v * hd * 0.5, top + hd * rnd.uniform(0.0, 0.14) - max(0, v) * hd * 0.1 * 0), m, cou)
        for i in range(8):
            boule(nom + f'_bf{i}', hd * 0.15, (-hd * 0.45 + i * hd * 0.13, -hd * 0.47, top - hd * 0.06 + rnd.uniform(-0.02, 0.02) * k), m, cou)
    elif coiffure == 'sculpte':
        touffe(nom + '_vol', (hd * 1.16, hd * 1.1, hd * 0.34), (0, 0.02 * k, top + hd * 0.04), (0, 0, 0), m, cou, 0.12 * k)
        for i in range(5):  # frange : 5 grosses mèches régulières balayées vers la droite
            x = -hd * 0.44 + i * hd * 0.22
            touffe(nom + f'_fr{i}', (hd * 0.26, hd * 0.36, hd * 0.2), (x, -hd * 0.44, top - hd * 0.02 - i * hd * 0.015), (0.55, 0.0, -0.35), m, cou, 0.06 * k)
        for j in range(3):  # couches sur le dessus, de l'avant vers l'arrière
            touffe(nom + f'_cs{j}', (hd * 1.0 - j * hd * 0.08, hd * 0.42, hd * 0.2), (hd * 0.04, -hd * 0.25 + j * hd * 0.3, top + hd * 0.2 - j * hd * 0.05), (0.25, 0, -0.06), m, cou, 0.08 * k)
        touffe(nom + '_pointe', (hd * 0.3, hd * 0.3, hd * 0.24), (hd * 0.18, -hd * 0.05, top + hd * 0.34), (0.4, 0.3, -0.5), m, cou, 0.06 * k)
    elif coiffure in ('courte', 'meches', 'meche'):
        # mèches en pointes sur le dessus et la frange
        for i in range(9):
            x = -hd * 0.46 + i * hd * 0.115; inc = rnd.uniform(0.35, 0.7)
            touffe(nom + f'_fr{i}', (hd * 0.17, hd * 0.34, hd * 0.12), (x, -hd * 0.42, top - hd * 0.05), (inc, rnd.uniform(-0.25, 0.25), rnd.uniform(-0.2, 0.2)), m, cou, 0.03 * k)
        for i in range(10):
            touffe(nom + f'_ds{i}', (hd * 0.2, hd * 0.4, hd * 0.14), (rnd.uniform(-0.4, 0.4) * hd, rnd.uniform(-0.3, 0.35) * hd, top + hd * 0.06),
                   (rnd.uniform(-0.5, 0.2), rnd.uniform(-0.4, 0.4), rnd.uniform(-0.6, 0.6)), m, cou, 0.03 * k)
    elif coiffure == 'chignon':
        for i in range(8):
            x = -hd * 0.44 + i * hd * 0.125
            touffe(nom + f'_fr{i}', (hd * 0.18, hd * 0.2, hd * 0.1), (x, -hd * 0.45, top - hd * 0.04), (0.5, 0, 0), m, cou, 0.03 * k)
        boule(nom + '_chig', hd * 0.26, (0, hd * 0.12, top + hd * 0.2), m, cou)
    elif coiffure == 'longue':
        for i in range(8):
            x = -hd * 0.44 + i * hd * 0.125
            touffe(nom + f'_fr{i}', (hd * 0.18, hd * 0.26, hd * 0.11), (x, -hd * 0.44, top - hd * 0.06), (0.55, rnd.uniform(-0.2, 0.2), 0), m, cou, 0.03 * k)
        for c in (-1, 1):
            for j in range(3):
                touffe(nom + f'_lg{c}{j}', (hd * 0.2, hd * 0.32, hd * 1.15), (c * hd * 0.6, -hd * 0.25 + j * hd * 0.28, hz - hd * 0.18), (0, c * 0.06, 0), m, cou, 0.05 * k)
        touffe(nom + '_dos', (hd * 1.1, hd * 0.25, hd * 1.2), (0, hd * 0.5, hz - hd * 0.2), (0, 0, 0), m, cou, 0.05 * k)

def visage_mat(expr):
    nom = 'vis_' + expr
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    n = m.node_tree.nodes; L = m.node_tree.links; b = n['Principled BSDF']
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(VIS, expr + '.png'), check_existing=True)
    L.new(t.outputs['Color'], b.inputs['Base Color']); L.new(t.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 0.5
    return m

def perso(nom, peau='#f2c4a0', haut='#3f6fb5', bas='#2d3142', chaussures='#3a2a22', cheveux='#4a2c1a',
          coiffure='courte', echarpe=None, taille=1.0, expr='neutre', exprs=('neutre',)):
    """Perso en blocs. Repère : pieds à l'origine, regarde vers -Y. Renvoie dict des pivots."""
    k = taille
    R = pivot(nom, (0, 0, 0))
    mp, mh, mb, mc, mch = mat(nom + '_peau', hexc(peau), 0.5), mat(nom + '_haut', hexc(haut), 0.7), mat(nom + '_bas', hexc(bas), 0.75), mat(nom + '_ch', hexc(chaussures), 0.5), mat(nom + '_cv', hexc(cheveux), 0.65)
    jl, tl, tw, td, hd = 0.62 * k, 0.6 * k, 0.62 * k, 0.32 * k, 0.5 * k
    hanche = pivot(nom + '_hanches', (0, 0, jl), R)
    jambes = {}
    for c, x in (('g', -0.155 * k), ('d', 0.155 * k)):
        p = pivot(f'{nom}_jambe_{c}', (x, 0, 0), hanche)
        boite(f'{nom}_jambe{c}', (0.3 * k, 0.3 * k, jl - 0.1 * k), (x, 0, jl - (jl - 0.1 * k) / 2), mb, p)
        boite(f'{nom}_pied{c}', (0.31 * k, 0.36 * k, 0.12 * k), (x, -0.025 * k, 0.06 * k), mc, p)
        jambes[c] = p
    torse = pivot(nom + '_torse', (0, 0, 0), hanche)
    boite(nom + '_corps', (tw, td, tl), (0, 0, jl + tl / 2), mh, torse, 0.035 * k)
    md = mat(nom + '_det', tuple(c * 0.55 for c in hexc(haut)), 0.6)
    boite(nom + '_zip', (0.035 * k, 0.02 * k, tl * 0.8), (0, -td / 2 - 0.006 * k, jl + tl * 0.48), md, torse, 0.008 * k)
    for x in (-1, 1): boite(nom + f'_poche{x}', (0.16 * k, 0.02 * k, 0.1 * k), (x * 0.16 * k, -td / 2 - 0.006 * k, jl + 0.14 * k), md, torse, 0.01 * k)
    boite(nom + '_col', (tw * 0.62, td * 0.9, 0.06 * k), (0, 0.01 * k, jl + tl + 0.01 * k), md, torse, 0.02 * k)
    boite(nom + '_ceinture', (tw * 0.98, td * 0.98, 0.07 * k), (0, 0, jl + 0.035 * k), mat(nom + '_cein', hexc('#2a211c'), 0.5), torse, 0.01 * k)
    if echarpe:
        me = mat(nom + '_ech', hexc(echarpe), 0.8)
        boite(nom + '_ech1', (tw * 0.78, td * 1.12, 0.12 * k), (0, 0, jl + tl - 0.03 * k), me, torse, 0.04 * k)
        boite(nom + '_ech2', (0.14 * k, 0.05 * k, 0.34 * k), (0.12 * k, -td / 2 - 0.03 * k, jl + tl - 0.2 * k), me, torse, 0.02 * k)
    bras = {}
    for c, x in (('g', -(tw / 2 + 0.15 * k)), ('d', tw / 2 + 0.15 * k)):
        p = pivot(f'{nom}_bras_{c}', (x, 0, jl + tl - 0.08 * k), torse)
        boite(f'{nom}_manche{c}', (0.28 * k, 0.3 * k, 0.4 * k), (x, 0, jl + tl - 0.26 * k), mh, p, 0.03 * k)
        boite(f'{nom}_main{c}', (0.26 * k, 0.28 * k, 0.2 * k), (x, 0, jl + tl - 0.56 * k), mp, p, 0.04 * k)
        bras[c] = p
    cou = pivot(nom + '_tete', (0, 0, jl + tl), torse)
    hz = jl + tl + 0.04 * k + hd / 2
    tete = boite(nom + '_crane', (hd * 1.08, hd, hd), (0, 0, hz), mp, cou, 0.09 * k)
    # cheveux sculptés en touffes
    if coiffure != 'chauve': cheveux_touffes(nom, coiffure, cou, mch, hz, hd, k)
    # visages : un plan par expression, on montre celui de l'expression courante
    faces = {}
    for e in set(exprs) | {expr}:
        bpy.ops.mesh.primitive_plane_add(size=hd * 0.98, location=(0, -hd / 2 - 0.004, hz - 0.02 * k), rotation=(math.pi / 2, 0, 0))
        f = bpy.context.object; f.name = f'{nom}_vis_{e}'; f.data.materials.append(visage_mat(e))
        f.parent = cou; f.matrix_parent_inverse = cou.matrix_world.inverted(); faces[e] = f
        f.hide_render = (e != expr); f.hide_viewport = f.hide_render
    return dict(racine=R, hanches=hanche, torse=torse, tete=cou, bras=bras, jambes=jambes, faces=faces, k=k)

def place(P, x, y, cap=0):
    P['racine'].location = (x, y, 0); P['racine'].rotation_euler = (0, 0, math.radians(cap))

def expression(P, e, frame):
    for n, f in P['faces'].items():
        f.hide_render = (n != e); f.keyframe_insert('hide_render', frame=frame)

def marche(P, f0, f1, de, a, cycle=16):
    """Marche de de=(x,y) à a=(x,y) entre les images f0 et f1."""
    R = P['racine']; R.location = (*de, 0); R.keyframe_insert('location', frame=f0); R.location = (*a, 0); R.keyframe_insert('location', frame=f1)
    for f in range(f0, f1 + 1, cycle // 2):
        s = 1 if ((f - f0) // (cycle // 2)) % 2 == 0 else -1
        for c, sg in (('g', 1), ('d', -1)):
            P['jambes'][c].rotation_euler.x = 0.45 * s * sg; P['jambes'][c].keyframe_insert('rotation_euler', frame=f)
            P['bras'][c].rotation_euler.x = -0.4 * s * sg; P['bras'][c].keyframe_insert('rotation_euler', frame=f)
        P['hanches'].location.z = P['hanches'].location.z;
    for c in 'gd':
        for o in (P['jambes'][c], P['bras'][c]):
            o.rotation_euler.x = 0; o.keyframe_insert('rotation_euler', frame=f1 + 2)

# ---------------- décor ----------------
def rue(longueur=70, largeur=7, debut=25):
    sol = mat('paves', None, 0.85, os.path.join(TEX, 'paves.jpg'), (6, 30))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, debut - longueur / 2, 0)); g = bpy.context.object; g.scale = (largeur, longueur, 1)
    bpy.ops.object.transform_apply(scale=True); g.data.materials.append(sol)
    trot = mat('trottoir', None, 0.8, os.path.join(TEX, 'trottoir.jpg'), (2, 20))
    facs = ['fac_a', 'fac_b', 'fac_c', 'fac_d', 'fac_e', 'fac_f']
    TEINTES = [hexc(c) for c in ('#ffd36b', '#7fd1c7', '#ff9f8a', '#9fc6ff', '#ffb35c', '#c9e58a', '#f7a8c8', '#ffe9b0')]
    toit = mat('toit', None, 0.7, os.path.join(TEX, 'toit.jpg'), (2, 1))
    i = 0
    for cote in (-1, 1):
        boite(f'trot{cote}', (1.6, longueur, 0.16), (cote * (largeur / 2 + 0.8), debut - longueur / 2, 0.08), trot, None, 0)
        y = debut
        while y > debut - longueur:
            w = 5.0 + (i % 3) * 0.8; h = 11 + (i * 7 % 4) * 1.6
            m = mat(f'fac{i}', None, 0.7, os.path.join(TEX, facs[i % 6] + '.jpg'), teinte=TEINTES[(i * 3) % len(TEINTES)])
            x = cote * (largeur / 2 + 1.6 + 2.5)
            o = boite(f'maison{i}', (5, w, h), (x, y - w / 2, h / 2), m, None, 0)
            uv_boite(o, h)
            boite(f'toit{i}', (5.4, w + 0.2, 0.5), (x, y - w / 2, h + 0.25), toit, None, 0.05)
            y -= w + 0.05; i += 1
    return g

def lumiere(heure='jour', force=5.0, azimut=200):
    w = bpy.context.scene.world or bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True
    n = w.node_tree.nodes; n.clear()
    sky = n.new('ShaderNodeTexSky'); bg = n.new('ShaderNodeBackground'); out = n.new('ShaderNodeOutputWorld')
    try: sky.sky_type = 'NISHITA'
    except Exception: pass
    elev = {'jour': 35, 'dore': 6, 'couchant': 2}[heure]
    try: sky.sun_elevation = math.radians(elev); sky.sun_rotation = math.radians(azimut); sky.sun_intensity = 0.6
    except Exception: pass
    bg.inputs['Strength'].default_value = 0.6 if heure != 'jour' else 0.4
    w.node_tree.links.new(sky.outputs['Color'], bg.inputs['Color']); w.node_tree.links.new(bg.outputs['Background'], out.inputs['Surface'])
    s = bpy.data.lights.new('soleil', 'SUN'); s.energy = force; s.angle = math.radians(3)
    s.color = {'jour': (1, 0.96, 0.9), 'dore': (1, 0.72, 0.42), 'couchant': (1, 0.55, 0.45)}[heure]
    so = bpy.data.objects.new('soleil', s); bpy.context.collection.objects.link(so)
    so.rotation_euler = (math.radians(90 - max(elev, 42)), 0, math.radians(azimut))
    return so

def camera(pos, vise, focale=50, ouverture=2.8, mise_au_point=None):
    c = bpy.data.cameras.new('cam'); c.lens = focale; o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o)
    o.location = pos; bpy.context.scene.camera = o
    t = pivot('cible', vise); tr = o.constraints.new('TRACK_TO'); tr.target = t; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    c.dof.use_dof = True; c.dof.aperture_fstop = ouverture
    c.dof.focus_distance = mise_au_point or math.dist(pos, vise)
    return o, t

def appoint(pos, vise, energie=120, taille=2.5, couleur=(1, 0.88, 0.78)):
    l = bpy.data.lights.new('appoint', 'AREA'); l.energy = energie; l.size = taille; l.color = couleur
    o = bpy.data.objects.new('appoint', l); bpy.context.collection.objects.link(o); o.location = pos
    t = pivot('cible_app', vise); tr = o.constraints.new('TRACK_TO'); tr.target = t; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    return o

def rendu_reglages(l=720, h=1280, ech=24):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = ech
    sc.cycles.use_denoising = True; sc.render.resolution_x = l; sc.render.resolution_y = h; sc.render.fps = 30
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.cycles.max_bounces = 4

# ---------------- habillage de la rue (accessoires, figurants, atmosphère) ----------------
def cylindre(nom, r, h, pos, m, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=pos, vertices=verts); o = bpy.context.object; o.name = nom
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o

def lampadaire(nom, x, y):
    noir = bpy.data.materials.get('fonte') or mat('fonte', hexc('#1d2024'), 0.4)
    verre = bpy.data.materials.get('lanterne') or mat('lanterne', hexc('#ffe2a8'), 0.2, emission=(hexc('#ffcf80'), 6))
    cylindre(nom + 'p', 0.06, 3.4, (x, y, 1.7), noir); cylindre(nom + 'b', 0.14, 0.3, (x, y, 0.15), noir)
    boite(nom + 'l', (0.26, 0.26, 0.36), (x, y, 3.55), verre, None, 0.02); boite(nom + 't', (0.36, 0.36, 0.08), (x, y, 3.78), noir, None, 0.02)

def store(nom, x, y, larg, cote, couleurs=('#c0392b', '#f4efe6')):
    # store rayé au-dessus d'une vitrine, incliné vers la rue
    for i in range(int(larg / 0.3)):
        m = bpy.data.materials.get('store' + couleurs[i % 2]) or mat('store' + couleurs[i % 2], hexc(couleurs[i % 2]), 0.8)
        o = boite(f'{nom}{i}', (1.1, 0.3, 0.04), (x - cote * 0.55, y - larg / 2 + 0.15 + i * 0.3, 3.0), m, None, 0.005)
        o.rotation_euler = (0, -cote * 0.35, 0)
    boite(nom + 'f', (0.06, larg, 0.25), (x - cote * 1.08, y, 2.72), bpy.data.materials['store' + couleurs[0]], None, 0.01)

def guirlande(nom, y, x0, x1, z=5.5, n=18):
    fil = bpy.data.materials.get('fil') or mat('fil', hexc('#222222'), 0.5)
    cols = ['#e74c3c', '#f1c40f', '#3498db', '#2ecc71', '#e67e22', '#9b59b6']
    for i in range(n):
        u = (i + 0.5) / n; x = x0 + (x1 - x0) * u; zz = z - 0.6 * math.sin(math.pi * u)
        m = bpy.data.materials.get('fan' + cols[i % 6]) or mat('fan' + cols[i % 6], hexc(cols[i % 6]), 0.7)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.16, depth=0.03, location=(x, y, zz - 0.15), rotation=(math.pi / 2, 0, 0))
        o = bpy.context.object; o.scale = (1, 1.5, 1); o.data.materials.append(m)
    bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0)); c = bpy.context.object; c.name = nom
    sp = c.data.splines[0]; p0, p1 = sp.bezier_points
    p0.co = (x0, y, z); p1.co = (x1, y, z); p0.handle_right = ((x0 * 2 + x1) / 3, y, z - 0.8); p1.handle_left = ((x0 + x1 * 2) / 3, y, z - 0.8)
    p0.handle_left = p0.co; p1.handle_right = p1.co; c.data.bevel_depth = 0.008; c.data.materials.append(fil)

def pot_fleurs(nom, x, y):
    terre = bpy.data.materials.get('pot') or mat('pot', hexc('#b5562f'), 0.8)
    vert = bpy.data.materials.get('feuille') or mat('feuille', hexc('#3f8a3a'), 0.7)
    cylindre(nom + 'p', 0.22, 0.4, (x, y, 0.36), terre)
    for i, (dx, dy) in enumerate(((0, 0), (0.1, 0.08), (-0.1, 0.06), (0.05, -0.1))):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.17, location=(x + dx, y + dy, 0.66), subdivisions=1); o = bpy.context.object; o.data.materials.append(vert)
    rouge = bpy.data.materials.get('fleur') or mat('fleur', hexc('#e8457a'), 0.6)
    for dx, dy in ((0.06, 0.02), (-0.08, -0.04), (0.0, 0.1)):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.055, location=(x + dx, y + dy, 0.82), subdivisions=1); bpy.context.object.data.materials.append(rouge)

def banc(nom, x, y, rot=0):
    bois = bpy.data.materials.get('bois') or mat('bois', hexc('#8a5a34'), 0.7)
    fonte = bpy.data.materials.get('fonte') or mat('fonte', hexc('#1d2024'), 0.4)
    objs = [boite(nom + 's', (1.6, 0.45, 0.06), (x, y, 0.45), bois, None, 0.01), boite(nom + 'd', (1.6, 0.06, 0.4), (x, y + 0.22, 0.72), bois, None, 0.01)]
    for dx in (-0.7, 0.7): objs.append(boite(nom + f'p{dx}', (0.06, 0.45, 0.45), (x + dx, y, 0.22), fonte, None, 0.01))
    for o in objs:
        o.rotation_euler.z = rot

def habiller_rue(largeur=7, debut=25, longueur=70, graine=3):
    rnd = random.Random(graine)
    bx = largeur / 2 + 1.6  # façades
    y = debut - 3
    i = 0
    while y > debut - longueur:
        for cote in (-1, 1):
            if rnd.random() < 0.55: lampadaire(f'lamp{i}{cote}', cote * (largeur / 2 + 0.9), y)
            if rnd.random() < 0.5: store(f'store{i}{cote}', cote * bx, y - 1.5, 2.4, cote, rnd.choice([('#c0392b', '#f4efe6'), ('#2e6f8e', '#f4efe6'), ('#3d7a4a', '#f2e8c9')]))
            if rnd.random() < 0.6: pot_fleurs(f'pot{i}{cote}', cote * (bx - 0.35), y - 3.3)
            if rnd.random() < 0.6: enseigne(f'ens{i}{cote}', cote * bx, y - 4.6, cote, rnd.choice(['#c0392b', '#2e6f8e', '#3d7a4a', '#8e44ad', '#d35400']))
            if rnd.random() < 0.35: velo(f'velo{i}{cote}', cote * (bx - 0.5), y - 5.6, rnd.uniform(-0.2, 0.2))
        if i % 2 == 0: guirlande(f'guir{i}', y - 2, -bx, bx, 6.2 + rnd.uniform(-0.6, 0.6))
        y -= 7; i += 1
    banc('banc1', -(largeur / 2 + 1.0), -6, math.pi / 2)
    tour('tourA', 0, debut - longueur - 3, 30, '#e8b04a'); tour('tourB', 0, debut + 3, 26, '#d9735a')
    tour('tourC', -12, debut - longueur * 0.6, 34, '#7fb7d6'); tour('tourD', 13, debut - longueur * 0.35, 30, '#f0c75e')

def velo(nom, x, y, rot=0):
    cad = bpy.data.materials.get('velo') or mat('velo', hexc('#c0392b'), 0.35); pneu = bpy.data.materials.get('pneu') or mat('pneu', hexc('#1b1b1b'), 0.6)
    parts = []
    for dy in (-0.5, 0.5):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.035, location=(0, dy, 0.34), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; o.data.materials.append(pneu); parts.append(o)
    for (a, b) in (((0, -0.5, 0.34), (0, 0.1, 0.75)), ((0, 0.1, 0.75), (0, 0.5, 0.34)), ((0, -0.35, 0.8), (0, 0.15, 0.78)), ((0, -0.5, 0.34), (0, -0.4, 0.9))):
        mid = [(p + q) / 2 for p, q in zip(a, b)]; L = math.dist(a, b)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=L, location=mid, vertices=8); o = bpy.context.object
        o.rotation_euler = (math.atan2(b[1] - a[1], b[2] - a[2]) * -1, 0, 0); o.data.materials.append(cad); parts.append(o)
    piv = pivot(nom, (0, 0, 0))
    for o in parts: o.parent = piv
    piv.location = (x, y, 0); piv.rotation_euler.z = rot

def enseigne(nom, x, y, cote, couleur, texte_couleur='#f4efe6'):
    m = bpy.data.materials.get('ens' + couleur) or mat('ens' + couleur, hexc(couleur), 0.5); fer = bpy.data.materials.get('fonte') or mat('fonte', hexc('#1d2024'), 0.4)
    boite(nom + 'b', (0.9, 0.05, 0.05), (x - cote * 0.45, y, 3.9), fer, None, 0)
    boite(nom + 'p', (0.7, 0.08, 0.55), (x - cote * 0.55, y, 3.55), m, None, 0.02)
    boite(nom + 'c', (0.5, 0.09, 0.08), (x - cote * 0.55, y, 3.55), bpy.data.materials.get('enst') or mat('enst', hexc(texte_couleur), 0.5), None, 0.01)

def tour(nom, x, y, h=26, couleur='#e8b04a'):
    m = mat(nom + 'm', hexc(couleur), 0.7); toitm = mat(nom + 't', hexc('#2f4f6f'), 0.5); cad = mat(nom + 'c', hexc('#f4efe6'), 0.4)
    boite(nom + 'f', (5, 5, h), (x, y, h / 2), m, None, 0.05)
    boite(nom + 'h', (5.4, 5.4, 0.5), (x, y, h * 0.62), cad, None, 0.03)
    for dy in (-2.52, 2.52): cylindre(nom + f'cad{dy}', 1.2, 0.12, (x, y + dy, h * 0.78), cad, 32).rotation_euler.x = math.pi / 2
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=3.9, depth=7, location=(x, y, h + 3.5), rotation=(0, 0, math.pi / 4)); o = bpy.context.object; o.data.materials.append(toitm)

FIG_COULEURS = ['#c0392b', '#2980b9', '#27ae60', '#8e44ad', '#d35400', '#16a085', '#7f8c8d', '#e1b12c']
def figurants(n=10, zone=((-2.8, 2.8), (-30, -6)), graine=5, exprs=('neutre', 'sourire', 'pensif'), prefixe=None):
    rnd = random.Random(graine); L = []
    for i in range(n):
        P = perso(f'{prefixe or "fig" + str(graine)}_{i}', peau=rnd.choice(['#f2c4a0', '#e0a77e', '#a86f4c', '#f6d3b5', '#7a4a2e']), haut=rnd.choice(FIG_COULEURS), bas=rnd.choice(['#2d3142', '#4a3b2e', '#3a4a5a']),
                  cheveux=rnd.choice(['#2a1a10', '#5a3420', '#b5843f', '#1e1a18', '#d8d4ce']), coiffure=rnd.choice(['courte', 'chignon', 'longue', 'boucles']),
                  taille=rnd.choice([0.78, 1.0, 1.0, 1.05]), expr=rnd.choice(exprs))
        x, y = rnd.uniform(*zone[0]), rnd.uniform(*zone[1]); cap = rnd.choice([0, 180]) + rnd.uniform(-25, 25)
        place(P, x, y, cap); P['dir'] = cap; L.append(P)
    return L

def faire_marcher(P, f0, f1, vitesse=1.2, fps=24):
    cap = math.radians(P['dir']); R = P['racine']; x, y, _ = R.location
    d = vitesse * (f1 - f0) / fps; dx, dy = -math.sin(cap) * d * -1, -math.cos(cap) * d
    marche(P, f0, f1, (x, y), (x + math.sin(cap) * d, y - math.cos(cap) * d))

def atmosphere(brume=0.55, couleur=(1.0, 0.86, 0.72), lueur=True, debut=6, fin=60):
    """Brume de profondeur (passe Mist) + halo lumineux (Glare Fog Glow) dans le compositeur."""
    sc = bpy.context.scene; vl = sc.view_layers[0]; vl.use_pass_mist = True
    w = sc.world; w.mist_settings.start = debut; w.mist_settings.depth = fin; w.mist_settings.falloff = 'QUADRATIC'
    nt = bpy.data.node_groups.new('compo', 'CompositorNodeTree'); sc.compositing_node_group = nt
    nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    n = nt.nodes; L = nt.links
    rl = n.new('CompositorNodeRLayers')
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = brume
    L.new(rl.outputs['Mist'], mul.inputs[0])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MIX'
    L.new(mul.outputs[0], mix.inputs[0]); L.new(rl.outputs['Image'], mix.inputs[6]); mix.inputs[7].default_value = (*couleur, 1)
    src = mix.outputs[2]
    if lueur:
        g = n.new('CompositorNodeGlare')
        try: g.inputs['Type'].default_value = 'Fog Glow'
        except Exception as e: print('glare type', e)
        g.inputs['Threshold'].default_value = 0.85; g.inputs['Strength'].default_value = 0.6
        L.new(src, g.inputs['Image']); src = g.outputs[0]
    sat = bpy.context.scene.get('saturation', 1.0)
    if sat != 1.0:
        hs = n.new('CompositorNodeHueSat')
        try: hs.inputs['Saturation'].default_value = sat
        except Exception as e: print('huesat', e)
        L.new(src, hs.inputs['Image']); src = hs.outputs[0]
    out = n.new('NodeGroupOutput'); L.new(src, out.inputs[0])
