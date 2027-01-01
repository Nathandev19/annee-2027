# Lieux et décors ajoutés pour l'épisode 6 : devantures avec une vraie porte qui s'ouvre (chez Tom, la mercerie, le marchand de chaussures),
# infirmerie avec sa toise, escalier de chez Lou, fontaine de la cour, arche d'arrivée.
# Unités : studs. Une devanture a son seuil en (0, 0), sa face vers -Y ; derrière la porte, une entrée de 3,5 m de profondeur.
import bpy, math, random
from paris import mat, hexc, boite, cylindre, M
import paris as P, jouet as J, accessoires as A, souliers as S
from accessoires import _vide, _sphere, _mat_im, _police, _maillage

PORTES = {}      # lieu -> charnière de la porte (angle réglé par "porte" dans le plan)
SOL = 0.45       # hauteur du seuil


def _aire(nom, pos, e, taille, rot=(0, 0, 0), couleur='#fff0d6', ombre=False):
    l = bpy.data.lights.new(nom, 'AREA'); l.energy = e; l.color = hexc(couleur); l.size = taille; l.specular_factor = 0.0; l.use_shadow = ombre
    o = bpy.data.objects.new(nom, l); bpy.context.scene.collection.objects.link(o); o.location = pos; o.rotation_euler = tuple(math.radians(a) for a in rot); return o


def devanture(lieu, mur='#f1d9a8', etage='#d98a70', porte='#c8553d', enseigne=None, toile='#1f6f6b', vitrine=None, plaque=None, graine=5):
    """Maison ou boutique : rez-de-chaussée en pierre, étage, porte pleine qui s'ouvre vers l'intérieur sur une entrée éclairée, voisins, pavés."""
    n = lieu; W, H1 = 27.0, 11.6; LP, HP = 2.6, 8.6; rnd = random.Random(graine)
    J.paves(n + '_paves', -30.0, -30.0, 30.0, -2.6, rnd=random.Random(graine)); P.boite(n + '_trottoir', (60, 2.8, 0.44), (0, -1.4, 0.0), mat('trottoir_pierre', hexc('#e0d3b8'), 0.8, grain=0.03), biseau=0.06)
    xp = W / 2; trou = (xp - LP, 0.0, xp + LP, HP + SOL, False)
    fen = [(xp + s * 8.4 - (3.4 if vitrine else 2.0), 2.4 if vitrine else 4.0, xp + s * 8.4 + (3.4 if vitrine else 2.0), 9.0, not vitrine) for s in (-1, 1)]
    R = J.mur_blocs(n + '_rdc', W, H1, [trou] + fen, couleur=mur, pos=(-W / 2, 0, 0), rnd=random.Random(graine + 1), fond='#cdb98f')
    creme = mat('trim_creme', hexc('#f8f1e1'), 0.6); boite(n + '_corn', (W + 0.8, 1.2, 0.6), (xp, -0.3, H1 + 0.3), creme, parent=R, biseau=0.08)
    for s in (-1, 1): boite(f'{n}_jamb{s}', (0.6, 0.9, HP + 0.3), (xp + s * (LP + 0.28), -0.15, SOL + HP / 2), creme, parent=R, biseau=0.07)
    boite(n + '_linteau', (2 * LP + 1.5, 1.0, 0.8), (xp, -0.18, SOL + HP + 0.42), creme, parent=R, biseau=0.08)
    boite(n + '_marche', (2 * LP + 1.8, 1.9, SOL), (xp, -0.95, SOL / 2), mat('marche_pierre', hexc('#e4d8c0'), 0.75), parent=R, biseau=0.07)
    for k, f in enumerate(fen):
        if vitrine:   # vitrine : glace claire, cadre, étagère garnie de chaussures ou de bobines
            cx, cz, lf, hf = (f[0] + f[2]) / 2, (f[1] + f[3]) / 2, f[2] - f[0], f[3] - f[1]; b = mat('vit_bois_' + porte, hexc(porte), 0.5)
            boite(f'{n}_vf{k}', (lf, 0.1, hf), (cx, 2.3, cz), mat('vit_fond', hexc('#ffe9bd'), 0.8, emission=(hexc('#ffdc9a'), 0.55)), parent=R)
            for z in (f[1] + 0.1, cz + 0.1): boite(f'{n}_vet{k}{z:.1f}', (lf, 2.0, 0.16), (cx, 1.3, z), mat('cl_bois_clair', hexc('#d9b27a'), 0.4), parent=R, biseau=0.03)
            for z in (f[1], f[3]): boite(f'{n}_vh{k}{z:.1f}', (lf + 0.5, 0.5, 0.36), (cx, 0.05, z), b, parent=R, biseau=0.05)
            for x in (f[0], cx, f[2]): boite(f'{n}_vv{k}{x:.1f}', (0.28, 0.45, hf), (x, 0.05, cz), b, parent=R, biseau=0.04)
            cs = ('#e2574c', '#3aa0e0', '#f2c230', '#57a773', '#8e63c7', '#f08a4b')
            for q in range(6):
                x = f[0] + 0.95 + (q % 3) * (lf - 1.9) / 2; z = f[1] + 0.2 if q < 3 else cz + 0.2; c = cs[(q + k * 2) % 6]
                if vitrine == 'viandes':   # boucherie : jambons, saucissons et rôtis ficelés
                    import lieux3; lieux3.viande(f'{n}_via{k}{q}', R, (x, 1.0, z + 0.55), (q + k) % 3)
                elif vitrine == 'pains':   # boulangerie : miches et croissants
                    import lieux5
                    if q % 2: _sphere(f'{n}_pain{k}{q}', 0.72, (x, 1.0, z + 0.42), mat('baguette', hexc('#d39a4e'), 0.7, grain=0.08, noise_scale=3), (1.1, 0.9, 0.62), R, 18)
                    else: lieux5._croissant(f'{n}_cr{k}{q}', R, 1.0, (x, 0.9, z + 0.5), (-90, 0, 0))
                elif vitrine == 'chaussures': o = S.chaussure(f'{n}_vc{k}{q}', (x + W * 0, 0.9, z), cap=150 + 20 * (q % 3), t=0.78, couleur=c)['root']; o.parent = R
                else:
                    cylindre(f'{n}_bob{k}{q}', 0.55, 1.1, (x, 1.0, z + 0.62), mat('laine_' + c, hexc(c), 0.95, grain=0.1, noise_scale=9), 18, parent=R)
                    for zz in (0.06, 1.2): cylindre(f'{n}_bobj{k}{q}{zz}', 0.68, 0.12, (x, 1.0, z + zz), mat('cl_bois_clair', hexc('#d9b27a'), 0.4), 18, parent=R)
        else:
            J.arche(f'{n}_arc{k}', R, *f[:4], ep=0.5, prof=0.6); J.fenetre_arche(f'{n}_fen{k}', R, *f[:4], y=0.35, volets=porte); P.jardiniere(f'{n}_jard{k}', R, (f[0] + f[2]) / 2, -0.75, f[1] + 0.05, 3.8, rnd)
    # étage et toit
    oc = mat('etage_' + etage, hexc(etage), 0.8, grain=0.035, noise_scale=1.2); H2 = 11.0; boite(n + '_etage', (W, 1.2, H2), (xp, 0.6, H1 + 0.6 + H2 / 2), oc, parent=R)
    for k, x in enumerate((-8.4, 0.0, 8.4)):
        f = (xp + x - 1.8, H1 + 2.6, xp + x + 1.8, H1 + 9.0); J.fenetre_arche(f'{n}_f2{k}', R, *f, y=-0.02, volets=porte); J.arche(f'{n}_f2a{k}', R, *f, ep=0.4, prof=0.35, y=0.0)
    boite(n + '_corn2', (W + 1, 1.6, 0.8), (xp, -0.3, H1 + H2 + 1.0), creme, parent=R, biseau=0.08)
    boite(n + '_toit', (W + 1, 8.0, 0.4), (xp, 3.4, H1 + H2 + 3.2), P.mat_pbr('tuiles_ecole', 'clay_roof_tiles_02', 2.2, mur=False, teinte=(1.0, 0.9, 0.85), relief=0.8, lum=1.1, sat=1.0), rot=(math.radians(-28), 0, 0), parent=R)
    if enseigne: J.auvent(n + '_auvent', R, 1.6, W - 1.6, 10.7, prof=2.6, couleur=toile, texte=enseigne, bandeau=1.5, y=-0.3)
    else:
        for s in (-1, 1): J.lampe_murale(f'{n}_lampe{s}', R, xp + s * 4.3, 7.6, y=-0.3, allumee=0.0, taille=1.2); A.pot_buis(f'{n}_buis{s}', (s * 4.5, -1.5, 0.22), 0.9)
        A.boite_lettres(n + '_bal', (5.9, -0.35, 4.4), cap=180)
    if plaque:
        A.affiche(n + '_plaque', _im_plaque(plaque), (-4.6, -0.42, 6.0), cap=180, larg=1.9, cadre='#8a5a34')
    # entrée derrière la porte : parquet, murs, papier peint, tapis, patère, lumière chaude
    import lieux as X
    X.plancher(n + '_sol', -4.6, 0.4, 4.6, 13.0, rnd); 
    for o in bpy.context.scene.collection.objects:
        if o.name.startswith(n + '_sol'): o.location.z += SOL
    pp = mat('entree_mur_' + etage, hexc('#f6dfae'), 0.85); bas = mat('entree_bas', hexc('#7fbfb0'), 0.6)
    for s in (-1, 1): boite(f'{n}_em{s}', (0.3, 12.8, 11.5), (s * 4.7, 6.8, 5.75), pp); boite(f'{n}_eb{s}', (0.42, 12.8, 3.2), (s * 4.62, 6.8, 2.0), bas, biseau=0.05)
    boite(n + '_ef', (9.6, 0.3, 11.5), (0, 13.1, 5.75), pp); boite(n + '_efb', (9.4, 0.42, 3.2), (0, 13.0, 2.0), bas, biseau=0.05); boite(n + '_ep', (9.6, 13, 0.3), (0, 6.8, 11.4), mat('cl_plafond', hexc('#f7f2e6'), 0.9))
    boite(n + '_tapis', (3.6, 7.0, 0.08), (0, 6.2, SOL + 0.16), mat('tapis_rouge', hexc('#b5473a'), 0.95, grain=0.08, noise_scale=6), biseau=0.03); boite(n + '_tapis2', (3.0, 6.4, 0.1), (0, 6.2, SOL + 0.17), mat('tapis_creme', hexc('#f0d9a4'), 0.95, grain=0.08, noise_scale=6), biseau=0.03)
    A.affiche(n + '_cadre', A._im_dessin(), (-1.9, 12.75, 6.6), cap=180, larg=2.2, cadre='#8a5a34')
    boite(n + '_buffet', (2.6, 1.3, 3.0), (2.6, 12.0, SOL + 1.5), mat('cl_bois', hexc('#8a5a34'), 0.5, grain=0.08, noise_scale=1.5), biseau=0.08); A.pot_buis(n + '_plante', (2.6, 12.0, SOL + 3.0), 0.5)
    for k, c in enumerate(('#3f8fc4', '#e9b44c', '#d8453a')):
        boite(f'{n}_pat{k}', (0.3, 0.3, 0.3), (4.4, 6.0 + k * 1.7, 6.6), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), biseau=0.05); boite(f'{n}_mant{k}', (0.7, 1.4, 2.9), (4.2, 6.0 + k * 1.7, 5.0), mat('manteau_' + c, hexc(c), 0.9), biseau=0.2)
    _aire(n + '_nappe', (0, 7.5, 10.5), 1500, 7.0, couleur='#ffdba6'); _aire(n + '_nappe2', (0, 1.6, 9.6), 420, 3.0, couleur='#ffe6c0')
    # porte : charnière à gauche, battant de bois à panneaux
    V = _vide(n + '_porte', (-LP, 0.15, SOL)); mp = mat('porte_' + porte, hexc(porte), 0.42, spec=0.5); mf = mat('porte_f_' + porte, tuple(c * 0.6 for c in hexc(porte)), 0.5); la = mat('laiton', hexc('#d8a640'), 0.25, metal=1.0)
    boite(n + '_battant', (2 * LP - 0.06, 0.32, HP - 0.04), (LP, 0, HP / 2), mp, parent=V, biseau=0.05)
    for z, h in ((2.1, 2.9), (5.9, 3.6)):
        for s in (-1, 1):
            for f_ in (-1, 1): boite(f'{n}_pn{z}{s}{f_}', (1.8, 0.08, h), (LP + s * 1.18, f_ * 0.17, z), mf, parent=V, biseau=0.05); boite(f'{n}_pb{z}{s}{f_}', (1.4, 0.1, h - 0.4), (LP + s * 1.18, f_ * 0.2, z), mp, parent=V, biseau=0.05)
    for f_ in (-1, 1): _sphere(f'{n}_bouton{f_}', 0.24, (2 * LP - 0.5, f_ * 0.42, 4.1), la, parent=V, seg=14)
    PORTES[lieu] = V
    # voisins de rue
    for s, c, k in ((-1, '#8fb8d8', 1), (1, '#e8b55a', 2)): P.facade(f'{n}_v{s}', s * (W / 2 + 4.3 * M), 0.2, 8.4 * M, etages=3, couleur=c, rnd=random.Random(graine + 10 + k), boutique=True, store=('#c0392b', '#f3ece0') if s < 0 else ('#2e6f8e', '#f3ece0'))
    J.reverbere(n + '_rev', -11.5, -3.4); X.arbre_rond(n + '_arbre', 12.6, -5.2, h=4.4 * M, rnd=random.Random(graine)); A.feuilles_sol(n + '_feuilles', (-16, -16, 16, -2.8), n=26, graine=graine)


def _im_plaque(t):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (600, 260), '#24457a'); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 10, 590, 250), 30, outline='#f6ecd0', width=8); d.text((300, 130), t, font=_police(118), fill='#f6ecd0', anchor='mm'); return im


def escalier():
    """L'escalier de chez Lou : dix marches de bois qui montent vers +Y, murs lambrissés, rampe à droite de l'écran, fenêtre ronde en haut."""
    import lieux as X
    rnd = random.Random(8); bois = mat('esc_bois', hexc('#b9814f'), 0.42, grain=0.07, noise_scale=1.4); nez = mat('esc_nez', hexc('#8a5a34'), 0.4); blanc = mat('esc_blanc', hexc('#fbf4e2'), 0.6); tapis = mat('esc_tapis', hexc('#3f8fa6'), 0.95, grain=0.08, noise_scale=6)
    X.plancher('esc_sol', -6, -16, 6, 0.2, rnd)
    for k in range(ESC['n']):
        y, z = k * ESC['p'], (k + 1) * ESC['h']; boite(f'esc_c{k}', (9.4, 0.2, ESC['h']), (0, y + 0.1, z - ESC['h'] / 2), blanc); boite(f'esc_m{k}', (9.4, ESC['p'] + 0.3, 0.24), (0, y + ESC['p'] / 2, z - 0.1), bois, biseau=0.05)
        boite(f'esc_t{k}', (4.4, ESC['p'] + 0.34, 0.06), (0, y + ESC['p'] / 2, z + 0.04), tapis, biseau=0.02); boite(f'esc_tv{k}', (4.4, 0.06, ESC['h']), (0, y - 0.02, z - ESC['h'] / 2), tapis)
        for s in (-1, 1): cylindre(f'esc_b{k}{s}', 0.09, 2.7, (s * 4.4, y + ESC['p'] / 2, z + 1.35), blanc, 10)
    L = ESC['n'] * ESC['p']; Z = ESC['n'] * ESC['h']; ang = math.atan2(ESC['h'], ESC['p']); lg = math.hypot(L, Z)
    for s in (-1, 1): boite(f'esc_rampe{s}', (0.34, lg, 0.3), (s * 4.4, L / 2, Z / 2 + 3.1), nez, rot=(ang, 0, 0), biseau=0.1); boite(f'esc_pot{s}', (0.6, 0.6, 4.3), (s * 4.4, -0.3, 2.15), nez, biseau=0.08); _sphere(f'esc_boule{s}', 0.42, (s * 4.4, -0.3, 4.5), nez)
    boite('esc_palier', (12, 8, 0.4), (0, L + 4, Z - 0.2), bois)
    mur = mat('esc_mur', hexc('#f3cf8e'), 0.85); soub = mat('esc_soub', hexc('#5fa9a0'), 0.7)
    for s in (-1, 1): boite(f'esc_mur{s}', (0.3, 40, 26), (s * 5.4, 4, 13), mur)
    boite('esc_mfond', (12, 0.3, 26), (0, L + 7.6, 13), mur); boite('esc_mbas', (12, 0.4, 3.6), (0, L + 7.4, Z + 1.8), soub, biseau=0.05); boite('esc_plaf', (12, 40, 0.3), (0, 4, Z + 14), blanc)
    for s in (-1, 1):
        for k in range(4):
            y = 2.0 + k * 3.4; im = (A._im_lanterne, A._im_dessin)[1](); A.affiche(f'esc_cad{s}{k}', im, (s * 5.2, y, 5.4 + y * ESC['h'] / ESC['p']), cap=90 if s > 0 else -90, larg=1.9, cadre=('#8a5a34', '#d9a441')[k % 2])
    J.fenetre_arche('esc_fen', _vide('esc_fenR', (0, L + 7.45, 0)), -2.2, Z + 5.0, 2.2, Z + 11.0, y=-0.05, lum=2.2)
    _aire('esc_n1', (0, -7, 14), 2600, 8, couleur='#fff0d2'); _aire('esc_n2', (0, 6, Z + 11), 1700, 8, couleur='#ffe6bd'); _aire('esc_n3', (3.5, -9, 9), 900, 3, rot=(50, 0, 20), couleur='#ffd9a0', ombre=True)
ESC = dict(n=9, p=1.5, h=0.82)


TOISE = dict(x=-3.2, y=7.2, z0=0.0)
def infirmerie():
    """L'infirmerie de l'école : toise contre le mur du fond (l'enfant est debout devant, face à -Y), tableau de lettres, lit, armoire, fenêtre."""
    import lieux as X
    X.plancher('inf_sol', -13, -14, 13, 8.2, random.Random(4), palette=('#cfe3dc', '#c4dbd3', '#d8e9e3', '#bfd6ce'))
    mur, bas = '#fbf3df', '#8fcdbf'; creme = mat('cl_creme', hexc('#fbf4e2'), 0.55)
    for nm, lg, pos, cap in (('inf_mf', 26, (-13, 8.2, 0), 0), ('inf_mg', 22.2, (-13, -14, 0), 90), ('inf_md', 22.2, (13, 8.2, 0), -90)):
        J.mur_blocs(nm, lg, 13, (), couleur=mur, bloc=(3.2, 1.5), ep=0.3, joint=0.05, rnd=random.Random(len(nm)), pos=pos, cap=cap, fond='#ddd0b0', var=0.025)
        B = J.mur_blocs(nm + 'b', lg, 3.4, (), couleur=bas, bloc=(0.9, 40.0), ep=0.22, joint=0.05, rnd=random.Random(5), pos=pos, cap=cap, fond='#5f9f92', var=0.03); a = math.radians(cap); B.location = (pos[0] + math.sin(a) * 0.3, pos[1] - math.cos(a) * 0.3, 0)
    boite('inf_cimaise', (26, 0.4, 0.26), (0, 7.5, 3.5), creme, biseau=0.05); boite('inf_plaf', (27, 23, 0.4), (0, -3, 13.2), mat('cl_plafond', hexc('#f7f2e6'), 0.9))
    for o in bpy.context.scene.collection.objects:
        if o.name.startswith(('inf_m', 'inf_plaf')): o.visible_shadow = False
    # toise : planche graduée, curseur (hauteur réglable par "toise" dans le plan)
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (300, 1500), '#f6e2a8'); d = ImageDraw.Draw(im)
    for k in range(0, 101):
        y = 1480 - k * 14.6; lg = 150 if k % 10 == 0 else (90 if k % 5 == 0 else 50); d.line([(0, y), (lg, y)], fill='#3a2a1a', width=6 if k % 10 == 0 else 3)
        if k % 10 == 0: d.text((168, y - 34), str(70 + k), font=_police(54), fill='#b5473a')
    tx, ty = TOISE['x'], TOISE['y']; bois = mat('cl_bois', hexc('#8a5a34'), 0.5, grain=0.08, noise_scale=1.5)
    boite('toise_dos', (1.9, 0.22, 9.8), (tx, ty + 0.05, 5.1), bois, biseau=0.06); boite('toise_pied', (2.8, 2.6, 0.26), (tx, ty - 1.0, 0.13), bois, biseau=0.06)
    p = _maillage('toise_im', [(-0.78, 0, 0), (0.78, 0, 0), (0.78, 0, 7.8), (-0.78, 0, 7.8)], [(0, 1, 2, 3)], _mat_im('toise_im', im, 0.06)); p.location = (tx, ty - 0.08, 1.59); uv = p.data.uv_layers.new()
    for li, c in zip(p.data.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = c
    C = _vide('toise_curseur', (tx, ty, 6.6)); boite('toise_c1', (1.5, 2.2, 0.2), (0, -1.05, 0), mat('toise_rouge', hexc('#d8453a'), 0.4), parent=C, biseau=0.05); boite('toise_c2', (1.7, 0.4, 0.7), (0, -0.1, 0.2), mat('toise_rouge', hexc('#d8453a'), 0.4), parent=C, biseau=0.05); TOISE['curseur'] = C
    # tableau de lettres
    e = Image.new('RGB', (600, 800), '#ffffff'); d = ImageDraw.Draw(e); y = 40
    for t, s in (('E', 190), ('F P', 130), ('T O Z', 96), ('L P E D', 72), ('P E C F D', 52), ('E D F C Z P', 38)): d.text((300, y), t, font=_police(s), fill='#22242b', anchor='ma'); y += s * 1.12 + 14
    A.affiche('inf_lettres', e, (3.4, 7.35, 7.4), cap=180, larg=3.2, cadre='#5f9f92')
    # lit d'examen, armoire à pharmacie, tabouret, plante, fenêtre
    boite('inf_lit', (3.6, 8.0, 0.6), (9.6, 2.2, 2.6), mat('inf_drap', hexc('#7ec4cf'), 0.8), biseau=0.2); boite('inf_oreiller', (2.8, 1.8, 0.6), (9.6, 5.0, 3.1), mat('inf_blanc', hexc('#ffffff'), 0.8), biseau=0.25)
    for x in (8.2, 11.0):
        for y in (-1.4, 5.8): cylindre(f'inf_pl{x}{y}', 0.12, 2.4, (x, y, 1.2), mat('trott_alu', hexc('#cfd3da'), 0.25, 1.0), 10)
    bl = mat('inf_armoire', hexc('#ffffff'), 0.4); rg = mat('inf_croix', hexc('#d8453a'), 0.4); boite('inf_arm', (3.6, 1.4, 3.6), (8.6, 7.0, 8.2), bl, biseau=0.12)
    boite('inf_cr1', (1.6, 0.1, 0.5), (8.6, 6.26, 8.2), rg); boite('inf_cr2', (0.5, 0.1, 1.6), (8.6, 6.26, 8.2), rg)
    boite('inf_bureau', (5.4, 2.4, 0.3), (-9.6, 5.8, 3.1), bois, biseau=0.06)
    for x in (-12, -7.2): boite(f'inf_bp{x}', (0.3, 2.2, 3.0), (x, 5.8, 1.5), bois)
    for k, c in enumerate(('#e76f51', '#e9c46a', '#5b7fbd')): boite(f'inf_cah{k}', (1.4, 1.1, 0.16), (-10.6, 5.7, 3.35 + k * 0.17), mat('cl_cahier_' + c, hexc(c), 0.6), biseau=0.02)
    A.pot_buis('inf_plante', (-8.4, 5.9, 3.25), 0.45); A.peluche('inf_ours', (9.0, 3.0, 2.95), 200, 1.1)
    F = _vide('inf_fenR', (0, 7.9, 0)); J.fenetre_arche('inf_fen', F, -11.6, 5.4, -7.6, 11.4, y=-0.1); 
    for o in F.children:
        if '_vitre' in o.name: o.data.materials.clear(); o.data.materials.append(mat('cl_vitre', hexc('#eaf4ff'), 0.3, emission=(hexc('#fff6e0'), 4.2)))
    _aire('inf_n1', (0, -2, 12), 2300, 14, couleur='#fff6e6'); _aire('inf_n2', (0, -9, 11), 1300, 10, couleur='#fff1dc'); _aire('inf_jour', (-11, 1, 9.5), 2600, 4.5, rot=(0, -62, 0), couleur='#ffe6bd', ombre=True)


def fontaine(nom, pos, t=1.0):
    """Fontaine ronde de la cour : bassin de pierre, vasque, eau claire, quatre filets d'eau, petit poisson doré."""
    R = _vide(nom, pos); R.scale = (t, t, t); p = mat('font_pierre', hexc('#efe0c2'), 0.7, grain=0.04, noise_scale=1.5); f = mat('font_socle', hexc('#d2c1a0'), 0.8); eau = mat('font_eau', hexc('#4fb6dc'), 0.06, spec=1.0, emission=(hexc('#6fc8ea'), 0.18))
    def anneau(n_, r0, r1, z0, z1, m, N=40):
        v = []; 
        for r, z in ((r1, z0), (r1, z1), (r0, z1), (r0, z0)): v += [(r * math.cos(2 * math.pi * k / N), r * math.sin(2 * math.pi * k / N), z) for k in range(N)]
        o = _maillage(n_, v, [(a * N + k, a * N + (k + 1) % N, ((a + 1) % 4) * N + (k + 1) % N, ((a + 1) % 4) * N + k) for a in range(4) for k in range(N)], m, R); b = o.modifiers.new('b', 'BEVEL'); b.width = 0.07; b.segments = 2; b.limit_method = 'ANGLE'
    anneau(nom + '_marche', 0.2, 5.0, 0.0, 0.42, f); anneau(nom + '_bassin', 3.7, 4.3, 0.3, 1.9, p); anneau(nom + '_rebord', 3.55, 4.5, 1.85, 2.2, f); cylindre(nom + '_eau', 3.75, 0.1, (0, 0, 1.55), eau, 40, parent=R)
    cylindre(nom + '_fut', 0.62, 3.2, (0, 0, 2.6), p, 20, r2=0.42, parent=R); cylindre(nom + '_vasque', 0.6, 0.7, (0, 0, 4.4), p, 28, r2=1.9, parent=R); cylindre(nom + '_eau2', 1.72, 0.06, (0, 0, 4.76), eau, 28, parent=R); _sphere(nom + '_boule', 0.42, (0, 0, 5.2), mat('reverbere_or', hexc('#d9a441'), 0.28, 1.0), parent=R)
    for k in range(6):
        a = k * math.pi / 3 + 0.3; pts = [((1.8 + 1.1 * u) * math.cos(a), (1.8 + 1.1 * u) * math.sin(a), 4.7 + 0.35 * u - 3.5 * u * u) for u in [q / 10 for q in range(11)]]; o = A._fil(f'{nom}_jet{k}', pts, 0.10, '#c9ecf8', R)
    return R


def arrivee(nom, pos, cap=0, larg=9.0, texte='ARRIVÉE'):
    """Arche d'arrivée de la course : deux poteaux rayés, banderole, damier au sol."""
    from PIL import Image, ImageDraw
    R = _vide(nom, pos, cap); im = Image.new('RGB', (1400, 260), '#d8453a'); d = ImageDraw.Draw(im); d.rectangle((12, 12, 1388, 248), outline='#fff3da', width=10); d.text((700, 126), texte, font=_police(170), fill='#ffffff', anchor='mm'); m = _mat_im(nom + '_im', im, 0.25)
    for s in (-1, 1):
        for k in range(8): cylindre(f'{nom}_p{s}{k}', 0.3, 1.1, (s * larg / 2, 0, 0.55 + 1.1 * k), mat('arr_r', hexc('#d8453a'), 0.6) if k % 2 else mat('arr_b', hexc('#fff3da'), 0.6), 14, parent=R)
        _sphere(f'{nom}_b{s}', 0.45, (s * larg / 2, 0, 9.1), mat('reverbere_or', hexc('#d9a441'), 0.28, 1.0), parent=R)
    for k in range(2): boite(f'{nom}_ban{k}', (larg - 0.5, 0.1, (larg - 0.5) * 260 / 1400), (0, 0, 7.8), m, rot=(0, 0, k * math.pi), parent=R)
    for i in range(14):
        for j in range(2): boite(f'{nom}_d{i}{j}', (larg / 14, 0.62, 0.05), (-larg / 2 + (i + 0.5) * larg / 14, -0.31 + j * 0.62, 0.27), mat('arr_n', hexc('#22242b'), 0.8) if (i + j) % 2 else mat('arr_bl', hexc('#ffffff'), 0.8), parent=R)
    return R


def couloirs(nom, y0, y1, xs, z=0.27):
    """Lignes blanches des couloirs de course, posées sur les pavés."""
    for k, x in enumerate(xs): boite(f'{nom}_{k}', (0.24, y1 - y0, 0.04), (x, (y0 + y1) / 2, z), mat('ligne_blanche', hexc('#fffaf0'), 0.8))


CONSTRUIRE = {
    'maison_tom': lambda: devanture('maison_tom', mur='#f3e3bf', etage='#d98a70', porte='#2f6b8f', plaque='N° 7', graine=5),
    'mercerie': lambda: devanture('mercerie', mur='#f0d9c0', etage='#b9a0d6', porte='#8e4a7a', enseigne='MERCERIE', toile='#7a3f6d', vitrine='bobines', graine=15),
    'chausseur': lambda: devanture('chausseur', mur='#e9e0c6', etage='#8fc2a4', porte='#c98a2a', enseigne='CHAUSSURES', toile='#b5473a', vitrine='chaussures', graine=25),
    'escalier': escalier, 'infirmerie': infirmerie}
