# Lieux de Brumeville en plus de la rue : cour d'école, chambre de Lou, arbres, lanterne tenue à la main.
import bpy, math, random, os
from mathutils import Vector
import paris as P
from paris import M, mat, boite, cylindre, hexc, facade, mat_paves, mat_brique, ICI


def arbre(nom, x, y, h=5.0 * M, rnd=None):
    rnd = rnd or random.Random(nom)
    tronc = mat('tronc', hexc('#5a4030'), 0.9, grain=0.1, noise_scale=2)
    feuille = mat('feuillage_arbre', hexc(rnd.choice(['#4e8f3c', '#5f9a3a', '#3f7f36'])), 0.8, grain=0.12, noise_scale=1.2)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = (x, y, 0)
    cylindre(nom + '_tronc', 0.22 * M, h * 0.55, (0, 0, h * 0.275), tronc, 10, r2=0.16 * M, parent=R)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, h * 0.72, h * 0.30), (h * 0.18, h * 0.05, h * 0.6, h * 0.22), (-h * 0.17, -h * 0.06, h * 0.63, h * 0.23), (0.02 * h, -0.15 * h, h * 0.85, h * 0.2))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(dx, dy, dz)); o = bpy.context.object
        o.data.materials.append(feuille); o.name = nom + f'_f{k}'; o.parent = R
    return R


def banc(nom, x, y, cap=0):
    bois = mat('banc_bois', hexc('#8a5a34'), 0.7, grain=0.08, noise_scale=2); fonte = mat('fonte', hexc('#23262b'), 0.45, 0.6)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = (x, y, 0); R.rotation_euler = (0, 0, math.radians(cap))
    for k in range(3): boite(nom + f'_l{k}', (1.8 * M, 0.12 * M, 0.04 * M), (0, -0.2 * M + k * 0.16 * M, 0.45 * M), bois, parent=R, biseau=0.01 * M)
    for k in range(2): boite(nom + f'_d{k}', (1.8 * M, 0.04 * M, 0.12 * M), (0, 0.22 * M, 0.65 * M + k * 0.17 * M), bois, parent=R, biseau=0.01 * M)
    for sx in (-1, 1):
        boite(nom + f'_p{sx}', (0.06 * M, 0.5 * M, 0.45 * M), (sx * 0.75 * M, 0, 0.22 * M), fonte, parent=R)
        boite(nom + f'_dos{sx}', (0.06 * M, 0.06 * M, 0.5 * M), (sx * 0.75 * M, 0.22 * M, 0.65 * M), fonte, parent=R)
    return R


def cour(rnd=None):
    """Cour d'école : bâtiment au fond (face +Y), sol bitume avec marelle, préau, bancs, arbres, grille."""
    rnd = rnd or random.Random(12)
    bitume = P.mat_pbr('bitume_tex', 'asphalt_03', echelle=4.0, mur=False, relief=0.3, lum=1.5, sat=0.6)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); g = bpy.context.object; g.name = 'cour_sol'
    g.scale = (60 * M, 60 * M, 1); bpy.ops.object.transform_apply(scale=True); g.data.materials.append(bitume)
    ecole = facade('ecole', 0, -16 * M, 24 * M, etages=2, couleur='#e6cfa6', cap=180, rnd=random.Random(31), boutique=False, mur='brique', horloge=True)
    bois = mat('bois_sombre', hexc('#3a2a22'), 0.6); pierre = P.mat_pierre()
    boite('ecole_portecadre', (2.4 * M, 0.4 * M, 3.2 * M), (0, -16 * M + 0.2 * M, 1.6 * M), pierre)
    for sx in (-1, 1): boite(f'ecole_porte{sx}', (0.9 * M, 0.1 * M, 2.7 * M), (sx * 0.48 * M, -16 * M + 0.42 * M, 1.35 * M), bois)
    boite('ecole_perron', (4 * M, 1.2 * M, 0.3 * M), (0, -16 * M + 1.0 * M, 0.15 * M), pierre)
    ens = P.affiche_texte('ens_ecole', [('ÉCOLE', 110, '#1b3a5c')], taille=(1800, 180), fond='#f3eadb')
    boite('ecole_ens', (6 * M, 0.08 * M, 0.6 * M), (0, -16 * M + 0.1 * M, 3.6 * M), ens, parent=None)
    facade('ecole_g', -17 * M, -14 * M, 8 * M, etages=3, couleur='#c9b48b', cap=90, rnd=random.Random(32), boutique=False)
    facade('ecole_d', 17 * M, -14 * M, 8 * M, etages=3, couleur='#9ec5de', cap=-90, rnd=random.Random(33), boutique=False)
    # préau : toit sur poteaux, devant le bâtiment
    zinc = mat('zinc', hexc('#5d6670'), 0.5, 0.3, grain=0.05); fonte = mat('fonte', hexc('#23262b'), 0.45, 0.6)
    for sx in (-1, 1):
        for k in range(3):
            cylindre(f'preau_p{sx}{k}', 0.08 * M, 3.0 * M, (sx * 5 * M, -13.5 * M + k * 1.5 * M, 1.5 * M), fonte, 10)
    boite('preau_toit', (11 * M, 4 * M, 0.15 * M), (0, -12 * M, 3.0 * M), zinc, rot=(math.radians(6), 0, 0))
    # marelle peinte
    peint = mat('peinture_sol', hexc('#e9e2d0'), 0.9)
    for k in range(6):
        y = 2 * M + k * 1.1 * M
        if k in (2, 5):
            for sx in (-1, 1): boite(f'marelle{k}{sx}', (1.0 * M, 1.0 * M, 0.01 * M), (sx * 0.55 * M + 4 * M, y, 0.005), peint)
        else: boite(f'marelle{k}', (1.0 * M, 1.0 * M, 0.01 * M), (4 * M, y, 0.005), peint)
    banc('banc1', -7 * M, -6 * M, cap=20); banc('banc2', 8 * M, -4 * M, cap=-30)
    arbre('arbre1', -9 * M, -9 * M, 6 * M, rnd); arbre('arbre2', 10 * M, -10 * M, 5.2 * M, rnd); arbre('arbre3', -12 * M, 2 * M, 6.5 * M, rnd)
    # grille et muret côté rue (devant, +Y)
    muret = mat('muret', hexc('#b9ad98'), 0.8, grain=0.08)
    boite('muret', (40 * M, 0.3 * M, 0.8 * M), (0, 12 * M, 0.4 * M), muret)
    for k in range(60): boite(f'grille{k}', (0.03 * M, 0.03 * M, 1.4 * M), (-20 * M + k * 0.67 * M, 12 * M, 1.5 * M), fonte)
    boite('grille_h', (40 * M, 0.04 * M, 0.04 * M), (0, 12 * M, 2.2 * M), fonte)
    P.lampadaire('cour_lamp', -6 * M, 8 * M); P.lampadaire('cour_lamp2', 7 * M, 9 * M)
    # fanions en travers de la cour et jardinières le long de l'école
    P.guirlande('cour_guir1', -4 * M, -14 * M, 14 * M, 4.6 * M, n=26, rnd=rnd); P.guirlande('cour_guir2', 4 * M, -15 * M, 15 * M, 5.0 * M, n=26, rnd=rnd)
    for k, xx in enumerate((-9, -6, 6, 9)): P.jardiniere(f'cour_jard{k}', None, xx * M, -15.2 * M, 0, 1.6 * M, rnd)
    return ecole


def chambre(nuit=True):
    """Chambre de Lou : boîte de 4,5 x 4,5 m, fenêtre sur le mur du fond (-Y), lit à gauche, table de nuit, affiche."""
    L, Pf, H = 4.5 * M, 4.5 * M, 2.7 * M
    parquet = mat_brique('parquet', '#9a6e45', mortier='#6b4a2d', taille=0.12)
    murs = mat('mur_chambre', hexc('#d9e4ec') if nuit else hexc('#eef1e6'), 0.9, grain=0.04)
    plafond = mat('plafond', hexc('#f2f2ee'), 0.9)
    boite('ch_sol', (L, Pf, 0.1), (0, 0, -0.05), parquet)
    boite('ch_plafond', (L, Pf, 0.1), (0, 0, H + 0.05), plafond)
    boite('ch_mur_fond', (L, 0.2, H), (0, -Pf / 2 - 0.1, H / 2), murs)
    boite('ch_mur_avant', (L, 0.2, H), (0, Pf / 2 + 0.1, H / 2), murs)
    for sx in (-1, 1): boite(f'ch_mur{sx}', (0.2, Pf, H), (sx * (L / 2 + 0.1), 0, H / 2), murs)
    # fenêtre sur le mur du fond : vitre lumineuse (nuit bleue ou jour chaud), croisillons, rideaux
    lum = mat('vitre_nuit', hexc('#1c2d55'), 0.3, emission=(hexc('#3a5a9a'), 1.2)) if nuit else mat('vitre_jour', hexc('#dfe9f2'), 0.3, emission=(hexc('#fff1dc'), 2.5))
    blanc = mat('blanc_cadre', hexc('#f4f1ea'), 0.6)
    fw, fh, fz = 1.3 * M, 1.4 * M, 1.5 * M
    boite('ch_vitre', (fw, 0.06, fh), (0.3 * M, -Pf / 2 + 0.02, fz), lum)
    for dx in (-1, 1): boite(f'ch_cadre{dx}', (0.08 * M, 0.1 * M, fh + 0.16 * M), (0.3 * M + dx * (fw / 2 + 0.04 * M), -Pf / 2 + 0.05 * M, fz), blanc)
    for dz in (-1, 1): boite(f'ch_cadreh{dz}', (fw + 0.16 * M, 0.1 * M, 0.08 * M), (0.3 * M, -Pf / 2 + 0.05 * M, fz + dz * (fh / 2 + 0.04 * M)), blanc)
    boite('ch_crois', (0.04 * M, 0.08 * M, fh), (0.3 * M, -Pf / 2 + 0.06 * M, fz), blanc)
    rideau = mat('rideau_ch', hexc('#e8b86d'), 0.9, grain=0.06, noise_scale=3)
    for dx in (-1, 1): boite(f'ch_rideau{dx}', (0.35 * M, 0.12 * M, fh + 0.5 * M), (0.3 * M + dx * (fw / 2 + 0.2 * M), -Pf / 2 + 0.14 * M, fz + 0.1 * M), rideau)
    # lit le long du mur gauche
    bois = mat('bois_lit', hexc('#7a5236'), 0.7, grain=0.06); drap = mat('drap', hexc('#f1ede4'), 0.95); couv = mat('couverture', hexc('#4f7fb0'), 0.95, grain=0.08, noise_scale=2)
    lx, ly = -L / 2 + 0.55 * M, -0.4 * M
    boite('lit_cadre', (1.05 * M, 2.0 * M, 0.3 * M), (lx, ly, 0.15 * M), bois)
    boite('lit_matelas', (0.95 * M, 1.9 * M, 0.18 * M), (lx, ly, 0.39 * M), drap, biseau=0.03 * M)
    boite('lit_couv', (0.97 * M, 1.25 * M, 0.12 * M), (lx, ly + 0.3 * M, 0.52 * M), couv, biseau=0.03 * M)
    boite('lit_oreiller', (0.6 * M, 0.4 * M, 0.14 * M), (lx, ly - 0.7 * M, 0.52 * M), drap, biseau=0.05 * M)
    boite('lit_tete', (1.05 * M, 0.08 * M, 0.9 * M), (lx, ly - 1.0 * M, 0.45 * M), bois)
    # table de nuit + lampe
    boite('tn', (0.45 * M, 0.4 * M, 0.55 * M), (lx + 0.75 * M, ly - 0.8 * M, 0.275 * M), bois)
    cylindre('tn_lampe_pied', 0.03 * M, 0.25 * M, (lx + 0.75 * M, ly - 0.8 * M, 0.67 * M), mat('laiton', hexc('#c9a24a'), 0.35, 0.9), 8)
    cylindre('tn_lampe', 0.14 * M, 0.18 * M, (lx + 0.75 * M, ly - 0.8 * M, 0.88 * M), mat('abatjour', hexc('#f3d9a0'), 0.8, emission=(hexc('#ffd48a'), 3.0 if nuit else 0.0)), 12, r2=0.1 * M)
    # tapis, affiche, étagère
    boite('tapis', (1.8 * M, 1.4 * M, 0.02), (0.6 * M, 0.3 * M, 0.01), mat('tapis', hexc('#c0533f'), 0.95, grain=0.1, noise_scale=2))
    boite('affiche_ch', (0.6 * M, 0.02, 0.85 * M), (L / 2 - 0.02, 0.6 * M, 1.6 * M), mat('affiche_mur', hexc('#f0c27f'), 0.9))
    boite('etagere_ch', (1.2 * M, 0.25 * M, 0.04 * M), (1.0 * M, Pf / 2 - 0.13 * M, 1.7 * M), bois)
    for k, c in enumerate(['#e76f51', '#2a9d8f', '#e9c46a', '#264653']): boite(f'livre{k}', (0.05 * M, 0.18 * M, 0.25 * M), (0.6 * M + k * 0.09 * M, Pf / 2 - 0.13 * M, 1.85 * M), mat('livre_' + c, hexc(c), 0.7))
    if nuit:  # lumière de la lampe de chevet
        l = bpy.data.lights.new('chevet', 'POINT'); l.energy = 750; l.color = hexc('#ffd48a'); l.shadow_soft_size = 0.3
        o = bpy.data.objects.new('chevet', l); bpy.context.scene.collection.objects.link(o); o.location = (lx + 0.75 * M, ly - 0.8 * M, 1.0 * M)
        lf = bpy.data.lights.new('fenetre', 'AREA'); lf.energy = 1100; lf.color = hexc('#6a8fd0'); lf.size = 1.3 * M; lf.specular_factor = 0
        of = bpy.data.objects.new('fenetre', lf); bpy.context.scene.collection.objects.link(of); of.location = (0.3 * M, -Pf / 2 + 0.3 * M, fz); of.rotation_euler = (math.radians(-90), 0, 0)
    return None


def _mat_verre_lanterne(nom, allumee=0.0, t=1.0):
    """Verre de lanterne : sombre et bleuté éteint ; allumé, la lueur part du centre de chaque vitre (petite lueur) puis gagne tout le verre.
    Nœuds « rayon » (jusqu'où la lueur s'étend depuis le centre du verre) et « force », réglés par allumer()."""
    verre = bpy.data.materials.new(nom + '_verre'); verre.use_nodes = True; nt = verre.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.2, 0.25, 0.32, 1); b.inputs['Roughness'].default_value = 0.1   # éteinte : verre sombre bleuté
    try: b.inputs['Specular IOR Level'].default_value = 0.8
    except Exception: pass
    b.inputs['Emission Color'].default_value = (1.0, 0.70, 0.26, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(tc.outputs['Object'], ln.inputs[0])
    r = nt.nodes.new('ShaderNodeValue'); r.name = 'rayon'; f = nt.nodes.new('ShaderNodeValue'); f.name = 'force'
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; nt.links.new(r.outputs[0], sub.inputs[0]); nt.links.new(ln.outputs['Value'], sub.inputs[1])
    div = nt.nodes.new('ShaderNodeMath'); div.operation = 'DIVIDE'; div.use_clamp = True; nt.links.new(sub.outputs[0], div.inputs[0]); div.inputs[1].default_value = 0.16 * t
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; nt.links.new(div.outputs[0], mul.inputs[0]); nt.links.new(f.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], b.inputs['Emission Strength']); verre['t'] = t
    return verre


def _lanterne(nom, R, verre, t=1.0):
    """Lanterne de laiton façon jouet, suspendue sous R (anneau en z 0, corps vers le bas) : anneau, toit en pyramide, 4 montants,
    vitres (matériau « verre » émissif quand elle brille), croisillons, socle."""
    laiton = mat('laiton_lanterne', hexc('#d9a441'), 0.28, 1.0); sombre = mat('laiton_fonce', hexc('#8a5e22'), 0.4, 1.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.2 * t, minor_radius=0.04 * t, major_segments=20, minor_segments=8, location=(0, 0, -0.2 * t), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.name = nom + '_anneau'; o.data.materials.append(laiton); o.parent = R
    for p in o.data.polygons: p.use_smooth = True
    cylindre(nom + '_pommeau', 0.085 * t, 0.12 * t, (0, 0, -0.44 * t), laiton, verts=10, parent=R)
    cylindre(nom + '_toit', 0.56 * t, 0.3 * t, (0, 0, -0.63 * t), laiton, verts=4, rot=(0, 0, math.radians(45)), r2=0.12 * t, parent=R)
    boite(nom + '_plaque_h', (0.84 * t, 0.84 * t, 0.08 * t), (0, 0, -0.81 * t), sombre, parent=R, biseau=0.02 * t)
    boite(nom + '_verre', (0.6 * t, 0.6 * t, 0.78 * t), (0, 0, -1.24 * t), verre, parent=R)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        boite(nom + f'_mont{k}', (0.09 * t, 0.09 * t, 0.8 * t), (math.cos(a) * 0.43 * t, math.sin(a) * 0.43 * t, -1.24 * t), laiton, parent=R)
    for k in range(4):  # croisillon fin au milieu de chaque vitre
        a = k * math.pi / 2
        boite(nom + f'_crois{k}', (0.6 * t, 0.03 * t, 0.035 * t), (math.cos(a) * 0.305 * t, math.sin(a) * 0.305 * t, -1.24 * t), laiton, rot=(0, 0, a + math.pi / 2), parent=R)
    boite(nom + '_plaque_b', (0.84 * t, 0.84 * t, 0.09 * t), (0, 0, -1.68 * t), sombre, parent=R, biseau=0.02 * t)
    boite(nom + '_pied', (0.66 * t, 0.66 * t, 0.07 * t), (0, 0, -1.76 * t), laiton, parent=R)
    l = bpy.data.lights.new(nom + '_lum', 'POINT'); l.energy = 0.0; l.color = (1.0, 0.74, 0.36); l.shadow_soft_size = 0.5 * t
    o = bpy.data.objects.new(nom + '_lum', l); bpy.context.scene.collection.objects.link(o); o.parent = R; o.location = (0, 0, -1.24 * t)
    try: l.use_shadow = False
    except Exception: pass
    return l


def _etincelles(nom, R, t=1.0, n=7, graine=1):
    """Petites étoiles à 6 branches autour du verre (visibles seulement quand la lanterne brille fort) : la lueur « pétille »."""
    rnd = random.Random(graine); L, r0 = 0.22 * t, 0.035 * t
    verts, faces = [], []
    for axe in range(3):  # trois fuseaux croisés
        u = [0, 0, 0]; u[axe] = 1; v = [0, 0, 0]; v[(axe + 1) % 3] = 1; w = [0, 0, 0]; w[(axe + 2) % 3] = 1; i0 = len(verts)
        verts += [tuple(c * L for c in u), tuple(-c * L for c in u)] + [tuple(v[i] * r0 * a + w[i] * r0 * b_ for i in range(3)) for a, b_ in ((1, 0), (0, 1), (-1, 0), (0, -1))]
        for k in range(4): faces += [(i0, i0 + 2 + k, i0 + 2 + (k + 1) % 4), (i0 + 1, i0 + 2 + (k + 1) % 4, i0 + 2 + k)]
    me = bpy.data.meshes.new(nom + '_etoile'); me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat('etincelle', hexc('#fff3c4'), 0.4, emission=(hexc('#ffd77a'), 14.0)))
    res = []
    for k in range(n):
        o = bpy.data.objects.new(f'{nom}_et{k}', me); bpy.context.scene.collection.objects.link(o); o.parent = R
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.85, 1.75) * t
        o.location = (math.cos(a) * r, math.sin(a) * r, (-1.24 + rnd.uniform(-1.0, 1.3)) * t); o.scale = (0, 0, 0)
        o['phase'] = rnd.uniform(0, 6.28); o['taille'] = rnd.uniform(0.6, 1.25); o.visible_shadow = False; res.append(o)
    return res


def lanterne_main(Pj, nom, allumee=0.0, taille=1.0, bras='Left Arm'):
    """Lanterne tenue dans la main gauche : elle pend toujours à la verticale sous la main, quel que soit le geste du bras
    (contrainte de position sur la main, rotation = cap du perso seulement)."""
    verre = _mat_verre_lanterne(nom, allumee, taille)
    main = bpy.data.objects.new(nom + '_prise', None); bpy.context.scene.collection.objects.link(main); main.parent = Pj['parts'][bras]; main.location = (0, 0.0, -1.0)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R)
    c = R.constraints.new('COPY_LOCATION'); c.target = main
    c = R.constraints.new('COPY_ROTATION'); c.target = Pj['root']; c.use_x = False; c.use_y = False; c.use_z = True
    lum = _lanterne(nom, R, verre, taille)
    lan = dict(mat=verre, lum=lum, root=R, prise=main, etincelles=_etincelles(nom, R, taille, graine=sum(ord(c) for c in nom))); allumer(lan, allumee); return lan


JAUNE_LANTERNE = (1.0, 0.70, 0.26)
def allumer(lan, v, t=0.0, lum=1.0, couleur=None):
    """couleur : teinte de la lueur en RVB linéaire (None = jaune de toujours). Dans cette ville, une lanterne rose = son porteur est amoureux."""
    nt = lan['mat'].node_tree; b = nt.nodes['Principled BSDF']; tt = lan['mat'].get('t', 1.0); p = min(1.0, v / 0.8)
    c = tuple(couleur) if couleur is not None else JAUNE_LANTERNE
    b.inputs['Emission Color'].default_value = (c[0], c[1], c[2], 1); lan['lum'].color = (1.0, 0.74, 0.36) if couleur is None else tuple(0.35 + 0.65 * x for x in c)
    nt.nodes['rayon'].outputs[0].default_value = tt * (0.35 + 0.55 * p)                      # le verre fait 0,30 à 0,57 t du centre
    nt.nodes['force'].outputs[0].default_value = 9.0 * v + (2.6 * (1 - p) if v > 0.005 else 0.0)  # une petite lueur reste vive en son centre
    k = min(1.0, v / 0.9) ** 2; clair = (0.9, 0.8, 0.52) if couleur is None else tuple(0.25 + 0.7 * x for x in c)
    b.inputs['Base Color'].default_value = (0.2 + (clair[0] - 0.2) * k, 0.25 + (clair[1] - 0.25) * k, 0.32 + (clair[2] - 0.32) * k, 1)   # faible lueur = verre encore sombre
    lan['lum'].energy = 70.0 * v * lum
    for o in lan.get('etincelles', ()):  # étincelles : apparaissent au-dessus de 1,3, pétillent et tournent
        k = max(0.0, min(1.4, (v - 1.3) / 1.2)) * o['taille'] * (0.5 + 0.5 * math.sin(t * 9.0 + o['phase']))
        o.scale = (k, k, k); o.rotation_euler = (t * 0.8 + o['phase'], 0, t * 1.7 + o['phase'])


# ---------- accessoires de mise en scène (une idée visuelle par phrase, comme les comptes de référence)
def _mat_image(nom, chemin, emission=0.0):
    """Matériau image (décalque) ; emission > 0 = lisible même dans le noir (bulles, calendrier de nuit)."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(chemin, check_existing=True)
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8
    if emission: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emission
    return m


def _mat_pil(nom, im, emission=0.0):
    chemin = os.path.join('/tmp', nom + '.png'); im.save(chemin); return _mat_image(nom, chemin, emission)


def _police(px):
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(ICI, '..', 'studio3d', 'fonts', 'Montserrat.ttf'), px)
    try: f.set_variation_by_name('Black')
    except Exception: pass
    return f


def panneau(nom, lignes, pos, cap=0, larg=1.6 * M, fond='#f4efe4', cadre='#3a2a1a', pied=True, emission=0.0, ratio=460 / 700):
    """Panneau / pancarte avec du texte (lignes = [(texte, px, couleur), ...]), face à +Y tourné de cap. ratio = hauteur / largeur.
    emission > 0 : la face reste lisible à contre-jour ou la nuit (étiquettes « JOUR 1 » posées devant la caméra)."""
    from PIL import Image, ImageDraw
    H = int(700 * ratio); im = Image.new('RGB', (700, H), fond); d = ImageDraw.Draw(im)
    y = (H - (sum(px + 16 for _, px, _ in lignes) - 16)) / 2 - 10
    for t, px, col in lignes:
        f = _police(px); w = d.textlength(t, font=f); d.text(((700 - w) / 2, y), t, fill=col, font=f); y += px + 16
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = pos; R.rotation_euler = (0, 0, math.radians(cap))
    h = larg * ratio; z = 1.3 * M if pied else 0
    boite(nom + '_cadre', (larg + 0.09 * larg, 0.06 * M, h + 0.09 * larg), (0, 0, z + h / 2), mat('pan_cadre_' + cadre, hexc(cadre), 0.7, emission=(hexc(cadre), emission * 0.6) if emission else None), parent=R, biseau=0.035 * larg)
    boite(nom + '_face', (larg, 0.02 * M, h), (0, 0.035 * M, z + h / 2), _mat_pil(nom + '_img', im, emission), parent=R)
    if pied:
        for sx in (-1, 1): boite(nom + f'_pied{sx}', (0.07 * M, 0.07 * M, z), (sx * larg * 0.35, 0, z / 2), mat('pan_cadre_' + cadre, hexc(cadre), 0.7), parent=R)
    return R


def lucioles(nom, centre, dims=(8.0, 8.0, 7.0), n=30, taille=0.09, graine=1):
    """Petites lueurs dorées qui montent doucement (la lumière des lanternes « pétille » dans l'air) : n points dans une boîte dims."""
    rnd = random.Random(graine); m = mat('luciole', hexc('#ffe9a8'), 0.4, emission=(hexc('#ffcf78'), 24.0))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0, location=(0, 0, 0)); src = bpy.context.object; me = src.data; me.materials.append(m)
    bpy.data.objects.remove(src, do_unlink=True)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = centre; pts = []
    for k in range(n):
        o = bpy.data.objects.new(f'{nom}_{k}', me); bpy.context.scene.collection.objects.link(o); o.parent = R; o.visible_shadow = False
        pts.append(dict(o=o, x=rnd.uniform(-0.5, 0.5) * dims[0], y=rnd.uniform(-0.5, 0.5) * dims[1], z=rnd.uniform(0, 1) * dims[2], ph=rnd.uniform(0, 6.28),
                        v=rnd.uniform(0.5, 1.3), s=taille * rnd.uniform(0.5, 1.6)))
    L = dict(root=R, pts=pts, h=dims[2]); animer_lucioles(L, 0.0); return L


def animer_lucioles(L, t):
    for p in L['pts']:
        z = (p['z'] + t * p['v']) % L['h']; k = math.sin(math.pi * z / L['h']) ** 0.6 * (0.7 + 0.3 * math.sin(t * 7 + p['ph'])) * p['s']
        p['o'].location = (p['x'] + 0.3 * math.sin(t * 1.3 + p['ph']), p['y'] + 0.3 * math.cos(t * 1.1 + p['ph'] * 1.7), z); p['o'].scale = (k, k, k)


def calendrier(nom, pos, cap=0, titre='SEPTEMBRE', croix=0, larg=1.4 * M, jours=7):
    """Calendrier mural : titre + rangée de jours, les `croix` premiers barrés en rouge."""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (700, 520), '#f6f1e6'); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 700, 110), fill='#c0392b'); f = _police(64); w = d.textlength(titre, font=f); d.text(((700 - w) / 2, 22), titre, fill='white', font=f)
    cw = 640 / jours; f2 = _police(34)
    for j in range(jours):
        x0 = 30 + j * cw; d.rectangle((x0 + 4, 160, x0 + cw - 4, 420), outline='#8a7f70', width=4)
        t = str(j + 1); w = d.textlength(t, font=f2); d.text((x0 + cw / 2 - w / 2, 170), t, fill='#4a4036', font=f2)
        if j < croix:
            d.line((x0 + 16, 230, x0 + cw - 16, 405), fill='#c0392b', width=14); d.line((x0 + cw - 16, 230, x0 + 16, 405), fill='#c0392b', width=14)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = pos; R.rotation_euler = (0, 0, math.radians(cap))
    h = larg * 520 / 700
    boite(nom + '_fond', (larg + 0.04 * M, 0.03 * M, h + 0.04 * M), (0, 0, 0), mat('cal_bord', hexc('#ffffff'), 0.8), parent=R)
    boite(nom + '_face', (larg, 0.02 * M, h), (0, 0.02 * M, 0), _mat_pil(nom + '_img', im, emission=0.5), parent=R)
    return R


def _disque_image(nom, r, m, n=48):
    """Disque face à -Y dont l'UV couvre toute l'image (portrait rond)."""
    me = bpy.data.meshes.new(nom); vs = [(0, 0, 0)] + [(math.cos(2 * math.pi * k / n) * r, 0, math.sin(2 * math.pi * k / n) * r) for k in range(n)]
    me.from_pydata(vs, [], [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)]); me.update(); uv = me.uv_layers.new(name='UVMap')
    for lp in me.loops:
        x, _, z = vs[lp.vertex_index]; uv.data[lp.index].uv = (0.5 + 0.5 * x / r, 0.5 + 0.5 * z / r)
    me.materials.append(m); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o


def bulle_pensee(nom, pos, image, taille=1.2 * M, cap=0):
    """Bulle de pensée : médaillon blanc rond avec le portrait dedans + trois petites bulles qui descendent vers la tête
    (pos = centre, taille = diamètre du portrait ; face à -Y tournée de cap)."""
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = pos; R.rotation_euler = (0, 0, math.radians(cap))
    blanc = mat('bulle_blanc2', (0.86, 0.88, 0.92), 0.6, emission=((0.9, 0.92, 1.0), 0.22)); r = taille / 2
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0), segments=40, ring_count=20); o = bpy.context.object
    o.name = nom + '_nuage'; o.scale = (r * 1.16, r * 0.3, r * 1.16); o.data.materials.append(blanc); o.parent = R
    for p in o.data.polygons: p.use_smooth = True
    d = _disque_image(nom + '_img', r, _mat_image(nom + '_imgm', image, emission=0.75)); d.parent = R; d.location = (0, -r * 0.3, 0)
    for k, (dx, dz, rr) in enumerate(((0.62, -0.98, 0.2), (0.86, -1.36, 0.13), (1.02, -1.64, 0.08))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * rr, location=(0, 0, 0), segments=16, ring_count=10); o = bpy.context.object
        o.name = nom + f'_b{k}'; o.location = (-dx * r, 0, dz * r); o.data.materials.append(blanc); o.parent = R
        for p in o.data.polygons: p.use_smooth = True
    return R


def texte3d(nom, texte, pos, cap=0, taille=1.0 * M, couleur='#ffd23c', epaisseur=0.12, emission=0.6):
    """Texte en volume (Montserrat Black) centré, face à -Y (vers une caméra placée en -Y), tourné de cap."""
    c = bpy.data.curves.new(nom + '_c', type='FONT'); c.body = texte; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    try:
        c.font = bpy.data.fonts.load(os.path.join(ICI, '..', 'studio3d', 'fonts', 'Montserrat-Black.ttf'), check_existing=True)   # graisse 900 statique (la police variable se chargeait en maigre)
    except Exception: pass
    c.extrude = epaisseur * M * 0.5; c.bevel_depth = 0.01 * M; c.size = taille
    o = bpy.data.objects.new(nom, c); bpy.context.scene.collection.objects.link(o)
    o.location = pos; o.rotation_euler = (math.radians(90), 0, math.radians(cap)); o.data.materials.append(mat(f'txt_{couleur}_{emission}', hexc(couleur), 0.5, emission=(hexc(couleur), emission)))
    return o


def lanterne_posee(nom, pos, allumee=1.0, taille=1.0):
    """Lanterne posée (sur un banc, au sol) : même modèle que lanterne_main."""
    verre = _mat_verre_lanterne(nom, allumee, taille)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = (pos[0], pos[1], pos[2] + 1.8 * taille)
    lum = _lanterne(nom, R, verre, taille)
    lan = dict(mat=verre, lum=lum, root=R, etincelles=_etincelles(nom, R, taille, graine=sum(ord(c) for c in nom))); allumer(lan, allumee); return lan


# ------------------------------------------------------------------ place de l'école (décor héros, style jouet)
def horloge(nom, parent, x, y, z, r=1.5):
    blanc = mat('cadran', hexc('#fbf7ec'), 0.5); laiton = mat('laiton', hexc('#d8a640'), 0.25, metal=1.0); noir = mat('aiguille', hexc('#1c1d20'), 0.4)
    cylindre(nom + '_cercle', r * 1.14, 0.3, (x, y - 0.1, z), laiton, 32, rot=(math.radians(90), 0, 0), parent=parent)
    cylindre(nom + '_cadran', r, 0.34, (x, y - 0.14, z), blanc, 32, rot=(math.radians(90), 0, 0), parent=parent)
    for k in range(12):
        a = 2 * math.pi * k / 12
        boite(nom + f'_h{k}', (0.09, 0.06, 0.26 if k % 3 else 0.42), (x + math.sin(a) * r * 0.8, y - 0.32, z + math.cos(a) * r * 0.8), noir, rot=(0, a, 0), parent=parent)
    boite(nom + '_petite', (0.13, 0.06, r * 0.5), (x - 0.27 * r * 0.5, y - 0.36, z + 0.42 * r * 0.5), noir, rot=(0, math.radians(-33), 0), parent=parent)
    boite(nom + '_grande', (0.09, 0.06, r * 0.78), (x + 0.33 * r * 0.4, y - 0.4, z + 0.31 * r * 0.4 + r * 0.22), noir, rot=(0, math.radians(25), 0), parent=parent)


def arbre_rond(nom, x, y, h=5.2 * M, rnd=None, bac=True):
    """Arbre « jouet » : tronc droit, houppier en grappes de boules lisses, bac rond en pierre."""
    rnd = rnd or random.Random(nom)
    tronc = mat('tronc', hexc('#6a4a34'), 0.85)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = (x, y, 0)
    cylindre(nom + '_tronc', 0.2 * M, h * 0.6, (0, 0, h * 0.3), tronc, 12, r2=0.13 * M, parent=R)
    verts = ['#5c9e45', '#6aa84a', '#4f8f3e', '#78b257']
    for k in range(9):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(0, h * 0.2); r = h * rnd.uniform(0.15, 0.24)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=r, location=(math.cos(a) * d, math.sin(a) * d, h * rnd.uniform(0.62, 0.9))); o = bpy.context.object
        for p in o.data.polygons: p.use_smooth = True
        o.data.materials.append(mat('feuillage_' + verts[k % 4], hexc(verts[k % 4]), 0.85)); o.name = nom + f'_f{k}'; o.parent = R
    if bac:
        pierre = mat('bac_pierre', hexc('#e6dcc6'), 0.75)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.85 * M, minor_radius=0.14 * M, location=(0, 0, 0.14 * M), major_segments=28, minor_segments=10); t = bpy.context.object
        for p in t.data.polygons: p.use_smooth = True
        t.data.materials.append(pierre); t.name = nom + '_bac'; t.parent = R
        cylindre(nom + '_terre', 0.82 * M, 0.2 * M, (0, 0, 0.1 * M), mat('terre', hexc('#5b4636'), 0.95), 24, parent=R)
    return R


def place_ecole(rnd=None, fond=True):
    """Place pavée devant l'école de Brumeville. L'école est au fond (mur à y = 2M, face vers -Y) ; les persos jouent entre y = -1M et -14M.
    Rosace de pavés centrée en (0, -5M). Façades colorées à gauche, à droite et en face (y = -24M) pour les contrechamps."""
    import jouet as J
    rnd = rnd or random.Random(12)
    W = 16 * M; x0 = -W / 2; yf = 2 * M; H1 = 17.0
    J.paves('paves_place', -19 * M, -27 * M, 19 * M, yf + 0.5 * M, rnd=random.Random(5), cercle=(0, -5 * M, 2.3 * M))
    # --- rez-de-chaussée en blocs de pierre
    cxp = W / 2; porte = (cxp - 3.9, 0.0, cxp + 3.9, 11.6, True)
    fen = [(cxp + s * d - 2.4, 3.4, cxp + s * d + 2.4, 10.8, True) for s in (-1, 1) for d in (12.0, 21.0)]
    mur = J.mur_blocs('ecole_rdc', W, H1, [porte] + fen, couleur='#f1e4c8', pos=(x0, yf, 0), rnd=random.Random(2))
    J.arche('ecole_porte_arc', mur, *porte[:4], ep=0.75, prof=0.85)
    J.porte_arche('ecole_porte', mur, porte[0], porte[2], porte[3], couleur='#2f6b62', y=0.45)
    for k, f in enumerate(fen):
        J.arche(f'ecole_fen_arc{k}', mur, *f[:4], ep=0.5, prof=0.7)
        J.fenetre_arche(f'ecole_fen{k}', mur, *f[:4], y=0.4)
        P.jardiniere(f'ecole_jard{k}', mur, (f[0] + f[2]) / 2, -0.75, f[1] + 0.05, 4.2, rnd)
    trim = mat('trim_creme', hexc('#f8f1e1'), 0.6)
    boite('ecole_socle', (W + 0.6, 0.9, 1.3), (W / 2, -0.25, 0.65), mat('socle_pierre', hexc('#d9cbb0'), 0.8), parent=mur, biseau=0.06)
    boite('ecole_corniche1', (W + 1.0, 1.3, 0.7), (W / 2, -0.35, H1 + 0.35), trim, parent=mur, biseau=0.08)
    boite('ecole_corniche1b', (W + 0.6, 0.9, 0.35), (W / 2, -0.2, H1 - 0.15), trim, parent=mur, biseau=0.05)
    boite('ecole_marche', (11.5, 2.4, 0.5), (cxp, -1.2, 0.25), mat('marche_pierre', hexc('#e4d8c0'), 0.75), parent=mur, biseau=0.08)
    boite('ecole_marche2', (9.6, 1.4, 0.9), (cxp, -0.7, 0.45), mat('marche_pierre', hexc('#e4d8c0'), 0.75), parent=mur, biseau=0.08)
    J.auvent('ecole_auvent', mur, cxp - 7.2, cxp + 7.2, 15.2, prof=4.2, couleur='#1f6f6b', texte='ÉCOLE', bandeau=1.9, y=-0.4)
    for s in (-1, 1): J.lampe_murale(f'ecole_lampe{s}', mur, cxp + s * 6.6, 8.6, y=-0.5, allumee=0.0, taille=1.35)
    # plaque et cloche
    plaque = J.lettres('ecole_plaque_txt', 'BRUMEVILLE', 0.62, (cxp - 16.5, -0.62, 12.6), mur, couleur='#3a2f25', metal=0.0, rough=0.6, ep=0.04)
    boite('ecole_plaque', (7.2, 0.14, 1.3), (cxp - 16.5, -0.5, 12.6), mat('plaque_email', hexc('#f4ead2'), 0.35), parent=mur, biseau=0.05)
    # --- étage : enduit ocre, fenêtres cintrées à volets, horloge
    H2 = 14.5; ocre = mat('ecole_ocre', hexc('#efc272'), 0.8, grain=0.035, noise_scale=1.2)
    boite('ecole_etage', (W, 1.2, H2), (W / 2, 0.6, H1 + 0.7 + H2 / 2), ocre, parent=mur)
    for k, d in enumerate((-21.0, -12.0, 12.0, 21.0)):
        f = (cxp + d - 2.1, H1 + 3.4, cxp + d + 2.1, H1 + 11.4)
        boite(f'ecole_f2_emb{k}', (4.2, 0.3, 8.0 - 2.1), (cxp + d, 0.12, f[1] + (8.0 - 2.1) / 2), mat('emb', hexc('#b58f4c'), 0.8), parent=mur)
        J.fenetre_arche(f'ecole_f2_{k}', mur, *f, y=-0.02, volets='#2f7f78')
        J.arche(f'ecole_f2_arc{k}', mur, *f, ep=0.4, prof=0.35, y=0.0)
    horloge('ecole_horloge', mur, cxp, 0.0, H1 + 7.6, r=2.6)
    boite('ecole_corniche2', (W + 1.2, 1.6, 0.8), (W / 2, -0.3, H1 + 0.7 + H2 + 0.4), trim, parent=mur, biseau=0.08)
    for k in range(int(W / 1.3)):
        boite(f'ecole_dent{k}', (0.6, 0.5, 0.5), (0.65 + k * 1.3, -0.75, H1 + 0.7 + H2 - 0.25), trim, parent=mur)
    # toit en pente tuilé + fronton
    tuile = P.mat_pbr('tuiles_ecole', 'clay_roof_tiles_02', 2.2, mur=False, teinte=(1.0, 0.9, 0.85), relief=0.8, lum=1.1, sat=1.0)
    zt = H1 + 0.7 + H2 + 0.8
    boite('ecole_toit', (W + 1.6, 9.0, 0.4), (W / 2, 3.6, zt + 2.2), tuile, rot=(math.radians(-28), 0, 0), parent=mur)
    boite('ecole_pignon', (W, 0.6, 4.4), (W / 2, 7.2, zt + 2.2), ocre, parent=mur)
    # mât et drapeau
    cylindre('ecole_mat', 0.09, 6.0, (cxp, -0.9, zt + 2.6), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), 8, parent=mur)
    boite('ecole_drapeau', (2.6, 0.05, 1.6), (cxp + 1.4, -0.9, zt + 4.6), mat('drapeau', hexc('#f2c230'), 0.8), parent=mur)
    # --- façades voisines et d'en face
    if fond:
        cols = ['#d98a70', '#5fa9a0', '#e8b55a', '#8fb8d8', '#d9a3aa', '#f1e2c2', '#9fbd88', '#6f9fc0']
        xg = x0; k = 0
        for larg, et in ((9, 4), (8, 3)):
            xg -= larg * M / 2 + 0.05 * M; P.facade(f'vg{k}', xg, yf, larg * M, etages=et, couleur=cols[k], rnd=random.Random(20 + k), boutique=k == 0, store=('#c0392b', '#f3ece0')); xg -= larg * M / 2; k += 1
        xd = -x0
        for larg, et in ((8, 3), (9, 4)):
            xd += larg * M / 2 + 0.05 * M; P.facade(f'vd{k}', xd, yf, larg * M, etages=et, couleur=cols[k], rnd=random.Random(20 + k), boutique=k == 3, store=('#2e6f8e', '#f3ece0'), tourelle=k == 2); xd += larg * M / 2; k += 1
        # en face : rangée sud tournée vers l'école, ouverte au milieu sur la Grand-Rue (ville.py)
        import ville as V; V.rang_sud()
        # côtés de la place (devanture tournée vers la place : cap 90 à gauche, -90 à droite)
        for j, (yy, larg, et) in enumerate(((-6 * M, 9, 3), (-16 * M, 10, 4))):
            P.facade(f'cg{j}', -19 * M, yy, larg * M, etages=et, couleur=cols[(j + 1) % 8], cap=90, rnd=random.Random(60 + j), boutique=j == 0, store=('#3f7f55', '#f3ece0'))
            P.facade(f'cd{j}', 19 * M, yy, larg * M, etages=et, couleur=cols[(j + 5) % 8], cap=-90, rnd=random.Random(70 + j), boutique=j == 1, store=('#c0392b', '#f3ece0'))
        for o in bpy.context.scene.collection.all_objects:
            if o.name.startswith(('ve', 'cg', 'cd', 'vg')) and o.name[2:3].isdigit(): o.visible_shadow = False
    # --- mobilier de la place
    for s in (-1, 1):
        J.reverbere(f'place_lamp{s}', s * 6.6 * M, -1.3 * M)
        arbre_rond(f'place_arbre{s}', s * 9.5 * M, -7.5 * M, rnd=random.Random(30 + s))
    J.banc('place_banc1', -4.6 * M, yf - 1.25 * M, cap=0); J.banc('place_banc2', 7.6 * M, -9.3 * M, cap=180 - 70); J.banc('place_banc3', -7.4 * M, -9.6 * M, cap=180 + 60)
    P.velo('place_velo', 4.6 * M, yf - 0.75 * M, cap=96, couleur='#58b9a6')
    P.guirlande('place_guir1', -3 * M, -19 * M, 19 * M, 9.5 * M, n=22); P.guirlande('place_guir2', -12 * M, -19 * M, 19 * M, 10.5 * M, n=22)
    import accessoires as A; A.habiller_place()   # affiches, buis, ardoise, cartables, pigeons, feuilles, ballons, fanions, guirlandes lumineuses
    import ville as V; V.rue_sud(fond)            # la Grand-Rue au sud de la place, jusqu'à la tour de la Grande Lanterne
    return mur


# ------------------------------------------------------------------ chambre sous les toits, la nuit (style jouet)
def _image_ciel_jour(taille=768):
    """Ciel du matin vu par la fenêtre ronde : dégradé bleu clair et deux nuages ronds."""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('RGB', (taille, taille)); d = ImageDraw.Draw(im)
    for y in range(taille):
        t = y / taille; d.line([(0, y), (taille, y)], fill=(int(120 + 100 * t), int(190 + 50 * t), int(245 + 8 * t)))
    n = Image.new('L', (taille, taille), 0); dn = ImageDraw.Draw(n)
    for cx, cy, r in ((0.3, 0.36, 0.1), (0.4, 0.33, 0.13), (0.5, 0.37, 0.1), (0.66, 0.62, 0.08), (0.75, 0.6, 0.1), (0.83, 0.63, 0.07)):
        dn.ellipse([(cx - r) * taille, (cy - r * 0.7) * taille, (cx + r) * taille, (cy + r * 0.7) * taille], fill=255)
    n = n.filter(ImageFilter.GaussianBlur(taille // 90)); im.paste((255, 255, 255), (0, 0), n)
    return im


def _image_lune(taille=768):
    """Ciel de nuit vu par la fenêtre ronde : dégradé bleu, étoiles, grosse lune avec halo."""
    from PIL import Image, ImageDraw, ImageFilter
    rnd = random.Random(5); im = Image.new('RGB', (taille, taille)); d = ImageDraw.Draw(im)
    for y in range(taille):
        t = y / taille; d.line([(0, y), (taille, y)], fill=(int(18 + 40 * t), int(34 + 62 * t), int(86 + 82 * t)))
    for _ in range(70):
        x, y, r = rnd.uniform(0, taille), rnd.uniform(0, taille), rnd.choice((1.5, 2, 2, 3))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 240, 255))
    halo = Image.new('RGB', (taille, taille), (0, 0, 0)); dh = ImageDraw.Draw(halo); cx, cy, r = taille * 0.6, taille * 0.4, taille * 0.2
    dh.ellipse([cx - r * 1.5, cy - r * 1.5, cx + r * 1.5, cy + r * 1.5], fill=(70, 90, 130))
    halo = halo.resize((taille // 4, taille // 4)).filter(ImageFilter.GaussianBlur(taille // 40)).resize((taille, taille))
    from PIL import ImageChops
    im = ImageChops.add(im, halo); d = ImageDraw.Draw(im)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 248, 235))
    for dx, dy, rr in ((-0.3, -0.2, 0.22), (0.25, 0.3, 0.16), (0.3, -0.35, 0.1), (-0.1, 0.4, 0.12)):
        d.ellipse([cx + (dx - rr) * r, cy + (dy - rr) * r, cx + (dx + rr) * r, cy + (dy + rr) * r], fill=(228, 226, 214))
    return im


def _disque(nom, r, pos, m, n=40, rot=(math.radians(90), 0, 0), parent=None):
    """Disque plat avec UV (image entière), face vers -Y par défaut."""
    me = bpy.data.meshes.new(nom); vs = [(math.cos(2 * math.pi * k / n) * r, math.sin(2 * math.pi * k / n) * r, 0) for k in range(n)]
    me.from_pydata(vs, [], [tuple(range(n))]); me.update(); uv = me.uv_layers.new(name='UVMap')
    for li, l in enumerate(me.loops): x, y, _ = vs[l.vertex_index]; uv.data[li].uv = (0.5 - x / (2 * r), 0.5 + y / (2 * r))
    me.materials.append(m); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o.location = pos; o.rotation_euler = rot
    if parent: o.parent = parent
    return o


def plancher(nom, x0, y0, x1, y1, rnd=None, larg=0.78, long=(5.0, 9.0), palette=('#9a6843', '#8a5a3a', '#a47148', '#93613e', '#7f5236', '#a87850'), parent=None):
    """Parquet en vraies lames (une teinte par lame, bords arrondis), lames dans le sens Y, vernis brillant."""
    import jouet as J
    rnd = rnd or random.Random(11); verts, faces, cols = [], [], []; pal = [hexc(c) for c in palette]
    x = x0
    while x < x1:
        y = y0 - rnd.uniform(0, long[0])
        while y < y1:
            l = rnd.uniform(*long); ya, yb = max(y, y0), min(y + l, y1)
            if yb - ya > 0.3: J._pierre(verts, faces, cols, x + larg / 2, (ya + yb) / 2, larg / 2 - 0.02, (yb - ya) / 2 - 0.02, 0.12, 0.035, 0, J._teinte(rnd.choice(pal), rnd, 0.06, 0.02))
            y += l
        x += larg
    o = J._objet(nom, verts, faces, cols, J.mat_sommets('parquet3d', rough=0.2, spec=0.7, relief=0.05, echelle=9.0), parent)
    boite(nom + '_dessous', (x1 - x0 + 1, y1 - y0 + 1, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, 0.0), mat('parquet_joint', hexc('#3a2618'), 0.9), parent=parent)
    return o


GRENIER = {}
def grenier(rnd=None):
    """Chambre de Lou sous les toits, la nuit : mur du fond à y = +2,6M (face vers -Y) avec fenêtre ronde + lune, toit en pente à poutres,
    parquet en lames, lit à gauche (tête contre le mur du fond), table de nuit avec la lanterne, tapis rond, guirlande.
    On filme vers +Y (pas de mur côté caméra). Lou couché : pos (-1.55M, 0.46M), couche = 2.75, cap 180."""
    import jouet as J
    from importer import mat_tissu
    rnd = rnd or random.Random(21)
    LX, Y0, Y1, HG, HF = 2.6 * M, -3.2 * M, 2.6 * M, 1.2 * M, 3.5 * M
    plancher('gr_sol', -LX, Y0, LX, Y1, rnd)
    # mur du fond : lames verticales peintes en bleu, soubassement crème
    mur = J.mur_blocs('gr_fond', 2 * LX, HF + 0.5 * M, [], couleur='#51688c', bloc=(1.0, 40.0), ep=0.25, joint=0.05, rnd=random.Random(3), pos=(-LX, Y1, 0), fond='#2b3852', var=0.035)
    J.mur_blocs('gr_soub', 2 * LX, 1.0 * M, [], couleur='#e9dfc8', bloc=(0.8, 40.0), ep=0.18, joint=0.05, rnd=random.Random(4), pos=(-LX, Y1 - 0.25, 0), fond='#b9aa8c', var=0.03)
    creme = mat('gr_creme', hexc('#efe6d2'), 0.55); bois = mat('gr_bois', hexc('#6e4a30'), 0.5, grain=0.08, noise_scale=1.5); bois_c = mat('gr_bois_clair', hexc('#b98a5a'), 0.45, grain=0.06, noise_scale=1.5)
    boite('gr_cimaise', (2 * LX, 0.16, 0.22), (0, Y1 - 0.48, 1.0 * M + 0.1), creme, biseau=0.05)
    boite('gr_plinthe', (2 * LX, 0.14, 0.4), (0, Y1 - 0.5, 0.26), creme, biseau=0.04)
    for o in bpy.context.scene.collection.all_objects:
        if o.name.startswith(('gr_fond', 'gr_soub')): o.visible_shadow = False
    # murs bas des côtés + toit en pente (deux pans) + poutres
    murb = mat('gr_mur_bleu', hexc('#51688c'), 0.85, grain=0.03); pan = mat('gr_pan', hexc('#647b9e'), 0.85, grain=0.03)
    pente = math.atan2(HF - HG, LX); lp = math.hypot(LX, HF - HG)
    for s in (-1, 1):
        boite(f'gr_cote{s}', (0.3, Y1 - Y0, HG), (s * (LX + 0.15), (Y0 + Y1) / 2, HG / 2), murb)
        boite(f'gr_plinthe_c{s}', (0.14, Y1 - Y0, 0.4), (s * (LX - 0.07), (Y0 + Y1) / 2, 0.26), creme, biseau=0.04)
        boite(f'gr_pan{s}', (lp + 0.6, Y1 - Y0, 0.2), (s * LX / 2, (Y0 + Y1) / 2, (HG + HF) / 2 + 0.12), pan, rot=(0, s * pente, 0))
        for k, y in enumerate([Y1 - 0.35 - j * 1.15 * M for j in range(6)]):
            boite(f'gr_chevron{s}_{k}', (lp + 0.3, 0.42, 0.42), (s * LX / 2, y, (HG + HF) / 2 - 0.12), bois, rot=(0, s * pente, 0), biseau=0.05)
        boite(f'gr_sabliere{s}', (0.5, Y1 - Y0, 0.45), (s * (LX - 0.25), (Y0 + Y1) / 2, HG - 0.1), bois, biseau=0.05)
    boite('gr_faitage', (0.55, Y1 - Y0, 0.55), (0, (Y0 + Y1) / 2, HF - 0.3), bois, biseau=0.06)
    # fenêtre ronde : ciel + lune lumineux, cadre, croisillons
    fx, fz, fr = 0.4 * M, 1.9 * M, 0.68 * M
    ciel = _mat_pil('gr_lune', _image_lune(), emission=2.6)
    d = _disque('gr_vitre', fr, (fx, Y1 - 0.3, fz), ciel); d.visible_shadow = False
    bpy.ops.mesh.primitive_torus_add(major_radius=fr, minor_radius=0.2, major_segments=40, minor_segments=10, location=(fx, Y1 - 0.4, fz), rotation=(math.radians(90), 0, 0))
    t = bpy.context.object; t.name = 'gr_cadre'; t.data.materials.append(creme)
    for p in t.data.polygons: p.use_smooth = True
    boite('gr_croix_v', (0.14, 0.16, 2 * fr), (fx, Y1 - 0.42, fz), creme); boite('gr_croix_h', (2 * fr, 0.16, 0.14), (fx, Y1 - 0.42, fz), creme)
    boite('gr_appui', (2 * fr * 0.8, 0.5, 0.14), (fx, Y1 - 0.55, fz - fr - 0.16), creme, biseau=0.04)
    # clair de lune : projecteur placé derrière le mur, dont le cône épouse la fenêtre (les croisillons dessinent une croix au sol)
    D = 3.2 * M; cible = Vector((0.15 * M, 0.2 * M, 0.0)); centre = Vector((fx, Y1 - 0.42, fz)); dirv = (centre - cible).normalized(); src = centre + dirv * D
    sp = bpy.data.lights.new('gr_lune_spot', 'SPOT'); sp.energy = 30000; sp.color = hexc('#9dbcff'); sp.spot_size = 2 * math.atan((fr * 0.97) / D); sp.spot_blend = 0.08; sp.shadow_soft_size = 0.12
    so = bpy.data.objects.new('gr_lune_spot', sp); bpy.context.scene.collection.objects.link(so); so.location = src
    so.rotation_euler = (-dirv).to_track_quat('-Z', 'Y').to_euler()
    # lueur bleue générale venant de la fenêtre (douce, sans ombre dure) + léger débouchage côté caméra
    la = bpy.data.lights.new('gr_fenetre', 'AREA'); la.energy = 2600; la.color = hexc('#8aa6ea'); la.size = 1.6 * M; la.specular_factor = 0.0
    lo = bpy.data.objects.new('gr_fenetre', la); bpy.context.scene.collection.objects.link(lo); lo.location = (fx, Y1 - 0.8, fz); lo.rotation_euler = (math.radians(-70), 0, math.radians(20))
    lb = bpy.data.lights.new('gr_debouche', 'AREA'); lb.energy = 1500; lb.color = hexc('#7f98dc'); lb.size = 3.0 * M; lb.specular_factor = 0.0; lb.use_shadow = False
    bo = bpy.data.objects.new('gr_debouche', lb); bpy.context.scene.collection.objects.link(bo); bo.location = (0.8 * M, Y0 + 0.5 * M, 2.0 * M); bo.rotation_euler = (math.radians(62), 0, math.radians(8))
    # lit (tête contre le mur du fond, à gauche)
    bx, by0, by1, zl = -1.55 * M, 0.35 * M, Y1 - 0.6, 0.42 * M
    drap = mat_tissu('gr_drap', hexc('#f3efe6'), grain=0.03); couette = mat_tissu('gr_couette', hexc('#3f6fa3'), grain=0.08); revers = mat_tissu('gr_revers', hexc('#f1e7d0'), grain=0.04)
    boite('lit_cadre', (1.3 * M, by1 - by0, 0.3 * M), (bx, (by0 + by1) / 2, zl - 0.12 * M), bois_c, biseau=0.06)
    for sx in (-1, 1):
        for yy, hh in ((by0 + 0.12, 0.72 * M), (by1 - 0.12, 1.22 * M)):
            boite(f'lit_pied{sx}{yy:.0f}', (0.34, 0.34, hh), (bx + sx * 0.6 * M, yy, hh / 2), bois_c, biseau=0.07)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, segments=14, ring_count=8, location=(bx + sx * 0.6 * M, yy, hh + 0.14)); o = bpy.context.object; o.name = f'lit_boule{sx}{yy:.0f}'; o.data.materials.append(mat('laiton', hexc('#d8a640'), 0.25, metal=1.0))
            for p in o.data.polygons: p.use_smooth = True
    boite('lit_tete', (1.2 * M, 0.22, 0.78 * M), (bx, by1 - 0.1, 0.72 * M), bois_c, biseau=0.08)
    boite('lit_pied_p', (1.2 * M, 0.2, 0.36 * M), (bx, by0 + 0.1, 0.5 * M), bois_c, biseau=0.07)
    from importer import _rond
    _rond(boite('lit_matelas', (1.16 * M, by1 - by0 - 0.3, 0.3 * M), (bx, (by0 + by1) / 2, zl + 0.1 * M), drap, biseau=0.22), 3)
    _rond(boite('lit_oreiller', (0.95 * M, 0.52 * M, 0.55), (bx, by1 - 0.42 * M, zl + 0.3 * M), drap, biseau=0.25), 4)
    _rond(boite('lit_couette', (1.3 * M, 1.02 * M, 1.5), (bx, by0 + 0.56 * M, zl + 0.42 * M), couette, biseau=0.45), 4)
    _rond(boite('lit_revers', (1.31 * M, 0.3 * M, 1.56), (bx, by0 + 1.1 * M, zl + 0.42 * M), revers, biseau=0.4), 4)
    for k in range(7):  # étoiles brodées sur la couette (petits losanges jaunes)
        ex, ey = bx + rnd.uniform(-0.45, 0.45) * M, by0 + rnd.uniform(0.15, 0.85) * M
        boite(f'lit_etoile{k}', (0.3, 0.3, 0.05), (ex, ey, zl + 0.42 * M + 0.76), mat('gr_etoile', hexc('#f2c84b'), 0.6), rot=(0, 0, math.radians(45)))
    # table de nuit + lanterne de Lou (allumée doucement), cadre photo
    tx, ty = bx + 0.98 * M, by1 - 0.3 * M
    boite('gr_tn', (0.6 * M, 0.5 * M, 0.62 * M), (tx, ty, 0.31 * M), bois_c, biseau=0.06)
    boite('gr_tn_tiroir', (0.5 * M, 0.04, 0.2 * M), (tx, ty - 0.25 * M - 0.02, 0.42 * M), bois, biseau=0.02)
    cylindre('gr_tn_bouton', 0.07, 0.08, (tx, ty - 0.25 * M - 0.07, 0.42 * M), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), 10, rot=(math.radians(90), 0, 0))
    lan = lanterne_posee('gr_lanterne', (tx - 0.05 * M, ty - 0.02 * M, 0.62 * M), 0.55, 1.0)
    lan['lum'].energy = 700; lan['lum'].shadow_soft_size = 0.6
    GRENIER['lan'] = lan   # la lanterne de chevet : réglable par plan ("chevet", "chevet_couleur", "chevet_clignote")
    lc = bpy.data.lights.new('gr_chaud', 'AREA'); lc.energy = 520; lc.color = hexc('#ffc27a'); lc.size = 1.2 * M; lc.specular_factor = 0.0; lc.use_shadow = False
    co = bpy.data.objects.new('gr_chaud', lc); bpy.context.scene.collection.objects.link(co); co.location = (tx - 0.1 * M, ty - 0.5 * M, 1.6 * M); co.rotation_euler = (math.radians(20), math.radians(-38), 0)
    GRENIER['chaud'] = lc
    try: lan['lum'].use_shadow = True
    except Exception: pass
    # sweat rouge et écharpe jaune accrochés au mur (identité de Lou)
    px, pz = 1.75 * M, 1.5 * M
    boite('gr_patere', (1.5, 0.12, 0.2), (px, Y1 - 0.5, pz + 0.55), bois, biseau=0.04)
    _rond(boite('gr_sweat', (1.35, 0.3, 1.9), (px - 0.25, Y1 - 0.62, pz - 0.5), mat_tissu('gr_sweat_m', hexc('#b3271f')), biseau=0.12), 3)
    boite('gr_echarpe', (0.34, 0.2, 2.3), (px + 0.5, Y1 - 0.62, pz - 0.65), mat_tissu('gr_echarpe_m', (0.93, 0.66, 0.08)), biseau=0.06)
    # tapis rond à anneaux
    cxr, cyr = 0.55 * M, 0.1 * M
    for k, (rr, c) in enumerate(((1.45 * M, '#cfc4ad'), (1.2 * M, '#3f6fa3'), (0.92 * M, '#cfc4ad'), (0.62 * M, '#c8553d'), (0.3 * M, '#cfc4ad'))):
        cylindre(f'gr_tapis{k}', rr, 0.05, (cxr, cyr, 0.14 + k * 0.012), mat_tissu(f'gr_tapis_m{c}', hexc(c), grain=0.1), 48)
    # coffre à jouets, livres, chaussons, cheval à bascule simplifié = quelques volumes colorés
    boite('gr_coffre', (1.1 * M, 0.6 * M, 0.5 * M), (1.85 * M, Y1 - 2.2 * M, 0.25 * M), mat('gr_coffre_m', hexc('#c8553d'), 0.5), biseau=0.08)
    boite('gr_coffre_couv', (1.14 * M, 0.64 * M, 0.1 * M), (1.85 * M, Y1 - 2.2 * M, 0.55 * M), mat('gr_coffre_c', hexc('#e9c46a'), 0.5), biseau=0.06)
    for k, c in enumerate(['#e76f51', '#2a9d8f', '#e9c46a', '#5b7fbd']):
        boite(f'gr_livre{k}', (0.9 - k * 0.08, 0.7, 0.16), (1.85 * M + rnd.uniform(-0.2, 0.2), Y1 - 2.2 * M, 0.6 * M + 0.1 + k * 0.17), mat('gr_livre_' + c, hexc(c), 0.6), rot=(0, 0, rnd.uniform(-0.3, 0.3)), biseau=0.03)
    for s in (-1, 1): _rond(boite(f'gr_chausson{s}', (0.5, 0.9, 0.34), (bx + 0.85 * M + s * 0.32, 0.9 * M, 0.3), mat_tissu('gr_chausson_m', hexc('#c8553d')), rot=(0, 0, s * 0.12), biseau=0.15), 3)
    # guirlande de petites lumières chaudes le long du mur du fond
    amp = mat('gr_ampoule', hexc('#ffe2a8'), 0.3, emission=(hexc('#ffc46a'), 7.0)); fil = mat('gr_fil', hexc('#2a2a30'), 0.6)
    n = 13
    for k in range(n):
        u = k / (n - 1); gx = -LX + 0.5 + u * (2 * LX - 1.0); gz = HG + 0.55 * M + (1 - abs(2 * u - 1)) * (HF - HG - 1.25 * M) - 0.5 * math.sin(math.pi * ((u * 4) % 1))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, segments=10, ring_count=6, location=(gx, Y1 - 0.45, gz)); o = bpy.context.object; o.name = f'gr_amp{k}'; o.data.materials.append(amp)
    import accessoires as A; rn, rj = A.habiller_grenier()   # peluche, réveil (du soir et du matin), dessin encadré
    # version « jour » de la chambre (plan avec "jour": true) : ciel clair à la fenêtre, réveil du matin
    dj = _disque('gr_vitre_jour', fr, (fx, Y1 - 0.31, fz), _mat_pil('gr_ciel_jour', _image_ciel_jour(), emission=3.0)); dj.visible_shadow = False; dj.hide_render = True
    for o in rj.children_recursive: o.hide_render = True
    GRENIER.update(vitre_nuit=d, vitre_jour=dj, spot=sp, fenetre=la, debouche=lb, reveil_nuit=list(rn.children_recursive), reveil_jour=list(rj.children_recursive))
    return mur


def valise(Pj, nom, couleur='#8a5a34', bras='Right Arm'):
    """Petite valise tenue à la main (le nouveau qui arrive) : coque arrondie, sangles, coins et poignée en laiton, étiquette."""
    from importer import _rond
    cuir = mat(nom + '_cuir', hexc(couleur), 0.45, grain=0.06, noise_scale=3); fonce = mat(nom + '_sangle', tuple(c * 0.55 for c in hexc(couleur)), 0.5); or_ = mat('laiton_lanterne', hexc('#d9a441'), 0.28, 1.0)
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.parent = Pj['parts'][bras]; R.location = (0, 0, -1.3)
    _rond(boite(nom + '_coque', (0.7, 1.9, 1.35), (0, 0, -0.95), cuir, parent=R, biseau=0.16), 3)
    for sy in (-1, 1): boite(nom + f'_sangle{sy}', (0.74, 0.16, 1.39), (0, sy * 0.5, -0.95), fonce, parent=R, biseau=0.03)
    boite(nom + '_poignee', (0.12, 0.7, 0.12), (0, 0, -0.14), fonce, parent=R, biseau=0.04)
    for sy in (-1, 1): boite(nom + f'_att{sy}', (0.14, 0.1, 0.22), (0, sy * 0.3, -0.2), or_, parent=R)
    boite(nom + '_etiq', (0.03, 0.5, 0.34), (0.36, 0.1, -0.85), mat(nom + '_et', hexc('#f1e7d0'), 0.7), parent=R)
    return R


# ------------------------------------------------------------------ salle de classe (décor jouet, plein jour)
CLASSE = dict(LX=15.0, Y0=-22.5, Y1=13.0, H=12.0, cols=(-8.6, -4.0, 4.0, 8.6), rangs=(2.0, -4.4, -10.8, -17.2), zt=3.09)


def pupitre(nom, sx, sy, couleur='#3f8fa6', rnd=None, livre=True):
    """Pupitre + chaise d'écolier pour un perso assis en (sx, sy) qui regarde +Y (assise à z 1,5, plateau à z 3,09 devant lui)."""
    rnd = rnd or random.Random(1)
    bois = mat('cl_bois_clair', hexc('#d9b27a'), 0.4, grain=0.05, noise_scale=1.5); c = mat('cl_pup_' + couleur, hexc(couleur), 0.45); metal = mat('cl_metal', hexc('#8f9aa3'), 0.35, 0.8)
    boite(nom + '_plateau', (4.3, 2.6, 0.28), (sx, sy + 2.1, 2.95), bois, biseau=0.07)
    boite(nom + '_casier', (4.0, 2.2, 0.5), (sx, sy + 2.2, 2.55), c, biseau=0.05)
    boite(nom + '_panneau', (4.1, 0.16, 1.5), (sx, sy + 3.25, 1.95), c, biseau=0.04)
    for dx in (-1.95, 1.95):
        for dy in (0.95, 3.25): boite(f'{nom}_pied{dx}{dy}', (0.24, 0.24, 2.8), (sx + dx, sy + dy, 1.4), metal)
    boite(nom + '_assise', (2.4, 2.0, 0.26), (sx, sy - 0.15, 1.37), bois, biseau=0.08)
    boite(nom + '_dossier', (2.4, 0.24, 1.2), (sx, sy - 1.08, 3.0), c, biseau=0.08)
    for dx in (-1.05, 1.05):
        boite(f'{nom}_mont{dx}', (0.22, 0.22, 3.5), (sx + dx, sy - 1.08, 1.75), metal)
        boite(f'{nom}_pa{dx}', (0.22, 0.22, 1.3), (sx + dx, sy + 0.7, 0.65), metal)
    if livre:
        k = rnd.choice(['#e76f51', '#2a9d8f', '#e9c46a', '#5b7fbd', '#b56576'])
        boite(nom + '_cahier', (1.1, 1.45, 0.1), (sx - 0.9 + rnd.uniform(-0.2, 0.2), sy + 2.0, 3.14), mat('cl_cahier_' + k, hexc(k), 0.6), rot=(0, 0, rnd.uniform(-0.25, 0.25)), biseau=0.02)
        boite(nom + '_feuille', (0.95, 1.3, 0.03), (sx - 0.9, sy + 2.0, 3.2), mat('cl_papier', hexc('#fbf8ee'), 0.8), rot=(0, 0, rnd.uniform(-0.3, 0.3)))
        boite(nom + '_crayon', (0.09, 0.9, 0.09), (sx + 0.2, sy + 1.7, 3.14), mat('cl_crayon', hexc('#f2c230'), 0.5), rot=(0, 0, rnd.uniform(-0.8, 0.8)))


def classe(rnd=None, sans_lanterne=((2, 0), (3, 0))):
    """Salle de classe de Brumeville, vue de l'intérieur (boîte fermée de 30 x 35,5 studs, 12 de haut).
    Tableau sur le mur y = +13 (les élèves regardent +Y), fenêtres cintrées lumineuses sur le mur x = -15, porte sur le mur x = +15 près du tableau,
    patères, dessins et bibliothèque sur le mur du fond (y = -22,5), 16 pupitres : colonnes x = -8,6 / -4 / +4 / +8,6, rangs y = 2 / -4,4 / -10,8 / -17,2.
    Chaque pupitre porte la lanterne de son élève (sauf ceux de « sans_lanterne » = (colonne, rang), posées par le plan). Renvoie CLASSE."""
    import jouet as J, accessoires as A
    from importer import mat_tissu, _rond
    rnd = rnd or random.Random(31); K = CLASSE; LX, Y0, Y1, H = K['LX'], K['Y0'], K['Y1'], K['H']
    plancher('cl_sol', -LX, Y0, LX, Y1, rnd, palette=('#c99a66', '#bd8d5a', '#d2a572', '#c4945f', '#b98856', '#d6ab7a'))
    plaf = mat('cl_plafond', hexc('#f7f2e6'), 0.9); creme = mat('cl_creme', hexc('#fbf4e2'), 0.55); bois = mat('cl_bois', hexc('#8a5a34'), 0.5, grain=0.08, noise_scale=1.5)
    boite('cl_plafond', (2 * LX + 1, Y1 - Y0 + 1, 0.4), (0, (Y0 + Y1) / 2, H + 0.2), plaf)
    for k, y in enumerate((Y0 + 8.5, (Y0 + Y1) / 2, Y1 - 8.5)): boite(f'cl_poutre{k}', (2 * LX, 0.9, 0.7), (0, y, H - 0.35), bois, biseau=0.08)
    # murs : haut en blocs crème, soubassement en lames peintes (vert d'eau), cimaise et plinthe
    ZS = 3.6; fen = [(Y0 + 5.0 + k * 9.6, 4.3, Y0 + 5.0 + k * 9.6 + 5.6, 10.4, True) for k in range(3)]   # 3 fenêtres cintrées sur le mur gauche (x local = y - Y0)
    fen_l = [(a - Y0, z0, b - Y0, z1, ar) for a, z0, b, z1, ar in fen]
    porte = (3.2, 0.0, 8.0, 9.0, False)   # sur le mur droit, x local compté depuis le coin du tableau
    murs = [('cl_m_tab', 2 * LX, (-LX, Y1, 0), 0, []), ('cl_m_fond', 2 * LX, (LX, Y0, 0), 180, []), ('cl_m_g', Y1 - Y0, (-LX, Y0, 0), 90, fen_l), ('cl_m_d', Y1 - Y0, (LX, Y1, 0), -90, [porte])]
    for nom, larg, pos, cap, ouv in murs:
        J.mur_blocs(nom, larg, H, ouv, couleur='#f6e7c4', bloc=(3.2, 1.5), ep=0.3, joint=0.06, rnd=random.Random(len(nom) + int(larg)), pos=pos, cap=cap, fond='#d9c79e', var=0.03)
        ouv_bas = [o for o in ouv if o[1] < ZS]
        S = J.mur_blocs(nom + '_soub', larg, ZS, ouv_bas, couleur='#7fbfb0', bloc=(0.9, 40.0), ep=0.22, joint=0.05, rnd=random.Random(3 + len(nom)), pos=pos, cap=cap, fond='#4f8f83', var=0.03)
        a = math.radians(cap); S.location = (pos[0] + math.sin(a) * 0.3, pos[1] - math.cos(a) * 0.3, 0)
        segs, x = [], 0.0
        for o in sorted(ouv_bas): segs.append((x, o[0])); x = o[2]
        segs.append((x, larg))
        for i, (xa, xb) in enumerate(segs):
            if xb - xa < 0.3: continue
            for z, hh, pr in ((ZS + 0.12, 0.28, 0.2), (0.3, 0.5, 0.16)):
                b = boite(f'{nom}_moul{i}{z:.1f}', (xb - xa, pr, hh), ((xa + xb) / 2, -0.55 - pr / 2, z), creme, biseau=0.05)
                b.location = (pos[0] + math.cos(a) * (xa + xb) / 2 + math.sin(a) * 0.62, pos[1] + math.sin(a) * (xa + xb) / 2 - math.cos(a) * 0.62, z); b.rotation_euler = (0, 0, a)
    for o in bpy.context.scene.collection.all_objects:
        if o.name.startswith('cl_m_'): o.visible_shadow = False
    # fenêtres : vitres lumineuses (ciel d'été), cadres crème, rideaux, plantes ; une lumière chaude par fenêtre
    vitre = mat('cl_vitre', hexc('#eaf4ff'), 0.3, emission=(hexc('#fff6e0'), 4.2)); rideau = mat_tissu('cl_rideau', hexc('#f2c14e'), grain=0.06)
    for k, (ya, z0, yb, z1, _) in enumerate(fen):
        R = bpy.data.objects.new(f'cl_fen{k}', None); bpy.context.scene.collection.objects.link(R); R.location = (-LX, Y0, 0); R.rotation_euler = (0, 0, math.radians(90))
        J.fenetre_arche(f'cl_fen{k}', R, ya - Y0, z0, yb - Y0, z1, y=0.25)
        for o in R.children:
            if '_vitre' in o.name: o.data.materials.clear(); o.data.materials.append(vitre); o.visible_shadow = False
        for s in (-1, 1): _rond(boite(f'cl_rideau{k}{s}', (0.5, 1.5, z1 - z0 + 0.6), (-LX + 0.75, (ya + yb) / 2 + s * 3.35, (z0 + z1) / 2 + 0.2), rideau, biseau=0.2), 2)
        boite(f'cl_tringle{k}', (0.16, 8.4, 0.16), (-LX + 0.75, (ya + yb) / 2, z1 + 0.75), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0))
        A.pot_buis(f'cl_plante{k}', (-LX + 0.85, (ya + yb) / 2 + (1.4 if k % 2 else -1.4), z0 + 0.02), t=0.55, boules=1 + k % 2)
        l = bpy.data.lights.new(f'cl_jour{k}', 'AREA'); l.energy = 12000; l.color = hexc('#ffe6bd'); l.shape = 'RECTANGLE'; l.size = 5.0; l.size_y = 5.5; l.specular_factor = 0.0
        o = bpy.data.objects.new(f'cl_jour{k}', l); bpy.context.scene.collection.objects.link(o); o.location = (-LX + 1.2, (ya + yb) / 2, (z0 + z1) / 2 + 0.6); o.rotation_euler = (0, math.radians(-68), 0)
    # éclairage général doux (plafonniers) : globes lumineux + nappes sans ombre
    globe = mat('cl_globe', hexc('#fff6e0'), 0.4, emission=(hexc('#ffedc4'), 2.6)); tige = mat('cl_tige', hexc('#3a3a40'), 0.5)
    for i, x in enumerate((-7.5, 7.5)):
        for j, y in enumerate((Y0 + 6.5, (Y0 + Y1) / 2, Y1 - 6.5)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.85, segments=18, ring_count=10, location=(x, y, H - 2.2)); g = bpy.context.object; g.name = f'cl_globe{i}{j}'; g.data.materials.append(globe); g.visible_shadow = False
            for p in g.data.polygons: p.use_smooth = True
            cylindre(f'cl_tige{i}{j}', 0.07, 1.4, (x, y, H - 0.7), tige, 8)
    for k, (x, y, e) in enumerate(((0, Y1 - 9, 1500), (0, Y0 + 11, 1500), (9, (Y0 + Y1) / 2, 1100))):
        l = bpy.data.lights.new(f'cl_nappe{k}', 'AREA'); l.energy = e; l.color = hexc('#fff4e2'); l.size = 14.0; l.specular_factor = 0.0; l.use_shadow = False
        o = bpy.data.objects.new(f'cl_nappe{k}', l); bpy.context.scene.collection.objects.link(o); o.location = (x, y, H - 1.0)
    # tableau vert : cadre bois, craie (image), porte-craies, horloge, frise de l'alphabet
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (1400, 500), '#2f5d4c'); d = ImageDraw.Draw(im); f1, f2 = _police(96), _police(60)
    d.text((60, 36), 'CM2', font=f1, fill='#f3efe2'); d.line([(60, 150), (300, 150)], fill='#f3efe2', width=6)
    for k, t in enumerate(('7 x 8 = 56', '9 x 6 = 54', '12 x 4 = 48')): d.text((70, 190 + k * 92), t, font=f2, fill='#e8e4d6')
    cx, cy = 1080, 250   # une lanterne dessinée à la craie
    d.rectangle([cx - 70, cy - 70, cx + 70, cy + 120], outline='#f6d77a', width=8); d.polygon([(cx - 95, cy - 70), (cx + 95, cy - 70), (cx, cy - 150)], outline='#f6d77a'); d.line([(cx - 95, cy - 70), (cx, cy - 150), (cx + 95, cy - 70)], fill='#f6d77a', width=8)
    d.ellipse([cx - 28, cy - 10, cx + 28, cy + 60], fill='#f6d77a'); d.arc([cx - 30, cy - 200, cx + 30, cy - 140], 0, 360, fill='#f6d77a', width=7)
    d.text((560, 60), 'Ma lanterne', font=f2, fill='#f3efe2'); d.text((560, 150), 'brille quand...', font=f2, fill='#cfd8cf')
    TX, TZ0, TZ1 = 7.4, 4.1, 9.3
    boite('cl_tableau', (2 * TX, 0.12, TZ1 - TZ0), (0, Y1 - 0.75, (TZ0 + TZ1) / 2), _mat_pil('cl_tableau_im', im, emission=0.05))
    for z in (TZ0 - 0.2, TZ1 + 0.2): boite(f'cl_tab_cadre{z:.1f}', (2 * TX + 0.8, 0.3, 0.4), (0, Y1 - 0.8, z), bois, biseau=0.06)
    for s in (-1, 1): boite(f'cl_tab_cote{s}', (0.4, 0.3, TZ1 - TZ0 + 0.8), (s * (TX + 0.2), Y1 - 0.8, (TZ0 + TZ1) / 2), bois, biseau=0.06)
    boite('cl_tab_craies', (2 * TX, 0.55, 0.14), (0, Y1 - 1.05, TZ0 - 0.45), bois, biseau=0.04)
    for k, c in enumerate(('#fbf8ee', '#f6d77a', '#f2a0a0', '#a8d8ea')): boite(f'cl_craie{k}', (0.5, 0.12, 0.12), (-4.5 + k * 0.9, Y1 - 1.1, TZ0 - 0.33), mat('cl_craie_' + c, hexc(c), 0.9))
    Rh = bpy.data.objects.new('cl_horloge', None); bpy.context.scene.collection.objects.link(Rh); horloge('cl_horloge', Rh, 11.2, Y1 - 0.6, 9.0, r=1.15)
    al = Image.new('RGB', (2400, 150), '#fbf4e2'); da = ImageDraw.Draw(al); fa = _police(88)
    for k, ch in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
        da.rounded_rectangle([k * 92 + 6, 12, k * 92 + 86, 138], 14, fill=('#e76f51', '#2a9d8f', '#e9c46a', '#5b7fbd', '#b56576')[k % 5]); da.text((k * 92 + 46, 75), ch, font=fa, fill='#ffffff', anchor='mm')
    boite('cl_alphabet', (2 * TX, 0.06, 0.93), (0, Y1 - 0.7, TZ1 + 1.15), _mat_pil('cl_alphabet_im', al, emission=0.05))
    # bureau de la maîtresse (à droite du tableau), globe, pile de cahiers, pomme
    bx, by = 9.0, 7.6
    boite('cl_bureau', (5.6, 2.6, 0.3), (bx, by, 3.3), bois, biseau=0.08); boite('cl_bureau_f', (5.4, 0.2, 2.6), (bx, by - 1.1, 1.8), bois, biseau=0.05)
    for dx in (-2.5, 2.5): boite(f'cl_bureau_c{dx}', (0.25, 2.4, 3.1), (bx + dx, by, 1.6), bois, biseau=0.04)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.75, segments=20, ring_count=12, location=(bx + 1.7, by + 0.3, 4.6)); g = bpy.context.object; g.name = 'cl_mappemonde'; g.data.materials.append(mat('cl_mer', hexc('#3f8fc4'), 0.35))
    for p in g.data.polygons: p.use_smooth = True
    cylindre('cl_mappe_pied', 0.4, 0.14, (bx + 1.7, by + 0.3, 3.52), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), 16); cylindre('cl_mappe_axe', 0.06, 0.5, (bx + 1.7, by + 0.3, 3.8), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), 8)
    for k, c in enumerate(('#e76f51', '#e9c46a', '#2a9d8f', '#5b7fbd')): boite(f'cl_pile{k}', (1.3, 1.0, 0.14), (bx - 1.6 + rnd.uniform(-0.08, 0.08), by, 3.52 + k * 0.15), mat('cl_cahier_' + c, hexc(c), 0.6), rot=(0, 0, rnd.uniform(-0.2, 0.2)), biseau=0.02)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, segments=12, ring_count=8, location=(bx + 0.2, by - 0.4, 3.72)); g = bpy.context.object; g.name = 'cl_pomme'; g.data.materials.append(mat('cl_pomme_m', hexc('#d63b2f'), 0.3))
    for p in g.data.polygons: p.use_smooth = True
    # porte (mur droit, près du tableau) : cadre crème, battant vert à hublot, entrouverte vers le couloir clair
    py0, py1 = Y1 - 8.0, Y1 - 3.2; vert = mat('cl_porte', hexc('#2f6f62'), 0.45)
    boite('cl_couloir', (0.1, 5.2, 9.3), (LX + 0.9, (py0 + py1) / 2, 4.6), mat('cl_couloir_m', hexc('#ffe9bf'), 0.8, emission=(hexc('#ffe2a8'), 1.6)))
    for y in (py0 - 0.2, py1 + 0.2): boite(f'cl_porte_c{y:.1f}', (0.7, 0.45, 9.4), (LX - 0.35, y, 4.7), creme, biseau=0.06)
    boite('cl_porte_l', (0.7, py1 - py0 + 0.9, 0.45), (LX - 0.35, (py0 + py1) / 2, 9.25), creme, biseau=0.06)
    # mur du fond : patères avec manteaux, cartables au sol, dessins, bibliothèque
    for k in range(9):
        x = -12.4 + k * 2.2; c = ('#c8553d', '#3f6fa3', '#e9c46a', '#5aa27c', '#b56576', '#f08a4b', '#6f86d6', '#d9a441', '#7ec4cf')[k]
        boite(f'cl_patere{k}', (0.3, 0.5, 0.3), (x, Y0 + 0.75, 6.3), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), biseau=0.05)
        if k != 4: _rond(boite(f'cl_manteau{k}', (1.6, 0.6, 2.7 + (k % 3) * 0.3), (x, Y0 + 1.0, 4.85 - (k % 3) * 0.15), mat_tissu('cl_manteau_' + c, hexc(c), grain=0.05), biseau=0.22), 3)
    boite('cl_patere_barre', (20.5, 0.2, 0.5), (-3.6, Y0 + 0.62, 6.3), bois, biseau=0.06)
    for k, x in enumerate((-11.5, -7.0, -2.5)): A._sac(f'cl_sac{k}', ('#d94f3a', '#3f8fc4', '#5aa27c')[k], pos=(x, Y0 + 1.6, 0.9), rot=(0, 0, rnd.uniform(-0.3, 0.3)), t=1.0)
    try:
        A.affiche('cl_liege', A._im_liege(), (-3.6, Y0 + 0.5, 9.0), cap=0, larg=7.5, cadre='#8a5a34'); A.affiche('cl_dessin', A._im_dessin(), (-11.6, Y0 + 0.5, 9.1), cap=0, larg=3.0, cadre='#fbf4e2')
    except Exception as e: print('affiches classe :', e)
    ex = 10.0   # bibliothèque à droite du fond
    boite('cl_biblio', (6.4, 1.5, 8.2), (ex, Y0 + 1.1, 4.1), bois, biseau=0.08); boite('cl_biblio_fond', (5.9, 0.1, 7.6), (ex, Y0 + 1.86, 4.2), mat('cl_biblio_f', hexc('#5e3c22'), 0.8))
    for r in range(4):
        z = 0.9 + r * 1.9; boite(f'cl_etag{r}', (5.9, 1.6, 0.18), (ex, Y0 + 1.25, z), mat('cl_bois_clair', hexc('#d9b27a'), 0.4), biseau=0.03); x = ex - 2.7
        while x < ex + 2.5:
            w = rnd.uniform(0.22, 0.42); hh = rnd.uniform(1.0, 1.5); c = rnd.choice(['#e76f51', '#2a9d8f', '#e9c46a', '#5b7fbd', '#b56576', '#f4f1de', '#3d405b', '#81b29a'])
            boite(f'cl_livre{r}{x:.2f}', (w, 1.0, hh), (x + w / 2, Y0 + 1.5, z + 0.09 + hh / 2), mat('cl_livre_' + c, hexc(c), 0.6), biseau=0.02); x += w + 0.03
            if rnd.random() < 0.12: x += rnd.uniform(0.3, 0.9)
    # pupitres + lanternes des élèves
    pal = ('#3f8fa6', '#e07a5f', '#e9b44c', '#5aa27c')
    for ci, sx in enumerate(K['cols']):
        for ri, sy in enumerate(K['rangs']):
            pupitre(f'cl_pup{ci}{ri}', sx, sy, pal[(ci + ri) % 4], random.Random(ci * 7 + ri))
            if (ci, ri) not in sans_lanterne:
                lan = lanterne_posee(f'cl_lant{ci}{ri}', (sx + 1.35, sy + 2.5, K['zt']), 0.55, 0.62); lan['lum'].energy = 9
    # corbeille, tapis de lecture au fond à gauche
    cylindre('cl_corbeille', 0.8, 1.5, (LX - 1.6, Y1 - 10.5, 0.75), mat('cl_corb', hexc('#5aa27c'), 0.5), 16, r2=1.0)
    for k, (rr, c) in enumerate(((3.2, '#e9c46a'), (2.4, '#e76f51'), (1.5, '#fbf4e2'))): cylindre(f'cl_tapis{k}', rr, 0.05, (-10.5, Y1 - 4.6, 0.14 + k * 0.012), mat_tissu(f'cl_tapis_{c}', hexc(c), grain=0.1), 40)
    return K
