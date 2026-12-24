# Lieux de Brumeville en plus de la rue : cour d'école, chambre de Lou, arbres, lanterne tenue à la main.
import bpy, math, random, os
from mathutils import Vector
import paris as P
from paris import M, mat, boite, cylindre, hexc, facade, mat_paves, mat_brique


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
        l = bpy.data.lights.new('chevet', 'POINT'); l.energy = 300; l.color = hexc('#ffd48a'); l.shadow_soft_size = 0.3
        o = bpy.data.objects.new('chevet', l); bpy.context.scene.collection.objects.link(o); o.location = (lx + 0.75 * M, ly - 0.8 * M, 1.0 * M)
        lf = bpy.data.lights.new('fenetre', 'AREA'); lf.energy = 350; lf.color = hexc('#6a8fd0'); lf.size = 1.3 * M; lf.specular_factor = 0
        of = bpy.data.objects.new('fenetre', lf); bpy.context.scene.collection.objects.link(of); of.location = (0.3 * M, -Pf / 2 + 0.3 * M, fz); of.rotation_euler = (math.radians(-90), 0, 0)
    return None


def lanterne_main(Pj, nom, allumee=0.0):
    """Petite lanterne tenue dans la main gauche du perso (suspendue sous le bras). Renvoie le matériau du verre (emission animable)."""
    fonte = mat('fonte', hexc('#23262b'), 0.45, 0.6)
    verre = bpy.data.materials.new(nom + '_verre'); verre.use_nodes = True; b = verre.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.9, 0.82, 0.6, 1); b.inputs['Roughness'].default_value = 0.3
    b.inputs['Emission Color'].default_value = (1.0, 0.78, 0.4, 1); b.inputs['Emission Strength'].default_value = 6.0 * allumee
    bras = Pj['parts']['Left Arm']
    # le bras va de z 0 (épaule) à z -2 (main) dans son repère : anse puis corps sous la main
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.parent = bras; R.location = (0, 0.1, -1.0)
    boite(nom + '_anse', (0.5, 0.08, 0.08), (0, 0, -0.1), fonte, parent=R)
    boite(nom + '_corps', (0.5, 0.5, 0.7), (0, 0, -0.55), verre, parent=R, biseau=0.03)
    for dz in (-0.18, -0.92): boite(nom + f'_cap{dz}', (0.58, 0.58, 0.08), (0, 0, dz), fonte, parent=R)
    for k in range(4):
        a = k * math.pi / 2
        boite(nom + f'_mont{k}', (0.05, 0.05, 0.7), (math.cos(a + math.pi / 4) * 0.27, math.sin(a + math.pi / 4) * 0.27, -0.55), fonte, parent=R)
    # petite lumière réelle pour éclairer le visage quand elle brille
    l = bpy.data.lights.new(nom + '_lum', 'POINT'); l.energy = 0.0; l.color = (1.0, 0.78, 0.4); l.shadow_soft_size = 0.3
    o = bpy.data.objects.new(nom + '_lum', l); bpy.context.scene.collection.objects.link(o); o.parent = R; o.location = (0, -0.4, -0.55)
    return dict(mat=verre, lum=l, root=R)


def allumer(lan, v):
    lan['mat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 6.0 * v
    lan['lum'].energy = 40.0 * v
