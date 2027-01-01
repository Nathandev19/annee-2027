# Épisode 9 « Sur ton front » : découpage Roblox (une centaine de plans pour 1 min 46).
# Règle de l'épisode : le premier janvier, ta vraie résolution se colle sur ton front ; tout le monde la lit, sauf toi ; celui qui te la lit l'attrape.
# Le papier de Lou est BLANC à l'image, du début à la fin : le spectateur ne le lit pas non plus. Celui de Zoé est sous son bonnet jusqu'à la scène 21.
# Mise en scène : première image = une pluie de papiers sur la Grand-Rue ; un événement par plan ; textes des papiers au-dessus de la bande des sous-titres (52 à 60 %).
#   python3 ep9-roblox.py PLAN_SORTIE.json
# Unités : la place et la rue en mètres (st) ; maison_lou, boulangerie, pont, salon et grenier en studs.
import json, sys, math, os
ICI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(ICI, 'ep8-roblox.py'), encoding='utf-8').read().split('\n# ================= 0 ')[0].replace('ep8-minutage.json', 'ep9-minutage.json'))   # outils de l'ép. 8
BOUL, SOIR, NUITP = "boulangerie", "soir_bleu", "pont_nuit"

# ---------------------------------------------------------------- distribution : chacun son papier
PET, BONJ = "ARRÊTER|DE PÉTER|EN CLASSE", "DIRE|BONJOUR"; AIME = "LUI DIRE|QUE JE|L'AIME"; COPAIN = "AVOIR|UN COPAIN"; PERC = "RENDRE LA|PERCEUSE"; SIESTE = "FAIRE LA SIESTE|SANS ME FAIRE|PRENDRE"; COURIR = "ARRÊTER|DE COURIR"
def avec(f, texte):
    def g(**k):
        d = f(**dict(dict(front=texte), **k))
        if d["front"] is None: d.pop("front")
        return d
    return g
lou = avec(lou, ""); tom = avec(tom, COPAIN); lea = avec(lea, "LÂCHER|MON|TÉLÉPHONE"); ben = avec(ben, BONJ); dex = avec(dex, PET); mamie = avec(mamie, "TRICHER|MOINS")
def maman(**k): return dict(dict(id="maman", avatar="mom", echelle=1.2, front="LÂCHER|LE CAFÉ", tenue=dict(chaussures="#7a2f22", mains=False)), **k)
def facteur(**k): return dict(dict(id="facteur", avatar="principal", echelle=1.2, front="NE PLUS LIRE|LES CARTES|POSTALES", coiffe="facteur", cartable="#f2b90f", tenue=dict(veste="#2456a8", capuche=False, poche=False, bandes=True, col="#f2b90f", pantalon="#22345a", chaussures="#2b2b33")), **k)
maire = avec(maire, SIESTE); sport = avec(sport, COURIR); mere = avec(mere, "CRIER|MOINS FORT"); livreur = avec(livreur, "ARRIVER|À L'HEURE")
def voisin(**k): return monsieur(**dict(dict(front=PERC), **k))
def boulangere(**k): return dict(dict(id="boulangere", avatar="nora", echelle=1.18, front="VENDRE|PLUS CHER", coiffe="toque", tenue=dict(veste="#ffffff", capuche=False, poche=False, bandes=False, boutons=True, col="#8fc4d8", pantalon="#3b4658", chaussures="#ffffff")), **k)
def pap(n, texte, veste, chap):
    def g(**k): return dict(dict(id=f"papi{n}", avatar="teacher", echelle=0.84, front=texte, front_y=1.22, chapeau=chap, tenue=dict(veste=veste, capuche=False, poche=False, bandes=False, boutons=True, col="#f1ede4", pantalon="#5a4634", chaussures="#6b3f26", semelle="#4a2d1c")), **k)
    return g
papi1, papi2, papi3 = pap(1, "MARCHER|PLUS", "#57a773", "feutre#7a5a3a"), pap(2, "GAGNER|UNE FOIS", "#c8553d", "beret#22345a"), pap(3, "DORMIR|MOINS", "#34507f", "feutre#4a4f5c")
BONNET = "bonnet#8a4fd8"
def zoeb(**k): return zoe(**dict(dict(chapeau=BONNET), **k))

# ---------------------------------------------------------------- outils
def nuee(x, y, dims, n=40, **k): return dict({"type": "nuee", "pos": [x * M, y * M, 0.3], "dims": list(dims), "n": n}, **k)
def neige(x, y, dims=(16, 16, 12), n=70, **k): return dict({"type": "nuee", "genre": "neige", "pos": [x, y, 0.2], "dims": list(dims), "n": n, "vitesse": 1.7, "taille": 0.7}, **k)
def lum(x, y, z, e=900, c="#ffcf96", r=0.8): return {"type": "lumiere", "pos": [x, y, z], "energie": e, "couleur": c, "rayon": r, "sans_ombre": True}
def eau(pos, ap, n=34, force=1.1): return {"type": "gerbe", "pos": list(pos), "couleur": "#bfe6f7", "n": n, "force": force, "apparait": ap}
def TK(s, k, mot, n=0): return fr(BORNES[s][k], T(s, mot, n))   # instant d'un mot dans le plan k de la scène s
LEVE_R = {"Right Arm": [150, 0, 8]}; TIRE_F = {"Left Arm": [160, 0, -26], "Right Arm": [160, 0, 26]}
def SERRE(n=3): return K(*[(k / (2 * n), [58 + (22 if k % 2 else 0), 0, 6]) for k in range(2 * n + 1)])

# ================= 0 « Dans cette ville, le premier janvier, ta vraie résolution se colle sur ton front. »
scene(0, "ta", "se")
# 0 : pluie de papiers sur la Grand-Rue, tout le monde a le nez en l'air
PL(0, 0, PLACE, MATIN, CK((0, (0.4, -52.6, 2.4), (0.0, -46.0, 5.2)), (1, (0.7, -52.0, 3.6), (0.0, -46.0, 4.4)), f=23),
   [ben(pos=st(-0.85, -47.2), cap=190, front=BONJ, front_vient=0.86, expr=[[0, "curieux-h"], [0.86, "choc"]], tete=[22, 0, 0]), lea(pos=st(1.15, -46.6), cap=165, front_vient=0.6, expr=[[0, "ebloui"], [0.6, "surpris-h"]], tete=[26, 0, 0], bras=LEVE_R),
    livreur(pos=st(0.15, -43.4), cap=180, front_vient=0.35, expr=[[0, "surpris-h"], [0.35, "choc"]], tete=[24, 0, 0]), mere(pos=st(-1.9, -42.6), cap=170, front_vient=0.75, expr="curieux-h", tete=[24, 0, 0]), marche(voisin, 1.9, -40.0, "inquiet", d=-1.4, court=True, front_vient=0.5, bras=PEUR)],
   props=[nuee(0.0, -46.0, (17, 26, 20), 90, vitesse=4.2)])
# 1 : un papier poursuit Dex
PL(0, 1, PLACE, MATIN, C((0.8, -50.6, 3.6), (0.1, -45.6, 3.9), (0.6, -51.4, 3.6), (0.0, -46.6, 3.9), f=25), [dex(pos=va(0.0, -44.6, -0.1, -46.6), lineaire=True, court=True, front=None, expr="peur"), ben(pos=st(1.5, -42.0), cap=170, expr="rire")],
   props=[{"type": "papier", "texte": PET, "pos": [0, 0, 0], "taille": 1.0, "trajet": {"cles": [[0, [2.6, -148.4, 8.6]], [0.5, [-1.9, -151.6, 7.6]], [1, [1.0, -155.6, 6.9]]]}, "tourne": K((0, [30, 20, 200]), (0.5, [-20, -30, 160]), (1, [20, 10, 190]))}, nuee(0.0, -42.0, (17, 20, 18), 40, vitesse=4.2)])
# 2 : et paf
f2 = TK(0, 2, "colle") + 0.08
PL(0, 2, PLACE, MATIN, cam(-0.1, -46.6, 180, d=3.0, az=-6, h=4.9, vh=4.2, f=29, fs=0, d2=1.9), [dex(pos=st(-0.1, -46.6), cap=180, front_vient=f2, expr=[[0, "peur"], [f2, "choc"], [min(0.9, f2 + 0.3), "curieux-h"]], tete=K((0, [0, 0, 0]), (f2, [0, 0, 0]), (f2 + 0.06, [20, 0, 0]), (min(0.95, f2 + 0.3), [0, 0, 0])), cligne=False)], props=[eclat([1.7, -159.6, 6.2], f2, 0.8), nuee(0.0, -42.0, (17, 14, 18), 24, vitesse=4.2)])

# ================= 1 « Tout le monde peut la lire. Sauf toi. »
scene(1, "Sauf")
PL(1, 0, PLACE, J, C((0.4, -52.4, 5.0), (0.0, -46.6, 4.3), (0.3, -51.6, 5.0), f=26), [dex(pos=st(0.0, -46.8), cap=180, expr=[[0, "inquiet-g"], [0.5, "gene-d"]]), lea(pos=st(-1.35, -45.6), cap=-140, expr="rire", bras=POINTE, saut=[0.2, 2.4]), ben(pos=st(1.3, -45.5), cap=140, expr="rire", bras={"Left Arm": [84, 0, 0]}, saut=[0.2, 2.1])])
PL(1, 1, PLACE, J, cam(0.0, -46.8, 180, d=2.5, az=8, h=4.7, vh=4.1, f=30, fs=0, d2=2.1), [dex(pos=st(0.0, -46.8), cap=180, expr=[[0, "curieux-h"], [0.6, "surpris-h"]], tete=K((0, [18, 0, -12]), (0.5, [18, 0, 14]), (1, [22, 0, 0])))])

# ================= 2 « Moi, c'est Lou, dix ans. Et ce matin, maman a lu la mienne. Elle a lâché son bol. »
scene(2, "Et", "a", "Elle")
C5 = CS((0.5, -12.6, 4.6), (0.0, -2.4, 4.1), (0.4, -11.2, 4.7), f=27)
PL(2, 0, SAL, IJ, C5, [lou(pos={"cles": [[0, [2.0, -1.8]], [0.4, [0.0, -2.4]], [1, [0.0, -2.4]]]}, cap=K((0, 90), (0.4, 178), (1, 180)), court=True, expr=[[0, "joie"], [0.5, "sourire"]], bras=[[0, {}], [0.4, JOIE], [0.8, {}]])], props=[etiq(C5, "LOU, 10 ANS", 0.3, px=100, k=0.62, sy=0.84)])
MX, LX2 = -2.0, 1.95
PL(2, 1, SAL, IJ, CS((0.2, -16.0, 5.6), (0.0, -2.0, 4.6), (0.15, -14.8, 5.6), f=26), [maman(pos=[MX, -2.0], cap=-140, main_d="bol", bras={"Right Arm": [78, 0, 8]}, expr=[[0, "sourire"], [0.6, "curieux"]], tete=[-6, 0, 0]), lou(pos=[LX2, -2.6], cap=145, expr=[[0, "sourire"], [0.6, "curieux"]], saut=[0.12, 2.0])])
PL(2, 2, SAL, IJ, CS((0.6, -12.0, 6.0), (-1.6, -2.0, 5.3), (0.3, -10.8, 6.0), (-1.55, -2.0, 5.3), f=28), [maman(pos=[MX, -2.0], cap=-150, main_d="bol", bras={"Right Arm": [78, 0, 8]}, penche=K((0, 0), (0.5, 9)), expr=[[0, "curieux"], [0.55, "choc"]], cligne=False)])
f8 = min(0.6, TK(2, 3, "bol"))
PL(2, 3, SAL, IJ, CS((0.1, -16.2, 4.8), (0.0, -2.6, 4.1), (0.1, -15.4, 4.4), f=26), [maman(pos=[MX, -2.0], cap=-150, bras={"Left Arm": [56, 0, -40], "Right Arm": [56, 0, 40]}, expr="beant"), lou(pos=[LX2, -2.6], cap=155, expr=[[0, "sourire"], [f8, "peur"]])],
   props=[{"type": "bol_pose", "pos": [-0.2, -3.6, 4.0], "taille": 1.15, "trajet": K((0, [-0.5, -3.4, 4.3]), (f8, [-0.2, -4.0, 0.5]), (1, [-0.2, -4.0, 0.5])), "tourne": K((0, [0, 0, 0]), (f8, [100, 30, 0]), (1, [100, 30, 0]))}, {"type": "gerbe", "pos": [-0.2, -4.0, 0.4], "couleur": "#4a2a14", "n": 60, "force": 1.5, "apparait": f8, "echelle": 0.42}, eclat([-0.2, -5.0, 1.2], f8, 1.1)])

# ================= 3 « Le maire avait promis de travailler plus. Sur son front : « Faire la sieste sans me faire prendre. » »
scene(3, "Sur", "Faire", "sans")
C9 = cam(0.0, -9.6, 180, d=5.0, az=8, h=4.4, vh=5.0, f=26, fs=0, d2=4.5)
PL(3, 0, PLACE, J, C9, [maire(pos=st(0.0, -9.6), cap=180, front=None, parle=True, expr=[[0, "fier"], [0.5, "determine"]], bras={"Right Arm": K((0, [60, 0, 0]), (0.4, [160, 0, 0]), (0.7, [120, 0, 0]), (1, [160, 0, 0])), "Left Arm": HANCHES["Left Arm"]}), marche(lea, -1.7, -7.6, "sourire", d=-0.4, front=None), marche(ben, 1.7, -7.4, "sourire", d=-0.4, front=None)], props=[FONT, dit(C9, "Je vais travailler plus !", 0.3, sy=0.82, D=8.0, px=84, larg=0.84)])
PL(3, 1, PLACE, J, cam(0.0, -9.6, 180, d=3.6, az=-8, h=6.6, vh=6.2, f=28, fs=0, d2=3.2), [maire(pos=st(0.0, -9.6), cap=180, front_vient=0.45, expr=[[0, "fier"], [0.45, "choc"]], tete=K((0, [0, 0, 0]), (0.45, [0, 0, 0]), (0.55, [12, 0, 0]), (1, [0, 0, 0])))], props=[FONT, eclat([1.9, -9.9 * M, 8.6], 0.45, 0.9)])
PL(3, 2, PLACE, J, cam(0.0, -9.6, 180, d=3.0, az=6, h=6.9, vh=6.5, f=30, fs=0, d2=2.7), [maire(pos=st(0.0, -9.6), cap=180, expr=[[0, "gene"], [0.5, "endormi"]], cligne=False, tete=K((0, [0, 0, 0]), (0.6, [-4, 0, 6])))], props=[FONT])
f12 = TK(3, 3, "prendre")
PL(3, 3, PLACE, J, C((0.6, -15.6, 5.8), (0.0, -9.4, 5.2), (0.4, -15.0, 5.8), f=26), [maire(pos=st(0.0, -9.6), cap=180, expr=[[0, "endormi"], [f12, "choc"]], tete=K((0, [-14, 0, 14]), (f12, [-14, 0, 14]), (min(0.95, f12 + 0.12), [6, 0, 0])), penche=K((0, 5), (f12, 6), (min(0.95, f12 + 0.12), -4))), lea(pos=st(-1.2, -10.4), cap=-70, expr="malicieux", bras=CROISE), ben(pos=st(1.2, -10.3), cap=70, expr="rire", bras={"Left Arm": [84, 0, 0]})], props=[FONT])

# ================= 4 « Le prof de sport : « Arrêter de courir. » »
scene(4, "Arrêter")
PL(4, 0, PLACE, J, C((0.5, -46.4, 3.8), (0.0, -41.0, 4.7), (0.4, -48.2, 3.8), (0.0, -43.0, 4.7), f=26), [sport(pos=va(0.0, -41.0, 0.0, -43.4), lineaire=True, court=True, expr=[[0, "determine"], [0.6, "soupir"]]), dex(pos=va(-1.2, -39.4, -1.2, -41.6), lineaire=True, court=True, expr="joie"), ben(pos=va(1.25, -39.8, 1.25, -42.0), lineaire=True, court=True, expr="joie")])
PL(4, 1, PLACE, J, cam(0.0, -43.6, 180, d=3.2, az=-2, h=5.9, vh=5.2, f=29, fs=0, d2=2.8), [sport(pos=st(0.0, -43.6), cap=180, expr=[[0, "soupir"], [0.5, "gene"]], tete=[-4, 0, 6], penche=6, bras={"Left Arm": [24, 0, 0], "Right Arm": [24, 0, 0]}), marche(dex, -1.5, -41.0, "rire", d=-2.6, court=True)])

# ================= 5 « Et si tu ne la tiens pas avant minuit, tu la gardes. Mon voisin a la même depuis onze ans : « Rendre la perceuse. » »
scene(5, ("tu", 1), "Mon", "depuis", "Rendre")
C15 = cam(0.0, -46.0, 180, d=3.4, az=6, h=4.7, vh=4.0, f=28, fs=0, d2=3.0)
PL(5, 0, PLACE, NUITP, C15, [ben(pos=st(0.0, -46.0), cap=180, expr=[[0, "inquiet"], [0.5, "peur"]], bras=TIRE_F, tete=K((0, [0, 0, 10]), (0.3, [0, 0, -10]), (0.6, [0, 0, 10]), (1, [0, 0, -10])))], props=[heure(C15, "23:59", 0.05), lum(1.0, -164.0, 6.4, 1600)])
C16 = cam(0.0, -46.0, 180, d=3.0, az=-6, h=4.8, vh=4.1, f=28, fs=0, d2=2.6)
PL(5, 1, PLACE, NUITP, C16, [ben(pos=st(0.0, -46.0), cap=180, expr=[[0, "choc"], [0.4, "triste"]], bras={"Left Arm": [20, 0, 0], "Right Arm": [20, 0, 0]})], props=[heure(C16, "00:00", 0.0, fond="#d8382c"), lum(1.0, -164.0, 6.4, 1600)])
C17 = CC((3.6, -19.6, 5.8), (0.0, -3.0, 5.0), (3.0, -18.0, 5.8), f=26)
PL(5, 2, CHEZ, J, C17, [voisin(pos=[-1.3, -3.6], cap=180, expr=[[0, "sourire-g"], [0.5, "gene-d"]], bras={"Right Arm": [-34, 0, 10], "Left Arm": [-34, 0, -10]}), mere(pos=[2.5, -3.2], cap=150, expr="furieux", bras=CROISE)], porte=100)
PL(5, 3, CHEZ, J, CC((-1.6, -13.4, 6.6), (-0.4, -3.6, 5.6), (-1.4, -12.6, 6.6), f=29), [voisin(pos=[-0.4, -3.6], cap=180, expr="gene", cligne=False)], porte=100, props=[etiq(CC((-1.6, -13.4, 6.6), (-0.4, -3.6, 5.6), f=29), "11 ANS", 0.25, px=150, k=0.5, sy=0.84)])
f18 = 0.35
PL(5, 4, CHEZ, J, CC((0.7, -14.6, 6.0), (-0.3, -3.6, 5.2), (0.5, -13.6, 6.0), f=28), [voisin(pos=[-0.4, -3.6], cap=172, main_d="perceuse", expr=[[0, "gene"], [f18, "malicieux"], [0.75, "fier"]], bras={"Right Arm": K((0, [-20, 0, 0]), (f18, [92, 0, 34]), (0.45, [88, 0, 34]), (0.55, [94, 0, 34]), (0.65, [88, 0, 34]), (0.75, [94, 0, 34]), (1, [90, 0, 34])), "Left Arm": [10, 0, 0]})], porte=100)

# ================= 6 « Moi, je ne sais pas ce que j'ai. Dans le miroir, c'est blanc. Et personne ne te le dira. Celui qui te la lit, il l'attrape. »
scene(6, "Dans", "c'est", "Et", "Celui", "il")
PL(6, 0, GR, IJ, CS((0.6, -9.6, 5.0), (0.0, -1.0, 4.2), (0.5, -8.4, 5.0), f=28), [lou(pos=[0.0, -1.0], cap=180, expr=[[0, "curieux-h"], [0.6, "gene"]], tete=K((0, [18, 0, 0]), (0.6, [0, 0, 0])), bras={"Left Arm": K((0, [10, 0, 0]), (0.6, [50, 0, 44])), "Right Arm": K((0, [10, 0, 0]), (0.6, [50, 0, -44]))})], jour=True)
MIR = {"type": "miroir_pied", "pos": [0.9, 2.6, 0.12], "cap": 180}
def reflet(y=4.5, x=0.9): return {"type": "clone", "de": "lou", "pos": [x, y], "cap": 180}
PL(6, 1, GR, IJ, CS((-0.4, -12.0, 5.6), (0.2, 1.6, 4.0), (-0.2, -10.8, 5.6), f=26), [lou(pos=[-2.0, -1.2], cap=-32, expr=[[0, "curieux"]])], props=[MIR, reflet()], jour=True)
PL(6, 2, GR, IJ, CS((0.6, -4.8, 5.0), (0.9, 3.4, 4.7), (0.7, -3.8, 5.0), f=31), [lou(pos=[-9.0, -30.0], cap=0, expr="triste", tete=[0, 0, 0])], props=[MIR, reflet()], jour=True)
PL(6, 3, PLACE, J, cam(0.0, -46.0, 180, d=5.2, az=-6, h=4.8, vh=3.9, f=26, fs=0, d2=4.7), [lou(pos=st(0.0, -45.2), cap=180, expr=[[0, "espoir-g"], [0.5, "espoir-d"]], tete=K((0, [0, 0, 20]), (0.45, [0, 0, 20]), (0.6, [0, 0, -20]), (1, [0, 0, -20])), bras={"Left Arm": [50, 0, 44], "Right Arm": [50, 0, -44]}), lea(pos=st(-1.35, -46.3), cap=165, expr="gene-d", tete=[0, 0, -14]), dex(pos=st(1.35, -46.3), cap=195, expr="gene-g", tete=[0, 0, 14])])
C23 = cam(0.0, -40.0, 180, d=4.8, az=8, h=4.7, vh=3.9, f=26, fs=0, d2=4.4)
PL(6, 4, PLACE, J, C23, [ben(pos=st(-0.7, -40.0), cap=-140, front=None, parle=True, expr="rire", bras=POINTE), dex(pos=st(0.7, -40.0), cap=140, expr=[[0, "curieux"], [0.5, "gene"]])], props=[dit(C23, "Arrêter de péter en classe !", 0.1, sy=0.84, D=8.0, px=80, larg=0.86)])
PL(6, 5, PLACE, J, cam(-0.7, -40.0, 180, d=2.9, az=-6, h=4.8, vh=4.1, f=29, fs=0, d2=2.4), [ben(pos=st(-0.7, -40.0), cap=180, front=PET, front_vient=0.4, expr=[[0, "rire"], [0.4, "choc"]], tete=K((0, [0, 0, 0]), (0.4, [0, 0, 0]), (0.5, [18, 0, 0]), (1, [0, 0, 0])), cligne=False)], props=[eclat([-0.7 * M + 1.5, -40.4 * M, 6.2], 0.4, 0.8)])

# ================= 7 « Huit heures. Le facteur me lit. Il me serre la main. Longtemps. « Courage, petit. » »
scene(7, "Le", "Il", "Longtemps", "Courage")
FA, LO = [-1.5, -4.6], [1.6, -4.4]
def fac(**k): return facteur(**dict(dict(pos=FA, cap=-138), **k))
def lof(**k): return lou(**dict(dict(pos=LO, cap=146), **k))
C25 = CC((2.6, -21.6, 5.8), (0.0, -3.0, 4.8), (2.2, -20.0, 5.8), f=26)
PL(7, 0, CHEZ, MATIN, C25, [lou(pos=[[0.2, 2.4], [0.9, -1.6]], lineaire=True, cap=175, z=0.4, expr="sourire"), facteur(pos=[-2.7, -5.0], cap=-50, expr="sourire")], porte=K((0, 40), (0.4, 105), (1, 105)), props=[heure(C25, "08:00", 0.05), neige(0, -8)])
PL(7, 1, CHEZ, MATIN, CC((1.0, -14.2, 6.4), (-0.95, -4.6, 5.2), (0.6, -13.2, 6.4), f=29), [fac(cap=-150, expr=[[0, "sourire"], [0.35, "curieux-bas"], [0.7, "choc"]], penche=K((0, 0), (0.5, 8)), tete=[-6, 0, 0], cligne=False)], porte=105, props=[neige(0, -8)])
PL(7, 2, CHEZ, MATIN, CC((0.5, -17.6, 5.6), (0.1, -4.4, 4.7), (0.4, -16.4, 5.6), f=26), [fac(expr="triste", bras={"Right Arm": SERRE(2)}), lof(expr=[[0, "curieux"], [0.5, "gene"]], bras={"Right Arm": SERRE(2)})], porte=105, props=[neige(0, -8)])
C28 = CC((-0.4, -16.4, 5.6), (0.1, -4.4, 4.7), (-0.4, -15.4, 5.6), f=26)
PL(7, 3, CHEZ, MATIN, C28, [fac(expr="triste", bras={"Right Arm": SERRE(3)}, tete=[0, 0, 0]), lof(expr=[[0, "gene-g"], [0.5, "inquiet"]], bras={"Right Arm": SERRE(3)})], porte=105, props=[etiq(C28, "4 MINUTES", 0.05, px=100, k=0.6, sy=0.86), pig(1.6, -4.4, 6.05, 150, 1.0), neige(0, -8)])
C29 = CC((1.0, -12.6, 6.2), (-1.4, -4.6, 5.6), (0.7, -11.6, 6.2), f=29)
PL(7, 4, CHEZ, MATIN, C29, [fac(cap=-155, parle=True, expr=[[0, "triste"], [0.6, "pleure"]], bras={"Left Arm": [74, 0, -46]})], porte=105)

# ================= 8 « Neuf heures. La boulangère me lit. Elle m'offre un croissant. Elle n'a jamais rien offert à personne. »
scene(8, "La", "Elle", ("Elle", 1), "offert")
C30 = CC((3.4, -23.0, 6.0), (0.0, -2.0, 6.4), (2.8, -21.0, 6.0), f=24)
PL(8, 0, BOUL, MATIN, C30, [lou(pos=[[3.4, -9.0], [2.3, -6.6]], lineaire=True, expr="sourire"), boulangere(pos=[-1.0, -1.4], cap=180, z=0.45, expr="furieux", bras=HANCHES)], porte=105, props=[heure(C30, "09:00", 0.0), neige(0, -8)])
def bou(**k): return boulangere(**dict(dict(pos=[-1.7, -4.4], cap=-152), **k))
def lob(**k): return lou(**dict(dict(pos=[1.7, -4.6], cap=146), **k))
PL(8, 1, BOUL, MATIN, CC((1.7, -12.8, 6.2), (-1.3, -4.4, 5.4), (1.3, -11.4, 6.2), f=29), [bou(cap=-155, expr=[[0, "furieux"], [0.4, "surpris"], [0.75, "triste"]], penche=K((0, 0), (0.5, 8)), cligne=False)], porte=105)
PL(8, 2, BOUL, MATIN, CC((0.4, -16.8, 5.6), (0.1, -4.4, 4.7), (0.3, -15.6, 5.6), f=26), [bou(main_d="croissant", expr=[[0, "timide"], [0.6, "sourire"]], bras={"Right Arm": K((0, [10, 0, 0]), (0.45, [84, 0, 34]), (1, [84, 0, 34]))}), lob(expr=[[0, "surpris"], [0.5, "ebloui"]], bras={"Right Arm": K((0, [10, 0, 0]), (0.7, [70, 0, 10]))})], porte=105, props=[neige(0, -8)])
PL(8, 3, BOUL, MATIN, CC((-0.8, -17.6, 5.4), (0.2, -5.0, 4.8), (-0.6, -16.6, 5.4), f=26), [mere(pos=[-1.7, -5.0], cap=-165, expr="choc", bras={"Right Arm": [50, 0, 20], "Left Arm": [50, 0, -20]}), voisin(pos=[1.9, -4.6], cap=165, expr="beant")], porte=105, props=[neige(0, -8)])
PL(8, 4, BOUL, MATIN, CC((0.9, -13.0, 5.4), (0.0, -4.8, 4.3), (0.7, -12.2, 5.4), f=28), [lou(pos=[0.0, -4.8], cap=180, main_d="croissant", expr=[[0, "ebloui"], [0.55, "inquiet"]], bras={"Right Arm": [92, 0, 36], "Left Arm": [20, 0, 0]}, tete=[0, 0, 6])], porte=105)

# ================= 9 « Dix heures. Trois papis sur un banc. Ils lisent. Ils enlèvent leur chapeau. »
scene(9, "Trois", "Ils", ("Ils", 1))
def bancs(*o): return [f(**dict(dict(pos=[x, 2.0], cap=180, assis=True, z=-0.04), **k)) for f, x, k in zip((papi1, papi2, papi3), (-2.75, 0.0, 2.75), o)]
C35 = CC((0.8, -18.6, 6.2), (0.3, 0.8, 2.8), (0.6, -17.0, 6.0), f=26)
PL(9, 0, PONT, J, C35, bancs(dict(expr="sourire"), dict(expr="siffle"), dict(expr="endormi")), props=[heure(C35, "10:00", 0.05), neige(0, -4)])
PL(9, 1, PONT, J, CC((-0.8, -16.6, 5.6), (0.0, 1.6, 2.4), (-0.6, -15.2, 5.6), f=26), bancs(dict(expr="sourire", tete=K((0, [0, 0, -20]), (1, [0, 0, 0]))), dict(expr="siffle"), dict(expr=[[0, "endormi"], [0.6, "neutre"]], tete=K((0, [-14, 0, 0]), (0.6, [0, 0, 0])))), props=[neige(0, -4)])
PL(9, 2, PONT, J, CC((0.6, -15.8, 5.8), (0.0, 1.6, 2.5), (0.4, -14.4, 5.8), f=26), bancs(*[dict(expr=[[0, "curieux"], [0.55 + q * 0.06, "choc"]], penche=K((0, 0), (0.5, 13)), tete=[10, 0, 0], cligne=False) for q in range(3)]))
PL(9, 3, PONT, J, CC((0.5, -16.4, 5.8), (0.0, 1.8, 3.0), (0.3, -15.4, 5.8), f=26), bancs(*[dict(expr="triste", leve=K((0, 0), (0.12 + q * 0.09, 0), (0.42 + q * 0.09, 1), (1, 1)), bras={"Right Arm": K((0, [20, 0, 0]), (0.12 + q * 0.09, [160, 0, -8]), (1, [168, 0, -8]))}, tete=K((0, [0, 0, 0]), (0.5, [0, 0, 0]), (0.85, [-10, 0, 0]))) for q in range(3)]), props=[neige(0, -4)])

# ================= 10 « Alors j'ai tout essayé. J'ai rangé ma chambre. J'ai mangé des épinards. J'ai demandé pardon à un pigeon. Le papier n'a pas bougé. »
scene(10, ("j'ai", 1), ("j'ai", 2), ("j'ai", 3), "Le")
PL(10, 0, GR, IJ, CS((-0.6, -9.6, 4.9), (0.0, -1.0, 4.2), (-0.4, -7.8, 5.0), f=28), [lou(pos=[0.0, -1.0], cap=180, expr=[[0, "inquiet"], [0.5, "determine"]], bras=HANCHES)], jour=True)
PL(10, 1, GR, IJ, CS((1.6, -12.6, 5.0), (0.2, 0.4, 4.0), (1.2, -11.8, 5.0), f=25), [lou(pos=[[3.4, -1.0], [-1.6, -1.4]], lineaire=True, cap=165, boites=3, expr=[[0, "determine"], [0.6, "inquiet"]], bras={"Left Arm": [72, 0, 0], "Right Arm": [72, 0, 0]}, cote=K((0, -5), (0.3, 5), (0.6, -5), (1, 4)))], jour=True)
PL(10, 2, SAL, IJ, CS((0.4, -14.0, 5.8), (0.0, -2.6, 4.4), (0.3, -12.8, 5.8), f=26), [lou(pos=[0.0, -2.0], cap=180, main_d="fourchette", expr=[[0, "gene"], [0.45, "peur"], [0.75, "furieux"]], bras={"Right Arm": K((0, [70, 0, 30]), (0.5, [90, 0, 28]), (0.75, [74, 0, 26]), (1, [90, 0, 28])), "Left Arm": [20, 0, 0]})], props=[{"type": "epinards", "pos": [0.0, -4.6, 1.3], "taille": 0.82}])
C41 = CC((3.0, -150.6 - 4.6, 1.7), (0.05, -147.6, 2.7), (2.8, -150.6 - 4.5, 1.7), f=25)
PL(10, 3, PLACE, J, C41, [lou(pos=[1.2, -146.4], cap=152, expr="triste", parle=True, z=-1.0, jambes={"Left Leg": [-86, 0, 0], "Right Leg": [-86, 0, 0]}, bras={"Left Arm": [92, 0, -30], "Right Arm": [92, 0, 30]}, penche=10)], props=[pig(-0.6, -149.0, 0.24, -30, 2.0), dit(C41, "Pardon.", 0.35, sy=0.84, D=6.0, px=130, larg=0.6)])
PL(10, 4, GR, IJ, CS((0.4, -8.6, 5.0), (0.0, -1.0, 4.25), (0.3, -7.6, 5.0), f=29), [lou(pos=[0.0, -1.0], cap=180, expr=[[0, "espoir-h"], [0.6, "soupir"]], tete=K((0, [18, 0, -12]), (0.3, [18, 0, 12]), (0.6, [0, 0, 0])))], jour=True)

# ================= 11 « Midi. Tom. Il lit. Il relit. Et il sourit. « Je te le dis pour cent billes. » »
scene(11, "Tom", "Il", ("Il", 1), "Et", "Je")
XL, XT = (0.72, -9.3), (-0.72, -9.3)
def ll(**k): return lou(**dict(dict(pos=st(*XL), cap=140), **k))
def tt(**k): return tom(**dict(dict(pos=st(*XT), cap=-140), **k))
C43 = C((1.0, -15.4, 5.6), (0.35, -8.6, 3.9), (0.9, -14.4, 5.4), f=26)
PL(11, 0, PLACE, J, C43, [lou(pos=st(*XL), cap=170, expr="soupir", tete=[-14, 0, 0])], props=[FONT, heure(C43, "12:00", 0.2), neige(0, -30, (18, 20, 14), 80)])
PL(11, 1, PLACE, J, cam(0.0, -9.3, 180, d=4.9, az=6, h=4.6, vh=3.9, f=26, fs=0, d2=4.6), [ll(expr="surpris-d"), tt(pos={"cles": [[0, st(-2.6, -9.0)], [0.75, st(*XT)], [1, st(*XT)]]}, expr="sourire")], props=[FONT, neige(0, -30, (18, 20, 14), 80)])
CT = lambda d, d2, az=-14: cam(XT[0], XT[1], -168, d=d, az=az, h=4.8, vh=4.1, f=29, fs=0, d2=d2)
PL(11, 2, PLACE, J, CT(3.0, 2.8), [tt(cap=-168, expr="curieux", tete=K((0, [6, 0, 0]), (1, [0, 0, -8])))], props=[FONT])
PL(11, 3, PLACE, J, CT(2.3, 2.0, -6), [tt(cap=-168, penche=8, expr=[[0, "surpris"], [0.5, "curieux"]], cligne=False)], props=[FONT])
PL(11, 4, PLACE, J, CT(2.4, 2.1, 6), [tt(cap=-168, expr=[[0, "sourire"], [0.45, "malicieux"]], tete=K((0, [0, 0, 0]), (0.6, [-8, 0, 8])), bras={"Left Arm": K((0, [60, 0, -40]), (0.4, [66, 0, -34]), (0.7, [60, 0, -40]), (1, [66, 0, -34])), "Right Arm": K((0, [66, 0, 34]), (0.4, [60, 0, 40]), (0.7, [66, 0, 34]), (1, [60, 0, 40]))})], props=[FONT])
C48 = cam(0.0, -9.3, 180, d=4.8, az=-6, h=4.6, vh=3.8, f=26, fs=0, d2=4.5)
PL(11, 5, PLACE, J, C48, [ll(expr=[[0, "espoir"], [0.6, "choc"]]), tt(parle=True, expr="malicieux", bras={"Right Arm": [84, 0, 10]})], props=[FONT, dit(C48, "100 billes.", 0.3, sx=-0.2, sy=0.84, D=8.0, px=130, larg=0.7)])

# ================= 12 « J'ai payé. Il a dit : « Plonger dans la fontaine. » Un premier janvier. J'ai plongé. »
scene(12, "Il", "Plonger", "Un", ("J'ai", 1))
PL(12, 0, PLACE, J, cam(0.0, -9.3, 180, d=4.5, az=4, h=4.4, vh=3.7, f=26, fs=0, d2=4.2), [ll(main_d="sac_billes", expr="triste", bras={"Right Arm": [80, 0, 0]}), tt(expr="joie", bras={"Right Arm": [70, 0, 0], "Left Arm": [70, 0, 0]})], props=[FONT])
PL(12, 1, PLACE, J, CT(2.9, 2.6, 10), [tt(cap=-168, main_d="sac_billes", parle=True, expr="malicieux", bras={"Right Arm": [70, 0, 20], "Left Arm": K((0, [20, 0, 0]), (0.5, [70, 0, 0]), (1, [40, 0, 0]))})], props=[FONT])
C51 = C((0.4, -15.0, 5.6), (0.0, -8.6, 4.0), (0.3, -14.4, 5.6), f=26)
PL(12, 2, PLACE, J, C51, [lou(pos=st(0.75, -9.4), cap=160, expr=[[0, "surpris"], [0.4, "choc"]]), tom(pos=st(-0.7, -9.6), cap=-150, main_d="sac_billes", parle=True, expr="malicieux", bras={"Left Arm": [10, 0, 0], "Right Arm": [68, 0, 0]})], props=[FONT, dit(C51, "Plonger dans la fontaine.", 0.03, sy=0.86, D=8.0, px=84, larg=0.86)])
C51b = cam(0.0, -9.0, 180, d=2.9, az=8, h=4.7, vh=4.1, f=29, fs=0, d2=2.5)
PL(12, 3, PLACE, J, C51b, [lou(pos=st(0.0, -9.0), cap=180, expr=[[0, "peur"], [0.5, "gene"]], tete=K((0, [0, 0, -6]), (0.25, [0, 0, 6]), (0.5, [0, 0, -6]), (0.75, [0, 0, 6]), (1, [0, 0, -6])), bras=CROISE)], props=[FONT, etiq(C51b, "- 3 °C", 0.05, fond="#1f6fb5", px=150, k=0.46, sy=0.86), neige(0, -30, (18, 20, 14), 90)])
FX, FY = 1.3, -5.4 * M - 2.3; f52 = 0.6   # la position est atteinte AVANT la descente (0.42), sinon le perso traverse le bord du bassin
PL(12, 4, PLACE, J, C((-1.7, -13.6, 3.6), (0.2, -7.0, 4.0), (-1.5, -13.0, 3.8), f=26), [lou(pos={"cles": [[0, [2.0, -29.0]], [0.42, [FX, FY]], [1, [FX, FY]]]}, lineaire=True, cap=8, glisse=True, z=K((0, 1.2), (0.24, 5.4), (0.42, 3.8), (f52, -0.2), (1, -0.6)), penche=K((0, 14), (0.2, 38), (0.34, 28), (0.47, 0), (1, 0)), bras=JOIE, expr="peur", jambes={"Left Leg": K((0, [-30, 0, 0]), (0.3, [-16, 0, 0]), (0.47, [0, 0, 0]), (1, [0, 0, 0])), "Right Leg": K((0, [-20, 0, 0]), (0.3, [-8, 0, 0]), (0.47, [0, 0, 0]), (1, [0, 0, 0]))})], props=[FONT, eau([FX, FY, 1.7], f52 - 0.05, 46, 1.35)])

# ================= 13 « Le papier n'a pas bougé. Et Tom filmait. »
scene(13, "Et")
def lf(**k): return lou(**dict(dict(pos=[FX, FY], cap=180, z=0.0), **k))
PL(13, 0, PLACE, J, CC((1.6, FY - 13.0, 5.0), (1.2, FY, 3.9), (1.5, FY - 10.4, 5.2), (1.2, FY, 4.2), f=28), [lf(pos={"cles": [[0, [FX - 0.75, FY + 0.7]], [0.16, [FX - 0.75, FY + 0.7]], [0.42, [FX, FY]], [1, [FX, FY]]]}, glisse=True, z=K((0, -4.2), (0.22, 0.1), (0.35, 0.0), (1, 0.0)), expr=[[0, "choc"], [0.4, "peur"], [0.7, "curieux-h"]], tete=K((0, [0, 0, 0]), (0.65, [0, 0, 0]), (0.8, [18, 0, 0])), bras={c: K((0, [174, 0, 0]), (0.26, [174, 0, 0]), (0.42, CROISE[c]), (1, CROISE[c])) for c in ("Left Arm", "Right Arm")})], props=[FONT, eau([FX, FY, 1.7], 0.12, 26, 0.8)])
PL(13, 1, PLACE, J, C((-0.4, -13.2, 4.7), (-0.7, -9.4, 4.0), (-0.45, -12.6, 4.7), f=28), [tom(pos=st(-0.7, -9.4), cap=-172, main_d="telephone", expr=[[0, "rire"]], bras={"Right Arm": [96, 0, 8], "Left Arm": [24, 0, 0]}, saut=[0.18, 3.0])], props=[FONT, etiq(C((-0.4, -13.2, 4.7), (-0.7, -9.4, 4.0), f=28), "REC", 0.05, sx=-0.46, px=150, k=0.34, sy=0.72)])

# ================= 14 « Là, j'ai levé les yeux, et j'ai lu le sien. « Avoir un copain. » »
scene(14, "et", "Avoir")
PL(14, 0, PLACE, J, CC((1.2, FY - 9.0, 6.6), (1.25, FY, 4.3), (1.2, FY - 8.0, 6.8), f=29), [lf(expr=[[0, "colere"], [0.4, "surpris-h"]], tete=K((0, [-10, 0, 0]), (0.45, [16, 0, 0])), bras=CROISE)], props=[FONT])
TF = (-0.35, -8.2)
PL(14, 1, PLACE, J, cam(TF[0], TF[1], 10, d=2.9, az=-4, h=3.4, vh=4.4, f=28, fs=0, d2=2.4), [tom(pos=st(*TF), cap=10, main_d="telephone", expr=[[0, "rire"], [0.6, "surpris"]], bras={"Right Arm": K((0, [96, 0, -10]), (0.6, [40, 0, 0]))})])
PL(14, 2, PLACE, J, cam(TF[0], TF[1], 10, d=2.0, az=2, h=4.7, vh=4.5, f=30, fs=0, d2=1.72), [tom(pos=st(*TF), cap=10, expr=[[0, "gene"], [0.5, "triste"]], cligne=False)])

# ================= 15 « J'aurais pu le crier devant tout le monde. J'ai juste dit : « Elle est bonne. Viens. » »
scene(15, "devant", "J'ai", "Elle")
TB_ = (-1.0, -9.0)
PL(15, 0, PLACE, J, CC((1.4, FY - 9.6, 5.4), (1.25, FY, 4.2), (1.4, FY - 8.8, 5.4), f=29), [lf(expr=[[0, "malicieux"], [0.6, "determine"]], bras=HANCHES)], props=[FONT])
PL(15, 1, PLACE, J, C((0.7, -14.2, 6.6), (-0.08, -7.4, 3.4), (0.55, -13.8, 6.4), f=25), [lf(expr="beant", bras={"Left Arm": [140, 0, -30], "Right Arm": [140, 0, 30]}), tom(pos=st(*TB_), cap=-150, expr="peur"), dex(pos=st(1.35, -8.9), cap=130, expr="curieux"), lea(pos=st(-1.95, -6.4), cap=-140, expr="curieux")], props=[FONT])
PL(15, 2, PLACE, J, CC((0.9, FY - 8.6, 5.2), (1.25, FY, 4.2), (1.0, FY - 7.8, 5.2), f=29), [lf(cap=172, expr=[[0, "triste-g"], [0.5, "sourire"]], bras={"Left Arm": [10, 0, 0], "Right Arm": [10, 0, 0]})], props=[FONT])
C60 = C((0.5, -14.4, 5.4), (-0.3, -7.8, 4.0), (0.4, -14.0, 5.4), f=25)
PL(15, 3, PLACE, J, C60, [lf(cap=140, parle=True, expr="joie", bras={"Right Arm": salue(3, 120), "Left Arm": [20, 0, 0]}), tom(pos=st(*TB_), cap=-100, expr=[[0, "surpris"], [0.6, "timide"]])], props=[FONT, dit(C60, "Elle est bonne. Viens !", 0.03, sy=0.86, D=8.0, px=88, larg=0.84)])

# ================= 16 « Il a sauté. Et son papier est tombé. »
scene(16, "Et")
f61 = 0.62; TX, TY = -1.35, FY + 0.6; PTT = {"Left Leg": 0.7, "Right Leg": 0.7}
PL(16, 0, PLACE, J, C((0.9, -14.4, 4.4), (0.0, -7.2, 4.4), (0.8, -13.8, 4.4), f=26), [lf(cap=130, expr=[[0, "joie"], [f61, "rire"]], bras=JOIE), tom(grosses=PTT, pos={"cles": [[0, [-2.9, -28.6]], [0.44, [TX, TY]], [1, [TX, TY]]]}, lineaire=True, cap=-12, glisse=True, z=K((0, 1.2), (0.24, 5.4), (0.44, 3.8), (f61, 0.0), (1, 0.0)), expr=[[0, "peur"], [0.4, "beant_rire"]], bras=JOIE, jambes={"Left Leg": K((0, [40, 0, 0]), (f61, [10, 0, 0]), (1, [0, 0, 0])), "Right Leg": K((0, [-20, 0, 0]), (f61, [0, 0, 0]), (1, [0, 0, 0]))})], props=[FONT, eau([TX, TY, 1.7], f61 - 0.05, 46, 1.35)])
f62 = TK(16, 1, "tombé")
PL(16, 1, PLACE, J, CC((0.4, FY - 13.4, 5.0), (-0.15, FY, 4.0), (0.3, FY - 12.0, 5.0), f=27), [lf(cap=165, expr=[[0, "rire"], [f62, "sourire-g"]]), tom(grosses=PTT, pos=[TX, TY], cap=-172, front_tombe=max(0.2, f62 - 0.3), expr=[[0, "joie"], [f62, "surpris"], [min(0.95, f62 + 0.2), "ebloui"]], bras={"Left Arm": [20, 0, 0], "Right Arm": [20, 0, 0]})], props=[FONT])

# ================= 17 « Dix-huit heures. Zoé. Un bonnet enfoncé jusqu'aux yeux. »
scene(17, "Zoé", "Un")
C63 = C((0.8, -49.6, 4.2), (0.0, -42.0, 5.2), (0.6, -48.2, 4.4), (0.0, -42.0, 4.8), f=25)
PL(17, 0, PLACE, SOIR, C63, [zoeb(pos=va(0.0, -39.6, 0.0, -42.0), lineaire=True, expr="gene")], props=[heure(C63, "18:00", 0.25), neige(0, -146, (18, 34, 18), 110), lum(-3.0, -140.0, 7.0, 500)])
PL(17, 1, PLACE, SOIR, cam(0.0, -46.0, 180, d=4.0, az=6, h=4.6, vh=3.9, f=27, fs=0, d2=3.6), [zoeb(pos=va(0.0, -45.2, 0.0, -46.0), lineaire=True, expr=[[0, "timide"], [0.6, "surpris"]])], props=[neige(0, -156, (12, 12, 12), 60)])
PL(17, 2, PLACE, SOIR, cam(0.0, -46.0, 180, d=2.7, az=-8, h=4.7, vh=4.3, f=30, fs=0, d2=2.0), [zoeb(pos=st(0.0, -46.0), cap=180, expr=[[0, "gene-g"], [0.5, "gene-d"]], bras={"Left Arm": K((0, [150, 0, -20]), (0.5, [162, 0, -20]), (1, [150, 0, -20])), "Right Arm": K((0, [150, 0, 20]), (0.5, [162, 0, 20]), (1, [150, 0, 20]))})], props=[neige(0, -156, (12, 12, 12), 60)])

# ================= 18 « Elle lit mon front. Elle ne rigole pas. « C'est qui ? » J'ai dit : « Qui quoi ? » Elle est partie en courant. »
scene(18, ("Elle", 1), "C'est", "J'ai", ("Elle", 2))
ZS, LS = (-0.7, -46.0), (0.72, -46.0); NE = neige(0, -156, (14, 14, 12), 70)
def zs(**k): return zoeb(**dict(dict(pos=st(*ZS), cap=-140), **k))
def ls(**k): return lou(**dict(dict(pos=st(*LS), cap=140), **k))
PL(18, 0, PLACE, SOIR, cam(0.0, -46.0, 180, d=4.7, az=6, h=4.6, vh=3.9, f=26, fs=0, d2=4.4), [zs(expr=[[0, "curieux"], [0.6, "surpris"]], penche=K((0, 0), (0.6, 8))), ls(expr=[[0, "sourire"], [0.6, "curieux"]])], props=[NE])
CZ18 = lambda d, d2, az: cam(ZS[0], ZS[1], -165, d=d, az=az, h=4.7, vh=4.05, f=29, fs=0, d2=d2)
PL(18, 1, PLACE, SOIR, CZ18(2.6, 2.2, -10), [zs(cap=-165, expr=[[0, "surpris"], [0.5, "triste"]], cligne=False)], props=[NE])
C68 = CZ18(2.6, 2.4, 8)
PL(18, 2, PLACE, SOIR, C68, [zs(cap=-165, parle=True, expr=[[0, "inquiet"], [0.6, "colere"]])], props=[NE, dit(C68, "C'est qui ?", 0.05, sy=0.86, D=6.0, px=130, larg=0.72)])
C69 = cam(LS[0], LS[1], 165, d=2.8, az=10, h=4.7, vh=4.0, f=29, fs=0, d2=2.6)
PL(18, 3, PLACE, SOIR, C69, [ls(cap=165, parle=True, expr=[[0, "surpris"], [0.6, "gene"]], bras={"Left Arm": [50, 0, 44], "Right Arm": [50, 0, -44]})], props=[NE, dit(C69, "Qui quoi ?", 0.4, sy=0.86, D=6.0, px=130, larg=0.72)])
PL(18, 4, PLACE, SOIR, C((-0.9, -52.4, 4.6), (-0.4, -44.6, 4.2), (-1.0, -53.4, 4.6), (-0.6, -45.6, 4.2), f=26), [zoeb(pos=va(-0.7, -46.6, -1.2, -50.2), lineaire=True, court=True, expr="pleure"), ls(pos=st(0.8, -45.4), cap=165, expr="choc", bras={"Right Arm": [96, 0, 0]})], props=[NE, poussiere([-0.7 * M, -46.6 * M, 0.3], 0.03, 12, 0.5)])

# ================= 19 « Vingt-trois heures cinquante-huit. Je la retrouve sur le pont. « Zoé, s'il te plaît. Y a écrit quoi ? » »
scene(19, "Je", "Zoé", "Y")
NP = neige(0, -3, (22, 16, 14), 110); ZP, LP9 = [-1.9, 0.2], [1.9, 0.2]
LAMP = [lum(-3.2, -7.0, 7.2, 1500), lum(4.0, -7.0, 7.2, 1200, "#ffd9a8")]
def zn(**k): return zoeb(**dict(dict(pos=ZP, cap=-138), **k))
def ln(**k): return lou(**dict(dict(pos=LP9, cap=138), **k))
C71 = CC((2.2, -17.4, 6.6), (-0.4, 3.0, 4.6), (1.4, -14.6, 6.2), f=25)
PL(19, 0, PONT, NUITP, C71, [zoeb(pos=[-1.2, 1.2], cap=150, expr="triste", bras=CROISE, tete=[-4, 0, 0])], props=[heure(C71, "23:58", 0.15), NP] + LAMP)
PL(19, 1, PONT, NUITP, CC((-0.6, -16.4, 5.2), (0.0, 0.4, 4.4), (-0.5, -15.0, 5.2), f=26), [zn(expr=[[0, "triste"], [0.55, "surpris"]]), lou(pos={"cles": [[0, [7.6, -1.4]], [0.6, LP9], [1, LP9]]}, cap=K((0, 100), (0.6, 110), (0.8, 138), (1, 138)), court=True, expr=[[0, "determine"], [0.6, "inquiet"]])], props=[NP] + LAMP)
CL9 = lambda d, d2, az, vh=4.05: camS(LP9[0], LP9[1], 162, d=d, az=az, h=4.7, vh=vh, f=29, fs=0, d2=d2)
CZ9 = lambda d, d2, az, vh=4.05: camS(ZP[0], ZP[1], -162, d=d, az=az, h=4.7, vh=vh, f=29, fs=0, d2=d2)
PL(19, 2, PONT, NUITP, CL9(2.8, 2.5, 8), [ln(cap=162, parle=True, expr=[[0, "inquiet"], [0.5, "triste"]], bras={"Left Arm": [96, 0, -36], "Right Arm": [96, 0, 36]})], props=[NP] + LAMP)
C74 = CL9(2.6, 2.3, -6)
PL(19, 3, PONT, NUITP, C74, [ln(cap=162, parle=True, expr=[[0, "espoir"], [0.6, "triste"]], bras={"Right Arm": [30, 0, 0], "Left Arm": K((0, [20, 0, 0]), (0.4, [134, 0, 26]))})], props=[NP] + LAMP)

# ================= 20 « Elle a secoué la tête. « Si je te la lis, je l'attrape. » Et puis elle a réfléchi. « Remarque, je l'ai déjà. » »
scene(20, "Si", "Et", "Remarque")
NON = K((0, [0, 0, 0]), (0.2, [0, 0, 26]), (0.42, [0, 0, -26]), (0.64, [0, 0, 26]), (0.86, [0, 0, -18]), (1, [0, 0, 0]))
PL(20, 0, PONT, NUITP, CZ9(3.0, 2.8, -8), [zn(cap=-162, expr="triste", tete=NON)], props=[NP] + LAMP)
C76 = camS(0.0, 0.2, 180, d=4.7, az=6, h=4.6, vh=3.8, f=26, fs=0, d2=4.3)
PL(20, 1, PONT, NUITP, C76, [zn(parle=True, expr=[[0, "inquiet"], [0.6, "timide"]], bras={"Right Arm": K((0, [20, 0, 0]), (0.5, [70, 0, 44]))}), ln(expr=[[0, "surpris"], [0.6, "triste"]])], props=[NP, dit(C76, "Si je te la lis, je l'attrape.", 0.05, sy=0.86, D=8.0, px=78, larg=0.86)] + LAMP)
PL(20, 2, PONT, NUITP, CZ9(2.6, 2.4, 10), [zn(cap=-162, expr=[[0, "pensif-hg"], [0.6, "surpris-h"]], tete=[8, 0, 12], bras={"Right Arm": [132, 0, 30]})], props=[NP] + LAMP)
C78 = CZ9(2.5, 2.1, -6)
PL(20, 3, PONT, NUITP, C78, [zn(cap=-162, parle=True, expr=[[0, "timide"], [0.6, "sourire"]])], props=[NP] + LAMP)

# ================= 21 « Elle a enlevé son bonnet. Sur son front, il y avait la même. Mot pour mot. »
scene(21, "Sur", "Mot")
# par-dessus l'épaule de Zoé : le bonnet se lève, on ne voit que le visage de Lou
PL(21, 0, PONT, NUITP, CC((-3.6, 10.2 - 1.0, 6.6), (0.6, 0.2, 4.4), (-3.3, 8.6, 6.5), f=26) if False else CC((-4.6, -9.4, 5.6), (0.1, 0.4, 4.5), (-4.2, -8.8, 5.6), f=26), [zn(cap=-90, leve=K((0, 0), (0.25, 0), (0.7, 1.0), (1, 1.1)), expr="timide", bras={"Right Arm": K((0, [120, 0, 0]), (0.25, [160, 0, 10]), (0.7, [176, 0, 10])), "Left Arm": [10, 0, 0]}, tete=[0, 0, 0]), ln(cap=90, expr=[[0, "curieux"], [0.6, "surpris-h"]])], props=[NP] + LAMP)
PL(21, 1, PONT, NUITP, CL9(2.7, 2.2, 6), [ln(cap=162, expr=[[0, "curieux-h"], [0.4, "surpris-h"], [0.75, "choc"]], cligne=False)], props=[NP] + LAMP)
PL(21, 2, PONT, NUITP, CL9(2.0, 1.7, -16, 4.3), [ln(cap=162, expr="choc", cligne=False, tete=K((0, [0, 0, 0]), (0.35, [0, 0, 10]), (0.7, [0, 0, -10]), (1, [0, 0, 0])))], props=[NP] + LAMP)

# ================= 22 « Lui dire que je l'aime. »
scene(22)
PL(22, 0, PONT, NUITP, CZ9(2.9, 1.85, 0, 4.4), [zoe(pos=ZP, cap=-162, front=AIME, expr=[[0, "gene-bas"], [0.45, "timide"], [0.8, "espoir"]], tete=K((0, [-6, 0, 0]), (0.6, [0, 0, 0])))], props=[NP] + LAMP)

# ================= 23 « J'ai compris le croissant. »
scene(23, "le")
PL(23, 0, PONT, NUITP, CL9(2.3, 1.9, 0), [ln(cap=162, expr=[[0, "choc"], [0.6, "timide"]], cligne=False)], props=[NP] + LAMP)
PL(23, 1, BOUL, MATIN, CC((1.4, -12.6, 5.8), (-1.2, -4.4, 5.1), (1.2, -11.8, 5.8), f=29), [bou(cap=-155, main_d="croissant", expr="timide", bras={"Right Arm": [92, 0, 30]})], porte=105, props=[{"type": "coeur", "pos": [0.35, -5.6, 5.3], "taille": 0.5, "apparait": 0.15}])

# ================= 24 « Vingt-trois heures cinquante-neuf. Je regarde Zoé. Zoé me regarde. On a demandé en même temps : « C'est qui, toi ? » »
scene(24, "Je", ("Zoé", 1), "On", "C'est")
def zd(**k): return zoe(**dict(dict(pos=ZP, cap=-138, front=AIME), **k))
C84 = CC((-2.2, -19.0, 6.6), (0.0, 2.0, 4.7), (-1.6, -17.0, 6.2), f=25)
PL(24, 0, PONT, NUITP, C84, [zd(expr="timide"), ln(expr="surpris")], props=[heure(C84, "23:59", 0.1, fond="#d8382c"), NP] + LAMP)
PL(24, 1, PONT, NUITP, CL9(2.4, 2.1, 8), [ln(cap=162, expr=[[0, "timide"], [0.6, "espoir"]])], props=[NP] + LAMP)
PL(24, 2, PONT, NUITP, CZ9(2.4, 2.1, -8, 4.2), [zd(cap=-162, expr=[[0, "espoir"], [0.6, "timide"]])], props=[NP] + LAMP)
PL(24, 3, PONT, NUITP, camS(0.0, 0.2, 180, d=5.0, az=-8, h=4.7, vh=4.0, f=26, fs=0, d2=4.5), [zd(expr=[[0, "timide"], [0.5, "determine"]], penche=K((0, 0), (1, 6))), ln(expr=[[0, "timide"], [0.5, "determine"]], penche=K((0, 0), (1, 6)))], props=[NP] + LAMP)
C88 = camS(0.0, 0.2, 180, d=4.4, az=0, h=4.6, vh=3.9, f=26, fs=0, d2=4.1)
PL(24, 4, PONT, NUITP, C88, [zd(parle=True, expr=[[0, "surpris"], [0.6, "espoir"]], bras={"Right Arm": [80, 0, 0]}), ln(parle=True, expr=[[0, "surpris"], [0.6, "espoir"]], bras={"Left Arm": [80, 0, 0]})], props=[NP, dit(C88, "C'est qui, toi ?", 0.03, sx=-0.4, sy=0.84, D=8.0, px=100, larg=0.5), dit(C88, "C'est qui, toi ?", 0.03, sx=0.4, sy=0.62, D=8.0, px=100, larg=0.5, queue=1), lum(-5.0, -5.0, 3.6, 900), lum(5.0, -5.0, 3.6, 900, "#ffd9a8")])

# ================= 25 « Et on a répondu en même temps : « C'est… » »
scene(25, "C'est…")
PL(25, 0, PONT, NUITP, camS(0.0, 0.2, 180, d=4.6, az=5, h=4.7, vh=4.0, f=27, fs=0, d2=4.0), [zd(pos=[-1.8, 0.2], cap=-138, expr=[[0, "timide"], [0.5, "ebloui"]], penche=5), ln(pos=[1.8, 0.2], cap=138, expr=[[0, "timide"], [0.5, "ebloui"]], penche=5)], props=[NP] + LAMP)
PL(25, 1, PONT, NUITP, camS(0.0, 0.2, 180, d=3.7, az=0, h=4.7, vh=4.1, f=28, fs=0, d2=3.3), [zd(pos=[-1.55, 0.2], cap=-146, parle=True, expr=[[0, "espoir"], [0.6, "beant"]], cligne=False), ln(pos=[1.55, 0.2], cap=146, parle=True, expr=[[0, "espoir"], [0.6, "beant"]], cligne=False)], props=[NP] + LAMP)

def SO(i, frac, son, niveau=-27, ton=0):
    d = dict(plan=i, frac=frac, son=son, niveau=niveau); av = {"bulle": 0.12, "bulle2": 0.05}.get(son)   # ces deux sons ont leur sommet après le début
    if ton: d["ton"] = ton
    if av: d["avance"] = av
    return d
# motif de l'épisode : « clac » + « etiquette » = un papier se colle, « tinte2 » = l'heure, « scintille2 » = un papier se décroche, « question2 » = le papier blanc
SONS = [SO(0, 0.05, "souffle3", -29), SO(0, 0.6, "clac", -29, 3), SO(0, 0.86, "clac", -28, 1), SO(1, 0.25, "souffle4", -29.5, 2), SO(2, f2, "clac", -27), SO(2, min(0.95, f2 + 0.08), "etiquette", -28, 2),
        SO(3, 0.4, "rires", -29.5), SO(4, 0.3, "question2", -29), SO(5, 0.45, "coeur2", -29.5), SO(7, 0.5, "question2", -29.5, 2), SO(8, f8, "bong", -26.5, 4),
        SO(9, 0.4, "clin2", -28.5), SO(10, 0.45, "clac", -26.5, -1), SO(11, 0.55, "oups2", -28.5), SO(12, f12, "rebond", -28, 3),
        SO(13, 0.2, "souffle3", -29.5), SO(14, 0.4, "oups2", -28.5, 2), SO(15, 0.1, "tinte2", -28, -3), SO(15, 0.55, "froisse", -28), SO(16, 0.02, "bong", -26.5, -5), SO(16, 0.4, "oups2", -29, -2),
        SO(18, 0.05, "etiquette", -28), SO(19, f18, "clin2", -28), SO(20, 0.3, "question2", -29.5), SO(21, 0.4, "lueur_douce", -30), SO(22, 0.35, "question2", -28, -3), SO(24, 0.08, "bulle", -28, 2),
        SO(25, 0.4, "clac", -27, 1), SO(25, 0.55, "oups2", -28.5), SO(26, 0.05, "tinte2", -28), SO(27, 0.7, "oh", -29), SO(28, 0.1, "rebond", -29.5, 4), SO(28, 0.55, "rebond", -29.5, 4), SO(29, 0.05, "etiquette", -28, -2), SO(29, 0.4, "rebond", -29.5, 5), SO(30, 0.6, "oups2", -29, -2),
        SO(31, 0.05, "tinte2", -28, 2), SO(32, 0.4, "question2", -29.5, 1), SO(33, 0.45, "scintille2", -29), SO(34, 0.1, "oh", -28.5), SO(35, 0.55, "question2", -29.5, -2),
        SO(36, 0.05, "tinte2", -28, 4), SO(36, 0.4, "sifflote", -29.5), SO(38, 0.55, "oh", -29.5, -2), SO(39, 0.14, "souffle4", -30), SO(39, 0.24, "bulle2", -30), SO(39, 0.33, "bulle2", -30, -2),
        SO(40, 0.5, "clin2", -28.5), SO(41, 0.25, "rebond", -29.5, 2), SO(41, 0.7, "rebond", -29.5, 3), SO(42, 0.45, "oups2", -28.5), SO(43, 0.2, "bulle", -28), SO(44, 0.55, "oups2", -28, -3),
        SO(45, 0.2, "tinte2", -28), SO(46, 0.3, "souffle3", -29.5, -3), SO(47, 0.3, "question2", -30), SO(48, 0.2, "question2", -29.5, 2), SO(49, 0.4, "clin2", -28, -3), SO(50, 0.3, "bulle", -28, -3),
        SO(51, 0.3, "etiquette", -28.5, 3), SO(53, 0.08, "bulle", -28, -3), SO(54, 0.05, "etiquette", -28, -3), SO(55, 0.1, "souffle4", -28.5), SO(55, f52, "eclosion2", -26.5, -5), SO(55, min(0.95, f52 + 0.04), "bloop", -26, -4),
        SO(56, 0.2, "bloop", -28, 1), SO(56, 0.65, "question2", -29, -3), SO(57, 0.02, "etiquette", -27.5, 2), SO(57, 0.35, "rires", -29), SO(58, 0.45, "clin2", -29), SO(59, 0.35, "lueur_douce", -30), SO(60, 0.3, "oups2", -29, -2),
        SO(61, 0.55, "clin2", -28.5), SO(62, 0.2, "oh", -29.5, -2), SO(63, 0.5, "coeur2", -30), SO(64, 0.1, "bulle", -28, 2), SO(65, 0.15, "souffle3", -28.5), SO(65, f61, "bloop", -26, -4), SO(66, f62, "scintille2", -27), SO(66, min(0.95, f62 + 0.2), "coeur2", -28.5),
        SO(67, 0.25, "tinte2", -28, 2), SO(69, 0.3, "froisse", -29.5), SO(70, 0.6, "question2", -29.5), SO(71, 0.5, "oups2", -29.5), SO(72, 0.05, "bulle", -28, 4), SO(73, 0.4, "bulle", -28), SO(74, 0.1, "souffle4", -28.5),
        SO(75, 0.15, "tinte2", -28, -3), SO(76, 0.55, "oh", -30), SO(78, 0.4, "question2", -29.5, -2), SO(79, 0.3, "souffle3", -30), SO(81, 0.3, "question2", -29.5), SO(82, 0.55, "clin2", -29),
        SO(83, 0.28, "souffle4", -29), SO(84, 0.7, "oh", -28.5), SO(86, 0.12, "lueur2", -27), SO(86, 0.55, "coeur2", -28), SO(87, 0.4, "clin2", -29, 2), SO(88, 0.3, "coeur2", -28.5, 2),
        SO(89, 0.1, "bong", -26.5, -3), SO(91, 0.5, "coeur2", -30), SO(92, 0.4, "question2", -29.5, 3), SO(93, 0.1, "bulle", -28, 2), SO(94, 0.3, "coeur2", -28.5, 3), SO(95, 0.75, "clac", -25.5, 2)]
TRANSITIONS = [dict(scene=s_, son="souffle3" if k % 2 == 0 else "souffle4", niveau=-30) for k, s_ in enumerate((2, 5, 7, 10, 13, 17, 19, 23))]
if __name__ == '__main__':
    json.dump({"plans": plans, "sons": SONS, "ambiances": [], "transitions": TRANSITIONS, "soustitres": {"y": 0.56, "taille": 132}, "motsCles": []}, open(out, 'w'), ensure_ascii=False)
    d = sorted(p['poids'] for p in plans); print(len(plans), 'plans, médiane', round(d[len(d) // 2], 2), 's, min', round(d[0], 2), 'max', round(d[-1], 2), {l: sum(p['lieu'] == l for p in plans) for l in {p['lieu'] for p in plans}})
