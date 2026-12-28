# Les chaussures et les cailloux de l'épisode 6 (« quand tu dois un pardon à quelqu'un, un caillou pousse dans ta chaussure »).
#   chaussure()      : basket en volume, posée ou lancée, avec un caillou qui gonfle dedans et écarte les lacets ;
#   porter()         : la même basket aux pieds d'un perso, d'une taille par pied (« grosses ») ; chaussette quand le pied est nu ;
#   caillou()        : pierre à facettes (celle qui roule chez Tom, celle qui cale la porte) ;
#   gerbe()          : éclaboussures ou poussière qui retombent.
# Repère d'une basket de taille 1 : semelle en z = 0, talon en y = -0,75, pointe en y = +1,45, largeur 1,3 (elle enveloppe une jambe de 1 x 1).
import bpy, math, random
import formes
from paris import mat, hexc, boite, cylindre
from accessoires import _vide, _maillage, _sphere, _fil, _fonce

V0, V1 = -0.75, 1.45          # talon, pointe
OUV = (-0.70, 0.16)           # ouverture, en fraction de la demi-longueur
def _y(v): return (V0 + V1) / 2 + v * (V1 - V0) / 2
def _bout(v, n=3.4): return max(0.0, 1 - abs(v) ** n) ** (1 / n)
def _larg(v): return (0.60 + 0.07 * math.sin((v + 0.2) * 1.9)) * _bout(v)
def _haut(v):
    if v < 0.1: return 1.02 * _bout(v, 3.4)
    g = (v - 0.1) / 0.9; return (0.98 - 0.42 * g * g * (3 - 2 * g)) * _bout(v, 3.0)
def _profil(v, a, ep=0.0):
    """Point de la tige : v = place entre talon (-1) et pointe (1), a = angle de 0 (semelle droite) à pi (semelle gauche)."""
    c, s = math.cos(a), math.sin(a); w, h = _larg(v) + ep, _haut(v) + ep
    return (w * math.copysign(abs(c) ** 0.55, c), _y(v), 0.14 + h * abs(s) ** 0.6)


def _semelle(nom, z0, z1, ep, m, parent, n=40):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n; v = math.copysign(abs(math.cos(a)) ** 0.62, math.cos(a)); w = _larg(min(0.999, abs(v)) * (1 if v > 0 else -1))
        pts.append((math.copysign(max(0.0, w) + ep, math.sin(a)) if abs(math.sin(a)) > 1e-6 else 0.0, _y(v) + ep * math.cos(a)))
    vs = [(x, y, z) for z in (z0, z1) for x, y in pts]
    o = _maillage(nom, vs, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], m, parent)
    b = o.modifiers.new('bis', 'BEVEL'); b.width = 0.03; b.segments = 2; b.limit_method = 'ANGLE'
    return o


def basket(nom, couleur='#f2a93b', parent=None, lacets='#ffffff', bout='#fbf6ea'):
    """Une basket (taille 1) ; renvoie dict(root, tige, lacets, caillou) : regler() la fait gonfler autour du caillou."""
    R = _vide(nom, parent=parent); G = _vide(nom + '_gonfle', parent=R)
    m = mat('soulier_' + couleur, hexc(couleur), 0.42, spec=0.5); mb = mat('soulier_bout_' + bout, hexc(bout), 0.4, spec=0.5); ms = mat('soulier_semelle', hexc('#fbf6ea'), 0.55); md = mat('soulier_dedans', hexc('#5b4636'), 0.9)
    NV, NA = 34, 24; vv = [math.sin((k / NV - 0.5) * math.pi) * 0.9995 for k in range(NV + 1)]; aa = [math.pi * k / NA for k in range(NA + 1)]
    verts = [_profil(v, a) for v in vv for a in aa]; corps, pointe = [], []
    trou = lambda i, j: OUV[0] <= (vv[i] + vv[i + 1]) / 2 <= OUV[1] and math.radians(50) < (aa[j] + aa[j + 1]) / 2 < math.radians(130)
    for i in range(NV):
        for j in range(NA):
            if trou(i, j): continue
            q = (i * (NA + 1) + j, (i + 1) * (NA + 1) + j, (i + 1) * (NA + 1) + j + 1, i * (NA + 1) + j + 1)
            (pointe if (vv[i] + vv[i + 1]) / 2 > 0.74 else corps).append(q)
    for n_, f, mm in (('_tige', corps, m), ('_pointe', pointe, mb)):
        o = _maillage(nom + n_, verts, f, mm, G, lisse=True); s = o.modifiers.new('ep', 'SOLIDIFY'); s.thickness = 0.07; s.offset = -1
    # bourrelet autour de l'ouverture
    io = [i for i in range(NV) if OUV[0] <= (vv[i] + vv[i + 1]) / 2 <= OUV[1]]; jo = [j for j in range(NA) if math.radians(50) < (aa[j] + aa[j + 1]) / 2 < math.radians(130)]
    i0, i1, j0, j1 = io[0], io[-1] + 1, jo[0], jo[-1] + 1
    bord = [(i, j0) for i in range(i0, i1)] + [(i1, j) for j in range(j0, j1)] + [(i, j1) for i in range(i1, i0, -1)] + [(i0, j) for j in range(j1, j0, -1)]
    bord = [verts[i * (NA + 1) + j] for i, j in bord]; _fil(nom + '_bord', bord + [bord[0]], 0.075, _hex(_fonce(couleur, 0.72)), G)
    _semelle(nom + '_fond', 0.15, 0.2, -0.08, md, G)
    _semelle(nom + '_semelle', 0.0, 0.2, 0.05, ms, G); _semelle(nom + '_filet', 0.1, 0.145, 0.062, m, G)
    # dessous : gomme de couleur et stries claires (les plans où la semelle fait face à la caméra)
    _semelle(nom + '_gomme', -0.02, 0.02, -0.17, m, G)
    stries = [(0.62 if abs(v) > 0.6 else 0.84, _y(v)) for v in [-0.72 + 0.24 * k for k in range(7)]]   # un seul maillage pour les sept
    _maillage(nom + '_stries', [(x * l / 2, y + d, -0.032) for l, y in stries for x, d in ((-1, -0.045), (-1, 0.045), (1, 0.045), (1, -0.045))], [(4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3) for k in range(7)], ms, G)
    # languette, lacets et nœud (à part : ils s'écartent quand le caillou pousse)
    l = boite(nom + '_langue', (0.62, 0.12, 0.62), (0, _y(0.2), 1.12), mb, rot=(math.radians(-24), 0, 0), parent=G, biseau=0.05)
    L = _vide(nom + '_lacets', parent=G)
    for k, v in enumerate((0.24, 0.36, 0.48, 0.60)):
        pts = [_profil(v, math.radians(a), 0.045) for a in range(38, 143, 8)]; _fil(f'{nom}_lac{k}', pts, 0.052, lacets, L)
    zc = _profil(0.24, math.pi / 2, 0.08)
    for s in (-1, 1):
        boucle = [(s * (0.05 + 0.34 * math.sin(math.pi * u) * 1.0), zc[1] + 0.16 * math.sin(2 * math.pi * u), zc[2] + 0.05 + 0.16 * math.sin(math.pi * u)) for u in [q / 12 for q in range(13)]]
        _fil(f'{nom}_boucle{s}', boucle, 0.045, lacets, L); _fil(f'{nom}_bout{s}', [(0, zc[1], zc[2] + 0.05), (s * 0.24, zc[1] + 0.16, zc[2] + 0.02), (s * 0.4, zc[1] + 0.3, zc[2] - 0.12)], 0.045, lacets, L)
    _sphere(nom + '_noeud', 0.09, (0, zc[1], zc[2] + 0.04), mat('lacet_' + lacets, hexc(lacets), 0.8), parent=L, seg=10)
    for s in (-1, 1):   # deux bandes blanches sur les côtés
        for k in range(2):
            pts = [_profil(-0.28 + 0.2 * k - 0.1 * u, math.radians(90 - s * (90 - 8 - 34 * u)), 0.02) for u in [q / 6 for q in range(7)]]; _fil(f'{nom}_bande{s}{k}', pts, 0.05, bout, G)
    return dict(root=R, gonfle=G, lacets=L, caillou=None, nom=nom)


def _hex(c):
    def e(x): x = max(0.0, min(1.0, x)); return int(round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055)))
    return '#%02x%02x%02x' % tuple(e(x) for x in c[:3])


def caillou(nom, pos=(0, 0, 0), t=1.0, parent=None, graine=3, couleur='#7d879c'):
    """Pierre à facettes de rayon 1 x t, posée : le point d'appui est l'origine du vide renvoyé (la pierre tourne autour de son centre : « _bille »)."""
    R = _vide(nom, pos, parent=parent); R.scale = (t, t, t); B = _vide(nom + '_bille', (0, 0, 0.86), parent=R); rnd = random.Random(graine)
    formes.ico_sphere(subdivisions=2, radius=1.0); o = bpy.context.object; o.name = nom + '_p'; o.parent = B
    for v in o.data.vertices:
        d = v.co.normalized(); k = 0.93 + 0.10 * math.sin(3.1 * d.x + graine) * math.cos(2.3 * d.y - graine) + rnd.uniform(-0.05, 0.05); v.co = (d.x * k * 1.06, d.y * k, d.z * k * 0.9)
    o.data.materials.append(mat('caillou_' + couleur, hexc(couleur), 0.72, spec=0.35, grain=0.10, noise_scale=3.0)); b = o.modifiers.new('bis', 'BEVEL'); b.width = 0.05; b.segments = 2
    return dict(root=R, bille=B, t=t)


def regler(S, v):
    """v = 0 (pas de caillou) à 1 (le caillou déborde) : la chaussure s'élargit, les lacets s'écartent, la pierre sort par l'ouverture."""
    if v > 0 and S['caillou'] is None: raise SystemExit('basket sans caillou : ' + S['nom'])
    S['gonfle'].scale = (1 + 0.24 * v, 1 + 0.05 * v, 1 + 0.10 * v); S['lacets'].scale = (1 + 0.12 * v, 1, 1); S['lacets'].location = (0, 0.10 * v, 0.10 * v)
    if S['caillou']:
        k = 0.16 + 0.50 * v; C = S['caillou']['root']; C.scale = (k * 1.05, k, k) if v > 0 else (0, 0, 0); C.location = (0, S.get('cy', 0.02), 0.22 + 0.42 * v)


def chaussure(nom, pos, cap=0.0, t=1.0, couleur='#f2a93b', avec_caillou=False, lacets='#ffffff'):
    S = basket(nom, couleur, lacets=lacets); S['root'].location = pos; S['root'].rotation_euler = (0, 0, math.radians(cap)); S['root'].scale = (t, t, t)
    if avec_caillou: S['caillou'] = caillou(nom + '_caillou', parent=S['root']); regler(S, 0.3)
    return S


def porter(Pj, couleur, jambes=('Left Leg', 'Right Leg')):
    """Prépare les baskets portées et les chaussettes (cachées tant que le plan ne les demande pas)."""
    out = {}
    for part in jambes:
        s = -1 if part[0] == 'L' else 1; n = f"{Pj['nom']}_soul_{part[0]}"
        S = basket(n, couleur, Pj['parts'][part]); S['root'].location = (0, 0, -1.0); S['cote'] = s; S['caillou'] = caillou(n + '_c', parent=S['root']); S['cy'] = 0.62; regler(S, 0.0)
        bas = boite(n + '_bas', (1.03, 1.07, 0.22), (0, 0, -0.93), mat('soulier_bas', hexc('#4a3322'), 0.9), parent=Pj['parts'][part], biseau=0.03); bas.hide_render = True   # chaussure trop petite : cache le dessous de la jambe
        Cz = _vide(n + '_chaussette', (0, 0, 0), parent=Pj['parts'][part]); bl = mat('chaussette_blanche', hexc('#f7f3ea'), 0.92, grain=0.05, noise_scale=6); rg = mat('chaussette_rouge', hexc('#d8453a'), 0.92)
        boite(n + '_cz1', (1.06, 1.3, 0.54), (0, 0.14, -0.79), bl, parent=Cz, biseau=0.2); boite(n + '_cz2', (1.06, 1.06, 0.5), (0, 0, -0.42), bl, parent=Cz, biseau=0.08)
        for k in range(2): boite(f'{n}_cz3{k}', (1.09, 1.09, 0.11), (0, 0, -0.33 + 0.2 * k), rg, parent=Cz, biseau=0.03)
        boite(n + '_cz4', (0.86, 0.4, 0.4), (0, 0.66, -0.79), rg, parent=Cz, biseau=0.16)
        out[part] = dict(S=S, sock=Cz, bas=bas)
    return out


def regler_portees(Pj, tailles, bosse=0.0, nus=()):
    """tailles = {jambe: taille} (0 ou absent = la chaussure ordinaire) ; nus = jambes en chaussette. Chaque pied s'écarte pour laisser la place."""
    for part, d in Pj['souliers'].items():
        t = tailles.get(part, 0) or 0; nu = part in nus; S = d['S']
        for o in [S['root']] + list(S['root'].children_recursive): o.hide_render = t <= 0 or nu
        for o in S['lacets'].children:
            if t < 0.9 and any(x in o.name for x in ('_boucle', '_noeud', '_bout', '_langue', '_lac0', '_lac1')): o.hide_render = True   # trop petite : le nœud passerait dans la jambe
        for o in d['sock'].children: o.hide_render = not nu
        d['bas'].hide_render = nu or not 0 < t < 0.9
        for o in Pj['parts'][part].children:
            if any(x in o.name for x in ('_ch_', '_sem_', '_bout_')): o.hide_render = t > 0 or nu
        if t > 0:
            S['root'].scale = (t, t, t); S['root'].location = (S['cote'] * max(0.0, 0.62 * t - 0.48), -0.02, -1.05)
            regler(S, bosse if part == 'Left Leg' else 0.0)


def gerbe(nom, pos, couleur='#bfe6f7', n=18, force=1.0, graine=2):
    """Gouttes d'eau (ou poussière) projetées d'un point ; animer_gerbe() les fait monter puis retomber."""
    rnd = random.Random(graine); R = _vide(nom, pos); m = mat('gerbe_' + couleur, hexc(couleur), 0.2, spec=0.8, emission=(hexc(couleur), 0.35)); L = []
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi); vh = rnd.uniform(1.2, 4.2) * force; vz = rnd.uniform(5.0, 12.0) * force; r = rnd.uniform(0.10, 0.24) * min(1.4, force + 0.3)
        o = _sphere(f'{nom}_{k}', r, (0, 0, 0), m, (1, 1, 1.35), R, 8); o.visible_shadow = False; L.append((o, vh * math.cos(a), vh * math.sin(a), vz))
    return dict(root=R, L=L)
def animer_gerbe(G, dt, g=24.0, sol=0.0):
    """dt = secondes depuis l'impact (négatif : rien)."""
    for o, vx, vy, vz in G['L']:
        z = vz * dt - g * dt * dt / 2; vu = dt >= 0 and z > sol - 0.05; o.hide_render = not vu
        if vu: o.location = (vx * dt, vy * dt, z)


def trottinette(nom, parent=None, couleur='#2f8f6b'):
    """Trottinette électrique du maire : plateau, colonne, guidon, deux roues, phare et petite sonnette. Avance vers +Y ; guidon à hauteur de poing."""
    R = _vide(nom, parent=parent); c = mat('trott_' + couleur, hexc(couleur), 0.3, spec=0.7); n = mat('trott_noir', hexc('#22242b'), 0.5); a = mat('trott_alu', hexc('#cfd3da'), 0.25, 1.0)
    boite(nom + '_plateau', (1.5, 4.6, 0.22), (0, -0.1, 0.62), n, parent=R, biseau=0.09); boite(nom + '_flanc', (1.62, 4.2, 0.12), (0, -0.1, 0.55), c, parent=R, biseau=0.05)
    for y in (-2.7, 2.75):
        cylindre(f'{nom}_roue{y}', 0.5, 0.3, (0, y, 0.5), n, 24, rot=(0, math.pi / 2, 0), parent=R); cylindre(f'{nom}_moyeu{y}', 0.24, 0.34, (0, y, 0.5), a, 16, rot=(0, math.pi / 2, 0), parent=R)
        boite(f'{nom}_garde{y}', (0.42, 0.9, 0.1), (0, y, 1.08), c, parent=R, biseau=0.04)
    cylindre(nom + '_col', 0.13, 4.6, (0, 2.45, 2.95), c, 14, rot=(math.radians(7), 0, 0), parent=R); cylindre(nom + '_guidon', 0.1, 2.6, (0, 2.18, 5.2), a, 12, rot=(0, math.pi / 2, 0), parent=R)
    for s in (-1, 1): cylindre(f'{nom}_poignee{s}', 0.15, 0.6, (s * 1.15, 2.18, 5.2), n, 12, rot=(0, math.pi / 2, 0), parent=R)
    _sphere(nom + '_phare', 0.2, (0, 2.55, 4.7), mat('trott_phare', hexc('#fff3c4'), 0.3, emission=(hexc('#ffe9a8'), 3.0)), parent=R, seg=12); _sphere(nom + '_sonnette', 0.17, (0.5, 2.2, 5.36), mat('laiton', hexc('#d8a640'), 0.25, metal=1.0), (1, 1, 0.7), R, 12)
    return R


def boites_neuves(nom, n=3, parent=None, pos=(0, 0, 0)):
    """Pile de boîtes à chaussures (les trois paires neuves de Lou)."""
    R = _vide(nom, pos, parent=parent); cs = ('#e2574c', '#3f8fc4', '#f2c230', '#57a773')
    for k in range(n):
        c = cs[k % 4]; z = 0.45 + k * 0.94; r = (0, 0, math.radians((-4, 5, -2, 3)[k % 4]))
        boite(f'{nom}_b{k}', (2.3, 1.5, 0.66), (0, 0, z - 0.1), mat('boitech_' + c, hexc(c), 0.7), rot=r, parent=R, biseau=0.04); boite(f'{nom}_c{k}', (2.42, 1.62, 0.26), (0, 0, z + 0.32), mat('boitech_f_' + c, _fonce(c, 0.78), 0.7), rot=r, parent=R, biseau=0.04)
        boite(f'{nom}_e{k}', (0.8, 0.02, 0.36), (0.5, -0.77, z - 0.12), mat('boitech_etiq', hexc('#fbf6ea'), 0.7), rot=r, parent=R)
    return R
