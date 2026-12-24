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


def importer(avatar, nom=None, visage=None, dossier=None, cheveux=None, sans=()):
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
    P = dict(root=root, joints=joints, parts=parts, col=col, tete_mat=tete_mat, taille=data.get('height', 1.0))
    repos(P)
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


def echarpe(P, couleur=(0.98, 0.78, 0.15), nom='echarpe'):
    """Écharpe nouée autour du cou (identité de Lou) : anneau serré autour du cou + pan qui pend devant."""
    import paris as PA
    m = PA.mat(nom + '_mat', couleur, 0.9, grain=0.06, noise_scale=3)
    torse = P['parts']['Torso']
    a = PA.boite(nom + '_anneau', (1.5, 1.25, 0.3), (0, 0.02, 0.9), m, biseau=0.13); a.parent = torse
    b = PA.boite(nom + '_pan', (0.4, 0.14, 0.95), (-0.42, 0.6, 0.45), m, biseau=0.05); b.parent = torse; b.rotation_euler = (-0.06, 0, 0.08)
    return a


def repos(P, ecart=6.0, avant=0.0):
    """Pose de repos : bras le long du corps, très légèrement écartés (pas de pose en T ni bras collés)."""
    articuler(P, 'Right Arm', x=avant, z=-ecart); articuler(P, 'Left Arm', x=-avant, z=ecart)
