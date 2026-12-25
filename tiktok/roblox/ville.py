# Le quartier autour de la place de l'école : la Grand-Rue part du sud de la place et descend jusqu'à la tour de la Grande Lanterne.
# But : des plans larges où l'on voit la ville (rue en perspective, façades des deux côtés, fanions, repère au bout de la rue).
# Repères (studs, M = 3,4) : place de x = -19M à 19M et de y = -27M à 2M (école au nord, face vers -Y) ; rue de 9 m de large
# centrée sur x = 0, de y = -27M à -89M ; placette de la tour autour de (0, -97M).
import bpy, math, random
from paris import M, hexc, mat, boite, cylindre
import paris as P, jouet as J, accessoires as A

YS = -27 * M             # bord sud de la place
LR = 4.5 * M             # demi-largeur de la rue
Y_FIN = -89 * M          # fin de la rue, début de la placette
Y_TOUR = -97 * M
GRANDE = {}              # la Grande Lanterne en haut de la tour : GRANDE['lan'] (allumée depuis l'épisode)
COULEURS = ['#d98a70', '#5fa9a0', '#e8b55a', '#8fb8d8', '#d9a3aa', '#f1e2c2', '#9fbd88', '#6f9fc0', '#e6a24e', '#efd27a', '#c9b07a', '#f3e8d6']
STORES = [('#b5473a', '#f1e9dc'), ('#3a6f88', '#f1e9dc'), ('#4a7a55', '#efe6cc'), ('#7a5a90', '#f1e9dc'), ('#c98a3a', '#f3ecdf'), ('#c0392b', '#f3ece0')]


def rang_sud():
    """Rangée de façades au sud de la place (tournées vers l'école), ouverte au milieu sur la Grand-Rue."""
    k = 0
    for cote in (-1, 1):
        x = cote * 19 * M
        for larg, et in (((7.4, 4), (7.0, 3)) if cote < 0 else ((7.4, 3), (7.0, 5))):
            x -= cote * larg * M / 2
            P.facade(f've{k}', x, YS, larg * M, etages=et, couleur=COULEURS[(k + 4) % 8], cap=180, rnd=random.Random(40 + k), boutique=k % 2 == 0, store=STORES[(k + 3) % 6], tourelle=False, horloge=False)
            x -= cote * (larg * M / 2 + 0.05 * M); k += 1


def facades_rue():
    """Deux rangées de façades le long de la Grand-Rue, et trois au fond de la placette de la tour."""
    for cote, nom, g in ((-1, 'rg', 51), (1, 'rd', 67)):
        rnd = random.Random(g); y = YS - 7.1 * M
        for i, larg in enumerate((9, 8, 10, 8, 9, 10) if cote < 0 else (8, 10, 9, 9, 8, 10)):
            P.facade(f'{nom}{i}', cote * LR, y - larg * M / 2, larg * M, etages=(4, 3, 5, 3, 4, 3)[i] if cote < 0 else (3, 5, 4, 3, 4, 5)[i], couleur=COULEURS[(i * 5 + (0 if cote < 0 else 7)) % 12],
                     cap=-90 * cote + rnd.uniform(-1.2, 1.2), rnd=random.Random(g + i), boutique=i != 3, store=STORES[(i + (0 if cote < 0 else 3)) % 6], tourelle=(i == 2 and cote > 0), horloge=False)
            y -= larg * M + 0.08 * M
    x = -13.5 * M
    for j, (larg, et) in enumerate(((9, 4), (9, 5), (9, 3))):
        x += larg * M / 2; P.facade(f'rf{j}', x, -106 * M, larg * M, etages=et, couleur=COULEURS[(j * 3 + 2) % 12], cap=180, rnd=random.Random(90 + j), boutique=j != 1, store=STORES[j]); x += larg * M / 2 + 0.05 * M
    for o in bpy.context.scene.collection.all_objects:  # comme autour de la place : façades sans ombre portée (image claire, rendu rapide)
        if o.name[:2] in ('rg', 'rd', 'rf') and o.name[2:3].isdigit(): o.visible_shadow = False


def grande_lanterne(x=0.0, y=Y_TOUR):
    """Tour de pierre au bout de la Grand-Rue, coiffée d'une lanterne géante : le repère de Brumeville, visible de toute la rue.
    Construite face à -Y local puis tournée de 180° : sa porte, son horloge et son nom regardent la rue et l'école."""
    T = bpy.data.objects.new('tour', None); bpy.context.scene.collection.objects.link(T); T.location = (x, y, 0); T.rotation_euler = (0, 0, math.pi)
    pierre = mat('tour_pierre', hexc('#f1e4c8'), 0.75, grain=0.035, noise_scale=1.2); socle = mat('socle_pierre', hexc('#d9cbb0'), 0.8)
    trim = mat('trim_creme', hexc('#f8f1e1'), 0.6); ocre = mat('ecole_ocre', hexc('#efc272'), 0.8, grain=0.035, noise_scale=1.2)
    laiton = mat('laiton', hexc('#d8a640'), 0.25, metal=1.0); vert = mat('tour_porte', hexc('#2f6b62'), 0.45, spec=0.5); vitre = mat('tour_vitre', hexc('#2d4763'), 0.2, spec=0.8)
    L, H1, H2 = 12.0, 34.0, 15.0; z1 = 3.0 + H1; z2 = z1 + 1.2 + H2
    boite('tour_socle', (L + 5.0, L + 5.0, 1.6), (0, 0, 0.8), socle, parent=T, biseau=0.12)
    boite('tour_socle2', (L + 2.4, L + 2.4, 1.4), (0, 0, 2.3), socle, parent=T, biseau=0.12)
    boite('tour_fut', (L, L, H1), (0, 0, 3.0 + H1 / 2), pierre, parent=T, biseau=0.1)
    for sx in (-1, 1):  # chaînes d'angle
        for sy in (-1, 1):
            for k in range(0, int(H1 / 2.3), 2): boite(f'tour_q{sx}{sy}{k}', (2.1, 2.1, 1.7), (sx * (L / 2 - 0.85), sy * (L / 2 - 0.85), 4.2 + k * 2.3), socle, parent=T, biseau=0.1)
    boite('tour_corn1', (L + 1.6, L + 1.6, 1.2), (0, 0, z1 + 0.6), trim, parent=T, biseau=0.1)
    boite('tour_haut', (L - 0.4, L - 0.4, H2), (0, 0, z1 + 1.2 + H2 / 2), ocre, parent=T, biseau=0.08)
    boite('tour_corn2', (L + 2.8, L + 2.8, 1.4), (0, 0, z2 + 0.7), trim, parent=T, biseau=0.12)
    for k in range(9):  # modillons sous la corniche
        boite(f'tour_dent{k}', (0.7, 0.6, 0.6), (-L / 2 + 0.75 + k * (L - 1.5) / 8, -L / 2 - 0.1, z2 - 0.3), trim, parent=T)
    yf = -L / 2
    # porte cintrée, deux fenêtres étroites, plaque au nom de la ville, horloge
    boite('tour_porte', (4.2, 0.4, 6.0), (0, yf - 0.05, 6.0), vert, parent=T, biseau=0.06)
    cylindre('tour_porte_arc', 2.1, 0.4, (0, yf - 0.05, 9.0), vert, 28, rot=(math.radians(90), 0, 0), parent=T)
    cylindre('tour_porte_cadre', 2.55, 0.3, (0, yf + 0.04, 9.0), trim, 28, rot=(math.radians(90), 0, 0), parent=T)
    boite('tour_porte_cadre2', (5.1, 0.3, 6.0), (0, yf + 0.04, 6.0), trim, parent=T)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, segments=12, ring_count=8, location=(1.2, yf - 0.4, 6.0)); o = bpy.context.object; o.name = 'tour_poignee'; o.data.materials.append(laiton); o.parent = T
    boite('tour_marche', (7.0, 2.2, 0.5), (0, yf - 2.6, 0.25), socle, parent=T, biseau=0.08)
    for k, z in enumerate((17.5, 28.0)):
        boite(f'tour_fen_cadre{k}', (3.0, 0.3, 5.2), (0, yf - 0.02, z), trim, parent=T, biseau=0.05); boite(f'tour_fen{k}', (2.2, 0.36, 4.4), (0, yf - 0.06, z), vitre, parent=T)
        boite(f'tour_fen_m{k}', (0.16, 0.42, 4.4), (0, yf - 0.08, z), trim, parent=T); boite(f'tour_fen_t{k}', (2.2, 0.42, 0.16), (0, yf - 0.08, z + 0.3), trim, parent=T)
        boite(f'tour_fen_app{k}', (3.6, 0.8, 0.35), (0, yf - 0.3, z - 2.75), trim, parent=T, biseau=0.05)
    boite('tour_plaque', (9.6, 0.2, 2.1), (0, yf + 0.22, z1 + 3.0), trim, parent=T, biseau=0.06)
    J.lettres('tour_nom', 'BRUMEVILLE', 1.12, (0, yf + 0.06, z1 + 3.0), T, ep=0.08)
    import lieux as X
    X.horloge('tour_horloge', T, 0.0, yf + 0.2, z1 + 9.6, r=3.3)
    # balcon : garde-corps à balustres, puis la lanterne géante
    zb = z2 + 1.4; Lb = L + 2.2
    for k in range(4):
        a = k * math.pi / 2; c, s = math.cos(a), math.sin(a)
        boite(f'tour_rampe{k}', (Lb, 0.35, 0.3), (-s * (Lb / 2 - 0.2), c * (Lb / 2 - 0.2), zb + 2.0), laiton, rot=(0, 0, a), parent=T)
        for j in range(7):
            u = -Lb / 2 + 0.4 + j * (Lb - 0.8) / 6
            boite(f'tour_bal{k}{j}', (0.32, 0.32, 1.9), (c * u - s * (Lb / 2 - 0.2), s * u + c * (Lb / 2 - 0.2), zb + 0.95), trim, parent=T)
    boite('tour_pied_lanterne', (6.0, 6.0, 1.2), (0, 0, zb + 0.6), socle, parent=T, biseau=0.12)
    lan = X.lanterne_posee('grande_lanterne', (x, y, zb + 1.2), 1.0, 8.6)
    lan['lum'].shadow_soft_size = 2.0
    GRANDE['lan'] = lan
    # au pied de la tour : buis, bancs, réverbères
    for sx in (-1, 1):
        A.pot_buis(f'tour_buis{sx}', (x + sx * 4.2, y + L / 2 + 1.8, 0.2), 1.0)
        J.banc(f'tour_banc{sx}', x + sx * 5.6 * M, y + 1.5 * M, cap=-90 * sx)
        J.reverbere(f'tour_lamp{sx}', x + sx * 3.3 * M, y + 4.6 * M)
    return T


def habiller_rue():
    """Ce qui fait vivre la Grand-Rue : réverbères, ballons, fanions et guirlandes d'un côté à l'autre, arbres en bac, bancs, vélos,
    terrasse de café, buis aux portes, ardoises des boutiques, pigeons, feuilles d'automne."""
    import lieux as X
    y0 = YS - 7.1 * M
    for k in range(6):  # réverbères en quinconce
        s = -1 if k % 2 == 0 else 1; y = y0 - 2.5 * M - k * 8.8 * M
        J.reverbere(f'rue_lamp{k}', s * (LR - 0.9 * M), y)
        if k in (0, 3): A.ballons(f'rue_ballons{k}', (s * (LR - 0.9 * M) - s * 0.25, y, 7.4), graine=k + 2, couleurs=('#e2574c', '#f2c230', '#3f8fc4') if k == 0 else ('#57a773', '#e58cb0', '#f2c230'))
    for k in range(8):  # fanions et guirlandes lumineuses d'une façade à l'autre, de plus en plus loin
        y = YS - 2.0 * M - k * 7.6 * M; z = 23.0 + (k % 2) * 3.5
        A.fanions(f'rue_fan{k}', (-LR + 0.4, y, z + 1.0), (LR - 0.4, y - 1.6 * M, z), fleche=3.4, n=17, larg=1.5, haut=1.9)
        A.guirlande_lumineuse(f'rue_guir{k}', (-LR + 0.4, y - 4.4 * M, z - 5.5), (LR - 0.4, y - 3.4 * M, z - 4.5), fleche=2.4, n=13, r=0.24)
    for k, (s, y) in enumerate(((1, -39.0), (-1, -50.5), (1, -62.0), (-1, -73.0), (1, -84.0))):
        X.arbre_rond(f'rue_arbre{k}', s * (LR - 1.25 * M), y * M, h=4.3 * M, rnd=random.Random(50 + k))
    J.banc('rue_banc1', -(LR - 0.75 * M), -44.0 * M, cap=90); J.banc('rue_banc2', LR - 0.75 * M, -56.0 * M, cap=-90); J.banc('rue_banc3', -(LR - 0.75 * M), -79.0 * M, cap=90)
    P.velo('rue_velo1', LR - 0.55 * M, -45.5 * M, cap=4, couleur='#d8453a'); P.velo('rue_velo2', -(LR - 0.55 * M), -66.0 * M, cap=184, couleur='#3f8fc4')
    for k, y in enumerate((-51.0, -53.2)): P.table_cafe(f'rue_table{k}', LR - 1.1 * M, y * M)
    for k, (s, y) in enumerate(((-1, -37.5), (-1, -40.6), (1, -47.6), (1, -58.5), (-1, -57.0), (-1, -61.0), (1, -70.0), (1, -76.5), (-1, -84.0))):
        A.pot_buis(f'rue_buis{k}', (s * (LR - 0.42 * M), y * M, 0.2), 0.8, boules=1 + k % 2)
    A.ardoise('rue_ardoise1', (-(LR - 1.0 * M), -47.0 * M, 0.2), 118, [('PAIN', 96, '#fff8e0'), ('CHAUD', 96, '#ffd76a'), ('dès 7 h', 54, '#fff8e0')])
    A.ardoise('rue_ardoise2', (LR - 1.0 * M, -66.5 * M, 0.2), -116, [('LANTERNES', 68, '#ffd76a'), ('À RÉPARER', 64, '#fff8e0'), ('ICI', 84, '#fff8e0')])
    for k, (x, y, c) in enumerate(((-2.2, -36.0, 40), (-3.0, -36.8, 300), (5.5, -59.0, 200), (-7.0, -71.0, 120), (3.0, -88.0, 20))): A.pigeon(f'rue_pigeon{k}', (x, y * M, 0.22), c, 0.95)
    A.feuilles_sol('feuilles_rue', (-LR + 1.0, Y_FIN, LR - 1.0, YS), n=170, graine=9); A.feuilles_sol('feuilles_tour', (-12 * M, -105 * M, 12 * M, Y_FIN), n=60, graine=13)
    # aux deux coins de la place, à l'entrée de la rue : un arbre et un réverbère (ils habillent aussi le mur de côté des immeubles d'angle)
    for s in (-1, 1):
        X.arbre_rond(f'coin_arbre{s}', s * (LR + 2.4 * M), YS + 2.6 * M, h=4.8 * M, rnd=random.Random(70 + s))
        J.reverbere(f'coin_lamp{s}', s * (LR - 0.8 * M), YS - 1.2 * M)
        A.pot_buis(f'coin_buis{s}', (s * (LR - 0.45 * M), YS - 4.4 * M, 0.2), 0.9)


def rue_sud(fond=True):
    """La Grand-Rue et la placette de la tour (pavés, façades si fond, tour, mobilier)."""
    J.paves('paves_rue', -LR - 0.3, Y_FIN, LR + 0.3, YS - 1.0, rnd=random.Random(15))
    J.paves('paves_tour', -13.5 * M, -106 * M, 13.5 * M, Y_FIN, rnd=random.Random(16), cercle=(0, Y_TOUR, 3.2 * M))
    if fond: facades_rue()
    grande_lanterne(); habiller_rue()
