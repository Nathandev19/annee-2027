# Épisode 4 « La lanterne de Malo », découpage v2 façon Moussa City / Tikcast : une idée visuelle par phrase,
# gestes, accessoires à texte, angles variés, lumière par scène. Unités : studs, M = 3,4 studs/m.
#   python3 ep4-roblox-v2.py PLAN_SORTIE.json
# Optique (look.camera : capteur vertical 24 mm) : demi-hauteur du cadre en studs = d(m) × 3,4 × 12 / focale ; demi-largeur = × 9/16.
import json, sys, math, os
M = 3.4
TETE = 4.6  # hauteur des yeux d'un enfant (studs)
ICI = os.path.dirname(os.path.abspath(__file__))
VIS = os.path.join(ICI, '..', 'roblox', 'visages')
out = sys.argv[1]


def P(scene, poids, lieu, look, cam, persos, **k): return dict({"scene": scene, "poids": poids, "lieu": lieu, "look": look, "cam": cam, "persos": persos}, **k)
def C(de, vise, a=None, vise2=None, focale=35, fstop=1.6):
    c = {"de": [de, vise], "focale": focale, "fstop": fstop}
    if a: c["a"] = [a, vise2 or vise]
    return c
def st(*v): return [x * M for x in v]
def devant(x, y, cap, d, dec=0):
    a = math.radians(cap + dec); return [x - math.sin(a) * d * M, y + math.cos(a) * d * M]
def gauche(cap):
    """Direction « gauche du perso » (côté lanterne) pour un cap donné."""
    a = math.radians(cap); return (-math.cos(a), -math.sin(a))
def vers(pos, cible):
    """Cap pour qu'un perso en pos regarde cible."""
    return math.degrees(math.atan2(-(cible[0] - pos[0]), cible[1] - pos[1]))


def CU(x, y, cap, d=2.0, dec=0, focale=38, fstop=1.2, dg=0.0, dz=0.0, zoom=0.0):
    """Gros plan visage (tête ≈ 45 % de la largeur, marge au-dessus des cheveux) ; dg = décalage de la visée vers la gauche du perso (studs), dz vers le haut."""
    g = gauche(cap); x0, y0 = devant(x, y, cap, d, dec); x1, y1 = devant(x, y, cap, d - zoom, dec)
    de = [x0 + g[0] * dg * 0.5, y0 + g[1] * dg * 0.5, TETE + 0.3 + dz]; vise = [x + g[0] * dg, y + g[1] * dg, TETE - 0.25 + dz]
    return C(de, vise, [x1 + g[0] * dg * 0.5, y1 + g[1] * dg * 0.5, TETE + 0.3 + dz] if zoom else None, focale=focale, fstop=fstop)


def ECU(x, y, cap, d=1.0, dec=0, focale=45, zoom=0.0):
    """Très gros plan : les deux yeux remplissent le cadre."""
    x0, y0 = devant(x, y, cap, d, dec); x1, y1 = devant(x, y, cap, d - zoom, dec)
    return C([x0, y0, TETE], [x, y, TETE], [x1, y1, TETE] if zoom else None, focale=focale, fstop=1.0)


def MED(x, y, cap, d=2.8, dec=0, focale=40, zoom=0.0, fstop=1.6):
    """Plan rapproché taille (genoux → au-dessus des cheveux), pour les gestes."""
    x0, y0 = devant(x, y, cap, d, dec); x1, y1 = devant(x, y, cap, d - zoom, dec)
    return C([x0, y0, 4.2], [x, y, 3.6], [x1, y1, 4.2] if zoom else None, focale=focale, fstop=fstop)


def PM(x, y, cap, d=3.5, dec=0, focale=33, zoom=0.0, fstop=1.6):
    """Plan moyen : perso en pied."""
    x0, y0 = devant(x, y, cap, d, dec); x1, y1 = devant(x, y, cap, d - zoom, dec)
    return C([x0, y0, 3.4], [x, y, 2.9], [x1, y1, 3.4] if zoom else None, focale=focale, fstop=fstop)


def LANT(x, y, d=1.2, zoom=0.0, focale=40):
    """Insert sur la lanterne tenue dans la main gauche d'un perso qui regarde +Y (lanterne à x-1, z ≈ 1,45)."""
    lx, ly, lz = x - 1.0, y, 1.45
    return C([lx - 0.12 * M, ly + d * M, lz + 0.9], [lx, ly, lz - 0.1], [lx - 0.12 * M, ly + (d - zoom) * M, lz + 0.9] if zoom else None, focale=focale, fstop=1.0)


# ---- poses de bras (x négatif = lever devant ; z : pour un bras levé devant, + = vers l'intérieur pour le bras droit, - pour le gauche)
LEVE_G = {"Left Arm": [-140, 0, -8]}            # lanterne levée (bras gauche)
LEVE_D = {"Right Arm": [-140, 0, 8]}
OUVERTS = {"Left Arm": [-60, 0, -75], "Right Arm": [-60, 0, 75]}   # bras ouverts (joie, surprise)
HAUT = {"Left Arm": [-170, 0, -20], "Right Arm": [-170, 0, 20]}    # les deux bras en l'air
POING = {"Right Arm": [-120, 0, 10]}                                # poing levé (décision)
PROTEGE = {"Right Arm": [-140, 0, 75]}                              # bras droit devant les yeux (ébloui)
HAUSSE = {"Left Arm": [-20, 0, -40], "Right Arm": [-20, 0, 40]}     # haussement d'épaules

CLIGNOTE = [[0, 1.0], [0.1, 0.1], [0.2, 1.0], [0.3, 0.1], [0.4, 1.0], [0.5, 0.1], [0.6, 1.0], [0.7, 0.1], [0.8, 1.0], [0.9, 0.1]]

# ---- persos
def lou(**k): return dict({"id": "lou", "avatar": "red", "sans": ["Red Bear Beanie"], "veste": True, "echarpe": True, "lanterne": 1.0}, **k)
def malo(**k): return dict({"id": "malo", "avatar": "jax", "lanterne": 0.0}, **k)
def lea(**k): return dict({"id": "lea", "avatar": "mia", "lanterne": 1.0}, **k)
def tom(**k): return dict({"id": "tom", "avatar": "kai", "lanterne": 1.0}, **k)
def fig(id, **k): return dict({"id": id, "avatar": id, "lanterne": 1.0}, **k)
def qui(id): return lea if id == 'lea' else tom if id == 'tom' else (lambda **k: fig(id, **k))

MX, MY = -3 * M, -11 * M      # Malo sous le préau (préau y -12..-14, toit à 3 m)
BX, BY = 7.7 * M, -3.4 * M    # Malo assis au bout du banc 2 (banc à (8M,-4M), cap -30)
LX, LY = -7.7 * M, -8.2 * M   # Lou qui observe près de l'arbre (-9M,-9M)
M6X, M6Y = MX, MY + 2 * M     # Malo sorti du préau pour les scènes 6-7 (visible du dessus)
# la cour pleine d'enfants (lanternes allumées), resserrée dans le champ : (id, pos m, cap, expr, pose)
FOULE = [("nora", (1.5, -3), 200, "joie", OUVERTS), ("zoe", (2.6, 1), 160, "sourire", {}), ("dex", (-2.4, -2), 120, "sourire", LEVE_G),
         ("ben", (-1, 3), 180, "joie", {}), ("milo", (2.8, -4.5), 220, "sourire", LEVE_G), ("theo", (-3, 4), 150, "joie", OUVERTS),
         ("remy", (0.8, 5), 190, "sourire", {}), ("fogg", (-1.8, -4.5), 60, "sourire", {}), ("lea", (1.6, 3), 170, "joie", LEVE_G), ("tom", (-2.2, 0), 140, "sourire", {})]
def foule(sans=(), **extra):
    out = []
    for id, pos, cap, expr, bras in FOULE:
        if id in sans: continue
        d = qui(id)(pos=st(*pos), cap=cap, expr=expr, bras=bras); d.update(extra); out.append(d)
    return out
# cercle d'enfants autour de Malo (scène 6-7) : rayon r studs, chacun tourné vers lui
def cercle(r=3.2, ids=("lea", "nora", "zoe", "tom", "ben", "milo"), **extra):
    out = []
    for k, id in enumerate(ids):
        a = math.radians(90 + k * 360 / len(ids) + 15); x, y = M6X + math.cos(a) * r, M6Y + math.sin(a) * r
        d = qui(id)(pos=[x, y], cap=vers((x, y), (M6X, M6Y)), expr="parle", bras=[OUVERTS, LEVE_D, HAUT, {}, LEVE_G, OUVERTS][k % 6]); d.update(extra); out.append(d)
    return out
# enfants éblouis face à Malo (scène 6), devant lui (y > MY), tournés vers lui
EBLOUIS = [("nora", (-4.3, -6.0)), ("zoe", (-1.9, -6.3)), ("ben", (-3.1, -5.0)), ("lea", (-1.0, -7.6)), ("tom", (-4.9, -7.8)), ("milo", (-3.6, -8.6)), ("dex", (-1.4, -4.4)), ("theo", (-5.6, -4.5))]
def eblouis():
    return [dict(qui(id)(pos=st(*p), cap=vers(st(*p), (M6X, M6Y)), expr="choc", bras=PROTEGE)) for id, p in EBLOUIS]

LOU_PORTRAIT = os.path.join(VIS, '_lou_portrait.png'); MALO_PORTRAIT = os.path.join(VIS, '_malo_portrait.png')
g170 = gauche(170)

# ---- plans
plans = [
 # 0 « La lanterne de Malo ne s'est jamais allumée. Pas une seule fois. »
 P(0, 1.2, "cour", "doux", LANT(MX, MY, d=1.3, zoom=0.2), [malo(pos=[MX, MY], cap=0, expr="triste", tete=[-10, 0, 0])]),
 P(0, 1.5, "cour", "doux", C([MX + 1.8 * M, MY + 4.0 * M, 0.9], [MX, MY, 3.0], [MX + 1.6 * M, MY + 3.7 * M, 0.9], focale=30),
   [malo(pos=[MX, MY], cap=0, expr="triste", tete=[-12, 0, 0])]),
 P(0, 1.5, "cour", "doux", ECU(MX, MY, 0, dec=10, zoom=0.1), [malo(pos=[MX, MY], cap=0, expr="triste", tete=[-6, 0, 0])]),
 # 1 « Dans ma ville, chaque enfant porte une lanterne. Elle brille quand quelqu'un pense à lui. »
 P(1, 1.4, "cour", "doux", C(st(0, 6.5, 0.4), st(0, -1, 1.3), st(0, 5.9, 0.4), focale=22),
   [lou(pos=st(0, -0.5), cap=180, expr="joie", bras=LEVE_G)] + foule()),
 P(1, 1.2, "cour", "doux", C(st(0, 0, 16), st(0, -0.5, 0), st(0, 0, 15), focale=28, fstop=0),
   [lou(pos=st(0, -0.5), cap=180, expr="joie", bras=LEVE_G)] + foule()),
 P(1, 1.3, "cour", "doux", CU(0, -0.5 * M, 180, dec=-25, dg=0.6, dz=0.3, zoom=0.15),
   [lou(pos=st(0, -0.5), cap=180, expr="sourire", bras=LEVE_G, lanterne=[[0, 0.35], [0.4, 1.0]])]),
 P(1, 1.3, "cour", "doux", CU(1.6 * M, 3 * M, 170, d=2.6, dec=12, focale=36, dg=0.8, dz=0.9),
   [lea(pos=st(1.6, 3), cap=170, expr="pensif", tete=[10, 0, 8])],
   props=[{"type": "bulle", "pos": [1.6 * M + g170[0] * 0.45 * M, 3 * M + g170[1] * 0.45 * M, 6.6], "image": LOU_PORTRAIT, "taille": 2.0, "cap": -10}]),
 # 2 « Celle de Léa clignote toute la journée. Celle de Tom aussi. »
 P(2, 1.3, "cour", "doux", MED(1.6 * M, 3 * M, 170, d=3.0, zoom=0.3),
   [lea(pos=st(1.6, 3), cap=170, expr="joie", bras=OUVERTS, lanterne=CLIGNOTE), fig("zoe", pos=st(2.8, 2.0), cap=200, expr="joie", bras=HAUT), fig("nora", pos=st(0.4, 1.9), cap=140, expr="sourire", bras=LEVE_D)]),
 P(2, 0.9, "cour", "doux", LANT(1.6 * M, 3 * M, d=1.2), [lea(pos=st(1.6, 3), cap=0, expr="joie", lanterne=CLIGNOTE)]),
 P(2, 1.4, "cour", "doux", MED(-2.2 * M, 0, 140, d=3.0, dec=-10, zoom=0.3),
   [tom(pos=st(-2.2, 0), cap=140, expr="malicieux", bras=LEVE_G, tete=[0, 0, 12], lanterne=CLIGNOTE), fig("ben", pos=st(-0.6, 1.2), cap=200, expr="sourire")]),
 # 3 « Malo, lui, est arrivé en septembre. Il ne parle à personne. Et sa lanterne reste éteinte. »
 P(3, 1.3, "cour", "doux", C(st(-2.5, 3.4, 1.75), st(-2.5, 0, 1.75), st(-2.5, 3.2, 1.75), focale=32, fstop=2.0),
   [malo(pos=[st(-5.5, 1.4), st(0.5, 1.4)], expr="triste", tete=[-10, 0, 0])],
   props=[{"type": "panneau", "pos": st(-2.5, 0, 0), "cap": 0, "lignes": [["SEPTEMBRE", 84, "#c0392b"], ["nouvel élève", 54, "#3a3a3a"]]}]),
 P(3, 1.3, "cour", "doux", C(st(-1, 6, 8), st(5, -3.5, 1), st(-0.6, 5.6, 7.8), focale=30, fstop=0),
   [malo(pos=[BX, BY], cap=150, expr="triste", tete=[-10, 0, 0]), fig("nora", pos=st(2.5, -1.5), cap=-90, expr="parle"), fig("zoe", pos=st(3.5, -1.5), cap=90, expr="joie", bras=OUVERTS),
    fig("ben", pos=st(4.6, -5.2), cap=-90, expr="joie", bras=LEVE_G), fig("milo", pos=st(5.6, -5.2), cap=90, expr="parle"), fig("theo", pos=st(2.0, -6.5), cap=-60, expr="sourire"), fig("remy", pos=st(2.9, -7.0), cap=110, expr="parle", bras=OUVERTS),
    fig("dex", pos=st(1.2, 1.5), cap=-120, expr="parle"), fig("fogg", pos=st(2.0, 0.9), cap=70, expr="joie")]),
 P(3, 1.2, "cour", "doux", CU(BX, BY, 150, dec=5), [malo(pos=[BX, BY], cap=150, expr="gene", tete=[[0, [0, 0, 0]], [0.25, [0, 35, 0]]])]),
 P(3, 1.2, "cour", "doux", C(st(6.0, -5.6, 1.4), st(7.4, -2.9, 1.3), focale=24),
   [malo(pos=[BX, BY], cap=150, expr="gene", tete=[0, 50, 0]), fig("nora", pos=[st(7.0, -0.3), st(7.6, -1.9)], expr="parle", bras=LEVE_D)]),
 P(3, 1.3, "cour", "doux", C(st(-0.1, -2.9, 0.9), st(-0.9, -4.9, 0.35), st(-0.15, -3.05, 0.85), focale=30, fstop=1.2), [],
   props=[{"type": "lanterne", "pos": st(-0.9, -4.2, 0), "allumee": 0.0}, {"type": "lanterne", "pos": st(-0.9, -4.9, 0)}, {"type": "lanterne", "pos": st(-0.9, -5.6, 0)}, {"type": "lanterne", "pos": st(-0.9, -6.3, 0)}]),
 # 4 « Un soir, dans mon lit, j'ai décidé un truc. Avant de dormir, je penserais à lui. Chaque soir. »
 P(4, 1.4, "chambre", "interieur_nuit", C([0.4 * M, 0.3 * M, 2.1 * M], [-1.7 * M, -0.7 * M, 0.6 * M], [0.3 * M, 0.2 * M, 2.0 * M], focale=32, fstop=2.0),
   [lou(pos=[-1.7 * M, 0.15 * M], cap=0, couche=0.55 * M + 0.2, expr="pensif", lanterne=0.0)]),
 P(4, 1.5, "chambre", "interieur_nuit", C([-0.5 * M, 0.5 * M, 2.3 * M], [-1.7 * M, -1.0 * M, 0.8 * M], [-0.6 * M, 0.35 * M, 2.2 * M], focale=32, fstop=1.4),
   [lou(pos=[-1.7 * M, 0.15 * M], cap=0, couche=0.55 * M + 0.2, expr=[[0, "pensif"], [0.4, "determine"]], bras=[[0, {}], [0.45, POING]], lanterne=0.0)]),
 P(4, 1.6, "chambre", "interieur_nuit", C([-0.2 * M, 0.9 * M, 2.4 * M], [-1.5 * M, -0.9 * M, 1.5 * M], [-0.3 * M, 0.8 * M, 2.35 * M], focale=30, fstop=1.6),
   [lou(pos=[-1.7 * M, 0.15 * M], cap=0, couche=0.55 * M + 0.2, expr="sourire", lanterne=0.0)],
   props=[{"type": "bulle", "pos": [-1.1 * M, -0.9 * M, 1.95 * M], "image": MALO_PORTRAIT, "taille": 2.4, "cap": 180}]),
 P(4, 1.0, "chambre", "interieur_nuit", C([-0.9 * M, 0.2 * M, 1.6 * M], [2.2 * M, 0.2 * M, 1.6 * M], [-0.6 * M, 0.2 * M, 1.6 * M], focale=35, fstop=2.0), [],
   props=[{"type": "calendrier", "pos": [2.2 * M, 0.2 * M, 1.6 * M], "cap": 90, "titre": "CHAQUE SOIR", "croix": 1, "larg": 1.0 * M}]),
 P(4, 1.0, "chambre", "interieur_nuit", C([-0.5 * M, 0.5 * M, 2.3 * M], [-1.7 * M, -1.0 * M, 0.8 * M], focale=32, fstop=1.4),
   [lou(pos=[-1.7 * M, 0.15 * M], cap=0, couche=0.55 * M + 0.2, expr="endormi", lanterne=0.0)]),
 # 5 « Le premier matin, rien. Le deuxième, une toute petite lueur. »
 P(5, 1.3, "cour", "chaud", MED(MX, MY, 0, d=2.8, dec=12, zoom=0.2),
   [malo(pos=[MX, MY], cap=0, expr="neutre", bras=[[0, LEVE_G], [0.5, HAUSSE]], tete=[[0, [-8, 0, 0]], [0.5, [0, 0, 12]]])]),
 P(5, 1.2, "cour", "chaud", CU(LX, LY, 30, dec=-20), [lou(pos=[LX, LY], cap=30, expr="inquiet", tete=[0, -25, 0])]),
 P(5, 1.3, "cour", "chaud", LANT(MX, MY, d=1.2, zoom=0.15), [malo(pos=[MX, MY], cap=0, expr="neutre", lanterne=[[0, 0.0], [0.45, 0.12], [0.6, 0.3]])]),
 P(5, 1.3, "cour", "chaud", ECU(MX, MY, 0, dec=-8, zoom=0.08), [malo(pos=[MX, MY], cap=0, expr=[[0, "neutre"], [0.3, "choc"]], tete=[-4, 0, 0], lanterne=0.3)]),
 # 6 « Au bout d'une semaine, sa lanterne brillait si fort que toute l'école l'a vue. »
 P(6, 1.0, "chambre_jour", "interieur_jour", C([-0.9 * M, 0.2 * M, 1.6 * M], [2.2 * M, 0.2 * M, 1.6 * M], [-0.5 * M, 0.2 * M, 1.6 * M], focale=35, fstop=2.0), [],
   props=[{"type": "calendrier", "pos": [2.2 * M, 0.2 * M, 1.6 * M], "cap": 90, "titre": "CHAQUE SOIR", "croix": 7, "larg": 1.0 * M}]),
 P(6, 1.3, "cour", "dore", MED(M6X, M6Y, 0, d=2.8, dec=-10, zoom=0.25),
   [malo(pos=[M6X, M6Y], cap=0, expr="choc", bras=LEVE_G, tete=[-6, 0, 0], lanterne=[[0, 2.0], [0.3, 6.0], [0.6, 10.0]])]),
 P(6, 1.0, "cour", "dore", C([M6X, M6Y - 2.5 * M, 1.5 * M], [M6X, M6Y + 5 * M, 1.3 * M], [M6X, M6Y - 2.3 * M, 1.5 * M], focale=22),
   [malo(pos=[M6X, M6Y], cap=0, expr="choc", bras=LEVE_G, lanterne=12.0)] + eblouis()),
 P(6, 1.0, "cour", "dore", C([M6X, M6Y + 6 * M, 11 * M], [M6X, M6Y + 0.5 * M, 0.5 * M], [M6X, M6Y + 5.6 * M, 10.4 * M], focale=28, fstop=0),
   [malo(pos=[M6X, M6Y], cap=0, expr="choc", bras=LEVE_G, lanterne=40.0)] + eblouis()),
 # 7 « Les autres se sont mis à lui parler. Pour savoir qui pensait à lui. »
 P(7, 1.4, "cour", "dore", C([M6X, M6Y + 5.4 * M, 3.6 * M], [M6X, M6Y, 3.2], [M6X, M6Y + 5.0 * M, 3.5 * M], focale=28),
   [malo(pos=[M6X, M6Y], cap=0, expr=[[0, "choc"], [0.5, "gene"]], lanterne=2.0)] + cercle()),
 P(7, 1.1, "cour", "dore", CU(M6X + 0.0, M6Y + 3.2, 180, d=2.4, dec=18, focale=36, dg=0.3, dz=0.5),
   [lea(pos=[M6X, M6Y + 3.2], cap=180, expr="parle", bras=HAUT, parle=True), malo(pos=[M6X, M6Y], cap=0, expr="gene", lanterne=2.0)],
   props=[{"type": "texte", "texte": "?", "pos": [M6X + 0.2, M6Y + 3.2, 5.95], "cap": 0, "taille": 1.2}]),
 P(7, 1.1, "cour", "dore", CU(M6X, M6Y, 0, dec=-8, zoom=0.1), [malo(pos=[M6X, M6Y], cap=0, expr=[[0, "gene"], [0.55, "sourire"]], tete=[[0, [0, 20, 0]], [0.55, [4, 0, 0]]], lanterne=2.0)]),
 # 8 « Il ne le saura jamais. Et c'est très bien comme ça. »
 P(8, 1.5, "cour", "couchant", PM(LX, LY, 40, dec=-15, zoom=0.3),
   [lou(pos=[LX, LY], cap=40, expr="sourire", tete=[0, 0, 6], lanterne=1.0), malo(pos=[MX, MY], cap=0, expr="sourire", lanterne=2.0)] + cercle(ids=("lea", "nora", "zoe"))),
 P(8, 1.5, "cour", "couchant", CU(LX, LY, 40, dec=-8, zoom=0.1),
   [lou(pos=[LX, LY], cap=40, expr=[[0, "sourire"], [0.45, "clin"]], tete=[0, 0, 8], lanterne=1.0)]),
 # 9 « Envoie cette vidéo à quelqu'un, pour qu'il sache que tu penses à lui. »
 P(9, 2.0, "cour", "couchant", C(st(0, 7, 1.2), st(0, 0.5, 1.5), st(0, 6.2, 1.2), focale=30),
   [lou(pos=[st(0, -2), st(0, 3.5)], expr="joie", bras=LEVE_G, lanterne=1.0)] + foule(sans=("remy", "ben", "theo", "zoe"))),
 P(9, 2.0, "cour", "couchant", LANT(0, 3.5 * M, d=1.3, zoom=0.3), [lou(pos=st(0, 3.5), cap=0, expr="sourire", lanterne=[[0, 1.0], [0.5, 2.0], [0.8, 4.0]])]),
]
# bruitages calés sur les plans (son_episode.py) : plan = index 0-based, frac = position dans le plan
SONS = [dict(plan=5, frac=0.4, son="sparkle", vol=0.45), dict(plan=7, frac=0.0, son="lanterne_clignote", vol=0.4), dict(plan=9, frac=0.0, son="lanterne_clignote", vol=0.3),
        dict(plan=10, frac=0.0, son="pop", vol=0.5), dict(plan=18, frac=0.0, son="pop", vol=0.5), dict(plan=22, frac=0.45, son="lueur", vol=0.2),
        dict(plan=24, frac=0.0, son="pop", vol=0.5), dict(plan=25, frac=0.0, son="embrasement", vol=0.22), dict(plan=26, frac=0.0, son="sparkle", vol=0.4),
        dict(plan=29, frac=0.2, son="pop", vol=0.4), dict(plan=32, frac=0.45, son="chime", vol=0.3), dict(plan=34, frac=0.5, son="chime", vol=0.6)]
json.dump({"motsCles": ["lanterne", "Malo", "brille", "pense", "lui", "école", "allumée", "soir"], "plans": plans, "sons": SONS}, open(out, "w"), ensure_ascii=False, indent=0)
print(len(plans), "plans")
