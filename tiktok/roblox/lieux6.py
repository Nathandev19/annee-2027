# Lieux et accessoires de l'épisode 10 « Si tu mens » : la salle des fêtes (scène, rideaux, rangées de chaises), sa façade et son couloir, la fête foraine et
# sa grande roue ; gâteau entamé, chat (qui fait non), roses, tickets, micro, projecteur, avis de recherche, pigeon avec sa valise, chocolat sur la bouche.
# Unités : studs. Salle : la scène est vers +Y (dessus à z = ZS, bord à y = BORD), le public assis regarde +Y.
import bpy, math, random
from paris import mat, hexc, boite, cylindre, M
import paris as P, jouet as J, accessoires as A, lieux2 as X2, look as K
from accessoires import _vide, _sphere, _mat_im, _police, _maillage

ZS, BORD = 3.0, 4.0
SX = (-13.4, -8.9, -4.4, 4.4, 8.9, 13.4)          # sièges d'une rangée (allée centrale au milieu)
SY = tuple(-5.5 - 4.7 * k for k in range(7))      # rangées, de la scène vers le fond
K.LOOKS['interieur_spectacle'] = dict(sun=(0.0, 40, 35, '#ffffff', 4.0), ciel=('#33407e', '#4a4484'), ambiant=0.75, sat=1.24, contraste=0.07, bloom=0.6, brume=('#0f2029', 0.0), teinte=(1.0, 1.0, 1.03))
FOIRE = {}


def _sans_ombre(*prefixes):
    for o in bpy.context.scene.collection.objects:
        if o.name.startswith(prefixes): o.visible_shadow = False


def _spot(nom, pos, vise, e, angle, couleur='#fff1d6', ombre=True):
    from mathutils import Vector
    l = bpy.data.lights.new(nom, 'SPOT'); l.energy = e; l.color = hexc(couleur); l.spot_size = math.radians(angle); l.spot_blend = 0.35; l.shadow_soft_size = 0.4; l.use_shadow = ombre
    o = bpy.data.objects.new(nom, l); bpy.context.scene.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); return o


def _rideau(nom, x0, x1, y, z0, z1, m, plis=0.9, prof=0.45):
    """Rideau à plis (une seule nappe ondulée), face vers -Y."""
    n = max(8, int(abs(x1 - x0) / plis * 8)); v = []
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n; yy = y + prof * math.sin(k * 2 * math.pi / 8); v += [(x, yy, z0), (x, yy, z1)]
    o = _maillage(nom, v, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n)], m, lisse=True); return o


def _chaise(rouge, bois):
    """Une chaise de spectacle (repère : centre de l'assise au sol, dossier vers -Y) en un seul maillage partagé par toutes."""
    av = {o.name for o in bpy.context.scene.collection.objects}
    boite('ch_as', (3.5, 2.6, 0.5), (0, 0.55, 1.28), rouge, biseau=0.18); boite('ch_dos', (3.5, 0.5, 3.0), (0, -0.95, 2.9), rouge, biseau=0.2); boite('ch_cad', (3.75, 0.3, 3.2), (0, -1.25, 2.85), bois, biseau=0.1)
    for s in (-1, 1): boite(f'ch_p{s}', (0.3, 2.4, 1.1), (s * 1.6, 0.4, 0.55), bois, biseau=0.06)
    col = bpy.data.collections.new('chaise')
    for o in list(bpy.context.scene.collection.objects):
        if o.name not in av: bpy.context.scene.collection.objects.unlink(o); col.objects.link(o)
    return col


def spectacle():
    from importer import mat_tissu
    import lieux as X
    rnd = random.Random(7); LX, Y0, Y1, H = 18.0, -42.0, 18.0, 19.0
    X.plancher('sp_sol', -LX, Y0, LX, BORD, rnd, palette=('#8a5a3a', '#7f5236', '#93613e', '#9a6843'))
    boite('sp_tapis', (4.0, 44, 0.08), (0, -18.5, 0.16), mat('tapis_rouge', hexc('#b5473a'), 0.95, grain=0.08, noise_scale=6), biseau=0.03)
    mur = mat('sp_mur', hexc('#4f6fa8'), 0.85); bande = mat('sp_bande', hexc('#6f8fc4'), 0.85); creme = mat('cl_creme', hexc('#fbf4e2'), 0.55); bas = mat('sp_bas', hexc('#8a4a3a'), 0.6); or_ = mat('sp_or', hexc('#e0ad45'), 0.35, 0.6)
    for nm, lg, pos, cap in (('sp_mg', Y1 - Y0, (-LX, (Y0 + Y1) / 2, 0), 90), ('sp_md', Y1 - Y0, (LX, (Y0 + Y1) / 2, 0), -90), ('sp_mf', 2 * LX, (0, Y0, 0), 180)):
        R = _vide(nm, pos, cap); boite(nm + 'm', (lg, 0.3, H), (0, 0.15, H / 2), mur, parent=R); boite(nm + 's', (lg, 0.2, 4.0), (0, -0.1, 2.0), bas, parent=R); boite(nm + 'c', (lg, 0.35, 0.3), (0, -0.15, 4.1), or_, parent=R, biseau=0.06)
        for k in range(int(lg / 4)): boite(f'{nm}b{k}', (1.0, 0.04, H - 4.4), (-lg / 2 + 2 + k * 4, -0.01, 4.3 + (H - 4.4) / 2), bande, parent=R)
        for k in range(int(lg / 9)):   # appliques dorées
            x = -lg / 2 + 5 + k * 9.0; _sphere(f'{nm}ap{k}', 0.55, (x, -0.7, 9.4), mat('sp_globe', hexc('#fff0c8'), 0.4, emission=(hexc('#ffd48a'), 3.2)), parent=R, seg=14); cylindre(f'{nm}aq{k}', 0.3, 0.6, (x, -0.5, 8.6), or_, 12, r2=0.5, parent=R)
    boite('sp_plaf', (2 * LX, Y1 - Y0, 0.3), (0, (Y0 + Y1) / 2, H + 0.15), mat('sp_plafond', hexc('#3a4a7c'), 0.9))
    # porte de sortie au fond, face à la scène
    boite('sp_porte', (6.4, 0.3, 9.0), (0, Y0 + 0.5, 4.5), mat('sp_pb', hexc('#8a5a34'), 0.5, grain=0.08, noise_scale=1.5), biseau=0.05); boite('sp_portej', (0.12, 0.34, 9.0), (0, Y0 + 0.52, 4.5), or_)
    im, _ = A._im_texte([('SORTIE', 150, '#ffffff')], (700, 240), '#1f8f4f'); A.affiche('sp_sortie', im, (0, Y0 + 0.75, 10.6), cap=0, larg=3.6, emission=0.9)
    # scène : plateau, lames, nez doré, marches, rampe lumineuse
    X.plancher('sp_scene', -LX, BORD, LX, Y1, rnd, palette=('#c99a66', '#bd8d5a', '#d2a572', '#c4945f'))
    for o in bpy.context.scene.collection.objects:
        if o.name.startswith('sp_scene'): o.location.z += ZS - 0.16
    boite('sp_face', (2 * LX, 0.4, ZS - 0.1), (0, BORD + 0.2, (ZS - 0.1) / 2), mat('sp_facem', hexc('#7a2f38'), 0.6)); boite('sp_nez', (2 * LX, 0.7, 0.34), (0, BORD + 0.15, ZS - 0.14), or_, biseau=0.08)
    for k in range(9): _sphere(f'sp_ramp{k}', 0.26, (-14 + 3.5 * k, BORD - 0.12, ZS - 0.75), mat('sp_ampoule', hexc('#fff0c8'), 0.4, emission=(hexc('#ffd48a'), 5.0)), seg=10)
    for k in range(3): boite(f'sp_marche{k}', (4.2, 1.1, ZS * (k + 1) / 4), (11.0, BORD - 0.55 - 1.1 * (2 - k), ZS * (k + 1) / 8), mat('sp_march', hexc('#a87850'), 0.5), biseau=0.06)
    # rideaux : rouges sur les côtés et en frise, fond bleu nuit à étoiles
    rg = mat_tissu('sp_rouge', hexc('#c4262e'), grain=0.04); nu = mat_tissu('sp_nuit', hexc('#26386f'), grain=0.03)
    for s in (-1, 1): _rideau(f'sp_rid{s}', s * 18.0, s * 11.6, BORD + 2.6, ZS, H, rg, 1.1, 0.5); boite(f'sp_emb{s}', (6.6, 1.5, 0.5), (s * 14.8, BORD + 2.6, ZS + 5.4), or_, biseau=0.15)
    _rideau('sp_frise', -18, 18, BORD + 2.2, 14.6, H, rg, 1.1, 0.5); boite('sp_galon', (36, 0.3, 0.4), (0, BORD + 1.6, 14.6), or_, biseau=0.06); _rideau('sp_fond', -18, 18, Y1 - 0.8, ZS, H, nu, 1.5, 0.35)
    et = mat('sp_etoile', hexc('#ffd23c'), 0.5, emission=(hexc('#ffc93c'), 0.9))
    for k in range(20):
        x, z, r = rnd.uniform(-11.5, 11.5), rnd.uniform(5.5, 15.5), rnd.uniform(0.3, 0.62); pts = [(r * (1 if q % 2 == 0 else 0.42) * math.sin(q * math.pi / 5), 0, r * (1 if q % 2 == 0 else 0.42) * math.cos(q * math.pi / 5)) for q in range(10)]
        if 1.2 < x < 6.5 and z < 10.5: continue   # place de Tom fantôme : une étoile lui passerait à travers le visage
        o = _maillage(f'sp_et{k}', [(0, 0, 0)] + pts, [(0, q + 1, (q + 1) % 10 + 1) for q in range(10)], et); o.location = (x, Y1 - 1.5, z)
    A.fanions('sp_fan', (-11.5, BORD + 3.4, 16.2), (11.5, BORD + 3.4, 16.2), fleche=1.6, n=15, larg=1.2, haut=1.5)
    im, _ = A._im_texte([('SPECTACLE', 140, '#ffffff')], (1000, 230), '#c4262e'); A.affiche('sp_ban', im, (0, Y1 - 1.9, 12.6), cap=180, larg=9.0, emission=0.35)
    # chaises
    ch = _chaise(mat_tissu('sp_velours', hexc('#c8404a'), grain=0.05), mat('sp_chb', hexc('#5b3a24'), 0.5))
    for a, y in enumerate(SY):
        for b, x in enumerate(SX): o = bpy.data.objects.new(f'sp_ch{a}_{b}', None); bpy.context.scene.collection.objects.link(o); o.instance_type = 'COLLECTION'; o.instance_collection = ch; o.location = (x, y, 0.1)
    # lumières : deux poursuites sur la scène, nappe chaude sur le plateau, nappes douces sur la salle
    _spot('sp_sp1', (-9, -12, 18), (0, 8, 4), 9000, 42); _spot('sp_sp2', (9, -12, 18), (0, 8, 4), 7000, 42, '#ffd9c0', False)
    X2._aire('sp_n1', (0, 9, 17.5), 2200, 12.0, couleur='#ffe9cc'); X2._aire('sp_n2', (0, -10, 18), 3600, 16.0, couleur='#ffe2c0'); X2._aire('sp_n3', (0, -30, 18), 3400, 16.0, couleur='#ffe2c0')
    X2._aire('sp_n4', (0, 3, 13), 3600, 10.0, rot=(-62, 0, 0), couleur='#ffe6cc'); X2._aire('sp_n5', (0, -16, 14), 2000, 10.0, rot=(62, 0, 0), couleur='#fff0dc')   # de la scène vers le public, et du public vers la scène
    _sans_ombre('sp_m', 'sp_plaf', 'sp_frise', 'sp_galon')


def facade_salle():
    """Façade de la salle des fêtes : fenêtre basse grande ouverte à gauche (x = -6), massif de fleurs dessous, double porte ouverte à droite (x = 8)."""
    rnd = random.Random(14); W, H1 = 40.0, 13.0; J.paves('fs_paves', -30, -28, 30, -4.2, rnd=random.Random(15), palette=['#cfd6de', '#c2cbd6', '#dbe1e7', '#b6c1ce', '#d5dade']); boite('fs_trott', (60, 1.6, 0.5), (0, -3.6, 0.1), mat('trottoir_pierre', hexc('#e0d3b8'), 0.8, grain=0.03), biseau=0.06)
    boite('fs_herbe', (60, 3.0, 0.4), (0, -1.5, 0.1), mat('fs_herbe', hexc('#5fa84a'), 0.95, grain=0.15, noise_scale=3))
    fen, por = (10.4, 2.5, 17.6, 9.3, False), (24.4, 0.0, 31.6, 9.6, False)
    R = J.mur_blocs('fs_mur', W, H1, [fen, por], couleur='#f3dfc0', pos=(-W / 2, 0, 0), rnd=random.Random(16), fond='#cdb98f'); creme = mat('trim_creme', hexc('#f8f1e1'), 0.6); bleu = mat('fs_volet', hexc('#2f6b8f'), 0.45)
    for x0, z0, x1, z1, _ in (fen, por):
        for x in (x0 - 0.3, x1 + 0.3): boite(f'fs_j{x:.1f}', (0.6, 0.9, z1 - z0), (x, -0.2, (z0 + z1) / 2), creme, parent=R, biseau=0.07)
        boite(f'fs_l{x0:.1f}', (x1 - x0 + 1.6, 1.0, 0.7), ((x0 + x1) / 2, -0.2, z1 + 0.35), creme, parent=R, biseau=0.08)
    boite('fs_appui', (8.6, 1.3, 0.4), (14.0, -0.35, 2.4), creme, parent=R, biseau=0.08)
    for s in (-1, 1):   # volets de la fenêtre et battants de la porte, ouverts
        boite(f'fs_v{s}', (3.2, 0.25, 6.6), (14.0 + s * 5.5, -0.5, 5.9), bleu, parent=R, biseau=0.05); boite(f'fs_b{s}', (0.3, 3.4, 9.4), (28.0 + s * 3.5, -1.9, 4.8), bleu, parent=R, biseau=0.05)
    boite('fs_toit', (W + 1, 2.0, 0.9), (W / 2, -0.4, H1 + 0.4), creme, parent=R, biseau=0.1)
    J.auvent('fs_auvent', R, 3.0, W - 3.0, 12.4, prof=1.6, couleur='#c4262e', texte='SALLE DES FÊTES', bandeau=1.7, y=-0.3)
    # intérieur visible : mur chaud, carrelage
    boite('fs_fond', (W, 0.3, H1), (0, 11, H1 / 2), mat('fs_int', hexc('#ffe0a0'), 0.8, emission=(hexc('#ffd48a'), 0.5))); boite('fs_intsol', (W, 11, 0.3), (0, 5.6, 0.1), mat('fs_ints', hexc('#b98856'), 0.5)); boite('fs_rid', (36, 0.3, 4.0), (0, 10.7, 2.0), mat('sp_bas', hexc('#8a4a3a'), 0.6))
    boite('fs_ip', (W, 11, 0.3), (0, 5.6, H1), mat('cl_plafond', hexc('#f7f2e6'), 0.9)); X2._aire('fs_n', (0, 6, 12), 1800, 8.0, couleur='#ffdba6')
    # massif : buissons et fleurs, avec un creux là où Lou atterrit
    vert = mat('fs_buis', hexc('#3f8a3c'), 0.9, grain=0.15, noise_scale=3); cs = ('#f2c230', '#e2574c', '#f08ab0', '#ffffff')
    for k in range(13):
        x = -15.5 + k * 1.75; z = 1.05 if -9.2 < x < -2.6 else 1.55; _sphere(f'fs_bu{k}', 1.25, (x, -1.7 + rnd.uniform(-0.2, 0.2), z * 0.55), vert, (1, 0.9, z * 0.72), seg=24)
        for q in range(4): a = rnd.uniform(0, 6.28); _sphere(f'fs_fl{k}{q}', 0.2, (x + 0.8 * math.cos(a), -2.5 - 0.2 * q / 3, z * (0.5 + 0.25 * q)), mat('fleur_' + cs[(k + q) % 4], hexc(cs[(k + q) % 4]), 0.6), seg=8)
    for s, x in ((-1, -18.2), (1, 1.5)): J.lampe_murale(f'fs_lampe{s}', R, 20 + x, 8.4, y=-0.3, allumee=0.3, taille=1.2)
    J.reverbere('fs_rev', 14.5, -5.4); P.facade('fs_vg', -20 - 4.3 * M, 0.2, 8.4 * M, etages=3, couleur='#8fb8d8', rnd=random.Random(31), boutique=True, store=('#c0392b', '#f3ece0')); P.facade('fs_vd', 20 + 4.3 * M, 0.2, 8.4 * M, etages=3, couleur='#e8b55a', rnd=random.Random(32), boutique=True, store=('#2e6f8e', '#f3ece0'))


def couloir():
    """Couloir de la salle des fêtes : mur du fond à y = 7, porte des toilettes ouverte à x = 5, affiches du spectacle, banc."""
    import lieux as X
    rnd = random.Random(8); LX, Y0, Y1, H = 15.0, -16.0, 7.0, 12.0; X.plancher('co_sol', -LX, Y0, LX, Y1, rnd); mur = mat('co_mur', hexc('#f2c879'), 0.85); bas = mat('co_bas', hexc('#3f8f8a'), 0.6); creme = mat('cl_creme', hexc('#fbf4e2'), 0.55)
    for nm, lg, pos, cap in (('co_mg', Y1 - Y0, (-LX, (Y0 + Y1) / 2, 0), 90), ('co_md', Y1 - Y0, (LX, (Y0 + Y1) / 2, 0), -90)):
        R = _vide(nm, pos, cap); boite(nm + 'm', (lg, 0.2, H), (0, 0.1, H / 2), mur, parent=R); boite(nm + 's', (lg, 0.2, 3.6), (0, -0.05, 1.8), bas, parent=R); boite(nm + 'c', (lg, 0.3, 0.25), (0, -0.1, 3.7), creme, parent=R, biseau=0.05)
    for x0, x1 in ((-LX, 2.4), (7.6, LX)):   # mur du fond en deux morceaux, autour de la porte
        xm, lg = (x0 + x1) / 2, x1 - x0; boite(f'co_mf{x0:.0f}', (lg, 0.2, H), (xm, Y1 + 0.1, H / 2), mur); boite(f'co_ms{x0:.0f}', (lg, 0.2, 3.6), (xm, Y1 - 0.05, 1.8), bas); boite(f'co_mc{x0:.0f}', (lg, 0.3, 0.25), (xm, Y1 - 0.1, 3.7), creme, biseau=0.05)
    boite('co_mh', (5.2, 0.2, H - 8.6), (5.0, Y1 + 0.1, 8.6 + (H - 8.6) / 2), mur); boite('co_mplaf', (2 * LX, Y1 - Y0, 0.3), (0, (Y0 + Y1) / 2, H + 0.15), mat('cl_plafond', hexc('#f7f2e6'), 0.9))
    for x in (2.2, 7.8): boite(f'co_j{x}', (0.5, 0.6, 8.6), (x, Y1 - 0.1, 4.3), creme, biseau=0.06)
    boite('co_l', (6.4, 0.6, 0.5), (5, Y1 - 0.1, 8.8), creme, biseau=0.06); V = _vide('co_V', (7.5, Y1 - 0.2, 0), 100); boite('co_porte', (5.0, 0.3, 8.5), (-2.5, 0, 4.3), mat('co_pb', hexc('#2f6b8f'), 0.45), parent=V, biseau=0.05)
    im, _ = A._im_texte([('WC', 330, '#ffffff')], (620, 420), '#1f5fa8'); A.affiche('co_wc', im, (5.0, Y1 - 0.35, 10.3), cap=180, larg=3.0, emission=0.5)
    carr = mat('co_carr', hexc('#dff1f6'), 0.3, emission=(hexc('#dff1f6'), 0.35)); boite('co_wf', (5.4, 0.2, 9), (5, Y1 + 5, 4.5), carr); blanc = mat('bol_blanc', hexc('#ffffff'), 0.3)
    for x in (2.3, 7.7): boite(f'co_wm{x}', (0.2, 5, 9), (x, Y1 + 2.6, 4.5), carr)
    boite('co_ws', (5.4, 5, 0.2), (5, Y1 + 2.6, 0.1), carr); cylindre('co_cuv', 0.7, 1.7, (4.8, Y1 + 3.2, 1.0), blanc, 20, r2=1.1); boite('co_res', (2.2, 0.8, 2.0), (4.8, Y1 + 4.4, 2.9), blanc, biseau=0.15)
    for k, x in enumerate((-9.5, -2.6)):
        im, _ = A._im_texte([('SPECTACLE', 92, '#ffd23c'), ('VENDREDI', 84, '#ffffff'), ('18 H', 130, '#ffffff')], (600, 760), ('#c4262e', '#34507f')[k]); A.affiche(f'co_af{k}', im, (x, Y1 - 0.2, 7.0), cap=180, larg=3.0, cadre='#8a5a34')
    J.banc('co_banc', -6.0, Y1 - 2.0); A.pot_buis('co_pl', (-12.6, 5.0, 0.1), 1.2); X2._aire('co_n1', (0, -4, 11.4), 2100, 9.0, couleur='#fff0d8'); X2._aire('co_n2', (-6, -11, 9), 1100, 5.0, rot=(48, 0, -20), couleur='#fff6ea', ombre=True); X2._aire('co_n3', (5, Y1 + 2.5, 8.5), 300, 3.0, couleur='#eafaff'); _sans_ombre('co_m')


# ------------------------------------------------------------------ fête foraine
CN = ('#e2574c', '#f2c230', '#3f8fc4', '#57a773', '#e58cb0', '#f08a4b', '#8e63c7', '#35b4c0')
def _nacelle(nom, coul, parent=None, t=1.0):
    """Nacelle de grande roue, ouverte devant (-Y) ; banquette à z = 1,5, x de -3,6 à 3,6 ; pendue par le haut (z = 9,4)."""
    R = _vide(nom, parent=parent); R.scale = (t, t, t); c = mat('nac_' + coul, hexc(coul), 0.4, spec=0.6); b = mat('nac_blanc', hexc('#fbf6ea'), 0.5); m = mat('nac_metal', hexc('#dfe6ee'), 0.3, 0.6)
    boite(nom + '_s', (8.8, 4.6, 0.4), (0, 0, 0.0), c, parent=R, biseau=0.1); boite(nom + '_d', (8.8, 0.4, 4.4), (0, 2.2, 2.2), c, parent=R, biseau=0.12); boite(nom + '_f', (8.8, 0.35, 1.5), (0, -2.3, 0.8), c, parent=R, biseau=0.12); boite(nom + '_b', (8.0, 2.2, 1.3), (0, 1.0, 0.8), b, parent=R, biseau=0.1)
    for s in (-1, 1): boite(f'{nom}_c{s}', (0.35, 4.6, 2.4), (s * 4.3, 0, 1.2), c, parent=R, biseau=0.1); cylindre(f'{nom}_t{s}', 0.14, 8.0, (s * 4.2, 1.9, 4.6), m, 10, parent=R); cylindre(f'{nom}_u{s}', 0.14, 8.0, (s * 4.2, -2.0, 4.6), m, 10, parent=R)
    boite(nom + '_toit', (9.8, 5.6, 0.4), (0, 0, 8.6), c, parent=R, biseau=0.15); boite(nom + '_toit2', (7.0, 3.8, 0.5), (0, 0, 9.0), b, parent=R, biseau=0.2)
    return R


def foire():
    """Fête foraine : pavés, grande roue à y = 34 (rayon 20, centre à z = 26), stands rayés de chaque côté, guirlandes et fanions."""
    rnd = random.Random(17); J.paves('fo_paves', -32, -26, 32, 22, rnd=random.Random(18), palette=['#cfd6de', '#c2cbd6', '#dbe1e7', '#b6c1ce', '#d5dade']); boite('fo_herbe', (260, 160, 0.2), (0, 90, -0.05), mat('fs_herbe', hexc('#5fa84a'), 0.95, grain=0.15, noise_scale=3))
    RR, CZ, CY = 20.0, 26.0, 34.0; bl = mat('roue_blanc', hexc('#fbf6ea'), 0.4, spec=0.5); rg = mat('roue_rouge', hexc('#e2574c'), 0.4); am = mat('roue_amp', hexc('#fff0c8'), 0.4, emission=(hexc('#ffd48a'), 5.0)); V = _vide('fo_roue', (0, CY, CZ))
    for y in (-2.9, 2.9):
        for r, e in ((RR, 0.34), (RR * 0.55, 0.22)):
            bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=e, major_segments=64, minor_segments=8, location=(0, y, 0), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.name = f'fo_t{y}{r:.0f}'; o.data.materials.append(rg if r == RR else bl); o.parent = V
        for k in range(8): a = k * math.pi / 8; boite(f'fo_r{y}{k}', (2 * RR, 0.25, 0.3), (0, y, 0), bl, rot=(0, a, 0), parent=V)
        for k in range(32): a = k * math.pi / 16; _sphere(f'fo_a{y}{k}', 0.3, (RR * math.sin(a), y - 0.35, RR * math.cos(a)), am, parent=V, seg=8)
        for s in (-1, 1):
            L = math.hypot(13.0, CZ); o = boite(f'fo_pied{y}{s}', (1.1, 0.9, L), (s * 6.5, CY + y * 1.35, CZ / 2), bl, rot=(0, -s * math.atan2(13.0, CZ), 0), biseau=0.12)
    cylindre('fo_axe', 1.5, 9.0, (0, CY, CZ), rg, 24, rot=(math.radians(90), 0, 0)); N = []
    for k in range(8): n = _nacelle(f'fo_nac{k}', CN[k], t=0.72); N.append(n)
    FOIRE.update(roue=V, nacelles=N, R=RR, c=(CY, CZ)); tourner(0.0)
    # stands rayés, mât à guirlandes, arbres, ballons
    for k, (x, y, cap, c, tx) in enumerate(((-17, 4, 62, '#c4262e', 'BARBE À PAPA'), (17, 4, -62, '#2f6b8f', 'TICKETS'), (-20, 17, 75, '#f2a93b', 'PÊCHE'), (20, 17, -75, '#57a773', 'GAUFRES'))):
        R = _vide(f'fo_st{k}', (x, y, 0), cap + 0); b = mat('cl_bois_clair', hexc('#d9b27a'), 0.4); boite(f'fo_st{k}c', (9, 1.6, 3.4), (0, 0, 1.8), mat('toile_' + c, hexc(c), 0.8), parent=R, biseau=0.1); boite(f'fo_st{k}p', (9.6, 2.2, 0.3), (0, 0, 3.6), b, parent=R, biseau=0.06)
        boite(f'fo_st{k}f', (9, 0.3, 9.5), (0, 4, 4.8), mat('fo_toile', hexc('#fff3da'), 0.8), parent=R)
        for s in (-1, 1): cylindre(f'fo_st{k}m{s}', 0.16, 9.6, (s * 4.4, -0.4, 4.8), bl, 10, parent=R)
        J.auvent(f'fo_st{k}a', R, -5, 5, 10.4, prof=3.0, couleur=c, texte=tx, bandeau=1.3, y=1.6)
    for k in range(4): A.fanions(f'fo_fan{k}', (-15, -4 + 7 * k, 13.5), (15, -4 + 7 * k, 13.5), fleche=2.0, n=18, larg=1.1, haut=1.4); A.guirlande_lumineuse(f'fo_gu{k}', (-15, -1 + 7 * k, 14.5), (15, -1 + 7 * k, 14.5), fleche=1.8, n=16, r=0.22)
    import lieux as X
    for k, (x, y) in enumerate(((-28, 30), (28, 30), (-36, 48), (36, 48), (-20, 56), (20, 56))): X.arbre_rond(f'fo_arb{k}', x, y, h=5.6 * M, rnd=random.Random(40 + k), bac=False)
    A.ballons('fo_bal', (-11.5, 0.5, 0.2), h=8.0)


def tourner(a):
    """Tourne la grande roue (degrés) ; les nacelles restent droites."""
    if not FOIRE: return
    FOIRE['roue'].rotation_euler = (0, math.radians(a), 0); CY, CZ = FOIRE['c']
    for k, n in enumerate(FOIRE['nacelles']): t = math.radians(a + 45 * k); n.location = (FOIRE['R'] * math.sin(t), CY, CZ + FOIRE['R'] * math.cos(t) - 9.4 * 0.72)


CONSTRUIRE = {'spectacle': spectacle, 'facade_salle': facade_salle, 'couloir': couloir, 'foire': foire}


# ------------------------------------------------------------------ objets tenus (main droite)
def _rose(nom, parent, pos, rot=(0, 0, 0), t=1.0, tige=1.7):
    R = _vide(nom, pos, parent=parent); R.rotation_euler = tuple(math.radians(a) for a in rot); R.scale = (t, t, t); r = mat('rose_r', hexc('#d81f3c'), 0.55); f = mat('rose_f', hexc('#a8142c'), 0.6); v = mat('rose_v', hexc('#3f8a3c'), 0.7)
    cylindre(nom + '_t', 0.05, tige, (0, 0, -tige / 2), v, 6, parent=R); _sphere(nom + '_a', 0.26, (0, 0, 0.05), r, (1, 1, 0.9), R, 10); _sphere(nom + '_b', 0.17, (0, 0, 0.2), f, (1, 1, 0.8), R, 8); return R
def _bouquet(nom, parent, t=1.0):
    """Bouquet de roses dans un cornet de papier : tiges vers -Z, fleurs vers +Z."""
    R = _vide(nom, parent=parent); R.scale = (t, t, t); cylindre(nom + '_c', 0.22, 1.9, (0, 0, -0.4), mat('cornet', hexc('#fff3da'), 0.7), 20, r2=1.0, parent=R); cylindre(nom + '_r', 0.34, 0.24, (0, 0, -0.95), mat('ruban_or', hexc('#f2c230'), 0.5), 18, r2=0.42, parent=R)
    for k in range(19):
        q = 0 if k == 0 else 1 if k < 7 else 2; a = k * 2.4 if q else 0; r = (0, 0.5, 0.98)[q]; _rose(f'{nom}_f{k}', R, (r * math.cos(a), r * math.sin(a), (1.1, 0.92, 0.66)[q]), (0, 0, 0), 1.35, 0.45)
    return R
def roses(Pj, q):   # bras à l'horizontale devant (x = 70 à 90) : le bouquet est droit
    R = _vide(f"{Pj['nom']}_{q}", (0, 0, -1.15), parent=Pj['parts']['Right Arm']); R.rotation_euler = (math.radians(-78), 0, 0); b = _bouquet(R.name + 'b', R, 1.0); b.location = (-0.15, 0.1, 0.55); return R
def _im_ticket():
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (900, 460), '#f2c230'); d = ImageDraw.Draw(im); d.rounded_rectangle((24, 24, 876, 436), 30, outline='#c4262e', width=14)
    d.text((450, 145), 'GRANDE', font=_police(138), fill='#c4262e', anchor='mm'); d.text((450, 305), 'ROUE', font=_police(138), fill='#c4262e', anchor='mm'); return im
def tickets(Pj, q):   # bras levé (x = 130 à 150) : les deux tickets en éventail, face à celui qu'il regarde
    R = _vide(f"{Pj['nom']}_{q}", (0, 0, -1.3), parent=Pj['parts']['Right Arm']); R.rotation_euler = (math.radians(-140), 0, 0); m = _mat_im('ticket_im', _im_ticket(), 0.3)
    for k, a in enumerate((-13, 13)): V = _vide(f'{R.name}_v{k}', (0, 0.1 - 0.06 * k, 0), parent=R); V.rotation_euler = (0, math.radians(a), math.radians(180)); boite(f'{R.name}_t{k}', (2.5, 0.04, 1.28), (0, 0, 1.0 + 0.15 * k), m, parent=V)
    return R
def _micro(nom, parent, pos=(0, 0, 0)):
    R = _vide(nom, pos, parent=parent); n = mat('mic_noir', hexc('#22242c'), 0.4); cylindre(nom + '_m', 0.13, 1.1, (0, 0, 0), n, 14, r2=0.19, parent=R); _sphere(nom + '_b', 0.32, (0, 0, 0.72), mat('mic_acier', hexc('#c9d2dc'), 0.35, 0.8), parent=R, seg=14); cylindre(nom + '_a', 0.33, 0.1, (0, 0, 0.66), mat('mic_or', hexc('#e0ad45'), 0.3, 0.8), 16, parent=R); return R
def micro(Pj, q):   # main devant la bouche (bras x = 110, z = 40) : micro droit
    R = _vide(f"{Pj['nom']}_{q}", (0, 0, -1.1), parent=Pj['parts']['Right Arm']); R.rotation_euler = (math.radians(-100), 0, 0); _micro(R.name + 'm', R, (0, 0, 0.45)); return R
def copie(Pj, q):   # devoir à la main : une feuille notée
    R = _vide(f"{Pj['nom']}_{q}", (0, 0, -1.2), parent=Pj['parts']['Right Arm']); R.rotation_euler = (math.radians(-80), 0, 0)
    im, _ = A._im_texte([('DEVOIR', 110, '#2a2a33'), ('TOM ?', 150, '#d8382c')], (600, 760), '#fffdf6'); boite(R.name + 'f', (1.7, 0.04, 2.1), (0, 0.2, 0.9), _mat_im('copie_im', im, 0.3), parent=R); return R
OBJETS = {'roses': roses, 'tickets': tickets, 'micro': micro, 'copie': copie}


def chocolat(Pj):
    """Moustache et taches de chocolat autour de la bouche (repère de la tête)."""
    m = mat('choco', hexc('#4a2411'), 0.35, spec=0.6); L = []; rnd = random.Random(3)
    for k in range(15):   # barbouillé, pas une moustache : taches inégales, une joue plus sale que l'autre
        a = k * 2.4; q = rnd.uniform(0.75, 1.3); x, z = 0.27 * q * math.cos(a) + 0.03, -0.27 + 0.13 * q * math.sin(a); L.append(_sphere(f"{Pj['nom']}_choc{k}", rnd.uniform(0.05, 0.115), (x, 0.60 - 0.16 * x * x, z), m, (1, 0.35, 0.8), Pj['parts']['Head'], 8))
    for k, (x, z, q) in enumerate(((0.46, -0.1, 0.1), (0.4, -0.02, 0.06), (-0.42, -0.16, 0.07), (0.02, 0.0, 0.06), (0.2, -0.46, 0.08))): L.append(_sphere(f"{Pj['nom']}_chod{k}", q, (x, 0.60 - 0.16 * x * x, z), m, (1, 0.35, 1), Pj['parts']['Head'], 8))
    return L


# ------------------------------------------------------------------ accessoires de plan
def gateau(nom, pos, t=1.0, entame=True):
    """Gâteau au chocolat à étages, une grosse part en moins (ouverture vers -Y), sur son plat ; table ronde sous le plat si pos z > 1."""
    R = _vide(nom, pos); R.scale = (t, t, t); ch = mat('gat_choco', hexc('#5a2c16'), 0.4, spec=0.6); ro = mat('gat_rose', hexc('#f4a6c0'), 0.5); mie = mat('gat_mie', hexc('#f0cf8f'), 0.8, grain=0.1, noise_scale=6); cr = mat('bol_blanc', hexc('#ffffff'), 0.3)
    def part(n, r, z0, z1, m, a0, a1):
        N = 40; v = [(0, 0, z0), (0, 0, z1)]; f = []
        for k in range(N + 1): a = math.radians(a0 + (a1 - a0) * k / N); v += [(r * math.cos(a), r * math.sin(a), z0), (r * math.cos(a), r * math.sin(a), z1)]
        for k in range(N): i = 2 + 2 * k; f += [(i, i + 2, i + 3, i + 1), (1, i + 1, i + 3), (0, i + 2, i)]
        o = _maillage(n, v, f, m, R); q = _maillage(n + 'i', [(0, 0, z0), (0, 0, z1), v[2], v[3], v[-2], v[-1]], [(0, 2, 3, 1), (0, 1, 5, 4)], mie, R); return o
    a0, a1 = (-45, 225) if entame else (0, 360); cylindre(nom + '_plat', 2.3, 0.16, (0, 0, 0.08), cr, 40, r2=2.45, parent=R)
    part(nom + '_1', 1.95, 0.16, 1.15, ch, a0, a1); part(nom + '_c', 1.98, 1.12, 1.32, ro, a0, a1); part(nom + '_2', 1.35, 1.3, 2.15, ch, a0, a1); part(nom + '_c2', 1.38, 2.12, 2.32, ro, a0, a1)
    for k in range(8):
        a = math.radians(a0 + 14 + (a1 - a0 - 28) * k / 7); _sphere(f'{nom}_ce{k}', 0.2, (1.65 * math.cos(a), 1.65 * math.sin(a), 1.48), mat('cerise', hexc('#d81f2c'), 0.2, spec=0.9), parent=R, seg=10)
    return R
def table(nom, pos, r=3.0, h=3.0):
    R = _vide(nom, pos); n = mat('nappe', hexc('#fff3da'), 0.85); cylindre(nom + '_p', r, 0.22, (0, 0, h), n, 40, parent=R); cylindre(nom + '_b', r + 0.06, 0.9, (0, 0, h - 0.5), mat('nappe_r', hexc('#3f8fc4'), 0.85), 40, r2=r + 0.02, parent=R); cylindre(nom + '_t', 0.4, h, (0, 0, h / 2), mat('cl_bois', hexc('#8a5a34'), 0.5, grain=0.08, noise_scale=1.5), 16, parent=R); return R
def chat(nom, pos, cap=180, t=1.0, couleur='#e88a2e'):
    """Chat assis, regarde +Y local ; la tête est un repère à part (« non »: true = il secoue la tête). Renvoie (racine, tête)."""
    R = _vide(nom, pos, cap); R.scale = (t, t, t); m = mat('chat_' + couleur, hexc(couleur), 0.85, grain=0.08, noise_scale=5); b = mat('chat_blanc', hexc('#fff3e0'), 0.85); n = mat('pigeon_oeil', hexc('#16161a'), 0.3); r = mat('chat_rose', hexc('#f08a9a'), 0.6)
    _sphere(nom + '_co', 0.8, (0, -0.15, 0.85), m, (0.95, 1.0, 1.1), R, 32); _sphere(nom + '_ve', 0.5, (0, 0.4, 0.85), b, (0.95, 0.7, 1.2), R, 28)
    for s in (-1, 1): _sphere(f'{nom}_pa{s}', 0.24, (s * 0.32, 0.66, 0.2), b, (1, 1.3, 0.8), R, 12); _sphere(f'{nom}_cu{s}', 0.42, (s * 0.66, 0.0, 0.42), m, (0.8, 1.2, 1), R, 20)
    for k in range(7): a = k * 0.34; _sphere(f'{nom}_q{k}', 0.2, (0.9 + 0.35 * math.sin(a * 1.6), -0.7 + 0.1 * k, 0.3 + 0.28 * k), b if k > 5 else m, parent=R, seg=16)
    T = _vide(nom + '_tete', (0, 0.15, 1.95), parent=R); _sphere(nom + '_te', 0.78, (0, 0, 0.3), m, (1.12, 0.95, 0.95), T, 36); _sphere(nom + '_mu', 0.3, (0, 0.66, 0.12), b, (1.3, 0.7, 0.85), T, 24); _sphere(nom + '_ne', 0.09, (0, 0.9, 0.24), r, (1.3, 0.8, 0.8), T, 8)
    for s in (-1, 1):
        cylindre(f'{nom}_or{s}', 0.36, 0.72, (s * 0.52, 0, 1.05), m, 4, rot=(0, s * 0.28, 0), r2=0.02, parent=T); cylindre(f'{nom}_oi{s}', 0.22, 0.46, (s * 0.52, 0.16, 1.0), r, 4, rot=(0, s * 0.28, 0), r2=0.02, parent=T)
        _sphere(f'{nom}_y{s}', 0.24, (s * 0.34, 0.6, 0.42), mat('chat_oeil', hexc('#ffffff'), 0.3), (1, 0.6, 1.15), T, 24); _sphere(f'{nom}_p{s}', 0.13, (s * 0.32, 0.74, 0.42), n, (0.9, 0.6, 1.3), T, 10)
        for q in (-1, 0, 1): cylindre(f'{nom}_mo{s}{q}', 0.018, 0.75, (s * 0.68, 0.72, 0.13 + q * 0.09), n, 5, rot=(0, math.radians(90 + 9 * q * s), 0), parent=T)
    return R, T
def roses_sol(nom, pos, n=14, graine=2, dims=(2.6, 1.4)):
    """Roses éparpillées à plat."""
    R = _vide(nom, pos); rnd = random.Random(graine)
    for k in range(n): _rose(f'{nom}_{k}', R, (rnd.uniform(-1, 1) * dims[0], rnd.uniform(-1, 1) * dims[1], 0.2 + 0.12 * (k % 3)), (88, 0, rnd.uniform(0, 360)), 1.25)
    return R
def bouquet(nom, pos, t=1.0): R = _vide(nom, pos); _bouquet(nom + 'b', R, t); return R
def micro_pied(nom, pos, h=4.3):
    R = _vide(nom, pos); n = mat('mic_noir', hexc('#22242c'), 0.4); cylindre(nom + '_s', 0.75, 0.16, (0, 0, 0.08), n, 24, parent=R); cylindre(nom + '_t', 0.07, h - 0.4, (0, 0, (h - 0.4) / 2), mat('mic_acier', hexc('#c9d2dc'), 0.35, 0.8), 10, parent=R); m = _micro(nom + '_m', R, (0, 0, h - 0.3)); m.rotation_euler = (math.radians(28), 0, 0); return R
def projecteur(nom, pos, cap=0, t=1.0, allume=True):
    R = _vide(nom, pos, cap); R.scale = (t, t, t); n = mat('mic_noir', hexc('#22242c'), 0.4); V = _vide(nom + '_v', parent=R); V.rotation_euler = (math.radians(115), 0, 0)
    cylindre(nom + '_c', 0.9, 2.2, (0, 0, 0), n, 24, r2=0.75, parent=V); cylindre(nom + '_l', 0.84, 0.1, (0, 0, -1.1), mat('proj_verre', hexc('#fff0c8'), 0.3, emission=(hexc('#ffe2a0'), 7.0)) if allume else mat('proj_noir', hexc('#3a3a40'), 0.3), 24, parent=V)
    for s in (-1, 1): boite(f'{nom}_b{s}', (0.16, 0.3, 2.4), (s * 1.0, 0, 0.9), n, parent=R)
    boite(nom + '_h', (2.3, 0.3, 0.25), (0, 0, 2.1), n, parent=R); return R
def avis(nom, pos, cap=0, t=1.0):
    """Panneau « AVIS DE RECHERCHE » sur pied : silhouette ronde à haut-de-forme et « LE MAIRE »."""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (760, 1000), '#fff3da'); d = ImageDraw.Draw(im); d.rectangle((16, 16, 744, 984), outline='#8a5a34', width=12); d.text((380, 100), 'PERDU', font=_police(170), fill='#c4262e', anchor='mm'); d.text((380, 890), 'LE MAIRE', font=_police(130), fill='#2a2a33', anchor='mm')
    d.ellipse((210, 330, 550, 670), fill='#f0c39a'); d.rectangle((240, 225, 520, 370), fill='#2a2a33'); d.rectangle((180, 355, 580, 395), fill='#2a2a33'); d.ellipse((300, 455, 340, 505), fill='#2a2a33'); d.ellipse((420, 455, 460, 505), fill='#2a2a33'); d.chord((290, 530, 470, 610), 180, 360, fill='#8a8f98'); d.rounded_rectangle((170, 680, 590, 800), 40, fill='#34507f')
    R = _vide(nom, pos, cap); R.scale = (t, t, t); A.affiche(nom + '_a', im, (0, 0.2, 5.4), cap=0, larg=3.6, cadre='#8a5a34', emission=0.2).parent = R; cylindre(nom + '_p', 0.14, 4.0, (0, 0, 2.0), mat('cl_bois', hexc('#8a5a34'), 0.5, grain=0.08, noise_scale=1.5), 10, parent=R); return R
def pigeon_valise(nom, pos, cap=0, t=1.0, couleur='#c8553d'):
    R = _vide(nom, pos, cap); o = A.pigeon(nom + '_p', (0, 0, 0), 0, t); o.parent = R; V = _vide(nom + '_v', (0.75 * t, 0.15 * t, 0.42 * t), 90, R)
    boite(nom + '_b', (0.85 * t, 0.3 * t, 0.6 * t), (0, 0, 0), mat('val_' + couleur, hexc(couleur), 0.6), parent=V, biseau=0.06); boite(nom + '_s', (0.1 * t, 0.32 * t, 0.62 * t), (0.2 * t, 0, 0), mat('val_sangle', hexc('#f2c230'), 0.6), parent=V); boite(nom + '_h', (0.3 * t, 0.08 * t, 0.1 * t), (0, 0, 0.36 * t), mat('val_sangle2', hexc('#3a2a1a'), 0.6), parent=V); return R
def nacelle(nom, pos, coul='#e2574c'):
    R = _vide(nom, pos); _nacelle(nom + 'n', coul, R); return R
