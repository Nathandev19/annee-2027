# Décor « ville européenne » style Moussa City : façades parisiennes colorées avec vraie géométrie (fenêtres,
# volets, balcons, corniches, toits mansardés, lucarnes, tourelle), boutiques à store, lanternes, pavés, accessoires.
# Unités : studs Roblox (M studs = 1 mètre). Les persos font ~5 studs.
import bpy, math, random, os
from mathutils import Vector

M = 3.4  # studs par mètre
ICI = os.path.dirname(os.path.abspath(__file__))

_mats = {}


def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mat(nom, couleur, rough=0.75, metal=0.0, emission=None, spec=0.3, grain=0.0, noise_scale=0.8):
    """Matériau simple ; grain > 0 ajoute une variation de teinte procédurale (enduit, pierre)."""
    if nom in _mats: return _mats[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    try: b.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    if grain > 0:
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = noise_scale; nz.inputs['Detail'].default_value = 4; nz.inputs['Roughness'].default_value = 0.6
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*[c * (1 - grain) for c in couleur], 1)
        ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + grain)) for c in couleur], 1)
        nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.15 * grain * 4
        nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = noise_scale * 12; nz2.inputs['Detail'].default_value = 6
        nt.links.new(tc.outputs['Object'], nz2.inputs['Vector']); nt.links.new(nz2.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    else:
        b.inputs['Base Color'].default_value = (*couleur, 1)
    if emission:
        b.inputs['Emission Color'].default_value = (*emission[0], 1); b.inputs['Emission Strength'].default_value = emission[1]
    _mats[nom] = m; return m


def mat_verre(nom='verre', transparent=False):
    """Vitre : opaque bleutée réfléchissante par défaut (fenêtres), transparente pour les vitrines (coûteux : peu de surfaces)."""
    if nom in _mats: return _mats[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.6, 0.72, 0.84, 1); b.inputs['Roughness'].default_value = 0.1; b.inputs['Metallic'].default_value = 0.3
    try: b.inputs['Specular IOR Level'].default_value = 0.8
    except Exception: pass
    if transparent:  # la vraie transparence (BLENDED) multiplie le temps de rendu par 6 : vitrine = verre sombre, étalage devant
        b.inputs['Base Color'].default_value = (0.22, 0.28, 0.34, 1); b.inputs['Metallic'].default_value = 0.5; b.inputs['Roughness'].default_value = 0.15
    _mats[nom] = m; return m


def mat_brique(nom='brique', couleur='#c9a98a', mortier='#e4dccb', taille=0.22):
    """Mur de briques apparentes (projection façade XZ) avec relief des joints ; taille = hauteur d'une brique en m."""
    if nom in _mats: return _mats[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / (taille * M),) * 3
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(mp.outputs['Vector'], sep.inputs['Vector'])
    comb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sep.outputs['Z'], comb.inputs['Y'])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(sep.outputs['Y'], ad.inputs[0]); nt.links.new(sep.outputs['X'], ad.inputs[1]); nt.links.new(ad.outputs[0], comb.inputs['X'])
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = 0.06; br.inputs['Mortar Smooth'].default_value = 0.3
    br.inputs['Brick Width'].default_value = 2.1; br.inputs['Row Height'].default_value = 1.0; br.inputs['Bias'].default_value = 0.0; br.offset = 0.5
    c = hexc(couleur); br.inputs['Color1'].default_value = (*c, 1); br.inputs['Color2'].default_value = (*[x * 0.86 for x in c], 1); br.inputs['Mortar'].default_value = (*hexc(mortier), 1)
    nt.links.new(comb.outputs['Vector'], br.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 5; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 0.3
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.78, 0.76, 0.72, 1); ramp.color_ramp.elements[1].color = (1.1, 1.08, 1.04, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(br.outputs['Color'], mix.inputs[6]); nt.links.new(ramp.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.85
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; bump.inputs['Distance'].default_value = 0.4
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(br.outputs['Fac'], inv.inputs[1]); nt.links.new(inv.outputs[0], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    _mats[nom] = m; return m



TEX = os.path.join(ICI, 'textures')
def mat_pbr(nom, dossier, echelle=2.0, teinte=None, mur=True, relief=0.6, rough=None, sat=1.0, lum=1.0):
    """Matériau à textures réelles (CC0 Poly Haven) : couleur (teintée si teinte), rugosité, relief par carte de déplacement.
    echelle = taille d'une tuile en mètres. mur=True projette sur la façade (X+Y, Z), sinon au sol (X, Y)."""
    if nom in _mats: return _mats[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    if mur:
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(sep.outputs['X'], ad.inputs[0]); nt.links.new(sep.outputs['Y'], ad.inputs[1])
        nt.links.new(ad.outputs[0], comb.inputs['X']); nt.links.new(sep.outputs['Z'], comb.inputs['Y'])
    else:
        nt.links.new(sep.outputs['X'], comb.inputs['X']); nt.links.new(sep.outputs['Y'], comb.inputs['Y'])
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / (echelle * M),) * 3; nt.links.new(comb.outputs['Vector'], mp.inputs['Vector'])
    def img(fichier, non_color=True):
        chemin = os.path.join(TEX, dossier, fichier)
        for ext in ('.jpg', '.png'):
            if os.path.exists(chemin + ext): chemin += ext; break
        else: return None
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(chemin, check_existing=True)
        if non_color: t.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    d = img('Diffuse', non_color=False)
    hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = lum
    nt.links.new(d.outputs['Color'], hs.inputs['Color']); src = hs.outputs['Color']
    if teinte:
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1.0
        mix.inputs[7].default_value = (*teinte, 1); nt.links.new(src, mix.inputs[6]); src = mix.outputs[2]
    nt.links.new(src, b.inputs['Base Color'])
    r = img('Rough')
    if rough is not None: b.inputs['Roughness'].default_value = rough
    elif r: nt.links.new(r.outputs['Color'], b.inputs['Roughness'])
    h = img('Displacement')
    if h and relief > 0:
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = relief; bump.inputs['Distance'].default_value = 0.15
        nt.links.new(h.outputs['Color'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    try: b.inputs['Specular IOR Level'].default_value = 0.3
    except Exception: pass
    _mats[nom] = m; return m


def mat_enduit_tex(nom, couleur):
    """Enduit de façade teinté : stuc réel multiplié par la couleur de la façade, bas du mur sali."""
    if nom in _mats: return _mats[nom]
    col = hexc(couleur) if isinstance(couleur, str) else couleur
    m = mat_pbr(nom, 'white_stucco', echelle=3.0, teinte=tuple(min(1, c * 1.25) for c in col), relief=0.08, lum=1.55, sat=0.0)  # texture en gris x couleur de façade
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    # salissure du bas (z objet) multipliée sur la couleur de base existante
    lien = [l for l in nt.links if l.to_socket == b.inputs['Base Color']][0]; src = lien.from_socket; nt.links.remove(lien)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    zr = nt.nodes.new('ShaderNodeMapRange'); zr.inputs['From Min'].default_value = -0.2 * M; zr.inputs['From Max'].default_value = 2.6 * M
    zr.inputs['To Min'].default_value = 0.86; zr.inputs['To Max'].default_value = 1.0; nt.links.new(sep.outputs['Z'], zr.inputs['Value'])
    gris = nt.nodes.new('ShaderNodeCombineColor')
    for i in range(3): nt.links.new(zr.outputs['Result'], gris.inputs[i])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1.0
    nt.links.new(src, mix.inputs[6]); nt.links.new(gris.outputs['Color'], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    return m


def mat_enduit(nom, couleur):
    """Enduit de façade : variation de teinte, léger relief, bas du mur sali (gradient sur Z) et traînées sous les saillies."""
    if nom in _mats: return _mats[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    col = hexc(couleur) if isinstance(couleur, str) else couleur
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 5; nz.inputs['Roughness'].default_value = 0.65
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*[c * 0.86 for c in col], 1); ramp.color_ramp.elements[1].color = (*[min(1, c * 1.08) for c in col], 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    # salissure : plus sombre et plus terne près du sol (z monde) + traînées verticales
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    zr = nt.nodes.new('ShaderNodeMapRange'); zr.inputs['From Min'].default_value = -0.2 * M; zr.inputs['From Max'].default_value = 3.0 * M
    zr.inputs['To Min'].default_value = 0.62; zr.inputs['To Max'].default_value = 1.0; nt.links.new(sep.outputs['Z'], zr.inputs['Value'])
    tr = nt.nodes.new('ShaderNodeTexNoise'); tr.inputs['Scale'].default_value = 1.2; tr.inputs['Detail'].default_value = 3
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 0.08); nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], tr.inputs['Vector'])
    trr = nt.nodes.new('ShaderNodeMapRange'); trr.inputs['From Min'].default_value = 0.35; trr.inputs['From Max'].default_value = 0.75; trr.inputs['To Min'].default_value = 0.88; trr.inputs['To Max'].default_value = 1.0
    nt.links.new(tr.outputs['Fac'], trr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; nt.links.new(zr.outputs['Result'], mul.inputs[0]); nt.links.new(trr.outputs['Result'], mul.inputs[1])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1.0
    gris = nt.nodes.new('ShaderNodeCombineColor'); nt.links.new(mul.outputs[0], gris.inputs[0]); nt.links.new(mul.outputs[0], gris.inputs[1]); nt.links.new(mul.outputs[0], gris.inputs[2])
    nt.links.new(ramp.outputs['Color'], mix.inputs[6]); nt.links.new(gris.outputs['Color'], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    try: b.inputs['Specular IOR Level'].default_value = 0.2
    except Exception: pass
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; bump.inputs['Distance'].default_value = 0.3
    nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 6; nz2.inputs['Detail'].default_value = 7
    nt.links.new(tc.outputs['Object'], nz2.inputs['Vector']); nt.links.new(nz2.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    _mats[nom] = m; return m


def mat_pierre(nom='pierre_claire', couleur='#e6dcc6'):
    """Pierre de taille : blocs avec joints discrets + grain."""
    if nom in _mats: return _mats[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / (0.45 * M), 1 / (0.45 * M), 1 / (0.45 * M))
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    # on projette selon XZ (façade) : on échange Y et Z via un Separate/Combine
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(mp.outputs['Vector'], sep.inputs['Vector'])
    comb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sep.outputs['X'], comb.inputs['X']); nt.links.new(sep.outputs['Z'], comb.inputs['Y'])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(sep.outputs['Y'], ad.inputs[0]); nt.links.new(sep.outputs['X'], ad.inputs[1]); nt.links.new(ad.outputs[0], comb.inputs['X'])
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = 0.025; br.inputs['Brick Width'].default_value = 2.2; br.inputs['Row Height'].default_value = 1.0
    c = hexc(couleur); br.inputs['Color1'].default_value = (*c, 1); br.inputs['Color2'].default_value = (*[x * 0.92 for x in c], 1); br.inputs['Mortar'].default_value = (*[x * 0.75 for x in c], 1)
    nt.links.new(comb.outputs['Vector'], br.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 4; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 0.25
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.8, 0.78, 0.72, 1); ramp.color_ramp.elements[1].color = (1.1, 1.08, 1.02, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(br.outputs['Color'], mix.inputs[6]); nt.links.new(ramp.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.85
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(br.outputs['Fac'], inv.inputs[1]); nt.links.new(inv.outputs[0], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    _mats[nom] = m; return m


def mat_paves(nom='paves'):
    """Pavés bombés (cellules Voronoï, taille et teinte variées), joints sombres, légère patine."""
    if nom in _mats: return _mats[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / (0.5 * M), 1 / (0.5 * M), 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'F1'; vo.distance = 'EUCLIDEAN'; vo.inputs['Randomness'].default_value = 0.45
    nt.links.new(mp.outputs['Vector'], vo.inputs['Vector'])
    # bosse : 1 - distance au centre de la cellule (dôme), joints = là où la distance est grande
    dome = nt.nodes.new('ShaderNodeMath'); dome.operation = 'SUBTRACT'; dome.inputs[0].default_value = 1.0
    nt.links.new(vo.outputs['Distance'], dome.inputs[1])
    joint = nt.nodes.new('ShaderNodeValToRGB'); joint.color_ramp.elements[0].position = 0.42; joint.color_ramp.elements[1].position = 0.6
    joint.color_ramp.elements[0].color = (0, 0, 0, 1); joint.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(dome.outputs[0], joint.inputs['Fac'])
    # teinte par pavé : gris chaud clair -> beige -> gris moyen
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.55, 0.5, 0.46, 1); cr.color_ramp.elements[1].color = (0.8, 0.74, 0.66, 1)
    e = cr.color_ramp.elements.new(0.5); e.color = (0.7, 0.64, 0.62, 1)
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(vo.outputs['Color'], sep.inputs['Color']); nt.links.new(sep.outputs['Red'], cr.inputs['Fac'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[6].default_value = (0.2, 0.18, 0.16, 1)
    nt.links.new(joint.outputs['Color'], mix.inputs[0]); nt.links.new(cr.outputs['Color'], mix.inputs[7])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.5; nz.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mix2 = nt.nodes.new('ShaderNodeMix'); mix2.data_type = 'RGBA'; mix2.blend_type = 'MULTIPLY'; mix2.inputs[0].default_value = 0.4
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.75, 0.74, 0.66, 1); ramp.color_ramp.elements[1].color = (1.1, 1.06, 1.0, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(mix.outputs[2], mix2.inputs[6]); nt.links.new(ramp.outputs['Color'], mix2.inputs[7])
    nt.links.new(mix2.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.42
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 1.0; bump.inputs['Distance'].default_value = 0.8
    sm = nt.nodes.new('ShaderNodeMath'); sm.operation = 'SMOOTH_MIN'; sm.inputs[1].default_value = 0.65; sm.inputs[2].default_value = 0.15
    nt.links.new(dome.outputs[0], sm.inputs[0]); nt.links.new(sm.outputs[0], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    _mats[nom] = m; return m


def boite(nom, dims, pos, m, rot=(0, 0, 0), biseau=0.0, parent=None, lisse=False):
    me = bpy.data.meshes.new(nom)
    sx, sy, sz = dims[0] / 2, dims[1] / 2, dims[2] / 2
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f); me.update(); me.materials.append(m)
    uv = me.uv_layers.new(name='UVMap'); quad = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for p in me.polygons:
        # face avant (-Y) : UV droit (u vers +X, v vers +Z) ; les autres faces : projection simple
        for k, li in enumerate(p.loop_indices):
            vx, vy, vz = me.vertices[me.loops[li].vertex_index].co
            if abs(p.normal.y) > 0.5: uv.data[li].uv = ((vx + sx) / (2 * sx) if p.normal.y < 0 else (sx - vx) / (2 * sx), (vz + sz) / (2 * sz))
            elif abs(p.normal.x) > 0.5: uv.data[li].uv = ((vy + sy) / (2 * sy), (vz + sz) / (2 * sz))
            else: uv.data[li].uv = ((vx + sx) / (2 * sx), (vy + sy) / (2 * sy))
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
    o.location = pos; o.rotation_euler = rot
    if biseau:
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = biseau; bv.segments = 2
        for p in me.polygons: p.use_smooth = True
        try: me.use_auto_smooth = True
        except Exception: pass
        o.modifiers.new('sm', 'SMOOTH_BY_ANGLE') if hasattr(bpy.types, 'SmoothByAngleModifier') else None
    if parent: o.parent = parent
    return o


def cylindre(nom, r, h, pos, m, verts=20, rot=(0, 0, 0), r2=None, parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2, depth=h, location=pos, rotation=rot)
    o = bpy.context.object; o.name = nom; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o


# ------------------------------------------------------------------ façade
PALETTE = ['#e8b55a', '#5fa9a0', '#f1e2c2', '#d98a70', '#8fb8d8', '#efd27a', '#9fbd88', '#d9a3aa', '#e6a24e', '#6f9fc0', '#f3e8d6', '#c9b07a']


def facade(nom, x, y, larg, etages=4, couleur='#e8c170', cap=0, rnd=None, boutique=True, store=('#c0392b', '#f3ece0'), enseigne=None, porte_affiche=None, tourelle=False, horloge=False, mur='enduit', pots=True):
    """Façade le long de l'axe X (devant = -Y) de largeur larg (studs), posée en (x, y) au niveau du sol, tournée de cap degrés."""
    rnd = rnd or random.Random(nom)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R)
    R.location = (x, y, 0); R.rotation_euler = (math.radians(rnd.uniform(-1.0, 1.0)), math.radians(rnd.uniform(-1.4, 1.4)), math.radians(cap))
    col = hexc(couleur)
    enduit = mat_pbr('brique_claire', 'castle_brick_02_white', echelle=3.2, relief=0.4, lum=1.6, sat=0.4) if mur == 'brique' else mat_enduit_tex('enduit_' + couleur, col)
    pierre = mat_pbr('pierre_taille', 'large_sandstone_blocks_01', echelle=2.4, teinte=(1.08, 1.0, 0.88), relief=0.35, lum=1.65, sat=0.55)
    blanc = mat('blanc_cadre', hexc('#f4f1ea'), 0.6)
    trim = mat('trim_creme', hexc('#f3ecdc'), 0.75)
    arches = rnd.random() < 0.45
    fonte = mat('fonte', hexc('#23262b'), 0.45, 0.6)
    zinc = rnd.choice([mat_pbr('tuiles_tex', 'clay_roof_tiles_02', echelle=2.0, relief=0.6, sat=0.8), mat('zinc', hexc('#6b7480'), 0.5, 0.3, grain=0.05), mat_pbr('tuiles_tex', 'clay_roof_tiles_02', echelle=2.0, relief=0.6, sat=0.8), mat_pbr('ardoise_tex', 'roof_slates_02', echelle=2.0, relief=0.6, lum=0.7), mat_pbr('tuiles_brunes_tex', 'roof_tiles_14', echelle=2.0, relief=0.6)])
    bois = mat_pbr('bois_planches', 'dark_wooden_planks', echelle=1.2, relief=0.4)
    verre = mat_verre()
    emb = mat('emb_' + couleur, tuple(c * 0.42 for c in col), 0.8)
    volet = mat('volet_' + couleur, tuple(min(1, c * 0.55 + 0.05) for c in hexc(rnd.choice(['#2f6b5e', '#8a3b3b', '#3b5a8a', '#4f6b3a', '#6d4b8a']))), 0.7)
    prof = 7 * M
    h_rdc = 4.2 * M; h_et = 3.0 * M; h_tot = h_rdc + etages * h_et
    # mur principal
    boite(nom + '_mur', (larg, prof, h_tot), (0, prof / 2, h_tot / 2), enduit, parent=R)
    # rez-de-chaussée en pierre
    boite(nom + '_rdc', (larg + 0.08, 0.2 * M, h_rdc), (0, -0.04 * M, h_rdc / 2), enduit if mur == 'brique' else pierre, parent=R)
    # corniches entre étages
    for e in range(etages + 1):
        z = h_rdc + e * h_et
        boite(nom + f'_corn{e}', (larg + 0.2 * M, 0.3 * M, 0.18 * M), (0, -0.12 * M, z), trim, parent=R, biseau=0.03 * M)
    # chaînes d'angle (quoins)
    for sx in (-1, 1):
        for i in range(int(h_tot / (0.6 * M))):
            if i % 2 == 0 and mur == 'brique':
                boite(nom + f'_quoin{sx}{i}', (0.45 * M, 0.12 * M, 0.5 * M), (sx * (larg / 2 - 0.2 * M), -0.04 * M, 0.3 * M + i * 0.6 * M), pierre, parent=R)
    # descentes d'eau en zinc aux deux bords
    for sx in (-1, 1):
        cylindre(nom + f'_gout{sx}', 0.07 * M, h_tot, (sx * (larg / 2 - 0.5 * M), -0.16 * M, h_tot / 2), zinc, 10, parent=R)
        for zz in (0.35 * M, h_tot * 0.5, h_tot - 0.4 * M):
            boite(nom + f'_goutc{sx}{int(zz)}', (0.22 * M, 0.2 * M, 0.08 * M), (sx * (larg / 2 - 0.5 * M), -0.1 * M, zz), zinc, parent=R)
    # fenêtres des étages
    n_f = max(1, int(larg / (2.6 * M)))
    pas = larg / n_f
    fw_fac = rnd.choice([1.05, 1.15, 1.25, 1.3]) * M
    rideaux = [mat('rideau_' + c, hexc(c), 0.9) for c in ('#efe3cf', '#f3d9c4', '#dfe6ea', '#e9d7a8', '#d9c9d8')]
    for e in range(etages):
        z0 = h_rdc + e * h_et
        for i in range(n_f):
            fx = -larg / 2 + pas * (i + 0.5)
            fw, fh = fw_fac, 2.1 * M
            zc = z0 + 0.35 * M + fh / 2
            # embrasure sombre + vitre
            boite(nom + f'_emb{e}{i}', (fw, 0.3 * M, fh), (fx, 0.05 * M, zc), emb, parent=R)
            if arches:
                cylindre(nom + f'_arc{e}{i}', fw / 2 + 0.15 * M, 0.14 * M, (fx, -0.06 * M, zc + fh / 2), blanc, 24, rot=(math.pi / 2, 0, 0), parent=R)
                cylindre(nom + f'_arcv{e}{i}', fw / 2 - 0.08 * M, 0.3 * M, (fx, 0.1 * M, zc + fh / 2), verre, 24, rot=(math.pi / 2, 0, 0), parent=R)
            ouverte = rnd.random() < 0.18
            if not ouverte: boite(nom + f'_vit{e}{i}', (fw - 0.16 * M, 0.02 * M, fh - 0.16 * M), (fx, 0.1 * M, zc), verre, parent=R)
            if rnd.random() < 0.7: boite(nom + f'_rid{e}{i}', (fw - 0.2 * M, 0.02 * M, fh - 0.2 * M), (fx, 0.16 * M, zc), rnd.choice(rideaux), parent=R)
            if ouverte:  # battant ouvert vers l'extérieur
                boite(nom + f'_batt{e}{i}', (fw / 2 - 0.05 * M, 0.04 * M, fh - 0.1 * M), (fx - fw / 2 - 0.1 * M, -0.3 * M, zc), blanc, rot=(0, 0, math.radians(-70)), parent=R)
            # croisillons
            boite(nom + f'_cr{e}{i}a', (0.05 * M, 0.06 * M, fh - 0.1 * M), (fx, -0.05 * M, zc), blanc, parent=R)
            boite(nom + f'_cr{e}{i}b', (fw - 0.1 * M, 0.06 * M, 0.05 * M), (fx, -0.05 * M, zc + fh * 0.15), blanc, parent=R)
            # cadre blanc
            for dx in (-1, 1): boite(nom + f'_cad{e}{i}{dx}', (0.12 * M, 0.14 * M, fh + 0.2 * M), (fx + dx * (fw / 2 + 0.03 * M), -0.06 * M, zc), blanc, parent=R)
            if not arches: boite(nom + f'_cadh{e}{i}', (fw + 0.36 * M, 0.14 * M, 0.14 * M), (fx, -0.06 * M, zc + fh / 2 + 0.06 * M), blanc, parent=R)
            if not arches: boite(nom + f'_cle{e}{i}', (0.3 * M, 0.16 * M, 0.3 * M), (fx, -0.07 * M, zc + fh / 2 + 0.25 * M), trim, parent=R)  # clé de voûte
            # appui
            boite(nom + f'_app{e}{i}', (fw + 0.4 * M, 0.3 * M, 0.1 * M), (fx, -0.12 * M, zc - fh / 2 - 0.05 * M), trim, parent=R)
            # volets ouverts
            if rnd.random() < 0.6:
                for dx in (-1, 1):
                    boite(nom + f'_vol{e}{i}{dx}', (0.5 * M, 0.06 * M, fh), (fx + dx * (fw / 2 + 0.4 * M), -0.1 * M, zc), volet, parent=R)
            # balcon : fer forgé, pierre à balustres, ou simple garde-corps (varie par fenêtre)
            style_b = rnd.random()
            if e >= 1 and (e == 1 and style_b < 0.6 or style_b < 0.3):
                if style_b < 0.3:  # balustrade en pierre
                    boite(nom + f'_bal{e}{i}', (fw + 0.6 * M, 0.5 * M, 0.1 * M), (fx, -0.25 * M, z0 + 0.3 * M), pierre, parent=R)
                    for k in range(7):
                        bx = fx - (fw + 0.4 * M) / 2 + k * (fw + 0.4 * M) / 6
                        boite(nom + f'_bar{e}{i}{k}', (0.09 * M, 0.09 * M, 0.75 * M), (bx, -0.42 * M, z0 + 0.3 * M + 0.4 * M), pierre, parent=R, biseau=0.02 * M)
                    boite(nom + f'_main{e}{i}', (fw + 0.6 * M, 0.14 * M, 0.08 * M), (fx, -0.42 * M, z0 + 0.3 * M + 0.82 * M), pierre, parent=R)
                elif style_b < 0.75 or e == 1:  # fer forgé
                    boite(nom + f'_bal{e}{i}', (fw + 0.5 * M, 0.45 * M, 0.08 * M), (fx, -0.22 * M, z0 + 0.3 * M), pierre, parent=R)
                    for k in range(9):
                        bx = fx - (fw + 0.4 * M) / 2 + k * (fw + 0.4 * M) / 8
                        boite(nom + f'_bar{e}{i}{k}', (0.035 * M, 0.035 * M, 0.9 * M), (bx, -0.42 * M, z0 + 0.3 * M + 0.45 * M), fonte, parent=R)
                    boite(nom + f'_main{e}{i}', (fw + 0.5 * M, 0.05 * M, 0.05 * M), (fx, -0.42 * M, z0 + 0.3 * M + 0.9 * M), fonte, parent=R)
                else:  # simple garde-corps devant la fenêtre
                    for k in range(5):
                        bx = fx - fw / 2 + k * fw / 4
                        boite(nom + f'_bar{e}{i}{k}', (0.03 * M, 0.03 * M, 0.8 * M), (bx, -0.14 * M, z0 + 0.3 * M + 0.4 * M), fonte, parent=R)
                    boite(nom + f'_main{e}{i}', (fw + 0.1 * M, 0.04 * M, 0.04 * M), (fx, -0.14 * M, z0 + 0.3 * M + 0.8 * M), fonte, parent=R)
                # jardinière fleurie
                if rnd.random() < 0.3:
                    jardiniere(nom + f'_jard{e}{i}', R, fx, -0.5 * M, z0 + 0.34 * M, fw * 0.8, rnd)
    # corniche à denticules sous le toit
    boite(nom + '_corntop', (larg + 0.3 * M, 0.42 * M, 0.22 * M), (0, -0.18 * M, h_tot - 0.1 * M), trim, parent=R, biseau=0.04 * M)
    for k in range(int(larg / (0.45 * M))):
        boite(nom + f'_dent{k}', (0.22 * M, 0.3 * M, 0.2 * M), (-larg / 2 + 0.2 * M + k * 0.45 * M, -0.15 * M, h_tot - 0.32 * M), trim, parent=R)
    # pilastres aux angles du rez-de-chaussée avec chapiteau
    for sx in (-1, 1):
        boite(nom + f'_pil{sx}', (0.55 * M, 0.25 * M, h_rdc - 0.2 * M), (sx * (larg / 2 - 0.35 * M), -0.2 * M, (h_rdc - 0.2 * M) / 2), pierre, parent=R)
        boite(nom + f'_chap{sx}', (0.7 * M, 0.35 * M, 0.25 * M), (sx * (larg / 2 - 0.35 * M), -0.22 * M, h_rdc - 0.3 * M), pierre, parent=R, biseau=0.04 * M)
        boite(nom + f'_base{sx}', (0.7 * M, 0.35 * M, 0.2 * M), (sx * (larg / 2 - 0.35 * M), -0.22 * M, 0.1 * M), pierre, parent=R)
    # toit mansardé en zinc avec lucarnes + cheminée
    zt = h_tot
    pente = math.atan2(2.6, prof / M / 2); lp = math.hypot(2.6 * M, prof / 2)
    boite(nom + '_toitav', (larg + 0.4 * M, lp + 0.3 * M, 0.22 * M), (0, prof * 0.25, zt + 1.3 * M), zinc, rot=(pente, 0, 0), parent=R)
    boite(nom + '_toitar', (larg + 0.4 * M, lp + 0.3 * M, 0.22 * M), (0, prof * 0.75, zt + 1.3 * M), zinc, rot=(-pente, 0, 0), parent=R)
    boite(nom + '_faite', (larg + 0.5 * M, 0.3 * M, 0.2 * M), (0, prof * 0.5, zt + 2.65 * M), mat('faitage', hexc('#5a3e34'), 0.7), parent=R)
    for sx in (-1, 1):  # pignons
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=prof * 0.58, depth=0.2 * M, location=(0, 0, 0)); g = bpy.context.object; g.name = nom + f'_pignon{sx}'
        g.scale = (1, 2.6 * M / (prof * 0.5), 1); g.rotation_euler = (0, math.pi / 2, 0); g.location = (sx * (larg / 2 - 0.1 * M), prof * 0.5, zt); g.data.materials.append(enduit); g.parent = R
    for i in range(n_f):
        fx = -larg / 2 + pas * (i + 0.5)
        if i % 2 == 0:
            boite(nom + f'_luc{i}', (1.0 * M, 1.4 * M, 1.2 * M), (fx, 0.8 * M, zt + 0.7 * M), enduit, parent=R)
            boite(nom + f'_lucv{i}', (0.6 * M, 0.05 * M, 0.8 * M), (fx, 0.08 * M, zt + 0.7 * M), verre, parent=R)
            boite(nom + f'_lucc{i}', (0.72 * M, 0.06 * M, 0.92 * M), (fx, 0.1 * M, zt + 0.7 * M), blanc, parent=R)
            boite(nom + f'_luct{i}', (1.3 * M, 1.6 * M, 0.15 * M), (fx, 0.8 * M, zt + 1.4 * M), zinc, rot=(0.35, 0, 0), parent=R)
    boite(nom + '_chem', (0.6 * M, 0.6 * M, 1.6 * M), (larg * 0.3, prof * 0.4, zt + 3.4 * M), mat('brique_chem', hexc('#b8674f'), 0.8, grain=0.1), parent=R)
    for k in range(2): cylindre(nom + f'_pot{k}', 0.12 * M, 0.5 * M, (larg * 0.3 - 0.15 * M + k * 0.3 * M, prof * 0.4, zt + 4.4 * M), mat('terre_cuite', hexc('#c0613f'), 0.8), 10, parent=R)
    # boutique au rez-de-chaussée
    if boutique:
        # porte au centre, vitrines de part et d'autre
        dx_ = 0.0; vit_w = min(larg * 0.3, 2.8 * M); px = -(1.0 * M + vit_w / 2 + 0.3 * M); px2 = -px
        # porte cintrée (en avant du mur de pierre)
        boite(nom + '_portecadre', (1.7 * M, 0.3 * M, 3.0 * M), (dx_, -0.2 * M, 1.5 * M), pierre, parent=R)
        boite(nom + '_porte', (1.2 * M, 0.08 * M, 2.6 * M), (dx_, -0.33 * M, 1.3 * M), bois, parent=R)
        cylindre(nom + '_portearc', 0.6 * M, 0.08 * M, (dx_, -0.33 * M, 2.6 * M), bois, 24, rot=(math.pi / 2, 0, 0), parent=R)
        cylindre(nom + '_portearcc', 0.85 * M, 0.3 * M, (dx_, -0.1 * M, 2.6 * M), pierre, 24, rot=(math.pi / 2, 0, 0), parent=R)
        for k in range(3):  # panneaux de porte
            boite(nom + f'_pan{k}', (0.9 * M, 0.03 * M, 0.6 * M), (dx_, -0.38 * M, 0.5 * M + k * 0.8 * M), mat('bois_panneau', hexc('#2c1f1a'), 0.55), parent=R)
        boite(nom + '_poignee', (0.06 * M, 0.08 * M, 0.3 * M), (dx_ + 0.4 * M, -0.42 * M, 1.1 * M), mat('laiton', hexc('#c9a24a'), 0.35, 0.9), parent=R)
        if porte_affiche:
            boite(nom + '_affiche', (0.7 * M, 0.02 * M, 0.9 * M), (dx_, -0.47 * M, 1.75 * M), porte_affiche, parent=R)
        # vitrine
        boite(nom + '_vitcadre', (vit_w + 0.3 * M, 0.3 * M, 2.6 * M), (px, -0.2 * M, 1.5 * M), bois, parent=R)
        boite(nom + '_vitrine', (vit_w, 0.04 * M, 2.3 * M), (px, -0.33 * M, 1.5 * M), mat_verre('vitrine', True), parent=R)
        boite(nom + '_vitbas', (vit_w + 0.3 * M, 0.35 * M, 0.5 * M), (px, -0.2 * M, 0.25 * M), bois, parent=R)
        for j, vx in enumerate((px, px2) if larg > 7.5 * M else (px,)):
            for k in range(2):
                ze = 0.9 * M + k * 0.7 * M
                boite(nom + f'_etag{j}{k}', (vit_w - 0.2 * M, 0.3 * M, 0.04 * M), (vx, -0.48 * M, ze), mat('etagere', hexc('#8a6a4a'), 0.7), parent=R)
                n_o = max(2, int(vit_w / (0.45 * M)))
                for q in range(n_o):
                    ox = vx - (vit_w - 0.4 * M) / 2 + q * (vit_w - 0.4 * M) / max(1, n_o - 1)
                    c = rnd.choice(['#e9c46a', '#f4a261', '#e76f51', '#f1faee', '#d4a373', '#ffb4a2'])
                    boite(nom + f'_obj{j}{k}{q}', (0.22 * M, 0.22 * M, rnd.uniform(0.18, 0.4) * M), (ox, -0.48 * M, ze + 0.15 * M), mat('obj_' + c, hexc(c), 0.6), parent=R, biseau=0.02 * M)
        if larg > 7.5 * M:
            boite(nom + '_vitcadre2', (vit_w + 0.3 * M, 0.3 * M, 2.6 * M), (px2, -0.2 * M, 1.5 * M), bois, parent=R)
            boite(nom + '_vitrine2', (vit_w, 0.04 * M, 2.3 * M), (px2, -0.33 * M, 1.5 * M), mat_verre('vitrine', True), parent=R)
            boite(nom + '_vitbas2', (vit_w + 0.3 * M, 0.35 * M, 0.5 * M), (px2, -0.2 * M, 0.25 * M), bois, parent=R)
            store_banne(nom + '_store3', R, px2, 2.95 * M, vit_w + 0.6 * M, 1.4 * M, store)
        # enseigne au-dessus
        boite(nom + '_ens', (larg * 0.9, 0.25 * M, 0.7 * M), (0, -0.2 * M, 3.5 * M), pierre if enseigne else mat('enseigne_' + couleur, tuple(c * 0.35 for c in col), 0.6), parent=R)
        if enseigne:
            boite(nom + '_enst', (larg * 0.86, 0.02 * M, 0.6 * M), (0, -0.335 * M, 3.5 * M), enseigne, parent=R)
        # store banne rayé au-dessus de la porte
        store_banne(nom + '_store', R, dx_, 2.95 * M, 2.4 * M, 1.4 * M, store)
        store_banne(nom + '_store2', R, px, 2.95 * M, vit_w + 0.6 * M, 1.4 * M, store)
        # lanterne murale
        lanterne_murale(nom + '_lant', R, -larg / 2 + 0.6 * M, 3.0 * M)
        # enseigne suspendue en potence au bord de la boutique
        if rnd.random() < 0.7:
            ex = larg / 2 - 0.9 * M; ec = rnd.choice(['#8a2b24', '#1f4e79', '#2e6b3f', '#5a3d7a', '#b8762b'])
            fonte_ = mat('fonte', hexc('#23262b'), 0.45, 0.6)
            boite(nom + '_potence', (0.05 * M, 0.9 * M, 0.05 * M), (ex, -0.5 * M, 4.1 * M), fonte_, parent=R)
            boite(nom + '_potv', (0.05 * M, 0.05 * M, 0.5 * M), (ex, -0.9 * M, 3.85 * M), fonte_, parent=R)
            boite(nom + '_ensusp', (0.06 * M, 0.9 * M, 0.6 * M), (ex, -0.9 * M, 3.3 * M), mat('ens_' + ec, hexc(ec), 0.6), parent=R, biseau=0.02 * M)
            boite(nom + '_ensusp2', (0.08 * M, 0.5 * M, 0.3 * M), (ex, -0.9 * M, 3.3 * M), mat('laiton', hexc('#c9a24a'), 0.35, 0.9), parent=R)
    else:
        # arcades au rez-de-chaussée : ouvertures cintrées en retrait, une porte d'immeuble au centre
        sombre = mat('arcade_fond', tuple(c * 0.45 for c in col), 0.8)
        n_a = max(2, int(larg / (2.8 * M))); pa = (larg - 1.2 * M) / n_a
        for i in range(n_a):
            ax = -larg / 2 + 0.6 * M + pa * (i + 0.5); aw = pa - 0.7 * M
            boite(nom + f'_arcf{i}', (aw, 0.05 * M, 2.3 * M), (ax, 0.17 * M, 1.15 * M), sombre, parent=R)
            cylindre(nom + f'_arcfa{i}', aw / 2, 0.05 * M, (ax, 0.17 * M, 2.3 * M), sombre, 24, rot=(math.pi / 2, 0, 0), parent=R)
            boite(nom + f'_arcc{i}', (0.3 * M, 0.3 * M, 2.3 * M), (ax - aw / 2 - 0.15 * M, -0.2 * M, 1.15 * M), pierre, parent=R)
            boite(nom + f'_arcc2{i}', (0.3 * M, 0.3 * M, 2.3 * M), (ax + aw / 2 + 0.15 * M, -0.2 * M, 1.15 * M), pierre, parent=R)
            cylindre(nom + f'_arca{i}', aw / 2 + 0.3 * M, 0.3 * M, (ax, -0.2 * M, 2.3 * M), pierre, 28, rot=(math.pi / 2, 0, 0), parent=R)
            boite(nom + f'_arck{i}', (0.3 * M, 0.36 * M, 0.45 * M), (ax, -0.2 * M, 2.3 * M + aw / 2 + 0.1 * M), pierre, parent=R)
            if i == n_a // 2:
                boite(nom + f'_arcp{i}', (min(aw - 0.2 * M, 1.4 * M), 0.08 * M, 2.4 * M), (ax, 0.12 * M, 1.2 * M), bois, parent=R)
                boite(nom + f'_arcpo{i}', (0.06 * M, 0.08 * M, 0.3 * M), (ax + 0.35 * M, 0.06 * M, 1.1 * M), mat('laiton', hexc('#c9a24a'), 0.35, 0.9), parent=R)
            elif rnd.random() < 0.6:
                boite(nom + f'_arcv{i}', (aw - 0.3 * M, 0.04 * M, 1.6 * M), (ax, 0.12 * M, 1.3 * M), mat_verre(), parent=R)
        lanterne_murale(nom + '_lant', R, -larg / 2 + 0.6 * M, 3.0 * M)
    # plaque de rue bleue en haut du rez-de-chaussée, côté gauche
    if rnd.random() < 0.5:
        boite(nom + '_plaque', (0.9 * M, 0.04 * M, 0.35 * M), (-larg / 2 + 0.9 * M, -0.22 * M, 3.9 * M), mat('plaque_rue', hexc('#1d3f73'), 0.5), parent=R)
        boite(nom + '_plaquec', (0.95 * M, 0.03 * M, 0.4 * M), (-larg / 2 + 0.9 * M, -0.21 * M, 3.9 * M), mat('plaque_cadre', hexc('#2f5f3a'), 0.5), parent=R)
    # grands pots (arbustes) sur le trottoir devant la façade
    for k in range(rnd.choice([0, 1, 1, 2]) if pots else 0):
        px_ = -larg / 2 + 1.0 * M + rnd.random() * (larg - 2.0 * M)
        cylindre(nom + f'_pot{k}', 0.3 * M, 0.5 * M, (px_, -0.9 * M, 0.25 * M), mat('terre_cuite', hexc('#c0613f'), 0.8), 12, r2=0.24 * M, parent=R)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.42 * M, location=(px_, -0.9 * M, 0.95 * M)); o = bpy.context.object
        o.data.materials.append(mat('buis', hexc('#3f7a36'), 0.8, grain=0.1)); o.name = nom + f'_buis{k}'; o.parent = R
    if horloge:
        hz = h_rdc + (etages - 1) * h_et + 1.5 * M
        cylindre(nom + '_horl', 0.9 * M, 0.12 * M, (0, -0.1 * M, hz), mat('horloge_fond', hexc('#f4efe0'), 0.6), 32, rot=(math.pi / 2, 0, 0), parent=R)
        cylindre(nom + '_horlc', 1.0 * M, 0.08 * M, (0, -0.06 * M, hz), fonte, 32, rot=(math.pi / 2, 0, 0), parent=R)
        boite(nom + '_aig1', (0.08 * M, 0.03 * M, 0.7 * M), (0, -0.18 * M, hz + 0.3 * M), fonte, parent=R)
        boite(nom + '_aig2', (0.5 * M, 0.03 * M, 0.07 * M), (0.22 * M, -0.18 * M, hz - 0.05 * M), fonte, parent=R)
        for k in range(12):
            a = k * math.pi / 6
            boite(nom + f'_hm{k}', (0.06 * M, 0.03 * M, 0.12 * M), (math.sin(a) * 0.75 * M, -0.17 * M, hz + math.cos(a) * 0.75 * M), fonte, rot=(0, -a, 0), parent=R)
    if tourelle:
        tx = larg / 2 + 0.2 * M
        ty = 1.1 * M; ht = h_tot + 2.6 * M
        cylindre(nom + '_tour', 1.8 * M, ht, (tx, ty, ht / 2), enduit, 24, parent=R)
        cylindre(nom + '_tourtoit', 2.15 * M, 4.2 * M, (tx, ty, ht + 2.1 * M), mat('ardoise', hexc('#3f4a5a'), 0.55, 0.2, grain=0.06), 24, r2=0.04 * M, parent=R)
        cylindre(nom + '_tourpic', 0.08 * M, 1.4 * M, (tx, ty, ht + 4.8 * M), fonte, 8, parent=R)
        boule_m = mat('laiton', hexc('#c9a24a'), 0.35, 0.9)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2 * M, location=(tx, ty, ht + 5.5 * M), segments=12, ring_count=8); o = bpy.context.object; o.data.materials.append(boule_m); o.parent = R
        for e in range(etages):
            z = h_rdc + e * h_et + 1.3 * M
            for a in (-0.55, 0.35):
                boite(nom + f'_tfen{e}{a}', (0.9 * M, 0.3 * M, 1.6 * M), (tx + math.sin(a) * 1.75 * M, ty - math.cos(a) * 1.75 * M, z), blanc, rot=(0, 0, -a), parent=R)
                boite(nom + f'_tvit{e}{a}', (0.7 * M, 0.3 * M, 1.4 * M), (tx + math.sin(a) * 1.78 * M, ty - math.cos(a) * 1.78 * M, z), verre, rot=(0, 0, -a), parent=R)
            cylindre(nom + f'_tcorn{e}', 1.95 * M, 0.15 * M, (tx, ty, h_rdc + e * h_et), pierre, 24, parent=R)
        for e in range(2):  # étage supplémentaire de la tourelle au-dessus du toit
            z = h_tot + 0.8 * M + e * 1.2 * M
            cylindre(nom + f'_tcornh{e}', 1.95 * M, 0.12 * M, (tx, ty, z), pierre, 24, parent=R)
    fusionner(R, nom)
    return R


def fusionner(R, nom):
    """Fusionne tous les maillages enfants de R en un seul objet (rendu Eevee bien plus rapide)."""
    objs = [o for o in bpy.context.scene.collection.objects if o.parent == R and o.type == 'MESH']
    if len(objs) < 2: return
    # appliquer les modificateurs (biseaux) avant la fusion
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        if o.modifiers:
            bpy.context.view_layer.objects.active = o; o.select_set(True)
            for md in list(o.modifiers):
                try: bpy.ops.object.modifier_apply(modifier=md.name)
                except Exception: o.modifiers.remove(md)
            o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active; j.name = nom + '_mesh'; j.select_set(False)
    return j


def store_banne(nom, parent, x, z, larg, prof, couleurs):
    """Store rayé incliné avec lambrequin (bord festonné en triangles) et barres de support."""
    rouge, creme = mat('store_' + couleurs[0], hexc(couleurs[0]), 0.85), mat('store_' + couleurs[1], hexc(couleurs[1]), 0.85)
    n = max(4, int(larg / (0.35 * M)))
    pas = larg / n
    incl = math.radians(-22)
    yb = -prof * math.cos(incl) - 0.1 * M; zb = z - prof * math.sin(-incl)
    for i in range(n):
        bx = x - larg / 2 + pas * (i + 0.5); m = rouge if i % 2 == 0 else creme
        o = boite(nom + f'_{i}', (pas + 0.01, prof, 0.03 * M), (bx, -prof / 2 * math.cos(incl) - 0.1 * M, z - prof / 2 * math.sin(-incl)), m, parent=parent)
        o.rotation_euler = (incl, 0, 0)
        # lambrequin : bande verticale + pointe arrondie
        boite(nom + f'_l{i}', (pas + 0.01, 0.03 * M, 0.18 * M), (bx, yb, zb - 0.09 * M), m, parent=parent)
        c = cylindre(nom + f'_f{i}', pas * 0.5, 0.03 * M, (bx, yb, zb - 0.18 * M), m, 16, rot=(math.pi / 2, 0, 0), parent=parent)
        for p in c.data.polygons: p.use_smooth = False
    fonte = mat('fonte', hexc('#23262b'), 0.45, 0.6)
    for sx in (-1, 1):
        b = boite(nom + f'_bar{sx}', (0.04 * M, prof * 1.05, 0.04 * M), (x + sx * (larg / 2 - 0.05 * M), -prof / 2 * math.cos(incl) - 0.1 * M, z - prof / 2 * math.sin(-incl)), fonte, parent=parent)
        b.rotation_euler = (incl, 0, 0)
    boite(nom + '_coffre', (larg + 0.1 * M, 0.25 * M, 0.25 * M), (x, -0.2 * M, z + 0.05 * M), rouge, parent=parent)


def lanterne_murale(nom, parent, x, z):
    fonte = mat('fonte', hexc('#23262b'), 0.45, 0.6)
    verre_l = mat('verre_lanterne', hexc('#ffe6b0'), 0.2, emission=(hexc('#ffd27a'), 2.0))
    boite(nom + '_bras', (0.05 * M, 0.6 * M, 0.05 * M), (x, -0.3 * M, z + 0.5 * M), fonte, parent=parent)
    boite(nom + '_tige', (0.04 * M, 0.04 * M, 0.45 * M), (x, -0.58 * M, z + 0.3 * M), fonte, parent=parent)
    boite(nom + '_corps', (0.3 * M, 0.3 * M, 0.45 * M), (x, -0.58 * M, z), verre_l, parent=parent, biseau=0.01 * M)
    for dz, s in ((0.25, 0.36), (-0.25, 0.34)):
        boite(nom + f'_cap{dz}', (s * M, s * M, 0.06 * M), (x, -0.58 * M, z + dz * M), fonte, parent=parent)
    cylindre(nom + '_pointe', 0.06 * M, 0.2 * M, (x, -0.58 * M, z + 0.36 * M), fonte, 8, r2=0.0, parent=parent)


def jardiniere(nom, parent, x, y, z, larg, rnd):
    pot = mat('terre_cuite', hexc('#c0613f'), 0.8)
    boite(nom, (larg, 0.3 * M, 0.25 * M), (x, y, z + 0.12 * M), pot, parent=parent)
    vert = mat('feuillage', hexc('#3f8a3a'), 0.7); col = rnd.choice(['#f0a3b8', '#f7e3a1', '#ffffff', '#e8457a'])
    fleur = mat('fleur_' + col, hexc(col), 0.6)
    for i in range(int(larg / (0.18 * M))):
        fx = x - larg / 2 + 0.09 * M + i * 0.18 * M
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.11 * M, location=(fx, y, z + 0.3 * M), subdivisions=1); o = bpy.context.object; o.data.materials.append(vert); o.parent = parent
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.05 * M, location=(fx + rnd.uniform(-0.04, 0.04) * M, y - 0.06 * M, z + 0.38 * M), subdivisions=1); o = bpy.context.object; o.data.materials.append(fleur); o.parent = parent


# ------------------------------------------------------------------ rue et accessoires
def sol(longueur=120 * 1.0, largeur=9 * M, y0=20 * M):
    """Rue pavée centrée sur l'axe Y (de y0 vers -Y), trottoirs des deux côtés."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y0 - longueur / 2, 0)); g = bpy.context.object; g.name = 'rue'
    g.scale = (largeur, longueur, 1); bpy.ops.object.transform_apply(scale=True); g.data.materials.append(mat_pbr('paves_tex', 'cobblestone_floor_08', echelle=3.0, mur=False, teinte=(1.0, 0.97, 0.97), relief=1.7, lum=0.88, sat=0.65, rough=0.45))
    trot = mat('trottoir', hexc('#a89e8e'), 0.75, grain=0.06, noise_scale=0.5)
    for c in (-1, 1):
        boite(f'trot{c}', (1.8 * M, longueur, 0.15 * M), (c * (largeur / 2 + 0.9 * M), y0 - longueur / 2, 0.075 * M), trot)
        boite(f'bord{c}', (0.12 * M, longueur, 0.16 * M), (c * (largeur / 2 + 0.06 * M), y0 - longueur / 2, 0.08 * M), mat('bordure', hexc('#7c7568'), 0.7))
    return g


def rue(rnd=None, n=7, y0=14 * M, largeur=9 * M, cote=(-1, 1)):
    """Deux rangées de façades colorées le long de la rue."""
    rnd = rnd or random.Random(7)
    facs = []
    for c in cote:
        y = y0
        for i in range(n):
            larg = rnd.choice([7, 8, 9, 10, 11]) * M
            col = PALETTE[(i * 5 + (0 if c < 0 else 3)) % len(PALETTE)]
            nom = f'fac{c}_{i}'
            x = c * (largeur / 2 + 1.8 * M)
            f = facade(nom, x, y - larg / 2, larg, etages=rnd.choice([2, 3, 3, 4, 4, 5]), couleur=col, cap=-90 * c + rnd.uniform(-1.5, 1.5), rnd=random.Random(nom),
                       boutique=rnd.random() < 0.7, store=rnd.choice([('#b5473a', '#f1e9dc'), ('#3a6f88', '#f1e9dc'), ('#4a7a55', '#efe6cc'), ('#7a5a90', '#f1e9dc'), ('#c98a3a', '#f3ecdf')]), tourelle=(i == 4 and c > 0) or (i == 5 and c < 0), horloge=(i == 2 and c < 0), mur='brique' if rnd.random() < 0.12 else 'enduit')
            facs.append(f); y -= larg + 0.1 * M
    return facs


def lampadaire(nom, x, y):
    fonte = mat('fonte', hexc('#23262b'), 0.45, 0.6)
    verre_l = mat('verre_lanterne', hexc('#ffe6b0'), 0.2, emission=(hexc('#ffd27a'), 2.0))
    cylindre(nom + '_socle', 0.16 * M, 0.45 * M, (x, y, 0.22 * M), fonte, 12)
    cylindre(nom + '_mat', 0.05 * M, 2.8 * M, (x, y, 1.6 * M), fonte, 10)
    boite(nom + '_lant', (0.32 * M, 0.32 * M, 0.5 * M), (x, y, 3.25 * M), verre_l, biseau=0.01 * M)
    boite(nom + '_cap', (0.42 * M, 0.42 * M, 0.07 * M), (x, y, 3.52 * M), fonte)
    cylindre(nom + '_pointe', 0.09 * M, 0.28 * M, (x, y, 3.68 * M), fonte, 8, r2=0.0)


def echelle(nom, x, y, z=0, cap=0, h=4.0 * M, incl=-12):
    bois = mat('bois_clair', hexc('#d4b483'), 0.7, grain=0.08)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = (x, y, z); R.rotation_euler = (math.radians(incl), 0, math.radians(cap))
    for sx in (-1, 1): boite(nom + f'_m{sx}', (0.08 * M, 0.06 * M, h), (sx * 0.25 * M, 0, h / 2), bois, parent=R)
    n = int(h / (0.3 * M))
    for i in range(n): cylindre(nom + f'_b{i}', 0.025 * M, 0.5 * M, (0, 0, 0.15 * M + i * 0.3 * M), bois, 8, rot=(0, math.pi / 2, 0)).parent = R
    return R


def velo(nom, x, y, cap=0, couleur='#2f7fc1'):
    cadre = mat('velo_' + couleur, hexc(couleur), 0.4, 0.6); noir = mat('pneu', hexc('#1a1a1a'), 0.9); chrome = mat('chrome', hexc('#c8ccd0'), 0.25, 0.9)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = (x, y, 0); R.rotation_euler = (0, 0, math.radians(cap))
    r = 0.34 * M
    for wx in (-0.55 * M, 0.55 * M):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.03 * M, location=(wx, 0, r), rotation=(math.pi / 2, 0, 0), major_segments=28, minor_segments=8)
        o = bpy.context.object; o.data.materials.append(noir); o.parent = R
        for k in range(8):
            a = k * math.pi / 8
            s = cylindre(nom + f'_ray{wx}{k}', 0.006 * M, 2 * r, (wx, 0, r), chrome, 6, rot=(0, a, 0)); s.parent = R
    # cadre : tubes
    def tube(a, b, rr=0.025 * M):
        a, b = Vector(a), Vector(b); d = b - a; mid = (a + b) / 2
        o = cylindre(nom + '_t', rr, d.length, mid, cadre, 8); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.parent = R
    tube((-0.55 * M, 0, r), (-0.1 * M, 0, 0.9 * M)); tube((-0.1 * M, 0, 0.9 * M), (0.5 * M, 0, 0.9 * M)); tube((0.5 * M, 0, 0.9 * M), (0.55 * M, 0, r))
    tube((-0.1 * M, 0, 0.9 * M), (0.05 * M, 0, r)); tube((0.05 * M, 0, r), (0.55 * M, 0, r)); tube((0.5 * M, 0, 0.9 * M), (0.62 * M, 0, 1.1 * M))
    tube((0.05 * M, 0, r), (-0.1 * M, 0, 1.0 * M)); tube((-0.55 * M, 0, r), (0.05 * M, 0, r))
    boite(nom + '_selle', (0.25 * M, 0.12 * M, 0.05 * M), (-0.1 * M, 0, 1.02 * M), noir, parent=R)
    cylindre(nom + '_guidon', 0.015 * M, 0.5 * M, (0.62 * M, 0, 1.12 * M), chrome, 8, rot=(math.pi / 2, 0, 0)).parent = R
    # panier
    boite(nom + '_panier', (0.3 * M, 0.3 * M, 0.22 * M), (0.75 * M, 0, 0.98 * M), mat('osier', hexc('#b9925a'), 0.9), parent=R)
    return R


def guirlande(nom, y, x0, x1, z, n=16, rnd=None):
    rnd = rnd or random.Random(nom)
    fil = mat('fil', hexc('#6a6a6a'), 0.6)
    cols = ['#e8a0a0', '#f3dca0', '#a9c8e8', '#b8dcb0', '#f3ece0', '#d9b8e0']
    for i in range(n):
        u = (i + 0.5) / n; x = x0 + (x1 - x0) * u; zz = z - 1.2 * M * math.sin(math.pi * u)
        m = mat('fanion_' + cols[i % 6], hexc(cols[i % 6]), 0.8)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.11 * M, depth=0.01 * M, location=(x, y, zz - 0.12 * M), rotation=(math.pi / 2, 0, 0))
        o = bpy.context.object; o.scale = (1, 1.5, 1); o.data.materials.append(m)
    bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0)); c = bpy.context.object; c.name = nom
    sp = c.data.splines[0]; p0, p1 = sp.bezier_points
    p0.co = (x0, y, z); p1.co = (x1, y, z); p0.handle_right = ((x0 * 2 + x1) / 3, y, z - 1.6 * M); p1.handle_left = ((x0 + x1 * 2) / 3, y, z - 1.6 * M)
    p0.handle_left = p0.co; p1.handle_right = p1.co; c.data.bevel_depth = 0.007 * M; c.data.materials.append(fil)


def table_cafe(nom, x, y, rnd=None):
    fonte = mat('fonte', hexc('#23262b'), 0.45, 0.6); marbre = mat('marbre', hexc('#e8e4dc'), 0.3, grain=0.05)
    cylindre(nom + '_pied', 0.03 * M, 0.7 * M, (x, y, 0.35 * M), fonte, 8); cylindre(nom + '_base', 0.2 * M, 0.03 * M, (x, y, 0.015 * M), fonte, 16)
    cylindre(nom + '_plateau', 0.32 * M, 0.03 * M, (x, y, 0.72 * M), marbre, 24)
    for a in (0.6, 3.6):
        cx, cy = x + math.cos(a) * 0.6 * M, y + math.sin(a) * 0.6 * M
        boite(nom + f'_ass{a}', (0.4 * M, 0.4 * M, 0.04 * M), (cx, cy, 0.45 * M), mat('rotin', hexc('#c8a165'), 0.8))
        boite(nom + f'_dos{a}', (0.4 * M, 0.04 * M, 0.4 * M), (cx - math.cos(a) * 0.18 * M, cy - math.sin(a) * 0.18 * M, 0.68 * M), mat('rotin', hexc('#c8a165'), 0.8), rot=(0, 0, a + math.pi / 2))
        for dx in (-0.16, 0.16):
            for dy in (-0.16, 0.16): cylindre(nom + f'_p{a}{dx}{dy}', 0.012 * M, 0.45 * M, (cx + dx * M, cy + dy * M, 0.22 * M), fonte, 6)


def affiche_texte(nom, lignes, taille=(512, 660), fond='#f4efe4', couleurs=None, police=None):
    """Image texte (PIL) -> matériau. lignes = [(texte, taille_px, couleur), ...]."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', taille, fond); d = ImageDraw.Draw(im)
    police = police or os.path.join(ICI, '..', 'studio3d', 'fonts', 'Montserrat.ttf')
    y = 40
    for t, px, col in lignes:
        try:
            f = ImageFont.truetype(police, px)
            try: f.set_variation_by_name('Black')
            except Exception: pass
        except Exception: f = ImageFont.load_default()
        w = d.textlength(t, font=f); d.text(((taille[0] - w) / 2, y), t, fill=col, font=f); y += px + 18
    p = os.path.join('/tmp', nom + '.png'); im.save(p)
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.95
    try: b.inputs['Specular IOR Level'].default_value = 0.05
    except Exception: pass
    return m
