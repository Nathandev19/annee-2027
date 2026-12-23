# Studio Blender « persos en blocs » (style des comptes « Dans cette ville »).
# Bibliothèque : décors simples texturés + persos en blocs avec visages interchangeables.
import bpy, math, os
ICI = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(ICI, '..', 'studio3d', 'tex')
VIS = os.path.join(ICI, 'visages')

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils; addon_utils.enable('cycles')

def mat(nom, couleur, rough=0.6, img=None, rep=(1, 1), emission=None):
    m = bpy.data.materials.new(nom); m.use_nodes = True
    n = m.node_tree.nodes; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*couleur, 1) if couleur else (1, 1, 1, 1)
    b.inputs['Roughness'].default_value = rough
    if img:
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True)
        if rep != (1, 1):
            tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (rep[0], rep[1], 1)
            m.node_tree.links.new(tc.outputs['UV'], mp.inputs['Vector']); m.node_tree.links.new(mp.outputs['Vector'], t.inputs['Vector'])
        m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if emission:
        b.inputs['Emission Color'].default_value = (*emission[0], 1); b.inputs['Emission Strength'].default_value = emission[1]
    return m

def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def boite(nom, dims, pos, m, parent=None, biseau=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos); o = bpy.context.object; o.name = nom
    o.scale = dims; bpy.ops.object.transform_apply(scale=True)
    if biseau:
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = biseau; bv.segments = 3
        bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def pivot(nom, pos, parent=None):
    e = bpy.data.objects.new(nom, None); e.location = pos; bpy.context.collection.objects.link(e)
    if parent: e.parent = parent
    return e

def uv_boite(o, taille=1.0):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=taille); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)

# ---------------- persos ----------------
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
    # cheveux en blocs
    if coiffure != 'chauve':
        boite(nom + '_cv1', (hd * 1.16, hd * 1.08, hd * 0.3), (0, 0.02 * k, hz + hd * 0.42), mch, cou, 0.05 * k)
        boite(nom + '_cv2', (hd * 1.16, hd * 0.5, hd * 0.75), (0, hd * 0.32, hz + 0.08 * k), mch, cou, 0.05 * k)  # arrière
        for i, (x, y) in enumerate(((-0.16, -0.12), (0.14, -0.05), (-0.02, 0.12), (0.18, 0.16))):
            boite(nom + f'_mch{i}', (hd * 0.38, hd * 0.38, hd * 0.12), (x * k, y * k, hz + hd * 0.6), mch, cou, 0.04 * k)
        if coiffure in ('courte', 'meche'):
            boite(nom + '_cv3', (hd * 0.7, hd * 0.18, hd * 0.22), (-0.06 * k, -hd * 0.48, hz + hd * 0.3), mch, cou, 0.04 * k)  # mèche
        if coiffure == 'longue':
            for x in (-1, 1): boite(nom + f'_cv4{x}', (hd * 0.2, hd * 0.9, hd * 1.1), (x * hd * 0.58, 0.05 * k, hz - 0.08 * k), mch, cou, 0.04 * k)
        if coiffure == 'chignon':
            boite(nom + '_cv5', (hd * 0.45, hd * 0.45, hd * 0.35), (0, 0.05 * k, hz + hd * 0.72), mch, cou, 0.08 * k)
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
    toit = mat('toit', None, 0.7, os.path.join(TEX, 'toit.jpg'), (2, 1))
    i = 0
    for cote in (-1, 1):
        boite(f'trot{cote}', (1.6, longueur, 0.16), (cote * (largeur / 2 + 0.8), debut - longueur / 2, 0.08), trot, None, 0)
        y = debut
        while y > debut - longueur:
            w = 5.0 + (i % 3) * 0.8; h = 7.5 + (i * 7 % 4) * 1.2
            m = mat(f'fac{i}', None, 0.7, os.path.join(TEX, facs[i % 6] + '.jpg'))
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
