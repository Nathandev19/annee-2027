# Lumière, ciel, caméra, étalonnage (compositeur) : le « rendu doux » des comptes Dans cette ville.
import bpy, math, os
from mathutils import Vector

LOOKS = {
    'jour':     dict(sun=(3.2, 42, -35, '#fff1dc', 3.5), ciel=('#8fc3ea', '#dfeefb'), ambiant=0.9, sat=1.18, contraste=0.08, bloom=0.25, brume=('#d8e6f2', 0.35)),
    'doux':     dict(sun=(4.5, 34, -55, '#ffe6c4', 4.0), ciel=('#9fcbe8', '#f3e6d8'), ambiant=0.65, sat=1.2, contraste=0.06, bloom=0.3, brume=('#e6dfd4', 0.25)),
    'dore':     dict(sun=(7.5, 56, -14, '#ffdcb0', 2.5), ciel=('#86c3ee', '#f7e6cc'), ambiant=0.55, sat=1.3, contraste=0.06, bloom=0.5, brume=('#f8d6ae', 0.34), teinte=(1.06, 1.0, 0.9), ombres=(0.99, 1.0, 1.03)),
    'chaud':    dict(sun=(5.0, 40, -55, '#ffeedb', 9.0), ciel=('#8fc3ea', '#f3e6d8'), ambiant=0.95, sat=1.25, contraste=0.03, bloom=0.4, brume=('#e6dfd4', 0.22), teinte=(1.05, 1.0, 0.93), ombres=(0.99, 1.0, 1.02)),
    'place':    dict(sun=(8.5, 46, -48, '#ffdcae', 4.0), rebond=(1.6, '#ffc48a'), ciel=('#7fbfee', '#f6e2c6'), ambiant=0.5, sat=1.25, contraste=0.05, bloom=0.4, brume=('#f8d6ae', 0.22), teinte=(1.05, 1.0, 0.92), ombres=(0.99, 1.0, 1.03)),
    # ép. 7 : grand jour froid et net (soleil blanc, ciel franchement bleu) : les références n'ont que 30 % de pixels chauds, nos épisodes 4 à 6 en avaient 70 %
    'jour_frais': dict(sun=(8.0, 48, -44, '#fff4e2', 3.0), rebond=(1.5, '#d8e6ff'), ciel=('#4f9fee', '#cfe6fb'), ambiant=0.62, sat=1.28, contraste=0.05, bloom=0.32, brume=('#bcd9f5', 0.24), teinte=(0.95, 1.0, 1.08), ombres=(0.98, 1.0, 1.04)),
    'matin_frais': dict(sun=(6.4, 28, 56, '#fff0e0', 5.0), rebond=(1.3, '#d6e2ff'), ciel=('#6fb0ee', '#e2ecfa'), ambiant=0.72, sat=1.22, contraste=0.04, bloom=0.36, brume=('#cfe0f5', 0.26), teinte=(0.96, 1.0, 1.06), ombres=(0.98, 1.0, 1.04)),
    'place_matin': dict(sun=(6.5, 26, 58, '#ffe2c4', 6.0), rebond=(1.3, '#ffd2b8'), ciel=('#9cc6f0', '#ffd9c4'), ambiant=0.7, sat=1.22, contraste=0.04, bloom=0.45, brume=('#ffd9c8', 0.26), teinte=(1.03, 1.0, 0.98), ombres=(1.0, 1.0, 1.03)),
    'place_soir': dict(sun=(5.4, 21, -52, '#ffcb98', 5.0), rebond=(1.1, '#ffc8a4'), ciel=('#8494da', '#ffd6ae'), ambiant=0.72, sat=1.16, contraste=0.05, bloom=0.55, brume=('#ffd0aa', 0.26), teinte=(1.03, 1.0, 0.97), ombres=(0.99, 1.0, 1.04)),
    # heure bleue : presque plus de soleil, ciel bleu nuit rosé à l'horizon ; ce sont les lanternes qui éclairent les visages
    'place_crepuscule': dict(sun=(0.7, 38, -52, '#a9bcff', 12.0), rebond=(0.3, '#9fb2ff'), ciel=('#22357e', '#8a6fc4'), ambiant=0.62, sat=1.2, contraste=0.07, bloom=0.95, brume=('#5a5aa8', 0.22), teinte=(0.98, 1.0, 1.05), ombres=(0.98, 1.0, 1.06)),
    # ép. 9 : le pont à minuit moins deux : clair de lune franc et contre-jour bleu, visages réchauffés par une « lumiere » du plan
    'pont_nuit': dict(sun=(1.5, 40, -48, '#a9c2ff', 8.0), rebond=(0.55, '#a8bcff'), ciel=('#142a6e', '#4d62b8'), ambiant=0.7, sat=1.22, contraste=0.06, bloom=0.85, brume=('#4a5ca8', 0.24), teinte=(0.98, 1.0, 1.06), ombres=(0.98, 1.0, 1.06)),
    'soir_bleu': dict(sun=(3.4, 24, -52, '#ffc9a0', 6.0), rebond=(1.1, '#c4ccff'), ciel=('#5b74cf', '#f0b8b0'), ambiant=0.9, sat=1.2, contraste=0.05, bloom=0.5, brume=('#b8b4e0', 0.26), teinte=(0.98, 1.0, 1.05), ombres=(0.98, 1.0, 1.05)),
    'couchant': dict(sun=(3.0, 9, -70, '#ffb070', 3.0), ciel=('#6a4aa8', '#ff9a62'), ambiant=0.7, sat=1.25, contraste=0.1, bloom=0.45, brume=('#f2a37a', 0.5)),
    'grenier':  dict(sun=(0.0, 40, 35, '#9fb4ff', 4.0), ciel=('#16224a', '#263868'), ambiant=0.8, sat=1.12, contraste=0.06, bloom=0.7, brume=('#0f2029', 0.0), teinte=(0.97, 1.0, 1.06)),
    'interieur_nuit': dict(sun=(0.0, 40, 35, '#9fb4ff', 4.0), ciel=('#0b1430', '#15224a'), ambiant=0.45, sat=1.15, contraste=0.1, bloom=0.5, brume=('#0f2029', 0.0)),
    'classe': dict(sun=(0.0, 40, 35, '#ffffff', 2.0), ciel=('#dfe9f2', '#f6efe4'), ambiant=0.3, sat=1.18, contraste=0.05, bloom=0.35, brume=('#ffffff', 0.0), teinte=(1.03, 1.0, 0.95)),
    'interieur_jour': dict(sun=(0.0, 40, 35, '#ffffff', 4.0), ciel=('#dfe9f2', '#f6efe4'), ambiant=1.1, sat=1.2, contraste=0.06, bloom=0.3, brume=('#ffffff', 0.0)),
    'nuit':     dict(sun=(0.9, 40, 35, '#9fb4ff', 4.0), ciel=('#0b1430', '#243a6a'), ambiant=0.5, sat=1.15, contraste=0.12, bloom=0.6, brume=('#0f2029', 0.6)),
}


def monde(look):
    L = LOOKS[look]
    w = bpy.context.scene.world or bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
    # ciel en dégradé (bas chaud -> haut bleu) : lumière ambiante douce et bleutée
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'EASE'
    from paris import hexc
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*hexc(L['ciel'][1]), 1)
    ramp.color_ramp.elements[1].position = 0.4; ramp.color_ramp.elements[1].color = (*hexc(L['ciel'][0]), 1)
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    # nuages doux
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.6; nz.inputs['Detail'].default_value = 5; nz.inputs['Roughness'].default_value = 0.55
    nt.links.new(tc.outputs['Generated'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.52; cr.color_ramp.elements[1].position = 0.66
    cr.color_ramp.elements[0].color = (0, 0, 0, 1); cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    # nuages seulement au-dessus de l'horizon
    hz = nt.nodes.new('ShaderNodeMath'); hz.operation = 'MULTIPLY'; nt.links.new(cr.outputs['Color'], hz.inputs[0])
    clampz = nt.nodes.new('ShaderNodeMath'); clampz.operation = 'MULTIPLY'; clampz.inputs[1].default_value = 3.0; clampz.use_clamp = True
    nt.links.new(sep.outputs['Z'], clampz.inputs[0]); nt.links.new(clampz.outputs[0], hz.inputs[1])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[7].default_value = (1, 1, 1, 1)
    nt.links.new(hz.outputs[0], mix.inputs[0]); nt.links.new(ramp.outputs['Color'], mix.inputs[6])
    nt.links.new(mix.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = L['ambiant']
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    # soleil (un seul : on retire ceux du look précédent)
    for o in [o for o in bpy.data.objects if o.name.startswith(('soleil', 'rebond'))]: bpy.data.objects.remove(o, do_unlink=True)
    e, elev, az, col, ang = L['sun']
    s = bpy.data.lights.new('soleil', 'SUN'); s.energy = e; s.angle = math.radians(ang); s.color = hexc(col)
    so = bpy.data.objects.new('soleil', s); bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(90 - elev), 0, math.radians(az))
    # lumière de rebond : le sol clair renvoie une lumière chaude vers le haut (dessous des auvents, mentons, côtés à l'ombre).
    # Sans illumination globale, on l'imite avec deux soleils sans ombre : un qui monte du sol, un de face à l'opposé du soleil.
    if L.get('rebond'):
        er, cr_ = L['rebond']
        for nom, rot, f in (('rebond_sol', (math.radians(180 - 25), 0, math.radians(az + 180)), 1.0), ('rebond_face', (math.radians(90 - 12), 0, math.radians(az + 150)), 0.55)):
            r = bpy.data.lights.new(nom, 'SUN'); r.energy = er * f; r.color = hexc(cr_); r.use_shadow = False; r.specular_factor = 0.0
            ro = bpy.data.objects.new(nom, r); bpy.context.scene.collection.objects.link(ro); ro.rotation_euler = rot
    # brume de distance
    w.mist_settings.start = 10 * 3.4; w.mist_settings.depth = 70 * 3.4; w.mist_settings.falloff = 'QUADRATIC'
    return so


def appoint(pos, vise, energie=400, taille=3.0, couleur=(1, 0.9, 0.8), nom='appoint'):
    """Lumière d'appoint douce (area) pour déboucher un visage."""
    l = bpy.data.lights.new(nom, 'AREA'); l.energy = energie; l.size = taille; l.color = couleur; l.specular_factor = 0.0
    o = bpy.data.objects.new(nom, l); bpy.context.scene.collection.objects.link(o); o.location = pos
    t = bpy.data.objects.new(nom + '_cible', None); bpy.context.scene.collection.objects.link(t); t.location = vise
    tr = o.constraints.new('TRACK_TO'); tr.target = t; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    return o


def camera(pos, vise, focale=50, fstop=2.2, roulis=0.0):
    c = bpy.data.cameras.new('cam'); c.lens = focale; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24
    o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); o.location = pos; bpy.context.scene.camera = o
    t = bpy.data.objects.new('cible', None); bpy.context.scene.collection.objects.link(t); t.location = vise
    tr = o.constraints.new('TRACK_TO'); tr.target = t; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    c.dof.use_dof = fstop > 0; c.dof.aperture_fstop = max(fstop, 0.1); c.dof.focus_object = t
    c.clip_end = 3000
    return o, t


def rendu(moteur='EEVEE', l=1080, h=1920, ech=32, final=True):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = l, h; sc.render.resolution_percentage = 100; sc.render.fps = 30
    if moteur == 'EEVEE':
        sc.render.engine = 'BLENDER_EEVEE'; ee = sc.eevee; ee.taa_render_samples = ech
        final = final and not os.environ.get('NO_RT')
        gi = os.environ.get('GI')  # GI=1 : occlusion/rebond rapides renforcés (blocs, pavés : ombres de contact)
        for a, v in (('use_shadows', True), ('use_raytracing', final), ('shadow_ray_count', 3 if final else 1), ('shadow_step_count', 12 if final else 6),
                     ('use_fast_gi', True), ('fast_gi_distance', 10.0), ('shadow_resolution_scale', 1.0), ('bokeh_max_size', 80.0), ('gi_diffuse_bounces', 2),
                     ('use_volumetric_shadows', False)):
            try: setattr(ee, a, v)
            except Exception: pass
        try: ee.ray_tracing_options.resolution_scale = '2'
        except Exception: pass
        if gi:
            for a_, v_ in (('ray_tracing_method', 'SCREEN'), ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('fast_gi_resolution', '2'), ('fast_gi_ray_count', 2), ('fast_gi_step_count', 8),
                           ('fast_gi_quality', 0.25), ('fast_gi_distance', 6.0), ('fast_gi_thickness_near', 0.5), ('fast_gi_thickness_far', 0.8), ('fast_gi_bias', 0.02)):
                try: setattr(ee, a_, v_)
                except Exception as ex: print('gi', a_, ex)
            try: ee.ray_tracing_options.trace_max_roughness = 0.3
            except Exception as ex: print('gi rt', ex)
    else:
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = ech; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
    vt = os.environ.get('VT', 'AgX'); sc.view_settings.view_transform = vt
    try: sc.view_settings.look = 'AgX - Punchy' if vt == 'AgX' else 'None'
    except Exception: sc.view_settings.look = 'None'
    sc.view_settings.exposure = float(os.environ.get('EXPO', 0.6 if vt == 'AgX' else -0.15))
    sc.view_layers[0].use_pass_mist = True; sc.view_layers[0].use_pass_z = True


def compositeur(look, vignette=0.0):  # vignette : faite au montage (PIL), le masque ellipse du compositeur est peu fiable
    if os.environ.get('NO_COMPO'): return
    """Brume de distance colorée, halo (bloom), saturation/contraste, vignette."""
    from paris import hexc
    L = LOOKS[look]
    sc = bpy.context.scene
    nt = bpy.data.node_groups.new('compo', 'CompositorNodeTree'); sc.compositing_node_group = nt
    nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    n = nt.nodes; Lk = nt.links
    rl = n.new('CompositorNodeRLayers'); src = rl.outputs['Image']
    # brume
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = L['brume'][1]
    # le ciel (profondeur infinie) ne reçoit pas la brume : il reste bleu et nuageux comme dans la référence
    ciel = n.new('ShaderNodeMath'); ciel.operation = 'LESS_THAN'; ciel.inputs[1].default_value = 2500.0
    Lk.new(rl.outputs['Depth'], ciel.inputs[0])
    pas_ciel = n.new('ShaderNodeMath'); pas_ciel.operation = 'MULTIPLY'
    Lk.new(rl.outputs['Mist'], pas_ciel.inputs[0]); Lk.new(ciel.outputs[0], pas_ciel.inputs[1]); Lk.new(pas_ciel.outputs[0], mul.inputs[0])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[7].default_value = (*hexc(L['brume'][0]), 1)
    Lk.new(mul.outputs[0], mix.inputs[0]); Lk.new(src, mix.inputs[6]); src = mix.outputs[2]
    # bloom
    g = n.new('CompositorNodeGlare')
    try: g.inputs['Type'].default_value = 'Bloom'
    except Exception:
        try: g.glare_type = 'BLOOM'
        except Exception: pass
    for k, v in (('Threshold', 1.0), ('Strength', L['bloom']), ('Size', 0.5)):
        try: g.inputs[k].default_value = v
        except Exception: pass
    Lk.new(src, g.inputs['Image']); src = g.outputs[0]
    # saturation / contraste
    hs = n.new('CompositorNodeHueSat')
    try: hs.inputs['Saturation'].default_value = L['sat']
    except Exception: hs.color_saturation = L['sat']
    Lk.new(src, hs.inputs['Image']); src = hs.outputs[0]
    bc = n.new('CompositorNodeBrightContrast')
    try: bc.inputs['Contrast'].default_value = L['contraste'] * 30; bc.inputs['Bright'].default_value = 0.0
    except Exception: pass
    Lk.new(src, bc.inputs['Image']); src = bc.outputs[0]
    # teinte chaude douce (étalonnage : hautes lumières ambrées, ombres légèrement bleutées)
    if L.get('teinte'):
        cb = n.new('CompositorNodeColorBalance')
        try:
            cb.inputs['Type'].default_value = 'Lift/Gamma/Gain'
            gain = [i for i in cb.inputs if i.name == 'Gain'][0]; lift = [i for i in cb.inputs if i.name == 'Lift'][0]
            gain.default_value = (*L['teinte'], 1); lift.default_value = (*L.get('ombres', (1.0, 1.0, 1.0)), 1)
        except Exception as ex:
            print('teinte ignorée :', ex)
        Lk.new(src, cb.inputs['Image']); src = cb.outputs[0]
    # vignette : masque ellipse flou multiplié
    if vignette > 0:
        el = n.new('CompositorNodeEllipseMask'); el.width = 1.6; el.height = 1.6
        bl = n.new('CompositorNodeBlur')
        for a, v in (('filter_type', 'FAST_GAUSS'), ('use_relative', True), ('size_x', 1.0), ('size_y', 1.0)):
            try: setattr(bl, a, v)
            except Exception: pass
        for k, v in (('Size', 600.0), (1, 600.0)):
            try: bl.inputs[k].default_value = v
            except Exception: pass
        Lk.new(el.outputs['Mask'], bl.inputs['Image'])
        inv = n.new('ShaderNodeMath'); inv.operation = 'MULTIPLY_ADD'; inv.inputs[1].default_value = vignette; inv.inputs[2].default_value = 1 - vignette
        Lk.new(bl.outputs['Image'], inv.inputs[0])
        vm = n.new('ShaderNodeMix'); vm.data_type = 'RGBA'; vm.blend_type = 'MULTIPLY'; vm.inputs[0].default_value = 1.0
        Lk.new(src, vm.inputs[6]); Lk.new(inv.outputs[0], vm.inputs[7]); src = vm.outputs[2]
    out = n.new('NodeGroupOutput'); Lk.new(src, out.inputs[0])
