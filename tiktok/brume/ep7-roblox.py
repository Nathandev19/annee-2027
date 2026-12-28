# Épisode 7 « Cent douze jours » : découpage Roblox (76 plans pour 1 min 36).
# Règle de l'épisode : si tu fais attendre quelqu'un, tu te figes aussi longtemps. Tom sabote le rendez-vous de Lou et Zoé ; c'est lui qui se fige.
# Mise en scène réglée sur la comparaison du 28 déc : un événement par plan, plans de 1,3 s, 40 % de plans larges, lumière froide (« jour_frais »),
# sous-titres un mot à la fois au centre, héros à l'image avant 7 s, fin coupée avant la réponse.
#   python3 ep7-roblox.py PLAN_SORTIE.json
# Unités : la place et la rue en mètres (st) ; maison_lou, dentiste, boucherie, piscine et pont en studs (voir roblox/lieux3.py).
import json, sys, math, os
ICI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(ICI, 'ep6-roblox.py'), encoding='utf-8').read().split('\n# ================= 0 ')[0].replace('ep6-minutage.json', 'ep7-minutage.json').replace('os.path.dirname(os.path.abspath(__file__))', 'ICI'))   # outils de l'ép. 6
def T(s, mot, n=0):   # comme dans l'ép. 6, en ignorant aussi l'espace insécable (« Tom ! »)
    m = [w['a'] for w in MI['mots'] if w['s'] == s and w['mot'].lower().strip(' .,:;?!\u00a0«»') == mot.lower()]
    if len(m) <= n: raise SystemExit(f'mot introuvable : scène {s}, « {mot} »')
    return m[n]
FONDUS = {}; CKC = lambda *l, f=26: {"de": [list(l[0][1]), list(l[0][2])], "cles": [[k, [list(a), list(b)]] for k, a, b in l], "focale": f, "fstop": 0}   # trajet de caméra en studs (lieux3)
J, MATIN = "jour_frais", "matin_frais"; PLACE = "place"
CHEZ, DENT, BOUCH, PIS, PONT = "maison_lou", "dentiste", "boucherie", "piscine", "pont"
VIOLET = [0.16, 0.05, 0.34]; HEURE = "#1f5fa8"

# ---------------------------------------------------------------- distribution
def semelle(d, c): d = dict(d); d["tenue"] = dict(d.get("tenue") or {}, semelle=c); return d   # une semelle claire vue de face ressemble à un livre ouvert
def lou(**k): return dict(dict(sans(semelle(_lou(), "#c98a5a")), souliers=ORANGE, grosses={"Left Leg": 1.05, "Right Leg": 1.05}, sans_cartable=True), **k)
def lou_ch(**k): return lou(nus=["Left Leg", "Right Leg"], **k)          # en chaussettes, de 16 h 00 à la fin
def tom(**k): return dict(dict(sans(_tom()), sans_cartable=True), **k)
_zoe = zoe
def zoe(**k): return dict(dict(sans(semelle(_zoe(), "#4a4266")), echarpe=VIOLET, sans_cartable=True, montre=True), **k)
def plombier(**k): return dict(dict(id="plombier", avatar="principal", echelle=1.2, coiffe="facteur", tenue=dict(veste="#2f6fb5", capuche=False, poche=False, bandes=False, boutons=True, pantalon="#2f6fb5", chaussures="#5b3a24")), **k)
def cliente(**k): return dict(dict(id="cliente", avatar="nora", echelle=1.18, tenue=dict(veste="#57a773", capuche=False, poche=False, bandes=False, boutons=True, pantalon="#3b4658", chaussures="#f1ede4")), **k)
def dentiste(**k): return dict(dict(id="dentiste", avatar="teacher", echelle=1.2, tenue=dict(veste="#ffffff", capuche=False, poche=False, bandes=False, boutons=True, col="#bfe3ee", pantalon="#dfe9f2", chaussures="#ffffff")), **k)
def boucher(**k): return dict(dict(id="boucher", avatar="fogg", echelle=1.25, tenue=dict(veste="#f4f7fa", capuche=False, poche=False, bandes=False, boutons=True, pantalon="#a92c2a", chaussures="#2b2b33")), **k)
def maitresse(**k): return dict(dict(id="maitresse", avatar="mom", echelle=1.2, tenue=dict(veste="#3aa0c0", capuche=False, poche=False, bandes=False, boutons=True, col="#f1ede4", pantalon="#34507f", chaussures="#7a2f22")), **k)
def mamie(**k): return dict(dict(id="mamie", avatar="grandma", echelle=1.12, tenue=dict(veste="#8e7ac8", capuche=False, poche=False, bandes=False, boutons=True, col="#f1ede4", chaussures="#4a5268", semelle="#343a4d")), **k)
def monsieur(**k): return dict(dict(id="monsieur", avatar="dad", echelle=1.2, tenue=dict(veste="#34507f", capuche=False, poche=False, bandes=False, boutons=True, col="#f1ede4", pantalon="#2b2b38", chaussures="#5b3a24")), **k)
def maire(**k): return dict(dict(id="maire", avatar="mayor", echelle=1.22, tenue=dict(chaussures="#5b3a24", mains=False)), **k)

# ---------------------------------------------------------------- outils
POSE_COURSE = {"Left Arm": [58, 0, 0], "Right Arm": [-52, 0, 0]}; JAMBES_COURSE = {"Left Leg": [-38, 0, 0], "Right Leg": [46, 0, 0]}
OUVERTS = {"Left Arm": [88, 0, 82], "Right Arm": [88, 0, -82]}            # bras en croix
def clac(x, y, f, h=3.4):                                              # au moment où quelqu'un devient statue
    return [poussiere([x, y, 0.3], f, 18, 0.6), eclat([x + 1.9, y - 1.6, h + 1.6], f, 0.9, 0.22), eclat([x - 1.9, y - 1.6, h], f + 0.03, 0.7, 0.2)]
def heure(c, t, ap=0.0, **k): return etiq(c, t, ap, **dict(dict(fond=HEURE, px=150, k=0.44, sy=0.84), **k))
def pig(x, y, z, cap=180, t=1.0, **k): return dict({"type": "pigeon", "pos": [x, y, z], "cap": cap, "taille": t, "picore": True}, **k)
def perchoir(x, y, e=1.2, t=0.95):                                      # pigeons sur la tête et les épaules d'une statue de face (cap 180)
    return [pig(x, y, 6.35 * e - 0.35, 150, t), pig(x - 1.5 * e, y, 4.02 * e, 215, t), pig(x + 1.5 * e, y, 4.02 * e, 165, t)]
def vole(depuis, vers, f, cap=180, t=1.0): return {"type": "pigeon", "pos": depuis, "cap": cap, "taille": t, "trajet": {"cles": [[0, depuis], [f, vers], [1, vers]]}}
FOND = lambda *l: [marche(p, x, y, e, d=d) for p, x, y, e, d in l]

# ================= 0 « Dans cette ville, si tu fais attendre quelqu'un, tu te figes aussi longtemps. »
scene(0, "attendre", "figes")
# 0 : la place vue d'en haut, grand jour ; la foule contourne un homme de pierre arrêté en pleine course, des pigeons dessus
SX, SY = 0.0, -17.0
PL(0, 0, PLACE, J, CK((0, (1.0, -23.4, 12.6), (0.0, -14.0, 1.6)), (1, (0.6, -22.0, 9.2), (0.0, -14.4, 1.9)), f=21),
   [monsieur(pos=st(SX, SY), cap=180, fige=True, expr="choc", bras=POSE_COURSE, jambes=JAMBES_COURSE, penche=12), marche(lea, -2.0, -20.0, "sourire", d=2.6), marche(ben, 1.9, -13.4, "sourire", d=-2.6), livreur(pos=va(-3.4, -14.6, -1.5, -15.4), lineaire=True, expr="sourire"), marche(dex, 1.3, -20.6, "curieux", d=2.4), papi(pos=va(3.6, -15.0, 2.2, -16.4), lineaire=True, expr="sourire")],
   props=[pig(SX * M, SY * M - 0.6, 7.0, 170, 1.15), pig(SX * M - 1.75, SY * M - 0.5, 4.9, 215, 1.1), pig(SX * M + 1.75, SY * M - 0.5, 4.9, 165, 1.1), pig(2.4, SY * M - 3.4, 0.22, 60, 1.1), pig(-2.6, SY * M - 2.6, 0.22, 250, 1.1), vole([9, SY * M + 4, 14], [0.9, SY * M + 0.7, 7.0], 0.8, 140, 1.1)])
# 1 : une dame attend en tapant du pied ; il arrive en courant… et clac, pierre
f1 = fr(BORNES[0][1], T(0, "te"))
C1 = C((0.7, -15.3, 4.8), (0.1, -9.0, 3.6), (0.5, -14.6, 4.6), f=25)
PL(0, 1, PLACE, J, C1, [monsieur(pos=va(-2.0, -8.8, -0.4, -9.1), lineaire=True, court=True, expr=[[0, "inquiet"], [0.5, "choc"]], fige_a=0.72), cliente(pos=st(1.0, -9.0), cap=140, expr=[[0, "colere"], [0.72, "surpris"]], bras=CROISE), marche(lea, -1.4, -6.9, "curieux", d=-0.6)], props=[FONT] + clac(-0.85 * M, -9.0 * M, 0.72))
# 2 : son visage de pierre ; un pigeon se pose sur sa tête
PL(0, 2, PLACE, J, cam(0.0, -9.0, 180, d=3.3, az=-14, h=5.4, vh=4.6, f=28, fs=0, d2=2.8), [monsieur(pos=st(0.0, -9.0), cap=180, fige=True, expr="choc", bras=POSE_COURSE, jambes=JAMBES_COURSE), cliente(pos=st(1.7, -7.6), cap=190, expr="soupir", bras=CROISE)], props=[FONT, vole([6.5, -9.0 * M - 2, 11.0], [0.0, -9.0 * M - 0.2, 7.2], 0.45, 170, 1.1), pig(-1.75, -9.0 * M, 4.9, 200, 1.0)])

# ================= 1 « Tu arrives avec cinq minutes de retard ? Cinq minutes en statue. »
scene(1, ("cinq", 1))
C3 = cam(0.1, -46.0, 180, d=5.0, az=8, h=4.2, vh=3.3, f=26, fs=0, d2=4.6)
# 3 : Ben arrive, essoufflé, cinq minutes de retard
PL(1, 0, PLACE, J, C3, [ben(pos={"cles": [[0, st(-2.6, -44.0)], [0.6, st(-0.65, -46.0)], [1, st(-0.65, -46.0)]]}, court=True, expr=[[0, "inquiet"], [0.65, "sourire"]], bras={"Right Arm": salue(2)}), dex(pos=st(0.85, -46.0), cap=165, expr=[[0, "colere"], [0.6, "furieux-g"]], bras=CROISE, tete=[0, 0, 24]), marche(lea, 1.9, -41.0, "sourire", d=-1.2)], props=[etiq(C3, "+ 5 MIN", 0.5, px=130, k=0.5, sy=0.84)])
C4 = cam(0.05, -46.0, 180, d=5.0, az=-4, h=4.2, vh=3.2, f=26, fs=0, d2=4.6)
# 4 : statue, le bras encore levé ; Dex accroche son cartable à la main de Ben et s'en va
PL(1, 1, PLACE, J, C4, [ben(pos=st(-0.65, -46.0), cap=185, fige=True, expr="sourire", bras={"Right Arm": [152, 0, -8]}, jambes={"Left Leg": [14, 0, 0]}), dex(pos=st(0.75, -46.0), cap=165, expr=[[0, "rire"], [0.6, "malicieux"]], bras={"Right Arm": K((0, [20, 0, 0]), (0.5, [96, 0, 30]))}, saut=[0.15, 2.0])], props=clac(-0.65 * M, -46.0 * M, 0.0) + [etiq(C4, "5:00", 0.05, fin=0.5, fond="#5d6b7c", px=150, k=0.4, sy=0.84), etiq(C4, "4:59", 0.5, fond="#5d6b7c", px=150, k=0.4, sy=0.84)])

# ================= 2 « Moi, c'est Lou, dix ans, et je n'ai jamais été figé. Pas une seconde. »
scene(2, "et", "Pas")
LR0 = (0.0, -45.0); C5 = cam(*LR0, 180, d=4.8, az=6, h=3.0, vh=3.3, f=26, fs=0, d2=4.1)
# 5 : Lou déboule et freine devant nous
PL(2, 0, PLACE, J, C5, [lou(pos={"cles": [[0, st(0.6, -40.6)], [0.42, st(*LR0)], [1, st(*LR0)]]}, court=True, cap=180, expr=[[0, "joie"], [0.45, "sourire"]], bras=JOIE), marche(papi, -2.0, -40.5, "curieux", d=-1.0)], props=[poussiere([0, LR0[1] * M - 1.0, 0.3], 0.38, 16, 0.6), etiq(C5, "LOU, 10 ANS", 0.36, px=100, k=0.62, sy=0.84)])
# 6 : il slalome entre trois statues dans la Grand-Rue
STAT = lambda: [monsieur(pos=st(-1.5, -47.6), cap=200, fige=True, expr="choc", bras=POSE_COURSE, jambes=JAMBES_COURSE), cliente(pos=st(1.5, -50.4), cap=160, fige=True, expr="surpris", bras={"Right Arm": [120, 0, 0]}, jambes={"Right Leg": [30, 0, 0]}), livreur(pos=st(-1.3, -53.6), cap=190, fige=True, expr="choc", bras={"Left Arm": [150, 0, 10]}, jambes=JAMBES_COURSE)]
PL(2, 1, PLACE, J, CK((0, (0.9, -58.6, 6.4), (0.0, -50.0, 3.2)), (1, (0.4, -57.6, 5.2), (0.0, -51.0, 3.2)), f=24), [lou(pos={"cles": [[0, st(0.4, -46.0)], [0.35, st(0.5, -49.0)], [0.7, st(-0.1, -52.0)], [1, st(0.4, -54.6)]]}, court=True, expr="joie")] + STAT(), props=[pig(-1.5 * M, -47.6 * M, 7.3, 200), pig(1.5 * M, -50.4 * M, 7.2, 160)])
# 7 : clin d'œil
PL(2, 2, PLACE, J, cam(*LR0, 180, d=2.9, az=-12, h=4.7, vh=3.6, f=29, fs=0, d2=2.5), [lou(pos=st(*LR0), cap=180, expr=[[0, "fier"], [0.45, "clin"]], bras=CROISE, tete=K((0, [0, 0, 0]), (0.5, [6, 0, 10])))])

# ================= 3 « Le plombier avait dit : « Je passe entre huit heures et midi. » Il est venu onze jours plus tard. »
scene(3, "Il", "jours")
C8 = CC((4.2, -17.5, 5.2), (0.2, -3.0, 4.6), (3.2, -15.6, 5.0), f=26)
# 8 : au téléphone, tranquille, il promet
C8b = cam(-0.3, -46.0, 180, d=4.0, az=-10, h=4.8, vh=4.2, f=27, fs=0, d2=3.4)
PL(3, 0, PLACE, J, C8b, [plombier(pos=st(-0.3, -46.0), cap=180, parle=True, main_d="telephone", expr=[[0, "sourire"], [0.7, "malicieux"]], bras={"Right Arm": [150, 0, 12], "Left Arm": K((0, [10, 0, 0]), (0.4, [66, 0, 20]), (0.7, [40, 0, 0]), (1, [66, 0, 20]))}, tete=K((0, [0, 0, -8]), (1, [4, 0, 10]))), marche(lea, 1.6, -41.0, "sourire", d=-1.4)], props=[dit(C8b, "Entre 8 h et midi !", 0.32, sy=0.8, D=8.0, px=92, larg=0.8)])
# 9 : la cliente attend sur le pas de sa porte, les jours défilent
PL(3, 1, CHEZ, J, C8, [cliente(pos=[0.0, -1.2], cap=180, z=0.45, expr=[[0, "espoir"], [0.5, "colere"]], bras=HANCHES, tete=K((0, [0, 0, 24]), (0.5, [0, 0, -24])))], porte=100, props=[etiq(C8, "JOUR 1", 0.0, fin=0.5, px=130, k=0.5, sy=0.84), etiq(C8, "JOUR 6", 0.5, px=130, k=0.5, sy=0.84)])
# 10 : jour 11, il arrive en sifflotant
C10 = CC((2.4, -21.0, 5.6), (-1.0, -3.4, 4.4), (1.8, -19.2, 5.2), f=26)
PL(3, 2, CHEZ, J, C10, [plombier(pos=[[-4.6, -6.4], [-3.0, -5.4]], lineaire=True, cap=-130, expr="siffle", bras={"Left Arm": [30, 0, 0]}), cliente(pos=[0.7, -0.6], cap=160, z=0.45, expr="furieux", bras=CROISE)], porte=100, props=[etiq(C10, "JOUR 11", 0.0, px=130, k=0.54, sy=0.84)])

# ================= 4 « Depuis, il est devant la porte, le doigt à un centimètre de la sonnette. Les pigeons l'adorent. »
scene(4, "le", "Les")
PX, PY = 1.95, -4.0     # il fait face à la sonnette (mur vers +Y), le bras droit tendu
def fige_porte(**k): return plombier(**dict(dict(pos=[PX, PY], cap=0, fige=True, main_d="index", expr="siffle", tete=[0, 0, -68], bras={"Right Arm": [91, 0, 0], "Left Arm": [8, 0, 0]}), **k))
PIGP = lambda: [pig(PX, PY, 7.35, 30, 1.1), pig(PX - 1.8, PY, 4.9, 330, 1.05), pig(PX + 1.8, PY + 2.3, 4.85, 90, 0.9)]
# 11 : de dos, devant la porte, en pierre ; la cliente boit son café à la fenêtre… dans l'embrasure
PL(4, 0, CHEZ, J, CC((11.6, -13.0, 6.6), (0.9, -2.2, 4.3), (10.4, -11.8, 6.2), f=26), [fige_porte(), cliente(pos=[-3.0, -3.4], cap=-120, z=0.0, expr=[[0, "soupir"], [0.5, "colere-d"]], bras=CROISE, tete=[0, 0, 20])], porte=100, props=[{"type": "caisse_outils", "pos": [0.4, -6.4, 0.24], "cap": 20}, pig(PX, PY, 7.35, 200, 1.1), pig(-3.4, -6.0, 0.24, 100), pig(0.2, -7.4, 0.24, 20)])
# 12 : le doigt, la sonnette, un centimètre
PL(4, 1, CHEZ, J, CC((8.0, -5.0, 7.0), (3.9, -1.0, 4.6), (7.0, -4.2, 6.4), f=30), [fige_porte()])
# 13 : couvert de pigeons, un autre se pose
PL(4, 2, CHEZ, J, CC((12.2, -5.2, 6.4), (2.2, -3.4, 4.6), (11.2, -5.0, 6.3), f=27), [fige_porte()], props=PIGP() + [vole([-4.5, -8.0, 11.5], [4.6, PY - 0.8, 1.35], 0.5, 300, 1.0), {"type": "caisse_outils", "pos": [4.6, -5.6, 0.24], "cap": 20}, pig(-0.6, -4.6, 0.24, 20, 1.1), pig(1.2, -6.6, 0.24, 320, 1.1)])

# ================= 5 « Le maire, lui, a promis une piscine il y a six ans. Elle est prête. »
scene(5, ("il", 0))
C14 = C((0.5, -14.6, 7.4), (0.0, -8.0, 3.8), (0.3, -13.4, 6.6), f=25)
# 14 : devant la foule, il lève les bras : une piscine !
PL(5, 0, PLACE, J, C14, [maire(pos=st(0.0, -8.0), cap=180, z=0.9, parle=True, expr=[[0, "fier"], [0.5, "joie"]], bras={"Left Arm": K((0, [30, 0, 0]), (0.55, [158, 0, 16])), "Right Arm": K((0, [30, 0, 0]), (0.55, [158, 0, -16]))}), lea(pos=st(-1.05, -10.2), cap=0, expr="joie", bras=JOIE, saut=[0.4, 2.2]), ben(pos=st(1.05, -10.2), cap=0, expr="joie", bras=JOIE, saut=[0.4, 2.4])], props=[FONT, {"type": "confettis", "pos": [0, -8.0 * M, 0.5], "dims": [12.0, 4.0, 10.0], "n": 40, "taille": 0.34, "apparait": 0.5}, dit(C14, "Une piscine !", 0.5, sy=0.82, D=13.0, px=110)])
# 15 : la voilà, immense, prête
PL(5, 1, PIS, J, CKC((0, (-1.6, -20.0, 6.6), (0.0, 0.0, 5.0)), (0.35, (-0.8, -17.0, 11.0), (0.0, 4.0, 3.6)), (1, (0.0, -4.0, 22.0), (0.0, 17.5, 0.0)), f=23), [maire(pos=[0.0, -1.6], cap=180, expr="fier", bras=HANCHES)], props=[{"type": "ruban_inaug", "pos": [0, 0.2, 4.4]}])

# ================= 6 « Mais s'il coupe le ruban, il se fige six ans. Alors il dit qu'il cherche les ciseaux. »
scene(6, "il", "Alors", "cherche")
RUB = {"type": "ruban_inaug", "pos": [0, 0.2, 4.4]}
# 16 : les ciseaux tremblent devant le ruban
PL(6, 0, PIS, J, CC((-2.6, 11.4, 7.6), (1.7, -2.4, 5.2), (-1.8, 9.8, 7.2), f=27), [maire(pos=[0.9, -2.9], cap=8, main_d="ciseaux", expr=[[0, "inquiet"], [0.5, "peur"]], tete=[-8, 0, 0], bras={"Right Arm": K((0, [92, 0, 0]), (0.3, [112, 0, 3]), (0.45, [106, 0, -3]), (0.6, [113, 0, 3]), (0.8, [106, 0, -3]), (1, [114, 0, 2]))}, penche=6)], props=[RUB])
C17 = CC((3.4, -14.0, 5.0), (0.0, -1.6, 4.9), (2.6, -12.8, 5.2), f=26)
# 17 : ce qui l'attend : six ans de pierre, les pigeons, les feuilles
PL(6, 1, PIS, J, C17, [maire(pos=[0.0, -1.8], cap=180, fige=True, main_d="ciseaux", expr="choc", bras={"Right Arm": [74, 0, -4], "Left Arm": [30, 0, 0]})], props=[etiq(C17, "6 ANS", 0.1, px=160, k=0.46, sy=0.84), pig(0, -1.8, 9.2, 160, 1.1), pig(1.8, -1.8, 4.95, 150, 1.1), feuilles(0.0, -0.8, dims=(14.0, 6.0, 9.0), n=22), {"type": "ruban_inaug", "pos": [0, 0.2, 4.4]}])
# 18 : les enfants attendent en rang avec leurs bouées ; il cache les ciseaux dans son dos
PL(6, 2, PIS, J, CC((4.6, -21.0, 6.4), (-0.6, -3.4, 4.2), (4.0, -19.4, 6.0), f=25), [maire(pos=[1.9, -2.6], cap=172, main_d="ciseaux", expr=[[0, "inquiet"], [0.5, "siffle"]], bras={"Right Arm": [-46, 0, 20], "Left Arm": [-40, 0, -14]}), lea(pos=[-3.5, -4.6], cap=-70, expr="colere", bras=CROISE), ben(pos=[-1.3, -5.6], cap=-40, expr="colere", bras=HANCHES)], props=[RUB])
# 19 : vu de derrière : les ciseaux sont là, dans son dos
PL(6, 3, PIS, J, CC((-3.4, 12.0, 6.8), (0.4, -2.4, 5.0), (-2.6, 10.4, 6.2), f=26), [maire(pos=[0.6, -2.4], cap=180, main_d="ciseaux", expr="siffle", tete=[0, 0, 40], bras={"Right Arm": [-34, 0, 26], "Left Arm": [-30, 0, -20]}), lea(pos=[-1.9, -7.0], cap=-15, expr="colere", bras=CROISE), ben(pos=[3.4, -7.0], cap=15, expr="soupir")])

# ================= 7 « Moi, j'arrive en avance partout. Chez le dentiste, j'étais là avant le dentiste. »
scene(7, "Chez", "avant")
# 20 : il file dans la Grand-Rue, tout le monde s'écarte
PL(7, 0, PLACE, J, CK((0, (1.8, -38.5, 3.0), (0.2, -44.0, 3.4)), (1, (1.2, -43.0, 8.0), (0.0, -56.0, 3.0)), f=24), [lou(pos=va(0.0, -41.6, 0.2, -52.0), lineaire=True, court=True, expr="joie"), papi(pos=st(-1.7, -47.0), cap=-90, expr="surpris", bras=JOIE), livreur(pos=st(1.7, -50.0), cap=90, expr="rire"), marche(remy, -1.6, -56.0, "rire", d=1.5)], props=[feuilles(0.0, -48.0, dims=(12.0, 30.0, 6.0), n=16)])
# 21 : l'aube, le cabinet fermé, Lou assis sur la marche
PL(7, 1, DENT, MATIN, CC((3.6, -19.4, 5.0), (0.0, -1.0, 3.3), (2.8, -17.0, 4.8), f=25), [lou(pos=[-0.9, -1.4], cap=180, assis=True, z=-0.9, expr=[[0, "sourire"], [0.5, "siffle"]], bras={"Left Arm": [26, 0, 0], "Right Arm": [26, 0, 0]}, tete=K((0, [0, 0, 14]), (1, [0, 0, -18])))])
# 22 : le dentiste arrive, sursaute ; Lou lui fait coucou
C22 = CC((2.0, -18.0, 5.4), (0.7, -2.6, 3.9), (1.7, -16.4, 5.2), f=26)
PL(7, 2, DENT, MATIN, C22, [lou(pos=[-1.3, -1.4], cap=190, assis=True, z=-0.9, expr="joie", bras={"Right Arm": salue(2), "Left Arm": [26, 0, 0]}, tete=[8, 0, -24]), dentiste(pos={"cles": [[0, [5.6, -3.6]], [0.45, [2.7, -3.0]], [1, [2.7, -3.0]]]}, cap={"cles": [[0, 90], [0.45, 140], [1, 140]]}, expr=[[0, "endormi"], [0.45, "choc"]], saut=[0.4, 1.4], bras={"Left Arm": K((0, [0, 0, 0]), (0.5, [140, 0, 14])), "Right Arm": K((0, [0, 0, 0]), (0.5, [140, 0, -14]))})])

# ================= 8 « Et ça, Tom, ça l'énerve. Lui, il se fige tous les matins devant la grille. La maîtresse y accroche son manteau. »
scene(8, "Lui", "La")
C23 = cam(0.1, -30.6, 180, d=3.7, az=-8, h=4.6, vh=3.5, f=27, fs=0, d2=3.1)
# 23 : Lou triomphe au fond ; Tom, devant, rumine
PL(8, 0, PLACE, MATIN, C23, [tom(pos=st(-0.35, -30.6), cap=180, expr=[[0, "colere"], [0.5, "furieux"]], bras=CROISE, tete=K((0, [0, 0, -20]), (0.5, [0, 0, 4]))), lou(pos=st(1.15, -28.6), cap=170, expr="rire", bras=JOIE, saut=[0.4, 1.8])], props=[GRILLE, etiq(C23, "TOM", 0.3, px=150, k=0.36, sy=-0.66, fond="#2f8f6b")])
# 24 : la cloche a sonné : il court… clac, à deux pas de la grille
f24 = fr(BORNES[8][1], T(8, "fige"))
PL(8, 1, PLACE, MATIN, C((1.9, -36.4, 5.4), (-0.1, -29.6, 3.8), (1.4, -34.8, 4.8), f=25), [tom(pos={"cles": [[0, st(0.15, -33.0)], [f24 + 0.12, st(-0.4, -29.8)], [1, st(0.2, -26.4)]]}, court=True, expr=[[0, "inquiet"], [f24 * 0.6, "peur"]], fige_a=f24), marche(lea, 0.9, -27.4, "sourire", d=1.0), marche(malo, 1.7, -27.0, "rire", d=1.0)], props=[GRILLE] + clac(-0.5 * M, -30.4 * M, f24))
# 25 : la maîtresse pend son manteau à son bras, comme tous les matins
TS = (-0.35, -29.8)
PL(8, 2, PLACE, MATIN, cam(0.35, -29.9, 180, d=5.4, az=-6, h=4.8, vh=3.5, f=26, fs=0, d2=4.9), [tom(pos=st(*TS), cap=180, fige=True, expr="peur", bras={"Left Arm": [95, 0, 62], "Right Arm": [-40, 0, 0]}, jambes=JAMBES_COURSE), maitresse(pos={"cles": [[0, st(1.35, -29.8)], [0.6, st(1.35, -29.8)], [1, st(1.9, -28.2)]]}, cap={"cles": [[0, 145], [0.6, 145], [0.75, -20], [1, -20]]}, expr=[[0, "sourire"], [0.5, "joie"]], bras={"Right Arm": K((0, [100, 0, 0]), (0.45, [100, 0, 10]), (0.7, [0, 0, 0]))})], props=[GRILLE, {"type": "manteau", "pos": [TS[0] * M + 2.2, TS[1] * M - 1.1, 4.0], "cap": 0, "taille": 0.92, "apparait": 0.3}, pig(TS[0] * M, TS[1] * M, 6.1, 160)])

# ================= 9 « Alors jeudi, quand Zoé me dit : « Demain, seize heures trente, à la fontaine », Tom a tout entendu. Et il a souri. »
scene(9, "Demain", "Tom", "Et")
LA, ZA = (0.68, -9.3), (-0.68, -9.3)
C26 = cam(0.0, -9.3, 180, d=5.0, az=6, h=4.6, vh=3.5, f=26, fs=0, d2=4.5)
def duo(l={}, z={}, x=0.0): return [lou(**dict(dict(pos=st(LA[0] + x, LA[1]), cap=148, tete=[0, 0, -12]), **l)), zoe(**dict(dict(pos=st(ZA[0] + x, ZA[1]), cap=-148, tete=[0, 0, 12]), **z))]
# 26 : jeudi, devant la fontaine
PL(9, 0, PLACE, J, C26, duo(dict(expr=[[0, "sourire"], [0.6, "timide"]]), dict(expr=[[0, "sourire"], [0.6, "joie"]], parle=True, bras={"Right Arm": K((0, [0, 0, 0]), (0.5, [60, 0, 20]))})), props=[FONT, etiq(C26, "JEUDI", 0.03, px=130, k=0.42, sy=0.86)])
# 27 : Zoé donne l'heure ; derrière la fontaine, une tête verte
C27 = cam(ZA[0] + 0.15, -9.3, 190, d=3.2, az=-10, h=4.7, vh=3.7, f=28, fs=0, d2=2.9)
PL(9, 1, PLACE, J, C27, [zoe(pos=st(*ZA), cap=190, parle=True, expr=[[0, "joie"], [0.6, "malicieux"]], bras={"Right Arm": K((0, [40, 0, 0]), (0.4, [128, 0, 6]), (1, [120, 0, 0]))}, tete=[0, 0, -6])], props=[FONT, dit(C27, "Demain, 16 h 30 !", 0.05, sy=0.8, D=7.0, px=92, larg=0.8)])
# 28 : la fontaine : Tom se redresse derrière la vasque et tend l'oreille
PL(9, 2, PLACE, J, C((1.9, -11.6, 4.6), (0.45, -4.6, 3.7), (1.6, -10.8, 4.6), f=33), [tom(pos=st(0.75, -3.35), cap=165, z=K((0, -2.6), (0.35, 0.0), (1, 0.1)), expr=[[0, "curieux-g"], [0.55, "surpris"]], bras={"Right Arm": K((0, [100, 0, 30]), (0.5, [140, 0, 34]))}, tete=K((0, [0, 0, 0]), (0.5, [0, 0, 16])))], props=[FONT])
# 29 : et il sourit
PL(9, 3, PLACE, J, cam(0.75, -3.2, 172, d=2.7, az=6, h=4.8, vh=3.8, f=32, fs=0, d2=2.1), [tom(pos=st(0.75, -3.2), cap=172, expr=[[0, "sourire"], [0.35, "malicieux"]], tete=K((0, [0, 0, 0]), (1, [-10, 0, 0])), bras={"Left Arm": K((0, [60, 0, -40]), (0.3, [66, 0, -34]), (0.6, [60, 0, -40]), (1, [66, 0, -34])), "Right Arm": K((0, [66, 0, 34]), (0.3, [60, 0, 40]), (0.6, [66, 0, 34]), (1, [60, 0, 40]))})])

# ================= 10 « Vendredi, seize heures. Mes chaussures ont disparu. Je pars en chaussettes. »
scene(10, "Mes", "Je")
C30 = CC((3.8, -17.4, 6.4), (0.0, -1.6, 4.2), (2.8, -15.4, 6.0), f=26)
# 30 : la porte s'ouvre, Lou sort, le paillasson est vide
PL(10, 0, CHEZ, J, C30, [lou_ch(pos={"cles": [[0, [0.0, 3.4]], [0.5, [0.0, -0.9]], [1, [0.0, -0.9]]]}, cap=180, z=0.45, expr=[[0, "joie"], [0.55, "surpris"]], tete=K((0, [0, 0, 0]), (0.55, [-24, 0, 0])))], porte=K((0, 70), (0.2, 100), (1, 100)), props=[heure(C30, "16:00", 0.12)])
# 31 : Tom détale avec les baskets orange
PL(10, 1, CHEZ, J, CC((-6.0, -19.4, 3.6), (-3.8, -6.0, 3.8), (-9.0, -19.4, 3.6), (-7.6, -6.6, 3.8), f=25), [tom(pos=[[-2.4, -5.6], [-8.8, -7.6]], lineaire=True, court=True, main_d="basket" + ORANGE, expr=[[0, "rire"], [0.6, "joie"]], bras={"Right Arm": [112, 0, -34]}, tete=[0, 0, 26])], porte=100)
# 32 : tant pis : il part en chaussettes
PL(10, 2, PLACE, J, C((0.9, -47.6, 1.5), (0.0, -43.6, 2.6), (0.7, -48.8, 1.5), (0.0, -45.2, 2.6), f=25), [lou_ch(pos=va(0.0, -42.0, 0.0, -45.4), lineaire=True, court=True, expr="determine")], props=[poussiere([0, -44.0 * M, 0.3], 0.3, 10, 0.4)])

# ================= 11 « Seize heures dix. Tom a retourné les panneaux. Je cherche la fontaine, je trouve la boucherie. »
scene(11, "Tom", "Je", ("je", 1))
C33 = C((1.6, -38.2, 5.2), (0.1, -44.0, 3.2), (1.2, -39.4, 4.8), (0.1, -46.4, 3.2), f=25)
# 33 : il traverse la rue en courant, au milieu des passants
PL(11, 0, PLACE, J, C33, [lou_ch(pos=va(0.0, -41.0, 0.1, -44.0), lineaire=True, court=True, expr="determine"), marche(livreur, -1.5, -48.0, "surpris", d=1.4), marche(cliente, 1.4, -49.0, "surpris", d=1.4)], props=[heure(C33, "16:10", 0.0)])
POT = [0.9 * M, -46.6 * M, 0.2]
def panneaux(a, b): return {"type": "poteau", "pos": POT, "fleches": [["FONTAINE", "#1f6fb5", a], ["BOUCHERIE", "#a92c2a", b]], "taille": 1.0}
# 34 : Tom fait tourner les flèches
PL(11, 1, PLACE, J, C((-0.6, -51.6, 5.4), (0.2, -46.6, 5.0), (-0.5, -51.0, 5.4), f=26), [tom(pos=st(-0.35, -46.7), cap=-120, z=1.2, expr=[[0, "malicieux"], [0.6, "rire"]], bras={"Left Arm": K((0, [118, 0, 0]), (0.6, [140, 0, -26])), "Right Arm": [22, 0, 0]}, tete=[10, 0, -40])], props=[panneaux(K((0, 0), (0.75, 180), (1, 180)), K((0, 180), (0.75, 0), (1, 0))), {"type": "albums", "pos": [-0.35 * M, -46.7 * M, 0.2], "n": 2}])
# 35 : Lou lit… et file du mauvais côté
PL(11, 2, PLACE, J, C((-0.3, -53.2, 5.8), (0.55, -46.4, 4.4), (-0.1, -52.4, 5.6), f=25), [lou_ch(pos={"cles": [[0, st(-0.6, -45.4)], [0.25, st(-0.5, -46.9)], [0.6, st(-0.5, -46.9)], [1, st(-1.12, -47.4)]]}, court=True, expr=[[0, "curieux-h"], [0.45, "determine"]], tete=K((0, [14, 0, 0]), (0.5, [14, 0, 0]), (0.65, [0, 0, 0])))], props=[panneaux(180, 0)])
# 36 : nez à nez avec le boucher et son jambon
C36 = CC((-1.8, -19.6, 5.6), (0.2, -2.6, 4.1), (-1.4, -17.8, 5.4), f=25)
PL(11, 3, BOUCH, J, C36, [lou_ch(pos={"cles": [[0, [4.6, -7.4]], [0.35, [2.3, -4.4]], [1, [2.3, -4.4]]]}, cap={"cles": [[0, 60], [0.35, 140], [1, 140]]}, court=True, expr=[[0, "determine"], [0.4, "choc"]], saut=[0.2, 1.4]), boucher(pos=[-2.1, -4.2], cap=-160, expr=[[0, "sourire"], [0.5, "curieux"]], bras={"Right Arm": [70, 0, 20], "Left Arm": [70, 0, -20]})], porte=100, props=[{"type": "viande", "pos": [-1.5, -6.3, 4.1], "taille": 1.7}])

# ================= 12 « Seize heures vingt. Tom a dit à ma grand-mère que je voulais voir ses photos de vacances. Toutes. »
scene(12, "Tom", "voulais", "Toutes")
C37 = CC((3.0, -15.6, 7.4), (0.0, 6.0, 4.4), (2.0, -14.0, 6.8), f=24)
# 37 : le vieux pont ; Lou arrive à toute allure
PL(12, 0, PONT, J, C37, [lou_ch(pos=[[-4.0, -2.4], [1.4, -2.2]], lineaire=True, court=True, expr="determine")], props=[heure(C37, "16:20", 0.0)])
# 38 : un peu plus tôt : Tom murmure à l'oreille de mamie
PL(12, 1, PONT, J, CC((2.4, -9.0, 5.4), (-0.1, 1.6, 4.4), (1.8, -7.8, 5.2), f=27), [mamie(pos=[1.35, 1.0], cap=172, expr=[[0, "curieux"], [0.55, "emerveille"]], tete=K((0, [0, 0, 10]), (0.6, [4, 0, -6]))), tom(pos=[-1.0, 0.8], cap=-128, parle=True, expr=[[0, "malicieux"], [0.8, "malicieux-g"]], bras={"Left Arm": [124, 0, -24]}, penche=10, tete=[0, 0, 8])])
# 39 : elle file chercher ses albums… et la pile lui monte jusqu'au nez
PL(12, 2, PONT, J, CC((-1.2, -14.4, 5.2), (0.1, 0.6, 4.2), (-1.0, -13.0, 5.0), f=26), [mamie(pos=[[2.6, 0.4], [0.9, 0.0]], cap=172, glisse=True, expr="joie", bras={"Left Arm": [72, 0, 0], "Right Arm": [72, 0, 0]}, saut=[0.2, 2.6]), tom(pos=[-2.4, 0.8], cap=200, expr="rire", saut=[0.3, 2.2])], props=[{"type": "albums", "pos": [2.6, -1.7, 2.3], "n": 5, "trajet": {"cles": [[0, [2.6, -1.7, 2.3]], [0.5, [1.75, -1.9, 2.3]], [1, [0.9, -2.1, 2.3]]]}}])
# 40 : « Toutes. »
PL(12, 3, PONT, J, CC((0.6, -9.4, 6.6), (0.0, 0.0, 4.3), (0.4, -8.0, 6.5), f=29), [mamie(pos=[0.0, 0.0], cap=180, expr=[[0, "emerveille"]], bras={"Left Arm": [72, 0, 0], "Right Arm": [72, 0, 0]}, cligne=False)], props=[{"type": "albums", "pos": [0.0, -2.1, 1.7], "n": 5}])

# ================= 13 « Elle m'attrape sur le pont : « Assieds-toi, mon chéri. Alors, Vichy, 1992. » Mamie, je t'aime, mais non. »
scene(13, "Assieds-toi", "Alors", "1992", "Mamie", "mais")
f41 = 0.55
# 41 : une main sort et l'arrête net
PL(13, 0, PONT, J, CC((0.9, -14.4, 5.0), (0.5, 1.0, 4.0), (0.7, -13.0, 4.9), f=26), [lou_ch(pos={"cles": [[0, [-6.0, -1.6]], [f41, [-0.9, -0.9]], [1, [-0.6, -0.9]]]}, cap={"cles": [[0, -90], [f41, -90], [0.75, -165], [1, -165]]}, court=True, expr=[[0, "determine"], [f41, "choc"]], penche=K((0, 8), (f41, 8), (f41 + 0.1, -16), (1, -4))), mamie(pos=[2.2, 0.4], cap=150, expr="joie", bras={"Right Arm": K((0, [20, 0, 0]), (f41, [92, 0, 8])), "Left Arm": K((0, [20, 0, 0]), (f41, [70, 0, -20]))})], props=[eclat([0.6, -2.6, 5.6], f41, 0.9)])
# assis sur le banc du pont
def banc_lou(**k): return lou_ch(**dict(dict(pos=[-1.25, 2.0], cap=180, assis=True, z=-0.45), **k))
def banc_mamie(**k): return mamie(**dict(dict(pos=[1.3, 2.0], cap=180, assis=True, z=-0.75), **k))
# 42 : assis de force, un album sur les genoux
PL(13, 1, PONT, J, CC((0.5, -9.4, 5.4), (0.0, 2.6, 3.7), (0.4, -8.4, 5.3), f=27), [banc_lou(expr=[[0, "choc"], [0.5, "gene"]], z=K((0, 0.6), (0.25, -0.55), (0.4, -0.35), (1, -0.45)), tete=[0, 0, -10], bras={"Left Arm": [30, 0, 0], "Right Arm": [30, 0, 0]}), banc_mamie(expr="joie", tete=[0, 0, 14], bras={"Right Arm": [70, 0, 40], "Left Arm": [40, 0, 0]})])
# 43 : VICHY 1992
PL(13, 2, PONT, J, CC((0.2, -7.6, 8.4), (0.0, 0.4, 3.3), (0.15, -5.8, 7.5), f=29), [banc_lou(expr="choc", tete=[-10, 0, -10]), banc_mamie(expr=[[0, "joie"]], tete=[-8, 0, 14], bras={"Left Arm": [64, 0, -20], "Right Arm": [64, 0, 20]})], props=[{"type": "album_ouvert", "pos": [0.05, -1.1, 3.2], "cap": 0, "taille": 0.95, "incl": 42, "apparait": 0.05}])
# 44 : l'horreur, la pile à côté
PL(13, 3, PONT, J, CC((-3.6, -5.6, 5.4), (-0.9, 2.2, 4.0), (-3.0, -4.4, 5.2), f=29), [banc_lou(expr=[[0, "peur"], [0.5, "peur-d"]], tete=K((0, [0, 0, 0]), (0.5, [0, 0, 26]), (1, [0, 0, 26])), cligne=False), banc_mamie(expr="joie", parle=True, tete=[-10, 0, 0], bras={"Left Arm": [60, 0, -20], "Right Arm": [60, 0, 20]})], props=[{"type": "albums", "pos": [-4.0, 1.4, 1.7], "n": 6}])
# 45 : Mamie, je t'aime
PL(13, 4, PONT, J, CC((1.0, -8.0, 5.8), (0.0, 1.2, 4.2), (0.8, -7.2, 5.6), f=28), [lou_ch(pos=[-1.05, 0.6], cap=-150, expr=[[0, "timide"], [0.5, "sourire"]], bras={"Right Arm": [80, 0, 34], "Left Arm": [70, 0, -10]}, tete=[0, 0, -8]), mamie(pos=[1.15, 1.0], cap=150, expr=[[0, "surpris"], [0.4, "timide"]], bras={"Left Arm": [56, 0, -20]})], props=[{"type": "coeur", "pos": [0.0, -0.4, 6.9], "taille": 0.55, "apparait": 0.35}])
# 46 : mais non : il file
PL(13, 5, PONT, J, CC((3.0, -12.4, 4.6), (1.6, 0.6, 3.8), (4.0, -12.0, 4.6), (3.0, 0.4, 3.8), f=26), [lou_ch(pos=[[0.4, -1.6], [5.8, -3.0]], lineaire=True, court=True, expr="determine"), mamie(pos=[-0.4, 1.2], cap=-140, expr="surpris", bras={"Right Arm": [110, 0, 0]})], props=[poussiere([0.6, -1.8, 0.3], 0.05, 16, 0.6)])

# ================= 14 « Seize heures vingt-neuf. Je vois la fontaine. Et devant, il y a Tom, les bras écartés. « T'es fichu, Lou. » »
scene(14, "Je", "Et", "les", "T'es")
C47 = cam(0.0, -40.0, 180, d=4.4, az=6, h=2.6, vh=3.5, f=25, fs=0)
C47["a"] = [[C47["de"][0][0], C47["de"][0][1] - 2.4 * M, 2.6], [C47["de"][1][0], C47["de"][1][1] - 2.9 * M, 3.5]]
# 47 : plein pot vers nous
PL(14, 0, PLACE, J, C47, [lou_ch(pos=va(0.0, -39.4, 0.0, -42.6), lineaire=True, court=True, expr=[[0, "determine"], [0.6, "inquiet"]]), livreur(pos=st(-1.7, -40.0), cap=200, expr="surpris"), papi(pos=st(1.8, -38.6), cap=170, expr="surpris")], props=[heure(C47, "16:29", 0.0)])
# 48 : la fontaine au bout, Zoé qui attend
PL(14, 1, PLACE, J, C((0.9, -20.4, 8.6), (0.0, -7.0, 3.8), (0.5, -17.6, 7.4), f=25), [zoe(pos=st(0.0, -8.2), cap=180, expr="curieux", tete=K((0, [0, 0, 26]), (1, [0, 0, -26]))), lou_ch(pos=va(0.1, -17.8, 0.0, -13.4), lineaire=True, court=True, expr="joie")], props=[FONT, feuilles(0.0, -11.0, dims=(16.0, 10.0, 9.0), n=8)])
# 49 : Tom surgit devant lui
PL(14, 2, PLACE, J, C((-1.9, -15.0, 3.8), (0.1, -10.6, 3.5), (-1.6, -14.4, 3.8), f=26), [tom(pos={"cles": [[0, st(2.8, -10.4)], [0.5, st(0.4, -10.7)], [1, st(0.4, -10.7)]]}, cap={"cles": [[0, 100], [0.5, 172], [1, 172]]}, court=True, expr=[[0, "determine"], [0.5, "malicieux"]], bras={"Left Arm": K((0, [30, 0, 0]), (0.6, [88, 0, 60])), "Right Arm": K((0, [30, 0, 0]), (0.6, [88, 0, -60]))}), zoe(pos=st(-0.5, -7.4), cap=180, expr="surpris")], props=[FONT, poussiere([0.4 * M, -10.9 * M, 0.3], 0.45, 14, 0.5)])
def tom_x(**k): return tom(**dict(dict(pos=st(0.0, -10.7), cap=180, bras=OUVERTS), **k))
# 50 : bras en croix, en contre-plongée, il bouche toute la place
PL(14, 3, PLACE, J, cam(0.0, -10.7, 180, d=4.6, az=0, h=1.3, vh=3.9, f=26, fs=0, d2=4.0), [tom_x(expr="malicieux")], props=[FONT])
# 51 : T'es fichu, Lou.
C51 = cam(0.0, -10.7, 180, d=3.0, az=8, h=4.4, vh=3.9, f=29, fs=0, d2=2.5)
PL(14, 4, PLACE, J, C51, [tom_x(cligne=False, expr=[[0, "malicieux"], [0.25, "rire"], [0.8, "malicieux"]], tete=K((0, [0, 0, 0]), (0.6, [6, 0, 0])))], props=[FONT, dit(C51, "T'es fichu, Lou !", 0.03, sy=0.8, D=6.8, px=92, larg=0.8)])

# ================= 15 « Derrière lui, une voix. Sa mère. « Tom ! Je t'attends chez le dentiste depuis quinze heures ! » »
scene(15, "Sa", "Tom", "dentiste")
MX, MY = 1.3, -8.3
# 52 : une ombre arrive dans son dos ; son sourire tombe
PL(15, 0, PLACE, J, C((-1.2, -14.8, 4.6), (0.2, -10.0, 4.1), (-1.0, -14.2, 4.6), f=26), [tom_x(expr=[[0, "rire"], [0.45, "surpris-d"], [0.75, "inquiet"]], tete=K((0, [0, 0, 0]), (0.6, [0, 0, 14]))), mere(pos=va(1.4, -6.6, MX, MY), expr="furieux")], props=[FONT])
# 53 : sa mère, en contre-plongée
PL(15, 1, PLACE, J, cam(MX, MY, 180, d=3.0, az=10, h=2.4, vh=4.9, f=27, fs=0, d2=2.5), [mere(pos=st(MX, MY), cap=180, expr="furieux", bras=HANCHES, tete=[-6, 0, 0], cligne=False)], props=[FONT])
# 54 : elle crie ; Tom se recroqueville, bras toujours ouverts
C54 = C((-0.9, -15.4, 5.2), (0.35, -9.6, 4.3), (-0.7, -14.6, 5.0), f=26)
PL(15, 2, PLACE, J, C54, [tom_x(expr="peur", tete=[0, 0, 16], penche=-4), mere(pos=st(MX + 0.1, MY - 0.4), cap=165, parle=True, expr="furieux", bras={"Right Arm": K((0, [120, 0, 0]), (0.3, [80, 0, 10]), (0.6, [120, 0, 0]), (1, [80, 0, 10])), "Left Arm": [-18, 0, 34]}, penche=8), lou_ch(pos=st(-1.5, -12.2), cap=-20, expr="surpris")], props=[FONT, dit(C54, "TOM !", 0.02, sy=0.84, D=12.0, px=150)])
# 55 : quinze heures : il comprend
C55 = cam(0.0, -10.7, 180, d=2.9, az=-8, h=4.8, vh=3.9, f=30, fs=0, d2=2.3)
PL(15, 3, PLACE, J, C55, [tom_x(expr=[[0, "inquiet"], [0.4, "peur"], [0.8, "beant"]], cligne=False)], props=[FONT, heure(C55, "15:00", 0.4, fond="#d8382c")])

# ================= 16 « Clac. Figé. La bouche grande ouverte. Pour le dentiste, c'était parfait. »
scene(16, "La", "Pour")
fC = fr(BORNES[16][0], T(16, "Clac") - 0.12)
# 56 : clac : Tom de pierre, bras en croix
PL(16, 0, PLACE, J, cam(0.0, -10.7, 180, d=5.0, az=-10, h=3.4, vh=3.6, f=26, fs=0, d2=4.5), [tom_x(expr="beant", fige_a=fC, cligne=False), mere(pos=st(1.45, -8.2), cap=165, expr=[[0, "furieux"], [0.5, "soupir"]], bras=HANCHES)], props=[FONT] + clac(0.0, -10.7 * M - 0.8, fC))
# 57 : la bouche grande ouverte
PL(16, 1, PLACE, J, cam(0.0, -10.7, 180, d=2.5, az=6, h=4.7, vh=4.15, f=32, fs=0, d2=1.75), [tom_x(fige=True, expr="beant")], props=[FONT])
# 58 : le dentiste n'a jamais aussi bien travaillé
C58 = cam(0.45, -11.0, 180, d=5.0, az=-12, h=4.7, vh=3.9, f=27, fs=0, d2=4.5)
PL(16, 2, PLACE, J, C58, [tom_x(fige=True, expr="beant", bras={"Left Arm": [88, 0, 82], "Right Arm": [88, 0, -82]}), dentiste(pos=st(0.95, -11.75), cap=62, main_d="miroir", expr=[[0, "curieux"], [0.4, "joie"]], penche=K((0, 4), (0.5, 12)), tete=[-4, 0, 30], bras={"Right Arm": K((0, [70, 0, 10]), (0.4, [108, 0, 16]), (1, [104, 0, 10]))}), mere(pos=st(-1.3, -8.4), cap=195, expr="soupir", bras=CROISE)], props=[FONT, pig(0.0, -10.7 * M, 6.1, 200)])

# ================= 17 « Je passe sous son bras. Seize heures trente. Pile. »
scene(17, "Seize", "Pile")
# 59 : Lou se baisse et passe sous le bras de pierre
PL(17, 0, PLACE, J, C((-3.0, -14.2, 3.4), (-0.6, -10.2, 2.9), (-2.7, -13.8, 3.4), f=26), [tom_x(fige=True, expr="beant"), lou_ch(pos=va(-0.95, -12.7, -0.8, -8.7), lineaire=True, court=True, expr=[[0, "malicieux"], [0.6, "joie"]], tete=[26, 0, 0], penche=K((0, 6), (0.3, 32), (0.65, 32), (1, 6)), z=K((0, 0), (0.3, -0.75), (0.65, -0.75), (1, 0)))], props=[FONT])
C60 = cam(0.0, -9.0, 180, d=5.2, az=10, h=4.2, vh=3.5, f=26, fs=0, d2=4.7)
# 60 : dérapage en chaussettes devant Zoé
PL(17, 1, PLACE, J, C60, [lou_ch(pos={"cles": [[0, st(2.3, -9.4)], [0.5, st(0.72, -9.1)], [1, st(0.66, -9.1)]]}, cap=140, glisse=True, expr=[[0, "choc"], [0.6, "joie"]], bras=JOIE, penche=K((0, -20), (0.7, -14), (1, 0)), jambes={"Left Leg": [10, 0, 0], "Right Leg": [-14, 0, 0]}), zoe(pos=st(-0.72, -9.1), cap=-140, expr="surpris", tete=[0, 0, 12])], props=[FONT, poussiere([1.6 * M, -9.3 * M, 0.3], 0.2, 16, 0.6), heure(C60, "16:30", 0.1)])
# 61 : pile
PL(17, 2, PLACE, J, cam(0.7, -9.1, 180, d=2.7, az=-8, h=4.7, vh=3.7, f=30, fs=0, d2=2.4), [lou_ch(pos=st(0.7, -9.1), cap=180, expr="fier", bras=HANCHES)], props=[FONT])

# ================= 18 « Zoé regarde sa montre. Je dis : « Tu vois ? Moi, je ne fais jamais attendre personne. » »
scene(18, "Je", "Moi")
# 62 : la montre
PL(18, 0, PLACE, J, cam(-0.7, -9.1, 180, d=2.9, az=12, h=5.2, vh=3.6, f=29, fs=0, d2=2.5), [zoe(pos=st(-0.7, -9.1), cap=180, expr=[[0, "curieux-bas"], [0.6, "surpris-bas"]], tete=[-16, 0, 10], bras={"Left Arm": K((0, [20, 0, 0]), (0.35, [84, 0, -46]), (1, [84, 0, -46]))})], props=[FONT])
# 63 : Lou, la main sur le cœur
PL(18, 1, PLACE, J, cam(0.7, -9.1, 165, d=3.1, az=8, h=4.4, vh=3.6, f=28, fs=0, d2=2.8), [lou_ch(pos=st(0.7, -9.1), cap=165, parle=True, expr=[[0, "joie"], [0.6, "fier"]], bras={"Right Arm": K((0, [20, 0, 0]), (0.5, [74, 0, 44]))})], props=[FONT])
# 64 : elle hausse un sourcil
PL(18, 2, PLACE, J, cam(0.0, -9.1, 180, d=4.6, az=-8, h=4.5, vh=3.4, f=26, fs=0, d2=4.1), duo(dict(nus=["Left Leg", "Right Leg"], parle=True, expr=[[0, "fier"], [0.6, "malicieux"]], pos=st(0.68, -9.1), bras={"Left Arm": [10, 0, 0], "Right Arm": K((0, [74, 0, 44]), (0.5, [40, 0, 0]), (1, [70, 0, 30]))}), dict(pos=st(-0.68, -9.1), expr=[[0, "sourire"], [0.35, "malicieux"], [0.7, "colere-d"]], bras=CROISE)), props=[FONT])

# ================= 19 « Elle me répond : « Si. Moi. Ça fait cent douze jours que j'attends que tu m'invites à la fête des lanternes. » »
scene(19, "Moi", "Ça", ("que", 0), "m'invites")
C65 = cam(-0.68, -9.1, 188, d=2.8, az=-6, h=4.6, vh=3.75, f=30, fs=0, d2=2.4)
PL(19, 0, PLACE, J, C65, [zoe(pos=st(-0.68, -9.1), cap=188, parle=True, expr=[[0, "sourire"], [0.5, "colere"]], bras=CROISE)], props=[FONT, dit(C65, "Si.", 0.62, sy=0.82, D=6.4, px=150)])
PL(19, 1, PLACE, J, cam(-0.68, -9.1, 188, d=2.3, az=6, h=4.7, vh=3.95, f=32, fs=0, d2=2.05), [zoe(pos=st(-0.68, -9.1), cap=188, parle=True, expr="determine", bras={"Right Arm": K((0, [30, 0, 0]), (0.4, [72, 0, 48]))}, cligne=False)], props=[FONT])
# 67 : elle attend sur le banc : jour 1, jour 56, jour 112
C67 = CC((2.2, -11.8, 5.2), (0.0, 1.0, 4.4), (1.6, -10.4, 5.0), f=26)
PL(19, 2, PONT, J, C67, [zoe(pos=[0.0, 2.0], cap=180, assis=True, z=-0.45, expr=[[0, "espoir"], [0.34, "sourire"], [0.67, "soupir"]], tete=K((0, [0, 0, 20]), (0.33, [0, 0, -20]), (0.67, [-14, 0, 0])), bras={"Left Arm": [26, 0, 0], "Right Arm": [26, 0, 0]})], props=[etiq(C67, "JOUR 1", 0.0, fin=0.33, px=130, k=0.5, sy=0.84), etiq(C67, "JOUR 56", 0.34, fin=0.67, px=130, k=0.5, sy=0.84), etiq(C67, "JOUR 112", 0.68, px=130, k=0.56, sy=0.84)])
# 68 : la même, sous les feuilles, un pigeon sur la tête
PL(19, 3, PONT, J, CC((-3.4, -7.8, 5.2), (0.0, 1.8, 4.2), (-2.8, -6.6, 5.0), f=28), [zoe(pos=[0.0, 2.0], cap=180, assis=True, z=-0.45, expr=[[0, "colere"], [0.6, "soupir"]], tete=[0, 0, 14], bras=CROISE)], props=[feuilles(0.0, 0.3, dims=(12.0, 5.0, 9.0), n=22), pig(0.0, 1.9, 5.2, 200, 1.0)])
# 69 : l'affiche de la fête, sur le mur de l'école ; elle la montre à Lou
PL(19, 4, PLACE, J, C((-2.0, -5.4, 5.0), (-2.45, 1.6, 4.4), (-2.05, -4.8, 5.0), f=26), [zoe(pos=st(-3.25, 0.4), cap=-150, parle=True, expr=[[0, "determine"], [0.5, "espoir"]], bras={"Left Arm": K((0, [40, 0, 0]), (0.4, [120, 0, 30]))}, tete=[0, 0, 14]), lou_ch(pos=st(-1.4, 0.2), cap=128, expr=[[0, "curieux"], [0.4, "choc"]], tete=[6, 0, -10])])

# ================= 20 « Cent douze jours. Et là, j'ai compris le maire. »
scene(20, "Et", "compris")
C70 = cam(0.68, -9.1, 180, d=3.0, az=0, h=4.6, vh=3.8, f=30, fs=0, d2=2.0)
PL(20, 0, PLACE, J, C70, [lou_ch(pos=st(0.68, -9.1), cap=180, expr=[[0, "surpris"], [0.4, "peur"]], cligne=False)], props=[FONT, etiq(C70, "112 JOURS", 0.05, px=120, k=0.6, sy=0.84)])
PL(20, 1, PLACE, J, cam(0.68, -9.1, 180, d=2.7, az=16, h=4.8, vh=3.8, f=30, fs=0, d2=2.5), [lou_ch(pos=st(0.68, -9.1), cap=180, expr=[[0, "pensif-hg"], [0.6, "surpris-h"]], tete=[8, 0, 14], bras={"Right Arm": [138, 0, 20]})], props=[FONT])
# 72 : le maire, au bord de son ruban, lui fait un clin d'œil, les ciseaux à la main
PL(20, 2, PIS, J, CC((0.8, -14.4, 6.0), (-0.7, -1.8, 4.9), (0.5, -12.6, 6.0), f=27), [maire(pos=[0.0, -1.8], cap=180, main_d="ciseaux", expr=[[0, "gene"], [0.45, "clin"]], bras={"Right Arm": K((0, [-30, 0, 10]), (0.45, [96, 0, -6])), "Left Arm": [14, 0, 0]}, tete=[0, 0, 8])], props=[RUB])

# ================= 21 « Si je lui demande, je me fige cent douze jours. Si je me tais, demain, ça fera cent treize. »
scene(21, "fige", ("Si", 1), "ça")
PL(21, 0, PLACE, J, cam(0.0, -9.1, 180, d=4.4, az=10, h=4.4, vh=3.4, f=27, fs=0, d2=4.0), duo(dict(nus=["Left Leg", "Right Leg"], pos=st(0.68, -9.1), expr=[[0, "timide"], [0.6, "inquiet"]], bras={"Right Arm": K((0, [10, 0, 0]), (0.6, [76, 0, 10]))}, penche=6), dict(pos=st(-0.68, -9.1), expr=[[0, "curieux"], [0.5, "espoir"]])), props=[FONT])
C74 = cam(0.0, -9.1, 180, d=4.8, az=-8, h=4.4, vh=3.8, f=26, fs=0, d2=4.3)
# 74 : il se voit déjà : statue sur la place, les pigeons, les feuilles, la foule qui passe
PL(21, 1, PLACE, J, C74, [lou_ch(pos=st(0.0, -9.1), cap=180, fige=True, expr="espoir", bras={"Right Arm": [80, 0, 10], "Left Arm": [14, 0, 0]}), marche(lea, 1.7, -7.0, "sourire", d=-0.9), marche(livreur, -1.8, -8.0, "sourire", d=0.9)], props=[FONT, etiq(C74, "JOUR 112", 0.05, px=130, k=0.56, sy=0.86), pig(0.0, -9.1 * M, 6.1, 160, 1.05), pig(-1.45, -9.1 * M, 4.02, 210, 1.0), pig(1.45, -9.1 * M, 4.02, 150, 1.0), pig(-0.6 * M, -9.8 * M, 0.24, 40, 1.05), feuilles(0.0, -9.0, dims=(12.0, 5.0, 9.0), n=22)])
C75 = cam(-0.68, -9.1, 185, d=3.0, az=-10, h=4.6, vh=3.7, f=29, fs=0, d2=2.7)
PL(21, 2, PLACE, J, C75, [zoe(pos=st(-0.68, -9.1), cap=185, expr=[[0, "espoir"], [0.5, "triste"]], bras={"Left Arm": K((0, [20, 0, 0]), (0.4, [84, 0, -46]), (1, [84, 0, -46]))}, tete=K((0, [0, 0, 0]), (0.5, [-12, 0, 8])))], props=[FONT])
C76 = cam(0.68, -9.1, 180, d=3.2, az=8, h=4.6, vh=3.7, f=28, fs=0, d2=2.9)
PL(21, 3, PLACE, J, C76, [lou_ch(pos=st(0.68, -9.1), cap=180, expr=[[0, "peur-g"], [0.35, "peur-d"], [0.7, "inquiet"]], bras={"Left Arm": [150, 0, -30], "Right Arm": [150, 0, 30]}, tete=K((0, [0, 0, 18]), (0.35, [0, 0, 18]), (0.5, [0, 0, -18]), (1, [0, 0, 0])))], props=[FONT, etiq(C76, "113", 0.3, px=170, k=0.34, sy=0.84)])

# ================= 22 « Tom me regarde. Il ne peut pas bouger, mais je vous jure qu'il rigole. »
scene(22, "Il", "mais")
# 77 : par-dessus Tom de pierre, Lou et Zoé
PL(22, 0, PLACE, J, C((-1.0, -16.6, 7.2), (-0.35, -9.6, 3.3), (-0.9, -16.0, 7.0), f=26), [tom_x(pos=st(0.2, -11.8), fige=True, cap=170, expr="beant"), lou_ch(pos=st(-0.3, -8.6), cap=195, expr=[[0, "inquiet"], [0.5, "surpris-d"]], tete=[0, 0, 12]), zoe(pos=st(-1.4, -8.6), cap=200, expr="curieux")], props=[FONT])
# 78 : rien ne bouge, sauf le pigeon qui se pose sur son bras
PL(22, 1, PLACE, J, cam(0.0, -10.7, 180, d=4.4, az=12, h=4.4, vh=3.8, f=26, fs=0, d2=4.0), [tom_x(fige=True, expr="beant")], props=[FONT, vole([7.0, -10.7 * M - 3, 10.5], [2.1, -10.7 * M - 0.2, 4.45], 0.5, 200, 1.1), pig(0.0, -10.7 * M, 6.1, 170, 1.0)])
# 79 : de tout près : les yeux de pierre se plissent
PL(22, 2, PLACE, J, cam(0.0, -10.7, 180, d=2.7, az=-6, h=4.7, vh=4.1, f=32, fs=0, d2=1.8), [tom_x(fige=True, expr=[[0, "beant"], [0.62, "beant_rire"]])], props=[FONT])

# ================= 23 « J'ouvre la bouche. « Zoé, est-ce que tu… » »
scene(23, "Zoé", "est-ce")
PL(23, 0, PLACE, J, cam(0.0, -9.1, 180, d=5.0, az=6, h=4.4, vh=3.5, f=26, fs=0, d2=4.4), duo(dict(nus=["Left Leg", "Right Leg"], pos=st(0.68, -9.1), expr=[[0, "inquiet"], [0.5, "ebloui"]], tete=K((0, [-6, 0, -12]), (0.6, [10, 0, -12])), penche=K((0, 4), (0.6, -6))), dict(pos=st(-0.68, -9.1), expr="curieux")), props=[FONT, feuilles(0.0, -9.0, dims=(12.0, 6.0, 9.0), n=8)])
PL(23, 1, PLACE, J, cam(-0.68, -9.1, 190, d=2.7, az=-8, h=4.7, vh=3.75, f=30, fs=0, d2=2.4), [zoe(pos=st(-0.68, -9.1), cap=190, expr="espoir", cligne=False)], props=[FONT])
# 82 : la bouche ouverte, coupez
PL(23, 2, PLACE, J, cam(0.68, -9.1, 172, d=2.7, az=4, h=4.7, vh=3.95, f=31, fs=0, d2=1.75), [lou_ch(pos=st(0.68, -9.1), cap=172, parle=True, expr=[[0, "timide"], [0.8, "ebloui"]], cligne=False)], props=[FONT])

# ---- bande-son : un son par action visible, niveaux en LUFS, aucune boucle ; SO(plan, fraction du plan, son, niveau, ton). « clac » = quelqu'un devient statue
def SO(i, frac, son, niveau=-27, ton=0):
    d = dict(plan=i, frac=frac, son=son, niveau=niveau); av = {"bulle": 0.12, "bulle2": 0.05}.get(son)   # ces deux sons ont leur sommet après le début
    if ton: d["ton"] = ton
    if av: d["avance"] = av
    return d
SONS = [SO(0, 0.75, "bloop", -29), SO(1, 0.72, "clac", -26), SO(2, 0.45, "bulle2", -28), SO(3, 0.5, "etiquette", -27.5), SO(4, 0.0, "clac", -25), SO(4, 0.55, "rires", -30.5),
        SO(5, 0.36, "etiquette", -27), SO(6, 0.3, "souffle3", -30), SO(7, 0.47, "clin2", -26.5), SO(8, 0.32, "bulle", -28.5),
        SO(9, 0.02, "etiquette", -28), SO(9, 0.5, "etiquette", -28, 2), SO(10, 0.02, "etiquette", -27, 4), SO(12, 0.55, "question2", -29), SO(13, 0.5, "bulle2", -28), SO(13, 0.75, "bulle", -30, 3),
        SO(14, 0.5, "hourra", -29.5), SO(15, 0.35, "scintille2", -28), SO(16, 0.3, "rebond", -29, -4), SO(17, 0.03, "clac", -25), SO(17, 0.15, "etiquette", -28, -3), SO(18, 0.5, "sifflote", -29.5),
        SO(20, 0.15, "souffle4", -29.5), SO(22, 0.42, "oh", -29.5), SO(23, 0.3, "etiquette", -28), SO(24, f24 + 0.1, "clac", -29), SO(25, 0.35, "froisse", -28.5),
        SO(26, 0.03, "etiquette", -28), SO(27, 0.05, "bulle", -28.5), SO(28, 0.4, "question2", -28), SO(29, 0.4, "oups2", -29, -3),
        SO(30, 0.12, "etiquette", -28), SO(30, 0.58, "oups2", -28.5), SO(31, 0.1, "rires", -29.5), SO(33, 0.02, "etiquette", -28, 1), SO(34, 0.35, "rebond", -28.5, 3), SO(34, 0.7, "tinte2", -29.5), SO(36, 0.38, "oh", -28.5),
        SO(37, 0.02, "etiquette", -28, 2), SO(39, 0.3, "hourra", -31), SO(40, 0.3, "bong", -28, -4), SO(41, f41, "bloop", -27, -3), SO(42, 0.22, "bulle2", -28.5, -3), SO(43, 0.05, "etiquette", -28, -2), SO(44, 0.5, "oups2", -29, -4),
        SO(45, 0.35, "coeur2", -28), SO(46, 0.05, "souffle3", -28.5), SO(47, 0.02, "etiquette", -27.5, 3), SO(48, 0.4, "scintille2", -29), SO(49, 0.42, "rebond", -27.5, -4), SO(50, 0.05, "bong", -28, -5), SO(51, 0.03, "bulle", -29, -4),
        SO(52, 0.45, "question2", -29, -4), SO(54, 0.02, "bulle", -27, -5), SO(55, 0.4, "etiquette", -27, -4), SO(56, fC, "clac", -25), SO(58, 0.45, "tinte2", -28),
        SO(59, 0.25, "souffle3", -29), SO(60, 0.1, "etiquette", -27, 4), SO(61, 0.3, "tinte2", -27, 3), SO(62, 0.4, "clignote2", -30), SO(64, 0.36, "question2", -29),
        SO(65, 0.62, "bulle", -28), SO(67, 0.02, "etiquette", -28.5), SO(67, 0.34, "etiquette", -28.5, 2), SO(67, 0.68, "etiquette", -28, 4), SO(69, 0.4, "lueur2", -28), SO(70, 0.05, "etiquette", -27, -3), SO(72, 0.46, "clin2", -26.5),
        SO(74, 0.02, "clac", -25.5), SO(76, 0.3, "etiquette", -27, 5), SO(78, 0.5, "bulle2", -29), SO(79, 0.64, "rires", -29.5, -2), SO(82, 0.1, "lueur_douce", -29)]
TRANSITIONS = [dict(scene=s_, son="souffle3" if k % 2 == 0 else "souffle4", niveau=-30) for k, s_ in enumerate((3, 5, 9, 10, 12, 14, 19, 21))]

if __name__ == '__main__':
    json.dump({"plans": plans, "sons": SONS, "ambiances": [], "transitions": TRANSITIONS, "soustitres": {"y": 0.56, "taille": 132}, "motsCles": []}, open(out, 'w'), ensure_ascii=False)
    d = sorted(p['poids'] for p in plans); print(len(plans), 'plans, médiane', round(d[len(d) // 2], 2), 's, min', round(d[0], 2), 'max', round(d[-1], 2), {l: sum(p['lieu'] == l for p in plans) for l in {p['lieu'] for p in plans}})
