# Épisode 4 « La lanterne de Malo », découpage v5 : la mise en scène refaite d'après le relevé plan par plan de Moussa City (400 plans).
# Ce qui change par rapport à la v4 (dont l'image était validée, mais « trop de gros plans, on voit rarement ce qu'il y a autour ») :
#   - échelles : 15 plans larges ou d'ensemble où le personnage est petit dans la ville, 5 plans moyens, 2 inserts, 3 gros plans de visage ;
#   - lieux : la Grand-Rue en perspective jusqu'à la tour de la Grande Lanterne (ville.py), la place, le grenier, la rue le soir ;
#   - un événement par plan (un cœur qui vole jusqu'à la lanterne, un ballon, des enfants qui accourent, la tour qui s'embrase) ;
#   - caméra : reculs, grues, travellings de côté, suivis ; décor net derrière les personnages (peu de flou) ;
#   - jeu : marches, courses, demi-tours, regards qui bougent (« sourire-g », « triste-bas »…), 2 à 3 expressions par plan.
#   python3 ep4-roblox-v5.py PLAN_SORTIE.json
# Unités du fichier : mètres pour x, y (convertis en studs, M = 3,4) ; hauteurs en studs (perso ≈ 6,3 avec les cheveux, yeux ≈ 4,9).
# Optique : demi-hauteur du cadre en studs = d(m) × 3,4 × 12 / focale ; demi-largeur = × 9/16. Caméra tournée vers +Y : +X à droite de l'écran.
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


# ---- outils v5
def CK(*cles, f=28, fs=0):
    """Caméra en plusieurs étapes : CK((frac, (x, y, z), (vx, vy, vz)), ...) ; x, y en mètres, z en studs."""
    k = [[c[0], [st(*c[1]), st(*c[2])]] for c in cles]
    return {"de": k[0][1], "cles": k, "focale": f, "fstop": fs}
def fin_cam(c): return {"de": c["cles"][-1][1], "focale": c["focale"]}     # la caméra telle qu'elle est à la fin du plan (pour devant())
def trajet(*cles): return {"cles": [[c[0], st(c[1], c[2])] for c in cles]}  # trajet((frac, x, y), ...) : le perso marche d'une clé à l'autre
def va(x0, y0, x1, y1): return [st(x0, y0), st(x1, y1)]
def Kp(*c): return {"cles": [[x[0], [x[1] * M, x[2] * M, x[3]]] for x in c]}   # trajet d'accessoire : Kp((frac, x, y, z), ...)
def etiquette(c, texte, sx=0.3, sy=0.6, D=5.0, k=0.6, px=104, ratio=0.3):
    """Étiquette rouge collée à l'écran (comme « JOUR n ») avec un texte libre."""
    larg = k * 2 * D * 12 / c["focale"] * 9 / 16
    return {"type": "panneau", "lignes": [[texte, px, "#ffffff"]], "pos": [0, 0, 0], "larg": larg, "fond": "#d8382c", "cadre": "#fff3da", "pied": False,
            "emission": 0.55, "ratio": ratio, "hud": [sx, sy - ratio * k * 9 / 16, D], "apparait": 0.0}
def coeur_vole(cles, apparait, disparait, taille=0.75): return {"type": "coeur", "pos": cles["cles"][0][1], "trajet": cles, "apparait": apparait, "disparait": disparait, "taille": taille}
def salue(n=4, x=152): return K(*[(k / (2 * n), [x, 0, -22 if k % 2 == 0 else 20]) for k in range(2 * n + 1)])   # bras droit qui fait coucou

# ---- figurants (enfants) et adultes
def ben(**k): return dict(dict(id="ben", avatar="ben", lanterne=1.0, cartable="#7a5ab0", tenue=dict(veste="#3f8fc4", capuche=False, pantalon="#5a4634", chaussures="#f1ede4", semelle="#c9c2b4")), **k)
def dex(**k): return dict(dict(id="dex", avatar="dex", lanterne=1.0, cartable="#f2c230", tenue=dict(veste="#d8453a", pantalon="#2b2b33", chaussures="#f1ede4", semelle="#c9c2b4")), **k)
def milo(**k): return dict(dict(id="milo", avatar="milo", lanterne=1.0, cartable="#d8453a", tenue=dict(veste="#7a5ab0", pantalon="#8a8f98", chaussures="#c9553f")), **k)
def remy(**k): return dict(dict(id="remy", avatar="remy", lanterne=1.0, cartable="#3f8fc4", tenue=dict(veste="#57a773", capuche=False, boutons=True, col="#f1ede4", bandes=False, pantalon="#3b4658", chaussures="#2b2b33")), **k)
def maitresse(**k): return dict(dict(id="maitresse", avatar="teacher", echelle=1.22), **k)
def maman(**k): return dict(dict(id="maman", avatar="mom", echelle=1.22), **k)
def mamie(**k): return dict(dict(id="mamie", avatar="grandma", echelle=1.15), **k)
E = dict(bras=TIENT, lanterne=1.35)      # un enfant qui marche, lanterne allumée à la main

# ---- lieux v5 (mètres)
RUE0 = (0.2, -52.0)        # Malo au milieu de la Grand-Rue (plans 0 et 1)
MAT = (-2.2, -4.2)         # Malo devant l'école, le matin
COIN = (0.9, -24.5)        # Lou au bord de la place, à l'entrée de la rue
TOUR_Y = -97.0

# la foule qui remonte la Grand-Rue vers l'école (plans larges) : x, y de départ, longueur de marche
def passants(liste, d=4.0, **k):
    return [p(pos=va(x, y, x, y + d), lineaire=True, expr=e, **dict(E, **k)) for p, x, y, e in liste]

GRENIER_BRAS = {"Left Arm": [24, 0, -4], "Right Arm": [24, 0, 4]}
# calendrier du grenier (plan 13) : centre, largeur, et centre de chaque case (même tracé que accessoires.calendrier_soirs)
CALX, CALZ, CALL = -0.66 * M, 6.2, 2.3
def case(j, cols=3, jours=6, Wp=600, Hp=760):
    rangs = (jours + cols - 1) // cols; cw, ch = (Wp - 60) / cols, (Hp - 128 - 50) / rangs
    x0, y0 = 30 + (j % cols) * cw, 128 + 26 + (j // cols) * ch
    return [CALX + ((x0 + cw / 2) - Wp / 2) / Wp * CALL, 2.6 * M - 0.72, CALZ - ((y0 + ch / 2 + 12) - Hp / 2) / Wp * CALL]

# ---- caméras nommées (accessoires placés par rapport au cadre)
C0 = CK((0, (-0.12, -50.15, 2.5), (-0.24, -51.47, 1.75)), (0.14, (-0.12, -50.15, 2.5), (-0.24, -51.47, 1.75)), (0.86, (1.1, -44.4, 7.2), (0.15, -52.0, 4.2)), (1, (1.15, -44.0, 7.5), (0.15, -52.0, 4.3)), f=24, fs=5.6)
C7 = C((0.95, -76.6, 2.0), (0.25, -62.0, 7.6), (0.7, -73.8, 5.6), (0.25, -58.5, 8.6), f=24, fs=0)
C9 = cam(*BANC, 180, d=3.5, az=64, h=4.3, vh=3.7, f=28, fs=4.0, d2=3.25, az2=52, dr=0.05)
C10 = CK((0, (1.0, -40.2, 2.2), (0.0, -75.0, 15.0)), (0.2, (1.0, -40.6, 2.6), (0.0, -75.0, 16.0)), (0.55, (1.6, -45.2, 15.0), (-2.5, -58.0, 26.0)), (1, (3.0, -46.4, 44.5), (-5.0, -47.2, 47.2)), f=24, fs=0)
C12 = C((TETE_LIT[0] + 0.7, TETE_LIT[1] - 0.95, 8.2), (TETE_LIT[0] + 0.24, TETE_LIT[1] - 0.17, 4.1), (TETE_LIT[0] + 0.66, TETE_LIT[1] - 0.86, 7.9), f=22, fs=3.5)   # visée basse : le visage reste au-dessus des sous-titres
C14 = cam(*MAT, 200, d=5.5, az=-20, h=2.2, vh=4.4, f=26, fs=0, d2=5.0, dr=0.35)
C15 = C((-0.72, -5.70, 4.35), (-1.67, -4.19, 4.25), (-0.80, -5.57, 4.33), f=40, fs=1.8)
C17 = CK((0, (0.75, -7.9, 1.0), (0.1, -5.0, 4.7)), (0.3, (0.7, -7.7, 1.1), (0.1, -5.0, 4.9)), (1, (2.4, -17.0, 30.0), (0.0, -3.6, 5.0)), f=22, fs=0)
C22 = cam(*COIN, 0, d=3.1, az=-10, h=4.0, vh=4.9, f=30, fs=4.0, d2=2.85)
LUM_VISAGE = lambda e: {"type": "lumiere", "pos": [-5.6, -14.4, 4.4], "energie": e, "couleur": "#ffb45a", "rayon": 0.4, "sans_ombre": True}

plans = [
 # ======== 0 « La lanterne de Malo ne s'est jamais allumée. | Pas une seule fois. »
 # 0 : insert sur sa lanterne éteinte (croix), puis la caméra recule et monte : Malo, seul et immobile au milieu de la Grand-Rue,
 #     pendant que tous les autres remontent vers l'école avec leur lanterne allumée ; la Grande Lanterne brille au bout de la rue
 P(0, 2.85, J, J, C0,
   [malo(pos=st(*RUE0), cap=0, expr=[[0, "triste-bas"], [0.55, "soupir"]], bras=TIENT, tete=K((0, [-14, 0, 6]), (0.6, [-19, 0, 3])), penche=K((0, 3), (0.7, 8)))] +
   passants([(lea, -1.3, -56.6, "rire"), (tom, -2.0, -57.3, "joie"), (nora, 1.6, -56.9, "sourire"), (zoe, -0.5, -61.6, "joie"), (dex, 0.7, -66.0, "sourire"), (milo, -1.5, -67.6, "rire"),
             (remy, 1.9, -71.0, "sourire"), (ben, -0.7, -74.2, "joie")]) +
   [theo(pos=va(2.2, -62.5, 2.2, -54.6), lineaire=True, court=True, expr="rire", **E)],
   props=[croix("malo", 0.07), feuilles(0.2, -50.5, dims=(18.0, 26.0, 12.0), n=12)], grande=1.5),
 # 1 : plan rapproché (1 des 3 gros plans) : il regarde sa lanterne, soupire, ferme les yeux ; la tour brille dans son dos
 P(0, 1.32, J, J, cam(*RUE0, 0, d=2.6, az=-14, h=2.6, vh=4.5, f=32, fs=2.8, d2=2.35, az2=-8, dr=0.12),
   [malo(pos=st(*RUE0), cap=0, expr=[[0, "triste-bas"], [0.35, "soupir"], [0.75, "triste_b"]], cligne=False, bras={"Left Arm": K((0, [96, 0, 6]), (0.6, [56, 0, 3]))},
         tete=K((0, [-8, 0, 6]), (0.8, [-17, 0, 2])), penche=7)] +
   passants([(zoe, -0.9, -57.8, "joie"), (dex, 1.3, -62.2, "sourire"), (milo, -1.6, -63.8, "rire"), (remy, 1.9, -67.2, "sourire")], d=1.7), grande=1.5),
 # ======== 1 « Dans ma ville, chaque enfant porte une lanterne. | Elle brille quand quelqu'un pense à lui. »
 # 2 : vue d'ensemble de la Grand-Rue depuis les toits, la caméra descend : dix enfants remontent vers l'école, lanterne à la main
 P(1, 1.5, J, J, CK((0, (-1.6, -30.5, 40.0), (0.4, -60.0, 6.0)), (1, (-1.1, -35.5, 32.0), (0.3, -66.0, 7.0)), f=24, fs=0),
   passants([(lou, 0.4, -47.0, "joie"), (nora, -1.2, -49.5, "sourire"), (tom, 1.5, -51.0, "rire"), (lea, -0.3, -54.0, "joie"), (theo, 2.0, -57.5, "sourire"), (zoe, -1.9, -59.0, "joie"),
             (dex, 0.7, -62.0, "sourire"), (milo, -0.9, -66.0, "rire"), (ben, 1.6, -69.0, "joie"), (remy, -0.2, -73.0, "sourire")], d=2.0) +
   [maman(pos=st(-3.3, -48.6), cap=-90, expr="sourire", bras={"Right Arm": salue(3)}), mamie(pos=st(3.0, -52.2), cap=90, expr="sourire")], grande=1.4),
 # 3 : travelling de côté à hauteur d'enfant : Lou, Tom et Nora marchent, les boutiques défilent derrière eux
 P(1, 1.58, J, J, C((-2.5, -58.4, 2.8), (1.0, -60.1, 4.4), (-2.5, -56.2, 2.8), (1.0, -57.9, 4.4), f=24, fs=0),
   [lou(pos=va(1.0, -59.8, 1.0, -57.6), lineaire=True, expr=[[0, "joie"], [0.5, "sourire-d"]], tete=[0, 0, 30], bras={"Left Arm": K((0, [46, 0, 6]), (0.6, [58, 0, 6]))}, lanterne=1.5),
    tom(pos=va(2.0, -61.0, 2.0, -58.8), lineaire=True, expr="rire", parle=True, tete=[0, 0, 24], **E),
    nora(pos=va(0.1, -62.1, 0.1, -59.9), lineaire=True, expr="sourire-g", tete=[0, 0, 20], **E),
    mamie(pos=st(3.0, -57.6), cap=90, expr="sourire", bras={"Right Arm": salue(2)})], props=[feuilles(0.3, -58.6, n=7)]),
 # 4 : la règle, montrée : Maman fait signe depuis la boulangerie, un cœur vole jusqu'à la lanterne de Lou, qui se met à briller
 P(1, 2.18, J, J, C((2.3, -41.0, 3.0), (-0.42, -46.6, 4.3), (2.05, -41.5, 3.2), f=24, fs=8.0),
   [lou(pos=st(0.9, -45.0), cap=vers((0.9, -45.0), (2.3, -41.0)), expr=[[0, "sourire"], [0.5, "surpris-bd"], [0.72, "joie"]], bras={"Left Arm": K((0, [64, 0, 6]), (0.5, [64, 0, 6]), (0.75, [118, 0, 8]))},
        tete=K((0, [0, 0, 0]), (0.45, [0, 0, 0]), (0.58, [-14, 0, 30]), (0.8, [0, 0, 6])), lanterne=K((0, 0.9), (0.48, 0.9), (0.56, 2.8), (0.7, 1.6), (0.85, 2.6), (1, 2.0))),
    maman(pos=st(-2.5, -48.2), cap=-62, expr="joie", bras={"Right Arm": salue(4)}),
    tom(pos=va(-0.9, -54.5, -0.9, -51.6), lineaire=True, expr="rire", **E), nora(pos=va(0.3, -56.0, 0.3, -53.1), lineaire=True, expr="sourire", **E)],
   props=[coeur_vole(Kp((0, -2.3, -47.9, 8.8), (0.08, -2.3, -47.9, 8.8), (0.3, -0.9, -46.3, 9.2), (0.5, 0.66, -44.36, 2.2)), 0.08, 0.52, taille=1.6), coeurs("lou", 0.56)]),
 # ======== 2 « Celle de Léa clignote toute la journée. | Celle de Tom aussi. »
 # 5 : sur la place, Léa saute au milieu de ses amis, sa lanterne clignote ; la caméra tourne autour d'elle, l'école derrière
 P(2, 2.3, J, J, cam(*ROSACE, 180, d=5.4, az=-30, h=1.8, vh=4.6, f=24, fs=0, d2=4.9, az2=6),
   [lea(pos=st(*ROSACE), cap=180, expr=[[0, "joie"], [0.5, "rire"]], bras=HAUT, lanterne=CLIGNOTE, saut=[0.55, 2.2]),
    nora(pos=st(-1.9, -3.9), cap=vers((-1.9, -3.9), ROSACE), expr="rire", bras=SALUE, lanterne=1.2, saut=[0.2, 2.6]), zoe(pos=st(1.8, -4.2), cap=vers((1.8, -4.2), ROSACE), expr="joie", bras=HAUT, lanterne=1.2, saut=[0.3, 1.9]),
    dex(pos=st(1.1, -2.5), cap=vers((1.1, -2.5), ROSACE), expr="sourire", lanterne=1.2, bras=TIENT), tom(pos=st(-0.9, -2.6), cap=vers((-0.9, -2.6), ROSACE), expr="rire", lanterne=1.2, bras=SALUE, saut=[0.25, 2.3]),
    maitresse(pos=st(0.3, 0.9), cap=180, expr="sourire")], props=[coeurs("lea", 0.04, n=9)]),
 # 6 : Tom court derrière le ballon, sa lanterne clignote ; travelling de côté le long de la place
 P(2, 1.36, J, J, C((-3.6, -13.2, 2.0), (-4.6, -9.0, 3.8), (1.4, -13.2, 2.0), (0.9, -8.4, 3.8), f=24, fs=0),
   [tom(pos=va(-5.0, -9.0, 0.6, -8.4), lineaire=True, court=True, expr="rire", tete=[6, 0, -38], bras=TIENT, lanterne=CLIGNOTE),
    theo(pos=va(-6.9, -9.6, -1.5, -9.0), lineaire=True, court=True, expr="joie", tete=[6, 0, -30], **E),
    milo(pos=st(4.8, -8.2), cap=90, expr="determine", bras={"Left Arm": [40, 50, 0], "Right Arm": [40, -50, 0]}, lanterne=1.2),
    lea(pos=st(2.2, -0.9), cap=vers((2.2, -0.9), (3.0, -0.7)), expr="rire", parle=True, bras=GESTE, lanterne=1.2), nora(pos=st(3.05, -0.7), cap=vers((3.05, -0.7), (2.2, -0.9)), expr="joie", lanterne=1.2, saut=[0.4, 2.0]),
    maitresse(pos=st(0.3, 0.9), cap=180, expr="sourire")],
   props=[{"type": "ballon", "trajet": Kp((0, -4.0, -8.9, 0.1), (0.22, -2.5, -8.75, 1.5), (0.44, -1.1, -8.6, 0.1), (0.64, 0.2, -8.5, 1.0), (0.84, 1.5, -8.4, 0.1), (1, 2.5, -8.3, 0.5))}, coeurs("tom", 0.0, n=8)]),
 # ======== 3 « Malo, lui, est arrivé en septembre. | Il ne parle à personne. | Et sa lanterne reste éteinte. »
 # 7 : de dos, tout petit dans la grande rue : il remonte seul vers l'école avec sa valise, les feuilles tombent
 P(3, 2.68, J, J, C7,
   [malo_v(pos=va(0.3, -70.0, 0.3, -66.6), lineaire=True, expr="inquiet", tete=K((0, [0, 0, 22]), (0.5, [4, 0, -24]), (1, [2, 0, 10]))),
    lea(pos=st(-1.2, -55.0), cap=-110, expr="rire", parle=True, bras=GESTE, lanterne=1.3, saut=[0.2, 2.0]), tom(pos=st(-0.1, -54.3), cap=110, expr="joie", lanterne=1.3),
    nora(pos=st(-0.7, -53.3), cap=180, expr="sourire", lanterne=1.3), zoe(pos=va(1.6, -50.0, 1.6, -46.6), lineaire=True, expr="joie", **E), theo(pos=va(2.3, -51.2, 2.3, -47.8), lineaire=True, expr="sourire", **E)],
   props=[etiquette(C7, "SEPTEMBRE"), feuilles(0.3, -66.5, dims=(18.0, 34.0, 13.0), n=16)]),
 # 8 : la place vue d'en haut : deux bandes qui discutent, la caméra plonge et va chercher Malo, seul sur son banc
 P(3, 1.52, J, J, CK((0, (2.6, -13.4, 27.5), (-1.3, -4.6, 2.0)), (0.25, (2.3, -12.8, 26.6), (-1.5, -4.3, 2.0)), (1, (-1.0, -5.6, 17.0), (-4.6, 0.55, 3.2)), f=24, fs=0),
   [malo(pos=st(*BANC), cap=180, assis=True, z=0.12, expr="triste-bas", tete=[-12, 0, 10], sans_lanterne=True),
    lea(pos=st(-0.2, -5.3), cap=vers((-0.2, -5.3), (0.6, -5.0)), expr="rire", parle=True, bras=GESTE, lanterne=1.3), tom(pos=st(1.3, -5.5), cap=vers((1.3, -5.5), (0.6, -5.0)), expr="joie", lanterne=1.3, saut=[0.2, 2.2]),
    nora(pos=st(0.7, -4.1), cap=vers((0.7, -4.1), (0.6, -5.0)), expr="rire", lanterne=1.3),
    theo(pos=st(-2.5, -7.1), cap=vers((-2.5, -7.1), (-2.0, -7.9)), expr="joie", lanterne=1.3, saut=[0.5, 2.0]), zoe(pos=st(-1.25, -7.8), cap=vers((-1.25, -7.8), (-2.0, -7.9)), expr="rire", parle=True, lanterne=1.3),
    dex(pos=st(-2.3, -8.7), cap=vers((-2.3, -8.7), (-2.0, -7.9)), expr="sourire", lanterne=1.3), maitresse(pos=st(0.3, 0.9), cap=180, expr="sourire")],
   props=LANT_BANC + [bulle("Bla bla !", [0.6 * M, -5.0 * M, 9.6], 3.4, 1, 0.08), bulle("Ha ha !", [-2.0 * M, -7.9 * M, 9.8], 3.0, -1, 0.26)]),
 # 9 : plan moyen sur le banc : il regarde sa lanterne éteinte posée à côté de lui, soupire, baisse la tête ; au fond, les autres rient
 P(3, 2.1, J, J, C9,
   [malo(pos=st(*BANC), cap=180, assis=True, z=0.12, expr=[[0, "triste-bas"], [0.4, "soupir"], [0.78, "triste_b"]], cligne=False, tete=K((0, [-6, 0, 38]), (0.4, [-10, 0, 38]), (0.8, [-18, 0, 22])),
         bras={"Left Arm": K((0, [30, 0, 0]), (0.2, [52, 22, 0]), (0.45, [30, 0, 0])), "Right Arm": [30, 0, 0]}, sans_lanterne=True)] + groupe_porte(),
   props=LANT_BANC + [bulle("...", devant(C9, 0.5, 0.42, 10.6), 1.45, -1, 0.3)]),
 # ======== 4 « Un soir, dans mon lit, j'ai décidé un truc. | Avant de dormir, je penserais à lui. | Chaque soir. »
 # 10 : la Grand-Rue à la tombée du soir, la caméra s'élève jusqu'à la lucarne éclairée de la chambre de Lou, sous la lune
 P(4, 1.7, J, BLEU, C10, [],
   props=[{"type": "lucarne", "pos": [-4.5 * M - 1.4, -47.2 * M, 44.9], "cap": 90, "taille": 1.35, "allumee": 7.0, "toit": [8.0 * M, 15.0, 14.0]},
          {"type": "lune", "pos": devant(fin_cam(C10), 0.56, 0.76, 120.0), "rayon": 6.4}], grande=2.4),
 # 11 : la chambre sous les toits en plan large : Lou assis dans son lit regarde le plafond, puis lève le poing : c'est décidé
 P(4, 1.52, NUIT, NUIT, C((1.25, -3.0, 5.6), (-1.25, 2.6, 4.2), (0.9, -2.2, 5.3), f=20, fs=0),
   [lou_lit(pos=st(-1.55, 2.0), cap=180, assis=True, z=1.0, expr=[[0, "pensif-hg"], [0.5, "determine"]], bras={"Right Arm": K((0, [25, 0, 0]), (0.45, [25, 0, 0]), (0.65, [155, 0, 12])), "Left Arm": [25, 0, 0]},
            tete=K((0, [10, 0, 18]), (0.45, [10, 0, 18]), (0.62, [0, 0, 0])))]),
 # 12 : vu d'en haut, il pense très fort à Malo (bulle), yeux serrés, puis sourit
 P(4, 2.36, NUIT, NUIT, C12,
   [lou_lit(pos=st(*LIT), cap=180, couche=2.8, expr=[[0, "pensif-hd"], [0.3, "concentre"], [0.72, "sourire"]], cligne=False, bras=GRENIER_BRAS)],
   props=[{"type": "bulle", "pos": devant(C12, 0.42, 0.56, 4.3), "image": os.path.join(VIS, "_malo_bulle.png"), "taille": 1.0, "face_cam": True, "apparait": 0.22},
          {"type": "coeur", "pos": devant(C12, -0.5, 0.6, 4.3), "taille": 0.42, "apparait": 0.72, "flotte": 0.06},
          {"type": "lumiere", "pos": [(TETE_LIT[0] + 0.45) * M, (TETE_LIT[1] - 0.1) * M, 6.6], "energie": 260, "couleur": "#ffb878", "rayon": 0.9, "sans_ombre": True}]),
 # 13 : insert : le calendrier au mur, un cœur de plus chaque soir
 P(4, 0.96, NUIT, NUIT, C((-0.56, -0.1, 4.75), (-0.6, 2.55, 4.7), (-0.56, 0.17, 4.72), f=32, fs=0),
   [lou_lit(pos=st(*LIT), cap=180, couche=2.8, expr="endormi", cligne=False, bras=GRENIER_BRAS)],
   props=[{"type": "calendrier_soirs", "pos": [CALX, 2.6 * M - 0.5, CALZ], "larg": CALL, "jours": 6}] +
         [{"type": "coeur", "pos": case(j), "taille": 0.44, "apparait": 0.05 + 0.18 * j, "emission": 1.6} for j in range(5)]),
 # ======== 5 « Le premier matin, rien. | Le deuxième, une toute petite lueur. »
 # 14 : le matin devant l'école, la maîtresse fait entrer les élèves ; Malo lève sa lanterne, attend : rien ; il la baisse
 P(5, 2.4, J, MATIN, C14,
   [malo(pos=st(*MAT), cap=200, expr=[[0, "espoir"], [0.55, "triste"], [0.82, "soupir"]], bras={"Left Arm": K((0, [64, 0, 4]), (0.28, [140, 0, 6]), (0.6, [140, 0, 6]), (0.9, [40, 0, 0]))},
         tete=K((0, [-6, 0, 8]), (0.28, [0, 0, 20]), (0.6, [0, 0, 20]), (0.9, [-16, 0, 4])), penche=K((0, 2), (0.6, 2), (0.9, 9))),
    maitresse(pos=st(-0.3, 1.0), cap=180, expr="sourire", bras={"Right Arm": salue(3)}),
    lea(pos=va(0.3, -4.2, -0.2, -0.6), lineaire=True, expr="joie", **E), tom(pos=va(0.9, -2.6, 0.2, 0.4), lineaire=True, expr="rire", **E), nora(pos=va(-0.9, -3.0, -0.5, 0.2), lineaire=True, expr="sourire", **E)],
   props=[jour(C14, 1, sx=-0.3, sy=0.62), croix("malo", 0.5), feuilles(-1.6, -3.6, dims=(12.0, 8.0, 9.0), n=6)]),
 # 15 : insert sur la lanterne : une lueur minuscule s'allume
 P(5, 1.1, J, MATIN, C15,
   [malo(pos=st(*MAT), cap=215, expr="triste-d", bras=MONTRE, tete=[2, 0, 22], cligne=False, lanterne=K((0, 0.0), (0.3, 0.0), (0.45, 0.14), (0.6, 0.04), (0.8, 0.18), (1, 0.12)))],
   props=[jour(C15, 2, sx=0.34, sy=0.62, k=0.38), suit("eclat", "malo", -0.1, 0.3, 0.7, apparait=0.42, duree=0.45, taille=0.5)]),
 # 16 : plan rapproché (2e gros plan) : son visage éclairé par la lueur : surprise, espoir, sourire
 P(5, 1.6, J, MATIN, cam(*MAT, 215, d=2.6, az=-12, h=4.2, vh=4.75, f=34, fs=2.4, d2=2.35, dr=0.11),
   [malo(pos=st(*MAT), cap=215, expr=[[0, "surpris-d"], [0.45, "espoir"], [0.8, "sourire-d"]], bras=MONTRE, tete=K((0, [2, 0, 20]), (0.5, [5, 0, 14])), cligne=False,
         lanterne=K((0, 0.14), (0.3, 0.24), (0.5, 0.16), (0.75, 0.3), (1, 0.26)))], props=[LUM_VISAGE(K((0, 60), (0.5, 160), (1, 220)))]),
 # ======== 6 « Au bout d'une semaine, sa lanterne brillait si fort | que toute l'école l'a vue. » (crépuscule)
 # 17 : contre-plongée sur Malo qui brandit sa lanterne, puis grue : la caméra s'envole, la lumière se répand sur toute la place, les enfants accourent
 P(6, 2.7, J, BLEU, C17,
   [malo(pos=st(*ROSACE), cap=190, expr=[[0, "espoir"], [0.25, "emerveille"], [0.6, "joie"]], bras={"Left Arm": K((0, [100, 0, 4]), (0.3, [168, 0, 6]))}, tete=K((0, [4, 0, 10]), (0.3, [12, 0, 14])),
         lanterne=K((0, 1.2), (0.3, 2.8), (1, 3.8)), lanterne_lum=6),
    lea(pos=trajet((0, -7.5, -9.5), (0.3, -7.5, -9.5), (0.8, -3.4, -7.3), (1, -3.4, -7.3)), court=True, expr=[[0, "choc"], [0.6, "emerveille"]], **E),
    tom(pos=trajet((0, 6.5, -8.5), (0.35, 6.5, -8.5), (0.85, 3.6, -6.6), (1, 3.6, -6.6)), court=True, expr=[[0, "choc"], [0.6, "emerveille"]], **E),
    nora(pos=trajet((0, -6.5, -1.5), (0.4, -6.5, -1.5), (0.9, -3.2, -3.2), (1, -3.2, -3.2)), court=True, expr="emerveille", **E),
    theo(pos=trajet((0, 6.0, -1.0), (0.45, 6.0, -1.0), (0.92, 3.1, -3.0), (1, 3.1, -3.0)), court=True, expr="choc", **E),
    zoe(pos=trajet((0, -1.5, -14.5), (0.4, -1.5, -14.5), (0.9, -0.9, -9.6), (1, -0.9, -9.6)), court=True, expr="emerveille", **E),
    dex(pos=trajet((0, 3.2, -14.0), (0.5, 3.2, -14.0), (0.95, 1.7, -9.8), (1, 1.7, -9.8)), court=True, expr="choc", **E),
    lou(pos=st(-3.6, -13.4), cap=vers((-3.6, -13.4), ROSACE), expr="sourire", lanterne=1.0)],
   props=[jour(C17, 7, sx=0.36, sy=0.6), lucioles(*ROSACE, dims=(14.0, 14.0, 10.0), n=44), {"type": "onde", "pos": [0.0, -5.0 * M, 0.3], "cles": [0.3, 0.8, 16.0, 9.0]},
          {"type": "onde", "pos": [0.0, -5.0 * M, 0.3], "cles": [0.5, 1.0, 22.0, 7.0]},
          {"type": "lumiere", "pos": [0.4 * M, -5.4 * M, 7.5], "energie": K((0, 600), (0.3, 3000), (1, 9000)), "couleur": "#ffd6a0", "rayon": 1.4}], grande=1.6),
 # 18 : contrechamp par-dessus l'épaule de Malo : toute l'école sur le perron, éblouie, la maîtresse à la porte
 P(6, 1.64, J, BLEU, C((0.0, -9.6, 13.5), (0.0, -1.5, 4.0), (0.0, -9.0, 12.9), f=22, fs=0),
   [malo(pos=st(*ROSACE), cap=0, expr="joie", bras={"Left Arm": [122, 0, 56]}, lanterne=K((0, 3.4), (0.5, 4.0), (1, 3.6)), lanterne_lum=5),
    lea(pos=st(-1.5, -0.5), cap=180, expr="ebloui", bras=VISIERE, lanterne=0.8), tom(pos=st(-0.5, -0.3), cap=180, expr="choc", lanterne=0.8, saut=[0.2, 2.2]),
    nora(pos=st(0.55, -0.35), cap=180, expr="emerveille", lanterne=0.8), theo(pos=st(1.55, -0.55), cap=180, expr="ebloui", bras=VISIERE, lanterne=0.8),
    zoe(pos=st(-2.5, -1.0), cap=180, expr="joie", bras=HAUT, lanterne=0.8, saut=[0.45, 2.0]), dex(pos=st(2.5, -1.1), cap=180, expr="emerveille", lanterne=0.8),
    maitresse(pos=st(0.0, 1.0), cap=180, expr="surpris")],
   props=[{"type": "lumiere", "pos": [0.2 * M, -4.2 * M, 7.5], "energie": K((0, 7000), (0.5, 10000), (1, 8500)), "couleur": "#ffd6a0", "rayon": 1.4},
          {"type": "lumiere", "pos": [0.3 * M, -7.4 * M, 9.5], "energie": 1500, "couleur": "#ffd6a0", "rayon": 1.2, "sans_ombre": True},
          lucioles(0.0, -3.0, dims=(12.0, 9.0, 8.0), n=40), bulle("Oh !", [-1.5 * M, -0.6 * M, 9.8], 2.2, -1, 0.1, emission=0.07), bulle("Waouh !", [1.7 * M, -0.7 * M, 10.4], 3.2, 1, 0.32, emission=0.07)]),
 # ======== 7 « Les autres se sont mis à lui parler. | Pour savoir qui pensait à lui. »
 # 19 : vu d'en haut, ils accourent de tous les côtés et l'entourent, les bulles surgissent
 P(7, 1.8, J, J, CK((0, (0.5, -13.2, 31.0), (0.0, -5.3, 2.0)), (1, (0.4, -11.2, 24.0), (0.0, -5.0, 3.0)), f=26, fs=0),
   [malo(pos=st(*ROSACE), cap=180, expr=[[0, "surpris-g"], [0.3, "surpris-d"], [0.6, "timide"]], tete=K((0, [14, 0, 25]), (0.3, [14, 0, -25]), (0.6, [18, 0, 0])), bras={"Left Arm": [50, 0, -10]}, lanterne=2.2),
    lea(pos=trajet((0, -5.6, -8.6), (0.55, -1.25, -5.5), (1, -1.25, -5.5)), court=True, expr="joie", **E), tom(pos=trajet((0, 5.6, -7.6), (0.6, 1.3, -5.6), (1, 1.3, -5.6)), court=True, expr="rire", **E),
    nora(pos=trajet((0, -4.6, -1.2), (0.5, -1.0, -4.0), (1, -1.0, -4.0)), court=True, expr="joie", **E), theo(pos=trajet((0, 4.9, -0.9), (0.65, 1.0, -3.9), (1, 1.0, -3.9)), court=True, expr="rire", **E),
    zoe(pos=trajet((0, -0.6, -11.8), (0.7, -0.35, -7.0), (1, -0.35, -7.0)), court=True, expr="joie", **E), dex(pos=trajet((0, 6.0, -3.4), (0.75, 2.3, -4.7), (1, 2.3, -4.7)), court=True, expr="sourire", **E)],
   props=[bulle("Salut !", [-1.0 * M, -6.6 * M, 8.6], 2.6, -1, 0.56), bulle("Ça va ?", [1.15 * M, -6.5 * M, 8.6], 2.6, 1, 0.7), bulle("Trop belle !", [0.1 * M, -3.3 * M, 9.4], 3.3, 1, 0.84)]),
 # 20 : plan moyen à trois : Léa se penche, curieuse (« ? »), Tom examine la lanterne ; Malo, intimidé, regarde l'un puis l'autre et finit par sourire
 P(7, 1.8, J, J, cam(*ROSACE, 180, d=4.5, az=5, h=3.2, vh=4.3, f=24, fs=8.0, d2=4.1),
   [malo(pos=st(*ROSACE), cap=180, expr=[[0, "timide-g"], [0.35, "timide-d"], [0.7, "sourire"]], tete=K((0, [0, 0, -16]), (0.35, [0, 0, 16]), (0.7, [0, 0, 0])),
         bras={"Left Arm": K((0, [70, 0, -6]), (0.4, [112, 0, -4]))}, lanterne=2.2),
    lea(pos=st(-0.82, -4.95), cap=228, expr=[[0, "curieux-d"], [0.45, "malicieux"]], parle=True, penche=8, tete=[0, 0, 24], lanterne=0.9),
    tom(pos=st(0.84, -4.9), cap=132, expr=[[0, "curieux"], [0.5, "emerveille"]], penche=K((0, 6), (0.5, 20)), tete=[6, 0, -26], lanterne=0.9),
    nora(pos=st(-1.7, -3.2), cap=195, expr="sourire", lanterne=0.9), theo(pos=st(1.75, -3.1), cap=165, expr="joie", lanterne=0.9, saut=[0.2, 2.0]), zoe(pos=st(0.1, -2.7), cap=180, expr="sourire", lanterne=0.9)],
   props=[{"type": "texte", "texte": "?", "pos": [-0.82 * M + 0.9, -4.95 * M - 0.3, 7.2], "taille": 1.5, "couleur": "#d98f00", "emission": 0.12, "face_cam": True, "apparait": 0.42}]),
 # ======== 8 « Il ne le saura jamais. | Et c'est très bien comme ça. »
 # 21 : le soir, de dos : Lou, au bord de la place, regarde de loin Malo fêté par les autres
 P(8, 1.36, J, S, C((2.5, -30.6, 6.4), (0.9, -15.0, 4.4), (1.7, -29.5, 5.9), f=28, fs=0),
   [lou(pos=st(*COIN), cap=0, expr="sourire", tete=[0, 0, -8], lanterne=1.0),
    malo(pos=st(2.0, -16.5), cap=180, expr="rire", bras=LEVE, lanterne=2.8, saut=[0.3, 2.0]), lea(pos=st(1.1, -15.9), cap=vers((1.1, -15.9), (2.0, -16.5)), expr="joie", lanterne=1.1, saut=[0.4, 2.3]),
    tom(pos=st(2.9, -16.0), cap=vers((2.9, -16.0), (2.0, -16.5)), expr="rire", lanterne=1.1, bras=HAUT, saut=[0.35, 1.9]), nora(pos=st(1.7, -14.9), cap=180, expr="joie", lanterne=1.1, saut=[0.3, 2.6]),
    theo(pos=st(2.8, -14.8), cap=180, expr="joie", lanterne=1.1), zoe(pos=st(0.9, -17.2), cap=vers((0.9, -17.2), (2.0, -16.5)), expr="sourire", lanterne=1.1, bras=SALUE),
    dex(pos=st(3.2, -17.3), cap=vers((3.2, -17.3), (2.0, -16.5)), expr="joie", lanterne=1.1, saut=[0.25, 2.2])],
   props=[lucioles(2.0, -16.5, dims=(12.0, 9.0, 8.0), n=30)]),
 # 22 : plan rapproché (3e gros plan) : il sourit, nous fait un clin d'œil, puis tourne les talons et redescend la rue vers la tour
 P(8, 1.68, J, S, C22,
   [lou(pos=trajet((0, COIN[0], COIN[1]), (0.6, COIN[0], COIN[1]), (1, COIN[0], COIN[1] - 1.5)), cap=K((0, 0), (0.48, 0), (0.72, 180), (1, 180)), expr=[[0, "sourire-g"], [0.18, "clin"], [0.45, "fier"]],
        cligne=False, tete=[0, 0, -6], lanterne=1.2)],
   props=[{"type": "eclat", "pos": devant(C22, 0.5, 0.06, 6.0), "taille": 0.5, "apparait": 0.18, "duree": 0.3}], grande=1.8),
 # ======== 9 « Envoie cette vidéo à quelqu'un, | pour qu'il sache que tu penses à lui. »
 # 23 : Lou descend la rue vers nous en nous parlant (la caméra recule devant lui), lève sa lanterne, une enveloppe s'envole
 P(9, 2.3, J, S, C((0.95, -38.4, 3.4), (0.45, -34.5, 4.4), (0.95, -41.2, 3.4), (0.45, -37.3, 4.4), f=26, fs=5.6),
   [lou(pos=va(0.5, -34.5, 0.5, -37.3), lineaire=True, expr="sourire", parle=True, bras={"Left Arm": K((0, [64, 0, 4]), (0.45, [64, 0, 4]), (0.7, [128, 0, 10]))},
        lanterne=K((0, 1.0), (0.5, 1.4), (0.85, 2.6))),
    zoe(pos=va(-1.8, -27.5, -1.8, -25.0), lineaire=True, expr="joie", **E), theo(pos=va(-0.9, -26.4, -0.9, -23.9), lineaire=True, expr="sourire", **E)],
   props=[{"type": "enveloppe", "pos": [0.75 * M, -35.85 * M, 5.0], "trajet": Kp((0, 0.75, -35.85, 5.0), (0.3, 0.75, -35.85, 5.0), (0.65, 0.3, -36.9, 8.2), (1, 0.2, -37.9, 8.9)), "taille": 0.8, "apparait": 0.3}]),
 # 24 : image finale : la caméra s'envole au-dessus de la Grand-Rue, toutes les lanternes levées vers nous, la Grande Lanterne s'embrase
 P(9, 1.71, J, BLEU, CK((0, (-0.9, -34.9, 13.5), (0.2, -50.0, 10.4)), (1, (-1.1, -34.3, 19.5), (0.2, -50.0, 8.6)), f=24, fs=0),
   [malo(pos=st(0.25, -42.8), cap=0, expr=[[0, "joie"], [0.5, "rire"]], bras=LEVE, tete=[22, 0, 4], lanterne=K((0, 2.6), (0.5, 3.4), (1, 3.0)), lanterne_lum=4, saut=[0.3, 2.0]),
    lou(pos=st(-1.15, -42.4), cap=0, expr="sourire", bras=LEVE, tete=[22, 0, -6], lanterne=1.6), lea(pos=st(1.6, -42.5), cap=0, expr="joie", bras=SALUE, tete=[22, 0, 8], lanterne=1.5, saut=[0.35, 2.2]),
    tom(pos=st(-1.9, -43.7), cap=0, expr="rire", bras=LEVE, tete=[24, 0, -8], lanterne=1.5, saut=[0.3, 2.4]), nora(pos=st(-0.5, -43.8), cap=0, expr="joie", bras=HAUT, tete=[24, 0, 0], lanterne=1.5, saut=[0.4, 1.8]),
    theo(pos=st(0.95, -43.7), cap=0, expr="joie", bras=LEVE, tete=[24, 0, 4], lanterne=1.5), zoe(pos=st(2.3, -43.9), cap=0, expr="sourire", bras=SALUE, tete=[24, 0, 10], lanterne=1.5, saut=[0.3, 2.1]),
    dex(pos=st(-1.2, -44.9), cap=0, expr="joie", bras=LEVE, tete=[26, 0, -4], lanterne=1.5), milo(pos=st(0.2, -45.0), cap=0, expr="rire", bras=SALUE, tete=[26, 0, 0], lanterne=1.5, saut=[0.35, 2.0]),
    ben(pos=st(1.6, -44.9), cap=0, expr="joie", bras=LEVE, tete=[26, 0, 6], lanterne=1.5), remy(pos=st(2.9, -45.2), cap=0, expr="sourire", bras=HAUT, tete=[26, 0, 10], lanterne=1.5, saut=[0.3, 2.3])],
   props=[lucioles(0.2, -45.0, dims=(22.0, 34.0, 15.0), n=70), {"type": "confettis", "pos": [0.2 * M, -44.5 * M, 0.5], "dims": [22.0, 20.0, 13.0], "n": 170, "taille": 0.36},
          {"type": "lumiere", "pos": [-0.2 * M, -40.2 * M, 11.0], "energie": K((0, 6000), (0.5, 10000), (1, 9000)), "couleur": "#ffd6a0", "rayon": 1.6}], grande=K((0, 1.4), (0.35, 3.4), (1, 4.6)), grande_lum=140),
]
# Bande-son douce (26 déc, après « les sons ne sont pas agréables, surtout les bruits de pas ») : plus de boucle de pas ni de coups sourds, un son différent par action
# visible. Sons de tiktok/sons : bulles, voix d'enfants, rebond et papier créés pour l'épisode ; notes, clochettes et souffles fabriqués par tiktok/sons/doux.py,
# accordés sur la nappe de piano (do ré mi sol la). Le 4e argument est le niveau visé en LUFS (voix à -23, pointes à -20) : son_episode.py calcule le volume.
# Des sons rapprochés s'additionnent : viser -29 à -30 pour chaque son d'une grappe (trois bulles, cinq notes) afin que la grappe reste sous -25.
AVANCE = {"bulle": 0.12, "bulle2": 0.05}   # sons dont le sommet arrive après le début : ils partent un peu plus tôt
def S(plan, frac, son, niveau=-27, ton=0):
    d = dict(plan=plan, frac=frac, son=son, niveau=niveau)
    if ton: d["ton"] = ton
    if son in AVANCE: d["avance"] = AVANCE[son]
    return d


SONS = [S(0, 0.07, "oups2", -28),                                                           # la croix sur la lanterne de Malo
        S(4, 0.08, "coeur2", -27), S(4, 0.54, "scintille2", -28),                            # le cœur de maman s'envole, la lanterne de Lou s'allume
        S(5, 0.0, "clignote2", -28),                                                         # la lanterne de Léa clignote
        S(6, 0.44, "rebond", -26), S(6, 0.84, "rebond", -28, 2),                             # le ballon de Tom rebondit
        S(8, 0.08, "bulle", -29), S(8, 0.26, "bulle", -29, 3),                               # les copains discutent
        S(9, 0.3, "bulle2", -28, -5),                                                        # « … » au-dessus de Malo
        S(10, 0.62, "tinte2", -28),                                                          # la lucarne de Lou s'éclaire
        S(12, 0.22, "bloop", -28), S(12, 0.72, "coeur2", -27),                               # la bulle de pensée, puis le cœur
        S(13, 0.05, "note", -30), S(13, 0.23, "note", -30, 2), S(13, 0.41, "note", -30, 4), S(13, 0.59, "note", -30, 7), S(13, 0.77, "note", -30, 9),  # un cœur par soir : do ré mi sol la
        S(14, 0.02, "etiquette", -27), S(14, 0.5, "oups2", -28),                             # JOUR 1 : rien
        S(15, 0.02, "etiquette", -27, 2), S(15, 0.42, "lueur_douce", -28),                   # JOUR 2 : une toute petite lueur
        S(17, 0.02, "etiquette", -27, 5), S(17, 0.18, "eclosion2", -25),                     # JOUR 7 : la lanterne s'embrase
        S(18, 0.06, "oh", -30), S(18, 0.1, "bulle", -29.5, 2), S(18, 0.32, "bulle", -29.5, 5),   # toute l'école l'a vue
        S(19, 0.56, "bulle", -29.5), S(19, 0.7, "bulle", -29.5, 2), S(19, 0.84, "bulle", -29.5, 4),   # « Salut ! », « Ça va ? », « Trop belle ! »
        S(20, 0.42, "question", -27),                                                        # le « ? » de Léa
        S(22, 0.18, "clin2", -28),                                                           # le clin d'œil de Lou
        S(23, 0.3, "papier", -28), S(23, 0.62, "tinte2", -28),                               # l'enveloppe s'envole
        S(24, 0.0, "scintille2", -28), S(24, 0.1, "hourra", -27.5)]                            # toutes les lanternes levées
AMBIANCES = []   # aucune ambiance en boucle, comme chez Moussa et Tikcast : la boucle de pas était le défaut principal, et la boucle d'oiseaux essayée contenait un corbeau et un chien qui revenaient toutes les 12 s
TRANSITIONS = [dict(scene=1, son="souffle3", niveau=-29), dict(scene=3, son="souffle4", niveau=-30), dict(scene=4, son="souffle3", niveau=-29),
               dict(scene=7, son="souffle4", niveau=-30), dict(scene=8, son="souffle3", niveau=-29), dict(scene=9, son="souffle4", niveau=-30)]
json.dump({"motsCles": ["lanterne", "Malo", "brille", "pense", "lui", "école", "allumée", "soir", "lueur", "jamais"], "plans": plans, "sons": SONS, "ambiances": AMBIANCES, "transitions": TRANSITIONS}, open(out, "w"), ensure_ascii=False, indent=0)
print(len(plans), "plans")
