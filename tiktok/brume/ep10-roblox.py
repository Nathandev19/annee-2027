# Épisode 10 « Si tu mens » : découpage Roblox (une soixantaine de plans pour 1 min 45).
# Règle de l'épisode : si tu mens à quelqu'un, il ne te voit plus jamais. Le menteur devient transparent à l'image (plan["fantome"]) pour celui à qui il a menti.
# Mise en scène tirée de l'analyse de LeoDCV (1er janv) : première image = deux persos en pied déjà dans la règle, conséquence avant 3 s, plans de 1,6 à 2 s,
# un seul but, un rival qui essaie avant Lou, fin coupée avant la réponse, sous-titres plus gros.
#   python3 ep10-roblox.py PLAN_SORTIE.json
# Unités : la place en mètres (st, C) ; salon, grenier, classe, spectacle, facade_salle, couloir et foire en studs (voir roblox/lieux6.py).
import json, sys, math, os
ICI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(ICI, 'ep8-roblox.py'), encoding='utf-8').read().split('\n# ================= 0 ')[0].replace('ep8-minutage.json', 'ep10-minutage.json'))   # outils de l'ép. 8
SP, FAC, COU, FOI, ISP, SOIR = "spectacle", "facade_salle", "couloir", "foire", "interieur_spectacle", "soir_bleu"
ZS = 3.0

# ---------------------------------------------------------------- distribution
def T_(v, **k): return dict(dict(veste=v, capuche=False, poche=False, bandes=False, boutons=True, col="#f1ede4"), **k)
def mamie(**k): return dict(dict(id="mamie", avatar="grandma", echelle=1.1, tenue=T_("#8e7ac8", chaussures="#4a5268", semelle="#6b5d92")), **k)
def papi(**k): return dict(dict(id="papi", avatar="teacher", echelle=1.1, tenue=T_("#57a773", pantalon="#5a4634", chaussures="#6b3f26", semelle="#4a2d1c")), **k)
def papic(**k): return papi(chocolat=True, **k)
def maman(**k): return dict(dict(id="maman", avatar="mom", echelle=1.1, tenue=dict(chaussures="#7a2f22", semelle="#4a1d16", mains=False)), **k)
def directrice(**k): return dict(dict(id="directrice", avatar="theo", echelle=1.1, tenue=T_("#3b4a7c", col="#f2c230", pantalon="#2b2b38", chaussures="#2b2b33", semelle="#2b2b38")), **k)
def facteur(**k): return dict(dict(id="facteur", avatar="principal", echelle=1.1, coiffe="facteur", tenue=dict(veste="#2456a8", capuche=False, poche=False, bandes=True, col="#f2b90f", pantalon="#22345a", chaussures="#2b2b33", semelle="#22345a")), **k)
def boulangere(**k): return dict(dict(id="boulangere", avatar="nora", echelle=1.1, coiffe="toque", tenue=T_("#ffffff", col="#8fc4d8", pantalon="#3b4658", chaussures="#ffffff", semelle="#3b4658")), **k)
def musique(**k): return dict(dict(id="musique", avatar="gary", echelle=1.1, tenue=T_("#7a3f8f", pantalon="#2b2b38", chaussures="#2b2b33", semelle="#2b2b38")), **k)
def sport(**k): return dict(dict(id="sport", avatar="dad", echelle=1.1, tenue=dict(veste="#2456c9", capuche=False, poche=False, bandes=True, pantalon="#2456c9", chaussures="#f1ede4", semelle="#1c418f")), **k)
def maire(**k): return dict(dict(id="maire", avatar="mayor", echelle=1.2, tenue=dict(chaussures="#5b3a24", mains=False)), **k)
def prof(**k): return dict(dict(id="prof", avatar="dad", echelle=1.2, tenue=T_("#8a6a48", pantalon="#34507f", chaussures="#5b3a24", semelle="#3a2517")), **k)
FV = dict(fantome=True)

# ---------------------------------------------------------------- outils
def up(c, z):   # caméra relevée de z (plateau de la scène, nacelle)
    c = json.loads(json.dumps(c))
    for k in ("de", "a"):
        if k in c: c[k] = [[q[0], q[1], q[2] + z] for q in c[k]]
    return c
def cs(x, y, cap, d, z=ZS, **k): return up(camS(x, y, cap, d, **dict(dict(fs=0), **k)), z)   # cam() en studs, d en mètres, sur la scène
def TK(s, k, mot, n=0): return fr(BORNES[s][k], T(s, mot, n))   # instant d'un mot dans le plan k de la scène s
def lum(x, y, z, e=900, c="#ffcf96", r=0.8): return {"type": "lumiere", "pos": [x, y, z], "energie": e, "couleur": c, "rayon": r, "sans_ombre": True}
def pouf(x, y, z, f, *_): return [eclat([x + 1.3, y - 1.2, z + 1.6], f, 1.3, 0.14), eclat([x - 1.3, y - 1.2, z + 0.2], f + 0.03, 1.0, 0.14), eclat([x + 0.9, y - 1.3, z - 1.2], f + 0.05, 0.8, 0.12)]
def TETE(*v): return K(*[(k / (len(v) - 1), [0, 0, a]) for k, a in enumerate(v)])
NON = TETE(0, 24, -24, 24, -24, 20, 0)
CHERCHE = TETE(0, 34, 30, -34, -30, 28)
def AGITE(n=3): return {"Right Arm": K(*[(k / (2 * n), [158, 0, -26 if k % 2 == 0 else 14]) for k in range(2 * n + 1)]), "Left Arm": K(*[(k / (2 * n), [158, 0, 26 if k % 2 == 0 else -14]) for k in range(2 * n + 1)])}
VIS = {"Right Arm": [150, 0, 30]}; MIC = {"Right Arm": [112, 0, 44]}; OREILLES = {"Left Arm": [158, 0, -32], "Right Arm": [158, 0, 32]}
POUCE = {"Right Arm": [88, 0, 6], "Left Arm": [20, 0, 0]}
def notes(x, y, z, dims=(5.0, 2.0, 5.0), n=9, t=0.8, ap=0.0): return {"type": "notes", "pos": [x, y, z], "dims": list(dims), "n": n, "taille": t, "apparait": ap}

# ---- le public : personnages assis rang par rang, puis des copies
SX = (-13.4, -8.9, -4.4, 4.4, 8.9, 13.4); SY = [-5.5 - 4.7 * k for k in range(7)]
def siege(r, c, f, **k): return f(**dict(dict(pos=[SX[c], SY[r] + 0.1], cap=0, assis=True, z=0.06), **k))
PUBLIC = {(0, 0): papi, (0, 1): mamie, (0, 3): directrice, (0, 4): facteur, (0, 5): boulangere, (1, 1): sport, (1, 3): maman, (1, 4): lea, (1, 5): ben, (1, 0): dex}
def salle(rangs=7, sauf=(), expr=None, fantome=False, tous=None, **over):
    """Le public : dix vrais persos devant, des copies derrière. over : nom de fonction -> options ; tous : options communes."""
    P_, CL_ = [], []; E = ["sourire", "gene", "inquiet", "espoir", "gene", "timide", "inquiet", "sourire", "gene", "espoir"]; n = 0
    for (r, c), f in PUBLIC.items():
        if r >= rangs or (r, c) in sauf: continue
        d = siege(r, c, f, expr=expr or E[n % 10], **dict(dict(tous or {}), **over.get(f.__name__, {}))); n += 1
        if fantome: d["fantome"] = True
        P_.append(d)
    ids = [d["id"] for d in P_]
    for r in range(rangs):
        for c in range(6):
            if (r, c) in PUBLIC or (r, c) in sauf or (r, c) in ((0, 2), (1, 2)): continue   # les places de Lou et de Tom
            CL_.append(dict({"type": "clone", "de": ids[(r * 5 + c * 3 + r // 2) % len(ids)], "pos": [SX[c], SY[r] + 0.1], "cap": 0}, **({"fantome": True} if fantome else {})))
    return P_, CL_
LOU_S = dict(pos=[SX[2], SY[0] + 0.1], cap=0, assis=True, z=0.12); TOM_S = dict(pos=[SX[2], SY[1] + 0.1], cap=0, assis=True, z=0.12)
# ---- bord de scène : Zoé (à gauche) et Lou (à droite) assis côte à côte, face à la salle
BZ, BL = [-2.15, 4.9], [2.15, 4.9]; PEND = {"Left Leg": [58, 0, -2], "Right Leg": [58, 0, 2]}
def zb(**k): return zoe(**dict(dict(pos=BZ, cap=-166, assis=True, z=1.55, jambes=PEND), **k))
def lb(**k): return lou(**dict(dict(pos=BL, cap=166, assis=True, z=1.55, jambes=PEND), **k))
ROSES = {"type": "roses_sol", "pos": [1.6, 9.2, ZS], "n": 16, "dims": [3.4, 1.3]}
MPIED = {"type": "micro_pied", "pos": [0.0, 7.0, ZS], "h": 4.5}

# ================= 0 « Dans cette ville, si tu mens à quelqu'un, il ne te voit plus jamais. Un seul mensonge, et pour lui, tu n'existes plus. »
scene(0, "il", "Un")
TAB = [{"type": "table", "pos": [0.0, -4.4, 0.1], "r": 1.9, "h": 2.5}, {"type": "gateau", "pos": [0.0, -4.4, 2.7], "t": 0.72}]
GM, GP = [-2.5, -2.0], [2.5, -2.0]
C0 = CC((0.0, -20.6, 5.0), (0.0, -2.4, 3.6), (0.0, -19.6, 5.0), f=26)
PL(0, 0, SAL, IJ, C0, [mamie(pos=GM, cap=-150, expr=[[0, "colere"], [0.6, "curieux"]], bras={"Right Arm": [70, 0, 30], "Left Arm": [-18, 0, 34]}), papic(pos=GP, cap=158, expr=[[0, "gene"], [0.5, "siffle"]], tete=NON, bras={"Left Arm": [64, 0, 30], "Right Arm": [64, 0, -30]})],
   props=TAB + [dit(C0, "C'est pas moi !", 0.0, sx=0.12, sy=0.74, D=8.0, px=110, larg=0.72, queue=1)])
C1 = CC((0.0, -19.6, 5.0), (0.0, -2.4, 3.6), (0.0, -18.0, 5.0), f=26)
PL(0, 1, SAL, IJ, C1, [mamie(pos=GM, cap=-158, expr=[[0, "curieux"], [0.2, "choc"], [0.6, "peur"]], tete=CHERCHE, bras={"Left Arm": [56, 0, 30], "Right Arm": [56, 0, -30]}), papic(pos=GP, cap=158, expr=[[0, "gene"], [0.25, "surpris"], [0.6, "choc"]], tete=[0, 0, 0], bras={"Left Arm": [88, 0, 14], "Right Arm": [88, 0, -14]}, **FV)],
   props=TAB + pouf(2.75, -2.2, 2.6, 0.03), fantome=K((0, 1.0), (0.06, 1.0), (0.24, 0.30), (1, 0.30)))
PL(0, 2, SAL, IJ, CC((0.2, -14.6, 5.9), (0.2, -2.0, 4.4), (0.1, -13.2, 5.9), f=26), [mamie(pos={"cles": [[0, [-2.6, -2.2]], [0.5, [-1.3, -3.2]], [1, [-1.3, -3.2]]]}, cap=K((0, -110), (0.5, -150), (0.7, 176), (1, 176)), expr=[[0, "inquiet"], [0.6, "peur"]], tete=CHERCHE, bras={"Right Arm": [34, 0, 14], "Left Arm": [34, 0, -14]}), papic(pos=[2.7, -1.0], cap=150, expr=[[0, "inquiet"], [0.5, "beant"]], bras=AGITE(5), **FV)], fantome=0.32)

# ================= 1 « Papi a dit à mamie : « Non, j'ai pas touché au gâteau. » Ça fait onze ans. Elle accuse toujours le chat. »
scene(1, "Ça", "Elle")
C3 = CC((0.5, -9.6, 5.6), (0.0, -2.0, 4.9), (0.35, -7.8, 5.5), f=28)
PL(1, 0, SAL, IJ, C3, [papic(pos=[0.0, -2.0], cap=178, parle=True, expr=[[0, "gene"], [0.5, "inquiet"]], tete=NON, bras={"Right Arm": K((0, [66, 0, 0]), (0.5, [96, 0, 30]), (1, [66, 0, 0])), "Left Arm": [-20, 0, 20]})], props=[etiq(C3, "IL Y A 11 ANS", 0.02, px=100, k=0.68, sy=0.80)])
CHAT = {"type": "chat", "pos": [3.9, 1.9, 2.3], "cap": 168, "t": 1.35}
PL(1, 1, SAL, IJ, CC((0.0, -17.5, 5.6), (0.0, 2.0, 4.0), (0.0, -16.8, 5.6), f=28), [mamie(pos=[-2.6, 1.9], cap=180, assis=True, z=0.35, expr="soupir"), papic(pos=[2.6, 1.9], cap=180, assis=True, z=0.35, expr="triste", bras={"Right Arm": salue(2)}, **FV)], fantome=0.4)
PL(1, 2, SAL, IJ, CC((1.0, -14.6, 5.8), (0.7, 1.9, 4.2), (1.15, -13.8, 5.7), f=27), [mamie(pos=[-1.3, 1.9], cap=-142, assis=True, z=0.35, expr=[[0, "colere"], [0.4, "furieux"]], parle=True, bras={"Left Arm": [88, 0, 8], "Right Arm": [30, 0, 0]}, tete=[0, 0, 16])], props=[dict(CHAT, pos=[3.4, 1.7, 2.3], tete=K((0, [0, 0, 0]), (0.3, [0, 0, 0]), (0.6, [-6, 0, 30]), (1, [-6, 0, 30])))])

# ================= 2 « Le maire, lui, a dit à toute la ville : « Je travaille beaucoup. » Depuis, on cherche le maire. »
scene(2, "Je", "Depuis")
MX, MY = 0.0, -13.0
def gens(**k): return [maman(pos=st(-1.35, -16.4), cap=-6, expr="sourire", **k), facteur(pos=st(1.45, -16.6), cap=8, expr="sourire", **k), lea(pos=st(-0.35, -18.6), cap=-4, expr="joie", echelle=0.9, **k)]
PL(2, 0, PLACE, J, C((0.7, -23.4, 6.6), (0.0, -13.0, 4.8), (0.5, -21.8, 6.4), f=27), [maire(pos=st(MX, MY), cap=180, z=1.9, expr=[[0, "fier"], [0.5, "sourire"]], parle=True, bras={"Right Arm": salue(3), "Left Arm": [40, 0, 0]})] + gens(), props=[{"type": "table", "pos": [0.0, MY * M, 0.0], "r": 3.0, "h": 1.8}, {"type": "confettis", "pos": [0.0, MY * M, 2.0], "dims": [16, 8, 12], "n": 46, "taille": 0.5}])
C7 = cam(MX, MY, 180, d=2.9, az=8, h=6.6, vh=6.0, f=28, fs=0, d2=2.4)
PL(2, 1, PLACE, J, C7, [maire(pos=st(MX, MY), cap=180, z=1.1, parle=True, expr=[[0, "fier"], [0.55, "clin"]], bras={"Right Arm": [70, 0, 46]})], props=[dit(C7, "Je travaille beaucoup !", 0.0, sy=0.85, D=6.5, px=90, larg=0.86)])
f8 = 0.1
PL(2, 2, PLACE, J, C((0.5, -23.6, 5.6), (0.0, -14.0, 4.4), (0.3, -22.2, 5.4), f=27), [maire(pos=st(0.35, -14.4), cap=178, expr=[[0, "inquiet"], [0.5, "beant"]], bras=AGITE(3), **FV), maman(pos=st(-1.35, -15.9), cap=-150, expr="inquiet", bras=VIS, tete=CHERCHE), facteur(pos=st(1.75, -15.9), cap=150, expr="curieux", bras=VIS, tete=TETE(0, -30, 30, -20))],
   props=[{"type": "avis", "pos": [-1.05 * M, -13.2 * M, 0.2], "cap": 172, "t": 1.15}], fantome=0.36)

# ================= 3 « Moi, c'est Lou, dix ans. Samedi, je veux monter dans la grande roue avec Zoé. »
scene(3, "Samedi")
C9 = CC((1.0, -26.5, 2.6), (0.0, 2.0, 7.2), (0.6, -25.2, 2.7), f=20)
PL(3, 0, FOI, J, C9, [lou(pos=[0.0, -14.6], cap=180, expr=[[0, "sourire"], [0.5, "joie"]], bras={"Right Arm": salue(2), "Left Arm": [10, 0, 0]})], props=[etiq(C9, "LOU, 10 ANS", 0.12, px=100, k=0.62, sy=0.80)])
NAC = {"type": "nacelle", "pos": [0.0, 0.0, 30.0], "coul": "#e2574c"}; ZN = 30.0
PL(3, 1, FOI, J, CC((1.0, -15.5, 35.6), (0.0, 0.0, 34.0), (-0.8, -13.4, 35.2), f=27), [zoe(pos=[-2.1, 0.6], cap=-166, assis=True, z=ZN, expr=[[0, "joie"], [0.5, "sourire"]], bras={"Right Arm": [150, 0, -10]}), lou(pos=[2.1, 0.6], cap=166, assis=True, z=ZN, expr=[[0, "timide"], [0.5, "joie"]], tete=[0, 0, 12])], props=[NAC, lum(0.0, -6.0, 35.0, 700, "#fff0e0"), {"type": "coeurs", "pos": [0.0, -1.0, 35.4], "dims": [3.0, 0.6, 4.0], "n": 7, "taille": 0.7}], roue=20.0)

# ================= 4 « Mais vendredi, Zoé chante au spectacle. Et Zoé chante… comment dire. L'an dernier, les pigeons ont changé de ville. »
scene(4, "Et", "comment", "L'an")
CZ_ = lambda d, d2, az, **k: cs(0.0, 8.0, 180, d, **dict(dict(az=az, h=4.9, vh=4.3, f=28, d2=d2), **k))
def zc(**k): return zoe(**dict(dict(pos=[0.0, 8.0], cap=180, z=ZS, main_d="micro", bras=MIC), **k))
PL(4, 0, SP, ISP, CC((0.0, -21.0, 8.4), (0.0, 8.0, 8.0), (0.0, -16.5, 8.0), f=27), [zc(expr=[[0, "timide"], [0.5, "espoir"]])])
PL(4, 1, SP, ISP, CZ_(2.9, 2.1, 6), [zc(expr=[[0, "ebloui"], [0.3, "beant"]], tete=K((0, [0, 0, 0]), (0.4, [14, 0, 14]), (0.7, [14, 0, -14]), (1, [16, 0, 0])), bras=dict(MIC, **{"Left Arm": K((0, [20, 0, 0]), (0.5, [110, 0, 40]), (1, [150, 0, 40]))}), cligne=False)], props=[notes(2.4, 7.4, 8.4, dims=(1.6, 1.0, 3.4), n=6, t=0.7), notes(-2.6, 7.4, 8.4, dims=(1.2, 1.0, 3.4), n=5, t=0.7)])
PL(4, 2, SP, ISP, CC((SX[2] + 0.9, 3.0, 6.4), (SX[2], SY[0], 4.1), (SX[2] + 0.6, 1.6, 6.2), f=28), [lou(**LOU_S, expr="ebloui", bras=OREILLES, cligne=False, saut=[0.08, 7.0])])
PIG = []
for k in range(5):
    y0 = -17.3 - 0.35 * (k % 2); x0 = 0.2 + 1.25 * k
    PIG.append({"type": "pigeon_valise", "pos": [0, 0, 0.3], "cap": 84, "t": 1.5, "couleur": ["#c8553d", "#3f8fc4", "#57a773", "#f2a93b", "#8e63c7"][k], "trajet": {"cles": [[q / 6, [(x0 - 1.9 * q / 6) * M, y0 * M, 0.3 + (0.35 if q % 2 else 0)]] for q in range(7)]}})
C14 = C((-0.1, -21.6, 3.4), (0.1, -16.4, 2.2), (-0.4, -21.0, 3.2), f=26)
PL(4, 3, PLACE, J, C14, [lea(pos=st(1.1, -14.6), cap=170, expr=[[0, "curieux"], [0.5, "surpris"]])], props=PIG + [{"type": "poteau", "pos": [-1.0 * M, -15.0 * M, 0.0], "fleches": [["AILLEURS", "#1f5fa8", 0]], "taille": 0.75}])

# ================= 5 « Et chaque année, après, elle demande à tout le monde : « Alors, c'était bien ? » Il y a deux ans, j'ai couru aux toilettes. L'an dernier, j'ai sauté par la fenêtre. Du rez-de-chaussée. Mais quand même. »
scene(5, "Alors", "Il", "L'an", "Du")
PL(5, 0, COU, IJ, CC((0.3, -19.5, 6.2), (-0.3, 0.0, 4.2), (0.2, -18.0, 6.0), f=25), [zoe(pos=[-0.9, -2.2], cap=K((0, -138), (0.45, -138), (0.6, -222), (1, -222)), expr=[[0, "espoir"], [0.6, "emerveille"]], bras={"Right Arm": [70, 0, 30], "Left Arm": [70, 0, -30]}), sport(pos=[3.1, 0.3], cap=128, expr=[[0, "gene"], [0.6, "siffle"]], tete=[10, 0, -30]), mamie(pos=[-4.3, 0.4], cap=-130, expr=[[0, "siffle"], [0.6, "gene"]], tete=[10, 0, 30])])
C16 = camS(0.0, -2.0, 180, d=2.7, az=0, h=4.9, vh=4.25, f=29, fs=0, d2=1.9)
PL(5, 1, COU, IJ, C16, [zoe(pos=[0.0, -2.0], cap=180, parle=True, expr="emerveille", tete=[0, 0, 10], bras={"Right Arm": [58, 0, 34], "Left Arm": [58, 0, -34]}, cligne=False)], props=[dit(C16, "Alors, c'était bien ?", 0.0, sy=0.86, D=6.0, px=96, larg=0.86)])
C17 = CC((1.2, -14.6, 6.0), (1.6, 3.0, 4.6), (1.8, -11.6, 5.8), (3.0, 4.0, 4.6), f=25)
PL(5, 2, COU, IJ, C17, [lou(pos={"cles": [[0, [-3.0, -3.0]], [0.55, [4.4, 3.4]], [0.85, [5.0, 9.2]], [1, [5.0, 9.2]]]}, court=True, expr="peur"), zoe(pos=[-3.4, 1.2], cap=-110, expr=[[0, "espoir"], [0.6, "triste"]], bras={"Right Arm": [96, 0, 0]})], props=[etiq(C17, "IL Y A 2 ANS", 0.0, px=100, k=0.62, sy=0.80)])
C18 = CC((-4.4, -19.5, 5.0), (-6.0, 0.0, 5.0), (-4.8, -17.6, 4.6), f=26); f18 = 0.62
PL(5, 3, FAC, J, C18, [lou(pos={"cles": [[0, [-6.0, 3.0]], [0.30, [-6.0, 0.4]], [f18, [-6.0, -3.6]], [1, [-6.0, -3.6]]]}, cap=180, glisse=True, z=K((0, 0.6), (0.18, 1.0), (0.42, 5.4), (f18, 0.3), (0.72, 0.0), (1, 0.0)), expr=[[0, "determine"], [0.3, "beant"]], bras=[[0, {"Left Arm": [150, 0, 20], "Right Arm": [150, 0, -20]}]], jambes={"Left Leg": K((0, [60, 0, 0]), (f18, [0, 0, 0])), "Right Leg": K((0, [30, 0, 0]), (f18, [0, 0, 0]))})], props=[etiq(C18, "L'AN DERNIER", 0.0, px=92, k=0.72, sy=0.80)])
C19 = CC((-5.8, -18.6, 4.6), (-6.0, -1.0, 5.2), (-5.9, -16.0, 4.8), f=26)
PL(5, 4, FAC, J, C19, [lou(pos=[-4.1, -4.3], cap=176, penche=0, expr=[[0, "gene"], [0.35, "fier"], [0.7, "peur"]], tete=K((0, [0, 0, 0]), (0.6, [0, 0, 0]), (0.8, [16, 0, -34])), bras=HANCHES), zoe(pos=[-7.7, 1.5], cap=170, z=K((0, 0.2), (0.45, 0.2), (0.7, 1.7), (1, 1.7)), expr="espoir", bras={"Left Arm": [70, 0, 0], "Right Arm": [70, 0, 0]})])

# ================= 6 « Et puis, il y a Tom. Tom ment comme il respire. Ses profs ne le voient plus. Zéro devoir depuis le CE2. Et lui aussi, il a deux tickets pour la grande roue. »
scene(6, ("Tom", 1), "Ses", "Zéro", ("Et", 1))
C20 = C((0.5, -19.6, 3.6), (0.0, -13.0, 4.4), (0.3, -17.6, 3.8), f=27)
PL(6, 0, PLACE, J, C20, [tom(pos={"cles": [[0, st(0.0, -11.2)], [0.6, st(0.0, -13.4)], [1, st(0.0, -13.4)]]}, cap=180, expr=[[0, "fier"], [0.6, "malicieux"]], bras=[[0, {}], [0.6, HANCHES]])], props=[etiq(C20, "TOM", 0.25, px=120, k=0.4, sy=0.80)])
C21 = cam(0.0, -13.4, 180, d=4.6, az=-6, h=4.6, vh=3.8, f=26, fs=0, d2=4.2)
PL(6, 1, PLACE, J, C21, [tom(pos=st(-0.62, -13.4), cap=-140, parle=True, expr=[[0, "fier"], [0.5, "malicieux"]], bras={"Right Arm": K((0, [30, 0, 0]), (0.4, [160, 0, 0]), (1, [160, 0, 0]))}), lea(pos=st(0.72, -13.4), cap=140, expr=[[0, "curieux"], [0.5, "emerveille"]])], props=[dit(C21, "Mon père est astronaute.", 0.08, sy=0.84, D=8.0, px=84, larg=0.88)])
AS = dict(assis=True, sans_cartable=True, cap=0)
def eleves(): return [lea(pos=[4.0, 2.0], expr="curieux-g", tete=[0, 0, 26], **AS), ben(pos=[-8.6, 2.0], expr="rire", tete=[0, 0, -26], **AS)]
C22 = CC((-3.35, 11.5, 6.9), (-2.1, 0.6, 4.3), (-3.2, 10.6, 6.8), f=22)
PL(6, 2, CL, INT, C22, [prof(pos=[0.1, 0.4], cap=12, parle=True, expr=[[0, "curieux"], [0.5, "inquiet"]], tete=TETE(0, 24, 30, -24, 10), bras={"Left Arm": [58, 0, -24]}), tom(pos=[-4.0, 2.0], expr=[[0, "joie"], [0.5, "rire"]], bras={"Left Arm": K(*[(q / 6, [160, 0, 24 if q % 2 else -8]) for q in range(7)])}, **AS, **FV)], props=[dit(C22, "Tom ? Absent.", 0.05, sx=-0.1, sy=0.84, D=7.0, px=110, larg=0.7)], fantome=0.5)
PL(6, 3, CL, INT, CC((-2.2, 10.6, 5.8), (-4.2, 1.6, 4.0), (-2.8, 8.6, 5.6), f=27), [tom(pos=[-4.0, 2.0], expr=[[0, "fier"], [0.5, "clin"]], penche=-8, bras={"Left Arm": [170, 0, -52], "Right Arm": [170, 0, 52]}, **AS)] + eleves())
C24 = CC((1.2, -25.0, 2.5), (0.4, 2.0, 5.5), (0.8, -23.4, 2.7), f=21)
PL(6, 4, FOI, J, C24, [tom(pos=[1.5, -11.4], cap=176, main_d="tickets", expr=[[0, "malicieux"], [0.55, "clin"]], bras={"Right Arm": K((0, [60, 0, 0]), (0.3, [118, 0, -20]), (1, [118, 0, -20])), "Left Arm": HANCHES["Left Arm"]})])

# ================= 7 « Mercredi, je m'entraîne devant le miroir. « Zoé, c'était… fort. » »
scene(7, "Zoé")
MIR = {"type": "miroir_pied", "pos": [0.9, 2.6, 0.12], "cap": 180}
C25 = CC((-0.6, -12.4, 5.8), (0.0, 1.0, 4.3), (-0.4, -11.0, 5.8), f=26)
REF = {"type": "clone", "de": "lou", "pos": [0.9, 4.5], "cap": 180}
PL(7, 0, GR, IJ, C25, [lou(pos=[-2.1, -1.0], cap=-32, expr=[[0, "determine"]], bras=HANCHES)], props=[MIR, REF, etiq(C25, "MERCREDI", 0.02, px=110, k=0.54, sy=0.80)], jour=True)
C26 = CC((0.5, -5.2, 5.0), (0.9, 3.4, 4.6), (0.7, -3.9, 5.0), f=30); f26 = TK(7, 1, "fort")
PL(7, 1, GR, IJ, C26, [lou(pos=[-12.0, -30.0], cap=0, parle=True, expr=[[0, "espoir"], [0.4, "pensif"], [f26, "ebloui"]], tete=K((0, [0, 0, 0]), (0.4, [8, 0, 14]), (f26, [0, 0, 0])), bras={"Right Arm": K((0, [30, 0, 0]), (0.4, [130, 0, 40]), (f26, [84, 0, 0]))})], props=[MIR, REF], jour=True)

# ================= 8 « Jeudi, je m'entraîne sur mamie. « C'était… long ? » Le chat fait non de la tête. »
scene(8, "C'était…", "Le")
C27 = CC((1.6, -14.6, 5.9), (0.2, 0.6, 4.2), (1.4, -13.4, 5.8), f=26)
PL(8, 0, SAL, IJ, C27, [mamie(pos=[-2.6, 1.9], cap=-170, assis=True, z=0.35, expr="sourire", tete=[0, 0, 20]), lou(pos=[1.9, -1.6], cap=108, expr=[[0, "gene"], [0.5, "determine"]], bras={"Right Arm": [60, 0, 30], "Left Arm": [20, 0, 0]}, tete=[0, 0, 20])], props=[dict(CHAT, pos=[4.3, 2.0, 2.3]), etiq(C27, "JEUDI", 0.02, px=110, k=0.42, sy=0.80)])
C28 = camS(0.0, -2.4, 180, d=2.8, az=-8, h=4.8, vh=4.1, f=29, fs=0, d2=2.3); f28 = TK(8, 1, "long")
PL(8, 1, SAL, IJ, C28, [lou(pos=[0.0, -2.4], cap=180, parle=True, expr=[[0, "pensif"], [f28, "peur"]], tete=K((0, [0, 0, 12]), (f28, [0, 0, -8])), bras={"Left Arm": K((0, [30, 0, 0]), (f28, [84, 0, 50])), "Right Arm": K((0, [30, 0, 0]), (f28, [84, 0, -50]))})])
PL(8, 2, SAL, IJ, CC((1.5, -10.6, 5.6), (1.0, 1.9, 4.2), (1.3, -8.6, 5.4), f=29), [mamie(pos=[-2.7, 1.9], cap=-160, assis=True, z=0.35, expr="inquiet")], props=[dict(CHAT, pos=[1.3, 1.5, 2.3], cap=176, t=1.5, non=True)])

# ================= 9 « Vendredi, dix-huit heures. Deux cents personnes dans la salle. Zoé entre. Elle regarde les chaises, et elle baisse les yeux. »
scene(9, "Deux", ("Zoé", 0), "Elle")
C30 = CC((6.0, -27.0, 5.6), (4.0, 0.0, 6.6), (6.4, -24.5, 5.6), f=23)
PL(9, 0, FAC, SOIR, C30, [maman(pos=[[1.2, -12.0], [4.6, -8.0]], lineaire=True, expr="sourire"), lea(pos=[[10.2, -11.0], [8.6, -5.6]], lineaire=True, expr="joie"), facteur(pos=[[6.6, -6.0], [7.9, 1.0]], lineaire=True, expr="sourire")], props=[heure(C30, "18:00", 0.05), lum(8.0, -4.0, 7.0, 900, "#ffd08a")])
p_, c_ = salle(expr=None)
PL(9, 1, SP, ISP, CC((2.4, 6.6, 11.6), (0.0, -14.0, 3.4), (1.2, 4.6, 10.8), f=20), p_ + [lou(**LOU_S, expr="inquiet"), tom(**TOM_S, expr="malicieux")], props=c_)
PL(9, 2, SP, ISP, CC((0.0, -9.0, 7.4), (0.6, 9.0, 7.0), (0.0, -7.6, 7.4), f=27), [zoe(pos={"cles": [[0, [6.6, 11.4]], [0.85, [0.0, 8.0]], [1, [0.0, 8.0]]]}, z=ZS, main_d="micro", cap=K((0, 118), (0.7, 118), (0.9, 180), (1, 180)), expr="timide")])
f32 = TK(9, 3, "baisse")
PL(9, 3, SP, ISP, CZ_(2.8, 2.0, -6), [zc(expr=[[0, "espoir-g"], [0.25, "espoir-d"], [0.5, "triste"], [f32, "triste-bas"]], tete=K((0, [0, 0, 24]), (0.25, [0, 0, -24]), (0.5, [0, 0, 0]), (f32, [0, 0, 0]), (min(0.98, f32 + 0.16), [-18, 0, 0])), bras={"Right Arm": [40, 0, 20]}, cligne=False)])

# ================= 10 « Puis elle chante. Un projecteur explose. Le prof de musique pleure. Pas de joie. »
scene(10, "Un", "Le")
PL(10, 0, SP, ISP, CC((0.5, -10.0, 6.6), (0.0, 8.0, 7.6), (0.2, -7.4, 6.6), f=27), [zc(expr="beant", tete=[14, 0, 0], bras=dict(MIC, **{"Left Arm": [150, 0, 40]}), cligne=False)], props=[notes(0.0, 6.4, 7.6, n=12, t=0.9)])
f34 = TK(10, 1, "explose"); PX_ = [3.0, 6.2, 12.0]
PL(10, 1, SP, ISP, CC((0.6, -7.8, 6.6), (1.6, 7.0, 8.2), (0.8, -6.8, 6.6), f=24), [zc(expr=[[0, "beant"], [f34 + 0.12, "surpris-h"]], tete=K((0, [12, 0, 0]), (f34, [12, 0, 0]), (min(0.97, f34 + 0.2), [26, 0, -24])))],
   props=[{"type": "projecteur", "pos": PX_, "cap": 20, "t": 0.85, "disparait": f34 + 0.02}, {"type": "projecteur", "pos": PX_, "cap": 34, "t": 0.85, "allume": False, "apparait": f34 + 0.02}, eclat([PX_[0], PX_[1] - 1.4, PX_[2] - 0.4], f34, 3.4, 0.16), eclat([PX_[0] - 1.2, PX_[1] - 1.6, PX_[2] - 1.5], f34 + 0.05, 1.8, 0.16)] + [eclat([PX_[0] + a_, PX_[1] - 1.7, PX_[2] - b_], f34 + c_, t_, 0.2) for a_, b_, c_, t_ in ((1.5, 1.2, 0.03, 1.4), (-1.9, 0.4, 0.06, 1.1), (0.5, 2.6, 0.08, 1.2), (-0.8, 3.3, 0.12, 0.9), (1.9, 2.5, 0.14, 0.8))] + [notes(0.0, 6.4, 7.6, n=8)])
f35 = TK(10, 2, "Pas")
PL(10, 2, SP, ISP, CC((SX[3] + 2.6, 4.6, 6.8), (SX[3] + 0.2, SY[0], 4.2), (SX[3] + 2.2, 3.0, 6.6), f=27), [siege(0, 3, musique, expr=[[0, "triste"], [0.2, "pleure"]], tete=K((0, [0, 0, 0]), (f35, [0, 0, 0]), (f35 + 0.1, [0, 0, 20]), (f35 + 0.22, [0, 0, -20]), (min(1, f35 + 0.34), [0, 0, 0])), bras={"Left Arm": [66, 0, -30], "Right Arm": [66, 0, 30]}, cligne=False), siege(0, 4, facteur, expr="ebloui", bras=OREILLES), siege(1, 3, maman, expr="peur", bras=OREILLES)])

# ================= 11 « Dernière note. Tom court plus vite que moi. Il monte sur scène avec cinquante roses. « Zoé, c'était magnifique ! » »
scene(11, "Tom", "Il", "Zoé")
PL(11, 0, SP, ISP, CZ_(3.6, 3.1, 0, h=3.4, vh=4.2), [zc(expr="beant", tete=[16, 0, 0], bras=dict(MIC, **{"Left Arm": [160, 0, 50]}), cligne=False)], props=[notes(0.0, 6.6, 8.4, n=6)])
PL(11, 1, SP, ISP, CC((0.0, 3.0, 6.6), (0.0, -14.0, 4.0), (0.0, 3.4, 6.8), f=24), [tom(pos=[[0.9, -20.0], [-0.6, -3.0]], lineaire=True, court=True, main_d="roses", bras={"Right Arm": [62, 0, 0]}, expr="malicieux"), lou(pos=[[-1.4, -17.0], [-1.6, -10.4]], lineaire=True, court=True, expr=[[0, "determine"], [0.4, "peur"]])] + [siege(0, 3, directrice, expr="surpris"), siege(1, 3, maman, expr="curieux"), siege(1, 1, sport, expr="surpris"), siege(0, 1, mamie, expr="curieux")], props=[dict({"type": "clone", "de": d, "pos": [SX[c], SY[r] + 0.1], "cap": 0}) for d, r, c in (("maman", 2, 2), ("sport", 2, 3), ("mamie", 3, 3), ("directrice", 3, 2), ("sport", 4, 2), ("maman", 4, 3), ("mamie", 2, 1), ("directrice", 2, 4))])
ZT, TT = [-2.0, 8.4], [2.3, 8.4]
def zt(**k): return zoe(**dict(dict(pos=ZT, cap=-146, z=ZS), **k))
def tt(**k): return tom(**dict(dict(pos=TT, cap=146, z=ZS), **k))
PL(11, 2, SP, ISP, CC((1.2, -11.0, 7.2), (0.8, 8.4, 6.8), (0.9, -9.4, 7.2), f=27), [zt(expr=[[0, "surpris"], [0.5, "emerveille"]]), tom(pos={"cles": [[0, [11.0, 3.6]], [0.7, TT], [1, TT]]}, cap=K((0, 75), (0.6, 75), (0.8, 146), (1, 146)), z=K((0, 1.4), (0.14, ZS), (1, ZS)), court=True, main_d="roses", bras={"Right Arm": [64, 0, 6]}, expr=[[0, "joie"], [0.7, "malicieux"]])])
C39 = cs(0.1, 8.4, 180, 4.6, az=0, h=4.8, vh=3.9, f=27, d2=4.2); f39 = TK(11, 3, "magnifique")
PL(11, 3, SP, ISP, C39, [zt(expr=[[0, "espoir"], [f39, "emerveille"]], bras={"Right Arm": [60, 0, 30], "Left Arm": [60, 0, -30]}), tt(main_d="roses", bras={"Right Arm": [62, 0, 10], "Left Arm": K((0, [20, 0, 0]), (f39, [120, 0, 50]))}, parle=True, expr=[[0, "fier"], [f39, "joie"]])], props=[dit(C39, "C'était magnifique !", max(0.0, f39 - 0.06), sy=0.86, D=8.0, px=92, larg=0.84, queue=1)])

# ================= 12 « Pouf. Les roses tombent par terre. Zoé regarde à travers lui. « Tom ? » »
scene(12, ("Zoé", 0))
f40 = TK(12, 0, "Pouf"); RB = [1.45, 6.0, ZS + 2.5]
PL(12, 0, SP, ISP, cs(0.1, 8.4, 180, 4.6, az=0, h=4.8, vh=3.6, f=26, d2=4.3, vh2=3.0), [zt(expr=[[0, "emerveille"], [f40 + 0.06, "surpris"], [0.6, "choc"]], bras={"Right Arm": [60, 0, 30], "Left Arm": [60, 0, -30]}, tete=K((0, [0, 0, 0]), (0.5, [0, 0, 0]), (0.75, [-16, 0, 0]))), tt(bras={"Right Arm": [80, 0, 12], "Left Arm": [84, 0, 10]}, expr=[[0, "joie"], [f40 + 0.1, "surpris"], [0.6, "choc"]], tete=K((0, [0, 0, 0]), (0.5, [0, 0, 0]), (0.7, [-22, 0, 0])), **FV)],
   props=[{"type": "bouquet", "pos": RB, "trajet": {"cles": [[0, RB], [f40 + 0.12, RB], [f40 + 0.34, [RB[0], RB[1] - 0.3, ZS + 0.7]], [1, [RB[0], RB[1] - 0.3, ZS + 0.7]]]}, "disparait": f40 + 0.33}, {"type": "roses_sol", "pos": [1.0, 6.2, ZS], "n": 16, "dims": [2.3, 1.1], "apparait": f40 + 0.30}] + pouf(TT[0], TT[1] - 0.8, ZS + 2.6, f40, 26, 1.0), fantome=K((0, 1.0), (f40, 1.0), (f40 + 0.12, 0.42), (1, 0.42)))
ROS2 = {"type": "roses_sol", "pos": [1.0, 6.2, ZS], "n": 16, "dims": [2.3, 1.1]}
PL(12, 1, SP, ISP, cs(0.2, 8.4, 180, 4.1, az=4, h=5.0, vh=4.0, f=26, d2=3.7), [zt(pos=[-1.9, 8.6], cap=-150, expr=[[0, "surpris"], [0.5, "inquiet"], [0.8, "triste"]], tete=K((0, [0, 0, 0]), (0.3, [0, 0, 26]), (0.55, [0, 0, -26]), (0.8, [0, 0, 0]))), tt(pos=[2.5, 7.9], cap=140, bras={"Left Arm": K(*[(q / 8, [150, 0, 40 if q % 2 else 4]) for q in range(9)])}, expr=[[0, "inquiet"], [0.5, "peur"]], **FV)], props=[ROS2], fantome=0.42)

# ================= 13 « Il saute, il crie, il agite les bras. Elle ne le verra plus jamais. »
scene(13, "Elle")
PL(13, 0, SP, ISP, CC((0.0, -7.0, 7.0), (0.2, 8.0, 7.2), (0.0, -5.8, 7.0), f=27), [zt(pos=[-2.1, 8.6], cap=180, expr="triste", tete=[-6, 0, 0]), tt(pos=[2.1, 7.6], cap=150, saut=[1.5, 2.6], bras=AGITE(5), expr=[[0, "beant"]], cligne=False, **FV)], props=[ROS2], fantome=0.45)
PL(13, 1, SP, ISP, CC((1.2, -5.4, 7.4), (1.0, 8.4, 6.7), (0.9, -4.4, 7.3), f=28), [zoe(pos=[[0.0, 8.9], [-2.4, 9.5]], lineaire=True, z=ZS, cap=150, expr="triste", tete=[-10, 0, 0]), tt(pos=[2.5, 7.4], cap=160, expr=[[0, "triste"], [0.5, "pleure"]], tete=[-10, 0, 0], bras={"Left Arm": [0, 0, 0]}, **FV)], props=[ROS2], fantome=K((0, 0.45), (1, 0.3)))

# ================= 14 « C'est mon tour. Si je mens, je disparais. Si je dis la vérité, la grande roue, je la fais tout seul. »
scene(14, ("Si", 1))
f44 = TK(14, 0, "disparais")
PUB14 = [siege(0, 3, directrice, expr="inquiet"), siege(1, 1, sport, expr="inquiet"), siege(1, 3, maman, expr="espoir"), siege(1, 4, lea, expr="inquiet")]; CL14 = [{"type": "clone", "de": ("maman", "sport", "lea", "directrice")[(r_ * 3 + c_) % 4], "pos": [SX[c_], SY[r_] + 0.1], "cap": 0} for r_ in range(2, 7) for c_ in range(6)]
PL(14, 0, SP, ISP, CC((0.5, 0.5, 5.4), (0.0, -9.0, 4.2), (0.3, -1.6, 5.2), f=27), [lou(pos=[0.0, -9.0], cap=0, expr=[[0, "determine"], [0.35, "inquiet"], [f44, "peur"]], tete=K((0, [0, 0, 0]), (f44, [0, 0, 0]), (min(0.96, f44 + 0.18), [-20, 0, 0])), bras={"Left Arm": K((0, [0, 0, 0]), (f44, [60, 0, -10])), "Right Arm": K((0, [0, 0, 0]), (f44, [60, 0, 10]))}, **FV)] + PUB14, props=CL14, fantome=K((0, 1.0), (f44 - 0.02, 1.0), (min(0.98, f44 + 0.14), 0.36), (1, 0.36)))
PL(14, 1, FOI, SOIR, CC((1.4, -19.0, 36.0), (0.0, 0.0, 33.8), (2.6, -23.0, 37.0), f=26), [lou(pos=[2.1, 0.6], cap=170, assis=True, z=ZN, expr=[[0, "triste"], [0.5, "soupir"]], tete=K((0, [0, 0, 0]), (0.5, [0, 0, -30]), (1, [0, 0, -30])))], props=[NAC, lum(0.0, -5.0, 36.0, 900, "#ffd8b0")], roue=20.0)

# ================= 15 « Je monte. Zoé est assise au bord de la scène. Elle me sourit. « T'es gentil d'être venu, Lou. Il n'y a jamais personne. » »
scene(15, "Elle", "Il")
PL(15, 0, SP, ISP, CC((1.3, -17.5, 7.8), (1.2, 5.0, 6.0), (0.7, -15.0, 7.4), (0.5, 5.0, 6.0), f=26), [zb(expr="triste", tete=[-12, 0, 0]), lou(pos={"cles": [[0, [9.0, 6.0]], [0.12, [7.6, 7.0]], [1, [2.9, 6.6]]]}, z=K((0, 2.2), (0.1, ZS), (1, ZS)), expr="inquiet")], props=[ROSES])
CZB = lambda d, d2, az, **k: cs(BZ[0], BZ[1], -166, d, z=1.55, **dict(dict(az=az, h=4.9, vh=4.2, f=28, d2=d2), **k))
CLB = lambda d, d2, az, **k: cs(BL[0], BL[1], 166, d, z=1.55, **dict(dict(az=az, h=4.9, vh=4.2, f=28, d2=d2), **k))
PL(15, 1, SP, ISP, CZB(2.9, 2.5, 10), [zb(parle=True, expr=[[0, "triste"], [0.2, "timide"], [0.6, "sourire"]], tete=K((0, [0, 0, 0]), (0.3, [0, 0, 18]), (1, [0, 0, 18])))], props=[ROSES])
C48 = CC((0.0, -11.4, 7.4), (0.0, 4.6, 5.5), (0.0, -10.2, 7.2), f=27)
PL(15, 2, SP, ISP, C48, [zb(parle=True, expr=[[0, "soupir"], [0.5, "triste"]], tete=K((0, [0, 0, 0]), (0.5, [0, 0, 0]), (1, [-8, 0, 0]))), lb(expr=[[0, "timide"], [0.5, "surpris"]], tete=[0, 0, -24])], props=[ROSES])

# ================= 16 « Jamais personne ? Je me retourne. Deux cents personnes nous regardent. »
scene(16, "Je")
PL(16, 0, SP, ISP, CLB(2.7, 2.1, -8), [lb(parle=True, expr=[[0, "surpris"], [0.35, "curieux"], [0.8, "choc"]], tete=K((0, [0, 0, -26]), (0.7, [0, 0, -20]), (1, [0, 0, 16])))])
FIXE = {"expr": "inquiet"}
p_, c_ = salle(expr="choc")
PL(16, 1, SP, ISP, CC((0.1, 15.5, 11.8), (0.3, -12.0, 3.7), (0.3, 14.4, 11.3), f=20), p_ + [zb(expr="triste"), lb(expr="choc", cap=K((0, 130), (0.3, 180), (1, 180))), tom(**TOM_S, expr="surpris")], props=c_)

# ================= 17 « La directrice. Le facteur. La boulangère. Ils sont là tous les ans. Et tous les ans, ils lui disent : « Bravo ! » »
scene(17, "Ils", ("Et", 0))
f52, f53 = TK(17, 0, "Le"), TK(17, 0, "La", 1)
C52 = {"de": [[SX[3] + 0.2, 3.4, 6.2], [SX[3], SY[0], 4.4]], "cles": [[q, [[x + 0.2, 3.4, 6.2], [x, SY[0], 4.4]]] for q, x in ((0, SX[3]), (f52 - 0.05, SX[3] + 0.3), (f52 + 0.06, SX[4] - 0.2), (f53 - 0.05, SX[4] + 0.2), (f53 + 0.06, SX[5] - 0.2), (1, SX[5]))], "focale": 29, "fstop": 0}
PL(17, 0, SP, ISP, C52, [siege(0, 3, directrice, expr=[[0, "siffle"]], tete=[4, 0, 14]), siege(0, 4, facteur, expr=[[0, "peur"]], tete=[13, 0, -8]), siege(0, 5, boulangere, expr="inquiet", tete=K((0, [0, 0, 0]), (f53, [0, 0, 0]), (1, [-8, 0, 16]))), siege(1, 3, maman, expr="gene"), siege(1, 4, lea, expr="gene"), siege(1, 5, ben, expr="gene")],
   props=[etiq(C52, "LA DIRECTRICE", 0.0, px=78, k=0.7, sy=0.82, fin=f52 - 0.01), etiq(C52, "LE FACTEUR", f52, px=92, k=0.68, sy=0.83, fin=f53 - 0.01), etiq(C52, "LA BOULANGÈRE", f53, px=70, k=0.7, sy=0.80)])
p_, c_ = salle(expr="gene", tous=dict(tete=[7, 0, 8]))
PL(17, 1, SP, ISP, CC((9.6, 6.6, 9.0), (8.8, -10.0, 3.0), (8.4, 5.6, 8.7), f=22), p_, props=c_)
f54 = TK(17, 2, "Bravo"); C54 = CC((0.2, -18.6, 6.0), (0.0, 0.0, 3.2), (0.1, -17.4, 5.9), f=25)
PL(17, 2, COU, IJ, C54, [zoe(pos=[0.0, -3.6], cap=180, echelle=0.92, expr=[[0, "espoir"], [f54, "surpris"], [min(0.97, f54 + 0.22), "triste"]], bras={"Left Arm": [40, 0, -30], "Right Arm": [40, 0, 30]}, tete=K((0, [0, 0, 0]), (f54, [0, 0, 20]), (1, [0, 0, -20]))), directrice(pos=[-3.6, 1.0], cap=-160, expr="joie", parle=True, bras=JOIE, **FV), facteur(pos=[0.2, 2.6], cap=180, expr="rire", parle=True, bras=JOIE, **FV), boulangere(pos=[3.7, 1.0], cap=160, expr="joie", parle=True, bras=JOIE, **FV)],
   props=[dit(C54, "Bravo !", max(0.0, f54 - 0.34), sx=-0.45, sy=0.86, D=8.0, px=110, larg=0.46), dit(C54, "Bravo !", max(0.0, f54 - 0.2), sx=0.45, sy=0.72, D=8.0, px=110, larg=0.46, queue=1)] + pouf(-3.9, -0.4, 3.0, f54 + 0.02, 14) + pouf(4.1, -0.4, 3.0, f54 + 0.02, 14), fantome=K((0, 1.0), (f54, 1.0), (min(0.97, f54 + 0.2), 0.22), (1, 0.22)))

# ================= 18 « Alors elle, depuis trois ans, elle chante devant des chaises vides. »
scene(18, ("elle", 1))
p_, c_ = salle(expr="sourire", fantome=True)
PL(18, 0, SP, ISP, CC((0.0, 15.6, 10.4), (0.0, -12.0, 4.8), (0.0, 14.9, 10.2), f=22), p_ + [zoe(pos=[0.0, 7.4], cap=180, z=ZS, main_d="micro", bras=MIC, expr="sourire")], props=c_, fantome=K((0, 1.0), (0.3, 1.0), (0.95, 0.0), (1, 0.0)))
PL(18, 1, SP, ISP, CC((0.0, -24.0, 7.0), (0.0, 8.0, 6.6), (0.0, -28.5, 7.4), f=25), [zc(parle=True, expr="triste", tete=[-6, 0, 0])])

# ================= 19 « Dans la salle, tout le monde me fait signe : dis oui. Même Tom. »
scene(19, "Même")
SIGNE = {"Right Arm": K(*[(q / 6, [150, 0, -16 if q % 2 else 10]) for q in range(7)])}
TOM_L = dict(TOM_S, pos=[SX[2], SY[0] + 0.1])
OUI = K(*[(q / 8, [-14 if q % 2 else 8, 0, 0]) for q in range(9)])
p_, c_ = salle(rangs=5, expr="peur", tous=dict(tete=OUI, bras=SIGNE)); C57 = CC((-7.0, 7.6, 9.2), (-8.0, -10.5, 2.9), (-6.6, 6.2, 8.9), f=22); f57 = TK(19, 0, "dis")
PL(19, 0, SP, ISP, C57, p_ + [tom(**TOM_L, expr="inquiet", bras=SIGNE, tete=OUI)], props=c_ + [dit(C57, "Dis oui !", f57 - 0.03, sy=0.84, D=8.0, px=130, larg=0.6)])
PL(19, 1, SP, ISP, CC((SX[2] + 0.7, 5.0, 6.4), (SX[2], SY[0], 4.1), (SX[2] + 0.5, 3.4, 6.2), f=28), [tom(**TOM_L, expr="peur", bras={"Left Arm": [150, 0, -20], "Right Arm": [150, 0, 20]}, tete=OUI)])

# ================= 20 « Zoé me prend la main. « Il ne me reste que toi. Alors dis-moi la vérité. C'était bien ? » »
scene(20, "Il", "Alors")
MZ_, ML_ = {"Left Arm": [44, 0, 14]}, {"Right Arm": [44, 0, -14]}
PL(20, 0, SP, ISP, CC((0.2, -12.0, 7.2), (0.0, 4.6, 5.2), (0.1, -10.0, 7.0), f=28), [zb(expr=[[0, "triste"], [0.5, "timide"]], bras={"Left Arm": K((0, [10, 0, 0]), (0.5, [44, 0, 14]), (1, [44, 0, 14]))}, tete=[0, 0, 20]), lb(expr=[[0, "inquiet"], [0.5, "surpris-bas"]], bras=ML_, tete=[-6, 0, -20])], props=[ROSES])
PL(20, 1, SP, ISP, CZB(2.7, 2.4, 8), [zb(parle=True, expr=[[0, "timide"], [0.5, "espoir"]], tete=[0, 0, 16], bras=MZ_)], props=[ROSES])
f61 = TK(20, 2, "C'était")
PL(20, 2, SP, ISP, CZB(2.4, 1.6, 4, vh=3.9, vh2=4.0), [zb(parle=True, expr=[[0, "triste"], [f61, "espoir"]], tete=[0, 0, 12], bras=MZ_, cligne=False)], props=[ROSES])

# ================= 21 « Je la regarde. Je respire. « Zoé, c'était… » »
scene(21, "Zoé")
PL(21, 0, SP, ISP, CLB(2.6, 2.2, -6, vh=4.0), [lb(expr=[[0, "peur"], [0.5, "concentre"]], tete=K((0, [0, 0, -10]), (0.5, [8, 0, 0]), (1, [0, 0, -12])), penche=K((0, 0), (0.5, -5), (1, 2)), bras=ML_)], props=[ROSES])
f64 = TK(21, 1, "c'était…")
PL(21, 1, SP, ISP, CLB(2.2, 1.25, -4, vh=3.9, vh2=4.15), [lb(parle=True, expr=[[0, "espoir"], [f64, "inquiet"], [min(0.9, f64 + 0.3), "determine"]], tete=[0, 0, -12], bras=ML_, cligne=False)], props=[ROSES])

def SO(i, frac, son, niveau=-27, ton=0):
    d = dict(plan=i, frac=round(frac, 3), son=son, niveau=niveau); av = {"bulle": 0.12, "bulle2": 0.05}.get(son)
    if ton: d["ton"] = ton
    if av: d["avance"] = av
    return d
SONS = [SO(0, 0.02, "bulle", -28), SO(0, 0.5, "question2", -30, -2), SO(1, 0.03, "e10_disparait", -26), SO(2, 0.25, "question2", -28.5, 2), SO(3, 0.04, "etiquette", -28), SO(3, 0.45, "oups2", -28.5), SO(4, 0.35, "clin2", -29.5, -3), SO(5, 0.55, "e10_chat", -28),
        SO(6, 0.05, "tinte2", -28.5), SO(7, 0.03, "bulle", -28, -2), SO(8, 0.25, "e10_disparait", -28, -2), SO(8, 0.6, "question2", -29.5),
        SO(9, 0.2, "etiquette", -28, 2), SO(10, 0.2, "coeur2", -28.5), SO(11, 0.15, "souffle3", -30), SO(12, 0.1, "e10_chant_faux2", -28), SO(13, 0.3, "oups2", -29, -2), SO(14, 0.05, "etiquette", -28.5, 2), SO(14, 0.35, "souffle4", -29),
        SO(15, 0.62, "question2", -30.5, 3), SO(16, 0.02, "bulle", -30, 2), SO(17, 0.25, "souffle4", -28.5, 2), SO(17, 0.85, "clac", -28), SO(18, f18, "rebond", -27.5, -2), SO(18, 0.02, "etiquette", -30), SO(19, 0.35, "oups2", -28.5),
        SO(20, 0.05, "etiquette", -28, -2), SO(21, 0.03, "bulle", -30, -1), SO(22, 0.05, "bulle", -28, -3), SO(22, 0.55, "question2", -29.5, -2), SO(23, 0.55, "clac", -30, -2), SO(24, 0.25, "froisse", -28.5), SO(24, 0.6, "clin2", -28.5),
        SO(25, 0.4, "tinte2", -29), SO(26, 0.5, "oups2", -28.5, 1), SO(27, 0.3, "question2", -29.5), SO(28, 0.45, "oups2", -28.5, -1), SO(29, 0.35, "e10_chat", -27.5, -2),
        SO(30, 0.1, "tinte2", -28.5, -3), SO(31, 0.0, "e10_murmure", -31), SO(32, 0.1, "e10_applaud", -31), SO(33, 0.55, "lueur_douce", -30, -3),
        SO(34, 0.05, "e10_chant_faux", -28), SO(35, f34, "e10_ampoule", -25), SO(36, 0.25, "oups2", -29, -3), SO(37, 0.05, "e10_chant_faux2", -27.5, 1),
        SO(38, 0.3, "souffle4", -28.5), SO(39, 0.3, "souffle3", -29, 2), SO(40, 0.15, "froisse", -29), SO(40, 0.35, "coeur2", -28.5),
        SO(41, f40, "e10_disparait", -25), SO(41, min(0.95, f40 + 0.3), "froisse", -27.5, -2), SO(42, 0.3, "question2", -28.5, -2), SO(43, 0.15, "rebond", -29, 2), SO(43, 0.55, "rebond", -29, 3), SO(44, 0.35, "lueur_douce", -29.5, -4),
        SO(45, f44, "e10_disparait", -26.5, -1), SO(46, 0.4, "tinte2", -29, 2), SO(47, 0.1, "souffle3", -30), SO(48, 0.5, "coeur2", -29), SO(49, 0.6, "lueur_douce", -30, -3),
        SO(50, 0.1, "question2", -28.5, -2), SO(51, 0.08, "e10_foule_oh", -28), SO(52, 0.02, "etiquette", -28), SO(52, f52, "etiquette", -28, 2), SO(52, f53, "etiquette", -28, 4), SO(53, 0.3, "oups2", -29.5, -2),
        SO(54, max(0.0, f54 - 0.3), "bulle", -28), SO(54, max(0.0, f54 - 0.16), "bulle", -30, 2), SO(54, min(0.95, f54 + 0.14), "e10_disparait", -27.5),
        SO(55, 0.4, "e10_disparait", -28.5, -4), SO(56, 0.3, "lueur_douce", -29.5, -5), SO(57, f57, "bulle", -27.5, 1), SO(57, 0.15, "e10_murmure", -30), SO(58, 0.3, "oups2", -28.5),
        SO(59, 0.3, "coeur2", -28.5, 2), SO(60, 0.3, "lueur_douce", -30), SO(61, 0.5, "question2", -29), SO(62, 0.5, "souffle3", -30, -3)]
TRANSITIONS = [dict(scene=s_, son="souffle3" if k % 2 == 0 else "souffle4", niveau=-30) for k, s_ in enumerate((2, 3, 6, 9, 14))]
if __name__ == '__main__':
    json.dump({"plans": plans, "sons": SONS, "ambiances": [], "transitions": TRANSITIONS, "soustitres": {"y": 0.56, "taille": 185}, "motsCles": []}, open(out, 'w'), ensure_ascii=False)
    d = sorted(p['poids'] for p in plans); print(len(plans), 'plans, médiane', round(d[len(d) // 2], 2), 's, min', round(d[0], 2), 'max', round(d[-1], 2), 'moins d\'1 s :', sum(x < 1 for x in d), {l: sum(p['lieu'] == l for p in plans) for l in {p['lieu'] for p in plans}})
    print(' '.join(f"{k}:{p['scene']}" for k, p in enumerate(plans)))
