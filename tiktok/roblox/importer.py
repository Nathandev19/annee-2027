# Import d'un avatar Roblox R6 (données avatars/<nom>/avatar.json, maillages déjà décodés) dans Blender.
# Repère Roblox (x droite, y haut, -z devant, en studs) -> Blender (x, -z, y). 1 stud = 1 unité.
# L'avatar regarde vers +Y. Le visage est un décalque PNG (alpha) sur la couleur de peau.
import json, os
import bpy
from mathutils import Vector

ICI = os.path.dirname(os.path.abspath(__file__))
AVATARS = os.path.join(ICI, 'avatars')


def conv(p):
    return Vector((p[0], -p[2], p[1]))


def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c[:3])


def _principled(nom, rough=0.62):
    m = bpy.data.materials.new(nom); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough
    # un soupçon de « peau de plastique » comme le rendu Roblox : spéculaire doux
    try: b.inputs['Specular IOR Level'].default_value = 0.35
    except Exception: pass
    return m, nt, b


def _tex(nt, chemin, interp='Linear', ext='EXTEND'):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(chemin, check_existing=True)
    t.interpolation = interp; t.extension = ext; return t


def mat_corps(nom, chemin):
    m, nt, b = _principled(nom, 0.65)
    t = _tex(nt, chemin); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); return m


def mat_tete(nom, chemin_visage, couleur):
    """Peau + décalque du visage (alpha) par-dessus, comme Roblox."""
    m, nt, b = _principled(nom, 0.6)
    c = lin(couleur)
    t = _tex(nt, chemin_visage, 'Cubic', 'CLIP')
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs[6].default_value = (*c, 1)
    nt.links.new(t.outputs['Alpha'], mix.inputs[0]); nt.links.new(t.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    m['tex_visage'] = t.name
    return m


def mat_accessoire(nom, chemin, teinte):
    m, nt, b = _principled(nom, 0.7)
    c = lin(teinte)
    if chemin:
        t = _tex(nt, chemin)
        if tuple(round(x, 3) for x in c) != (1, 1, 1):
            mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
            mul.inputs[7].default_value = (*c, 1); nt.links.new(t.outputs['Color'], mul.inputs[6]); nt.links.new(mul.outputs[2], b.inputs['Base Color'])
        else:
            nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = (*c, 1)
    return m


def maillage(nom, g, m, col):
    me = bpy.data.meshes.new(nom)
    me.from_pydata([conv(v) for v in g['verts']], [], g['faces'])
    uv = me.uv_layers.new(name='UVMap'); uvs = g['uvs']
    for loop in me.loops:
        u, v = uvs[loop.vertex_index]; uv.data[loop.index].uv = (u, 1.0 - v)
    for p in me.polygons: p.use_smooth = True
    me.validate(); me.update()
    if len(me.vertices) == len(g['normals']):
        try: me.normals_split_custom_set_from_vertices([conv(n).normalized() for n in g['normals']])
        except Exception as e: print('normales ignorées', nom, e)
    me.materials.append(m)
    o = bpy.data.objects.new(nom, me); col.objects.link(o); return o


def _vide(nom, col, taille=0.3):
    e = bpy.data.objects.new(nom, None); e.empty_display_size = taille; col.objects.link(e); return e


def importer(avatar, nom=None, visage=None, dossier=None, cheveux=None, sans=(), grosse_tete=1.5):
    """avatar : nom du dossier dans avatars/. visage : PNG 1024x1024 (alpha) à la place du visage d'origine.
    cheveux : (dossier_avatar, index) pour prendre la coiffure d'un autre avatar. sans : noms d'accessoires à ignorer.
    Renvoie dict(root, joints{part: empty}, parts{part: objet}, col, tete_mat)."""
    d = dossier or os.path.join(AVATARS, avatar)
    data = json.load(open(os.path.join(d, 'avatar.json')))
    nom = nom or avatar
    col = bpy.data.collections.new(nom); bpy.context.scene.collection.children.link(col)
    root = _vide(nom + '_root', col, 1.0)
    parts, joints, mats = {}, {}, {}
    tete_mat = None
    ordre = sorted(data['parts'], key=lambda k: data['parts'][k]['parent'] is not None)
    for pn in ordre:
        p = data['parts'][pn]
        if p['texture'] == 'body.png' or p['texture'].startswith('limb_'):
            if p['texture'] not in mats: mats[p['texture']] = mat_corps(f'{nom}_{p["texture"][:-4]}', os.path.join(d, p['texture']))
            m = mats[p['texture']]
        else:
            m = tete_mat = mat_tete(nom + '_tete', visage or os.path.join(d, p['texture']), p['color'])
        j = _vide(f'{nom}_{pn}_joint', col)
        o = maillage(f'{nom}_{pn}', p, m, col)
        if p['parent'] is None:
            j.parent = root; j.location = conv(p['center']) + Vector((0, 0, 3.0)); o.parent = j
        else:
            j.parent = parts[p['parent']]; j.location = conv(p['pivot']); o.parent = j
            o.location = conv(p['center']) - conv(p['pivot'])
        parts[pn], joints[pn] = o, j
    accs = [a for a in data['accessories'] if a['name'] not in sans]
    if cheveux:
        dc = os.path.join(AVATARS, cheveux[0]); dc_data = json.load(open(os.path.join(dc, 'avatar.json')))
        a = dict(dc_data['accessories'][cheveux[1]]); a['_dir'] = dc; accs.append(a)
    for a in accs:
        dd = a.get('_dir', d)
        tex = os.path.join(dd, a['texture']) if a['texture'] else None
        o = maillage(f'{nom}_{a["name"]}', a, mat_accessoire(f'{nom}_acc_{a["id"]}', tex, a['tint']), col)
        o.parent = parts[a['part']]
    P = dict(root=root, joints=joints, parts=parts, col=col, tete_mat=tete_mat, taille=data.get('height', 1.0), peau=tuple(data['parts']['Head']['color'][:3]) if 'Head' in data['parts'] else (0.9, 0.75, 0.6))
    repos(P)
    if grosse_tete and 'Head' in joints: joints['Head'].scale = (grosse_tete,) * 3   # têtes plus grosses = visages lisibles (comme les références)
    P['peau'] = tuple(lin(P['peau'])); P['nom'] = nom; P['torse_base'] = joints['Torso'].location.copy()
    return P


def poser(P, x, y, cap=0.0, echelle=1.0):
    """Pieds en (x, y), cap en degrés (0 = regarde +Y)."""
    import math
    P['root'].location = (x, y, 0); P['root'].rotation_euler = (0, 0, math.radians(cap)); P['root'].scale = (echelle,) * 3


def changer_visage(P, chemin):
    m = P['tete_mat']; t = m.node_tree.nodes[m['tex_visage']]
    t.image = bpy.data.images.load(chemin, check_existing=True)


def articuler(P, part, x=0, y=0, z=0):
    """Rotation d'un membre en degrés : x = lever devant/derrière, y = tourner, z = écarter."""
    import math
    P['joints'][part].rotation_euler = (math.radians(x), math.radians(y), math.radians(z))


def echarpe(P, couleur=(0.46, 0.27, 0.0), nom=None):
    """Écharpe nouée autour du cou (identité de Lou) : gros anneau arrondi sous le menton, nœud sur le côté et pan qui pend devant."""
    import paris as PA
    nom = nom or P['nom'] + '_echarpe'
    m = mat_tissu(nom + '_mat', couleur, grain=0.1)
    try: m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.03  # le reflet blanc délave le jaune
    except Exception: pass
    torse = P['parts']['Torso']
    a = _rond(PA.boite(nom + '_anneau', (2.0, 1.72, 0.36), (0, 0.02, 1.08), m, biseau=0.16), 3); a.parent = torse
    n = _rond(PA.boite(nom + '_noeud', (0.5, 0.34, 0.42), (-0.6, 0.86, 1.02), m, biseau=0.14), 3); n.parent = torse
    b = PA.boite(nom + '_pan', (0.44, 0.13, 0.8), (-0.62, 0.9, 0.5), m, biseau=0.05); b.parent = torse; b.rotation_euler = (-0.1, 0, 0.1)
    for k in range(3): PA.boite(nom + f'_frange{k}', (0.1, 0.1, 0.16), (-0.78 + k * 0.16, 0.94, 0.06), m).parent = torse
    return a


def repos(P, ecart=1.0, avant=0.0):
    """Pose de repos : bras le long du corps, très légèrement écartés (pas de pose en T ni bras collés)."""
    articuler(P, 'Right Arm', x=avant, z=ecart); articuler(P, 'Left Arm', x=-avant, z=-ecart)


def mat_tissu(nom, couleur, rough=0.88, grain=0.07):
    """Tissu mat : légère variation de teinte + petit relief tissé, reflet doux (sheen)."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    for k, v in (('Specular IOR Level', 0.25), ('Sheen Weight', 0.12), ('Sheen Roughness', 0.5)):
        try: b.inputs[k].default_value = v
        except Exception: pass
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[0].color = (*[c * (1 - grain) for c in couleur], 1); ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + grain)) for c in couleur], 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 55; nz2.inputs['Detail'].default_value = 2
    nt.links.new(tc.outputs['Object'], nz2.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.22; bump.inputs['Distance'].default_value = 0.05
    nt.links.new(nz2.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def veste(P, couleur=(0.5, 0.05, 0.05), nom=None, capuche=True, poche=True, bandes=True, boutons=False, col=None, prenom=None):
    """Sweat / veste en relief par-dessus le torse et les bras : coques arrondies (formes douces « jouet »), bord-côte, poche kangourou,
    fermeture, cordons, écusson, capuche, col, poignets. Le torse R6 fait 2 x 1 x 2 studs, centré sur l'origine de la pièce ; devant = +Y.
    boutons=True : veste boutonnée (boutons dorés) au lieu du zip ; col = couleur d'un col rabattu (sinon col du sweat)."""
    import paris as PA
    nom = nom or P['nom'] + '_veste'
    m = mat_tissu(nom + '_mat', couleur); fonce = mat_tissu(nom + '_fonce', tuple(c * 0.6 for c in couleur))
    creme = PA.mat('cordon', (0.95, 0.93, 0.88), 0.8); torse = P['parts']['Torso']; yf = 0.545
    _rond(PA.boite(nom + '_corps', (2.09, 1.09, 2.05), (0, 0, 0), m, biseau=0.14), 3).parent = torse
    PA.boite(nom + '_bord', (2.13, 1.13, 0.2), (0, 0, -0.93), fonce, biseau=0.06).parent = torse
    if poche:
        PA.boite(nom + '_poche', (1.2, 0.1, 0.52), (0, yf + 0.03, -0.48), mat_tissu(nom + '_poche_mat', tuple(c * 0.82 for c in couleur)), biseau=0.05).parent = torse
        pass
    if boutons:
        or_ = PA.mat('bouton_or', (0.83, 0.62, 0.22), 0.3, 1.0)
        for k in range(4): PA.cylindre(nom + f'_bouton{k}', 0.085, 0.05, (0.0, yf + 0.03, 0.62 - k * 0.36), or_, verts=12, rot=(1.5708, 0, 0), parent=torse)
        PA.boite(nom + '_patte', (0.3, 0.03, 1.7), (0, yf + 0.005, 0.05), fonce).parent = torse
    else:
        PA.boite(nom + '_zip', (0.07, 0.04, 1.8), (0, yf + 0.01, 0.05), fonce).parent = torse
        for sx in (-1, 1):
            PA.boite(nom + f'_cordon{sx}', (0.06, 0.05, 0.5), (sx * 0.22, yf + 0.02, 0.6), creme).parent = torse
            PA.boite(nom + f'_embout{sx}', (0.08, 0.07, 0.1), (sx * 0.22, yf + 0.02, 0.33), PA.mat('metal_cordon', (0.75, 0.75, 0.78), 0.3, 1.0)).parent = torse
    if prenom:  # prénom brodé sur la poitrine (on sait tout de suite qui est qui)
        from PIL import Image, ImageDraw, ImageFont
        W_, H_ = 430, 190; im = Image.new('RGB', (W_, H_), (244, 236, 216)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((8, 8, W_ - 9, H_ - 9), radius=26, outline=(196, 150, 60), width=9)
        def police(px):
            try:
                f = ImageFont.truetype(os.path.join(ICI, '..', 'studio3d', 'fonts', 'Montserrat.ttf'), px); f.set_variation_by_name('Black'); return f
            except Exception: return ImageFont.load_default()
        f = police(118); w = d.textlength(prenom, font=f)
        if w > W_ - 64: f = police(int(118 * (W_ - 64) / w)); w = d.textlength(prenom, font=f)
        bb = d.textbbox((0, 0), prenom, font=f); d.text(((W_ - w) / 2, (H_ - (bb[3] + bb[1])) / 2), prenom, fill=(52, 38, 30), font=f)
        chemin = os.path.join('/tmp', nom + '_prenom.png'); im.save(chemin)
        mp, nt, bs = _principled(nom + '_prenom_mat', 0.75); t = _tex(nt, chemin); nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
        PA.boite(nom + '_prenom', (0.68, 0.05, 0.3), (0.64, yf + 0.012, 0.5), mp, biseau=0.0).parent = torse   # à côté du cordon, jamais dessous
    else:
        PA.boite(nom + '_ecusson', (0.3, 0.04, 0.3), (0.6, yf + 0.01, 0.45), PA.mat(nom + '_ecu', (0.95, 0.78, 0.25), 0.5), biseau=0.08).parent = torse
    if capuche:
        PA.boite(nom + '_capuche', (1.5, 0.75, 0.5), (0, -0.55, 0.9), m, biseau=0.16).parent = torse
        PA.boite(nom + '_capuche2', (1.2, 0.5, 0.3), (0, -0.75, 1.2), m, biseau=0.12).parent = torse
        PA.boite(nom + '_doublure', (1.3, 0.4, 0.2), (0, -0.4, 1.15), fonce, biseau=0.06).parent = torse
    if col:
        mc = mat_tissu(nom + '_colmat', col)
        for sx in (-1, 1):
            o = PA.boite(nom + f'_col{sx}', (0.72, 0.5, 0.12), (sx * 0.42, 0.3, 1.07), mc, biseau=0.05); o.parent = torse; o.rotation_euler = (0.25, sx * 0.2, sx * -0.35)
        PA.boite(nom + '_col_dos', (1.5, 0.5, 0.12), (0, -0.3, 1.07), mc, biseau=0.05).parent = torse
    else:
        PA.boite(nom + '_col', (1.36, 1.12, 0.16), (0, 0.03, 1.07), m, biseau=0.07).parent = torse
    for part in ('Left Arm', 'Right Arm'):
        bras = P['parts'][part]
        _rond(PA.boite(nom + '_manche_' + part[0], (1.09, 1.09, 1.78), (0, 0, 0.13), m, biseau=0.14), 3).parent = bras
        PA.boite(nom + '_poignet_' + part[0], (1.13, 1.13, 0.2), (0, 0, -0.74), fonce, biseau=0.06).parent = bras
        for k in range(2 if bandes else 0):  # deux bandes crème sur le haut de la manche
            PA.boite(nom + f'_bande{k}_' + part[0], (1.11, 1.11, 0.07), (0, 0, 0.62 - k * 0.16), creme, biseau=0.02).parent = bras
    return m


def pantalon(P, couleur=(0.08, 0.09, 0.14), nom=None, revers=True):
    """Pantalon en relief sur les jambes (coques arrondies + revers en bas)."""
    import paris as PA
    nom = nom or P['nom'] + '_pantalon'
    m = mat_tissu(nom + '_mat', couleur, grain=0.05); fonce = mat_tissu(nom + '_fonce', tuple(c * 0.7 for c in couleur))
    for part in ('Left Leg', 'Right Leg'):
        j = P['parts'][part]
        _rond(PA.boite(nom + '_' + part[0], (1.02, 1.06, 1.7), (0, 0, 0.13), m, biseau=0.1), 3).parent = j
        if revers: PA.boite(nom + '_revers_' + part[0], (1.035, 1.1, 0.16), (0, 0, -0.66), fonce, biseau=0.04).parent = j
    return m


def _rond(o, seg=4):
    """Biseau plus rond (formes « jouet »)."""
    for m in o.modifiers:
        if m.type == 'BEVEL': m.segments = seg
    return o


def mains(P, couleur=None):
    """Mains rondes (moufles) au bout des bras : couleur de peau par défaut, ou gants. Le bras va de z +1 (épaule) à z -1 dans son repère."""
    import paris as PA
    m = PA.mat(f"{P['nom']}_main", couleur or P['peau'], 0.5)
    for part in ('Left Arm', 'Right Arm'):
        o = _rond(PA.boite(f"{P['nom']}_main_{part[0]}", (1.14, 1.14, 0.66), (0, 0, -1.0), m, biseau=0.3)); o.parent = P['parts'][part]
    return m


def chaussures(P, couleur=(0.35, 0.16, 0.08), semelle=(0.93, 0.9, 0.84)):
    """Chaussures rondes et brillantes au bas des jambes (devant = +Y)."""
    import paris as PA
    m = PA.mat(f"{P['nom']}_chaussure", couleur, 0.22, spec=0.7); ms = PA.mat(f"{P['nom']}_semelle", semelle, 0.6)
    for part in ('Left Leg', 'Right Leg'):
        j = P['parts'][part]
        _rond(PA.boite(f"{P['nom']}_ch_{part[0]}", (0.99, 1.45, 0.62), (0, 0.18, -0.7), m, biseau=0.24)).parent = j
        PA.boite(f"{P['nom']}_sem_{part[0]}", (1.01, 1.54, 0.12), (0, 0.2, -0.95), ms, biseau=0.05).parent = j
        PA.boite(f"{P['nom']}_bout_{part[0]}", (0.8, 0.5, 0.3), (0, 0.75, -0.8), m, biseau=0.14).parent = j
    return m


def pencher(P, avant=0.0, cote=0.0, tourne=0.0, dz=0.0):
    """Penche le buste (degrés ; avant > 0 = vers l'avant) en gardant les hanches en place. Les jambes sont redressées par l'appelant
    (articuler(P, 'Left Leg', x=avant + ...)). dz = petit décalage vertical (respiration, rebond)."""
    import math
    a = math.radians(-avant); j = P['joints']['Torso']
    j.rotation_euler = (a, math.radians(cote), math.radians(tourne))
    b = P['torse_base']; j.location = (b[0], b[1] - math.sin(a), b[2] + math.cos(a) - 1 + dz)
