# Épisode 8 « En vu » : découpage Roblox (106 plans pour 1 min 49).
# Règle de l'épisode : si on te laisse en vu, tu rétrécis ; dès qu'on te répond, tu regrandis d'un coup.
# Lou, 12 cm puis 8 puis 3, part chercher la réponse de Zoé ; il la trouve plus petite que lui : toute la classe l'a laissée en vu, lui compris.
# Mise en scène : première image = chaussure géante qui s'abat ; décors à taille normale filmés au ras du sol, avatars à petite échelle (« echelle », « mini », « au_sol »).
#   python3 ep8-roblox.py PLAN_SORTIE.json
# Unités : la place et la rue en mètres (st) ; chambre_zoe, salon, maison_zoe, grenier et classe en studs.
import json, sys, math, os
ICI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(ICI, 'ep7-roblox.py'), encoding='utf-8').read().split('\n# ================= 0 ')[0].replace('ep7-minutage.json', 'ep8-minutage.json').replace('os.path.dirname(os.path.abspath(__file__))', 'ICI'))   # outils de l'ép. 7
CZ, SAL, MZ, GR, CL = "chambre_zoe", "salon", "maison_zoe", "grenier", "classe"; IJ = "interieur_jour"
E12, E8, E3, EZ = 0.09, 0.06, 0.022, 0.0155

# ---------------------------------------------------------------- distribution
DEUX = {"Left Leg": 1.05, "Right Leg": 1.05}
_tom7, _zoe7 = tom, zoe
def tom(**k): return _tom7(**dict(dict(souliers="#1f6fe0", grosses={"Left Leg": 1.2, "Right Leg": 1.2}), **k))
def tom_sac(**k): return tom(**dict(dict(sans_cartable=False), **k))
def zoe(**k): return _zoe7(**dict(dict(montre=False), **k))
def lp(e, **k): return lou(echelle=e, au_sol=True, **k)                  # Lou minuscule, posé sur le vrai dessus du sol
def zp(e=EZ, **k): return zoe(echelle=e, **k)
def prof(**k): return dict(dict(id="prof", avatar="dad", echelle=1.2, tenue=dict(veste="#8a6a48", capuche=False, poche=False, bandes=False, boutons=True, col="#f1ede4", pantalon="#34507f", chaussures="#5b3a24")), **k)
def papi(**k): return dict(dict(id="papi", avatar="teacher", echelle=0.14, tenue=dict(veste="#57a773", capuche=False, poche=False, bandes=False, boutons=True, col="#f1ede4", pantalon="#5a4634", chaussures="#6b3f26")), **k)
def facteur(**k): return dict(dict(id="facteur", avatar="principal", echelle=0.2, coiffe="facteur", tenue=dict(veste="#2456a8", capuche=False, poche=False, bandes=True, col="#f2b90f", pantalon="#22345a", chaussures="#2b2b33")), **k)
TELEPH = {"Right Arm": [66, 0, 30], "Left Arm": [56, 0, -34]}; BAS_TEL = [-20, 0, 0]
def tape(n=4): return {"Right Arm": K(*[(k / (2 * n), [66 + (7 if k % 2 else 0), 0, 30]) for k in range(2 * n + 1)]), "Left Arm": [56, 0, -34]}
PEUR = {"Left Arm": [150, 0, -30], "Right Arm": [150, 0, 30]}

# ---------------------------------------------------------------- outils
def mc(x, y, cap, e, d, az=0.0, h=4.0, vh=3.4, f=28, z=0.0, d2=None, az2=None, h2=None, vh2=None, dr=0.0):
    """cam() à l'échelle e autour d'un perso minuscule : x, y, z en studs ; d en mètres « à son échelle », h et vh en studs « à son échelle »."""
    def un(d_, az_, h_, vh_):
        a = math.radians(cap + az_); r = d_ * M * e; return [[x - math.sin(a) * r, y + math.cos(a) * r, z + h_ * e], [x - math.cos(a) * dr * M * e, y - math.sin(a) * dr * M * e, z + vh_ * e]]
    c = {"de": un(d, az, h, vh), "focale": f, "fstop": 0}; v = lambda a, b: a if b is None else b
    c["a"] = un(v(d * 0.9, d2), v(az, az2), v(h, h2), v(vh, vh2)); return c
def dim(c, texte, ap, sx=0.0, sy=0.8, larg=None, px=110, queue=-1, **k):  # bulle pour un plan « mini » (l'étiquette se réduit avec le plan)
    D = 5.0; part = larg or min(0.84, 0.20 + 0.045 * len(texte)); return dict(bulle(texte, [0, 0, 0], part * 2 * D * 12 / c["focale"] * 9 / 16, queue, ap, px=px, **k), hud=[sx, sy, D])
def cmt(c, n, ap=0.0, **k): return etiq(c, f"{n} CM", ap, **dict(dict(px=150, k=0.46, sy=0.84), **k))
def tel(vues, pos=None, **k): return dict({"type": "smartphone", "pos": list(pos or TEL), "vues": vues if isinstance(vues, list) else [[0, vues]]}, **k)
def gp(x, y, z, e, ap, n=14, force=0.6): return dict(poussiere([x, y, z], ap, n, force), echelle=e)
def tz(**k): return dict(dict(clavier=True), **k)
def suivi(x0, y0, x1, y1): return [[x0, y0], [x1, y1]]
def CS(p0, v0, p1=None, v1=None, f=28): return CC(p0, v0, p1, v1, f=f)

TEL = (0.6, -1.6, 0.17); HT, LE, HE, CLH = 1.86, 0.86, 1.72, 0.62; TZ = 0.17 + 0.075 + 0.0075 + 0.019
def KEY(c):   # centre d'une touche, en studs dans la chambre (comme lieux4.touche)
    pas = LE / 10; ph = CLH / 4.35
    for r, l in enumerate(('azertyuiop', 'qsdfghjklm', 'wxcvbn')):
        if c in l: return [round(TEL[0] + (l.index(c) - (len(l) - 1) / 2) * pas, 4), round(TEL[1] - HE / 2 + ph * (3.55 - r), 4)]
KO, KU, KI = KEY('o'), KEY('u'), KEY('i')
LOU_MSG = "Tu viens à la fête avec moi ?"; ANNIV = "Samedi, c'est mon anniversaire. Qui vient ?"
V_LOU = dict(titre="Lou", messages=[["Lou", LOU_MSG]], heure="hier, 20:02", px=84)                       # sur le téléphone de Zoé
V_GRP = dict(titre="Classe de CM2", sous="27 élèves", heure="hier, 18:30", px=84)
CLASSE27 = ["Tom", "Léa", "Ben", "Dex", "Malo", "Lou", "Nora", "Rémy", "Théo", "Milo", "Jade", "Hugo", "Inès", "Adam", "Lina", "Noé", "Emma", "Paul", "Anna", "Sami", "Rose", "Axel", "Lola", "Yanis", "Mila", "Léon"]

# ================= 0 « Dans cette ville, si on te laisse en vu, tu rétrécis. »
scene(0, "on", "tu")
# 0 : une chaussure géante s'abat derrière un Lou minuscule qui court vers nous
Y0 = -34.0
PL(0, 0, PLACE, J, CKC((0, (0.3, Y0 - 2.2, 0.52), (-0.06, Y0 + 0.9, 0.95)), (0.5, (0.24, Y0 - 2.75, 0.5), (-0.07, Y0 + 0.6, 1.0)), (1, (0.18, Y0 - 3.2, 0.62), (-0.08, Y0 + 0.2, 1.25)), f=20),
   [lp(E8 * 1.25, pos=suivi(-0.12, Y0 - 0.35, -0.02, Y0 - 1.75), lineaire=True, court=True, expr=[[0, "peur"], [0.5, "beant"]], bras=PEUR),
    tom(pos=[0.42, Y0 + 1.1], cap=180, z=K((0, 2.1), (0.36, 0.0), (1, 0.0)), jambes={"Left Leg": K((0, [44, 0, 0]), (0.36, [16, 0, 0])), "Right Leg": [-14, 0, 0]}, expr="sourire")],
   props=[FONT, gp(0.0, Y0 + 0.3, 0.25, 0.13, 0.36, 34, 1.3)], mini=0.07, secousse=[0.36, 0.09])
# 1 : son message reste « Vu » : Ben, en pleine rue, le regard sur son téléphone
C1 = cam(0.0, -46.0, 180, d=3.6, az=8, h=4.4, vh=3.6, f=28, fs=0, d2=3.2)
PL(0, 1, PLACE, J, C1, [ben(pos=st(0.0, -46.0), cap=180, main_d="telephone", bras=TELEPH, tete=BAS_TEL, expr=[[0, "espoir-bas"], [0.5, "triste"]]), marche(lea, 1.7, -42.0, "sourire", d=1.0)], props=[etiq(C1, "VU 20:02", 0.05, px=130, k=0.56, sy=0.84)])
# 2 : et il rétrécit d'un coup
f2 = fr(BORNES[0][2], T(0, "rétrécis"))
PL(0, 2, PLACE, J, CK((0, (-0.35, -49.2, 4.3), (0.0, -46.0, 3.5)), (f2, (-0.35, -49.2, 4.3), (0.0, -46.0, 3.3)), (min(0.8, f2 + 0.36), (-0.12, -46.72, 0.62), (0.0, -46.0, 0.42)), (1, (-0.10, -46.64, 0.58), (0.0, -46.0, 0.42)), f=28), [ben(pos=st(0.0, -46.0), cap=180, au_sol=True, rebond=[f2, 1.0, 0.11], main_d="telephone", bras=PEUR, expr=[[0, "inquiet"], [f2, "beant"]], cligne=False)], props=[gp(0.0, -46.0 * M, 0.25, 0.13, f2, 20, 0.9)])

# ================= 1 « Plus on t'ignore, plus tu es petit. »
scene(1, ("plus", 1))
# 3 : trois copains passent sans un regard, et à chaque fois il perd une taille
PL(1, 0, PLACE, J, cam(0.0, -40.0, 180, d=5.4, az=-6, h=3.2, vh=2.9, f=26, fs=0, d2=4.6), [ben(pos=st(0.0, -40.0), cap=180, au_sol=True, echelle=K((0, 0.95), (0.18, 0.95), (0.26, 0.62), (0.5, 0.62), (0.58, 0.36), (0.8, 0.36), (0.88, 0.16)), expr=[[0, "inquiet"], [0.3, "peur"]], bras={"Right Arm": salue(3)}, cligne=False), lea(pos=va(-1.7, -38.0, 1.6, -38.6), lineaire=True, expr="sourire"), dex(pos=va(2.0, -39.2, -1.6, -39.0), lineaire=True, expr="siffle")], props=[])
# 4 : plus petit qu'un pigeon
PL(1, 1, PLACE, J, mc(0.10, -136.0, 180, 0.075, d=5.9, az=6, h=4.5, vh=4.4, f=26, z=0.2, d2=5.2), [ben(pos=[-0.12, -136.0], cap=170, au_sol=True, echelle=0.075, expr=[[0, "inquiet-d"], [0.4, "choc"]], tete=[14, 0, 20], bras={"Left Arm": [70, 0, 10], "Right Arm": [70, 0, -10]})], props=[pig(0.42, -135.7, 0.22, 140, 0.62)], mini=0.075)

# ================= 2 « Moi, c'est Lou, dix ans. Et ce matin, je me suis réveillé dans ma chaussure. »
scene(2, "Et", ("dans", 0))
SHX, SHY = 0.9, -1.2; ZSH = 0.98
SOUL = {"type": "chaussure", "pos": [SHX, SHY, 0.12], "cap": 75, "taille": 1.15, "couleur": ORANGE}
C5 = CKC((0, (SHX - 0.5, SHY - 2.3, 1.75), (SHX, SHY, 1.15)), (1, (SHX - 0.35, SHY - 1.75, 1.62), (SHX, SHY, 1.22)), f=28)
# 5 : une tête sort d'une basket
PL(2, 0, GR, IJ, C5, [lou(echelle=E12 * 1.15, pos=[SHX, SHY], cap=185, z=K((0, 0.42), (0.05, 0.42), (0.17, ZSH), (1, ZSH)), expr=[[0, "endormi"], [0.3, "surpris"], [0.75, "sourire"]], bras={"Right Arm": salue(4), "Left Arm": [70, 0, 10]})], props=[SOUL, etiq(C5, "LOU, 10 ANS", 0.2, px=100, k=0.62, sy=0.84)], jour=True, mini=0.2)
# 6 : la chambre immense autour de la chaussure
PL(2, 1, GR, IJ, CKC((0, (0.7, -4.4, 1.7), (0.8, -0.8, 1.3)), (1, (2.4, -7.6, 3.4), (0.0, 1.5, 3.4)), f=22), [lou(echelle=E12 * 1.15, pos=[SHX, SHY], cap=150, z=ZSH, expr="choc", tete=K((0, [0, 0, 40]), (0.5, [14, 0, 0]), (1, [10, 0, -40])), bras={"Left Arm": [70, 0, 10], "Right Arm": [70, 0, -10]})], props=[SOUL], jour=True)
# 7 : il hurle, vu d'au-dessus de la chaussure
PL(2, 2, GR, IJ, CKC((0, (SHX - 0.2, SHY - 1.5, 2.5), (SHX, SHY, 1.1)), (1, (SHX - 0.1, SHY - 1.0, 2.05), (SHX, SHY, 1.2)), f=28), [lou(echelle=E12 * 1.15, pos=[SHX, SHY], cap=185, z=ZSH, expr="beant", tete=[30, 0, 0], bras=PEUR, cligne=False)], props=[SOUL], jour=True)

# ================= 3 « Ici, tout le monde répond tout de suite. »
scene(3, "répond")
C8 = C((0.4, -51.6, 4.6), (0.0, -44.0, 3.3), (0.2, -50.4, 4.4), f=26)
def pianote(p, x, y, cap, e, **k): return p(pos=st(x, y), cap=cap, main_d="telephone", bras=tape(5), tete=BAS_TEL, expr=e, **k)
# 8 : toute la rue pianote en marchant
PL(3, 0, PLACE, J, C8, [lea(pos=va(-0.9, -45.0, -0.75, -47.2), lineaire=True, main_d="telephone", expr="concentre", tete=BAS_TEL, bras=tape(4)), dex(pos=va(0.8, -44.0, 0.75, -46.4), lineaire=True, main_d="telephone", expr="concentre", tete=BAS_TEL, bras=tape(4)), cliente(pos=va(-1.9, -41.0, -1.8, -42.8), lineaire=True, main_d="telephone", expr="inquiet", tete=BAS_TEL, bras=tape(3)), monsieur(pos=va(2.1, -40.6, 1.9, -42.6), lineaire=True, main_d="telephone", expr="concentre", tete=BAS_TEL, bras=tape(3))])
C9 = C((0.0, -50.4, 5.0), (0.0, -46.4, 4.2), (0.0, -49.8, 4.8), f=26)
PL(3, 1, PLACE, J, C9, [pianote(lea, -0.62, -46.4, 185, "joie"), pianote(dex, 0.62, -46.2, 175, "rire")], props=[dit(C9, "OUI !", 0.02, sx=-0.36, sy=0.84, larg=0.42, px=120), dit(C9, "OK OK OK !", 0.38, sx=0.36, sy=0.62, larg=0.52, px=110, queue=1)])

# ================= 4 « Le prof de maths a écrit à son ex. Depuis, il fait cours debout sur une gomme. »
scene(4, ("Depuis", 0), "sur")
C10 = CS((8.0, 0.4, 6.4), (8.5, 9.4, 4.6), (8.2, 1.6, 6.3), f=26)
# 10 : il envoie son message, plein d'espoir
PL(4, 0, CL, INT, C10, [prof(pos=[8.4, 9.9], cap=175, main_d="telephone", bras=tape(3), tete=[-12, 0, 0], expr=[[0, "timide"], [0.4, "espoir"], [0.75, "ebloui"]])], props=[dit(C10, "Tu me manques", 0.3, sy=0.84, D=7, larg=0.78, px=104)])
GX, GY, GZ = 8.7, 6.95, 3.45; PZ = GZ + 0.255
# 11 : la classe penchée sur le bureau, le prof minuscule fait sa leçon
PL(4, 1, CL, INT, CS((7.4, 1.6, 6.6), (8.8, 8.4, 4.1), (7.8, 2.9, 5.8), f=27), [prof(echelle=0.17, pos=[GX, GY], cap=190, z=PZ, main_d="baguette", expr="determine", parle=True, bras={"Right Arm": K((0, [130, 0, 0]), (0.5, [80, 0, 10]), (1, [135, 0, 0]))}), lea(pos=[6.2, 8.9], cap=-110, expr="curieux-bas", tete=[-14, 0, 0], penche=10), dex(pos=[10.8, 9.9], cap=140, expr="curieux-bas", tete=[-14, 0, 0], penche=10)], props=[{"type": "gomme", "pos": [GX, GY, GZ], "cap": 8}])
# 12 : le prof sur sa gomme
C12 = mc(GX, GY, 190, 0.17, d=2.9, az=6, h=4.2, vh=3.0, f=28, z=PZ, d2=2.4)
PL(4, 2, CL, INT, C12, [prof(echelle=0.17, pos=[GX, GY], cap=190, z=PZ, main_d="baguette", expr=[[0, "colere"], [0.5, "furieux"]], parle=True, bras={"Right Arm": K((0, [90, 0, 0]), (0.3, [150, 0, 0]), (0.6, [90, 0, 0]), (1, [140, 0, 0])), "Left Arm": HANCHES["Left Arm"]})], props=[{"type": "gomme", "pos": [GX, GY, GZ], "cap": 8}, dim(C12, "SILENCE !", 0.15, larg=0.66)], mini=0.17)

# ================= 5 « Ma mamie répond toujours, elle. Mais avec un seul doigt. Le temps qu'elle écrive « coucou », papi était déjà perdu dans le canapé. »
scene(5, ("Mais", 0), ("Le", 0), ("papi", 0), ("perdu", 0))
def mam(**k): return mamie(pos=[1.6, 1.9], cap=180, assis=True, z=0.28, **k)
PL(5, 0, SAL, IJ, CS((0.4, -9.4, 5.6), (0.4, 2.6, 4.2), (0.9, -7.6, 5.4), f=26), [mam(main_d="telephone", expr=[[0, "sourire"], [0.5, "joie"]], bras=TELEPH, tete=[-10, 0, 0]), papi(echelle=0.95, pos=[-2.1, 1.9], cap=180, assis=True, z=0.35, expr=[[0, "espoir"], [0.6, "sourire-g"]], bras={"Right Arm": [40, 0, 0], "Left Arm": [40, 0, 0]}, tete=[0, 0, -20])])
# 14 : un seul doigt, levé bien haut
C14 = CS((0.9, -6.4, 5.8), (1.3, 1.9, 4.5), (1.0, -5.2, 5.7), f=28)
PL(5, 1, SAL, IJ, C14, [mam(main_d="index", expr=[[0, "concentre"], [0.6, "determine"]], tete=[-4, 0, 0], bras={"Right Arm": K((0, [70, 0, 24]), (0.4, [150, 0, 10]), (0.75, [150, 0, 10]), (1, [80, 0, 26])), "Left Arm": [58, 0, -20]})])
# 15 : c… co… cou… les heures passent
C15 = CS((0.0, -4.4, 3.3), (0.0, 0.0, 3.0), (0.0, -3.9, 3.25), f=28)
def vmam(s): return dict(titre="Papi", messages=[["Papi", "Coucou ma chérie !"]], clavier=True, saisie=s, px=92)
PL(5, 2, SAL, IJ, C15, [], props=[tel([[0, vmam("c")], [0.36, vmam("co")], [0.7, vmam("cou")]], pos=(0.0, 0.0, 3.55), debout=84, taille=1.35, couleur="#c2185b", allume=[["o", 0.36, 0.5], ["u", 0.7, 0.84]]), heure(C15, "14:00", 0.0, fin=0.35, D=2.6, sy=0.44), heure(C15, "15:30", 0.36, fin=0.69, D=2.6, sy=0.44), heure(C15, "17:00", 0.7, D=2.6, sy=0.44)])
# 16 : entre deux coussins, une main minuscule
PX, PY, PZP = -1.86, 1.35, 2.02
C16 = mc(PX, PY, 180, 0.14, d=5.2, az=-10, h=7.5, vh=3.6, f=28, z=PZP, d2=4.2)
PL(5, 3, SAL, IJ, C16, [papi(pos=[PX, PY], cap=180, z=K((0, PZP - 0.5), (0.5, PZP - 0.1), (1, PZP - 0.1)), expr=[[0, "inquiet"], [0.5, "peur"]], bras=PEUR)], mini=0.14)
# 17 : le canapé grand comme une montagne, mamie pianote toujours
C17 = CKC((0, (PX - 0.6, PY - 2.6, 3.3), (PX + 0.4, PY, 2.6)), (1, (PX - 1.6, PY - 7.0, 5.4), (0.2, 2.4, 4.0)), f=26)
PL(5, 4, SAL, IJ, C17, [papi(pos=[PX, PY], cap=180, z=PZP + 0.05, expr="triste", parle=True, bras={"Right Arm": salue(4, 165), "Left Arm": [160, 0, -10]}), mam(main_d="index", expr="concentre", tete=[-14, 0, 0], bras={"Right Arm": K((0, [90, 0, 24]), (0.5, [66, 0, 26]), (1, [110, 0, 20])), "Left Arm": [58, 0, -20]})])

# ================= 6 « Et quand on te répond enfin, tu regrandis d'un coup. »
scene(6, "tu")
C18 = mc(0.13, -156.0, 180, 0.12, d=5.0, az=-8, h=4.2, vh=2.7, f=27, z=0.2, d2=4.6)
# 18 : Ben minuscule près de son téléphone : « OUI ! »
PL(6, 0, PLACE, J, C18, [ben(pos=[-0.18, -156.0], cap=185, au_sol=True, echelle=0.12, expr=[[0, "triste-bas"], [0.5, "ebloui"]], tete=[-8, 0, -14], bras=[[0, {}], [0.55, JOIE]], saut=[0.0, 1.0])], props=[tel([[0, dict(titre="Léa", messages=[["moi", "On joue ?"]], vu="Vu", px=120)], [0.48, dict(titre="Léa", messages=[["moi", "On joue ?"], ["Léa", "OUI !"]], px=120)]], pos=(0.5, -155.6, 0.24), cap=-12, debout=62, taille=0.42, couleur="#3f8fc4")], mini=0.12)
f19 = fr(BORNES[6][1], T(6, "regrandis") + 0.1)
# 19 : et hop, taille normale
PL(6, 1, PLACE, J, CKC((0, (0.5, -157.8, 0.9), (0.0, -156.0, 0.6)), (f19, (0.5, -158.2, 1.1), (0.0, -156.0, 0.8)), (min(0.95, f19 + 0.32), (1.4, -166.0, 4.6), (0.0, -156.0, 3.5)), (1, (1.4, -166.0, 4.6), (0.0, -156.0, 3.5)), f=27), [ben(pos=[0.0, -156.0], cap=185, au_sol=True, rebond=[f19, 0.12, 1.0], expr=[[0, "ebloui"], [f19, "rire"]], bras=JOIE), marche(lea, 1.6, -42.0, "joie", d=-1.2)], props=[gp(0.0, -156.0, 0.25, 0.8, f19, 18, 0.7), eclat([1.6, -157.0, 5.4], f19, 1.0), eclat([-1.7, -157.0, 4.0], f19 + 0.04, 0.8)])

# ================= 7 « Le facteur était dans une boîte aux lettres. Il y est encore. »
scene(7, ("Il", 0))
BX, BY, BZ = 6.6, -34.0, 4.6
BOITE = {"type": "boite_ouverte", "pos": [BX, BY, BZ], "cap": 180, "taille": 1.0}; PIED = {"type": "poteau_boite", "pos": [BX, BY + 0.2, 0.0], "haut": BZ - 1.2}
C20 = CS((BX - 1.7, BY - 7.0, 4.1), (BX, BY, 4.6), (BX - 1.0, BY - 5.4, 4.2), f=28)
fa = dict(echelle=0.24, pos=[BX, BY - 0.02], cap=180, z=BZ - 0.66)
PL(7, 0, PLACE, J, C20, [facteur(expr=[[0, "inquiet"], [0.5, "peur"]], bras={"Right Arm": salue(4, 160), "Left Arm": [150, 0, -10]}, parle=True, penche=28, tete=[34, 0, 0], **fa)], props=[BOITE, PIED])
# 21 : on lui poste une lettre sur la tête
PL(7, 1, PLACE, J, CS((BX - 0.7, BY - 3.8, 4.45), (BX, BY, 4.72), (BX - 0.5, BY - 3.1, 4.5), f=28), [facteur(expr=[[0, "soupir"], [0.5, "choc"], [0.75, "furieux"]], bras={"Right Arm": [70, 0, 10], "Left Arm": [70, 0, -10]}, penche=K((0, 28), (0.45, 28), (0.58, 12), (1, 24)), tete=[34, 0, 0], **fa)], props=[BOITE, PIED, {"type": "enveloppe", "pos": [BX, BY - 2.0, 5.35], "taille": 0.32, "face_cam": False, "trajet": {"cles": [[0, [BX + 0.9, BY - 2.0, 6.0]], [0.5, [BX + 0.08, BY - 0.62, 5.56]], [1, [BX + 0.12, BY - 0.6, 5.5]]]}}])

# ================= 8 « Moi, hier soir, j'ai écrit à Zoé : « Tu viens à la fête avec moi ? » Vu à vingt heures deux. Et rien. »
scene(8, "j'ai", "Tu", "Vu", "Et")
NU = "grenier"; LX8, LY8 = -3.0, 4.2
def lit(**k): return lou(**dict(dict(pos=[LX8 + 0.55, LY8], cap=-120, z=0.72, jambes={"Left Leg": [24, 0, 0], "Right Leg": [30, 0, 0]}, main_d="telephone", bras=TELEPH, tete=[-14, 0, 0]), **k))
LUM8 = {"type": "lumiere", "pos": [LX8 + 1.7, LY8 - 1.0, 5.0], "energie": 40, "couleur": "#bfe0ff", "rayon": 0.4, "sans_ombre": True}
PL(8, 0, GR, NU, CS((4.2, -5.6, 5.6), (-2.6, 4.6, 4.2), (3.2, -4.0, 5.4), f=26), [lit(expr="espoir")], props=[LUM8])
PL(8, 1, GR, NU, CS((1.6, 0.2, 5.9), (LX8 + 0.5, LY8, 4.7), (1.0, 0.8, 5.8), f=28), [lit(expr=[[0, "timide"], [0.5, "ebloui"]], bras=tape(4))], props=[LUM8])
V8 = dict(titre="Zoé", messages=[["moi", LOU_MSG]], px=104, px_vu=104)
def inser(z=4.0): return dict(pos=(0.0, 0.0, z), debout=86, taille=1.5, couleur=ORANGE)
MAIN8 = [{"type": "main_pouce", "pos": [0.42, -0.12, 2.75], "cap": 0, "taille": 0.92}]
PL(8, 2, GR, NU, CS((0.0, -4.6, 4.5), (0.05, 0.0, 4.3), (0.1, -3.9, 4.5), (0.12, 0.0, 4.35), f=28), [], props=[tel(V8, **inser())])
PL(8, 3, GR, NU, CS((0.0, -3.9, 4.5), (0.05, 0.0, 4.12), (0.1, -2.7, 4.4), (0.2, 0.0, 4.12), f=28), [], props=[tel([[0, V8], [0.04, dict(V8, vu="Vu 20:02")]], **inser())])
f26 = 0.35
# 26 : il rapetisse assis sur son lit
PL(8, 4, GR, NU, CS((1.6, 0.2, 5.9), (LX8 + 0.5, LY8, 4.6), (1.0, 0.8, 5.6), (LX8 + 0.5, LY8, 4.2), f=28), [lit(expr=[[0, "triste"], [f26, "choc"]], echelle=K((0, 1.0), (f26, 1.0), (1, 0.62)), z=K((0, 0.72), (f26, 0.72), (1, 1.5)))], props=[LUM8])

# ================= 9 « Huit heures. Douze centimètres. À midi, je ferai la taille d'un petit pois. Alors sa réponse, je vais la chercher à pied. »
scene(9, "Douze", ("À", 0), ("la", 0), "Alors", ("à", 1))
CRX, CRY = 1.4, -3.4
C27 = mc(CRX, CRY, 180, E12, d=3.2, az=-10, h=4.3, vh=3.6, f=28, z=0.19)
PL(9, 0, GR, IJ, C27, [lp(E12, pos=[CRX, CRY], cap=180, expr=[[0, "inquiet"], [0.5, "determine"]], bras=HANCHES)], props=[heure(C27, "08:00", 0.05)], jour=True, mini=E12)
C28 = mc(CRX + 0.1, CRY, 180, E12, d=3.9, az=8, h=4.0, vh=3.6, f=28, z=0.19)
PL(9, 1, GR, IJ, C28, [lp(E12, pos=[CRX - 0.02, CRY], cap=180, expr=[[0, "surpris-g"], [0.5, "gene"]], tete=[8, 0, -14])], props=[{"type": "regle", "pos": [CRX + 0.27, CRY + 0.05, 0.17], "haut": E12 * 6.6}, cmt(C28, 12, 0.02)], jour=True, mini=E12)
# 29 : il s'imagine à midi, à côté d'un petit pois
C29 = mc(CRX, CRY, 180, 0.03, d=5.0, az=6, h=4.4, vh=3.6, f=28, z=0.19, d2=4.4)
PL(9, 2, GR, IJ, C29, [lp(0.03, pos=[CRX - 0.07, CRY - 0.02], cap=175, expr=[[0, "curieux-g"], [0.5, "peur"]], tete=[10, 0, -24])], props=[{"type": "pois", "pos": [CRX + 0.085, CRY + 0.06, 0.18], "taille": 0.085, "tourne": K((0, [0, -30, 0]), (1, [0, 10, 0]))}, heure(C29, "12:00", 0.05)], jour=True, mini=0.03)
PL(9, 3, GR, IJ, mc(CRX - 0.03, CRY, 180, 0.03, d=3.6, az=-12, h=5.4, vh=2.5, f=28, z=0.19, d2=2.9), [lp(0.03, pos=[CRX - 0.05, CRY - 0.1], cap=170, expr=[[0, "peur"], [0.5, "beant"]], bras=OUVERTS)], props=[{"type": "pois", "pos": [CRX + 0.1, CRY + 0.12, 0.18], "taille": 0.085, "trajet": K((0, [CRX + 0.1, CRY + 0.16, 0.18]), (1, [CRX + 0.03, CRY + 0.02, 0.18])), "tourne": K((0, [0, 0, 0]), (1, [-80, 0, 0]))}], jour=True, mini=0.03)
C31 = mc(CRX, CRY, 180, E12, d=2.7, az=10, h=4.6, vh=3.9, f=30, z=0.19, d2=2.2)
PL(9, 4, GR, IJ, C31, [lp(E12, pos=[CRX, CRY], cap=180, expr=[[0, "inquiet"], [0.35, "determine"]], bras={"Right Arm": K((0, [20, 0, 0]), (0.5, [74, 0, 44]))}, parle=True)], jour=True, mini=E12)
# 32 : la rue, vue de ses douze centimètres
R0 = -60.0 * M
PL(9, 5, PLACE, J, CKC((0, (0.5, R0 - 1.1, 0.75), (0.2, R0 + 6, 1.6)), (1, (0.6, R0 - 1.6, 1.2), (0.2, R0 + 10, 4.6)), f=20), [lp(E12, pos=suivi(0.25, R0 + 0.3, 0.25, R0 + 1.7), lineaire=True, court=True, expr="determine"), marche(monsieur, -1.2, -57.0, "sourire", d=-1.6), marche(cliente, 1.6, -54.0, "sourire", d=-1.6)], mini=E12)

# ================= 10 « Neuf heures. J'ai traversé un pavé. Un pigeon m'a regardé comme une frite. J'ai couru. »
scene(10, ("J'ai", 0), ("Un", 1), ("comme", 0), ("J'ai", 1))
N0 = -30.0 * M
C33 = CKC((0, (0.4, N0 - 2.4, 1.5), (0.0, N0 + 1.0, 0.5)), (1, (0.3, N0 - 1.6, 2.9), (0.0, N0 + 0.3, 0.3)), f=24)
PL(10, 0, PLACE, J, C33, [lp(E12 * 0.9, pos=suivi(0.0, N0 - 0.4, 0.0, N0 + 0.2), lineaire=True, expr="determine")], props=[heure(C33, "09:00", 0.02)], mini=0.2)
# 34 : un seul pavé, et déjà à bout de souffle
PL(10, 1, PLACE, J, mc(0.0, N0 + 0.8, 180, E12 * 0.9, d=4.2, az=-20, h=6.5, vh=2.8, f=27, z=0.2, d2=3.4), [lp(E12 * 0.9, pos={"cles": [[0, [0.12, N0 + 1.4]], [0.62, [0.0, N0 + 0.8]], [1, [0.0, N0 + 0.8]]]}, cap=K((0, 170), (1, 180)), expr=[[0, "concentre"], [0.6, "soupir"]], penche=K((0, 4), (0.6, 4), (0.8, 34), (1, 30)), bras=[[0, {}], [0.66, {"Left Arm": [44, 0, 0], "Right Arm": [44, 0, 0]}]])], mini=E12 * 0.9)
# 35 : le pigeon se penche
PG = dict(pos=[0.45, N0 + 2.3, 0.22])
PL(10, 2, PLACE, J, CKC((0, (-0.55, N0 - 0.45, 0.42), (0.2, N0 + 1.6, 0.75)), (1, (-0.42, N0 - 0.1, 0.45), (0.22, N0 + 1.6, 0.85)), f=22), [lp(E12 * 0.9, pos=[-0.2, N0 + 0.8], cap=-10, expr="choc", tete=[26, 0, 0], penche=-6)], props=[pig(0.35, N0 + 2.35, 0.22, 172, 1.25)], mini=0.05)
C36 = mc(-0.02, N0 + 0.8, 180, E12 * 0.9, d=3.0, az=-6, h=6.4, vh=3.9, f=28, z=0.2, d2=2.2)
PL(10, 3, PLACE, J, C36, [lp(E12 * 0.9, pos=[-0.02, N0 + 0.8], cap=182, expr=[[0, "inquiet"], [0.4, "beant"]], tete=K((0, [18, 0, 20]), (1, [22, 0, -10])), bras={"Left Arm": [70, 0, 10], "Right Arm": [70, 0, -10]}, cligne=False)], props=[pig(0.2, N0 + 1.75, 0.22, 175, 1.1)], mini=E12 * 0.9)
# 37 : la poursuite
PL(10, 4, PLACE, J, CKC((0, (0.25, N0 - 1.5, 0.5), (0.05, N0 + 0.6, 0.62)), (1, (0.2, N0 - 2.7, 0.5), (0.05, N0 - 0.5, 0.62)), f=22), [lp(E12 * 0.9, pos=suivi(0.05, N0 - 0.1, 0.0, N0 - 1.5), lineaire=True, court=True, expr="beant", bras=PEUR)], props=[dict(pig(0.2, N0 + 1.3, 0.22, 180, 1.2), trajet=K((0, [0.25, N0 + 1.2, 0.22]), (0.35, [0.2, N0 + 0.6, 0.5]), (0.6, [0.2, N0 + 0.2, 0.22]), (1, [0.12, N0 - 0.45, 0.3])))], mini=0.05)

# ================= 11 « Dix heures. Huit centimètres. Une ombre. Une chaussure géante. Tom. Il s'est penché, et il a souri. « Oh. Un porte-clés. » »
scene(11, "Huit", ("Une", 0), ("Une", 1), "Tom", ("Il", 0), ("et", 0), "Oh")
Q0 = -13.0 * M
C38 = CKC((0, (0.7, Q0 - 2.2, 1.2), (0.0, Q0 + 3.0, 1.4)), (1, (0.5, Q0 - 1.6, 0.7), (0.0, Q0 + 3.0, 1.7)), f=22)
PL(11, 0, PLACE, J, C38, [lp(E8, pos=suivi(0.0, Q0 - 0.5, 0.0, Q0 + 0.4), lineaire=True, court=True, expr="determine")], props=[FONT, heure(C38, "10:00", 0.02)], mini=0.12)
C39 = mc(0.0, Q0, 180, E8, d=3.6, az=10, h=4.2, vh=3.6, f=28, z=0.2)
PL(11, 1, PLACE, J, C39, [lp(E8, pos=[-0.05, Q0], cap=180, expr=[[0, "inquiet"], [0.5, "surpris-bas"]], tete=[-10, 0, 0], bras={"Left Arm": [40, 0, 20], "Right Arm": [40, 0, -20]})], props=[{"type": "regle", "pos": [0.14, Q0 + 0.03, 0.2], "haut": E8 * 6.6}, cmt(C39, 8, 0.02)], mini=E8)
# 40 : une ombre tombe sur lui
def tombe(f): return dict(pos=[0.35, Q0 + 1.35], cap=180, z=f, jambes={"Left Leg": [30, 0, 0], "Right Leg": [-10, 0, 0]}, expr="sourire")
PL(11, 2, PLACE, J, mc(0.0, Q0, 180, E8, d=4.4, az=-10, h=8.5, vh=3.0, f=27, z=0.2, d2=3.8), [lp(E8, pos=[0.0, Q0], cap=180, expr=[[0, "curieux-h"], [0.5, "peur"]], tete=K((0, [0, 0, 0]), (0.5, [34, 0, 0])), cligne=False)], props=[{"type": "ombre", "pos": [-1.5, Q0 - 1.55, 2.6], "trajet": K((0, [-4.0, Q0 - 3.0, 2.6]), (0.45, [-1.6, Q0 - 1.6, 2.6]), (1, [-1.5, Q0 - 1.55, 2.6]))}], mini=E8)
# 41 : la chaussure géante s'écrase à côté de lui
PL(11, 3, PLACE, J, CKC((0, (-0.55, Q0 - 2.6, 0.45), (0.12, Q0 + 0.4, 1.5)), (0.4, (-0.55, Q0 - 2.6, 0.45), (0.12, Q0 + 0.4, 0.9)), (1, (-0.45, Q0 - 2.2, 0.42), (0.12, Q0 + 0.4, 0.85)), f=22), [lp(E8, pos=suivi(-0.1, Q0 - 0.2, -0.32, Q0 - 0.75), lineaire=True, court=True, expr="beant", bras=PEUR), tom(**tombe(K((0, 3.2), (0.4, 0.0), (1, 0.0))))], props=[FONT, gp(0.0, Q0 - 0.1, 0.25, 0.13, 0.4, 34, 1.3)], mini=0.06, secousse=[0.4, 0.08])
# 42 : tout en haut : Tom
PL(11, 4, PLACE, J, CKC((0, (-0.5, Q0 - 3.6, 0.5), (0.1, Q0 + 1.0, 1.6)), (1, (-0.5, Q0 - 3.9, 0.55), (0.2, Q0 + 1.4, 4.6)), f=22), [lp(E8 * 1.1, pos=[-0.3, Q0 - 1.5], cap=-12, expr="choc", tete=[30, 0, 0]), tom_sac(pos=[0.35, Q0 + 1.5], cap=182, expr="curieux-bas", tete=[-12, 0, 0])], props=[FONT], mini=0.06)
# 43 : il se penche sur nous
PL(11, 5, PLACE, J, CKC((0, (-0.2, Q0 - 2.5, 0.6), (0.1, Q0 + 1.0, 4.4)), (1, (-0.1, Q0 - 2.3, 0.6), (0.1, Q0 + 0.2, 3.9)), f=20), [lp(E8 * 1.1, pos=[-0.32, Q0 - 1.5], cap=-10, expr="peur", tete=[30, 0, 0]), tom(pos=[0.1, Q0 + 1.5], cap=180, penche=K((0, 0), (0.8, 46), (1, 48)), expr=[[0, "curieux"], [0.6, "surpris"]], tete=K((0, [-6, 0, 0]), (0.8, [2, 0, 0])), bras={"Left Arm": [40, 0, 0], "Right Arm": [40, 0, 0]}, cligne=False)], props=[FONT], mini=0.05)
# 44 : son sourire
PL(11, 6, PLACE, J, cam(0.0, -13.0, 180, d=2.7, az=0, h=2.0, vh=4.6, f=30, fs=0, d2=1.8), [tom(pos=st(0.0, -13.0), cap=180, penche=14, tete=[-10, 0, 0], expr=[[0, "curieux"], [0.35, "malicieux"]], cligne=False)], props=[FONT])
# 45-46 : il le tient entre ses doigts
TIENT8 = {"Right Arm": [86, 0, 30], "Left Arm": [10, 0, 0]}
def pris(e=0.15, **k): return lou(echelle=e, pos=[0, 0], accroche=dict(a="tom", part="Right Arm", pos=[0.0, 0.1, -1.02], balance=8, haut=12.0, cap=0), cordon=True, **k)
C46 = cam(0.0, -13.0, 180, d=2.3, az=-14, h=4.4, vh=3.2, f=30, fs=0, d2=1.9)
PL(11, 7, PLACE, J, C46, [tom(pos=st(0.0, -13.0), cap=180, tete=[-6, 0, -12], parle=True, expr=[[0, "joie"], [0.6, "rire"]], bras=TIENT8), pris(expr="furieux", parle=True, bras={"Left Arm": K((0, [150, 0, -30]), (0.5, [90, 0, 30]), (1, [150, 0, -30])), "Right Arm": K((0, [90, 0, -30]), (0.5, [150, 0, 30]), (1, [90, 0, -30]))})], props=[FONT, dit(C46, "Oh. Un porte-clés !", 0.05, sy=0.86, D=5.0, larg=0.8, px=104)])

# ================= 12 « Il m'a accroché à son sac. Devant toute l'école. Il m'a même prêté, contre une bille. »
scene(12, "Devant", ("Il", 1), "contre")
def pendu(e=0.11, a="tom", **k): return lou(echelle=e, pos=[0, 0], accroche=dict(a=a, part="Torso", pos=[0.42, -1.72, 0.55], balance=12, haut=9.6, cap=180), cordon=True, **k)
K0 = (0.0, -8.0)
C47 = cam(K0[0], K0[1], 0, d=2.6, az=6, h=3.6, vh=3.1, f=30, fs=0, d2=2.0)          # dans le dos de Tom
PL(12, 0, PLACE, J, cam(0.0, -13.0, 180, d=2.6, az=8, h=3.7, vh=3.0, f=30, fs=0, d2=1.95), [tom_sac(pos=st(0.0, -13.0), cap=0, expr="joie"), pendu(expr=[[0, "choc"], [0.5, "furieux"]], bras=CROISE)], props=[FONT])
# 48 : toute l'école rigole
PL(12, 1, PLACE, J, C((0.7, -13.4, 4.6), (0.0, -7.0, 3.3), (0.6, -12.6, 4.4), f=26), [tom_sac(pos=va(-0.2, -10.4, 0.05, -8.6), lineaire=True, expr="fier"), pendu(expr="gene", bras=PEUR), lea(pos=st(-1.45, -6.6), cap=195, expr="rire", bras=POINTE), dex(pos=st(1.6, -6.6), cap=160, expr="rire", bras=POINTE), ben(pos=st(0.75, -5.2), cap=175, expr="rire")])
# 49 : prêté : Dex le fait tourner
C49 = cam(0.0, -9.0, 180, d=4.0, az=6, h=4.6, vh=3.7, f=27, fs=0, d2=3.6)
PL(12, 2, PLACE, J, C49, [dex(pos=st(-0.62, -9.0), cap=190, expr=[[0, "ebloui"], [0.5, "rire"]], bras={"Right Arm": K((0, [100, 0, 20]), (0.5, [120, 0, 40]), (1, [100, 0, 10]))}), tom(pos=st(0.68, -8.9), cap=165, expr="malicieux-g", bras=CROISE), lou(echelle=0.13, pos=[0, 0], accroche=dict(a="dex", part="Right Arm", pos=[0.0, 0.1, -1.02], balance=34, haut=9.6), cordon=True, expr="beant", bras=PEUR)], props=[FONT])
# 50 : une bille, dans la main de Tom
YB = -9.0 * M; C50 = CS((0.2, YB - 4.6, 5.4), (0.0, YB, 3.6), (0.15, YB - 3.7, 5.0), f=28)
PL(12, 3, PLACE, J, C50, [tom(pos=[0.0, YB + 2.4], cap=180, expr=[[0, "ebloui"], [0.5, "joie"]], tete=[-16, 0, 0], bras={"Left Arm": [6, 0, 0], "Right Arm": [6, 0, 0]})], props=[FONT, {"type": "main_pouce", "paume": True, "pos": [0.0, YB - 0.1, 3.1], "cap": 180, "taille": 0.85, "manche": "#2f8f6b"}, {"type": "bille", "pos": [0.0, YB, 3.5], "taille": 0.42, "trajet": K((0, [0.5, YB - 0.3, 4.9]), (0.3, [0.2, YB - 0.1, 3.5]), (0.6, [-0.25, YB, 3.5]), (1, [0.0, YB - 0.05, 3.5])), "tourne": K((0, [0, 0, 0]), (1, [200, 260, 40]))}])

# ================= 13 « Mais le midi, Tom rentre manger chez lui. Et Tom habite en face de chez Zoé. »
scene(13, ("Tom", 0), ("Et", 0), ("en", 0))
C51 = cam(0.0, -2.6, 180, d=7.0, az=8, h=4.8, vh=3.7, f=25, fs=0, d2=6.0)
PL(13, 0, PLACE, J, C51, [tom_sac(pos=va(0.0, -4.0, 0.0, -5.4), lineaire=True, court=True, expr="joie"), lea(pos=va(-1.5, -3.0, -1.6, -4.2), lineaire=True, expr="sourire"), dex(pos=va(1.5, -3.4, 1.7, -4.6), lineaire=True, expr="sourire")], props=[heure(C51, "11:45", 0.05)])
PL(13, 1, PLACE, J, C((0.9, -42.8, 4.0), (0.0, -46.0, 3.0), (0.9, -44.0, 4.0), (0.0, -47.4, 3.0), f=27), [tom_sac(pos=va(0.0, -45.6, 0.0, -47.2), lineaire=True, expr="siffle"), pendu(e=0.095, expr=[[0, "inquiet"], [0.5, "curieux"]], bras={"Left Arm": [150, 0, -10], "Right Arm": [150, 0, 10]})])
# 53 : face à la maison lilas
PL(13, 2, MZ, J, CS((1.5, -27.0, 5.4), (0.0, -2.0, 6.2), (1.2, -25.2, 5.2), f=26), [tom_sac(pos=suivi(-0.6, -19.0, -0.3, -16.6), lineaire=True, expr="sourire"), pendu(e=0.095, expr="surpris", bras=PEUR)])
C54 = cam(0.0, -15.0 / M, 0, d=2.4, az=172, h=3.4, vh=3.0, f=29, fs=0, d2=1.9)
PL(13, 3, MZ, J, CS((0.55, -15.9, 2.95), (0.1, 0.0, 4.6), (0.5, -15.5, 2.95), (0.05, 0.0, 4.2), f=26), [lou(echelle=0.085, pos=[0.16, -13.3], cap=-4, z=2.1, cordon=True, expr="determine", bras=JOIE)], mini=0.09)

# ================= 14 « Midi moins dix. Trois centimètres. J'ai sauté du sac, j'ai couru, je suis passé sous la porte. »
scene(14, "Trois", ("J'ai", 0), ("j'ai", 1), "je")
C55 = CS((1.9, -21.8, 4.3), (0.3, -15.0, 3.2), (1.5, -20.2, 4.0), f=27)
PL(14, 0, MZ, J, C55, [tom_sac(pos=[0.0, -15.0], cap=0, expr="curieux"), pendu(e=0.07, expr="inquiet", bras=PEUR)], props=[heure(C55, "11:50", 0.03, D=2.6)])
C56 = CS((0.55, -19.2, 3.2), (0.42, -16.7, 3.15), (0.5, -18.5, 3.25), f=29)
PL(14, 1, MZ, J, C56, [tom_sac(pos=[0.0, -15.0], cap=0), pendu(e=K((0, 0.07), (0.3, 0.07), (0.55, 0.036), (1, 0.036)), expr=[[0, "inquiet"], [0.4, "beant"]], bras=PEUR)], props=[cmt(C56, 3, 0.3)], mini=0.3)
# 57 : le grand saut
PL(14, 2, MZ, J, CKC((0, (0.9, -18.3, 2.5), (0.42, -16.9, 2.3)), (1, (0.8, -18.3, 0.75), (0.42, -16.9, 0.5)), f=28), [tom_sac(pos=[0.0, -15.0], cap=0), lou(echelle=0.036, pos=[0.42, -17.0], cap=180, z=K((0, 2.6), (0.12, 2.65), (0.75, 0.24), (1, 0.24)), expr="beant", bras=JOIE, tete=[-10, 0, 0])], props=[gp(0.42, -17.0, 0.26, 0.055, 0.72, 20, 0.9)], mini=0.036)
# 58 : la porte, immense
PL(14, 3, MZ, J, CKC((0, (0.5, -4.6, 0.5), (0.1, 0.0, 2.2)), (1, (0.4, -4.1, 0.5), (0.1, 0.0, 2.0)), f=20), [lou(echelle=0.036, pos=suivi(0.3, -3.7, 0.26, -2.5), z=0.36, lineaire=True, court=True, expr="determine")], mini=0.036)
# 59 : la lumière sous la porte
PL(14, 4, MZ, J, CKC((0, (0.62, -1.75, 0.66), (0.1, 0.3, 0.72)), (0.55, (0.5, -1.35, 0.6), (0.1, 0.3, 0.68)), (1, (0.36, -0.75, 0.58), (0.1, 0.6, 0.66)), f=22), [lou(echelle=0.022, pos=suivi(0.12, -0.75, 0.1, 0.9), z=K((0, 0.455), (0.6, 0.455), (0.75, 0.62), (1, 0.62)), lineaire=True, court=True, penche=K((0, 6), (0.5, 26), (1, 10)), expr="determine")], mini=0.022)

# ================= 15 « J'avais préparé une phrase pour elle. Une phrase méchante. »
scene(15, "Une")
HX, HY = -2.9, 5.0; HZ = 0.57
C60 = mc(HX, HY, 180, E3, d=4.0, az=-8, h=3.8, vh=3.5, f=27, z=HZ, d2=3.4)
PL(15, 0, MZ, INT, C60, [lp(E3, pos=suivi(HX, HY + 0.12, HX, HY - 0.02), lineaire=True, expr="colere", parle=True, bras={"Right Arm": K((0, [20, 0, 0]), (0.5, [84, 0, 0]), (1, [40, 0, 0]))})], mini=E3)
C61 = mc(HX, HY, 180, E3, d=2.8, az=8, h=4.6, vh=3.8, f=29, z=HZ, d2=2.2)
PL(15, 1, MZ, INT, C61, [lp(E3, pos=[HX, HY], cap=180, expr=[[0, "colere"], [0.4, "furieux"]], parle=True, bras=HANCHES)], props=[dim(C61, "MERCI POUR RIEN !", 0.35, larg=0.86, px=92)], mini=E3)

# ================= 16 « Dans sa chambre, il n'y avait personne. Juste son téléphone, par terre. Et dessus, quelque chose qui sautait. »
scene(16, ("il", 0), "Juste", ("Et", 0), "quelque")
ZG = dict(V_GRP, messages=[["moi", ANNIV]], vu="Vu par 26")
VOU = dict(V_LOU, clavier=True, saisie="Ou")
PL(16, 0, CZ, INT, CKC((0, (0.35, -11.3, 0.34), (0.2, -4.0, 1.0)), (1, (0.3, -10.9, 0.5), (0.2, 0.0, 2.6)), f=20), [lp(E3 * 1.4, pos=suivi(0.2, -10.6, 0.2, -10.1), lineaire=True, expr="curieux", tete=[10, 0, 0])], props=[tel(VOU)], mini=E3)
PL(16, 1, CZ, INT, CS((-4.6, -11.0, 6.4), (0.6, 4.0, 3.6), (-2.6, -10.4, 6.2), (0.2, 3.0, 3.4), f=24), [], props=[tel(VOU)])
# 64 : le téléphone, posé par terre, écran allumé
PL(16, 2, CZ, INT, CKC((0, (0.2, -6.2, 2.7), (0.6, -1.6, 0.3)), (1, (0.45, -4.3, 1.75), (0.6, -1.55, 0.28)), f=26), [], props=[tel(VOU)])
def zsaute(**k): return zp(pos=KO, cap=180, z=TZ, saut=[0.055, 2.2], **k)
PL(16, 3, CZ, INT, CKC((0, (0.45, -4.0, 0.42), (0.68, -1.9, 0.42)), (1, (0.5, -3.6, 0.42), (0.72, -1.9, 0.42)), f=26), [lp(E3, pos=[0.52, -3.05], cap=-12, expr="curieux", tete=[6, 0, 0]), zsaute(expr="triste")], props=[tel(VOU)], mini=E3)
PL(16, 4, CZ, INT, CKC((0, (0.82, -2.95, 0.42), (0.9, -1.9, 0.36)), (1, (0.86, -2.7, 0.42), (0.9, -1.9, 0.36)), f=28), [zsaute(expr="triste", bras=JOIE)], props=[tel(VOU)], mini=0.02)

# ================= 17 « C'était Zoé. Encore plus petite que moi. »
scene(17, "Encore")
PL(17, 0, CZ, INT, mc(*KO, 180, EZ, d=3.2, az=-8, h=4.8, vh=3.6, f=28, z=TZ, d2=2.4), [zp(pos=KO, cap=180, z=TZ, expr=[[0, "triste"], [0.5, "surpris"]], penche=6)], props=[tel(VOU)], mini=EZ)
MX = (KO[0] + KI[0]) / 2 - 0.014
C68 = mc(MX, KO[1], 180, E3, d=3.6, az=6, h=4.6, vh=3.2, f=28, z=TZ, d2=3.1)
PL(17, 1, CZ, INT, C68, [lou(echelle=E3, pos=[KI[0] - 0.012, KI[1]], cap=195, z=TZ, expr=[[0, "choc"], [0.5, "surpris-bas"]], tete=[-12, 0, 24]), zp(pos=[KO[0] - 0.01, KO[1]], cap=165, z=TZ, expr="triste", tete=[14, 0, -20])], props=[tel(VOU)], mini=E3)

# ================= 18 « Elle sautait sur les lettres, une par une. Depuis hier soir. Elle avait écrit : « Ou ». Il lui manquait le i. »
scene(18, "les", ("une", 0), "Depuis", ("Elle", 1), ("Il", 0))
def saute(c0, c1, **k): a, b = KEY(c0), KEY(c1); return zp(pos={"cles": [[0, a], [0.25, a], [0.75, b], [1, b]]}, cap=180, glisse=True, z=K((0, TZ), (0.25, TZ), (0.5, TZ + 0.075), (0.75, TZ), (1, TZ)), bras=JOIE, **k)
V0 = dict(V_LOU, clavier=True, saisie="")
PL(18, 0, CZ, INT, CKC((0, (0.6, -3.1, 0.8), (0.86, -2.05, 0.3)), (1, (0.66, -2.95, 0.72), (0.88, -2.05, 0.3)), f=28), [saute('p', 'o', expr="concentre")], props=[tel([[0, V0], [0.75, dict(V0, saisie="O")]], allume=[["o", 0.75, 9]])], mini=0.02)
PL(18, 1, CZ, INT, CKC((0, (0.76, -2.62, 0.42), (0.81, -1.9, 0.34)), (1, (0.74, -2.5, 0.42), (0.78, -1.9, 0.34)), f=26), [zp(pos={"cles": [[0, KO], [0.5, KI], [1, KU]]}, cap=180, glisse=True, z=K((0, TZ), (0.4, TZ + 0.11), (0.75, TZ)), bras=JOIE, expr="concentre")], props=[tel(dict(V0, saisie="O"), allume=[["o", 0, 0.3]])], mini=0.02)
PL(18, 2, CZ, INT, mc(*KU, 180, EZ, d=3.6, az=10, h=6.0, vh=2.4, f=28, z=TZ, d2=3.0), [zp(pos=KU, cap=180, z=K((0, TZ + 0.05), (0.25, TZ), (1, TZ)), expr=[[0, "concentre"], [0.4, "soupir"]], penche=K((0, 0), (0.4, 30)), bras={"Left Arm": [44, 0, 0], "Right Arm": [44, 0, 0]})], props=[tel([[0, dict(V0, saisie="O")], [0.2, VOU]], allume=[["u", 0.2, 9]])], mini=EZ)
# la nuit entière
C72 = CKC((0, (-0.5, -4.4, 2.0), (0.6, -1.9, 0.3)), (1, (0.0, -4.2, 2.0), (0.6, -1.9, 0.3)), f=27)
PL(18, 3, CZ, "grenier", C72, [zp(pos=KU, cap=170, z=TZ, expr="triste", saut=[0.05, 2.0], bras=JOIE)], props=[tel(VOU), heure(C72, "03:00", 0.02), {"type": "lumiere", "pos": [0.6, -1.7, 1.2], "energie": 9, "couleur": "#cfe4ff", "rayon": 0.4}], lum=0.05)
PL(18, 4, CZ, INT, CKC((0, (0.6, -3.5, 1.9), (0.6, -1.75, 0.25)), (0.5, (0.52, -3.0, 1.3), (0.5, -1.86, 0.25)), (1, (0.42, -2.75, 0.95), (0.42, -1.86, 0.26)), f=28), [zp(pos=KU, cap=40, z=TZ, expr="triste")], props=[tel(VOU)])
PL(18, 5, CZ, INT, CKC((0, (0.55, -2.9, 0.62), (0.69, -2.0, 0.32)), (1, (0.62, -2.66, 0.5), (0.7, -2.0, 0.32)), f=28), [zp(pos=KU, cap=200, z=TZ, expr=[[0, "triste"], [0.5, "pleure"]], tete=[-8, 0, 0]), lou(echelle=E3, pos=KEY('y'), cap=195, z=TZ, expr="inquiet", tete=[-8, 0, 16])], props=[tel(VOU, allume=[["i", 0.35, 9, "#e0322b"]])], mini=0.02)

# ================= 19 « J'ai dit : « Mais qui t'a laissée en vu, toi ? » Elle a montré l'écran. Le groupe de la classe. »
scene(19, "en", ("Elle", 0), ("Le", 0))
AX = (KU[0] + KEY('y')[0]) / 2 - 0.004; duoz = lambda dl, dz: [lou(**dict(dict(echelle=E3, pos=KEY('y'), cap=190, z=TZ), **dl)), zp(**dict(dict(pos=[KU[0] + 0.004, KU[1]], cap=170, z=TZ), **dz))]
PL(19, 0, CZ, INT, mc(AX, KO[1], 180, E3, d=4.4, az=-10, h=4.8, vh=3.0, f=28, z=TZ, d2=3.9), duoz(dict(parle=True, expr=[[0, "inquiet"], [0.5, "colere"]], bras={"Right Arm": K((0, [20, 0, 0]), (0.5, [74, 0, -30]))}, tete=[-6, 0, 24]), dict(expr="triste-bas", tete=[-10, 0, 0])), props=[tel(VOU)], mini=E3)
PL(19, 1, CZ, INT, mc(*KEY('y'), 180, E3, d=2.6, az=10, h=4.6, vh=3.9, f=30, z=TZ, d2=2.1), duoz(dict(parle=True, expr=[[0, "colere"], [0.5, "determine"]], bras=HANCHES, cap=185), dict(expr="triste")), props=[tel(VOU)], mini=E3)
PL(19, 2, CZ, INT, mc(*KI, 170, EZ, d=3.0, az=-12, h=4.6, vh=3.5, f=28, z=TZ, d2=2.6), [zp(pos=KI, cap=K((0, 170), (0.7, 120)), z=TZ, expr=[[0, "triste"], [0.5, "gene"]], bras={"Right Arm": K((0, [10, 0, 0]), (0.6, [100, 0, 0]))})], props=[tel(ZG)], mini=EZ)
# ils se retournent vers l'écran : le groupe
PL(19, 3, CZ, INT, CKC((0, (0.5, -3.05, 0.55), (0.62, -1.5, 0.45)), (1, (0.58, -3.05, 1.35), (0.61, -1.4, 0.28)), f=24), [lou(echelle=E3, pos=[0.5, -2.42], cap=-6, z=TZ, expr="curieux", tete=[6, 0, 0]), zp(pos=[0.66, -2.42], cap=10, z=TZ, expr="triste", bras={"Right Arm": [110, 0, 0]})], props=[tel(ZG)], mini=0.03)

# ================= 20 « « Samedi, c'est mon anniversaire. Qui vient ? » Vu par vingt-six personnes. »
scene(20, "Qui", "Vu")
G0 = dict(V_GRP, messages=[["moi", ANNIV]], px=104, px_vu=112)
PL(20, 0, CZ, INT, CKC((0, (0.63, -2.6, 1.5), (0.63, -1.44, 0.25)), (1, (0.64, -2.32, 1.4), (0.64, -1.41, 0.25)), f=28), [], props=[tel(G0)])
PL(20, 1, CZ, INT, mc(0.6, -1.35, 180, EZ, d=3.2, az=8, h=4.6, vh=3.7, f=28, z=TZ - 0.018, d2=2.7), [zp(pos=[0.6, -1.35], cap=180, z=TZ - 0.018, expr=[[0, "espoir"], [0.5, "timide"]], bras={"Left Arm": [30, 0, -20], "Right Arm": [30, 0, 20]})], props=[tel(G0)], mini=EZ)
PL(20, 2, CZ, INT, CKC((0, (0.74, -2.3, 1.5), (0.74, -1.5, 0.25)), (0.4, (0.74, -2.12, 1.25), (0.74, -1.52, 0.25)), (1, (0.75, -2.08, 1.2), (0.75, -1.52, 0.25)), f=28), [], props=[tel([[0, G0], [0.06, dict(G0, vu="Vu par 26")]])])

# ================= 21 « Dans les vingt-six, il y avait moi. »
scene(21, ("il", 0))
VL = dict(V_GRP, liste=CLASSE27, vu="Vu par 26")
PL(21, 0, CZ, INT, CKC((0, (0.6, -2.3, 1.9), (0.6, -1.5, 0.25)), (1, (0.6, -1.9, 1.7), (0.6, -1.3, 0.25)), f=28), [], props=[tel(VL)])
PL(21, 1, CZ, INT, CKC((0, (0.7, -1.9, 0.95), (0.7, -1.44, 0.25)), (1, (0.7, -1.78, 0.82), (0.7, -1.415, 0.25)), f=28), [], props=[tel([[0, VL], [0.45, dict(VL, entoure="Lou")]])])

# ================= 22 « J'avais lu. Je m'étais dit : quelqu'un d'autre va répondre. On s'était tous dit ça. »
scene(22, ("Je", 0), "quelqu'un", "On")
PL(22, 0, CZ, INT, mc(0.5, -2.36, 180, E3, d=2.6, az=6, h=4.6, vh=3.9, f=30, z=TZ, d2=2.0), [lou(echelle=E3, pos=[0.5, -2.36], cap=180, z=TZ, expr=[[0, "choc"], [0.5, "gene"]], cligne=False)], props=[tel(ZG)], mini=E3)
PL(22, 1, GR, NU, CS((1.6, 0.2, 5.9), (LX8 + 0.5, LY8, 4.7), (1.0, 0.8, 5.8), f=28), [lit(expr=[[0, "curieux-bas"], [0.6, "gene"]])], props=[LUM8])
C88 = CS((1.5, 0.2, 5.7), (LX8 + 0.5, LY8, 4.9), (1.1, 0.6, 5.6), f=28)
PL(22, 2, GR, NU, C88, [lit(expr=[[0, "gene"], [0.4, "soupir"]], tete=[4, 0, 12], bras={"Right Arm": K((0, [66, 0, 30]), (0.6, [16, 0, 0])), "Left Arm": [16, 26, 0]})], props=[LUM8, dit(C88, "Un autre va répondre…", 0.08, sy=0.84, D=4.6, larg=0.86, px=86)])
# 89 : et tous les autres, pareil
def range_tel(p, x, y, cap, e, f0, **k): return p(pos=st(x, y), cap=cap, main_d="telephone", tete=K((0, [-18, 0, 0]), (f0, [-18, 0, 0]), (min(1, f0 + 0.25), [4, 0, 0])), expr=e, bras={"Right Arm": K((0, [66, 0, 30]), (f0, [66, 0, 30]), (min(1, f0 + 0.25), [6, 0, 0])), "Left Arm": [14, 20, 0]}, **k)
PL(22, 3, PLACE, J, cam(0.0, -13.0, 180, d=6.6, az=6, h=6.4, vh=3.4, f=26, fs=0, d2=5.8), [range_tel(ben, -1.5, -12.4, 190, "gene", 0.1), range_tel(dex, 1.5, -12.4, 170, "soupir", 0.2), range_tel(lea, -0.6, -13.4, 185, "gene", 0.15), range_tel(tom, 0.65, -13.4, 175, "siffle", 0.25), range_tel(malo, 0.0, -11.2, 180, "gene", 0.1)], props=[FONT])

# ================= 23 « Ma phrase méchante, je l'ai avalée. J'ai sauté sur le i avec elle. « Oui. » »
scene(23, "je", ("J'ai", 0), "sur", ("Oui", 0))
C91 = mc(0.5, -2.36, 180, E3, d=2.9, az=-8, h=4.6, vh=3.8, f=29, z=TZ, d2=2.6)
PL(23, 0, CZ, INT, C91, [lou(echelle=E3, pos=[0.5, -2.36], cap=180, z=TZ, expr=[[0, "gene"], [0.6, "triste"]])], props=[tel(VOU), dim(C91, "MERCI POUR RIEN !", 0.0, larg=0.86, px=92)], mini=E3)
PL(23, 1, CZ, INT, mc(0.5, -2.36, 180, E3, d=2.5, az=8, h=4.6, vh=3.8, f=30, z=TZ, d2=2.1), [lou(echelle=E3, pos=[0.5, -2.36], cap=180, z=TZ, expr=[[0, "gene"], [0.35, "beant"], [0.6, "timide"]], tete=K((0, [0, 0, 0]), (0.5, [16, 0, 0]), (1, [-8, 0, 0])), bras={"Right Arm": K((0, [20, 0, 0]), (0.4, [128, 0, 40]), (0.8, [70, 0, 40]))})], props=[tel(VOU)], mini=E3)
def vole8(p0, p1, h): return dict(pos={"cles": [[0, p0], [0.15, p0], [0.8, p1], [1, p1]]}, glisse=True, z=K((0, TZ), (0.15, TZ), (0.48, TZ + h), (0.8, TZ), (1, TZ)), bras=JOIE)
IL, IZ = [KI[0] - 0.036, KI[1] + 0.012], [KI[0] + 0.042, KI[1] - 0.02]
PL(23, 2, CZ, INT, CKC((0, (0.7, -2.95, 0.5), (0.8, -1.95, 0.38)), (1, (0.72, -2.8, 0.5), (0.8, -1.95, 0.38)), f=26), [lou(echelle=E3, cap=180, expr="determine", **vole8(KEY('t'), KEY('u'), 0.1)), zp(cap=180, expr="joie", **vole8(KEY('p'), KEY('o'), 0.1))], props=[tel(VOU, allume=[["i", 0.0, 9, "#e0322b"]])], mini=0.022)
f94 = 0.55
PL(23, 3, CZ, INT, CKC((0, (0.74, -2.72, 0.62), (0.81, -1.95, 0.36)), (1, (0.77, -2.55, 0.5), (0.815, -1.98, 0.32)), f=28), [lou(echelle=E3, pos=IL, cap=180, z=K((0, TZ + 0.11), (f94, TZ), (1, TZ)), expr=[[0, "concentre"], [f94, "joie"]], bras=JOIE), zp(pos=IZ, cap=180, z=K((0, TZ + 0.11), (f94, TZ), (1, TZ)), expr=[[0, "concentre"], [f94, "joie"]], bras=JOIE)], props=[tel([[0, VOU], [f94, dict(VOU, saisie="Oui")]], allume=[["i", 0.0, f94, "#e0322b"], ["i", f94, 9]]), gp(KI[0], KI[1], TZ, 0.02, f94, 16, 0.8)], mini=0.022, secousse=[f94, 0.012])
VOUI = dict(V_LOU, messages=[["Lou", LOU_MSG], ["moi", "Oui."]], px=100)
PL(23, 4, CZ, INT, CKC((0, (0.64, -2.6, 1.55), (0.63, -1.56, 0.25)), (1, (0.655, -2.38, 1.42), (0.655, -1.52, 0.25)), f=28), [], props=[tel(VOUI)])

# ================= 24 « Et j'ai regrandi d'un coup. »
scene(24)
f95 = fr(BORNES[24][0], T(24, "regrandi"))
PL(24, 0, CZ, INT, CKC((0, (0.12, -3.5, 0.34), (0.03, -2.9, 0.22)), (f95 - 0.03, (0.14, -3.6, 0.4), (0.03, -2.9, 0.24)), (min(0.9, f95 + 0.17), (1.2, -11.8, 4.4), (-0.2, -2.6, 3.6)), (1, (1.2, -11.9, 4.4), (-0.2, -2.6, 3.6)), f=26), [lp(E3, pos=[0.0, -2.9], cap=182, rebond=[f95, E3, 1.0], expr=[[0, "ebloui"], [f95, "beant_rire"], [0.85, "joie"]], bras=JOIE, cligne=False)], props=[tel(VOUI), gp(0.0, -2.9, 0.2, 0.1, f95, 18, 0.7), eclat([1.6, -4.0, 5.4], f95 + 0.1, 1.0), eclat([-1.9, -4.0, 4.2], f95 + 0.14, 0.8)])

# ================= 25 « Zoé, elle, tenait sur mon pouce. Alors j'ai écrit au groupe : « Moi, je viens. Et vous ? » »
scene(25, ("tenait", 0), "Alors", "Moi", ("Et", 0))
LP = [0.0, 0.0]; HP = [1.15, -2.7, 3.5]; TP = HP[2] + 0.80 * 1.55
POUCE = {"type": "main_pouce", "pos": HP, "cap": 0, "taille": 0.8}
zpo = lambda **k: zoe(**dict(dict(echelle=0.075, pos=[HP[0] + 0.1, HP[1] + 0.04], cap=180, z=TP - 0.01), **k))
PL(25, 0, CZ, INT, CS((0.7, -8.8, 5.2), (0.55, 0.0, 4.4), (0.8, -7.8, 5.2), f=28), [lou(pos=LP, cap=180, expr=[[0, "curieux-bas"], [0.5, "sourire"]], tete=[-8, 0, 0], bras={"Left Arm": [10, 0, 0], "Right Arm": [10, 0, 0]}), zpo(expr="timide")], props=[POUCE])
PL(25, 1, CZ, INT, CS((1.3, -5.2, 5.1), (1.1, -2.6, 4.85), (1.28, -4.7, 5.1), f=29), [zpo(expr=[[0, "timide"], [0.5, "sourire"]], bras={"Right Arm": salue(3)}), lou(pos=LP, cap=180, expr="sourire", tete=[-8, 0, 0])], props=[POUCE], mini=0.2)
EPA = dict(echelle=0.12, pos=[0.05, -0.15], z=6.02, cap=180)     # Zoé debout sur la tête de Lou
C98 = CS((0.1, -9.2, 5.6), (0.1, 0.0, 4.0), (0.15, -8.2, 5.5), f=28)
PL(25, 2, CZ, INT, C98, [lou(pos=LP, cap=180, main_d="telephone", bras=tape(4), tete=[-5, 0, 0], expr="determine"), zoe(expr="curieux", **EPA)])
VG = dict(V_GRP, titre="Classe de CM2", groupe=True, messages=[["Zoé", ANNIV]], px=88, px_vu=104); VGM = dict(VG, messages=[["Zoé", ANNIV], ["moi", "Moi, je viens."]]); VGV = dict(VG, messages=[["Zoé", ANNIV], ["moi", "Moi, je viens."], ["moi", "Et vous ?"]])
ins = dict(pos=(0.0, -4.0, 3.6), debout=86, taille=1.5, couleur=ORANGE)
PL(25, 3, CZ, INT, CS((0.0, -8.2, 4.1), (0.0, -4.0, 3.65), (0.0, -7.7, 4.0), f=28), [], props=[tel(VGM, **ins)])
PL(25, 4, CZ, INT, CS((0.05, -7.9, 3.9), (0.05, -4.0, 3.5), (0.15, -7.2, 3.8), (0.15, -4.0, 3.45), f=28), [], props=[tel(VGV, **ins)])

# ================= 26 « Vu par trois. Vu par douze. Vu par vingt-cinq. Personne n'a répondu. Et le plafond s'est éloigné. »
scene(26, ("Vu", 1), ("Vu", 2), "Personne", ("Et", 0))
def vuc(n): return dict(VGV, vu=f"Vu par {n}")
CV = lambda a, b: CS((0.25, a, 3.7), (0.3, -4.0, 3.25), (0.3, b, 3.6), (0.3, -4.0, 3.2), f=28)
PL(26, 0, CZ, INT, CV(-7.4, -7.0), [], props=[tel([[0, VGV], [0.12, vuc(3)]], **ins)])
C102 = CS((0.1, -8.8, 5.6), (0.1, 0.0, 4.0), (0.12, -7.8, 5.5), f=28)
PL(26, 1, CZ, INT, C102, [lou(pos=LP, cap=180, main_d="telephone", bras=TELEPH, tete=[-5, 0, 0], expr=[[0, "espoir"], [0.5, "inquiet"]]), zoe(expr="inquiet", **EPA)], props=[etiq(C102, "VU PAR 12", 0.05, px=120, k=0.62, sy=-0.42)])
PL(26, 2, CZ, INT, CV(-6.6, -5.7), [], props=[tel([[0, vuc(12)], [0.15, vuc(25)]], **ins)])
PL(26, 3, CZ, INT, CS((0.0, -8.0, 5.7), (0.05, 0.0, 4.2), (0.05, -7.0, 5.7), f=29), [lou(pos=LP, cap=180, tete=K((0, [0, 0, 0]), (0.5, [14, 0, 0])), expr=[[0, "triste"], [0.5, "surpris-h"]]), zoe(expr=[[0, "triste"], [0.5, "peur"]], **EPA)])
# 105 : le plafond s'éloigne
PL(26, 4, CZ, INT, CKC((0, (0.5, -5.6, 2.3), (0.0, 1.2, 6.6)), (0.3, (0.5, -5.6, 2.2), (0.0, 1.2, 6.6)), (0.85, (0.2, -3.2, 0.42), (0.0, 1.8, 3.4)), (1, (0.2, -3.25, 0.4), (0.0, 1.8, 3.5)), f=20), [lou(au_sol=True, pos=[0.0, -1.2], cap=-6, echelle=K((0, 1.0), (0.25, 1.0), (0.45, 0.45), (0.55, 0.45), (0.8, 0.09), (1, 0.085)), expr="beant", tete=[30, 0, 0], bras=PEUR)])

# ================= 27 « Et là, tout en bas de l'écran : « Tom est en train d'écrire… » »
scene(27, "tout", ("Tom", 0))
TB = 0.17 + 0.075 + 0.009; BASY = TEL[1] - HE / 2
def vt(n): return dict(vuc(25), ecrit=n)
DOTS = lambda ab: [[round(i * 0.22 / (ab[1] - ab[0]), 3), vt(i % 3)] for i in range(int((ab[1] - ab[0]) / 0.22) + 1)]
TO = dict(couleur=ORANGE)
l2, z2 = [0.49, BASY - 0.32], [0.575, BASY - 0.34]
PL(27, 0, CZ, INT, mc(0.539, BASY - 0.33, 180, E3, d=4.2, az=-6, h=4.4, vh=2.2, f=28, z=0.14, d2=3.8), [lp(E3, pos=l2, cap=K((0, 188), (0.55, 188), (0.95, 330)), expr=[[0, "triste"], [0.5, "surpris"]], tete=[0, 0, 10]), zoe(echelle=EZ, au_sol=True, pos=z2, cap=172, expr="triste", tete=[-8, 0, 0])], props=[tel(vuc(25), **TO)], mini=E3)
PL(27, 1, CZ, INT, CKC((0, (0.56, BASY - 1.05, 0.62), (0.58, BASY + 0.4, 0.2)), (1, (0.57, BASY - 0.95, 0.74), (0.59, BASY + 0.3, 0.2)), f=24), [lp(E3, pos=l2, cap=-14, expr="surpris", tete=[4, 0, 0]), zoe(echelle=EZ, au_sol=True, pos=z2, cap=8, expr="surpris")], props=[tel(DOTS(BORNES[27][1]), **TO)], mini=0.03)
PL(27, 2, CZ, INT, CKC((0, (0.62, BASY - 1.05, 1.36), (0.62, BASY + 0.06, 0.25)), (1, (0.63, BASY - 0.95, 1.27), (0.63, BASY + 0.05, 0.25)), f=28), [lou(echelle=E3, pos=[0.46, BASY + 0.34], cap=170, z=TB, expr="espoir"), zp(pos=[0.55, BASY + 0.36], cap=185, z=TB, expr="espoir")], props=[tel(DOTS(BORNES[27][2]), **TO)])

def SO(i, frac, son, niveau=-27, ton=0):
    d = dict(plan=i, frac=frac, son=son, niveau=niveau); av = {"bulle": 0.12, "bulle2": 0.05}.get(son)   # ces deux sons ont leur sommet après le début
    if ton: d["ton"] = ton
    if av: d["avance"] = av
    return d
# motif de l'épisode : « bloop » grave = on rétrécit, « rebond » + « scintille2 » = on regrandit, « tinte2 » = message, « etiquette » grave = « Vu »
SONS = [SO(0, 0.36, "bong", -25.5, -6), SO(1, 0.05, "etiquette", -27, -3), SO(2, f2, "bloop", -26.5, -3), SO(3, 0.2, "bulle2", -29), SO(3, 0.52, "bulle2", -28.5, -2), SO(3, 0.82, "bulle2", -28, -4), SO(4, 0.3, "oups2", -28.5),
        SO(5, 0.1, "rebond", -28.5, 3), SO(7, 0.1, "oh", -28.5), SO(9, 0.02, "bulle", -28.5, 2), SO(9, 0.38, "bulle", -28.5, 4), SO(10, 0.3, "coeur2", -28.5), SO(11, 0.3, "question2", -29.5), SO(12, 0.15, "bulle", -28, -3),
        SO(13, 0.4, "tinte2", -29.5), SO(14, 0.4, "clin2", -28), SO(15, 0.0, "clac", -29), SO(15, 0.36, "clac", -29, 1), SO(15, 0.7, "clac", -29, 2), SO(16, 0.4, "oups2", -29, 3), SO(17, 0.35, "souffle3", -30),
        SO(18, 0.48, "tinte2", -27.5), SO(19, f19, "rebond", -26, -2), SO(19, min(0.95, f19 + 0.1), "scintille2", -28.5), SO(20, 0.15, "question2", -29.5, -2), SO(21, 0.5, "froisse", -27.5),
        SO(22, 0.05, "lueur_douce", -30), SO(23, 0.5, "coeur2", -29.5), SO(24, 0.06, "tinte2", -28.5), SO(25, 0.05, "etiquette", -27, -4), SO(26, f26, "bloop", -27, -3),
        SO(27, 0.05, "etiquette", -28.5), SO(28, 0.02, "etiquette", -28, 2), SO(29, 0.1, "bloop", -28, 2), SO(30, 0.45, "oh", -29), SO(31, 0.4, "clac", -27, -2), SO(33, 0.02, "etiquette", -28, 1), SO(34, 0.64, "souffle4", -28.5), SO(35, 0.2, "question2", -29, -5), SO(36, 0.38, "oups2", -28), SO(37, 0.35, "rebond", -28, -4),
        SO(38, 0.02, "etiquette", -28, 2), SO(39, 0.02, "bloop", -28, -1), SO(40, 0.3, "souffle3", -28, -4), SO(41, 0.4, "bong", -25, -6), SO(43, 0.3, "souffle4", -30), SO(44, 0.35, "clin2", -27.5), SO(45, 0.06, "bulle", -28, -3),
        SO(46, 0.1, "clac", -26), SO(47, 0.35, "rires", -29.5), SO(48, 0.3, "souffle4", -29.5, 2), SO(49, 0.3, "tinte2", -28.5, 3), SO(50, 0.05, "etiquette", -28, 3), SO(51, 0.3, "sifflote", -29.5), SO(53, 0.3, "question2", -29.5),
        SO(54, 0.03, "etiquette", -28, 4), SO(55, 0.4, "bloop", -26.5, -1), SO(56, 0.1, "souffle3", -28), SO(56, 0.74, "rebond", -28, 4), SO(58, 0.6, "souffle4", -29), SO(60, 0.35, "bulle", -28, -4),
        SO(62, 0.4, "question2", -30, -3), SO(63, 0.3, "lueur_douce", -29), SO(64, 0.3, "rebond", -29.5, 5), SO(65, 0.1, "rebond", -29, 6), SO(65, 0.55, "rebond", -29, 6), SO(66, 0.1, "lueur2", -27.5), SO(67, 0.45, "oh", -29.5),
        SO(68, 0.75, "clac", -28.5, 3), SO(69, 0.5, "rebond", -29.5, 6), SO(70, 0.2, "clac", -28.5, 4), SO(71, 0.02, "etiquette", -28.5, -3), SO(73, 0.35, "clignote2", -29.5), SO(75, 0.4, "clin2", -28.5, -3), SO(77, 0.35, "souffle3", -29.5),
        SO(78, 0.05, "tinte2", -28.5), SO(80, 0.06, "etiquette", -26.5, -4), SO(82, 0.45, "bong", -26.5, -3), SO(85, 0.08, "bulle2", -28.5, -3), SO(86, 0.4, "froisse", -30), SO(87, 0.5, "souffle4", -29, -3),
        SO(89, 0.2, "rebond", -28.5, 4), SO(90, f94, "clac", -25.5, 2), SO(91, 0.05, "tinte2", -26.5, 2), SO(92, f95, "rebond", -25.5, -3), SO(92, min(0.95, f95 + 0.1), "scintille2", -27),
        SO(94, 0.3, "coeur2", -28.5), SO(96, 0.05, "tinte2", -28.5), SO(97, 0.05, "tinte2", -28.5, 2), SO(98, 0.12, "etiquette", -28), SO(99, 0.05, "etiquette", -27.5, -2), SO(100, 0.15, "etiquette", -26.5, -4), SO(102, 0.28, "bloop", -26, -4), SO(102, 0.6, "bloop", -26, -6),
        SO(103, 0.55, "question2", -29.5), SO(104, 0.1, "lueur2", -28.5), SO(105, 0.1, "clignote2", -28), SO(105, 0.62, "clignote2", -28, 2)]
TRANSITIONS = [dict(scene=s_, son="souffle3" if k % 2 == 0 else "souffle4", niveau=-30) for k, s_ in enumerate((3, 5, 8, 10, 13, 16, 20, 25))]
if __name__ == '__main__':
    json.dump({"plans": plans, "sons": SONS, "ambiances": [], "transitions": TRANSITIONS, "soustitres": {"y": 0.56, "taille": 132}, "motsCles": []}, open(out, 'w'), ensure_ascii=False)
    d = sorted(p['poids'] for p in plans); print(len(plans), 'plans, médiane', round(d[len(d) // 2], 2), 's, min', round(d[0], 2), 'max', round(d[-1], 2), {l: sum(p['lieu'] == l for p in plans) for l in {p['lieu'] for p in plans}})
