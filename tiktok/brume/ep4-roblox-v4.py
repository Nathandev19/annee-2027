# Épisode 4 « La lanterne de Malo », découpage v4 = v3 + un accessoire ou un effet par plan (croix rouge sur la lanterne éteinte, cœurs qui
# montent des lanternes, bulles de parole, « ! », onde de lumière, enveloppe, confettis, feuilles) et des cartables sur le dos des enfants.
# Découpage v3 : 25 plans calés sur les phrases, persos énormes dans le cadre (60-80 % de la hauteur),
# caméra basse grand-angle proche, un geste et une expression par plan, décor « jouet » (place de l'école, grenier), une lumière par moment
# de l'histoire (jour chaud, nuit bleue, matin rosé, crépuscule bleu où les lanternes éclairent, soir doré).
#   python3 ep4-roblox-v4.py PLAN_SORTIE.json
# Unités du fichier : mètres pour x, y (convertis en studs, M = 3,4) ; hauteurs en studs (perso ≈ 6,3 avec les cheveux, yeux ≈ 4,9).
# Optique : demi-hauteur du cadre en studs = d(m) × 3,4 × 12 / focale.
# Sens des poses (mesuré) : bras x + = lever DEVANT ; bras levé devant : z - (gauche) / z + (droit) = vers l'intérieur ;
#   bras le long du corps : y + (gauche) / y - (droit) = écarter ; tête x + = lever les yeux, x - = baisser ; tête z + = tourner vers sa gauche.
import json, sys, math, os
M = 3.4
ICI = os.path.dirname(os.path.abspath(__file__))
VIS = os.path.join(ICI, '..', 'roblox', 'visages')
out = sys.argv[1]


def st(x, y, z=None): return [x * M, y * M] if z is None else [x * M, y * M, z]
def vers(pos, cible): return math.degrees(math.atan2(-(cible[0] - pos[0]), cible[1] - pos[1]))
def P(scene, poids, lieu, look, cam, persos, **k): return dict({"scene": scene, "poids": poids, "lieu": lieu, "look": look, "cam": cam, "persos": persos}, **k)


def cam(x, y, cap, d, az=0.0, h=2.3, vh=3.4, f=28, fs=2.4, d2=None, az2=None, h2=None, vh2=None, dr=0.0, dr2=None, avance=None):
    """Caméra à d mètres du perso (x, y en m), à az degrés de son axe de regard (0 = pile en face, + = vers sa gauche), à la hauteur h (studs),
    qui vise la hauteur vh. d2/az2/h2/vh2 = position de fin (travelling). dr = visée décalée de dr mètres vers la DROITE de l'écran
    (le perso glisse à gauche : place pour la lanterne, qui est à droite de l'écran quand il nous fait face).
    Règle : pour une lanterne levée, az <= 0 (caméra du côté de sa main droite), sinon le poing passe devant le visage."""
    def un(d_, az_, h_, vh_, dr_):
        a = math.radians(cap + az_)
        return [[(x - math.sin(a) * d_) * M, (y + math.cos(a) * d_) * M, h_], [(x - math.cos(a) * dr_) * M, (y - math.sin(a) * dr_) * M, vh_]]
    c = {"de": un(d, az, h, vh, dr), "focale": f, "fstop": fs}
    if d2 is not None or az2 is not None or h2 is not None or vh2 is not None or dr2 is not None:
        c["a"] = un(d if d2 is None else d2, az if az2 is None else az2, h if h2 is None else h2, vh if vh2 is None else vh2, dr if dr2 is None else dr2)
    if avance is not None: c["avance"] = avance
    return c


def C(de, vise, a=None, vise2=None, f=28, fs=2.4):
    c = {"de": [st(*de), st(*vise)], "focale": f, "fstop": fs}
    if a: c["a"] = [st(*a), st(*(vise2 or vise))]
    return c


def K(*c): return {"cles": [list(x) for x in c]}   # clés lissées : K((0, v0), (0.4, v1), ...)


def devant(c, sx, sy, D):
    """Point à D studs devant la caméra du plan, décalé de sx (vers la droite) et sy (vers le haut), en fractions du demi-cadre."""
    p, v = c["de"]; f = [v[i] - p[i] for i in range(3)]; n = math.sqrt(sum(x * x for x in f)); f = [x / n for x in f]
    r = [f[1], -f[0], 0.0]; n = math.hypot(r[0], r[1]); r = [x / n for x in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    hh = D * 12 / c["focale"]; hw = hh * 9 / 16
    return [p[i] + f[i] * D + r[i] * sx * hw + u[i] * sy * hh for i in range(3)]


def jour(c, n, sx=0.36, sy=0.58, D=5.0, k=0.42):
    """Étiquette rouge « JOUR n » collée à l'écran en haut du cadre (sx, sy = centre en fractions du demi-cadre, k = part de la largeur),
    qui surgit au début du plan. Elle suit la caméra : elle ne sort pas du cadre quand la caméra avance."""
    larg = k * 2 * D * 12 / c["focale"] * 9 / 16
    return {"type": "panneau", "lignes": [[f"JOUR {n}", 150, "#ffffff"]], "pos": [0, 0, 0], "larg": larg, "fond": "#d8382c", "cadre": "#fff3da", "pied": False,
            "emission": 0.55, "ratio": 0.42, "hud": [sx, sy - 0.42 * k * 9 / 16, D], "apparait": 0.0}


def lucioles(x, y, dims=(8.0, 8.0, 8.0), n=34, z=0.3): return {"type": "lucioles", "pos": [x * M, y * M, z], "dims": list(dims), "n": n}


# ---- accessoires v4
def suit(typ, perso, dx=0.0, dz=0.0, dn=0.6, **k):
    """Accessoire accroché à la lanterne d'un perso (dx vers la droite de l'écran, dz vers le haut, dn vers la caméra, en studs)."""
    return dict({"type": typ, "suit": [perso, dx, dz, dn]}, **k)
def coeurs(perso, apparait=0.0, n=7, dims=(1.5, 0.3, 3.6), taille=0.55): return suit("coeurs", perso, 0.0, 0.45, 0.5, apparait=apparait, n=n, dims=list(dims), taille=taille)   # « quelqu'un pense à lui »
def croix(perso, apparait, taille=0.5): return suit("croix", perso, 0.0, 0.05, 0.75, apparait=apparait, taille=taille)   # la lanterne ne s'allume pas
def bulle(texte, pos, larg, queue, apparait, **k): return dict({"type": "bulle_parole", "texte": texte, "pos": pos, "larg": larg, "queue": queue, "apparait": apparait}, **k)
def exclam(c, sx, sy, D, apparait, taille=1.0, texte="!"): return {"type": "texte", "texte": texte, "pos": devant(c, sx, sy, D), "taille": taille, "couleur": "#f0a000", "emission": 0.42, "epaisseur": 0.07, "face_cam": True, "apparait": apparait}
def feuilles(x, y, dims=(14.0, 9.0, 9.0), n=8): return {"type": "feuilles", "pos": [x * M, y * M, 0.3], "dims": list(dims), "n": n, "taille": 0.55}


# ---- distribution : tenues en relief (définies une fois par perso), prénom brodé sur la poitrine
def lou(**k): return dict(dict(id="lou", avatar="red", sans=["Red Bear Beanie"], echarpe=True, lanterne=1.0, cartable="#2d5fa8", tenue=dict(veste="#b3271f", pantalon="#2d3f63", chaussures="#f1ede4", semelle="#c9c2b4", prenom="LOU")), **k)
def lou_lit(**k): return dict(dict(id="lou_lit", avatar="red", sans=["Red Bear Beanie"], tenue=dict(veste="#a9c3e6", capuche=False, poche=False, bandes=False, boutons=True, col="#f1ede4")), **k)
def malo(**k): return dict(dict(id="malo", avatar="jax", lanterne=0.0, tenue=dict(veste="#2f5391", pantalon="#4a5268", chaussures="#6b3f26", semelle="#4f2e1c", prenom="MALO")), **k)
def malo_v(**k): return dict(malo(**k), id="malo_valise", valise=True, cartable="#c9a05a")
def lea(**k): return dict(dict(id="lea", avatar="mia", lanterne=1.0, cartable="#f2c230", tenue=dict(veste="#a77fd0", pantalon="#34507f", chaussures="#f1ede4", semelle="#c9c2b4", prenom="LÉA")), **k)
def tom(**k): return dict(dict(id="tom", avatar="kai", lanterne=1.0, cartable="#d8453a", tenue=dict(veste="#2f8f6b", pantalon="#5a4634", chaussures="#2b2b33", prenom="TOM")), **k)
def nora(**k): return dict(dict(id="nora", avatar="nora", lanterne=1.0, cartable="#3f8fc4", tenue=dict(veste="#e0a52e", capuche=False, boutons=True, col="#f1ede4", bandes=False, pantalon="#6b4a3a", chaussures="#7a2f22", prenom="NORA")), **k)
def theo(**k): return dict(dict(id="theo", avatar="theo", lanterne=1.0, cartable="#57a773", tenue=dict(veste="#d9703a", pantalon="#3b4658", chaussures="#f1ede4", semelle="#c9c2b4", prenom="THÉO")), **k)
def zoe(**k): return dict(dict(id="zoe", avatar="zoe", lanterne=1.0, cartable="#e58cb0", tenue=dict(veste="#2f8f8a", capuche=False, boutons=True, col="#f1ede4", bandes=False, pantalon="#4a3f5a", chaussures="#2b2b33", prenom="ZOÉ")), **k)

# ---- poses (bras gauche = lanterne ; z + = bras gauche écarté vers l'extérieur)
TIENT = {"Left Arm": [64, 0, 6]}                   # lanterne tenue devant soi
LEVE = {"Left Arm": [160, 0, 8]}                   # lanterne brandie
MONTRE = {"Left Arm": [150, 0, 6]}                 # lanterne montrée à côté de soi
HAUT = {"Left Arm": [158, 0, -4], "Right Arm": [164, 0, 8]}
VISIERE = {"Right Arm": [158, 0, 24]}              # main en visière (ébloui) sans cacher le visage
HAUSSE = {"Left Arm": [16, 26, 0], "Right Arm": [16, -26, 0]}
GESTE = {"Right Arm": [58, 0, 22]}                 # main qui parle
GENOUX = {"Left Arm": [30, 0, 0], "Right Arm": [30, 0, 0]}        # assis, mains sur les genoux
SALUE = {"Left Arm": [150, 0, 8], "Right Arm": [166, 0, -12]}
CLIGNOTE = [[0, 1.4], [0.1, 0.25], [0.2, 1.8], [0.3, 0.25], [0.4, 1.8], [0.5, 0.25], [0.6, 2.0], [0.7, 0.3], [0.8, 2.0], [0.9, 0.3]]

# ---- lieux (en mètres)
PORTE = (-0.9, -2.6)       # devant l'entrée de l'école
BANC = (-4.75, 0.75)       # Malo assis sur le banc contre le mur de l'école, sous la plaque (face à -Y) ; sa lanterne posée à côté de lui
ROSACE = (0.0, -5.0)       # centre de la place
LIT = (-1.55, 0.5)         # pieds de Lou dans son lit (grenier)
TETE_LIT = (-1.55, 0.5 + 4.9 / M, 3.7)

J, S, MATIN, NUIT, BLEU = "place", "place_soir", "place_matin", "grenier", "place_crepuscule"
CAL = [{"type": "calendrier", "pos": [-16.5, 6.15, 7.4], "cap": 180, "titre": "SEPTEMBRE", "croix": 0, "larg": 1.0 * M}]   # affiché sur le mur, au-dessus du banc
groupe_porte = lambda **k: [lea(pos=st(0.5, -0.9), cap=-80, expr="rire", parle=True, bras=GESTE, **k), tom(pos=st(1.6, -0.7), cap=95, expr="joie", lanterne=1.0),
                            nora(pos=st(1.0, 0.1), cap=170, expr="sourire", lanterne=1.0)]
GROUPE = lambda dx=0.0, **k: [malo(pos=st(0.85 + dx, -5.0), cap=180, expr="joie", bras=LEVE, lanterne=2.6, **k), lea(pos=st(0.15 + dx, -4.5), cap=-120, expr="joie", lanterne=0.9),
                              tom(pos=st(1.6 + dx, -4.6), cap=120, expr="rire", lanterne=0.9)]
LANT_BANC = [{"type": "lanterne", "pos": [-3.85 * M, 0.72 * M, 1.62], "allumee": 0.0, "taille": 1.1}] + CAL
HAUT_REGARD = [36, 0, 0]   # tête levée vers une caméra en hauteur

plans = [
 # ---- 0 « La lanterne de Malo ne s'est jamais allumée. | Pas une seule fois. »
 # 0 : Malo soulève sa lanterne éteinte et la regarde
 P(0, 2.85, J, J, cam(*PORTE, 200, d=2.9, az=-22, h=2.0, vh=3.7, f=28, d2=2.5, h2=2.2, dr=0.27),
   [malo(pos=st(*PORTE), cap=200, expr="triste", bras={"Left Arm": K((0, [70, 0, 4]), (0.55, [122, 0, 6]))}, tete=K((0, [-12, 0, 8]), (0.55, [-5, 0, 20])), penche=5)], props=[croix("malo", 0.56)]),
 # 1 : gros plan, il ferme les yeux
 P(0, 1.32, J, J, cam(*PORTE, 200, d=1.95, az=-16, h=4.5, vh=5.0, f=38, fs=2.0, d2=1.8),
   [malo(pos=st(*PORTE), cap=200, expr=[[0, "triste"], [0.5, "triste_b"]], bras={"Left Arm": [122, 0, 6]}, tete=K((0, [-5, 0, 6]), (0.6, [-13, 0, 0])), cligne=False)]),
 # ---- 1 « Dans ma ville, chaque enfant porte une lanterne. | Elle brille quand quelqu'un pense à lui. »
 # 2 : la place vue d'en haut, tous les enfants lèvent leur lanterne vers nous
 P(1, 1.5, J, J, C((0.0, -10.6, 40.0), (0.0, -4.6, 2.0), (0.0, -10.2, 37.0), f=36, fs=0),
   [lou(pos=st(0.1, -5.3), cap=182, expr="joie", bras=SALUE, tete=HAUT_REGARD, lanterne=1.5, saut=[0.3, 2.0]),
    nora(pos=st(-1.35, -4.1), cap=195, expr="sourire", bras=LEVE, tete=HAUT_REGARD, lanterne=1.4), lea(pos=st(1.3, -3.7), cap=168, expr="joie", bras=SALUE, tete=HAUT_REGARD, lanterne=1.4, saut=[0.35, 2.3]),
    tom(pos=st(-0.4, -2.5), cap=184, expr="rire", bras=LEVE, tete=HAUT_REGARD, lanterne=1.4), theo(pos=st(-1.6, -6.5), cap=196, expr="joie", bras=SALUE, tete=HAUT_REGARD, lanterne=1.4, saut=[0.3, 1.8]),
    zoe(pos=st(1.6, -6.1), cap=166, expr="sourire", bras=LEVE, tete=HAUT_REGARD, lanterne=1.4)]),
 # 3 : deux enfants avancent vers nous, lanterne allumée à la main (caméra qui recule)
 P(1, 1.58, J, J, C((0.1, -9.6, 3.6), (0.15, -6.6, 4.3), (0.1, -11.0, 3.6), (0.15, -8.0, 4.3), f=26, fs=2.8),
   [nora(pos=[st(-0.12, -6.6), st(-0.12, -8.0)], lineaire=True, expr="sourire", bras=TIENT, lanterne=1.4),
    lea(pos=[st(1.0, -5.0), st(1.0, -6.4)], lineaire=True, expr="joie", bras=TIENT, lanterne=1.4),
    tom(pos=[st(1.75, -2.4), st(1.75, -3.6)], lineaire=True, expr="sourire", bras=TIENT, lanterne=1.4)], props=[feuilles(0.6, -6.5, n=7)]),
 # 4 : Lou lève la sienne, elle se met à briller
 P(1, 2.18, J, J, cam(3.0, -5.5, 195, d=3.0, az=-14, h=2.8, vh=4.3, f=30, fs=2.0, d2=2.75, dr=0.03),
   [lou(pos=st(3.0, -5.5), cap=195, expr=[[0, "sourire"], [0.45, "emerveille"]], bras={"Left Arm": K((0, [96, 0, 4]), (0.5, [156, 0, 6]))}, tete=K((0, [0, 0, 6]), (0.5, [5, 0, 14])),
        lanterne=[[0, 0.8], [0.35, 1.0], [0.5, 2.4], [0.62, 1.2], [0.75, 2.6], [0.9, 1.5]])], props=[coeurs("lou", 0.5)]),
 # ---- 2 « Celle de Léa clignote toute la journée. | Celle de Tom aussi. »
 P(2, 2.3, J, J, cam(-3.2, -8.0, 160, d=2.75, az=-20, h=1.4, vh=4.0, f=26, d2=2.5),
   [lea(pos=st(-3.2, -8.0), cap=160, expr="joie", bras=HAUT, lanterne=CLIGNOTE, saut=[0.45, 2.2])], props=[coeurs("lea", 0.04, n=9)]),
 P(2, 1.36, J, J, cam(5.0, -6.5, 200, d=2.4, az=-10, h=3.2, vh=4.4, f=26, fs=2.8, d2=2.2, dr=0.2),
   [tom(pos=st(5.0, -6.5), cap=200, expr="rire", bras=MONTRE, lanterne=CLIGNOTE, penche=4, saut=[0.12, 3.6])], props=[coeurs("tom", 0.0, n=8)]),
 # ---- 3 « Malo, lui, est arrivé en septembre. | Il ne parle à personne. | Et sa lanterne reste éteinte. »
 # 7 : il longe le mur de l'école avec sa valise
 P(3, 2.68, J, J, C((-4.6, -3.3, 1.5), (-6.3, -0.5, 3.5), (-1.0, -3.3, 1.5), (-2.8, -0.5, 3.5), f=28, fs=2.8),
   [malo_v(pos=[st(-6.6, -0.5), st(-3.0, -0.5)], lineaire=True, expr="inquiet", tete=[-8, 0, -14])] + groupe_porte(), props=CAL + [feuilles(-4.6, -1.8, n=9)]),
 # 8 : seul sur son banc (vu de trois quarts côté, jambes de profil), sa lanterne éteinte posée à côté de lui
 P(3, 1.52, J, J, C8 := cam(*BANC, 180, d=3.35, az=62, h=4.4, vh=3.6, f=30, fs=2.4, d2=3.2, dr=0.05),
   [malo(pos=st(*BANC), cap=180, assis=True, z=0.12, expr="triste", tete=K((0, [-4, 0, 34]), (1, [-12, 0, 40])), sans_lanterne=True)], props=LANT_BANC + [bulle("...", devant(C8, 0.5, 0.42, 10.2), 1.45, -1, 0.22)]),
 # 9 : de l'autre côté, plus près : il baisse la tête et ferme les yeux, la lanterne éteinte à côté de lui
 P(3, 2.1, J, J, cam(*BANC, 180, d=2.2, az=-35, h=4.5, vh=4.75, f=32, fs=2.6, d2=2.05, dr=0.27),
   [malo(pos=st(*BANC), cap=180, assis=True, z=0.12, expr=[[0, "triste"], [0.62, "triste_b"]], tete=K((0, [-6, 0, -8]), (0.7, [-18, 0, -12])), sans_lanterne=True, cligne=False)],
   props=LANT_BANC),
 # ---- 4 « Un soir, dans mon lit, j'ai décidé un truc. | Avant de dormir, je penserais à lui. | Chaque soir. »
 # 10 : la lune à la fenêtre du grenier, puis Lou dans son lit
 P(4, 3.22, NUIT, NUIT, C((0.35, -1.7, 1.9 * M), (0.4, 2.6, 2.0 * M), (0.0, 0.45, 9.6), (-1.5, 1.55, 3.0), f=26, fs=0),
   [lou_lit(pos=st(*LIT), cap=180, couche=2.8, expr=[[0, "pensif"], [0.75, "determine"]], bras={"Left Arm": [24, 0, -4], "Right Arm": [24, 0, 4]})]),
 # 11 : vu d'en haut, il pense à Malo (bulle)
 P(4, 2.36, NUIT, NUIT, C11 := C((TETE_LIT[0] + 0.7, TETE_LIT[1] - 0.95, 8.2), (TETE_LIT[0] + 0.24, TETE_LIT[1] + 0.06, 4.1), (TETE_LIT[0] + 0.66, TETE_LIT[1] - 0.86, 7.9), f=22, fs=3.5),
   [lou_lit(pos=st(*LIT), cap=180, couche=2.8, expr=[[0, "pensif"], [0.35, "sourire"]], cligne=False, bras={"Left Arm": [24, 0, -4], "Right Arm": [24, 0, 4]})],
   props=[{"type": "bulle", "pos": devant(C11, 0.42, 0.44, 4.3), "image": os.path.join(VIS, "_malo_bulle.png"), "taille": 1.0, "face_cam": True, "apparait": 0.22},
          {"type": "lumiere", "pos": [(TETE_LIT[0] + 0.45) * M, (TETE_LIT[1] - 0.1) * M, 6.6], "energie": 260, "couleur": "#ffb878", "rayon": 0.9, "sans_ombre": True}]),
 # 12 : très gros plan, il s'endort en souriant
 P(4, 0.96, NUIT, NUIT, C12 := C((TETE_LIT[0] + 0.1, TETE_LIT[1] - 0.85, TETE_LIT[2] + 0.98 * M), (TETE_LIT[0], TETE_LIT[1] - 0.03, TETE_LIT[2]),
                          (TETE_LIT[0] + 0.08, TETE_LIT[1] - 0.76, TETE_LIT[2] + 0.88 * M), f=30, fs=2.4),
   [lou_lit(pos=st(*LIT), cap=180, couche=2.8, expr=[[0, "sourire"], [0.4, "endormi"]], cligne=False, bras={"Left Arm": [24, 0, -4], "Right Arm": [24, 0, 4]})],
   props=[{"type": "lumiere", "pos": [(TETE_LIT[0] + 0.45) * M, (TETE_LIT[1] - 0.1) * M, 6.6], "energie": 260, "couleur": "#ffb878", "rayon": 0.9, "sans_ombre": True}]),
 # ---- 5 « Le premier matin, rien. | Le deuxième, une toute petite lueur. »
 # 13 : il lève sa lanterne, attend, rien ; il la baisse
 P(5, 2.4, J, MATIN, C13 := cam(*PORTE, 160, d=2.9, az=-22, h=2.0, vh=3.7, f=28, d2=2.6, dr=0.24),
   [malo(pos=st(*PORTE), cap=160, expr=[[0, "pensif"], [0.6, "triste"]], bras={"Left Arm": K((0, [70, 0, 4]), (0.28, [140, 0, 6]), (0.6, [140, 0, 6]), (0.9, [40, 0, 0]))},
         tete=K((0, [-6, 0, 8]), (0.28, [0, 0, 20]), (0.6, [0, 0, 20]), (0.9, [-16, 0, 4])), penche=K((0, 2), (0.6, 2), (0.9, 9)))], props=[jour(C13, 1), croix("malo", 0.5), feuilles(-0.9, -2.0, dims=(12.0, 8.0, 9.0), n=6)]),
 # 14 : la lanterne au premier plan, une lueur minuscule s'allume
 P(5, 1.1, J, MATIN, C14 := cam(*PORTE, 160, d=2.35, az=18, h=3.6, vh=4.25, f=35, fs=2.0, d2=2.15, dr=0.26),
   [malo(pos=st(*PORTE), cap=160, expr=[[0, "triste"], [0.5, "choc"]], bras=MONTRE, tete=[2, 0, 22], cligne=False,
         lanterne=K((0, 0.0), (0.3, 0.0), (0.45, 0.14), (0.6, 0.04), (0.8, 0.18), (1, 0.12)))], props=[jour(C14, 2, sx=0.34, sy=0.62, k=0.38), suit("eclat", "malo", -0.12, 0.3, 0.7, apparait=0.42, duree=0.45, taille=0.6)]),
 # 15 : son visage, émerveillé
 P(5, 1.6, J, MATIN, cam(*PORTE, 160, d=1.95, az=-12, h=4.6, vh=4.95, f=38, fs=2.0, d2=1.8, dr=0.12),
   [malo(pos=st(*PORTE), cap=160, expr=[[0, "choc"], [0.3, "emerveille"], [0.78, "sourire"]], bras=MONTRE, tete=[3, 0, 16], cligne=False,
         lanterne=K((0, 0.14), (0.3, 0.24), (0.5, 0.16), (0.75, 0.3), (1, 0.26)))]),
 # ---- 6 « Au bout d'une semaine, sa lanterne brillait si fort | que toute l'école l'a vue. » (crépuscule : c'est la lanterne qui éclaire)
 # 16 : contre-plongée, Malo brandit sa lanterne
 P(6, 1.5, J, BLEU, C16 := cam(*ROSACE, 190, d=2.9, az=-16, h=0.9, vh=4.4, f=22, fs=3.2, d2=2.6, dr=0.15),
   [malo(pos=st(*ROSACE), cap=190, expr=[[0, "emerveille"], [0.5, "joie"]], bras={"Left Arm": K((0, [100, 0, 4]), (0.7, [168, 0, 6]))}, tete=K((0, [4, 0, 10]), (0.7, [10, 0, 16])),
         lanterne=K((0, 1.4), (0.5, 2.4), (1, 3.4)), lanterne_lum=6)], props=[jour(C16, 7, sx=0.36, sy=0.6), lucioles(*ROSACE), {"type": "onde", "pos": [0.0, -5.0 * M, 0.3], "cles": [0.42, 1.0, 9.0, 9.0]}, {"type": "onde", "pos": [0.0, -5.0 * M, 0.3], "cles": [0.64, 1.0, 6.0, 7.0]}]),
 # 17 : son visage dans la lumière, la lanterne pétille
 P(6, 1.2, J, BLEU, cam(*ROSACE, 190, d=2.25, az=-14, h=3.9, vh=4.4, f=32, fs=2.2, d2=2.1, dr=0.3),
   [malo(pos=st(*ROSACE), cap=190, expr=[[0, "joie"], [0.5, "rire"]], bras={"Left Arm": [168, 0, 6]}, tete=K((0, [6, 0, 12]), (1, [10, 0, 20])), lanterne=K((0, 3.4), (0.5, 4.0), (1, 3.6)), lanterne_lum=4, cligne=False)], props=[lucioles(*ROSACE), coeurs("malo", 0.0, n=6)]),
 # 18 : toute l'école, éblouie (pyramide de visages vue d'en haut)
 P(6, 1.64, J, BLEU, C18 := C((0.15, -5.3, 6.4), (0.0, -8.5, 4.1), (0.15, -5.6, 6.4), f=26, fs=4.0),
   [lea(pos=st(0.0, -8.0), cap=0, expr="emerveille", tete=[12, 0, 0], penche=-5, lanterne=0.8), tom(pos=st(0.78, -8.8), cap=8, expr="choc", tete=[10, 0, 0], lanterne=0.8, saut=[0.2, 2.2]),
    nora(pos=st(-0.78, -8.8), cap=-8, expr="emerveille", tete=[10, 0, 0], lanterne=0.8), theo(pos=st(0.25, -9.7), cap=0, expr="choc", bras=VISIERE, lanterne=0.8),
    zoe(pos=st(-1.2, -9.8), cap=-10, expr="joie", bras=HAUT, lanterne=0.8, saut=[0.35, 2.0]), lou(pos=st(1.45, -9.9), cap=10, expr="sourire", lanterne=1.0)],
   props=[{"type": "lumiere", "pos": [0.2 * M, -5.9 * M, 5.0], "energie": K((0, 2600), (0.4, 4200), (0.7, 3400), (1, 4200)), "couleur": "#ffd6a0", "rayon": 1.2},
          lucioles(0.0, -8.0, dims=(9.0, 7.0, 7.5), n=36), bulle("Oh !", devant(C18, -0.52, 0.5, 8.6), 1.05, -1, 0.1, emission=0.07), bulle("Waouh !", devant(C18, 0.3, 0.66, 8.6), 1.6, 1, 0.32, emission=0.07)]),
 # ---- 7 « Les autres se sont mis à lui parler. | Pour savoir qui pensait à lui. »
 P(7, 1.8, J, J, cam(0.0, -5.6, 180, d=4.2, az=5, h=3.0, vh=4.0, f=26, fs=2.8, d2=3.9),
   [malo(pos=st(0.0, -5.6), cap=180, expr=[[0, "timide"], [0.5, "sourire"]], bras={"Left Arm": [50, 0, -10]}, tete=K((0, [0, 0, -16]), (0.4, [0, 0, -16]), (0.75, [0, 0, 14])), lanterne=2.2),
    lea(pos=st(-0.8, -5.0), cap=195, expr="joie", parle=True, penche=6, cote=-12, tete=[0, 0, 20], lanterne=0.9),
    tom(pos=st(0.8, -5.0), cap=165, expr="rire", penche=6, cote=12, tete=[0, 0, -20], lanterne=0.9)],
   props=[bulle("Salut !", [-1.9, -5.0 * M, 8.25], 2.5, -1, 0.1), bulle("Ça va ?", [1.95, -5.0 * M, 9.0], 2.5, 1, 0.48)]),
 P(7, 1.8, J, J, cam(-0.8, -5.0, 195, d=2.3, az=-12, h=4.6, vh=5.45, f=36, fs=2.0, d2=2.15),
   [lea(pos=st(-0.8, -5.0), cap=195, expr=[[0, "pensif"], [0.5, "malicieux"]], tete=[[0, 0, -16], [0, 0, 16]], lanterne=0.9),
    malo(pos=st(0.0, -5.6), cap=180, expr="timide", bras={"Left Arm": [50, 0, -10]}, lanterne=2.2), tom(pos=st(0.8, -5.0), cap=165, expr="sourire", lanterne=0.9)],
   props=[{"type": "texte", "texte": "?", "pos": [-0.8 * M + 0.15, -5.0 * M - 0.3, 7.25], "taille": 1.7, "couleur": "#d98f00", "emission": 0.12, "face_cam": True, "apparait": 0.42}]),
 # ---- 8 « Il ne le saura jamais. | Et c'est très bien comme ça. »
 P(8, 1.36, J, S, C((0.25, -11.5, 4.9), (-0.05, -9.0, 4.75), (0.25, -12.2, 4.9), (-0.05, -9.7, 4.75), f=32, fs=2.2),
   [lou(pos=[st(-0.25, -8.8), st(-0.25, -9.5)], cap=180, lineaire=True, expr="sourire", lanterne=1.0)] + GROUPE()),
 P(8, 1.68, J, S, C22 := cam(-0.25, -9.5, 180, d=1.95, az=-8, h=4.7, vh=5.1, f=40, fs=1.8, d2=1.8),
   [lou(pos=st(-0.25, -9.5), cap=180, expr=[[0, "sourire"], [0.38, "clin"]], cligne=False, tete=[0, 0, -6], lanterne=1.0)] + GROUPE(),
   props=[{"type": "eclat", "pos": devant(C22, 0.58, 0.02, 5.3), "taille": 0.5, "apparait": 0.38, "duree": 0.5}]),
 # ---- 9 « Envoie cette vidéo à quelqu'un, | pour qu'il sache que tu penses à lui. »
 # 23 : Lou nous parle, sa lanterne se met à briller
 P(9, 2.3, J, S, C23 := cam(-0.25, -9.5, 180, d=2.7, az=-14, h=3.0, vh=4.4, f=30, fs=2.2, d2=2.45, dr=0.18),
   [lou(pos=st(-0.25, -9.5), cap=180, expr="sourire", parle=True, bras={"Left Arm": K((0, [70, 0, 4]), (0.55, [128, 0, 10]))}, lanterne=K((0, 1.0), (0.5, 1.5), (0.85, 2.6)))],
   props=[{"type": "enveloppe", "pos": devant(C23, 0.5, 0.58, 7.2), "taille": 0.62, "apparait": 0.3, "flotte": 0.12}]),
 # 24 : Malo au milieu de ses nouveaux amis, toutes les lanternes brillent
 P(9, 1.71, J, S, C((1.0, -7.7, 7.7), (1.12, -4.9, 4.2), (1.0, -7.3, 7.5), f=26, fs=3.2),
   [malo(pos=st(0.85, -5.0), cap=180, expr=[[0, "joie"], [0.5, "rire"]], bras=LEVE, tete=[22, 0, 6], lanterne=K((0, 2.4), (0.5, 3.2), (1, 2.8))),
    lea(pos=st(0.22, -4.15), cap=188, expr="joie", tete=[22, 0, 0], lanterne=1.2, saut=[0.35, 2.0]), tom(pos=st(1.48, -4.15), cap=172, expr="rire", tete=[22, 0, 0], lanterne=1.2, saut=[0.3, 2.4]),
    nora(pos=st(0.8, -3.0), cap=180, expr="joie", bras=HAUT, tete=[24, 0, 0], lanterne=1.2, saut=[0.4, 1.8]),
    theo(pos=st(-0.5, -2.9), cap=186, expr="joie", tete=[22, 0, 0], lanterne=1.2), zoe(pos=st(2.1, -2.9), cap=174, expr="sourire", tete=[22, 0, 0], lanterne=1.2)],
   props=[lucioles(0.85, -5.0, dims=(9.0, 7.0, 8.0), n=40), {"type": "confettis", "pos": [0.95 * M, -4.63 * M, 0.5], "dims": [11.0, 5.5, 9.5], "n": 120, "taille": 0.3}]),
]
SONS = [dict(plan=2, frac=0.1, son="pop", vol=0.3), dict(plan=4, frac=0.45, son="sparkle", vol=0.45), dict(plan=5, frac=0.0, son="lanterne_clignote", vol=0.4),
        dict(plan=6, frac=0.0, son="lanterne_clignote", vol=0.3), dict(plan=11, frac=0.22, son="pop", vol=0.4), dict(plan=13, frac=0.02, son="pop", vol=0.3), dict(plan=14, frac=0.02, son="pop", vol=0.3), dict(plan=14, frac=0.4, son="lueur", vol=0.25), dict(plan=16, frac=0.02, son="pop", vol=0.3),
        dict(plan=16, frac=0.0, son="embrasement", vol=0.24), dict(plan=17, frac=0.0, son="sparkle", vol=0.4), dict(plan=20, frac=0.42, son="pop", vol=0.45),
        dict(plan=22, frac=0.38, son="chime", vol=0.35), dict(plan=0, frac=0.56, son="pop", vol=0.4), dict(plan=8, frac=0.22, son="pop", vol=0.3), dict(plan=13, frac=0.5, son="pop", vol=0.35),
        dict(plan=18, frac=0.1, son="pop", vol=0.3), dict(plan=18, frac=0.32, son="pop", vol=0.3), dict(plan=19, frac=0.1, son="pop", vol=0.35), dict(plan=19, frac=0.48, son="pop", vol=0.35), dict(plan=23, frac=0.3, son="pop", vol=0.4), dict(plan=23, frac=0.6, son="chime", vol=0.5), dict(plan=24, frac=0.0, son="sparkle", vol=0.35)]
json.dump({"motsCles": ["lanterne", "Malo", "brille", "pense", "lui", "école", "allumée", "soir", "lueur", "jamais"], "plans": plans, "sons": SONS}, open(out, "w"), ensure_ascii=False, indent=0)
print(len(plans), "plans")
