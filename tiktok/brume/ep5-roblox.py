# Épisode 5 « La lanterne rose » : découpage Roblox (59 plans pour 1 min 51).
# Recette tirée de l'étude de marché du 26 déc : règle en une phrase à la première seconde (l'image montre l'objet de la règle), trois exemples,
# le narrateur menacé par la règle à l'école, un retournement, la dernière phrase = la chute. Plus de brume : plein soleil, comédie.
# Les coupes sont calées sur les mots de la voix (ep5-minutage.json) : T(scène, "mot") = instant du mot, decoupe(scène, t1, t2…) = bornes des plans,
# fr(plan, t) = fraction du plan à cet instant (pour qu'un accessoire surgisse pile sur le mot).
#   python3 ep5-roblox.py PLAN_SORTIE.json
# Unités : la place et la rue en mètres (st), la classe en studs (repère de lieux.classe : tableau à y = +13, élèves tournés vers +Y).
import json, sys, math, os
ICI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(ICI, 'ep4-roblox-v5.py'), encoding='utf-8').read().split('\nplans = [')[0])   # outils du découpage v5 (cam, CK, K, devant, etiquette, bulle…)

MI = json.load(open(os.path.join(ICI, 'ep5-minutage.json'), encoding='utf-8'))
def T(s, mot, n=0):
    k = 0
    for w in MI['mots']:
        if w['s'] == s and w['mot'].lower().startswith(mot.lower()):
            if k == n: return w['a']
            k += 1
    raise SystemExit(f'mot introuvable : scène {s}, « {mot} »')
def decoupe(s, *c):
    b = [MI['scenes'][s]['a']] + list(c) + [MI['scenes'][s]['b']]
    return [(b[i], b[i + 1]) for i in range(len(b) - 1)]
def fr(ab, t): return round(max(0.0, min(1.0, (t - ab[0]) / (ab[1] - ab[0]))), 3)
def PL(s, ab, lieu, look, c, persos, **k): return P(s, round(ab[1] - ab[0], 3), lieu, look, c, persos, **k)
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [round((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4, 4) for x in c]
def etiq(c, texte, ap=0.0, sx=0.0, sy=0.64, k=0.62, px=100, ratio=0.3, fond="#d8382c", D=5.0):
    e = etiquette(c, texte, sx=sx, sy=sy, D=D, k=k, px=px, ratio=ratio); e["apparait"] = ap; e["fond"] = fond; return e
def CC(de, vise, a=None, vise2=None, f=28, fs=0):   # caméra en studs (classe)
    c = {"de": [list(de), list(vise)], "focale": f, "fstop": fs}
    if a: c["a"] = [list(a), list(vise2 or vise)]
    return c
def eclat_l(perso, ap, duree=0.16, taille=0.9): return suit("eclat", perso, 0.0, 0.2, 0.75, apparait=ap, duree=duree, taille=taille)
def lum(pos, e, couleur="#ff5a9a", rayon=0.8): return {"type": "lumiere", "pos": pos, "energie": e, "couleur": couleur, "rayon": rayon, "sans_ombre": True}

JAUNE, ROSE, BLANC, MARRON, VERT, VIOLET = "#ffdb8b", "#ff3d86", "#ffffff", "#8a4f1d", "#3fae4a", "#8e63c7"
CLASSE, GR = "classe", "grenier"

# ---- distribution de l'épisode
def zoe5(**k): return dict(zoe(**k), echarpe=lin(VIOLET))
def boulanger(**k): return dict(dict(id="boulanger", avatar="fogg", echelle=1.2, sans=["Accessory (1.0 Kawaii Pink Bear Mailman Bag)"], coiffe="toque", lanterne=1.0, main_d="baguette",
                                     tenue=dict(veste="#f6f2e8", capuche=False, poche=False, bandes=False, boutons=True, col="#f6f2e8", pantalon="#3b4658", chaussures="#2b2b33")), **k)
def fromagere(**k): return dict(dict(id="fromagere", avatar="grandma", echelle=1.15, lanterne=1.0, main_d="fromage"), **k)
def maire(**k): return dict(dict(id="maire", avatar="mayor", echelle=1.22, oreilles=0.0), **k)
def sport(**k): return dict(dict(id="sport", avatar="dad", echelle=1.22, main_d="ballon", tenue=dict(veste="#2456c9", capuche=False, poche=False, bandes=True, pantalon="#2456c9", chaussures="#f1ede4", semelle="#c9c2b4")), **k)
def gardien(**k): return dict(dict(id="gardien", avatar="principal", echelle=1.22, coiffe="casquette"), **k)
def mait(**k): return dict(dict(id="mait", avatar="mom", echelle=1.2), **k)
def gary(**k): return dict(dict(id="gary", avatar="gary", echelle=1.2, lanterne=1.0), **k)
def livreur(**k): return dict(dict(id="livreur", avatar="pizza_guy", echelle=1.2, lanterne=1.0), **k)
def papi(**k): return dict(dict(id="papi", avatar="teacher", echelle=1.2, lanterne=1.0), **k)
def boucher_fils(**k): return dict(milo(**k), lanterne=0.0)   # sa lanterne s'est éteinte pour toujours

# ---- la classe : deux paires de colonnes ; Lou et Zoé au premier rang à droite
A = dict(assis=True, sans_lanterne=True, sans_cartable=True, cap=0)
SIEGES = {"nora": (-8.6, 2.0), "tom": (-4.0, 2.0), "lou": (4.0, 2.0), "zoe": (8.6, 2.0), "remy": (-8.6, -4.4), "ben": (-4.0, -4.4), "theo": (4.0, -4.4), "lea": (8.6, -4.4),
          "malo": (4.0, -10.8), "dex": (8.6, -10.8)}
FAB = dict(nora=nora, tom=tom, lou=lou, zoe=zoe5, remy=remy, ben=ben, theo=theo, lea=lea, malo=malo, dex=dex)
def eleves(qui, **over):
    L = []
    for n in qui.split():
        d = dict(pos=list(SIEGES[n]), expr="sourire"); d.update(A); d.update(over.get(n, {})); L.append(FAB[n](**d))
    return L
TOUS = "nora tom lou remy ben theo lea malo dex"
def LANT_LOU(**k): return dict({"type": "lanterne", "pos": [5.35, 4.5, 3.09], "allumee": 1.0, "taille": 0.62, "couleur": JAUNE}, **k)
def LANT_ZOE(**k): return dict({"type": "lanterne", "pos": [9.95, 4.5, 3.09], "allumee": 1.0, "taille": 0.62, "couleur": JAUNE}, **k)
DROITE = [0, 0, -34]; GAUCHE = [0, 0, 34]   # tête tournée (vers sa droite / sa gauche)
POINTE = {"Right Arm": [84, 0, 0]}

# ---- la cour (la place devant l'école) : la foule de la récré = dix enfants et leurs copies
def foule(centre, rangs, graine=3, originaux=("lea", "tom", "nora", "theo", "dex", "remy", "ben", "malo"), trou=None):
    """Renvoie (persos, clones) : des enfants en cercles autour de centre (m). rangs = [(rayon m, nombre, décalage en degrés), ...] ; les premiers sont de vrais
    persos (expressions et sauts différents), les suivants des copies."""
    import random
    rnd = random.Random(graine); fab = dict(lea=lea, tom=tom, nora=nora, theo=theo, dex=dex, remy=remy, ben=ben, malo=malo)
    exprs = ["surpris", "rire", "malicieux", "emerveille", "joie", "choc", "rire", "malicieux"]; places = []
    for r, n, a0 in rangs:
        for k in range(n):
            a = math.radians(a0 + 360.0 * k / n + rnd.uniform(-5, 5)); rr = r + rnd.uniform(-0.25, 0.25)
            if trou and abs((math.degrees(a) - trou[0] + 180) % 360 - 180) < trou[1]: continue   # trou = (angle, demi-largeur) : personne dans ce secteur (la caméra y passe)
            places.append((centre[0] + rr * math.sin(a), centre[1] + rr * math.cos(a)))
    persos, clones = [], []
    for k, (x, y) in enumerate(places):
        c = vers((x, y), centre)
        if k < len(originaux):
            n = originaux[k]; persos.append(fab[n](pos=st(x, y), cap=c, expr=exprs[k % 8], lanterne=1.1, bras=TIENT if k % 3 else POINTE, **({"saut": [0.3, 1.6 + 0.3 * (k % 4)]} if k % 2 else {})))
        else: clones.append({"type": "clone", "de": originaux[(k * 3 + 1) % len(originaux)], "pos": st(x, y), "cap": c})
    return persos, clones

plans = []
# ================= 0 « Dans ma ville, quand tu es amoureux, ta lanterne devient rose. | Devant tout le monde. »
TH = (0.2, -52.0); NO = (1.15, -52.0)
p0 = decoupe(0, 1.2, 2.55, 3.3)
INS = dict(f=24, fs=5.6)
passants0 = lambda d: passants([(lea, -1.4, -58.0, "rire"), (dex, 1.9, -61.0, "sourire"), (remy, -0.6, -64.5, "joie"), (ben, 1.0, -68.0, "sourire")], d=d)
# 0 : la première image = l'objet de la règle : une lanterne jaune, de près, dans la Grand-Rue
plans.append(PL(0, p0[0], J, J, C((-0.12, -50.15, 1.3), (-0.24, -51.47, 0.95), (-0.13, -50.45, 1.25), **INS),
   [theo(pos=st(*TH), cap=0, expr="sourire", bras=TIENT, lanterne=K((0, 1.0), (0.5, 1.5), (1, 1.1)), lanterne_couleur=JAUNE)] + passants0(1.2)))
# 1 : Théo et Nora côte à côte : elle lui parle, il la regarde, il fond
plans.append(PL(0, p0[1], J, J, cam(0.66, -52.0, 0, d=4.1, az=4, h=4.3, vh=4.3, f=26, fs=0, d2=3.8),
   [theo(pos=st(*TH), cap=-8, expr=[[0, "sourire-g"], [0.45, "timide-g"], [0.8, "espoir"]], bras=TIENT, tete=K((0, [0, 0, -10]), (0.5, [0, 0, -30])), lanterne=1.2, lanterne_couleur=JAUNE),
    nora(pos=st(*NO), cap=38, expr="rire", parle=True, bras=dict(TIENT, **GESTE), lanterne=1.2, saut=[0.12, 1.4])] + passants0(1.3),
   props=[{"type": "coeur", "pos": [0.68 * M, -52.0 * M, 8.2], "taille": 0.9, "apparait": 0.5, "flotte": 0.12}]))
# 2 : la lanterne, de près : elle vire au rose pile sur le mot
fR = fr(p0[2], T(0, "rose"))
plans.append(PL(0, p0[2], J, J, C((-0.13, -50.45, 1.25), (-0.24, -51.47, 0.95), (-0.135, -50.56, 1.22), **INS),
   [theo(pos=st(*TH), cap=0, expr="timide", bras=TIENT, lanterne=K((0, 1.2), (fR, 1.2), (fR + 0.1, 3.0), (1, 2.2)), lanterne_couleur=[[0, JAUNE], [fR, ROSE]])],
   props=[eclat_l("theo", fR, 0.3, 1.1), coeurs("theo", fR + 0.05, n=7)]))
# 3 : devant tout le monde : la rue entière le regarde, il se cache derrière sa main
plans.append(PL(0, p0[3], J, J, C((-1.5, -46.2, 11.0), (0.3, -52.4, 3.0), (-1.3, -46.8, 10.0), f=24, fs=0),
   [theo(pos=st(*TH), cap=0, expr="gene", bras={"Left Arm": [126, 0, 10], "Right Arm": [150, 0, -34]}, lanterne=2.4, lanterne_couleur=ROSE, penche=6),
    nora(pos=st(1.5, -50.6), cap=vers((1.5, -50.6), TH), expr="surpris", lanterne=1.2, bras=TIENT),
    tom(pos=st(-0.9, -53.5), cap=vers((-0.9, -53.5), TH), expr="rire", lanterne=1.2, bras=POINTE, saut=[0.25, 2.2]), lea(pos=st(1.9, -53.4), cap=vers((1.9, -53.4), TH), expr="rire", lanterne=1.2, bras=POINTE),
    dex(pos=st(-1.9, -50.9), cap=vers((-1.9, -50.9), TH), expr="malicieux", lanterne=1.2, bras=TIENT), remy(pos=st(0.4, -54.9), cap=vers((0.4, -54.9), TH), expr="rire", lanterne=1.2, saut=[0.3, 2.6]),
    ben(pos=st(1.0, -54.4), cap=vers((1.0, -54.4), TH), expr="surpris", lanterne=1.2, bras=TIENT), gary(pos=st(-3.0, -52.6), cap=-90, expr="surpris", bras=TIENT),
    livreur(pos=st(3.1, -51.4), cap=90, expr="rire", bras=POINTE)],
   props=[coeurs("theo", 0.0, n=8), bulle("Oh !", [1.9 * M, -53.4 * M, 8.6], 2.2, 1, 0.12), bulle("Hi hi !", [-0.6 * M, -53.5 * M, 8.8], 2.6, -1, 0.4)]))

# ================= 1 « Alors ici, personne n'a de secret. »
# 4 : la Grand-Rue un matin : parmi les lanternes jaunes, trois roses que tout le monde voit ; deux adultes commentent
def marcheur(p, x, y, e, rose=False, d=2.3, **k):
    return p(pos=va(x, y, x, y + d), lineaire=True, expr=e, bras=TIENT, lanterne=2.0 if rose else 1.35, lanterne_couleur=ROSE if rose else JAUNE, **k)
C4 = C((0.5, -39.0, 7.6), (0.2, -49.0, 1.4), (0.5, -40.0, 6.9), (0.2, -50.0, 1.6), f=24, fs=0)
plans.append(PL(1, decoupe(1)[0], J, J, C4,
   [marcheur(lea, -0.75, -47.4, "timide", True, d=1.6), marcheur(dex, 0.8, -48.5, "gene", True, d=1.6), marcheur(ben, 0.05, -50.8, "timide", True, d=1.6),
    marcheur(tom, 2.0, -50.4, "rire", d=1.6, tete=[0, 0, 30]), marcheur(remy, -1.9, -51.6, "sourire", d=1.6, tete=[0, 0, -30]), marcheur(malo, -0.9, -54.6, "joie", d=1.6), marcheur(nora, 1.1, -55.4, "sourire", d=1.6),
    marcheur(theo, -2.0, -58.5, "joie", d=1.6),
    gary(pos=st(-2.7, -50.0), cap=-70, expr="malicieux", bras=POINTE, parle=True), livreur(pos=st(2.9, -52.6), cap=110, expr="rire", bras=TIENT)],
   props=[coeurs("lea", 0.0, n=6), coeurs("dex", 0.1, n=6), coeurs("ben", 0.05, n=6), bulle("Oh oh !", [-2.5 * M, -50.0 * M, 10.4], 2.8, 1, 0.3)]))

# ================= 2 « Le boulanger a la lanterne rose depuis 1987. | Chaque matin, quand la fromagère passe. »
BOUL = (-2.9, -45.9)
p2 = decoupe(2, 9.75)
C5 = cam(*BOUL, -44, d=3.6, az=8, h=4.8, vh=4.0, f=26, fs=0, d2=3.2, dr=0.16)
# 5 : le boulanger devant sa boutique, baguette sous le bras, lanterne rose levée, cœurs ; l'étiquette « DEPUIS 1987 »
plans.append(PL(2, p2[0], J, MATIN, C5,
   [boulanger(pos=st(*BOUL), cap=-44, expr=[[0, "sourire"], [0.45, "espoir"]], bras={"Left Arm": K((0, [64, 0, 6]), (0.25, [64, 0, 6]), (0.5, [128, 0, 8])), "Right Arm": [38, 0, 0]},
              lanterne=K((0, 1.6), (0.5, 2.2), (1, 2.0)), lanterne_couleur=ROSE)],
   props=[etiq(C5, "DEPUIS 1987", fr(p2[0], T(2, "depuis")), px=84, k=0.7), coeurs("boulanger", 0.0, n=8)]))
# 6 : elle passe : la fromagère descend la rue, son fromage sur la main, sans un regard ; il agite sa baguette
C6 = C((-3.3, -49.6, 6.0), (-1.8, -45.2, 3.3), (-3.2, -49.2, 5.8), f=24, fs=0)
plans.append(PL(2, p2[1], J, MATIN, C6,
   [boulanger(pos=st(*BOUL), cap=vers(BOUL, (-0.8, -44.0)), expr="espoir", bras={"Left Arm": [128, 0, 8], "Right Arm": K((0, [120, 0, -20]), (0.25, [150, 0, 20]), (0.5, [120, 0, -20]), (0.75, [150, 0, 20]), (1, [120, 0, -20]))},
              lanterne=2.2, lanterne_couleur=ROSE),
    fromagere(pos=va(-0.6, -41.6, -0.9, -45.4), lineaire=True, expr="fier", bras={"Right Arm": [70, 0, 0], "Left Arm": [64, 0, 6]}, lanterne=1.6, lanterne_couleur=BLANC),
    marcheur(tom, 1.6, -47.0, "rire", d=2.0), marcheur(nora, 2.3, -49.5, "sourire", d=2.0)],
   props=[coeurs("boulanger", 0.0, n=8)]))

# ================= 3 « La sienne, à elle, reste blanche. | Presque quarante ans que ça dure. »
p3 = decoupe(3, 13.70)
# 7 : elle, de face, qui s'éloigne en chantonnant : lanterne blanche ; derrière elle, le boulanger et ses cœurs
plans.append(PL(3, p3[0], J, MATIN, C((-0.7, -49.3, 4.8), (-0.9, -45.6, 4.5), (-0.7, -51.0, 4.8), (-0.9, -47.3, 4.5), f=28, fs=0),
   [fromagere(pos=va(-0.9, -45.6, -0.9, -47.3), lineaire=True, expr=[[0, "fier"], [0.5, "sourire"]], bras={"Right Arm": [70, 0, 0], "Left Arm": K((0, [100, 0, 6]), (0.4, [136, 0, 8]))},
              lanterne=K((0, 1.6), (0.5, 2.2)), lanterne_couleur=BLANC),
    boulanger(pos=st(*BOUL), cap=200, expr="triste", bras={"Left Arm": [100, 0, 8], "Right Arm": [38, 0, 0]}, lanterne=1.8, lanterne_couleur=ROSE)],
   props=[eclat_l("fromagere", fr(p3[0], T(3, "blanche")), 0.25, 1.0), coeurs("boulanger", 0.0, n=6)]))
# 8 : lui, tout seul devant sa boutique : il soupire, « 39 ANS » ; elle est déjà loin au bout de la rue
C8 = C((0.9, -44.6, 3.2), (-2.5, -46.2, 4.4), (0.7, -44.7, 3.3), f=24, fs=0)
plans.append(PL(3, p3[1], J, MATIN, C8,
   [boulanger(pos=st(*BOUL), cap=-60, expr=[[0, "triste"], [0.4, "soupir"]], bras={"Left Arm": K((0, [100, 0, 8]), (0.6, [56, 0, 4])), "Right Arm": [38, 0, 0]}, penche=K((0, 0), (0.7, 7)),
              tete=K((0, [0, 0, -30]), (0.6, [-10, 0, -8])), lanterne=1.8, lanterne_couleur=ROSE)],
   props=[etiq(C8, "39 ANS", fr(p3[1], T(3, "quarante")), px=120, k=0.5), coeurs("boulanger", 0.0, n=5)]))

# ================= 4 « Le maire cache la sienne sous son chapeau. | On voit quand même la lumière lui sortir par les oreilles. »
MAI = (0.0, -86.5)
p4 = decoupe(4, 17.35)
# 9 : le maire au pied de la tour, digne, la main sur son chapeau ; deux enfants le saluent
plans.append(PL(4, p4[0], J, J, C((1.0, -80.6, 2.6), (0.0, -86.5, 4.0), (0.8, -81.4, 2.8), (0.0, -86.5, 4.2), f=28, fs=0),
   [maire(pos=st(*MAI), cap=0, expr=[[0, "fier"], [0.6, "gene-d"]], bras={"Right Arm": K((0, [10, 0, 0]), (0.4, [10, 0, 0]), (0.62, [168, 0, -8]))}, oreilles=K((0, 0.0), (0.7, 0.0), (1, 0.25))),
    lea(pos=st(-0.7, -85.2), cap=vers((-0.7, -85.2), MAI), expr="sourire", lanterne=1.2, bras={"Left Arm": [64, 0, 6], "Right Arm": salue(3)}),
    tom(pos=st(1.15, -85.4), cap=vers((1.15, -85.4), MAI), expr="curieux", lanterne=1.2, bras=TIENT)], grande=1.3))
# 10 : de près : la lumière rose lui sort par les oreilles ; les enfants pouffent
fO = fr(p4[1], T(4, "lumière"))
C10 = cam(*MAI, 0, d=4.2, az=-26, h=5.0, vh=5.3, f=32, fs=0, d2=3.9)
plans.append(PL(4, p4[1], J, J, C10,
   [maire(pos=st(*MAI), cap=0, expr=[[0, "gene-d"], [fO, "choc"], [0.8, "gene"]], bras={"Right Arm": [168, 0, -8]}, oreilles=K((0, 0.2), (max(0.02, fO - 0.1), 0.25), (fO + 0.08, 1.25), (1, 1.0))),
    lea(pos=st(-0.7, -85.2), cap=vers((-0.7, -85.2), MAI), expr=[[0, "curieux"], [fO, "rire"]], lanterne=1.2, bras=TIENT, saut=[0.2, 2.0])],
   props=[bulle("Hi hi !", [-0.7 * M, -85.2 * M, 8.6], 2.6, 1, min(0.9, fO + 0.2))], grande=1.3))

# ================= 5 « Et la maîtresse éteint la sienne dès que le prof de sport entre dans la classe. | Trop tard, madame. On a vu. »
p5 = decoupe(5, 21.25, 23.35)
MAIT = [7.4, 10.7]; LANT_MAIT = [6.9, 8.5, 3.45]
def lant_mait(v): return {"type": "lanterne", "pos": LANT_MAIT, "allumee": v, "taille": 0.85, "couleur": ROSE}
# 11 : la classe vue des élèves : la maîtresse à son bureau, sa lanterne rose, elle rêve en regardant la porte
plans.append(PL(5, p5[0], CLASSE, CLASSE, CC((3.6, 3.4, 5.4), (7.3, 9.4, 3.8), (3.8, 3.9, 5.35), f=20),   # de trois quarts depuis le premier rang : elle, sa lanterne juste à côté, la pile de livres à droite
   [mait(pos=MAIT, cap=180, expr=[[0, "espoir"], [0.55, "timide"]], tete=K((0, [6, 0, -6]), (0.5, [10, 0, -14])))],
   props=[lant_mait(1.8), {"type": "coeurs", "pos": [LANT_MAIT[0], LANT_MAIT[1], 5.4], "dims": [1.5, 0.3, 3.4], "n": 7, "taille": 0.5}]))
# 12 : la porte s'ouvre : le prof de sport entre, ballon sous le bras ; elle éteint sa lanterne d'un coup et regarde ailleurs
fE = fr(p5[1], T(5, "entre"))
plans.append(PL(5, p5[1], CLASSE, CLASSE, CC((-2.0, 3.0, 5.6), (9.6, 9.6, 4.2), (-1.4, 3.3, 5.5), f=20),   # de biais depuis l'allée : elle au premier plan à gauche, sa lanterne au milieu, lui qui entre au fond à droite
   [mait(pos=MAIT, cap=180, expr=[[0, "espoir"], [fE - 0.1, "choc"], [fE + 0.12, "gene-g"]], tete=K((0, [6, 0, -10]), (fE - 0.14, [6, 0, -10]), (fE - 0.03, [2, 0, 34]), (fE + 0.1, [2, 0, 34]), (fE + 0.26, [6, 0, -32]))),
    sport(pos={"cles": [[0, [16.4, 7.6]], [fE + 0.05, [12.9, 9.0]], [1, [12.9, 9.0]]]}, cap=K((0, 90), (fE + 0.05, 90), (fE + 0.25, 72)), expr="joie", bras={"Left Arm": salue(3, 150)})],
   props=[lant_mait(K((0, 1.8), (fE - 0.04, 1.8), (fE + 0.02, 0.0))), bulle("Bonjour !", [11.4, 8.6, 9.3], 3.2, 1, fE + 0.1)]))
# 13 : les élèves : sourires en coin, Tom montre du doigt, « ON A VU ! »
fV = fr(p5[2], T(5, "On"))
plans.append(PL(5, p5[2], CLASSE, CLASSE, CC((-6.3, 12.0, 7.6), (-6.3, -3.6, 3.0), (-6.3, 11.4, 7.3), f=18),
   eleves("nora tom remy ben", nora=dict(expr="malicieux", penche=6), tom=dict(expr=[[0, "malicieux"], [fV, "rire"]], bras=POINTE, penche=8), remy=dict(expr="rire"), ben=dict(expr="malicieux")),
   props=[bulle("ON A VU !", [-6.3, 4.6, 8.8], 4.0, 1, fV, px=140)]))

# ================= 6 « Moi, c'est Lou. J'ai dix ans. | Ma lanterne a toujours été jaune. Jaune comme mon écharpe. | Tranquille. »
p6 = decoupe(6, 27.05, 29.9)
C14 = C((0.9, -54.2, 3.6), (0.45, -58.0, 3.4), (0.9, -51.8, 3.6), (0.45, -55.6, 3.4), f=26, fs=0)
# 14 : Lou remonte la Grand-Rue vers nous en saluant, la tour au bout de la rue ; « LOU, 10 ANS »
plans.append(PL(6, p6[0], J, J, C14,
   [lou(pos=va(0.45, -58.0, 0.45, -55.6), lineaire=True, expr="joie", bras={"Left Arm": [140, 0, 8], "Right Arm": salue(3)}, lanterne=1.4, lanterne_couleur=JAUNE),
    marcheur(tom, -1.6, -62.0, "rire", d=2.4), marcheur(nora, 1.9, -63.5, "sourire", d=2.4), marcheur(lea, -0.4, -66.0, "joie", d=2.4), gary(pos=st(3.0, -60.2), cap=90, expr="sourire", bras=TIENT)],
   props=[etiq(C14, "LOU, 10 ANS", fr(p6[0], T(6, "Lou")), px=84, k=0.66), feuilles(0.4, -57.0, n=7)], grande=1.3))
# 15 : de près : il montre sa lanterne jaune à côté de son écharpe jaune, fier
LO6 = (0.45, -55.6)
C15b = cam(*LO6, 0, d=2.7, az=-12, h=3.8, vh=3.4, f=27, fs=4.0, d2=2.45, dr=0.3)
plans.append(PL(6, p6[1], J, J, C15b,
   [lou(pos=st(*LO6), cap=0, expr=[[0, "sourire"], [0.35, "fier"], [0.75, "sourire-d"]], bras={"Left Arm": K((0, [124, 0, 8]), (0.3, [146, 0, 8])), "Right Arm": [10, 0, 0]},
        tete=K((0, [0, 0, 0]), (0.3, [0, 0, 14]), (0.6, [0, 0, 14]), (0.8, [-8, 0, 0])), lanterne=K((0, 1.4), (0.35, 2.2), (1, 1.8)), lanterne_couleur=JAUNE)],
   props=[eclat_l("lou", fr(p6[1], T(6, "jaune.")), 0.14, 0.9), {"type": "eclat", "pos": devant(C15b, -0.2, -0.16, 7.4), "taille": 0.45, "apparait": fr(p6[1], T(6, "écharpe")), "duree": 0.14}], grande=1.3))
# 16 : « Tranquille. » : clin d'œil
C16 = cam(*LO6, 0, d=2.3, az=10, h=4.6, vh=4.3, f=34, fs=3.2, d2=2.15)
plans.append(PL(6, p6[2], J, J, C16,
   [lou(pos=st(*LO6), cap=0, expr=[[0, "sourire"], [0.3, "clin"]], cligne=False, bras=TIENT, lanterne=1.6, lanterne_couleur=JAUNE)],
   props=[{"type": "eclat", "pos": devant(C16, 0.42, 0.1, 6.0), "taille": 0.5, "apparait": 0.3, "duree": 0.5}], grande=1.3))

# ================= 7 « Jusqu'à lundi. »
# 17 : l'école un matin, les élèves entrent ; l'étiquette « LUNDI » tombe
C17b = C((0.8, -14.5, 2.6), (0.0, 0.5, 9.5), (0.7, -13.0, 2.8), f=22, fs=0)
plans.append(PL(7, decoupe(7)[0], J, MATIN, C17b,
   [lou(pos=va(0.5, -9.6, 0.3, -7.8), lineaire=True, expr="joie", **E), marcheur(lea, -1.4, -6.0, "rire", d=1.6), marcheur(tom, 1.5, -5.0, "joie", d=1.6), marcheur(nora, -0.6, -3.4, "sourire", d=1.4),
    marcheur(theo, 2.4, -8.2, "sourire", d=1.6), marcheur(dex, -2.6, -8.8, "joie", d=1.6), mait(pos=st(-0.9, 0.9), cap=180, expr="sourire", bras={"Right Arm": salue(2)})],
   props=[etiq(C17b, "LUNDI", fr(decoupe(7)[0], T(7, "lundi")), px=120, k=0.5), feuilles(0.0, -6.0, dims=(14.0, 10.0, 9.0), n=7)]))

# ================= 8 « Lundi, une nouvelle arrive dans la classe. | Zoé. »
p8 = decoupe(8, 34.2)
ZO8 = [3.6, 10.2]
# 18 : la classe vue du fond : la maîtresse présente la nouvelle, qui entre par la porte ; toutes les têtes se tournent
plans.append(PL(8, p8[0], CLASSE, CLASSE, CC((2.2, -2.6, 7.0), (2.6, 10.2, 4.0), (2.25, -2.0, 6.9), f=22),   # par-dessus l'épaule de Lou : la maîtresse au fond à gauche, Zoé entre par la droite
   eleves("lou", lou=dict(tete=K((0, [0, 0, -34]), (0.55, [0, 0, -4])), expr=[[0, "sourire"], [0.4, "curieux"]])) +
   [mait(pos=[0.6, 10.8], cap=180, expr="joie", parle=True, bras={"Left Arm": [80, 0, 50]}),
    zoe5(pos={"cles": [[0, [8.8, 10.3]], [0.55, ZO8], [1, ZO8]]}, cap=K((0, 90), (0.45, 90), (0.7, 180)), expr=[[0, "timide"], [0.7, "sourire"]], sans_cartable=True, lanterne=1.2, lanterne_couleur=JAUNE, bras=TIENT)],
   props=[LANT_LOU()]))
# 19 : Zoé, de face : elle sourit, fait coucou
plans.append(PL(8, p8[1], CLASSE, CLASSE, CC((3.4, 4.0, 5.2), (3.6, 10.2, 3.9), (3.45, 4.7, 5.15), f=26, fs=4.0),
   [zoe5(pos=ZO8, cap=180, expr=[[0, "sourire"], [0.35, "joie"]], sans_cartable=True, lanterne=1.3, lanterne_couleur=JAUNE, bras={"Left Arm": [64, 0, 6], "Right Arm": salue(2)})]))

# ================= 9 « Elle s'assoit à côté de moi et elle me dit : T'as un stylo ? »
p9 = decoupe(9, T(9, "T'as") - 0.18)
Z9 = dict(sans_lanterne=True, sans_cartable=True, assis=True, cap=0)
# 20 : Lou et Zoé à leur pupitre, à hauteur d'enfant, de biais depuis l'allée (le bureau de la maîtresse reste hors champ) : elle s'assoit, il la regarde du coin de l'œil
C20 = CC((1.0, 9.6, 5.2), (6.0, 2.0, 2.65), (1.3, 9.1, 5.1), f=17)
plans.append(PL(9, p9[0], CLASSE, CLASSE, C20,
   eleves("lou theo lea malo dex", lou=dict(expr=[[0, "sourire"], [0.45, "curieux-g"]], tete=K((0, [0, 0, 0]), (0.4, [0, 0, 0]), (0.6, [0, 0, -14]))), theo=dict(expr="curieux"), lea=dict(expr="sourire")) +
   [zoe5(pos=list(SIEGES["zoe"]), expr="sourire", z=K((0, 0.9), (0.28, 0.0)), **Z9)],
   props=[LANT_LOU(), LANT_ZOE()]))
# 20 bis : Zoé seule, tournée vers lui (vers nous) : « T'as un stylo ? »
plans.append(PL(9, p9[1], CLASSE, CLASSE, CC((5.5, 6.1, 4.9), (8.6, 2.0, 3.7), (5.6, 5.9, 4.85), f=16, fs=4.0),
   eleves("lea dex", lea=dict(expr="sourire")) + [zoe5(pos=list(SIEGES["zoe"]), expr="sourire", parle=True, tete=[0, 0, 46], cligne=False, **Z9)],
   props=[LANT_ZOE()]))

# ================= 10 « Et là, ma lanterne. Rose. | Rose flamant. »
p10 = decoupe(10, 40.2)
fR10 = fr(p10[0], T(10, "Rose."))
# 21 : sa lanterne sur le pupitre, de près : jaune… puis rose, d'un coup ; derrière, Lou n'en revient pas
plans.append(PL(10, p10[0], CLASSE, CLASSE, CC((5.1, 10.4, 6.55), (4.7, 4.5, 3.55), (5.05, 9.8, 6.3), f=24, fs=4.0),
   eleves("lou theo", lou=dict(expr=[[0, "timide-g"], [fR10, "choc"]], tete=K((0, [0, 0, -30]), (fR10 - 0.1, [0, 0, -30]), (fR10 + 0.05, [-6, 0, -4])), cligne=False), theo=dict(expr="curieux")),
   props=[LANT_LOU(allumee=K((0, 1.0), (fR10, 1.0), (fR10 + 0.05, 3.0), (1, 2.2)), couleur=[[0, JAUNE], [fR10, ROSE]], lum=2.4),
          {"type": "eclat", "pos": [5.35, 5.3, 4.3], "taille": 0.5, "apparait": fR10, "duree": 0.1}, {"type": "coeurs", "pos": [5.35, 4.9, 4.9], "dims": [1.3, 0.3, 3.0], "n": 7, "taille": 0.45, "apparait": fR10 + 0.04}]))
# 22 : Lou, de près, tout rose : « ROSE FLAMANT »
C22b = CC((4.9, 9.4, 5.0), (4.3, 2.0, 4.2), (4.8, 8.8, 5.0), f=30, fs=3.2)
plans.append(PL(10, p10[1], CLASSE, CLASSE, C22b,
   eleves("lou", lou=dict(expr=[[0, "choc"], [0.4, "gene-g"]], cligne=False, tete=[-6, 0, -6])),
   props=[LANT_LOU(allumee=2.4, couleur=ROSE, lum=2.6), etiq(C22b, "ROSE FLAMANT", 0.1, px=78, k=0.74, fond="#ff4f93"), lum([5.6, 6.0, 5.2], 420)]))

# ================= 11 « Je l'ai fourrée dans mon cartable. | Personne n'a vu. | Enfin, je crois. »
p11 = decoupe(11, 42.65, 43.55)
SAC = [1.1, 2.2, 0.0]
fC = fr(p11[0], T(11, "cartable"))
# 23 : au ras du sol : il fourre la lanterne dans son cartable, qui se met à luire
plans.append(PL(11, p11[0], CLASSE, CLASSE, CC((2.5, 9.4, 5.0), (2.9, 2.3, 1.65), (2.55, 8.9, 4.9), f=17),   # de face : Lou à gauche se penche vers l'allée, le cartable par terre à droite
   eleves("lou theo", lou=dict(expr="peur", penche=K((0, 4), (0.45, 14)), cote=K((0, 0), (0.3, -8), (fC, -24)), tete=[-10, 0, 20], bras={"Left Arm": K((0, [96, 0, 0]), (0.3, [90, 0, 10]), (fC, [20, 0, 0]))}, cligne=False), theo=dict(expr="curieux")),
   props=[dict(LANT_LOU(allumee=2.2, couleur=ROSE, lum=2.0), trajet={"cles": [[0, [2.4, 4.3, 3.15]], [0.3, [1.5, 3.9, 3.3]], [fC, [1.1, 2.5, 1.0]]]}, disparait=fC),
          {"type": "sac", "pos": SAC, "cap": 190, "couleur": "#2d5fa8", "lueur": K((0, 0.0), (fC - 0.03, 0.0), (fC + 0.06, 1.3), (1, 1.0))}]))
# 24 : assis bien droit, il sifflote en regardant le plafond ; Zoé écrit
plans.append(PL(11, p11[1], CLASSE, CLASSE, CC((2.7, 9.6, 4.6), (2.9, 2.0, 1.3), (2.7, 9.1, 4.55), f=17),   # de face : Lou en haut à gauche qui sifflote, le cartable qui luit en bas à droite
   eleves("lou theo malo", lou=dict(expr="siffle", tete=[10, 0, -12], cligne=False), theo=dict(expr="curieux")),
   props=[{"type": "sac", "pos": SAC, "cap": 190, "couleur": "#2d5fa8", "lueur": 1.0},
          {"type": "notes", "pos": [2.6, 2.9, 4.5], "dims": [1.4, 0.3, 1.4], "n": 4, "taille": 0.55}]))
# 25 : « Enfin, je crois. » : de l'autre côté de l'allée, Tom a tout vu
C25 = CC((0.4, 5.0, 4.8), (-4.0, 2.2, 3.7), (0.2, 4.9, 4.75), f=16, fs=4.0)
plans.append(PL(11, p11[2], CLASSE, CLASSE, C25,
   eleves("tom nora remy ben", tom=dict(expr=[[0, "curieux-bg"], [0.45, "malicieux-g"]], tete=K((0, [-8, 0, -50]), (0.4, [-8, 0, -50]), (0.6, [0, 0, -30])), cligne=False, penche=4), nora=dict(expr="sourire")),
   props=[lum([-1.2, 3.0, 3.0], 110)]))

# ================= 12 « Le problème, c'est la deuxième règle. | Si ta lanterne reste rose cinq jours et que tu ne dis rien, | elle s'éteint. Pour toujours. »
p12 = decoupe(12, 47.1, 49.95)
LIT_A = (-1.55, 2.0)
# 26 : le soir, dans sa chambre : Lou assis dans son lit regarde sa lanterne rose sur la table de nuit ; « RÈGLE N°2 »
C26 = C((1.25, -3.0, 5.6), (-1.1, 2.6, 3.4), (0.95, -2.3, 5.4), f=20, fs=0)
plans.append(PL(12, p12[0], GR, NUIT, C26,
   [lou_lit(pos=st(*LIT_A), cap=180, assis=True, z=1.0, expr=[[0, "inquiet"], [0.6, "soupir"]], tete=K((0, [-8, 0, 40]), (0.7, [-14, 0, 30])), bras=GRENIER_BRAS)],
   props=[etiq(C26, "RÈGLE N°2", fr(p12[0], T(12, "deuxième")), px=100, k=0.62)], chevet=1.3, chevet_couleur=ROSE))
# 27 : le calendrier au-dessus de la lanterne : cinq jours, cinq croix
ZC = 6.25
def case5(j): c = case(j, jours=5); return [c[0], c[1] - 0.05, c[2] + (ZC - CALZ)]
tj = [T(12, "lanterne"), T(12, "rose"), T(12, "jours"), T(12, "que"), T(12, "rien")]
plans.append(PL(12, p12[1], GR, NUIT, C((-0.6, -1.0, 4.6), (-0.64, 2.5, 2.8), (-0.6, -0.7, 4.5), f=25, fs=0),
   [], props=[{"type": "calendrier_soirs", "pos": [CALX, 2.6 * M - 0.5, ZC], "larg": CALL, "jours": 5, "titre": "5 JOURS"}] +
              [{"type": "croix", "pos": case5(j), "taille": 0.5, "apparait": fr(p12[1], tj[j])} for j in range(5)], chevet=1.3, chevet_couleur=ROSE))
# 28 : la lanterne clignote, puis s'éteint ; dans le noir, Lou ouvre de grands yeux
fX = fr(p12[2], T(12, "s'éteint") + 0.35)
plans.append(PL(12, p12[2], GR, NUIT, C((-0.2, 0.35, 4.2), (-1.2, 2.06, 3.5), (-0.24, 0.5, 4.15), f=17, fs=0),
   [lou_lit(pos=st(*LIT_A), cap=180, assis=True, z=1.0, expr=[[0, "inquiet-g"], [fX, "peur-g"]], cligne=False, tete=[-10, 0, 40], bras={"Left Arm": [6, 0, -2], "Right Arm": [24, 0, 4]})],
   chevet=K((0, 1.3), (fX - 0.2, 1.1), (fX - 0.1, 0.25), (fX - 0.05, 0.9), (fX, 0.0)), chevet_couleur=ROSE))

# ================= 13 « Le fils du boucher a attendu six jours. | Il se cogne dans les lampadaires depuis le CE2. »
p13 = decoupe(13, 53.95)
FB = (2.6, -49.4); LAMP = (3.6, -45.4)
# 29 : à la tombée du soir, le fils du boucher secoue sa lanterne : éteinte pour toujours ; « JOUR 6 »
C29 = cam(*FB, 0, d=3.0, az=-16, h=3.8, vh=3.2, f=28, fs=0, d2=2.7, dr=0.22)
plans.append(PL(13, p13[0], J, S, C29,
   [boucher_fils(pos=st(*FB), cap=0, expr=[[0, "triste"], [0.5, "soupir"]], bras={"Left Arm": K((0, [120, 0, 8]), (0.15, [132, 0, 14]), (0.3, [120, 0, 2]), (0.45, [132, 0, 14]), (0.7, [150, 0, 8]))}, tete=[-6, 0, 16]),
    marcheur(lea, 0.2, -54.0, "rire", d=2.0), marcheur(tom, 1.4, -56.0, "joie", d=2.0)],
   props=[etiq(C29, "JOUR 6", fr(p13[0], T(13, "six")), px=120, k=0.5), croix("milo", 0.2)], grande=1.6))
# 30 : il marche le nez en l'air et rentre dans le réverbère
fB = fr(p13[1], T(13, "lampadaires"))
C31b = C((2.0, -42.6, 3.2), (3.55, -45.8, 3.6), (2.05, -42.9, 3.2), f=30, fs=0)
plans.append(PL(13, p13[1], J, S, C31b,
   [boucher_fils(pos={"cles": [[0, st(3.55, -49.2)], [fB, st(3.55, -45.8)], [fB + 0.12, st(3.55, -46.4)], [1, st(3.55, -46.4)]]}, cap=0, expr=[[0, "sourire"], [fB, "choc"], [fB + 0.2, "pleure"]],
                 tete=K((0, [14, 0, 0]), (fB, [14, 0, 0]), (fB + 0.1, [-10, 0, 0])), bras=TIENT),
    marcheur(nora, 1.6, -52.6, "surpris", d=1.6), marcheur(dex, 2.4, -55.0, "rire", d=1.6)],
   props=[{"type": "eclat", "pos": [3.5 * M, -45.55 * M, 5.3], "taille": 1.3, "apparait": fB, "duree": 0.22}, {"type": "eclat", "pos": [3.35 * M, -45.7 * M, 6.6], "taille": 0.8, "apparait": fB + 0.1, "duree": 0.3},
          bulle("Aïe !", devant(C31b, 0.4, 0.66, 10.0), 2.4, 1, fB + 0.06, emission=0.07)], grande=1.6))

# ================= 14 « Mardi, je l'ai enroulée dans trois chaussettes. | On aurait dit un jambon. Un jambon qui brille. »
p14 = decoupe(14, 58.8)
ZMAR = dict(Z9, sans_echarpe=True)       # dès mardi, Zoé n'a plus son écharpe : elle est enroulée autour de quelque chose, sur son pupitre
def paquet_zoe(l=0.16): return {"type": "baluchon", "pos": [9.95, 4.5, 4.2], "taille": 1.0, "lueur": l, "couleur": VIOLET}
JAMBON = [4.9, 4.0, 3.12]; TJ = 0.42
fJ = fr(p14[0], T(14, "enroulée"))
C31 = CC((1.0, 9.6, 5.2), (6.0, 2.0, 2.65), (1.3, 9.1, 5.1), f=17)
# 31 : mardi : Lou pose fièrement un gros paquet de chaussettes sur son pupitre ; Zoé le regarde, intriguée
plans.append(PL(14, p14[0], CLASSE, CLASSE, C31,
   eleves("lou theo lea malo dex", lou=dict(expr=[[0, "sourire"], [fJ + 0.1, "fier"]], bras={"Right Arm": K((0, [20, 0, 0]), (fJ, [84, 0, -14]), (fJ + 0.3, [30, 0, 0]))}), theo=dict(expr="curieux"), lea=dict(expr="curieux")) +
   [zoe5(pos=list(SIEGES["zoe"]), expr=[[0, "sourire"], [fJ + 0.15, "curieux-g"]], tete=K((0, [0, 0, 0]), (fJ, [0, 0, 0]), (fJ + 0.25, [0, 0, 36])), **ZMAR)],
   props=[etiq(C31, "MARDI", fr(p14[0], T(14, "Mardi")), px=120, k=0.5), {"type": "jambon", "pos": [5.7, 3.2, 3.12], "taille": TJ, "apparait": fJ, "lueur": 0.5}, paquet_zoe()]))   # dans le plan à deux, le jambon se pose entre eux (de près, il est devant Lou)
# 32 : le « jambon », de près : la lueur rose passe entre les chaussettes ; Théo se penche
fB2 = fr(p14[1], T(14, "brille"))
plans.append(PL(14, p14[1], CLASSE, CLASSE, CC((4.5, 9.0, 4.6), (4.5, 4.1, 3.4), (4.5, 8.5, 4.5), f=24, fs=4.0),
   eleves("lou theo", lou=dict(expr=[[0, "fier"], [0.35, "gene"]], cligne=False, tete=[-8, 0, 0]), theo=dict(expr="curieux")),
   props=[{"type": "jambon", "pos": JAMBON, "taille": TJ, "lueur": K((0, 0.4), (max(0.05, fB2 - 0.25), 0.4), (fB2, 1.1), (fB2 + 0.12, 0.5), (1, 0.9))},
          {"type": "eclat", "pos": [5.2, 4.8, 4.1], "taille": 0.45, "apparait": fB2, "duree": 0.12}]))

# ================= 15 « Mercredi, je l'ai peinte en vert. | Résultat : elle brillait marron. »
p15 = decoupe(15, 63.4)
fP = fr(p15[0], T(15, "peinte"))
# 33 : mercredi, sur le banc de la place : pot de peinture, pinceau, la lanterne devient verte.
# Caméra du côté de sa main droite (az < 0) : le bras qui lève la lanterne ne passe plus devant son visage. Le bras droit traverse devant la poitrine
# et le pinceau touche le côté de la lanterne (rotations calculées : poing à 0,5 stud de l'axe de l'épaule, pinceau de 1,5 stud dans l'axe +Y du bras).
C33 = cam(*BANC, 180, d=3.3, az=-20, h=4.2, vh=3.4, f=28, fs=0, d2=3.05, az2=-16, dr=0.16)
P_HAUT, P_BAS, P_RETRAIT = [23, -65, 91], [-1, -55, 112], [20, -65, 62]
plans.append(PL(15, p15[0], J, J, C33,
   [lou(pos=st(*BANC), cap=180, assis=True, z=0.12, sans_cartable=True, main_d="pinceau", expr=[[0, "concentre"], [0.75, "fier"]], tete=K((0, [-12, 0, 10]), (0.75, [-3, 0, 14])),
        bras={"Left Arm": [150, 0, 10], "Right Arm": K((0, P_HAUT), (0.17, P_BAS), (0.34, P_HAUT), (0.51, P_BAS), (0.68, P_HAUT), (0.86, P_RETRAIT))},
        lanterne=1.3, lanterne_couleur=[[0, ROSE], [fP, "#57d35f"]], lanterne_peinte=VERT)],
   props=[etiq(C33, "MERCREDI", fr(p15[0], T(15, "Mercredi")), px=96, k=0.62, sy=0.74), {"type": "pot_peinture", "pos": [-5.2 * M, 0.72 * M, 1.62]}]))
# 34 : résultat, de près : la lanterne verte brille… marron
LO15 = (-3.9, -1.2)
fM = fr(p15[1], T(15, "brillait"))
plans.append(PL(15, p15[1], J, J, cam(*LO15, 180, d=2.7, az=-14, h=4.0, vh=3.5, f=28, fs=3.2, d2=2.5, dr=0.18),
   [lou(pos=st(*LO15), cap=180, sans_cartable=True, expr=[[0, "fier"], [fM, "surpris-bd"], [fM + 0.3, "soupir"]], cligne=False, bras=MONTRE, tete=K((0, [0, 0, 16]), (1, [-4, 0, 20])),
        lanterne=K((0, 0.3), (fM - 0.05, 0.3), (fM + 0.05, 0.6), (1, 0.5)), lanterne_couleur=[[0, "#57d35f"], [fM, "#6b3410"]], lanterne_peinte=VERT)]))

# ================= 16 « Tom a crié : | Lou est amoureux d'une patate ! »
p16 = decoupe(16, 66.2)
LO16 = (-3.4, -2.6); TO16 = (-1.7, -3.7)
# 35 : Tom, de près, hilare, qui montre du doigt
plans.append(PL(16, p16[0], J, J, cam(*TO16, vers(TO16, LO16), d=2.6, az=-30, h=4.5, vh=4.2, f=32, fs=4.0, d2=2.4),
   [tom(pos=st(*TO16), cap=vers(TO16, LO16), expr="rire", parle=True, bras=dict(POINTE, **{"Left Arm": [40, 0, 6]}), lanterne=1.2, penche=6)]))
# 36 : toute la cour rit : « UNE PATATE ! » ; Lou voudrait disparaître ; au fond, Zoé ne rit pas
fPa = fr(p16[1], T(16, "patate"))
plans.append(PL(16, p16[1], J, J, CK((0, (-0.9, -9.4, 8.2), (-3.2, -2.8, 3.6)), (1, (-1.3, -8.2, 7.0), (-3.2, -2.8, 3.8)), f=24, fs=0),
   [lou(pos=st(*LO16), cap=188, sans_cartable=True, expr=[[0, "gene"], [fPa, "triste-bas"]], bras=TIENT, penche=K((0, 0), (1, 8)), lanterne=2.0, lanterne_couleur=MARRON, lanterne_peinte=VERT),
    tom(pos=st(-1.9, -3.3), cap=vers((-1.9, -3.3), LO16), expr="rire", parle=True, bras=dict(POINTE, **{"Left Arm": [40, 0, 6]}), lanterne=1.2, saut=[0.3, 2.4]),
    lea(pos=st(-4.9, -3.0), cap=vers((-4.9, -3.0), LO16), expr="rire", lanterne=1.2, bras=TIENT, saut=[0.25, 2.0]), nora(pos=st(-4.4, -1.0), cap=vers((-4.4, -1.0), (-3.2, -9.0)), expr="rire", lanterne=1.2, bras=POINTE),
    theo(pos=st(-2.4, -0.9), cap=vers((-2.4, -0.9), (-3.2, -9.0)), expr="joie", lanterne=1.2, bras=TIENT, saut=[0.3, 2.8]), dex(pos=st(-1.2, -1.4), cap=vers((-1.2, -1.4), LO16), expr="rire", lanterne=1.2, bras=TIENT),
    zoe5(pos=st(-5.5, -0.2), cap=vers((-5.5, -0.2), LO16), expr="inquiet", sans_lanterne=True, sans_cartable=True, sans_echarpe=True, bras={"Left Arm": [-30, 0, 0], "Right Arm": [-30, 0, 0]})],
   props=[bulle("UNE PATATE !", [-2.6 * M, -3.3 * M, 9.6], 4.6, -1, fPa, px=130), bulle("Ha ha !", [-4.7 * M, -2.6 * M, 8.8], 2.6, 1, min(0.92, fPa + 0.2))]))

# ================= 17 « Jeudi, je l'ai laissée à la maison. | Sauf qu'ici, sans lanterne, tu ne passes pas la grille de l'école. »
p17 = decoupe(17, 70.15)
GRILLE = {"type": "grille", "pos": [0.0, -27.0 * M, 0.0]}
GA = (2.6, -27.9)
# 37 : jeudi : la lanterne rose, restée sur la table de nuit, à côté de l'ours en peluche
C37 = C((0.7, -0.5, 4.4), (-0.75, 2.3, 2.6), (0.5, -0.1, 4.2), f=26, fs=0)
plans.append(PL(17, p17[0], GR, "interieur_jour", C37, [], props=[etiq(C37, "JEUDI", fr(p17[0], T(17, "Jeudi")), px=120, k=0.5)], chevet=0.9, chevet_couleur=ROSE, jour=True))
# 38 : la grille de l'école : les élèves entrent en montrant leur lanterne au gardien ; Lou arrive les mains vides
plans.append(PL(17, p17[1], J, MATIN, C((1.2, -38.8, 4.4), (0.5, -27.0, 4.2), (1.0, -37.8, 4.6), f=24, fs=0),
   [lou(pos=va(0.4, -33.6, 0.4, -30.4), lineaire=True, expr="sourire", sans_lanterne=True),
    tom(pos=va(-1.0, -29.4, -1.0, -26.2), lineaire=True, expr="rire", bras=LEVE, lanterne=1.5), nora(pos=va(1.2, -31.0, 1.0, -27.8), lineaire=True, expr="sourire", bras=LEVE, lanterne=1.5),
    lea(pos=va(-0.4, -25.0, -0.6, -22.5), lineaire=True, expr="joie", **E),
    gardien(pos=st(*GA), cap=160, expr="determine", tete=K((0, [0, 0, -20]), (0.6, [0, 0, 10])))],
   props=[GRILLE, feuilles(0.3, -31.0, dims=(18.0, 16.0, 10.0), n=8)]))

# ================= 18 « Le gardien m'a renvoyé chez moi. | Devant Zoé. »
p18 = decoupe(18, 74.6)
LO18 = (0.5, -29.3); ZO18 = (0.5, -25.0)
# 39 : vu de la cour : le gardien tend le bras, « NON ! » ; Lou repart, tête basse
plans.append(PL(18, p18[0], J, MATIN, C((0.9, -33.4, 4.6), (1.4, -27.6, 4.4), (0.9, -33.0, 4.5), f=24, fs=0),
   [gardien(pos=st(1.9, -27.6), cap=180, expr="colere", bras={"Right Arm": [86, 0, 10]}),
    lou(pos={"cles": [[0, st(*LO18)], [0.5, st(*LO18)], [1, st(0.8, -29.9)]]}, cap=K((0, 0), (0.4, 0), (0.62, 180), (1, 180)), expr=[[0, "gene"], [0.4, "triste-bas"]], sans_lanterne=True, penche=K((0, 0), (0.6, 9))),
    zoe5(pos=st(*ZO18), cap=180, expr="surpris", sans_lanterne=True, sans_echarpe=True, bras={"Left Arm": [-30, 0, 0], "Right Arm": [-30, 0, 0]})],
   props=[GRILLE, bulle("NON !", [1.9 * M, -27.6 * M, 10.6], 2.8, -1, 0.1, px=140)]))
# 40 : Zoé, de l'autre côté de la grille, a tout vu
plans.append(PL(18, p18[1], J, MATIN, cam(*ZO18, 180, d=2.5, az=12, h=4.5, vh=4.3, f=34, fs=3.2, d2=2.3),
   [zoe5(pos=st(*ZO18), cap=180, expr=[[0, "surpris"], [0.5, "inquiet"]], sans_lanterne=True, sans_echarpe=True, cligne=False, tete=[0, 0, -8], bras={"Left Arm": [-30, 0, 0], "Right Arm": [-30, 0, 0]}),
    marcheur(lea, -2.6, -22.0, "joie", d=1.0), marcheur(theo, 0.6, -21.0, "sourire", d=1.0)]))

# ================= 19 « Vendredi. Cinquième jour. | Ma lanterne clignotait déjà, comme une ampoule en fin de vie. »
p19 = decoupe(19, 77.85)
LO19 = (0.3, -50.4)
# 41 : vendredi : tout petit dans la Grand-Rue, Lou monte vers l'école, sa lanterne rose clignote
C41 = CK((0, (1.6, -58.6, 15.0), (0.3, -50.6, 3.0)), (1, (1.3, -56.6, 11.0), (0.3, -50.2, 3.6)), f=24, fs=0)
plans.append(PL(19, p19[0], J, MATIN, C41,
   [lou(pos=va(0.3, -52.6, *LO19), lineaire=True, expr="inquiet", bras=TIENT, lanterne=1.9, lanterne_couleur=ROSE, lanterne_clignote=True, lanterne_lum=2.0)],
   props=[etiq(C41, "VENDREDI", fr(p19[0], T(19, "Vendredi")), px=100, k=0.62), dict(etiq(C41, "JOUR 5", fr(p19[0], T(19, "Cinquième")), sy=0.4, px=110, k=0.44, fond="#ff4f93")), feuilles(0.3, -51.0, dims=(18.0, 14.0, 12.0), n=10)]))
# 42 : de près : il la regarde clignoter
plans.append(PL(19, p19[1], J, MATIN, cam(*LO19, 180, d=2.7, az=-14, h=3.4, vh=3.35, f=28, fs=2.8, d2=2.45, az2=-8, dr=0.2),
   [lou(pos=st(*LO19), cap=180, expr=[[0, "inquiet"], [0.5, "peur"]], cligne=False, bras={"Left Arm": K((0, [110, 0, 6]), (0.4, [150, 0, 6]))}, tete=K((0, [-8, 0, 8]), (0.8, [-4, 0, 14])),
        lanterne=2.0, lanterne_couleur=ROSE, lanterne_clignote=True, lanterne_lum=2.0)]))

# ================= 20 « J'avais deux solutions. Le noir pour toujours, | ou la honte pendant une récré. | J'ai choisi la récré. »
p20 = decoupe(20, 83.25, 84.85)
LO20 = (0.6, -11.0)
C43 = cam(*LO20, 180, d=3.6, az=14, h=4.0, vh=4.6, f=28, fs=0, d2=3.3)
recre = lambda: [marcheur(lea, -2.6, -5.0, "rire", d=1.2), marcheur(theo, 2.8, -4.0, "joie", d=1.2), tom(pos=st(-0.6, -3.2), cap=120, expr="rire", lanterne=1.2, saut=[0.3, 2.2]),
                 nora(pos=st(0.4, -3.0), cap=-120, expr="joie", lanterne=1.2, parle=True)]
# 43 : dans la cour, Lou réfléchit ; première bulle : « LE NOIR ? »
plans.append(PL(20, p20[0], J, J, C43,
   [lou(pos=st(*LO20), cap=180, sans_cartable=True, expr=[[0, "pensif"], [0.4, "pensif-hg"]], bras=TIENT, tete=K((0, [0, 0, 0]), (0.45, [10, 0, 14])), lanterne=1.8, lanterne_couleur=ROSE, lanterne_clignote=True)] + recre(),
   props=[bulle("LE NOIR ?", devant(C43, 0.2, 0.56, 10.0), 3.2, 1, fr(p20[0], T(20, "noir")), px=130)]))
# 44 : deuxième bulle : « LA HONTE ? »
C44 = cam(*LO20, 180, d=3.0, az=-16, h=4.2, vh=4.7, f=30, fs=0, d2=2.8, dr=0.1)
plans.append(PL(20, p20[1], J, J, C44,
   [lou(pos=st(*LO20), cap=180, sans_cartable=True, expr=[[0, "pensif-hd"], [0.6, "inquiet"]], bras=TIENT, tete=[10, 0, -14], lanterne=1.8, lanterne_couleur=ROSE, lanterne_clignote=True)] + recre(),
   props=[bulle("LA HONTE ?", devant(C44, -0.18, 0.58, 10.0), 3.3, -1, fr(p20[1], T(20, "honte")), px=130)]))
# 45 : « J'ai choisi la récré. » : contre-plongée, le poing serré
plans.append(PL(20, p20[2], J, J, C((0.9, -13.2, 1.6), (0.55, -11.0, 4.9), (0.85, -12.9, 1.8), f=24, fs=0),
   [lou(pos=st(*LO20), cap=180, sans_cartable=True, expr="determine", cligne=False, bras={"Left Arm": [64, 0, 6], "Right Arm": K((0, [20, 0, 0]), (0.35, [150, 0, 14]))}, lanterne=2.0, lanterne_couleur=ROSE, lanterne_clignote=True)],
   props=[feuilles(0.6, -11.5, dims=(12.0, 8.0, 10.0), n=7)]))

# ================= 21 « J'ai traversé la cour, la lanterne au bout du bras. Rose. | Devant trois cent douze élèves. »
p21 = decoupe(21, 88.65)
fR21 = fr(p21[0], T(21, "Rose"))
haie = [lea(pos=st(-4.6, -2.6), cap=180, expr=[[0, "sourire"], [0.3, "surpris"]], lanterne=1.2, bras=TIENT), tom(pos=st(-3.2, -2.2), cap=180, expr=[[0, "rire"], [0.4, "choc"]], lanterne=1.2),
        nora(pos=st(-1.8, -2.7), cap=180, expr=[[0, "joie"], [0.5, "surpris"]], lanterne=1.2, bras=TIENT), theo(pos=st(-0.4, -2.3), cap=180, expr=[[0, "sourire"], [0.6, "emerveille"]], lanterne=1.2),
        dex(pos=st(1.0, -2.7), cap=180, expr=[[0, "sourire"], [0.7, "surpris"]], lanterne=1.2, bras=TIENT), remy(pos=st(2.3, -2.2), cap=180, expr="curieux", lanterne=1.2)]
# 46 : travelling : Lou traverse la cour, le bras tendu, la lanterne rose bien haut ; les têtes se tournent une à une
plans.append(PL(21, p21[0], J, J, C((-3.1, -9.6, 3.2), (-1.1, -6.0, 2.9), (-6.6, -9.6, 3.2), (-4.6, -6.0, 2.9), f=24, fs=0),
   [lou(pos=va(-1.1, -6.0, -4.6, -6.0), lineaire=True, sans_cartable=True, expr=[[0, "concentre"], [fR21, "determine"]], cligne=False, bras={"Left Arm": [104, 0, 0]}, tete=[0, 0, 30],
        lanterne=K((0, 2.0), (fR21, 2.0), (fR21 + 0.06, 3.2), (1, 2.6)), lanterne_couleur=ROSE, lanterne_clignote=True, lanterne_lum=2.5)] + haie,
   props=[{"type": "clone", "de": d, "pos": st(x, y), "cap": 180} for d, x, y in (("lea", -5.6, -0.9), ("tom", -2.4, -0.7), ("nora", 0.2, -0.9), ("dex", 3.2, -0.8), ("theo", -3.9, -0.6), ("remy", 1.7, -0.7))]))
# 47 : toute la cour vue d'en haut : un grand cercle d'élèves autour de lui ; « 312 ÉLÈVES »
ROS = (0.0, -6.0)
fo_p, fo_c = foule(ROS, [(2.9, 9, 0), (4.3, 13, 12), (5.7, 16, 4)])
C47 = CK((0, (0.5, -17.5, 31.0), (0.0, -6.2, 2.0)), (1, (0.4, -15.5, 26.0), (0.0, -6.0, 3.0)), f=24, fs=0)
plans.append(PL(21, p21[1], J, J, C47,
   [lou(pos=st(*ROS), cap=180, sans_cartable=True, expr="determine", bras={"Left Arm": [160, 0, 8]}, tete=[14, 0, 0], lanterne=3.0, lanterne_couleur=ROSE, lanterne_clignote=True, lanterne_lum=4)] + fo_p,
   props=fo_c + [etiq(C47, "312 ÉLÈVES", fr(p21[1], T(21, "trois")), px=92, k=0.72, sy=0.66), lum([0.0, -6.0 * M, 8.0], 2600, rayon=1.4)]))

# ================= 22 « Ils ont tous fait ouuuuh. | Même le gardien. »
p22 = decoupe(22, 93.05)
fOu = fr(p22[0], T(22, "ouuuuh"))
OU = dict(bras={"Left Arm": [64, 0, 6], "Right Arm": [150, 0, -30]})
# 48 : par-dessus l'épaule de Lou : toute l'école sur le perron, « OUUUH ! »
plans.append(PL(22, p22[0], J, J, C((0.0, -10.6, 13.5), (0.0, -2.6, 4.0), (0.0, -10.0, 12.9), f=22, fs=0),
   [lou(pos=st(*ROS), cap=0, sans_cartable=True, expr="gene", bras={"Left Arm": [122, 0, 56]}, lanterne=2.8, lanterne_couleur=ROSE, lanterne_clignote=True, lanterne_lum=4),
    lea(pos=st(-1.5, -1.5), cap=180, expr="malicieux", lanterne=0.9, **OU), tom(pos=st(-0.5, -1.3), cap=180, expr="rire", lanterne=0.9, saut=[0.25, 2.2], bras=POINTE),
    nora(pos=st(0.55, -1.35), cap=180, expr="emerveille", lanterne=0.9, **OU), theo(pos=st(1.55, -1.55), cap=180, expr="malicieux", lanterne=0.9, bras=TIENT),
    dex(pos=st(-2.5, -2.0), cap=180, expr="rire", lanterne=0.9, saut=[0.3, 2.0], bras=TIENT), remy(pos=st(2.5, -2.1), cap=180, expr="emerveille", lanterne=0.9, **OU),
    ben(pos=st(-3.5, -2.6), cap=170, expr="malicieux", lanterne=0.9, bras=TIENT), malo(pos=st(3.5, -2.7), cap=190, expr="rire", lanterne=0.9, bras=POINTE)],
   props=[{"type": "clone", "de": d, "pos": st(x, y), "cap": 180} for d, x, y in (("nora", -2.0, -0.4), ("theo", -1.0, -0.2), ("lea", 0.0, -0.1), ("tom", 1.0, -0.2), ("remy", 2.0, -0.4), ("dex", 3.0, -0.9), ("malo", -3.0, -0.9))] +
         [bulle("OUUUH !", [0.0, -1.6 * M, 12.2], 9.0, 1, fOu, px=170),
          lum([0.0, -5.4 * M, 7.5], 2400, rayon=1.2)]))
# 49 : même le gardien
GA22 = (4.2, -9.0)
plans.append(PL(22, p22[1], J, J, cam(*GA22, vers(GA22, ROS), d=3.9, az=-10, h=5.2, vh=5.5, f=28, fs=3.2, d2=3.7),
   [gardien(pos=st(*GA22), cap=vers(GA22, ROS), expr=[[0, "malicieux"], [0.12, "surpris"], [0.7, "joie"]], bras={"Right Arm": [150, 0, -30], "Left Arm": [150, 0, 30]}, penche=4)],
   props=[bulle("Ouuuh !", [GA22[0] * M - 1.5, GA22[1] * M + 0.6, 9.5], 2.9, 1, 0.12, px=120)]))

# ================= 23 « Zoé était près du banc. | Elle tenait quelque chose dans son dos, enroulé dans son écharpe. | Ça clignotait aussi. »
p23 = decoupe(23, 95.45, 98.1)
ZO = (-3.6, -0.9); LO23 = (-3.75, -2.25); YM = -1.575   # plans à deux : 1,35 m entre eux (deux lanternes levées tiennent côte à côte) ; YM = le milieu
DZ = dict(cap=210, tete=[0, 0, 10]); DL = dict(cap=vers(LO23, ZO) - 30, tete=[0, 0, -10])   # plans à deux : chacun ouvre son corps de 30° vers la caméra
LEVEE = {"Left Arm": [145, 0, 8]}   # lanterne levée à hauteur du visage, du bras opposé à la caméra
ZDOS = {"Left Arm": [-40, 0, -8], "Right Arm": [-34, 0, 8]}
def zoe_f(**k): return zoe5(**dict(dict(pos=st(*ZO), cap=180, sans_cartable=True, sans_echarpe=True, lanterne=1.6, lanterne_couleur=ROSE, lanterne_clignote=True, bras=ZDOS), **k))
def paquet(**k): return dict({"type": "baluchon", "suit": ["zoe", 0, 0, 0], "couleur": VIOLET, "lueur": 1.0, "clignote": True}, **k)
def lou_f(**k): return lou(**dict(dict(pos=st(*LO23), cap=vers(LO23, ZO), sans_cartable=True, lanterne=2.2, lanterne_couleur=ROSE, lanterne_clignote=True, bras=TIENT), **k))
# 50 : la foule s'écarte : près du banc, Zoé, toute seule, les mains dans le dos ; Lou, de dos, la regarde
plans.append(PL(23, p23[0], J, J, C((-2.5, -7.6, 5.8), (-3.6, -1.2, 2.6), (-2.6, -7.2, 5.7), f=32, fs=0),
   [zoe_f(expr="timide"), lou(pos=st(-3.3, -5.6), cap=vers((-3.3, -5.6), ZO), sans_cartable=True, expr="surpris", bras={"Left Arm": [100, 0, 30]}, lanterne=2.4, lanterne_couleur=ROSE, lanterne_clignote=True, lanterne_lum=2),
    lea(pos=st(-6.6, -4.4), cap=vers((-6.6, -4.4), ZO), expr="curieux", lanterne=1.0, bras=TIENT), tom(pos=st(-0.6, -4.6), cap=vers((-0.6, -4.6), ZO), expr="curieux", lanterne=1.0, bras=TIENT),
    nora(pos=st(-0.9, -2.2), cap=vers((-0.9, -2.2), ZO), expr="surpris", lanterne=1.0, bras=TIENT)],
   props=[paquet()]))
DOS = {"Left Arm": [-80, 0, -8], "Right Arm": [-70, 0, 8]}

# 51 : derrière elle : dans son dos, un paquet enroulé dans son écharpe violette ; plus loin, Lou qui cherche à voir, sa lanterne rose levée
Z51 = (ZO[0], ZO[1] - 0.82); L51 = (-1.85, -2.56)   # ce plan est joué 0,82 m plus loin du mur : le banc reste derrière la caméra
plans.append(PL(23, p23[1], J, J, C((-3.706, 0.356, 1.6), (-2.647, -2.29, 1.6), (-3.68, 0.29, 1.6), f=20, fs=0),
   [zoe_f(pos=st(*Z51), expr="timide", bras=DOS), lou_f(pos=st(*L51), cap=vers(L51, Z51), expr=[[0, "surpris"], [0.6, "curieux"]], lanterne_droite=True, bras={"Right Arm": [105, 0, -8], "Left Arm": [8, 0, 0]}, penche=6)],
   props=[paquet()]))
# 52 : le paquet, de près : ça clignote aussi
plans.append(PL(23, p23[2], J, J, C((-3.03, 0.94, 2.6), (-3.2, -0.32, 1.9), (-3.04, 0.85, 2.55), f=24, fs=3.2),
   [zoe_f(expr="timide", bras=DOS)], props=[paquet(), lum([-3.1 * M, -0.2 * M, 2.8], K((0, 500), (0.2, 90), (0.35, 520), (0.5, 60), (0.62, 540), (0.8, 110), (1, 520)))]))

# ================= 24 « J'ai dit : Pourquoi tu la caches ? »
p24 = decoupe(24)
COTE = lambda d=5.3, h=4.5, f=28, x=-3.75, y=YM, bas=0.3: C((x + d, y, h), (x, y, h - bas), (x + d - 0.3, y, h), f=f, fs=0)   # caméra de côté, à d mètres ; bas = visée plus basse (les visages montent)
C53 = COTE(5.6, 4.2, 28, y=YM + 0.25, bas=1.2)
plans.append(PL(24, p24[0], J, J, C53,
   [zoe_f(expr=[[0, "timide-g"], [0.6, "surpris-g"]], **DZ), lou_f(expr="curieux-d", parle=True, bras={"Left Arm": [115, 0, 6], "Right Arm": [70, 0, 10]}, **DL)],
   props=[paquet(), bulle("Pourquoi tu la caches ?", devant(C53, -0.1, 0.62, 16.0), 6.4, -1, fr(p24[0], T(24, "Pourquoi")), px=96)]))

# ================= 25 « Elle n'a rien répondu. | Elle a déroulé l'écharpe. »
p25 = decoupe(25, 102.25)
# 54 : Zoé, de près : elle ne dit rien, elle rougit
C54z = cam(*ZO, 180, d=2.4, az=-8, h=4.5, vh=4.3, f=34, fs=3.2, d2=2.25)
plans.append(PL(25, p25[0], J, J, C54z,
   [zoe_f(expr=[[0, "timide-bas"], [0.6, "timide"]], cligne=False, tete=K((0, [-10, 0, 0]), (0.7, [0, 0, 0])))],
   props=[paquet(), bulle("...", devant(C54z, 0.5, 0.62, 7.0), 1.5, -1, 0.15)]))
# 55 : de face : elle ramène le paquet devant elle, tire sur l'écharpe : elle tombe, la lanterne apparaît
fD = fr(p25[1], T(25, "l'écharpe")); assert 0.32 < fD < 0.6, fD
C55 = cam(*ZO, 180, d=3.0, az=-12, h=4.3, vh=2.9, f=30, fs=3.2, d2=2.75, dr=0.31)
plans.append(PL(25, p25[1], J, J, C55,
   [zoe_f(expr=[[0, "timide-bas"], [fD, "surpris-bas"], [min(0.97, fD + 0.3), "sourire"]], cligne=False, tete=K((0, [-8, 0, 0]), (fD, [-12, 0, 14]), (1, [-2, 0, 6])),
          bras={"Left Arm": K((0, [-40, 0, -8]), (0.14, [60, 0, 6]), (0.3, [132, 0, 8]), (1, [140, 0, 8])),
                "Right Arm": K((0, [-34, 0, 8]), (0.14, [20, 0, 0]), (0.3, [96, 0, 50]), (fD, [96, 0, 50]), (fD + 0.2, [14, 0, 0]))},
          lanterne=K((0, 1.6), (fD, 1.6), (min(0.99, fD + 0.08), 3.2), (1, 2.8)), lanterne_lum=2.0)],
   props=[paquet(disparait=fD), dict({"type": "ruban", "couleur": VIOLET, "apparait": fD}, trajet={"cles": [[0, [-10.6, -4.6, 3.3]], [fD, [-10.6, -4.6, 3.3]], [1, [-10.2, -5.0, 0.7]]]}),
          {"type": "eclat", "pos": [-10.6, -4.8, 3.9], "taille": 1.2, "apparait": fD, "duree": 0.3}]))

# ================= 26 « Rose. »
p26 = decoupe(26)
fR26 = fr(p26[0], T(26, "Rose"))
STABLE = lambda f0: K((0, 2.0), (f0, 2.0), (min(0.99, f0 + 0.1), 3.4), (1, 3.0))
# 56 : les deux lanternes face à face, roses toutes les deux ; elles cessent de clignoter (Zoé tient la sienne de la main droite : son visage reste visible)
C56 = C((0.7, YM, 4.0), (-3.75, YM, 3.5), (0.4, YM, 4.0), f=30, fs=0)
plans.append(PL(26, p26[0], J, J, C56,
   [zoe_f(expr="sourire-g", bras={"Right Arm": [145, 0, -8], "Left Arm": [8, 0, 0]}, lanterne_droite=True, lanterne_clignote=False, lanterne_lum=2.5, lanterne=STABLE(fR26), **DZ),
    lou_f(expr="emerveille", bras=LEVEE, lanterne_clignote=False, lanterne_lum=2.5, lanterne=STABLE(fR26), **DL)],
   props=[coeurs("zoe", fR26, n=7), coeurs("lou", fR26 + 0.04, n=7), {"type": "eclat", "pos": [-3.75 * M + 1.2, YM * M, 3.7], "taille": 1.1, "apparait": fR26, "duree": 0.3}]))

# ================= 27 « Depuis lundi. | Depuis le stylo. »
p27 = decoupe(27, 106.2)
FIN = dict(lanterne=3.0, lanterne_couleur=ROSE, lanterne_clignote=False, lanterne_lum=2.5)
# 57 : Zoé, de près, ose enfin sourire ; « DEPUIS LUNDI » au-dessus de sa lanterne
C57 = cam(*ZO, 180, d=2.5, az=-14, h=4.2, vh=3.2, f=34, fs=3.2, d2=2.3, dr=0.32)
plans.append(PL(27, p27[0], J, J, C57,
   [zoe_f(expr=[[0, "timide"], [0.4, "joie"]], bras=MONTRE, **FIN)],
   props=[etiq(C57, "DEPUIS LUNDI", fr(p27[0], T(27, "lundi")), sx=0.36, sy=0.8, px=80, k=0.48, fond="#ff4f93"), coeurs("zoe", 0.0, n=7)]))
# 58 : de face : elle sort le stylo de sa poche et le brandit à côté de son visage
C58 = cam(*ZO, 180, d=3.1, az=0, h=4.2, vh=3.3, f=28, fs=3.2, d2=2.9)
plans.append(PL(27, p27[1], J, J, C58,
   [zoe_f(expr=[[0, "joie"], [0.35, "malicieux"]], main_d="stylo", bras={"Left Arm": [150, 0, 6], "Right Arm": K((0, [20, 0, 0]), (0.5, [104, 0, 10]))}, **FIN)],
   props=[{"type": "eclat", "pos": [ZO[0] * M - 1.3, ZO[1] * M - 2.0, 5.4], "taille": 1.0, "apparait": 0.5, "duree": 0.4}, coeurs("zoe", 0.0, n=5)]))

# ================= 28 « Le stylo, d'ailleurs, | elle ne me l'a jamais rendu. »
p28 = decoupe(28, 108.75)
# 59 : Lou tend la main : « Mon stylo ? »
CL = vers(LO23, ZO)
C59 = cam(*LO23, CL, d=3.3, az=-12, h=4.2, vh=3.3, f=30, fs=0, d2=3.1, dr=0.1)
plans.append(PL(28, p28[0], J, J, C59,
   [lou_f(expr=[[0, "sourire"], [0.3, "curieux"]], parle=True, bras={"Left Arm": [140, 0, 8], "Right Arm": K((0, [16, 0, 0]), (0.35, [82, 0, 14]))}, **FIN)],
   props=[bulle("Mon stylo ?", devant(C59, 0.12, 0.8, 10.0), 2.7, -1, 0.3, px=110), coeurs("lou", 0.0, n=5)]))
# 60 : image finale : elle part en courant vers nous, le stylo levé, Lou à ses trousses ; toute la cour les acclame, deux lanternes roses
fo2_p, fo2_c = foule(ROS, [(4.2, 12, 0), (5.3, 14, 10)], graine=8, trou=(180, 27))   # la foule s'ouvre devant la caméra
plans.append(PL(28, p28[1], J, S, CK((0, (0.6, -9.5, 4.6), (-0.45, -3.3, 2.4)), (1, (1.2, -12.0, 6.6), (0.15, -6.2, 2.2)), f=28, fs=0),
   [zoe5(pos={"cles": [[0, st(-0.1, -3.6)], [1, st(0.5, -6.6)]]}, court=True, penche=-9, tete=[10, 0, 0], sans_cartable=True, sans_echarpe=True, main_d="stylo", expr="rire", bras={"Right Arm": [122, 0, 0], "Left Arm": [128, 0, 14]}, **FIN),
    lou(pos={"cles": [[0, st(-1.2, -2.85)], [1, st(-0.6, -5.85)]]}, court=True, penche=-9, tete=[10, 0, 0], sans_cartable=True, expr="joie", lanterne_droite=True, bras={"Right Arm": [128, 0, -10]}, **FIN)] + fo2_p,
   props=fo2_c + [{"type": "confettis", "pos": [0.0, -5.0 * M, 0.5], "dims": [30.0, 20.0, 14.0], "n": 150, "taille": 0.36}, coeurs("zoe", 0.0, n=6), coeurs("lou", 0.05, n=6),
                  lucioles(0.0, -6.0, dims=(26.0, 22.0, 12.0), n=50)], grande=K((0, 1.4), (1, 3.4)), grande_lum=120))

# ---- bande-son : recette douce de l'ép. 4 v6 (un son par action visible, niveaux en LUFS, aucune ambiance en boucle) ; les sons sont posés à l'heure de la voix
AVANCE = {"bulle": 0.12, "bulle2": 0.05}   # sons dont le sommet arrive après le début : ils partent un peu plus tôt
DEB = [round(sum(q["poids"] for q in plans[:k]), 3) for k in range(len(plans))]
def ST(t, son, niveau=-27, ton=0):
    i = max(k for k in range(len(plans)) if DEB[k] <= t + 1e-6)
    d = dict(plan=i, frac=round(min(0.999, (t - DEB[i]) / plans[i]["poids"]), 3), son=son, niveau=niveau)
    if ton: d["ton"] = ton
    if son in AVANCE: d["avance"] = AVANCE[son]
    return d
SONS = [ST(0.08, "tinte2", -28), ST(1.88, "coeur2", -28), ST(2.71, "eclosion2", -26),                                   # la lanterne, le cœur, « rose »
        ST(3.43, "oh", -30.5), ST(3.43, "bulle", -31), ST(3.74, "bulle", -31, 3),                                          # « Oh ! », « Hi hi ! »
        ST(4.55, "scintille2", -28), ST(5.08, "bulle2", -29),                                                           # toute la rue en rose
        ST(7.95, "coeur2", -29.5), ST(8.12, "etiquette", -28), ST(10.82, "lueur2", -28),                                   # le boulanger, « DEPUIS 1987 », la fromagère passe
        ST(13.14, "tinte2", -28, -3), ST(14.23, "etiquette", -27, 2), ST(14.9, "oups2", -28),                            # la sienne reste blanche, « 40 ANS »
        ST(18.2, "lueur2", -27.5), ST(18.62, "bulle", -30.5),                                                             # la lumière par les oreilles du maire
        ST(19.85, "coeur2", -28), ST(22.30, "oups2", -27.5), ST(22.51, "bulle", -30, -4),                                  # la maîtresse : cœurs, lanterne éteinte, « Bonjour ! »
        ST(24.40, "bulle", -29), ST(24.46, "rires", -29.5),                                                             # « ON A VU ! »
        ST(25.88, "etiquette", -27), ST(28.16, "tinte2", -28), ST(30.17, "clin2", -27),                                  # « LOU, 10 ANS », jaune, clin d'œil
        ST(31.41, "etiquette", -27, -2),                                                                                # « LUNDI »
        ST(34.28, "scintille2", -27),                                                                                   # Zoé
        ST(35.42, "rebond", -28), ST(36.81, "question2", -27),                                                          # elle s'assoit, « T'as un stylo ? »
        ST(39.48, "eclosion2", -26), ST(39.64, "coeur2", -30), ST(40.30, "etiquette", -28.5, 3),                           # ROSE, « ROSE FLAMANT »
        ST(41.55, "froisse", -29.5), ST(42.02, "bloop", -29.5), ST(42.70, "sifflote", -28.5), ST(44.05, "question2", -28, -3),  # dans le cartable, il sifflote, Tom a vu
        ST(46.17, "etiquette", -27),                                                                                    # « RÈGLE N°2 »
        ST(47.44, "note", -30, 9), ST(48.17, "note", -30, 7), ST(48.59, "note", -30, 4), ST(48.98, "note", -30, 2), ST(49.47, "note", -30),  # cinq croix : la sol mi ré do
        ST(50.0, "clignote2", -29.5), ST(50.45, "oups2", -27.5),                                                            # elle clignote, elle s'éteint
        ST(53.29, "etiquette", -27, -2), ST(54.84, "bong", -27.5), ST(55.0, "bulle", -30.5),                                 # « JOUR 6 », le réverbère, « Aïe ! »
        ST(56.89, "etiquette", -27), ST(57.58, "rebond", -28), ST(60.70, "lueur2", -28.5),                                 # « MARDI », le jambon, il brille
        ST(61.67, "etiquette", -27, 2), ST(62.55, "froisse", -29.5), ST(62.87, "bloop", -28), ST(64.69, "oups2", -27),      # « MERCREDI », le pinceau, vert, marron
        ST(67.15, "bulle", -28), ST(67.56, "rires", -29),                                                               # « UNE PATATE ! »
        ST(68.40, "etiquette", -28.5, 4),                                                                                 # « JEUDI »
        ST(73.14, "bulle", -27, -5), ST(74.0, "oups2", -28),                                                            # « NON ! »
        ST(76.13, "etiquette", -27), ST(76.94, "etiquette", -28, 2), ST(78.45, "clignote2", -27),                        # « VENDREDI », « JOUR 5 », elle clignote
        ST(82.0, "question2", -28), ST(83.61, "question2", -28, 2), ST(85.43, "tinte2", -26),                            # le noir ? la honte ? la récré
        ST(88.73, "eclosion2", -27), ST(89.57, "etiquette", -28.5), ST(89.62, "oh", -30.5),                                  # Rose, « 312 ÉLÈVES »
        ST(91.89, "ouuuh", -27.5), ST(93.24, "ouuuh_grave", -28.5),                                                     # toute la cour, puis le gardien
        ST(98.28, "clignote2", -28, 3),                                                                                 # ça clignotait aussi
        ST(100.07, "bulle", -28), ST(101.35, "bulle2", -29), ST(102.62, "froisse", -29),                                  # « Pourquoi tu la caches ? », « … », l'écharpe déroulée
        ST(104.42, "eclosion2", -25.5), ST(104.62, "coeur2", -30),                                                        # Rose.
        ST(105.54, "etiquette", -27), ST(106.69, "clin2", -27), ST(107.62, "bulle", -29),                                                         # « DEPUIS LUNDI », le stylo
        ST(108.78, "hourra", -27.5), ST(109.25, "scintille2", -29)]                                                       # toute la cour les acclame
AMBIANCES = []
TRANSITIONS = [dict(scene=5, son="souffle3", niveau=-29), dict(scene=6, son="souffle4", niveau=-30), dict(scene=8, son="souffle3", niveau=-29), dict(scene=12, son="souffle4", niveau=-30),
               dict(scene=13, son="souffle3", niveau=-29), dict(scene=14, son="souffle4", niveau=-30), dict(scene=15, son="souffle3", niveau=-29), dict(scene=17, son="souffle4", niveau=-30),
               dict(scene=19, son="souffle3", niveau=-29), dict(scene=23, son="souffle4", niveau=-30)]
json.dump({"motsCles": ["rose", "lanterne", "amoureux", "Zoé", "stylo", "jambon", "patate", "ouuuuh", "jamais", "secret", "blanche", "oreilles", "clignotait", "Rose.", "récré."],
           "plans": plans, "sons": SONS, "ambiances": AMBIANCES, "transitions": TRANSITIONS}, open(out, "w"), ensure_ascii=False, indent=0)
print(len(plans), "plans,", round(sum(p["poids"] for p in plans), 2), "s")
