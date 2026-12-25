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


def panneau(nom, lignes, pos, cap=0, larg=1.6 * M, fond='#f4efe4', cadre='#3a2a1a', pied=True):
    """Panneau / pancarte avec du texte (lignes = [(texte, px, couleur), ...]), face à +Y tourné de cap."""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (700, 460), fond); d = ImageDraw.Draw(im); y = 36
    for t, px, col in lignes:
        f = _police(px); w = d.textlength(t, font=f); d.text(((700 - w) / 2, y), t, fill=col, font=f); y += px + 16
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = pos; R.rotation_euler = (0, 0, math.radians(cap))
    h = larg * 460 / 700; z = 1.3 * M if pied else 0
    boite(nom + '_cadre', (larg + 0.08 * M, 0.06 * M, h + 0.08 * M), (0, 0, z + h / 2), mat('pan_cadre', hexc(cadre), 0.7), parent=R, biseau=0.01 * M)
    boite(nom + '_face', (larg, 0.02 * M, h), (0, 0.035 * M, z + h / 2), _mat_pil(nom + '_img', im), parent=R)
    if pied:
        for sx in (-1, 1): boite(nom + f'_pied{sx}', (0.07 * M, 0.07 * M, z), (sx * larg * 0.35, 0, z / 2), mat('pan_cadre', hexc(cadre), 0.7), parent=R)
    return R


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


def bulle_pensee(nom, pos, image, taille=1.2 * M, cap=0):
    """Bulle de pensée : nuage blanc arrondi avec une image dedans + deux petites bulles vers la tête (pos = centre de la bulle)."""
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = pos; R.rotation_euler = (0, 0, math.radians(cap))
    blanc = mat('bulle_blanc', hexc('#ffffff'), 0.6, emission=(hexc('#ffffff'), 0.45))
    boite(nom + '_nuage', (taille * 1.25, 0.25 * M, taille * 1.05), (0, 0, 0), blanc, parent=R, biseau=0.22 * M)
    for k, (dx, dz, r) in enumerate(((0.3, -0.25, 0.22), (0.1, -0.5, 0.16), (-0.1, -0.72, 0.1))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=taille * 0.5 * r, location=(0, 0, 0), segments=16, ring_count=10); o = bpy.context.object
        o.name = nom + f'_b{k}'; o.location = (-dx * taille, 0, -taille * 0.55 + dz * taille); o.data.materials.append(blanc); o.parent = R
    boite(nom + '_img', (taille * 0.9, 0.02 * M, taille * 0.9), (0, -0.14 * M, 0.02 * M), _mat_image(nom + '_imgm', image, emission=0.7), parent=R)
    return R


def texte3d(nom, texte, pos, cap=0, taille=1.0 * M, couleur='#ffd23c', epaisseur=0.12):
    """Texte en volume (Montserrat Black) centré, face à -Y (vers une caméra placée en -Y), tourné de cap."""
    c = bpy.data.curves.new(nom + '_c', type='FONT'); c.body = texte; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    try:
        c.font = bpy.data.fonts.load(os.path.join(ICI, '..', 'studio3d', 'fonts', 'Montserrat.ttf'), check_existing=True)
    except Exception: pass
    c.extrude = epaisseur * M * 0.5; c.bevel_depth = 0.01 * M; c.size = taille
    o = bpy.data.objects.new(nom, c); bpy.context.scene.collection.objects.link(o)
    o.location = pos; o.rotation_euler = (math.radians(90), 0, math.radians(cap)); o.data.materials.append(mat('txt_' + couleur, hexc(couleur), 0.5, emission=(hexc(couleur), 0.6)))
    return o


def lanterne_posee(nom, pos, allumee=1.0):
    """Lanterne posée (sur un banc, au sol) : même modèle que lanterne_main mais sans perso."""
    fonte = mat('fonte', hexc('#23262b'), 0.45, 0.6)
    verre = bpy.data.materials.new(nom + '_verre'); verre.use_nodes = True; b = verre.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.9, 0.82, 0.6, 1); b.inputs['Roughness'].default_value = 0.3
    b.inputs['Emission Color'].default_value = (1.0, 0.78, 0.4, 1); b.inputs['Emission Strength'].default_value = 6.0 * allumee
    R = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(R); R.location = pos
    boite(nom + '_base', (0.55, 0.55, 0.08), (0, 0, 0.04), fonte, parent=R); boite(nom + '_verre', (0.42, 0.42, 0.62), (0, 0, 0.39), verre, parent=R)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): boite(nom + f'_m{sx}{sy}', (0.05, 0.05, 0.66), (sx * 0.22, sy * 0.22, 0.41), fonte, parent=R)
    boite(nom + '_toit', (0.6, 0.6, 0.08), (0, 0, 0.76), fonte, parent=R); boite(nom + '_anse', (0.3, 0.04, 0.18), (0, 0, 0.9), fonte, parent=R)
    l = bpy.data.lights.new(nom + '_lum', 'POINT'); l.energy = 40.0 * allumee; l.color = (1.0, 0.78, 0.4); l.shadow_soft_size = 0.3
    o = bpy.data.objects.new(nom + '_lum', l); bpy.context.scene.collection.objects.link(o); o.parent = R; o.location = (0, 0, 0.4)
    return dict(mat=verre, lum=l, root=R)
