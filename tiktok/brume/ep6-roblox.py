# Épisode 6 « Le caillou » : découpage Roblox (une centaine de plans pour 2 min 34).
# Règle de l'épisode : quand on doit un pardon à quelqu'un, un caillou pousse dans la chaussure ; trop tard, elle ne s'enlève plus.
# Lou croit que Tom boite parce qu'il doit des pardons ; c'est lui, Lou, qui en doit un depuis la rentrée.
# Mêmes outils que l'épisode 5 (coupes calées sur les mots de ep6-minutage.json) ; plus de lanternes : ici ce sont les pieds qu'on regarde.
#   python3 ep6-roblox.py PLAN_SORTIE.json
# Unités : la place et la rue en mètres (st) ; maison de Tom, mercerie, chausseur, escalier et infirmerie en studs (voir roblox/lieux2.py).
import json, sys, math, os, random
ICI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(ICI, 'ep4-roblox-v5.py'), encoding='utf-8').read().split('\nplans = [')[0])   # outils du découpage v5
MI = json.load(open(os.path.join(ICI, 'ep6-minutage.json'), encoding='utf-8'))
def T(s, mot, n=0):
    k = 0
    for w in MI['mots']:
        if w['s'] == s and w['mot'].lower().strip(' .,:;?!') == mot.lower():
            if k == n: return w['a']
            k += 1
    raise SystemExit(f'mot introuvable : scène {s}, « {mot} »')
def fr(ab, t): return round(max(0.0, min(1.0, (t - ab[0]) / (ab[1] - ab[0]))), 3)

plans = []
BORNES = {}
# plans écrits puis fondus dans leur voisin (rythme : un plan toutes les 1,3 s environ) : -1 = le plan d'avant dure plus longtemps, 1 = celui d'après
FONDUS = {(1, 1): 1, (5, 1): -1, (8, 1): -1, (9, 1): -1, (11, 2): -1, (20, 3): -1, (27, 3): 1, (28, 1): -1, (33, 0): 1, (33, 2): 1, (35, 2): -1}
def scene(s, *coupes):
    """Ouvre la scène s : bornes des plans = débuts des mots donnés (nom, ou (nom, n) pour la n-ième occurrence, ou un temps), 0,06 s avant le mot."""
    b = [MI['scenes'][s]['a']] + [c if isinstance(c, float) else (T(s, c) if isinstance(c, str) else T(s, *c)) - 0.06 for c in coupes] + [MI['scenes'][s]['b']]
    BORNES[s] = [(b[i], b[i + 1]) for i in range(len(b) - 1)]; assert all(y - x > 0.45 for x, y in BORNES[s]), (s, BORNES[s])
    for (sc, k), d in FONDUS.items():
        if sc == s: a, z = BORNES[s][k]; v = BORNES[s][k + d]; BORNES[s][k + d] = (min(a, v[0]), max(z, v[1]))
    return BORNES[s]
def PL(s, k, lieu, look, c, persos, **kw):
    if (s, k) in FONDUS: return
    ab = BORNES[s][k]; plans.append(P(s, round(ab[1] - ab[0], 3), lieu, look, c, persos, **kw))
def etiq(c, texte, ap=0.0, sx=0.0, sy=0.74, k=0.62, px=100, ratio=0.3, fond="#d8382c", D=5.0, fin=None):
    e = etiquette(c, texte, sx=sx, sy=sy, D=D, k=k, px=px, ratio=ratio); e["apparait"] = ap; e["fond"] = fond
    if fin is not None: e["disparait"] = fin
    return e
def CC(de, vise, a=None, vise2=None, f=28, fs=0):   # caméra en studs
    c = {"de": [list(de), list(vise)], "focale": f, "fstop": fs}
    if a: c["a"] = [list(a), list(vise2 or vise)]
    return c
def camS(x, y, cap, d, **k): return cam(x / M, y / M, cap, d, **k)   # comme cam(), perso placé en studs
def eclat(pos, ap, taille=1.0, duree=0.25): return {"type": "eclat", "pos": list(pos), "taille": taille, "apparait": ap, "duree": duree}
def poussiere(pos, ap, n=14, force=0.55): return {"type": "gerbe", "pos": list(pos), "couleur": "#e9d9b8", "n": n, "force": force, "apparait": ap}
def dit(c, texte, ap, sx=0.0, sy=0.66, D=8.0, larg=None, queue=-1, px=110, **k):   # bulle collée en haut du cadre, toujours devant le personnage
    de, vi = c["de"]; D = min(D, 0.5 * math.dist(de, vi)); part = larg or min(0.84, 0.20 + 0.045 * len(texte))
    return dict(bulle(texte, devant(c, sx, sy, D), part * 2 * D * 12 / c["focale"] * 9 / 16, queue, ap, px=px, **k), hud=[sx, sy, D])

ORANGE, BLEU, ROUGE = "#f2a93b", "#3aa0e0", "#d8453a"
MAISON, MERC, CHAUS, ESC, INF = "maison_tom", "mercerie", "chausseur", "escalier", "infirmerie"
INT = "classe"    # lumière d'intérieur

# ---------------------------------------------------------------- distribution (sans lanterne)
def sans(d): d = dict(d); d.pop("lanterne", None); return d
GRANDES = {"Left Leg": 1.35, "Right Leg": 1.35}; UNE_T = {"Left Leg": 1.0, "Right Leg": 1.0}; PETITES = {"Left Leg": 0.66, "Right Leg": 0.66}
_lou, _lea, _tom, _malo, _ben, _dex, _milo, _remy = lou, lea, tom, malo, ben, dex, milo, remy
def lou(**k): return dict(dict(sans(_lou()), souliers=ORANGE, grosses=GRANDES), **k)
def lou1(**k): return lou(**dict(dict(grosses=UNE_T), **k))                                   # à la rentrée, et à la fin : sa vraie pointure
def tom(**k):                                                                                # dans les chaussures de son petit frère
    d = dict(dict(sans(_tom()), souliers=ROUGE, grosses=PETITES, boite="Left Leg"), **k); d["z"] = d["z"] if "z" in d else 0.34; return d
def tom0(**k): return dict(dict(sans(_tom()), id="tom_neuf", souliers=BLEU, grosses=UNE_T), **k)   # le jour de la rentrée : baskets bleues neuves
def tom2(**k): return dict(dict(sans(_tom()), id="tom_fin", souliers=ORANGE, grosses=UNE_T), **k)   # dans les chaussures neuves de Lou
def lea(**k): return dict(sans(_lea()), **k)
def malo(**k): return dict(sans(_malo()), **dict(dict(cartable="#c9a05a"), **k))
def ben(**k): return dict(sans(_ben()), **k)
def dex(**k): return dict(sans(_dex()), **k)
def milo(**k): return dict(sans(_milo()), **k)
def remy(**k): return dict(sans(_remy()), **k)
def frere(**k): return dict(dict(id="frere", avatar="kai", echelle=0.74, tenue=dict(veste="#f2c230", pantalon="#3b4658", chaussures="#d8453a"), souliers=ROUGE), **k)
def cp(**k): return dict(dict(id="cp", avatar="milo", echelle=0.68, tenue=dict(veste="#3f8fc4", capuche=False, pantalon="#5a4634", chaussures="#f1ede4")), **k)
def cp2(**k): return dict(dict(id="cp2", avatar="mia", echelle=0.66, tenue=dict(veste="#f2c230", capuche=False, pantalon="#34507f", chaussures="#d8453a")), **k)
def dame(**k): return dict(dict(id="dame", avatar="zoe", echelle=1.2, souliers="#c2185b", tenue=dict(veste="#2b2b38", capuche=False, poche=False, bandes=False, boutons=True, col="#f6ecd0", pantalon="#2b2b38", chaussures="#c2185b")), **k)
def maire(**k): return dict(dict(id="maire", avatar="mayor", echelle=1.22, souliers="#5b3a24", tenue=dict(chaussures="#5b3a24", mains=False)), **k)
def soeur1(**k): return dict(dict(id="soeur1", avatar="grandma", echelle=1.15, souliers="#8e4a7a", tenue=dict(chaussures="#8e4a7a", mains=False)), **k)
def soeur2(**k): return dict(dict(id="soeur2", avatar="grandma", echelle=1.15, souliers="#3f8fa6", tenue=dict(veste="#7a5ab0", capuche=False, poche=False, bandes=False, boutons=True, col="#f1ede4", chaussures="#3f8fa6")), **k)
def facteur(**k): return dict(dict(id="facteur", avatar="principal", echelle=1.2, coiffe="facteur", cartable="#f2b90f", souliers="#2b2b33", tenue=dict(veste="#2456a8", capuche=False, poche=False, bandes=True, col="#f2b90f", pantalon="#22345a", chaussures="#2b2b33")), **k)
def marchand(**k): return dict(dict(id="marchand", avatar="gary", echelle=1.2, tenue=dict(chaussures="#6b3f26", mains=False)), **k)
def maman(**k): return dict(dict(id="maman", avatar="mom", echelle=1.2, tenue=dict(chaussures="#7a2f22", mains=False)), **k)
def mere(**k): return dict(dict(id="mere", avatar="theo", echelle=1.2, tenue=dict(veste="#c98a3a", capuche=False, poche=False, bandes=False, boutons=True, col="#f1ede4", pantalon="#4a3f5a", chaussures="#7a2f22")), **k)
def infirmiere(**k): return dict(dict(id="infirmiere", avatar="nora", echelle=1.2, coiffe="infirmiere", tenue=dict(veste="#ffffff", capuche=False, poche=False, bandes=False, boutons=True, pantalon="#dfe9f2", chaussures="#ffffff")), **k)
def livreur(**k): return dict(dict(id="livreur", avatar="pizza_guy", echelle=1.2, souliers="#57a773", tenue=dict(chaussures="#2b2b33", mains=False)), **k)
def papi(**k): return dict(dict(id="papi", avatar="teacher", echelle=1.2, tenue=dict(chaussures="#6b3f26", mains=False)), **k)
def sport(**k): return dict(dict(id="sport", avatar="dad", echelle=1.22, tenue=dict(veste="#2456c9", capuche=False, poche=False, bandes=True, pantalon="#2456c9", chaussures="#f1ede4")), **k)

# ---------------------------------------------------------------- gestes
CROISE = {"Left Arm": [66, 0, -48], "Right Arm": [74, 0, 48]}
POINTE = {"Right Arm": [84, 0, 0]}; POINTE_BAS = {"Right Arm": [52, 0, 6]}
JOIE = {"Left Arm": [160, 0, 14], "Right Arm": [160, 0, -14]}
HANCHES = {"Left Arm": [-18, 0, 34], "Right Arm": [-18, 0, -34]}
COEUR = {"Right Arm": [72, 0, 46]}
TIRE = {"Left Arm": [62, 0, -10], "Right Arm": [62, 0, 10]}
BAS = [-26, 0, 0]
BANC = (-4.75, 0.75)
def marche(p, x, y, e, d=1.8, **k): return p(pos=va(x, y, x, y + d), lineaire=True, expr=e, **k)
def clones(liste, cap=180): return [{"type": "clone", "de": d, "pos": st(x, y), "cap": c[0] if c else cap} for d, x, y, *c in liste]
def PIEDS(x, y, cap, az=-24, d=1.7, d2=1.5, h=2.1, vh=0.0, f=28, **k): return cam(x, y, cap, d=d, az=az, h=h, vh=vh, f=f, fs=0, d2=d2, **k)
FONT = {"type": "fontaine", "pos": [0.0, -5.4 * M, 0.0]}
GRILLE = {"type": "grille", "pos": [0.0, -27.0 * M, 0.0]}
PIL = (-1.75, -28.1)      # Tom adossé au pilier gauche de la grille (le pilier est en x = -2,76 m)

# ================= 0 « Dans ma ville, quand tu dois un pardon à quelqu'un, un caillou pousse dans ta chaussure. »
scene(0, "un", ("un", 1))
S0 = (0.0, -50.0)
def soulier0(c, **k): return dict({"type": "chaussure", "pos": [S0[0] * M, S0[1] * M, 0.24], "cap": 116, "taille": 1.5, "couleur": ORANGE, "caillou": c}, **k)
fond0 = lambda d=1.2: [marche(lea, -1.1, -57.0, "sourire", d=d), marche(remy, 1.4, -59.0, "sourire", d=d), papi(pos=st(2.6, -54.5), cap=110, expr="curieux")]
# 0 : première image : une basket au milieu de la rue, un caillou dedans qui bouge déjà
PL(0, 0, J, J, C((0.6, -53.5, 4.0), (0.0, -50.1, 1.35), (0.5, -53.0, 3.8), f=27), [ben(pos=st(0.1, -47.3), cap=178, expr=[[0, "curieux"], [0.3, "surpris-bas"]], tete=[-14, 0, 0], sans_cartable=True), marche(lea, -1.9, -42.5, "sourire"), marche(dex, 1.7, -41.0, "curieux")], props=[soulier0(K((0, 0.72), (0.35, 0.9), (0.5, 0.8), (0.8, 0.95), (1, 0.86)))])
# 1 : deux copains qui se tournent le dos : l'un boude, l'autre sait qu'il a tort
PL(0, 1, J, J, cam(0.0, -46.0, 180, d=5.2, az=8, h=4.8, vh=3.3, f=26, fs=0, d2=4.8),
   [ben(pos=st(-0.62, -46.0), cap=150, expr=[[0, "gene"], [0.5, "triste-bas"]], tete=K((0, [0, 0, 0]), (0.6, [-16, 0, 10])), souliers=ORANGE, grosses={"Left Leg": 1.2}, bosse=0.5),
    dex(pos=st(0.62, -46.0), cap=205, expr=[[0, "colere"], [0.6, "furieux"]], bras=CROISE, tete=[6, 0, -16]), marche(malo, -1.9, -41.5, "sourire", d=-1.2), marche(lea, 1.9, -40.5, "curieux", d=-1.2)])
# 2 : le caillou gonfle d'un coup, les lacets s'écartent
f2 = fr(BORNES[0][2], T(0, "pousse"))
PL(0, 2, J, J, C((0.55, -53.1, 3.9), (0.0, -50.1, 1.5), (0.45, -52.7, 3.8), f=27), [ben(pos=st(0.1, -47.3), cap=178, expr=[[0, "inquiet"], [f2, "choc"]], tete=[-12, 0, 0], sans_cartable=True, saut=[f2 + 0.04, 1.6]), marche(dex, 1.6, -42.0, "surpris")],
   props=[soulier0(K((0, 0.8), (f2, 0.86), (f2 + 0.14, 1.5), (f2 + 0.3, 1.28), (1, 1.4))), eclat([1.6, S0[1] * M - 1.6, 3.2], f2 + 0.05, 1.0), poussiere([0, S0[1] * M, 0.4], f2 + 0.02, 12, 0.5)])

# ================= 1 « Chaque jour, il grossit. Et si tu attends trop, la chaussure ne s'enlève plus. Jamais. »
scene(1, "Et", "la", "Jamais")
C10 = cam(0.3, -45.8, 180, d=5.2, az=14, h=3.4, vh=3.5, f=27, fs=0, d2=4.7)
gd = lambda a, b: {"Right Leg": K((0, a), (1, b)), "Left Leg": 0}
PL(1, 0, J, J, C10, [dame(pos=va(0.3, -44.6, 0.3, -46.3), lineaire=True, boite="Right Leg", expr=[[0, "gene"], [0.5, "inquiet"]], grosses={"Right Leg": K((0, 1.1), (0.3, 1.2), (0.36, 1.7), (0.62, 1.75), (0.7, 2.5), (1, 2.6))}),
    papi(pos=st(2.4, -43.0), cap=120, expr=[[0, "sourire"], [0.5, "surpris-bas"]]), marche(lea, -1.8, -41.0, "surpris", d=-1.4)],
   props=[etiq(C10, "JOUR 1", 0.0, fin=0.33, px=130, k=0.5), etiq(C10, "JOUR 20", 0.35, fin=0.66, px=130, k=0.5), etiq(C10, "JOUR 90", 0.68, px=130, k=0.5)])
# 4 : assise sur le banc de la rue, elle tire sur sa chaussure énorme
BR = (-3.75, -44.0)     # banc de la Grand-Rue, contre les façades de gauche (on s'y assoit vers la droite)
def dame_banc(**k): return dame(**dict(dict(pos=st(-3.55, -44.0), cap=-90, assis=True, z=0.1, jambes={"Right Leg": [64, 0, 0]}, grosses={"Right Leg": 2.2}), **k))
PL(1, 1, J, J, C((0.6, -45.2, 5.0), (-2.7, -44.0, 3.0), (0.2, -45.0, 4.8), f=28), [dame_banc(expr=[[0, "concentre"], [0.6, "colere"]], bras={"Left Arm": K((0, [70, 0, -6]), (0.5, [50, 0, -6]), (1, [74, 0, -6])), "Right Arm": K((0, [70, 0, 6]), (0.5, [50, 0, 6]), (1, [74, 0, 6]))}, penche=K((0, 14), (0.5, -4), (1, 14)))],
   props=[eclat([-6.0, -44.6 * M, 3.4], 0.45, 0.8)])
# 5 : le livreur et le papi tirent aussi : rien ne vient
PL(1, 2, J, J, C((1.5, -48.2, 7.8), (-2.4, -44.0, 2.7), (1.3, -47.8, 7.5), f=24),
   [dame_banc(expr="choc", bras={"Left Arm": [-10, 0, 40], "Right Arm": [-10, 0, -40]}, penche=-6), livreur(pos=va(-1.9, -44.1, -1.75, -44.1), cap=88, glisse=True, expr="concentre", bras=TIRE, penche=K((0, 6), (0.4, -14), (0.7, 0), (1, -16))),
    papi(pos=va(-0.85, -44.1, -0.62, -44.1), cap=88, glisse=True, expr="concentre", bras=TIRE, penche=K((0, 4), (0.45, -14), (0.75, 0), (1, -18)))], props=[poussiere([-1.9 * M, -44.1 * M, 0.3], 0.35, 10, 0.4)])
# 6 : « Jamais. » : elle s'est résignée, un pigeon s'est posé sur la chaussure
PL(1, 3, J, J, C((0.5, -47.9, 7.2), (-2.95, -44.0, 2.8), (0.3, -47.5, 7.0), f=27), [dame_banc(expr=[[0, "soupir"], [0.5, "triste"]], bras=CROISE, tete=[-6, 0, 12])], props=[{"type": "pigeon", "pos": [-7.6, -44.12 * M, 4.2], "cap": -150, "taille": 0.8}])

# ================= 2 « Alors ici, on regarde les pieds avant de dire bonjour. »
scene(2, "avant")
# 7 : toute la rue marche les yeux baissés
PL(2, 0, J, MATIN, C((0.6, -37.8, 7.4), (0.1, -46.5, 1.6), (0.5, -39.0, 6.6), f=24),
   [marche(lea, -0.8, -44.4, "curieux", tete=BAS), marche(livreur, 0.75, -45.4, "curieux", tete=BAS), marche(remy, 0.0, -47.6, "pensif", tete=[-26, 0, 24]), marche(papi, -1.9, -48.0, "pensif", tete=[-24, 0, -20]),
    marche(dex, 1.8, -49.2, "curieux", tete=BAS), marche(ben, -0.8, -51.6, "curieux", tete=BAS), marche(malo, 0.9, -52.8, "sourire", tete=BAS)], props=[feuilles(0.0, -44.0, dims=(18.0, 14.0, 10.0), n=8)])
# 8 : deux passants se croisent : les pieds d'abord, le bonjour ensuite
fB = fr(BORNES[2][1], T(2, "bonjour")); C8 = cam(0.0, -46.0, 180, d=4.9, az=0, h=4.6, vh=3.7, f=27, fs=0, d2=4.6)
PL(2, 1, J, MATIN, C8, [livreur(pos=st(-0.85, -46.0), cap=215, expr=[[0, "curieux"], [fB, "joie"]], tete=K((0, [-28, 0, 0]), (fB - 0.1, [-28, 0, 0]), (fB, [4, 0, 0])), bras={"Right Arm": K((0, [0, 0, 0]), (fB, [150, 0, -10]))}),
    papi(pos=st(0.85, -46.0), cap=145, expr=[[0, "curieux"], [fB, "rire"]], tete=K((0, [-28, 0, 0]), (fB - 0.1, [-28, 0, 0]), (fB, [4, 0, 0])))], props=[dit(C8, "Bonjour !", fB, sx=0.0, sy=0.74, D=12.0, px=120)])

# ================= 3 « Le maire ne marche plus. Il fait tout en trottinette. Il dit que c'est pour la planète. »
scene(3, ("il", 0), ("il", 1))
DEUX = {"Left Leg": 2.1, "Right Leg": 2.1}
# 9 : le maire, au milieu de la rue, essaie de lever un pied : trop lourd
PL(3, 0, J, J, cam(0.2, -45.0, 180, d=5.6, az=10, h=3.0, vh=3.9, f=27, fs=0, d2=5.1),
   [maire(pos=st(0.2, -45.0), cap=180, grosses=DEUX, expr=[[0, "fier"], [0.35, "concentre"], [0.75, "gene"]], jambes={"Right Leg": K((0, [0, 0, 0]), (0.4, [16, 0, 0]), (0.55, [4, 0, 0]), (0.75, [18, 0, 0]), (1, [0, 0, 0]))}, cote=K((0, 0), (0.45, -7), (1, 0)), bras=HANCHES), remy(pos=st(-1.9, -42.6), cap=160, expr="surpris-bas"), marche(lea, 1.8, -41.0, "curieux", d=-1.2)])
# 10 : il traverse la rue en trottinette, tout le monde s'écarte
TROT = dict(trottinette=True, glisse=True, z=0.73, grosses={"Left Leg": 1.7, "Right Leg": 1.7}, bras={"Left Arm": [84, 0, 10], "Right Arm": [84, 0, -10]})
PL(3, 1, J, J, C((2.6, -40.6, 4.8), (0.2, -49.0, 3.4), (1.5, -39.6, 4.4), (-0.4, -44.5, 3.2), f=25),
   [maire(pos=va(0.4, -54.5, -0.3, -43.6), lineaire=True, expr="joie", **TROT), dex(pos=va(-0.6, -46.4, -1.7, -46.0), cap=170, expr="choc", bras=JOIE, court=True), lea(pos=va(1.5, -50.6, 2.3, -50.2), cap=170, expr="surpris", court=True), papi(pos=st(-2.3, -50.0), cap=-100, expr="soupir")],
   props=[feuilles(0.2, -46.0, dims=(12.0, 20.0, 6.0), n=10)])
# 11 : de près, très fier : « C'est pour la planète ! »
C11 = cam(0.0, -46.0, 200, d=4.3, az=26, h=5.6, vh=4.5, f=27, fs=0, d2=4.0, dr=-0.15)
PL(3, 2, J, J, C11, [maire(pos=st(0.0, -46.0), cap=200, parle=True, expr=[[0, "fier"], [0.55, "sourire"]], tete=[0, 0, 14], **TROT)], props=[dit(C11, "Pour la planète !", 0.32, sy=0.76, D=10.0, px=88, larg=0.8)])

# ================= 4 « Les deux sœurs de la mercerie sont fâchées depuis 1994. Elles n'ont pas passé la porte depuis. »
scene(4, "fâchées", "Elles")
G1, G2 = {"Right Leg": 2.6}, {"Left Leg": 2.6}
def soeurs(y=0.7, **k): return [soeur1(pos=[-1.35, y], cap=150, z=0.45, grosses=G1, **k.get("a", {})), soeur2(pos=[1.35, y], cap=-150, z=0.45, grosses=G2, **k.get("b", {}))]
# 12 : la boutique, les deux sœurs dos à dos dans la porte, chacune sa chaussure géante
PL(4, 0, MERC, J, CC((5.0, -31.0, 9.0), (0, 0, 6.8), (3.0, -25.0, 8.0), (0, 0, 6.0), f=26), soeurs(a=dict(expr="colere", bras=CROISE), b=dict(expr="colere", bras=CROISE)) + [livreur(pos=[[-9, -6], [-5.0, -6]], lineaire=True, expr="curieux", tete=[-10, 0, 30])], porte=100)
# 13 : elles se jettent un regard noir, puis se retournent
C13 = CC((0.2, -16.0, 6.0), (0, 0.5, 4.9), (0.1, -14.8, 5.9), f=29)
f13 = fr(BORNES[4][1], T(4, "1994"))
PL(4, 1, MERC, J, C13, soeurs(a=dict(expr=[[0, "furieux-g"], [f13, "colere"]], tete=K((0, [0, 0, 26]), (f13, [0, 0, 26]), (f13 + 0.15, [4, 0, -16])), bras=CROISE), b=dict(expr=[[0, "colere-d"], [f13, "furieux"]], tete=K((0, [0, 0, -26]), (f13, [0, 0, -26]), (f13 + 0.15, [4, 0, 16])), bras=CROISE)), props=[etiq(C13, "1994", f13, px=170, k=0.5, sy=0.8)], porte=100)
# 14 : elles veulent sortir en même temps : les chaussures se coincent
fC = fr(BORNES[4][2], T(4, "porte"))
PL(4, 2, MERC, J, CC((-4.6, -17.0, 4.2), (0, 0, 4.2), (-4.0, -15.5, 4.0), f=27),
   [soeur1(pos={"cles": [[0, [-1.2, 4.0]], [fC, [-1.2, 0.9]], [1, [-1.2, 0.9]]]}, cap=180, z=0.45, grosses=G1, expr=[[0, "determine"], [fC, "choc"], [fC + 0.25, "furieux"]], penche=K((0, 4), (fC, 14), (fC + 0.1, -6), (1, 0))),
    soeur2(pos={"cles": [[0, [1.2, 4.0]], [fC, [1.2, 0.9]], [1, [1.2, 0.9]]]}, cap=180, z=0.45, grosses=G2, expr=[[0, "determine"], [fC, "choc"], [fC + 0.25, "colere"]], penche=K((0, 4), (fC, 14), (fC + 0.1, -6), (1, 0)))],
   props=[poussiere([-2.4, -0.4, 1.2], fC, 12, 0.6), poussiere([2.4, -0.4, 1.2], fC, 12, 0.6), eclat([0, -1.0, 3.4], fC, 1.3), bulle("CLONC !", [-1.0, -5.2, 7.0], 3.0, 1, fC, px=130)], porte=100)

# ================= 5 « Et le facteur, lui, dit pardon à tout le monde. Même aux boîtes aux lettres. Au cas où. »
scene(5, ("à", 0), "Même", "Au")
C15 = cam(0.1, -46.0, 180, d=4.7, az=-10, h=4.8, vh=3.9, f=27, fs=0, d2=4.4)
# 15 : le facteur salue bien bas une passante
PL(5, 0, J, MATIN, C15, [facteur(pos=st(-0.7, -46.0), cap=-150, parle=True, expr="gene", penche=K((0, 0), (0.45, 26), (1, 8)), bras=COEUR), lea(pos=st(0.95, -46.0), cap=130, expr=[[0, "surpris"], [0.6, "sourire"]], tete=[10, 0, 0]), marche(dex, 1.9, -41.5, "sourire", d=-1.4)], props=[dit(C15, "Pardon !", 0.3, sx=-0.1, sy=0.78, D=11.0, px=120)])
# 16 : et au livreur, au papi, au pigeon
C16 = C((1.4, -39.6, 6.6), (0.0, -46.0, 2.6), (1.0, -40.2, 6.2), f=25)
PL(5, 1, J, MATIN, C16, [facteur(pos=va(0.0, -47.6, 0.0, -45.4), lineaire=True, expr="gene", parle=True, bras={"Right Arm": salue(2)}), livreur(pos=st(-1.5, -45.6), cap=-60, expr="surpris"), papi(pos=st(1.5, -46.4), cap=60, expr="sourire"), marche(malo, -1.0, -50.5, "curieux", d=1.2), marche(remy, 1.2, -51.5, "rire", d=1.2)],
   props=[bulle("Pardon !", [-0.9 * M, -46.0 * M, 9.4], 3.2, 1, 0.05, px=110), bulle("Pardon !", [0.95 * M, -46.0 * M, 8.0], 3.2, -1, 0.5, px=110)])
# 17 : il s'excuse auprès d'une boîte aux lettres
BL = [2.2, -5.2, 4.2]
C17 = CC((3.6, -16.2, 5.0), (0.5, -5.2, 3.7), (3.3, -15.4, 4.9), f=28)
PL(5, 2, MAISON, MATIN, C17, [facteur(pos=[-1.1, -5.4], cap=-115, parle=True, expr=[[0, "gene"], [0.6, "timide"]], bras={"Right Arm": K((0, [20, 0, 0]), (0.5, [78, 0, 0]))}, penche=K((0, 4), (0.5, 18), (1, 10)))], props=[{"type": "boite_lettres", "pos": BL, "cap": 150, "pied": True}, dit(C17, "Pardon.", 0.3, sx=-0.25, sy=0.76, D=8.5, px=130)])
# 18 : il vérifie son pied : rien. Ouf.
PL(5, 3, MAISON, MATIN, camS(-1.1, -5.4, 180, d=3.6, az=-16, h=4.2, vh=3.6, f=26, fs=0, d2=3.4), [facteur(pos=[-1.1, -5.4], cap=180, expr=[[0, "inquiet-bas"], [0.55, "soupir"]], tete=K((0, [-28, 0, 0]), (0.5, [-28, 0, 0]), (0.75, [2, 0, 0])), jambes={"Right Leg": K((0, [34, 0, 0]), (0.6, [30, 0, 0]), (0.85, [0, 0, 0]))})])

# ================= 6 « Moi, c'est Lou. J'ai dix ans, et je n'ai rien à me reprocher. La preuve : je cours partout. »
scene(6, "J'ai", "La")
fL = fr(BORNES[6][0], T(6, "Lou")); LR0 = (0.0, -45.0)
C19 = cam(*LR0, 180, d=5.0, az=6, h=3.2, vh=3.4, f=26, fs=0, d2=4.4)
# 19 : Lou déboule et freine devant nous
PL(6, 0, J, MATIN, C19, [lou(pos={"cles": [[0, st(0.5, -40.2)], [0.42, st(*LR0)], [1, st(*LR0)]]}, court=True, cap=180, expr=[[0, "joie"], [0.45, "sourire"]], bras=JOIE), marche(papi, -2.0, -40.5, "curieux", d=-1.0), marche(dex, 1.9, -39.0, "sourire", d=-1.0)],
   props=[poussiere([0, LR0[1] * M - 1.0, 0.3], 0.38, 14, 0.5), etiq(C19, "LOU, 10 ANS", fL, px=100, k=0.62, sy=0.8)])
# 20 : la main sur le cœur
PL(6, 1, J, MATIN, cam(*LR0, 180, d=3.0, az=-12, h=4.6, vh=3.7, f=30, fs=3.2, d2=2.7), [lou(pos=st(*LR0), cap=180, expr=[[0, "sourire"], [0.35, "fier"], [0.8, "clin"]], bras={"Right Arm": K((0, [10, 0, 0]), (0.35, [74, 0, 44]), (1, [70, 0, 46]))}, tete=K((0, [0, 0, 0]), (0.5, [8, 0, 8])))])
# 21 : il file à travers toute la Grand-Rue
PL(6, 2, J, MATIN, CK((0, (1.8, -38.5, 3.0), (0.2, -44.0, 3.0)), (1, (1.2, -43.0, 8.5), (0.0, -58.0, 2.5)), f=24), [lou(pos=va(0.0, -42.0, 0.2, -55.0), lineaire=True, court=True, expr="joie", bras={}), papi(pos=st(-1.7, -48.0), cap=-90, expr="surpris", bras=JOIE), livreur(pos=st(1.7, -51.0), cap=90, expr="rire"), marche(remy, -1.6, -57.0, "rire", d=1.5), marche(lea, 1.5, -60.0, "joie", d=1.5)],
   props=[feuilles(0.0, -48.0, dims=(12.0, 30.0, 6.0), n=16), {"type": "pigeon", "pos": [-3.4, -45.0 * M, 0.24], "cap": 40}])

# ================= 7 « En plus, je grandis. Trois pointures depuis la rentrée ! Maman n'en revient pas. Le marchand de chaussures, lui, est ravi. »
scene(7, "Trois", "Maman", "Le")
# 22 : devant chez le marchand, il se hisse sur la pointe des pieds, la main au-dessus de la tête
PL(7, 0, CHAUS, J, camS(3.2, -6.5, 170, d=4.6, az=10, h=3.0, vh=3.5, f=27, fs=0, d2=4.2), [lou(pos=[3.2, -6.5], cap=170, sans_cartable=True, grosses=UNE_T, expr=[[0, "sourire"], [0.5, "fier"]], z=K((0, 0), (0.5, 0.35), (1, 0.4)), bras={"Right Arm": K((0, [20, 0, 0]), (0.5, [166, 0, 22]))})])
# 23 : ses pieds : une pointure, deux, trois
b23 = BORNES[7][1]; g23 = K((0, 1.0), (0.24, 1.0), (0.3, 1.14), (0.46, 1.12), (0.52, 1.26), (0.7, 1.23), (0.77, 1.42), (1, 1.35))
C23 = camS(3.2, -6.5, 180, d=2.2, az=-22, h=2.3, vh=0.5, f=28, fs=0, d2=1.95)
PL(7, 1, CHAUS, J, C23, [lou(pos=[3.2, -6.5], cap=180, sans_cartable=True, grosses={"Left Leg": g23, "Right Leg": g23}, expr="joie")], props=[etiq(C23, "+1", 0.24, fin=0.49, px=190, k=0.3, ratio=0.5), etiq(C23, "+2", 0.5, fin=0.74, px=190, k=0.36, ratio=0.5), etiq(C23, "+3 !", 0.75, px=190, k=0.46, ratio=0.45)])
# 24 : maman, les mains sur la tête
PL(7, 2, CHAUS, J, camS(0.0, -6.0, 180, d=4.6, az=-8, h=4.8, vh=3.7, f=27, fs=0, d2=4.3), [maman(pos=[-1.7, -5.6], cap=195, expr=[[0, "choc"], [0.6, "surpris-bas"]], bras={"Left Arm": [150, 0, -30], "Right Arm": [150, 0, 30]}, tete=K((0, [0, 0, 0]), (0.5, [-18, 0, -14]))), lou(pos=[1.9, -6.0], cap=170, sans_cartable=True, expr="fier", bras=HANCHES)])
# 25 : le marchand, ravi, sort avec les boîtes
fR = fr(BORNES[7][3], T(7, "ravi")); C25 = CC((-4.0, -16.5, 5.2), (0.2, -3.0, 4.9), (-3.2, -15.0, 5.0), f=27)
PL(7, 3, CHAUS, J, C25, [marchand(pos={"cles": [[0, [0, 3.0]], [0.45, [0.0, -4.2]], [1, [0.0, -4.2]]]}, cap=188, boites=2, expr=[[0, "sourire"], [fR, "joie"]], bras={"Left Arm": [64, 0, 0], "Right Arm": [64, 0, 0]}, tete=[4, 0, 0])], porte=K((0, 60), (0.15, 100), (1, 100)), props=[dit(C25, "Merci la rentrée !", 0.55, sy=0.72, D=11.0, px=96)])

# ================= 8 « Ça fait clonc dans l'escalier, mais bon. Les grands, ça fait du bruit. »
scene(8, "mais", "Les")
PAS_Y, PAS_Z = 1.5, 0.82
def descente(k0, n, f1=1.0):   # il descend de la marche k0, n marches, un bond par marche : renvoie (pos, z)
    ps, zs = [], []
    for q in range(n + 1):
        f = q / n * f1; y = (k0 - q) * PAS_Y + 0.75; z = (k0 - q + 1) * PAS_Z
        if q: zs.append([f - 0.45 / n * f1, z + PAS_Z + 0.5])
        ps.append([f, [0.0, y]]); zs.append([f, z])
    return {"cles": ps}, {"cles": zs}
p26, z26 = descente(7, 4)
CL = lambda q, n=4: q / n
PL(8, 0, ESC, INT, CC((1.2, -10.5, 5.6), (0, 5.0, 6.8), (0.9, -9.5, 5.2), (0, 3.4, 5.6), f=24), [lou(pos=p26, z=z26, cap=180, glisse=True, expr="joie", bras={"Left Arm": [70, 0, 30], "Right Arm": [70, 0, -30]})],
   props=[dict(bulle("CLONC !", [-1.7, 7.0, 13.0], 3.2, 1, CL(1), px=130), disparait=CL(2) - 0.02), dict(bulle("CLONC !", [1.6, 5.0, 11.5], 3.1, -1, CL(2), px=130), disparait=CL(3) - 0.02), bulle("CLONC !", [-1.35, 2.0, 10.5], 2.9, 1, CL(3), px=130)])
# 27 : la grosse chaussure frappe la marche
PL(8, 1, ESC, INT, CC((2.2, -4.6, 3.6), (0.1, 1.6, 1.7), (2.0, -4.2, 3.4), f=28), [lou(pos=[0.0, 2.2], z=K((0, 2.6), (0.35, 1.64), (1, 1.64)), cap=180, expr="joie")], props=[poussiere([0, 1.2, 1.8], 0.33, 12, 0.45), eclat([-1.9, 0.4, 3.0], 0.33, 0.8)])
# 28 : il hausse les épaules
PL(8, 2, ESC, INT, CC((0.8, -9.6, 5.4), (0, 0, 4.3), (0.6, -8.8, 5.2), f=28), [lou(pos=[0.0, -1.6], cap=180, expr=[[0, "fier"], [0.4, "clin"], [0.7, "sourire"]], bras={"Left Arm": K((0, [10, 0, 0]), (0.35, [60, 0, 34]), (1, [50, 0, 30])), "Right Arm": K((0, [10, 0, 0]), (0.35, [60, 0, -34]), (1, [50, 0, -30]))}, tete=K((0, [0, 0, 0]), (0.4, [4, 10, 0])))])

# ================= 9 « Tom, dans ma classe, il boite. Depuis septembre. Un pas, une grimace. Un pas, une grimace. »
scene(9, "Depuis", "Un", ("Un", 1))
fBo = fr(BORNES[9][0], T(9, "boite"))
# 29 : la cour, vue large : Tom la traverse en boitant ; Lou et les autres le regardent
PL(9, 0, J, MATIN, C((1.6, -16.4, 8.6), (-0.6, -8.6, 2.6), (1.0, -15.4, 7.8), f=25), [tom(pos=va(-2.6, -9.6, 0.2, -9.4), lineaire=True, expr=[[0, "triste"], [0.5, "inquiet"]]), lou(pos=st(2.1, -8.0), cap=80, expr="curieux", tete=[-8, 0, 0]), lea(pos=st(3.0, -8.6), cap=80, expr="surpris"), remy(pos=st(-3.0, -2.6), cap=150, expr="rire", saut=[0.3, 1.8]), dex(pos=st(-2.0, -2.4), cap=-150, expr="joie", saut=[0.3, 2.1]), malo(pos=st(3.0, -2.4), cap=170, expr="sourire")], props=[FONT])
# 30 : « Depuis septembre »
C30 = cam(0.2, -9.4, 200, d=3.4, az=-10, h=4.6, vh=3.8, f=29, fs=0, d2=3.1)
PL(9, 1, J, MATIN, C30, [tom(pos=st(0.2, -9.4), cap=200, expr=[[0, "gene"], [0.5, "triste-bas"]], cote=6)], props=[etiq(C30, "DEPUIS SEPTEMBRE", 0.1, px=84, k=0.8, sy=0.8, ratio=0.22)])
# 31 : ses pieds : un pas…
PL(9, 2, J, MATIN, C((0.9, -11.6, 1.7), (-0.75, -9.6, 0.5), (1.5, -11.6, 1.7), (-0.05, -9.6, 0.5), f=28), [tom(pos=va(-1.3, -9.6, -0.2, -9.6), lineaire=True, boite_cad=1.5, expr="colere")], props=[eclat([-0.9 * M, -9.95 * M, 1.5], 0.55, 0.6, 0.3)])
# 32 : …une grimace
PL(9, 3, J, MATIN, C((1.9, -12.4, 4.6), (-0.4, -9.6, 3.7), (2.5, -12.2, 4.6), (0.6, -9.6, 3.7), f=30), [tom(pos=va(-0.5, -9.6, 0.7, -9.6), lineaire=True, boite_cad=1.35, tete=[0, 0, -34], expr=[[0, "triste"], [0.25, "choc"], [0.45, "triste"], [0.7, "pleure"]], bras={"Left Arm": [30, 0, 30], "Right Arm": [10, 0, -30]})])

# ================= 10 « Et Tom se moque de tout le monde. Alors toute l'école a compris. Celui-là, il en doit, des pardons. »
scene(10, "Alors", "Celui-là")
# 33 : Tom se moque de Rémy qui a fait tomber ses livres
C33 = cam(0.15, -8.8, 180, d=5.7, az=-4, h=4.8, vh=3.7, f=25, fs=0, d2=5.3)
PL(10, 0, J, J, C33, [tom(pos=st(-0.85, -8.8), cap=-140, expr="rire", parle=True, bras=POINTE, penche=6), remy(pos=st(1.15, -8.9), cap=140, expr=[[0, "choc"], [0.5, "gene"]], penche=18, bras=TIRE), lea(pos=st(-2.0, -6.8), cap=-150, expr="colere"), malo(pos=st(2.2, -6.6), cap=140, expr="inquiet")],
   props=[bulle("Ha ha ha !", [-0.1 * M, -8.9 * M, 7.9], 3.2, -1, 0.15, px=110), {"type": "ballon", "pos": [1.0 * M, -9.9 * M, 0.3], "rayon": 0.6, "trajet": {"cles": [[0, [1.0 * M, -9.9 * M, 0.9]], [0.3, [1.4 * M, -10.2 * M, 0.3]], [1, [2.6 * M, -10.8 * M, 0.3]]]}}])
# 34 : toute l'école se retourne vers ses pieds
PL(10, 1, J, J, C((0.2, -13.2, 12.0), (0.0, -7.0, 2.2), (0.1, -12.4, 11.2), f=24), [tom(pos=st(0.0, -9.6), cap=0, expr="gene"), lou(pos=st(-0.7, -6.9), cap=180, expr="malicieux", tete=BAS), lea(pos=st(-1.7, -7.2), cap=195, expr="curieux", tete=BAS), malo(pos=st(0.4, -6.7), cap=178, expr="surpris-bas"), dex(pos=st(1.4, -7.0), cap=165, expr="malicieux", tete=BAS, bras=POINTE_BAS), ben(pos=st(2.4, -7.5), cap=155, expr="curieux", tete=BAS)],
   props=clones([("lea", 1.0, -5.6, 180), ("dex", -1.2, -5.7, 185), ("malo", -2.4, -6.1, 190), ("ben", -0.2, -5.4, 180), ("dex", 2.2, -5.9, 170)]))
# 35 : Lou, sûr de lui
C35 = cam(-0.1, -7.6, 180, d=3.6, az=6, h=4.7, vh=3.8, f=28, fs=0, d2=3.3)
PL(10, 2, J, J, C35, [lou(pos=st(-0.35, -7.6), cap=190, parle=True, expr=[[0, "malicieux"], [0.45, "fier"], [0.8, "malicieux-d"]], bras=CROISE, tete=K((0, [0, 0, 0]), (0.3, [-8, 0, 0]), (0.5, [6, 0, 0]), (0.7, [-8, 0, 0]), (1, [4, 0, 0]))), lea(pos=st(0.95, -7.0), cap=140, expr=[[0, "curieux"], [0.5, "surpris"]]), dex(pos=st(-1.6, -6.6), cap=200, expr="malicieux")])

# ================= 11 « Le plus bizarre, c'est que chaque matin, à la grille, il m'attend. Et il me demande : T'as rien à me dire ? »
scene(11, ("à", 0), "Et", "T'as")
# 36 : la grille de l'école, le matin, vue d'ensemble ; Tom est déjà là
PL(11, 0, J, MATIN, C((1.8, -44.5, 11.0), (0.2, -29.0, 4.6), (1.4, -41.5, 8.8), f=25), [tom(pos=st(*PIL), cap=180, expr="triste"), marche(lea, 0.6, -34.0, "sourire", d=2.4), marche(dex, 1.5, -35.6, "joie", d=2.4), marche(malo, -0.4, -36.8, "sourire", d=2.4), marche(cp, 0.6, -38.6, "joie", d=2.4), lou(pos=va(1.2, -42.0, 1.0, -39.2), lineaire=True, expr="joie")], props=[GRILLE, feuilles(0.3, -33.0, dims=(18.0, 16.0, 10.0), n=9)])
# 37 : Tom, adossé au pilier, guette
PL(11, 1, J, MATIN, cam(*PIL, 180, d=4.0, az=20, h=3.8, vh=3.3, f=27, fs=0, d2=3.6), [tom(pos=st(*PIL), cap=176, expr=[[0, "triste"], [0.35, "curieux-g"], [0.7, "espoir"]], bras=CROISE, tete=K((0, [-8, 0, 0]), (0.45, [0, 0, 26]), (1, [2, 0, 24]))), marche(lea, 0.3, -29.0, "sourire", d=2.0), marche(dex, 1.2, -30.4, "joie", d=2.0)], props=[GRILLE])
# 38 : Lou arrive devant lui
GL, GT = (0.35, -29.4), (-1.15, -29.1)
C38 = cam(-0.4, -29.2, 180, d=4.5, az=4, h=4.5, vh=3.5, f=27, fs=0, d2=4.2)
PL(11, 2, J, MATIN, C38, [tom(pos=st(*GT), cap=-145, expr=[[0, "espoir"], [0.6, "timide-g"]], tete=[0, 0, -18]), lou(pos={"cles": [[0, st(1.9, -30.6)], [0.7, st(*GL)], [1, st(*GL)]]}, cap=145, expr=[[0, "joie"], [0.65, "surpris"]])], props=[GRILLE])
# 39 : de près : « T'as rien à me dire ? »
C39 = cam(*GT, 215, d=2.9, az=-6, h=4.7, vh=3.9, f=30, fs=3.2, d2=2.6)
PL(11, 3, J, MATIN, C39, [tom(pos=st(*GT), cap=215, parle=True, expr=[[0, "espoir"], [0.6, "inquiet"]], tete=[0, 0, 4])], props=[GRILLE, dit(C39, "T'as rien à me dire ?", 0.04, sy=0.76, D=6.6, px=84, larg=0.82)])

# ================= 12 « Moi, je réponds : Si. T'es en retard. »
scene(12, "T'es")
PL(12, 0, J, MATIN, cam(*GL, 150, d=2.9, az=8, h=4.7, vh=3.8, f=30, fs=3.2, d2=2.65), [lou(pos=st(*GL), cap=150, parle=True, expr=[[0, "pensif-hd"], [0.55, "malicieux"]], tete=K((0, [8, 0, 10]), (0.6, [0, 0, 0])), bras={"Right Arm": K((0, [20, 0, 0]), (0.3, [132, 0, 40]), (0.7, [60, 0, 20]))})], props=[GRILLE])
C41 = cam(-0.3, -29.0, 180, d=5.6, az=-6, h=4.8, vh=3.7, f=26, fs=0, d2=5.3)
# 41 : il passe devant Tom en riant ; Tom reste là
PL(12, 1, J, MATIN, C41, [lou(pos=va(0.5, -29.2, 1.1, -27.2), lineaire=True, expr="rire", parle=True), tom(pos=st(*GT), cap=205, expr=[[0, "surpris-g"], [0.5, "triste-bas"]], tete=K((0, [0, 0, 20]), (0.7, [-18, 0, 0])))], props=[GRILLE, dit(C41, "T'es en retard !", 0.05, sx=0.04, sy=0.76, D=13.0, px=100)])

# ================= 13 « Avant, on rigolait bien, tous les deux. Le jour de la rentrée, j'avais même lancé sa chaussure dans la fontaine. Toute la cour était pliée. »
scene(13, "Le", "lancé", "Toute")
FX, FY = 0.0, -5.4
C42 = cam(-0.1, -9.0, 180, d=4.5, az=8, h=4.4, vh=3.5, f=27, fs=0, d2=4.2)
# 42 : avant : les deux copains, morts de rire, bras dessus bras dessous
PL(13, 0, J, S, C42, [lou1(pos=st(-0.65, -9.0), cap=170, expr=[[0, "joie"], [0.5, "rire"]], saut=[0.25, 1.7], bras={"Left Arm": [100, 0, 60], "Right Arm": [20, 0, 0]}, tete=[0, 0, -14]), tom0(pos=st(0.55, -9.0), cap=190, expr=[[0, "rire"], [0.6, "joie"]], saut=[0.25, 2.0], bras={"Right Arm": [100, 0, -60]}, tete=[0, 0, 14])], props=[FONT, etiq(C42, "AVANT", 0.05, px=130, k=0.46, sy=0.82, fond="#c98a2a")])
# 43 : la rentrée : Lou brandit la basket bleue de Tom, qui sautille sur un pied
C43 = cam(-0.25, -9.0, 180, d=6.0, az=-6, h=4.4, vh=4.2, f=25, fs=0, d2=5.6)
PL(13, 1, J, S, C43, [lou1(pos=st(-0.95, -9.0), cap=190, main_d="basket" + BLEU, expr=[[0, "malicieux"], [0.5, "rire"]], bras={"Right Arm": K((0, [60, 0, 0]), (0.4, [165, 0, -6]), (1, [168, 0, 8]))}, saut=[0.15, 2.0]), tom0(pos=st(0.8, -9.1), cap=150, nus=["Right Leg"], expr=[[0, "surpris-d"], [0.5, "rire"]], jambes={"Right Leg": [46, 0, 0]}, saut=[0.4, 2.4], bras={"Left Arm": [100, 0, 20], "Right Arm": [120, 0, 0]}), lea(pos=st(-2.6, -6.4), cap=170, expr="rire"), dex(pos=st(2.4, -6.6), cap=170, expr="rire")],
   props=[FONT, etiq(C43, "LA RENTRÉE", 0.05, px=96, k=0.66, sy=0.82, fond="#c98a2a")])
# 44 : la basket vole, et plouf
fPl = 0.72
PL(13, 2, J, S, CK((0, (2.0, -11.6, 4.6), (-0.6, -6.6, 5.0)), (1, (1.6, -10.6, 5.4), (0.0, -5.6, 3.0)), f=26), [lou1(pos=st(-1.7, -9.0), cap=-35, expr="rire", bras={"Right Arm": K((0, [170, 0, 0]), (0.18, [60, 0, 0]))}, penche=K((0, -10), (0.18, 16), (1, 4)))],
   props=[FONT, {"type": "chaussure", "pos": [-1.2 * M, -8.6 * M, 6.0], "couleur": BLEU, "taille": 0.95, "trajet": {"cles": [[0, [-1.35 * M, -8.5 * M, 6.6]], [0.18, [-1.1 * M, -8.1 * M, 7.4]], [0.45, [-0.65 * M, -7.1 * M, 8.6]], [fPl, [-0.33 * M, -5.98 * M, 1.8]], [1, [-0.33 * M, -5.98 * M, 0.6]]]}, "tourne": K((0, [0, 0, 0]), (fPl, [420, 120, 60]))},
          {"type": "gerbe", "pos": [-0.33 * M, -5.98 * M, 1.7], "apparait": fPl, "n": 30, "force": 1.15}])
# 45 : toute la cour pliée de rire ; Tom, au milieu, une chaussette à l'air, ne rit plus tout à fait
RIEURS = lambda: [lea(pos=st(-1.7, -7.7), cap=205, expr="rire", bras=POINTE, saut=[0.2, 2.1]), dex(pos=st(1.8, -7.8), cap=150, expr="rire", saut=[0.3, 1.8]), malo(pos=st(-2.6, -9.0), cap=-110, expr="rire", penche=16), ben(pos=st(2.6, -9.2), cap=110, expr="rire", bras=POINTE), remy(pos=st(0.9, -6.9), cap=170, expr="rire", saut=[0.25, 2.4])]
FOULE13 = clones([("lea", 2.6, -6.6, 160), ("dex", -2.8, -6.9, 200), ("remy", -0.9, -2.9, 180), ("malo", 1.5, -2.6, 175), ("ben", 3.4, -7.8, 140), ("remy", -3.5, -8.2, -130)])
PL(13, 3, J, S, C((0.5, -15.6, 9.0), (0.0, -8.2, 2.4), (0.3, -14.4, 8.0), f=25), [tom0(pos=st(0.0, -9.4), cap=180, nus=["Right Leg"], expr=[[0, "rire"], [0.35, "gene"], [0.7, "triste-bas"]], jambes={"Right Leg": [24, 0, 0]}), lou1(pos=st(-0.95, -8.4), cap=-150, expr="rire", bras=JOIE, saut=[0.3, 2.0])] + RIEURS(), props=[FONT, bulle("Ha ha !", [-1.25 * M, -7.7 * M, 8.6], 2.6, 1, 0.08), bulle("Ha ha ha !", [1.05 * M, -7.7 * M, 9.0], 3.0, -1, 0.3)] + FOULE13)

# ================= 14 « Maintenant, il ne rit plus à rien. »
scene(14)
PL(14, 0, J, MATIN, C((2.4, -12.2, 5.2), (0.0, -8.0, 2.9), (2.1, -11.7, 5.0), f=26), [tom(pos=st(0.1, -8.0), cap=205, expr=[[0, "triste"], [0.55, "soupir"]], tete=K((0, [-6, 0, 0]), (0.6, [-18, 0, 0]))), lea(pos=st(-2.2, -5.0), cap=-140, expr="rire", saut=[0.2, 2.0]), dex(pos=st(-3.0, -5.6), cap=-40, expr="rire")], props=[FONT, feuilles(0.0, -8.0, dims=(12.0, 8.0, 9.0), n=8)])

# ================= 15 « Lundi, course de relais. Tom est dans mon équipe. Il part, il boite, il tombe. »
scene(15, "Tom", ("Il", 0), ("il", 2))
XC = 4.6                    # axe de la piste, à droite de la fontaine ; on court vers la caméra (vers -Y)
PISTE = [{"type": "couloirs", "y0": -13.6 * M, "y1": -1.6 * M, "xs": [(XC + d) * M for d in (-1.8, -0.6, 0.6, 1.8)]}]
ARR = {"type": "arrivee", "pos": [XC * M, -12.2 * M, 0.0], "larg": 13.4}
SP = dict(sans_cartable=True)
PUB = lambda: clones([("lea", XC - 2.6, -5.0, -90), ("ben", XC - 2.5, -6.2, -90), ("lea", XC - 2.7, -7.6, -80), ("ben", XC + 2.6, -5.6, 90), ("lea", XC + 2.5, -7.0, 90), ("ben", XC + 2.7, -8.4, 90)])
C47 = C((XC + 0.2, -17.6, 5.6), (XC, -7.5, 3.9), (XC + 0.1, -16.2, 4.9), f=24)
# 47 : la course : trois équipes, Lou en tête
PL(15, 0, J, J, C47, [lou(pos=va(XC, -3.4, XC, -7.4), lineaire=True, court=True, expr="determine", main_d="temoin", **SP), dex(pos=va(XC - 1.2, -3.2, XC - 1.2, -6.6), lineaire=True, court=True, expr="concentre", **SP), malo(pos=va(XC + 1.2, -3.0, XC + 1.2, -6.4), lineaire=True, court=True, expr="concentre", **SP), sport(pos=st(XC + 2.6, -10.0), cap=100, expr="joie", bras=JOIE), lea(pos=st(XC - 2.6, -9.0), cap=-90, expr="joie", saut=[0.3, 2.2], bras=JOIE), ben(pos=st(XC + 2.6, -9.0), cap=90, expr="joie", saut=[0.3, 1.9])],
   props=PISTE + PUB() + [ARR, etiq(C47, "LUNDI", 0.05, px=120, k=0.36, sy=0.17)])
# 48 : Lou tend le témoin à Tom
f48 = 0.62
PL(15, 1, J, J, C((XC + 2.7, -13.0, 4.6), (XC, -9.3, 3.3), (XC + 2.5, -12.6, 4.5), f=27), [tom(pos=st(XC, -10.0), cap=205, expr=[[0, "inquiet-g"], [0.6, "determine"]], tete=[0, 0, 10], bras={"Right Arm": K((0, [-20, 0, 0]), (f48, [-56, 0, 0]))}, penche=6, **SP), lou(pos=va(XC + 0.15, -7.4, XC + 0.1, -8.8), cap=180, court=True, main_d="temoin", expr=[[0, "determine"], [0.6, "joie"]], bras={"Right Arm": K((0, [40, 0, 0]), (f48, [82, 0, 0]))}, **SP), dex(pos=va(XC - 1.2, -7.6, XC - 1.2, -9.4), lineaire=True, court=True, expr="concentre", **SP)], props=PISTE + PUB())
# 49 : Tom part… et boite ; les autres le dépassent
PL(15, 2, J, J, C((XC + 0.6, -16.0, 3.6), (XC, -11.0, 3.2), (XC + 0.5, -16.6, 3.8), (XC, -12.0, 3.0), f=27), [tom(pos=va(XC, -9.6, XC, -11.6), lineaire=True, boite_cad=2.0, main_d="temoin", expr=[[0, "determine"], [0.45, "triste"], [0.75, "choc"]], penche=8, **SP), dex(pos=va(XC - 1.2, -8.6, XC - 1.25, -13.2), lineaire=True, court=True, expr="joie", **SP), malo(pos=va(XC + 1.2, -7.4, XC + 1.25, -12.6), lineaire=True, court=True, expr="joie", **SP)], props=PISTE)
# 50 : il tombe
PL(15, 3, J, J, C((XC + 1.6, -14.4, 3.0), (XC, -11.6, 1.9), (XC + 1.5, -14.2, 2.8), f=27), [tom(pos=va(XC, -11.0, XC, -11.7), cap=180, glisse=True, main_d="temoin", expr=[[0, "choc"], [0.6, "pleure"]], penche=K((0, 10), (0.4, 62), (1, 66)), z=K((0, 0.34), (0.4, -0.7), (1, -0.8)), bras={"Left Arm": [150, 0, 10], "Right Arm": [150, 0, -10]}, jambes={"Left Leg": K((0, [10, 0, 0]), (0.4, [-14, 0, 0])), "Right Leg": K((0, [10, 0, 0]), (0.4, [-22, 0, 0]))}, **SP)], props=PISTE + [poussiere([XC * M, -12.5 * M, 0.3], 0.36, 20, 0.7), eclat([XC * M + 1.6, -12.6 * M, 3.2], 0.38, 0.9)])

# ================= 16 « On finit derniers. Derrière les CP. »
scene(16, "Derrière")
# 51 : l'arrivée : les autres équipes sautent de joie
PL(16, 0, J, J, C((XC - 0.6, -17.6, 4.4), (XC, -11.6, 4.0), (XC - 0.4, -16.8, 4.2), f=25), [dex(pos=st(XC - 1.1, -12.9), cap=180, expr="joie", bras=JOIE, saut=[0.6, 2.4], **SP), malo(pos=st(XC + 1.1, -13.0), cap=180, expr="rire", bras=JOIE, saut=[0.6, 2.0], **SP), lou(pos=va(XC, -7.4, XC, -8.2), lineaire=True, expr="colere", **SP), tom(pos=va(XC + 0.8, -7.0, XC + 0.8, -7.6), lineaire=True, expr="triste", **SP)], props=PISTE + [ARR, {"type": "confettis", "pos": [XC * M, -12.6 * M, 0.5], "dims": [14.0, 6.0, 11.0], "n": 60, "taille": 0.34}])
# 52 : même les CP passent devant
PL(16, 1, J, J, C((XC + 1.3, -15.8, 3.0), (XC, -11.6, 2.7), (XC + 1.2, -15.2, 2.9), f=26), [cp(pos=va(XC - 0.75, -10.6, XC - 0.75, -13.0), lineaire=True, court=True, expr="joie", bras=JOIE), cp2(pos=va(XC + 0.35, -10.2, XC + 0.35, -12.7), lineaire=True, court=True, expr="rire", bras=JOIE), lou(pos=va(XC - 0.3, -8.6, XC - 0.3, -9.3), lineaire=True, expr=[[0, "colere"], [0.5, "furieux"]], **SP), tom(pos=va(XC + 1.0, -8.2, XC + 1.0, -8.8), lineaire=True, expr="gene", **SP)], props=PISTE + [ARR])

# ================= 17 « Alors j'ai crié, devant tout le monde : T'as qu'à demander pardon, au lieu de boiter ! »
scene(17, "T'as", "au")
LC, TC = (XC - 0.75, -9.6), (XC + 0.95, -9.8)
def rond(e="surpris", **k): return [lea(pos=st(XC - 2.3, -8.0), cap=-140, expr=e, **SP), malo(pos=st(XC - 0.9, -7.2), cap=180, expr=e, **SP), dex(pos=st(XC + 0.6, -7.1), cap=178, expr=e, **SP), ben(pos=st(XC + 2.2, -7.8), cap=140, expr=e, **SP), sport(pos=st(XC + 1.4, -6.0), cap=170, expr=e)]
CL17 = clones([("lea", XC - 0.1, -6.2, 180), ("ben", XC - 1.8, -6.4, 195), ("lea", XC + 2.9, -6.8, 150), ("malo", XC - 3.0, -7.0, -150)])
def tom_assis(**k): return tom(**dict(dict(pos=st(*TC), cap=160, assis=True, z=-1.45, expr="triste", bras={"Left Arm": [-34, 0, 14], "Right Arm": [-34, 0, -14]}, **SP), **k))
# 53 : au milieu de tout le monde, Lou explose
PL(17, 0, J, J, C((XC + 0.4, -15.6, 7.4), (XC, -9.0, 2.7), (XC + 0.3, -14.4, 6.8), f=25), [lou(pos=st(*LC), cap=-135, expr=[[0, "colere"], [0.4, "furieux"]], parle=True, bras={"Left Arm": K((0, [20, 0, 10]), (0.4, [60, 0, 40])), "Right Arm": K((0, [20, 0, -10]), (0.4, [60, 0, -40]))}, penche=6, **SP), tom_assis()] + rond(), props=PISTE + CL17)
# 54 : de près, il crie
C54 = cam(*LC, 205, d=2.9, az=-10, h=4.3, vh=3.9, f=28, fs=0, d2=2.45)
PL(17, 1, J, J, C54, [lou(pos=st(*LC), cap=205, parle=True, expr="furieux", penche=K((0, 0), (0.3, 12), (1, 14)), bras={"Right Arm": [80, 0, 4], "Left Arm": [-20, 0, 20]}, cligne=False, **SP)], props=PISTE + [dit(C54, "DEMANDE PARDON !", 0.1, sy=0.75, D=6.6, px=86, larg=0.8)])
# 55 : Tom, par terre, prend la phrase en pleine figure
PL(17, 2, J, J, cam(*TC, 160, d=2.9, az=-12, h=3.6, vh=2.2, f=28, fs=0, d2=2.6), [tom_assis(expr=[[0, "choc"], [0.5, "triste"]], cligne=False)], props=PISTE)

# ================= 18 « Plus personne n'a parlé. Tom a regardé ses chaussures. Puis il a regardé les miennes. Et il est parti. »
scene(18, "Tom", "Puis", "Et")
# 56 : le silence : la cour figée, vue d'en haut
PL(18, 0, J, J, CK((0, (XC + 0.2, -13.6, 13.0), (XC, -8.9, 2.0)), (1, (XC + 0.1, -13.0, 14.8), (XC, -8.7, 2.2)), f=24), [lou(pos=st(*LC), cap=-135, expr="colere", bras=HANCHES, **SP), tom_assis(expr="triste-bas")] + rond("choc"), props=PISTE + CL17)
# 57 : ses petites chaussures rouges
PL(18, 1, J, J, cam(*TC, 160, d=3.3, az=-18, h=4.4, vh=1.5, f=28, fs=0, d2=2.9), [tom_assis(expr="triste-bas", tete=[-26, 0, 0], bras={"Left Arm": [30, 0, 0], "Right Arm": [30, 0, 0]})], props=PISTE)
# 58 : les énormes baskets de Lou
PL(18, 2, J, J, PIEDS(*LC, 215, az=-20, d=2.2, d2=1.7, h=2.0, vh=0.6), [lou(pos=st(*LC), cap=215, expr="colere", bosse=K((0, 0.0), (0.5, 0.0), (0.75, 0.45), (1, 0.3)), **SP)], props=PISTE + [eclat([(LC[0]) * M - 1.6, LC[1] * M - 2.2, 2.2], 0.6, 0.7)])
# 59 : Tom s'en va, tout seul, de dos, tout le monde le regarde partir
PL(18, 3, J, J, C((XC + 0.3, -7.2, 7.4), (XC - 0.6, -13.0, 2.4), (XC + 0.2, -7.0, 7.8), f=25), [tom(pos=va(XC - 0.2, -11.6, XC - 0.8, -13.4), lineaire=True, expr="triste", tete=BAS, **SP), lou(pos=st(XC + 0.7, -9.4), cap=170, expr="colere", bras=CROISE, **SP), dex(pos=st(XC - 1.5, -9.7), cap=200, expr="surpris", **SP)], props=PISTE)

# ================= 19 « Mardi, à la grille, il n'y avait personne. »
scene(19, ("il", 0))
C60 = C((1.6, -38.5, 7.2), (0.0, -28.6, 3.8), (1.3, -37.0, 6.4), f=25)
# 60 : la grille ; Lou arrive en courant
PL(19, 0, J, MATIN, C60, [lou(pos=va(0.9, -35.5, 0.2, -31.0), lineaire=True, court=True, expr="joie"), marche(lea, 1.4, -28.0, "sourire", d=1.6), marche(malo, 0.4, -26.6, "sourire", d=1.6)], props=[GRILLE, etiq(C60, "MARDI", 0.05, px=130, k=0.46, sy=0.82), feuilles(0.3, -31.0, dims=(18.0, 12.0, 10.0), n=8)])
# 61 : le pilier, sans Tom : Lou cherche des yeux
PL(19, 1, J, MATIN, cam(-0.75, -28.6, 180, d=5.6, az=10, h=4.4, vh=3.5, f=26, fs=0, d2=5.2), [lou(pos=st(-0.2, -29.0), cap=195, expr=[[0, "curieux-d"], [0.35, "surpris-g"], [0.7, "pensif"]], tete=K((0, [0, 0, -30]), (0.3, [0, 0, -30]), (0.55, [0, 0, 32]), (0.8, [0, 0, 0])))], props=[GRILLE, feuilles(-1.6, -28.6, dims=(6.0, 5.0, 8.0), n=7)])

# ================= 20 « Mercredi, visite médicale. L'infirmière me colle contre la toise. Elle regarde. Elle regarde encore. »
scene(20, "L'infirmière", ("Elle", 0), ("Elle", 1))
XT, YT = -3.2, 5.9
def lou_toise(**k): return lou(**dict(dict(pos=[XT, YT], cap=180, z=0.26, sans_cartable=True), **k))
C62 = CC((2.6, -12.0, 6.6), (-0.8, 6.0, 4.6), (1.8, -10.4, 6.2), f=24)
# 62 : l'infirmerie
PL(20, 0, INF, INT, C62, [lou(pos=[[4.6, -1.0], [1.2, 2.2]], sans_cartable=True, expr="sourire"), infirmiere(pos=[-0.6, 5.2], cap=-160, expr="sourire", bras={"Right Arm": salue(2)})], props=[etiq(C62, "MERCREDI", 0.05, px=100, k=0.6, sy=0.82)], toise=9.0)
# 63 : elle le plaque contre la toise, le curseur descend sur sa tête
PL(20, 1, INF, INT, CC((-1.0, -7.4, 5.4), (-2.0, 6.0, 4.3), (-1.2, -6.4, 5.3), f=26), [lou_toise(expr=[[0, "sourire"], [0.55, "surpris-h"], [0.8, "sourire"]], tete=K((0, [0, 0, 0]), (0.6, [6, 0, 0]))), infirmiere(pos=[0.3, 4.8], cap=115, expr="concentre", bras={"Right Arm": K((0, [90, 0, 0]), (0.5, [146, 0, 0]))}, tete=[0, 0, 24])], toise=K((0, 9.0), (0.35, 9.0), (0.62, 6.62), (1, 6.62)))
# 64 : elle regarde
PL(20, 2, INF, INT, CC((-4.4, -3.6, 6.0), (-0.6, 5.2, 5.2), (-4.2, -3.2, 6.0), f=30), [lou_toise(expr="sourire-g", tete=[0, 0, 18]), infirmiere(pos=[-0.1, 4.4], cap=120, expr=[[0, "sourire"], [0.4, "curieux"]], penche=K((0, 0), (0.7, 8)), tete=[4, 0, 16])], toise=6.62)
# 65 : elle regarde encore, le nez sur les chiffres
PL(20, 3, INF, INT, CC((-3.6, -1.4, 6.6), (-1.6, 5.8, 6.1), (-3.5, -0.8, 6.6), f=32), [lou_toise(expr=[[0, "sourire-g"], [0.5, "inquiet-g"]], tete=[0, 0, 18]), infirmiere(pos=[-0.9, 4.6], cap=125, expr=[[0, "curieux"], [0.45, "surpris"]], penche=K((0, 6), (0.5, 14)), tete=[4, 0, 10])], toise=6.62)

# ================= 21 « Un mètre trente-quatre. Comme en septembre. »
scene(21, "Comme")
C66 = CC((-1.6, -0.6, 7.6), (-3.1, 6.6, 6.3), (-2.0, 0.6, 7.4), f=34)
PL(21, 0, INF, INT, C66, [lou_toise(expr="surpris-h", tete=[8, 0, 0])], props=[etiq(C66, "1 m 34", 0.3, px=150, k=0.56, sy=0.78)], toise=6.62)
C67 = camS(XT, YT, 180, d=2.7, az=-8, h=5.0, vh=4.2, f=30, fs=0, d2=2.45)
PL(21, 1, INF, INT, C67, [lou_toise(expr=[[0, "surpris"], [0.5, "inquiet"]], cligne=False)], props=[etiq(C67, "SEPTEMBRE : 1 m 34", 0.12, px=60, k=0.86, sy=0.8, ratio=0.2, fond="#c98a2a")], toise=6.62)

# ================= 22 « J'ai dit : Impossible. J'ai pris trois pointures. Elle a baissé les yeux. Des deux pieds ? »
scene(22, ("J'ai", 1), "Elle", "Des")
C68 = camS(XT, 4.4, 180, d=3.3, az=10, h=4.6, vh=3.9, f=29, fs=0, d2=3.0)
PL(22, 0, INF, INT, C68, [lou(pos=[XT, 4.4], cap=180, sans_cartable=True, parle=True, expr=[[0, "colere"], [0.5, "determine"]], bras={"Left Arm": K((0, [20, 0, 0]), (0.45, [60, 0, 36])), "Right Arm": K((0, [20, 0, 0]), (0.45, [60, 0, -36]))}, penche=5)], props=[dit(C68, "IMPOSSIBLE !", 0.42, sy=0.76, D=8.0, px=120)], toise=6.62)
PL(22, 1, INF, INT, CC((-0.2, -7.6, 3.0), (-2.6, 4.2, 3.3), (-0.6, -6.6, 2.9), f=27), [lou(pos=[XT, 4.2], cap=175, sans_cartable=True, parle=True, expr="fier", jambes={"Right Leg": K((0, [0, 0, 0]), (0.35, [44, 0, 0]), (1, [40, 0, 0]))}, bras={"Right Arm": K((0, [20, 0, 0]), (0.35, [50, 0, 0])), "Left Arm": [10, 0, 24]}), infirmiere(pos=[0.7, 5.0], cap=140, expr="curieux", bras=HANCHES)], toise=6.62)
PL(22, 2, INF, INT, camS(0.7, 4.6, 160, d=3.0, az=-6, h=5.6, vh=5.0, f=29, fs=0, d2=2.8), [infirmiere(pos=[0.7, 4.6], cap=160, expr=[[0, "curieux"], [0.3, "surpris-bas"], [0.7, "inquiet-bas"]], tete=K((0, [0, 0, 0]), (0.4, [-24, 0, 8])))], toise=6.62)
C71 = CC((-1.4, -1.8, 2.6), (-3.1, 3.4, 0.8), (-1.8, -1.0, 2.4), f=28)
PL(22, 3, INF, INT, C71, [lou(pos=[XT, 4.0], cap=180, sans_cartable=True, expr="surpris", bosse=0.35)], props=[dit(C71, "Des deux pieds ?", 0.25, sy=0.7, D=5.4, px=80, larg=0.7)], toise=6.62)

# ================= 23 « J'ai enlevé la droite. Mon pied nageait dedans. J'ai tiré sur la gauche. Elle n'est pas venue. »
scene(23, "Mon", ("J'ai", 1), "Elle")
LIT = [8.2, 0.2]; CLIT = 128     # assis au bord du lit d'examen, de trois quarts ; la chaussure gauche (celle du caillou) est du côté de la caméra
def lou_lit6(**k): return lou(**dict(dict(pos=LIT, cap=CLIT, assis=True, z=1.25, sans_cartable=True), **k))
def CLt(dx, dy, h, vx=0.0, vz=4.0, f=28, r=0.94):   # caméra autour de Lou assis : (dx, dy) = place par rapport à lui
    v = [LIT[0] - 1.0 + vx, LIT[1] - 0.7, vz]; d = [LIT[0] + dx, LIT[1] + dy, h]; return CC(d, v, [v[i] + (d[i] - v[i]) * r for i in range(3)], v, f=f)
VERS_CAM = 34     # il tourne la tête vers la caméra
f72 = 0.62
# 72 : assis sur le lit, il enlève la chaussure droite
PL(23, 0, INF, INT, CLt(1.6, -12.2, 5.4, vz=4.0), [lou_lit6(nus=["Right Leg"], main_d="basket" + ORANGE, expr=[[0, "concentre"], [0.4, "surpris"]], tete=[-4, 0, VERS_CAM], bras={"Left Arm": [36, 0, 0], "Right Arm": K((0, [70, 0, 0]), (0.45, [112, 0, 6]), (1, [104, 0, 10]))}, penche=K((0, 14), (0.5, 2)))])
# 73 : le petit pied en chaussette dans la chaussure immense
fx, fy = -math.sin(math.radians(CLIT)), math.cos(math.radians(CLIT)); PR = [LIT[0] + 1.15 * fx - 0.5 * -math.cos(math.radians(CLIT)), LIT[1] + 1.15 * fy + 0.5 * math.sin(math.radians(CLIT))]
PL(23, 1, INF, INT, CC((PR[0] - 8.6, PR[1] + 2.0, 6.6), (PR[0] + 0.1, PR[1] + 0.3, 2.5), (PR[0] - 8.0, PR[1] + 1.9, 6.3), f=27), [lou_lit6(nus=["Right Leg"], expr="surpris-bas", tete=[-20, 0, 0], z=K((0, 0.75), (0.25, 0.35), (0.5, 0.7), (0.75, 0.35), (1, 0.6)), jambes={"Right Leg": K((0, [36, 0, 0]), (0.3, [24, 0, -5]), (0.5, [34, 0, 6]), (0.7, [24, 0, -5]), (1, [32, 0, 4])), "Left Leg": [96, 0, -24]})], props=[{"type": "chaussure", "pos": [PR[0], PR[1], 0.05], "cap": CLIT, "taille": 1.7, "couleur": ORANGE}])
# 74 : il tire sur la gauche, de toutes ses forces
PL(23, 2, INF, INT, CLt(-1.6, -11.0, 4.8, vz=3.7, f=29), [lou_lit6(nus=["Right Leg"], bosse=0.35, tete=[-2, 0, VERS_CAM - 10], expr=[[0, "concentre"], [0.4, "colere"], [0.75, "furieux"]], jambes={"Right Leg": [40, 0, 0], "Left Leg": K((0, [92, 0, 0]), (0.35, [104, 0, 0]), (0.55, [92, 0, 0]), (1, [108, 0, 0]))}, bras={"Left Arm": K((0, [72, 0, 0]), (0.35, [56, 0, 0]), (0.55, [74, 0, 0]), (1, [52, 0, 0])), "Right Arm": K((0, [70, 0, 24]), (0.35, [54, 0, 24]), (0.55, [72, 0, 24]), (1, [50, 0, 24]))}, penche=K((0, 18), (0.35, -8), (0.55, 16), (1, -14)))])
# 75 : l'infirmière tire aussi : rien
IX, IY = LIT[0] + 4.4 * fx, LIT[1] + 4.4 * fy
PL(23, 3, INF, INT, CC((LIT[0] + 1.0, LIT[1] - 14.2, 5.6), (LIT[0] - 2.2, LIT[1] - 1.4, 3.8), (LIT[0] + 0.7, LIT[1] - 13.4, 5.5), f=26), [lou_lit6(nus=["Right Leg"], bosse=0.4, tete=[0, 0, VERS_CAM], expr=[[0, "choc"], [0.6, "peur"]], jambes={"Right Leg": [30, 0, 0]}, bras={"Left Arm": [-40, 0, 20], "Right Arm": [-40, 0, -20]}), infirmiere(pos=[[IX, IY], [IX + 0.5 * fx, IY + 0.5 * fy]], cap=CLIT - 180, glisse=True, expr="concentre", tete=[0, 0, -30], bras=TIRE, penche=K((0, 4), (0.4, -18), (0.6, -4), (1, -20)))])

# ================= 24 « Je n'avais pas grandi. C'était le caillou. »
scene(24, "C'était")
PL(24, 0, INF, INT, CLt(-1.4, -7.4, 5.6, vx=0.9, vz=4.9, f=31), [lou_lit6(nus=["Right Leg"], bosse=0.4, jambes={"Left Leg": [62, 0, 0]}, expr=[[0, "surpris"], [0.5, "peur-bas"]], cligne=False, bras={"Left Arm": [30, 0, 0], "Right Arm": [30, 0, 0]}, tete=K((0, [0, 0, 24]), (0.8, [-16, 0, 10])))])
f77 = fr(BORNES[24][1], T(24, "caillou"))
PL(24, 1, INF, INT, CC((LIT[0] - 2.2, LIT[1] - 9.4, 7.8), (LIT[0] - 0.55, LIT[1] - 1.2, 3.6), (LIT[0] - 2.0, LIT[1] - 8.5, 7.3), f=28), [lou_lit6(nus=["Right Leg"], bosse=K((0, 0.4), (f77, 0.45), (f77 + 0.3, 1.0), (1, 0.95)), jambes={"Left Leg": [50, 0, 0], "Right Leg": [40, 0, 0]}, tete=[-14, 0, 20], expr="choc")], props=[eclat([LIT[0] - 1.9, LIT[1] - 2.8, 5.0], f77 + 0.02, 0.5, 0.18)])

# ================= 25 « Quand il pousse un tout petit peu chaque jour, tu ne le sens pas. Tu crois que c'est toi. »
scene(25, "tu", ("Tu", 1))
SB = [3.2, -7.0, 0.26]
def soulier25(c, **k): return dict({"type": "chaussure", "pos": SB, "cap": 158, "taille": 1.5, "couleur": ORANGE, "caillou": c}, **k)
C78 = CC((5.0, -14.6, 4.8), (3.0, -7.5, 1.0), (4.8, -13.8, 4.6), f=28); C79 = CC((4.8, -13.8, 4.6), (3.0, -7.5, 1.1), (4.6, -13.0, 4.5), f=28)
PL(25, 0, CHAUS, J, C78, [], props=[soulier25(K((0, 0.04), (0.3, 0.1), (0.6, 0.18), (1, 0.28))), etiq(C78, "JOUR 1", 0.02, fin=0.35, px=130, k=0.5), etiq(C78, "JOUR 12", 0.37, fin=0.7, px=130, k=0.5), etiq(C78, "JOUR 30", 0.72, px=130, k=0.5)])
PL(25, 1, CHAUS, J, C79, [], props=[soulier25(K((0, 0.3), (0.5, 0.6), (1, 0.95))), etiq(C79, "JOUR 60", 0.02, fin=0.48, px=130, k=0.5), etiq(C79, "JOUR 100", 0.5, px=130, k=0.54)])
# 80 : Lou devant la vitrine, tout fier, à la rentrée : c'était pas lui
PL(25, 2, CHAUS, J, camS(-1.8, -7.0, 185, d=4.4, az=-12, h=3.6, vh=3.4, f=27, fs=0, d2=4.0), [lou(pos=[-1.8, -7.0], cap=185, sans_cartable=True, bosse=K((0, 0), (0.6, 0.0), (0.8, 0.6)), expr=[[0, "fier"], [0.55, "surpris-bas"]], bras=HANCHES, tete=K((0, [6, 0, 0]), (0.5, [6, 0, 0]), (0.75, [-26, 0, 0])))])

# ================= 26 « Depuis septembre. La fontaine. »
scene(26, "La")
C81 = CLt(-2.0, -9.4, 5.5, vx=0.7, vz=4.7, f=30, r=0.86)
PL(26, 0, INF, INT, C81, [lou_lit6(nus=["Right Leg"], bosse=0.95, jambes={"Left Leg": [62, 0, 0]}, expr=[[0, "pensif-bas"], [0.45, "pensif"], [0.75, "choc"]], cligne=False, bras={"Left Arm": [40, 0, 0], "Right Arm": [40, 0, 0]}, tete=K((0, [-14, 0, 14]), (0.6, [-10, 0, 14]), (0.8, [2, 0, 26])))], props=[etiq(C81, "SEPTEMBRE", 0.22, px=104, k=0.62, sy=0.84, fond="#c98a2a")])
# 82 : la fontaine, vide, froide
PL(26, 1, J, S, C((0.7, -12.6, 6.4), (0.0, -5.6, 3.0), (0.5, -11.2, 6.0), f=26), [], props=[FONT, feuilles(0.0, -7.0, dims=(14.0, 8.0, 9.0), n=10)])

# ================= 27 « Sa chaussure, elle était neuve. Elle n'est jamais remontée. Et depuis, Tom portait celles de son petit frère. Deux tailles en dessous. »
scene(27, "Elle", "Et", "celles", "Deux")
# 83 : la basket bleue flotte dans le bassin…
B83 = [-0.36 * M, -6.0 * M]     # dans l'eau : le bassin fait 3,55 studs de rayon autour de y = -5,4 m
PL(27, 0, J, S, C((-0.95, -8.7, 6.6), (-0.3, -6.0, 1.3), (-0.9, -8.4, 6.2), f=27), [], props=[FONT, {"type": "chaussure", "pos": [*B83, 1.35], "cap": 200, "couleur": BLEU, "taille": 1.05, "trajet": {"cles": [[0, [*B83, 1.35]], [0.35, [B83[0] + 0.3, B83[1], 1.5]], [0.7, [B83[0] + 0.5, B83[1], 1.32]], [1, [B83[0] + 0.7, B83[1], 1.2]]]}, "tourne": K((0, [0, 6, 200]), (0.5, [8, -8, 214]), (1, [16, 6, 226]))}])
# 84 : …et coule ; Tom, penché au bord, tend le bras trop tard
f84 = 0.6
PL(27, 1, J, S, C((1.7, -9.7, 7.4), (-0.55, -6.45, 2.4), (1.5, -9.4, 7.2), f=25), [tom0(pos=st(-1.15, -7.35), cap=-40, nus=["Right Leg"], expr=[[0, "choc"], [0.5, "triste-bas"]], penche=K((0, 14), (0.4, 34), (1, 28)), bras={"Right Arm": K((0, [60, 0, 0]), (0.4, [96, 0, 0])), "Left Arm": [40, 0, 0]})], props=[FONT, {"type": "chaussure", "pos": [*B83, 1.1], "cap": 226, "couleur": BLEU, "taille": 1.05, "trajet": {"cles": [[0, [B83[0] + 0.7, B83[1], 1.3]], [f84, [B83[0] + 0.7, B83[1], 0.2]], [1, [B83[0] + 0.7, B83[1], -0.6]]]}, "tourne": K((0, [14, 4, 226]), (1, [50, 10, 250]))}])
# 85 : chez Tom : son petit frère lui tend ses chaussures
PL(27, 2, MAISON, MATIN, CC((3.0, -13.0, 5.0), (0.0, -2.6, 3.4), (2.6, -12.2, 4.9), f=28), [tom0(pos=[1.4, -3.4], cap=150, nus=["Right Leg", "Left Leg"], expr=[[0, "triste"], [0.6, "timide"]], tete=[-12, 0, -10]), frere(pos=[[-1.8, 2.0], [-1.2, -3.2]], cap=-150, expr="sourire", main_d="basket" + ROUGE, bras={"Right Arm": [92, 0, 0]})], porte=100)
# 86 : il essaie d'y entrer le pied
PL(27, 3, MAISON, MATIN, CC((3.4, -9.4, 3.2), (1.1, -3.9, 1.6), (3.1, -8.9, 3.0), f=28), [tom(pos=[1.2, -3.4], cap=165, expr="choc", boite=None, z=K((0, 0.9), (0.35, 0.34), (0.5, 0.6), (0.7, 0.34)), penche=14, bras=TIRE, tete=BAS)], porte=100, props=[eclat([2.6, -4.8, 2.0], 0.4, 0.6, 0.4)])
# 87 : deux tailles en dessous
C87 = CC((2.6, -8.6, 2.0), (1.2, -3.8, 0.3), (2.3, -8.1, 1.9), f=30)
PL(27, 4, MAISON, MATIN, C87, [tom(pos=[1.2, -3.4], cap=165, expr="triste")], porte=100, props=[etiq(C87, "2 TAILLES", 0.12, px=120, k=0.5, sy=0.78, D=2.4), etiq(C87, "EN DESSOUS", 0.4, px=100, k=0.56, sy=0.52, D=2.4)])

# ================= 28 « Il n'avait pas de caillou. Il avait mal aux pieds. Et chaque matin, il était venu me laisser une chance. »
scene(28, ("Il", 1), "Et", "me")
# 88 : une petite chaussure retournée : rien n'en tombe
PL(28, 0, MAISON, MATIN, CC((1.2, -12.0, 4.4), (0.4, -4.6, 3.4), (1.1, -11.4, 4.3), f=30), [tom(pos=[0.4, -4.6], cap=180, nus=["Right Leg"], main_d="basket" + ROUGE, boite=None, expr=[[0, "triste"], [0.5, "soupir"]], bras={"Right Arm": K((0, [90, 0, 10]), (0.3, [100, 10, 10]), (0.5, [90, -10, 10]), (0.7, [100, 10, 10]), (1, [90, 0, 10]))}, tete=[-10, 0, 0])], porte=0)
# 89 : la rue, il marche en serrant les dents
PL(28, 1, J, MATIN, C((1.7, -39.8, 4.4), (0.0, -44.2, 3.2), (1.5, -39.4, 4.3), (0.0, -43.4, 3.2), f=28), [tom(pos=va(0.0, -45.0, 0.0, -43.4), lineaire=True, expr=[[0, "triste"], [0.35, "choc"], [0.65, "pleure"]])])
# 90 : à la grille, sous la pluie de feuilles, il attend
PL(28, 2, J, MATIN, C((1.4, -36.5, 5.6), (-1.0, -28.4, 3.4), (1.0, -35.0, 5.0), f=26), [tom(pos=st(*PIL), cap=180, expr=[[0, "triste"], [0.5, "espoir"]], tete=K((0, [-14, 0, 0]), (0.5, [0, 0, 22])))], props=[GRILLE, feuilles(-0.6, -29.5, dims=(12.0, 8.0, 10.0), n=16)])
# 91 : Lou passe sans le voir, en courant ; Tom baisse la main
PL(28, 3, J, MATIN, cam(-0.9, -28.8, 180, d=4.8, az=8, h=4.4, vh=3.4, f=27, fs=0, d2=4.5), [tom(pos=st(-1.5, -28.6), cap=195, expr=[[0, "espoir"], [0.55, "triste"]], bras={"Right Arm": K((0, [130, 0, -8]), (0.5, [130, 0, 10]), (0.9, [8, 0, 0]))}, tete=K((0, [0, 0, 10]), (0.8, [-14, 0, 0]))), lou(pos=va(1.0, -31.2, 0.5, -26.0), lineaire=True, court=True, expr="joie")], props=[GRILLE])

# ================= 29 « J'ai couru chez lui. Enfin, j'ai boité. Clonc. Clonc. Clonc. Toute la rue m'a regardé les pieds. »
scene(29, "Enfin", "Clonc", ("Clonc", 1), ("Clonc", 2), "Toute")
GG = lambda a=1.35, b=1.75: {"Right Leg": 1.0, "Left Leg": b}
# 92 : il jaillit par la grille de l'école
PL(29, 0, J, J, C((0.9, -37.2, 3.6), (0.1, -29.5, 3.4), (0.7, -36.4, 3.4), f=25), [lou(pos=va(0.2, -26.5, 0.1, -31.6), lineaire=True, court=True, grosses=GG(b=1.7), bosse=0.5, sans_cartable=True, expr="determine"), infirmiere(pos=st(1.3, -25.4), cap=170, expr="surpris")], props=[GRILLE])
# 93 : …enfin, il boite
PL(29, 1, J, J, C((1.7, -38.6, 4.4), (0.1, -44.0, 3.0), (1.4, -37.6, 4.3), (0.1, -42.8, 3.0), f=26), 
   [lou(pos=va(0.0, -44.6, 0.2, -42.6), lineaire=True, boite="Left Leg", grosses=GG(), bosse=0.6, sans_cartable=True, expr=[[0, "determine"], [0.35, "choc"], [0.6, "triste"]])])
# 94 : clonc : la chaussure s'écrase sur les pavés
def tombe(f0=0.3, h=0.8): return K((0, h), (f0, 0.0), (1, 0.0))
def clonc(x, y, az, texte, sx, h=3.2, d=3.7):
    c = cam(x + 0.28, y, 180, d=d, az=az, h=h, vh=1.9, f=28, fs=0, d2=d - 0.3)
    return c, [lou(pos=st(x, y), cap=180, grosses=GG(), bosse=0.7, sans_cartable=True, expr="triste", z=tombe(), jambes={"Left Leg": K((0, [22, 0, 0]), (0.3, [0, 0, 0]))})], [dit(c, texte, 0.28, sx=sx, sy=0.8, D=4.6, px=130, larg=0.36, queue=1), poussiere([x * M + 1.2, y * M - 1.0, 0.3], 0.28, 16, 0.55)]
c, p, q = clonc(0.0, -44.5, -26, "CLONC !", 0.52); PL(29, 2, J, J, c, p, props=q)
# 95 : clonc : les volets s'ouvrent, la dame chic et le livreur sursautent
PL(29, 3, J, J, C((1.4, -41.0, 6.4), (0.0, -47.0, 2.4), (1.2, -41.4, 6.2), f=25), [lou(pos=st(0.0, -46.6), cap=0, grosses=GG(), bosse=0.7, sans_cartable=True, expr="triste", z=tombe(0.25), jambes={"Left Leg": K((0, [22, 0, 0]), (0.25, [0, 0, 0]))}), dame(pos=st(-1.7, -47.6), cap=-60, grosses={"Right Leg": 2.4}, expr=[[0, "curieux"], [0.25, "choc"]], saut=[0.35, 1.5]), livreur(pos=st(1.7, -48.0), cap=60, expr=[[0, "sourire"], [0.25, "choc"]], saut=[0.35, 1.5])], props=[bulle("CLONC !", [0.3 * M, -46.8 * M, 8.2], 4.0, -1, 0.24, px=140), poussiere([-1.0, -46.4 * M, 0.3], 0.25, 14, 0.5)])
c, p, q = clonc(0.0, -50.0, 22, "CLONC !", 0.52, h=2.4, d=3.4); PL(29, 4, J, J, c, p, props=q)
# 97 : toute la rue, immobile, lui regarde les pieds
PL(29, 5, J, J, CK((0, (0.5, -40.0, 8.0), (0.0, -48.0, 1.8)), (1, (0.4, -41.6, 6.6), (0.0, -48.4, 1.6)), f=24), [lou(pos=va(0.0, -48.2, 0.0, -47.4), lineaire=True, boite="Left Leg", grosses=GG(), bosse=0.7, sans_cartable=True, expr=[[0, "gene"], [0.5, "triste-bas"]]), maire(pos=st(-1.7, -46.4), cap=-120, expr="surpris-bas", **{k: v for k, v in TROT.items()}), dame(pos=st(1.6, -46.8), cap=110, grosses={"Right Leg": 2.4}, expr="triste-bas", tete=BAS), livreur(pos=st(2.0, -49.0), cap=80, expr="surpris", tete=BAS), facteur(pos=st(-1.9, -49.6), cap=-70, expr="inquiet", tete=BAS), papi(pos=st(-1.2, -52.0), cap=-30, expr="inquiet", tete=BAS), marchand(pos=st(1.2, -52.2), cap=30, expr="surpris", tete=BAS)])

# ================= 30 « Il a ouvert. J'ai dit : Pardon si tu l'as mal pris. »
scene(30, "J'ai", "Pardon")
LD, TD = [-1.3, -5.6], [0.9, 0.9]
LK = dict(grosses=GG(), sans_cartable=True)
def louD(**k): return lou(**dict(dict(pos=LD, cap=-18, bosse=0.7, **LK), **k))
def tomD(**k): return tom(**dict(dict(pos=TD, cap=172, sans_cartable=True, z=0.79), **k))
# 98 : la porte s'ouvre
PL(30, 0, MAISON, J, CC((3.6, -21.0, 7.0), (0.0, -1.0, 4.9), (3.0, -18.8, 6.4), f=26), [louD(expr="inquiet"), tomD(pos=K((0, [0.9, 5.5]), (0.42, [0.9, 5.5]), (0.95, [0.9, 1.6]), (1, [0.9, 1.6])), expr=[[0, "triste"], [0.7, "surpris"]])], porte=K((0, 0), (0.1, 0), (0.5, 100), (1, 100)))
# 99 : Lou, tout petit devant la porte
PL(30, 1, MAISON, J, camS(LD[0], LD[1], 180, d=3.6, az=14, h=5.8, vh=4.0, f=30, fs=0, d2=3.35), [louD(cap=172, expr=[[0, "gene"], [0.5, "inquiet"]], tete=K((0, [-10, 0, 0]), (0.6, [2, 0, 0])))], porte=100)
C100 = CC((5.4, -14.2, 5.4), (-0.2, -3.2, 4.0), (5.1, -13.5, 5.3), f=27)
PL(30, 2, MAISON, J, C100, [louD(cap=-60, parle=True, expr=[[0, "gene"], [0.5, "timide-d"]], tete=[0, 0, -26]), tomD(pos=[0.9, -0.9], z=0.79, cap=150, expr=[[0, "curieux"], [0.6, "colere"]], bras=CROISE)], porte=100, props=[dit(C100, "Pardon… si tu l'as mal pris.", 0.05, sy=0.8, D=11.0, px=84)])

# ================= 31 « Et le caillou a grossi. Ça ne marche pas, les pardons avec un si. »
scene(31, "Ça", "les")
f101 = fr(BORNES[31][0], T(31, "grossi"))
C101 = camS(LD[0] + 0.5, LD[1], 180, d=3.7, az=-20, h=4.0, vh=2.4, f=27, fs=0, d2=3.9)
gr = K((0, 1.75), (f101, 1.75), (f101 + 0.14, 2.35), (f101 + 0.26, 2.1), (1, 2.15))
PL(31, 0, MAISON, J, C101, [louD(cap=172, grosses={"Right Leg": 1.0, "Left Leg": gr}, bosse=K((0, 0.7), (f101, 0.7), (f101 + 0.14, 1.15), (1, 0.95)), expr="choc")], porte=100, props=[eclat([LD[0] + 2.4, LD[1] - 3.6, 3.6], f101 + 0.06, 0.9), poussiere([LD[0] + 1.6, LD[1] - 1, 0.3], f101 + 0.02, 16, 0.6)])
G3 = {"Right Leg": 1.0, "Left Leg": 2.15}
def louG(**k): return louD(**dict(dict(grosses=G3, bosse=0.95), **k))
# 102 : ils regardent tous les deux la chaussure
PL(31, 1, MAISON, J, CC((5.8, -14.4, 4.6), (-0.3, -3.6, 3.3), (5.4, -13.8, 4.5), f=28), [louG(cap=-60, expr=[[0, "choc"], [0.6, "gene"]], tete=[-20, 0, -20]), tomD(pos=[1.0, -0.9], cap=150, expr=[[0, "surpris-bas"], [0.6, "colere"]], bras=CROISE, tete=[-14, 0, 0])], porte=100)
# 103 : Tom hausse un sourcil : pas de « si »
C103 = camS(1.0, -0.9, 180, d=2.7, az=-12, h=5.0, vh=4.4, f=30, fs=0, d2=2.5)
PL(31, 2, MAISON, J, C103, [tomD(pos=[1.0, -0.9], cap=180, expr=[[0, "colere"], [0.5, "soupir"]], bras=CROISE, tete=K((0, [0, 0, -8]), (0.3, [0, 0, 8]), (0.6, [0, 0, -8]), (0.9, [0, 0, 4])))], porte=100, props=[dict(etiq(C103, "SI", 0.3, px=200, k=0.3, ratio=0.5, sx=0.48, sy=0.82)), {"type": "croix", "pos": devant(C103, 0.48, 0.82, 4.4), "taille": 0.33, "hud": [0.48, 0.82, 4.4], "apparait": 0.62}])

# ================= 32 « Alors j'ai recommencé. J'ai lancé ta chaussure. J'ai fait rire tout le monde. Et toi, tu as eu mal pendant trois mois. Pardon, Tom. »
scene(32, ("J'ai", 1), ("J'ai", 2), "Et", "Pardon")
PL(32, 0, MAISON, J, camS(LD[0], LD[1], 170, d=3.5, az=14, h=6.0, vh=4.2, f=32, fs=0, d2=3.2), [louG(cap=170, expr=[[0, "gene"], [0.4, "triste"], [0.8, "determine"]], tete=K((0, [-20, 0, 0]), (0.7, [2, 0, 0])), bras={"Left Arm": [6, 0, 4], "Right Arm": [6, 0, -4]})], porte=100)
# 105 : la basket bleue, encore une fois, vers la fontaine
PL(32, 1, J, S, CK((0, (0.3, -13.0, 5.4), (-0.35, -7.0, 4.9)), (1, (0.3, -12.4, 5.8), (-0.1, -6.0, 3.6)), f=25), [lou1(pos=st(-1.7, -9.0), cap=-35, expr="rire", bras={"Right Arm": [70, 0, 0]}, penche=12), tom0(pos=st(1.0, -8.4), cap=60, nus=["Right Leg"], expr="choc", tete=[0, 0, 0], bras={"Right Arm": [120, 0, 0], "Left Arm": [120, 0, 0]})],
   props=[FONT, {"type": "chaussure", "pos": [-1.0 * M, -8.0 * M, 7.0], "couleur": BLEU, "taille": 0.95, "trajet": {"cles": [[0, [-1.15 * M, -8.2 * M, 7.2]], [0.4, [-0.75 * M, -7.3 * M, 8.5]], [0.8, [-0.33 * M, -5.98 * M, 1.9]], [1, [-0.33 * M, -5.98 * M, 0.6]]]}, "tourne": K((0, [0, 0, 0]), (0.8, [320, 90, 60]))}, {"type": "gerbe", "pos": [-0.33 * M, -5.98 * M, 1.7], "apparait": 0.8, "n": 26, "force": 1.1}])
# 106 : la cour qui rit, Tom au milieu
PL(32, 2, J, S, C((0.2, -13.4, 4.6), (0.0, -8.6, 3.3), (0.1, -12.6, 4.6), f=27), [tom0(pos=st(0.0, -9.6), cap=180, nus=["Right Leg"], expr=[[0, "gene"], [0.5, "triste"]], tete=K((0, [0, 0, 20]), (0.4, [0, 0, -20]), (0.8, [-10, 0, 0]))), lou1(pos=st(-1.2, -8.2), cap=-155, expr="rire", bras=JOIE, saut=[0.3, 2.0])] + RIEURS(), props=[FONT] + FOULE13)
# 107 : Tom écoute ; ses yeux brillent
PL(32, 3, MAISON, J, camS(1.0, -0.9, 180, d=2.7, az=10, h=5.0, vh=4.4, f=31, fs=0, d2=2.35), [tomD(pos=[1.0, -0.9], cap=180, expr=[[0, "colere"], [0.3, "surpris"], [0.65, "triste"]], bras=[[0, CROISE], [0.45, {"Left Arm": [4, 0, 0], "Right Arm": [4, 0, 0]}]], cligne=False)], porte=100)
C108 = camS(LD[0], LD[1], 172, d=3.3, az=16, h=6.2, vh=4.4, f=33, fs=0, d2=2.95)
PL(32, 4, MAISON, J, C108, [louG(cap=172, parle=True, expr=[[0, "triste"], [0.6, "pleure"]], cligne=False)], porte=100, props=[dit(C108, "Pardon, Tom.", 0.02, sy=0.8, D=6.4, px=120)])

# ================= 33 « Il n'a rien dit. Il s'est assis par terre, il a attrapé ma chaussure, et il a tiré. Elle est venue d'un coup. »
scene(33, ("Il", 1), T(33, "attrapé") - 0.30, "et", "Elle")
PL(33, 0, MAISON, J, CC((6.4, -13.0, 4.8), (-0.2, -3.4, 3.5), (6.1, -12.6, 4.8), f=28), [louG(cap=-60, expr="triste-d", tete=[4, 0, -20]), tomD(pos=[1.0, -0.9], cap=145, expr=[[0, "triste-d"], [0.6, "soupir"]])], porte=100)
# 110 : il s'assoit par terre, devant Lou
LE, TE = [-1.6, -6.4], [2.6, -7.3]     # face à face devant la maison : Lou debout, Tom assis par terre
LA = dict(pos=LE, cap=-78); TA = dict(pos=TE, cap=92, assis=True, sans_cartable=True, boite=None)
C110 = CC((1.4, -20.0, 5.7), (0.95, -6.8, 3.0), (1.2, -19.0, 5.4), f=26)
PL(33, 1, MAISON, J, C110, [louG(expr=[[0, "triste"], [0.5, "surpris"]], tete=K((0, [0, 0, -14]), (0.6, [-16, 0, -14])), **LA), tom(expr=[[0, "neutre"], [0.6, "determine"]], z=K((0, 0.2), (0.55, -1.42), (1, -1.42)), **TA)], porte=100)
# 111 : il attrape la chaussure à deux mains
def jl(a): return {"Left Leg": a}
PL(33, 2, MAISON, J, CC((3.2, -15.6, 3.8), (0.8, -6.8, 2.1), (3.0, -14.8, 3.6), f=28), [louG(expr="inquiet", tete=[-16, 0, -14], jambes=jl(K((0, [0, 0, 0]), (0.5, [34, 0, 0]))), bras={"Left Arm": [40, 0, 40], "Right Arm": [40, 0, -40]}, **LA), tom(expr="determine", z=-1.42, bras={"Left Arm": K((0, [20, 0, 0]), (0.5, [80, 0, -8])), "Right Arm": K((0, [20, 0, 0]), (0.5, [80, 0, 8]))}, **TA)], porte=100)
# 112 : il tire, de toutes ses forces
PL(33, 3, MAISON, J, CC((-3.8, -17.2, 4.4), (0.95, -6.8, 2.6), (-3.6, -16.5, 4.3), (1.9, -6.8, 2.6), f=26), [louG(expr="choc", penche=K((0, 0), (0.5, 12), (1, 8)), jambes=jl([38, 0, 0]), bras={"Left Arm": [80, 0, 50], "Right Arm": [80, 0, -50]}, **LA), tom(expr=[[0, "concentre"], [0.5, "furieux"]], z=-1.42, penche=K((0, 10), (0.5, -16), (1, -24)), bras={"Left Arm": [82, 0, -8], "Right Arm": [82, 0, 8]}, **TA)], porte=100, props=[poussiere([0.8, -7.0, 0.4], 0.5, 10, 0.4)])
# 113 : pop ! la chaussure vient, le caillou jaillit
f113 = fr(BORNES[33][4], T(33, "coup")); NU = {"Right Leg": 1.0, "Left Leg": 1.0}
PL(33, 4, MAISON, J, CC((1.6, -21.4, 5.4), (0.75, -5.0, 4.4), (1.4, -20.4, 5.2), f=25),
   [louG(expr=[[0, "choc"], [f113 + 0.2, "emerveille"]], grosses={"Right Leg": 1.0, "Left Leg": [[0, 2.15], [f113, 0]]}, bosse=1.1, jambes=jl(K((0, [38, 0, 0]), (f113, [44, 0, 0]), (f113 + 0.2, [0, 0, 0]))), penche=K((0, 8), (f113, 0), (f113 + 0.12, -16), (1, 0)), bras={"Left Arm": K((0, [70, 0, 40]), (f113 + 0.15, [150, 0, 20])), "Right Arm": K((0, [70, 0, -40]), (f113 + 0.15, [150, 0, -20]))}, **LA),
    tom(expr=[[0, "furieux"], [f113, "surpris"], [f113 + 0.25, "rire"]], z=-1.42, penche=K((0, -12), (f113, -20), (f113 + 0.12, -46), (1, -20)), bras={"Left Arm": [82, 0, -8], "Right Arm": [82, 0, 8]}, **TA)], porte=100,
   props=[{"type": "chaussure", "pos": [0.8, -7.0, 1.6], "couleur": ORANGE, "taille": 1.7, "apparait": f113, "trajet": {"cles": [[0, [0.8, -7.0, 1.4]], [f113, [0.8, -7.0, 1.4]], [min(0.9, f113 + 0.25), [4.6, -8.4, 7.0]], [1, [6.0, -9.0, 5.0]]]}, "tourne": K((0, [0, 0, 90]), (f113, [0, 0, 90]), (1, [260, 80, 120]))},
          {"type": "caillou", "pos": [0.6, -6.6, 1.6], "taille": 1.0, "apparait": f113, "trajet": {"cles": [[0, [0.6, -6.6, 1.4]], [f113, [0.6, -6.6, 1.4]], [min(0.88, f113 + 0.2), [0.3, -4.0, 6.6]], [1, [0.0, -1.6, 4.0]]]}, "roule": K((0, [0, 0, 0]), (1, [-300, 60, 0]))},
          eclat([0.7, -7.6, 2.4], f113, 2.0, 0.3), poussiere([0.7, -7.2, 1.0], f113, 22, 0.9), bulle("POP !", [0.4, -8.4, 9.4], 4.2, 1, f113, px=170)])

# ================= 34 « Le caillou a roulé dans l'entrée. Gros comme un melon. Sa mère s'en sert pour caler la porte. »
scene(34, "Gros", "Sa")
SZ = 0.45 + 0.2      # le sol de l'entrée
# 114 : il roule dans l'entrée, vu de l'intérieur ; dehors, Lou et Tom le regardent passer
PL(34, 0, MAISON, J, CC((1.9, 11.8, 4.4), (0.0, 1.0, 1.9), (1.7, 11.4, 4.1), f=23), [lou1(pos=[-1.2, -2.6], cap=0, nus=["Left Leg"], sans_cartable=True, expr=[[0, "choc"], [0.5, "emerveille-bas"]]), tom(pos=[1.2, -2.4], cap=8, z=0.34, sans_cartable=True, boite=None, expr=[[0, "surpris"], [0.5, "rire"]])], porte=100,
   props=[{"type": "caillou", "pos": [0, -0.5, SZ], "taille": 1.0, "trajet": {"cles": [[0, [0.0, -0.6, SZ + 0.6]], [0.2, [0.0, 1.2, SZ]], [0.75, [-0.5, 6.4, SZ]], [1, [-0.6, 7.2, SZ]]]}, "roule": K((0, [0, 0, 0]), (0.8, [-460, 0, 20]), (1, [-500, 0, 20]))}, poussiere([0, 0.8, SZ], 0.2, 10, 0.4)])
# 115 : gros comme un melon : ils n'en reviennent pas
C115 = CC((0.2, 12.4, 5.6), (0.0, 3.6, 2.3), (0.15, 12.0, 5.3), f=21)
PL(34, 1, MAISON, J, C115, [lou1(pos=[-1.5, 2.6], cap=-12, z=SZ, nus=["Left Leg"], sans_cartable=True, expr="emerveille", tete=BAS, penche=14), tom(pos=[1.5, 2.6], cap=12, z=SZ + 0.34, sans_cartable=True, boite=None, expr="surpris", tete=BAS, penche=14)], porte=100, props=[{"type": "caillou", "pos": [0, 5.2, SZ], "taille": 1.0, "roule": K((0, [0, 0, 0]), (1, [-20, 0, 10]))}])
# 116 : sa mère le pousse contre la porte, satisfaite
f116 = fr(BORNES[34][2], T(34, "caler"))
PL(34, 2, MAISON, J, CC((5.4, -14.6, 5.0), (-0.6, 0.0, 4.0), (4.9, -13.8, 4.9), f=27), [mere(pos=[0.7, 1.2], cap=165, z=0.55, expr=[[0, "concentre"], [f116, "fier"], [f116 + 0.3, "joie"]], bras=[[0, TIRE], [f116, HANCHES]], penche=K((0, 20), (f116, 14), (f116 + 0.2, 0)), tete=K((0, [22, 0, 0]), (f116, [16, 0, 0]), (f116 + 0.2, [0, 0, 0])))], porte=K((0, 80), (f116, 97), (1, 96)),
   props=[{"type": "caillou", "pos": [-1.5, 0.5, 0.45], "taille": 0.95, "trajet": {"cles": [[0, [0.0, 0.3, 0.45]], [f116, [-1.5, 0.6, 0.45]], [1, [-1.5, 0.6, 0.45]]]}, "roule": K((0, [0, 0, 0]), (f116, [0, -100, 0]))}])

# ================= 35 « Et mes chaussures trop grandes, j'en avais trois paires. Toutes neuves. Elles lui vont pile. Maintenant, il court plus vite que moi. »
scene(35, "j'en", "Toutes", "Elles", "Maintenant")
# 117 : Lou revient avec ses boîtes
PL(35, 0, MAISON, MATIN, CC((1.6, -22.0, 5.6), (-0.4, -5.6, 3.7), (1.4, -20.8, 5.4), f=27), [lou1(pos=[[-6.0, -8.0], [-1.6, -6.2]], cap=-125, sans_cartable=True, boites=2, expr="joie", bras={"Left Arm": [64, 0, 0], "Right Arm": [64, 0, 0]}), tom(pos=[2.0, -4.6], cap=110, expr=[[0, "curieux-d"], [0.5, "surpris"]], sans_cartable=True, boite=None)], porte=100)
# 118 : trois paires, bien rangées
SH = lambda k, c, ap: [{"type": "chaussure", "pos": [-2.5 + k * 2.5 + s * 0.56, -7.0, 0.26], "cap": 180 + s * 4, "taille": 0.82, "couleur": c, "apparait": ap} for s in (-1, 1)]
PL(35, 1, MAISON, MATIN, CC((0.0, -22.4, 7.0), (0.0, -6.0, 1.3), (0.0, -21.0, 6.6), f=25), [lou1(pos=[-2.0, -2.9], cap=172, sans_cartable=True, expr="fier", bras=HANCHES), tom(pos=[2.0, -2.9], cap=188, sans_cartable=True, boite=None, expr=[[0, "surpris-bas"], [0.6, "emerveille-bas"]])], porte=100, props=SH(0, "#e2574c", 0.06) + SH(1, ORANGE, 0.28) + SH(2, "#57a773", 0.5))
# 119 : toutes neuves : ça brille
PL(35, 2, MAISON, MATIN, CC((2.6, -12.0, 2.6), (0.1, -7.0, 0.9), (2.3, -11.5, 2.5), f=29), [], porte=100, props=SH(1, ORANGE, 0.0) + SH(2, "#57a773", 0.0) + SH(0, "#e2574c", 0.0) + [eclat([0.5, -8.6, 2.2], 0.1, 0.7, 0.4), eclat([1.6, -8.4, 1.5], 0.4, 0.5, 0.4)])
# 120 : elles lui vont pile
PL(35, 3, MAISON, MATIN, camS(1.0, -6.0, 180, d=4.5, az=-10, h=3.0, vh=2.7, f=27, fs=0, d2=4.1), [tom2(pos=[1.0, -6.0], cap=180, sans_cartable=True, expr=[[0, "surpris-bas"], [0.35, "joie"]], tete=K((0, [-26, 0, 0]), (0.35, [2, 0, 0])), saut=[0.45, 1.9], bras={"Left Arm": K((0, [10, 0, 0]), (0.4, [150, 0, 14])), "Right Arm": K((0, [10, 0, 0]), (0.4, [150, 0, -14]))})], porte=100, props=[eclat([2.6, -7.4, 1.4], 0.36, 0.7, 0.4)])
# 121 : la cour : Tom file devant Lou
PL(35, 4, J, J, C((-1.2, -17.0, 4.0), (0.0, -10.0, 3.0), (0.4, -17.6, 4.0), (0.6, -12.0, 2.8), f=26), [tom2(pos=va(-0.8, -8.6, 0.9, -13.8), lineaire=True, court=True, expr="joie", **SP), lou1(pos=va(-1.6, -8.4, -0.7, -11.4), lineaire=True, court=True, expr=[[0, "determine"], [0.6, "surpris"]], **SP), lea(pos=st(2.6, -9.0), cap=110, expr="joie", bras=JOIE, saut=[0.3, 2.0]), dex(pos=st(-3.0, -9.6), cap=-120, expr="rire", saut=[0.3, 1.8])], props=[FONT, feuilles(0.0, -10.0, dims=(14.0, 14.0, 6.0), n=10)])

# ================= 36 « Hier, il m'a doublé en criant : Avance, patate ! »
scene(36, "Avance")
PL(36, 0, J, J, C((1.9, -41.0, 3.6), (0.2, -47.0, 3.0), (1.6, -40.2, 3.6), (0.2, -44.6, 3.0), f=26), [lou1(pos=va(-0.6, -48.4, -0.5, -45.2), lineaire=True, court=True, expr=[[0, "joie"], [0.6, "surpris-g"]]), tom2(pos=va(0.8, -50.4, 0.6, -43.8), lineaire=True, court=True, expr="rire"), papi(pos=st(-2.1, -50.0), cap=-60, expr="rire"), livreur(pos=st(2.2, -51.6), cap=60, expr="sourire")])
C123 = C((0.7, -40.4, 4.4), (0.3, -44.2, 3.8), (0.7, -39.4, 4.4), (0.4, -43.0, 3.8), f=27)
PL(36, 1, J, J, C123, [tom2(pos=va(0.55, -44.0, 0.55, -42.8), lineaire=True, court=True, expr="rire", parle=True, tete=[0, 0, 20]), lou1(pos=va(-0.6, -46.2, -0.6, -45.2), lineaire=True, court=True, expr=[[0, "choc"], [0.4, "rire"]])], props=[dit(C123, "Avance, patate !", 0.03, sy=0.8, D=9.0, px=100)])

# ================= 37 « Ce matin, il boitait un peu. »
scene(37)
PL(37, 0, J, MATIN, C((1.4, -28.0, 5.4), (0.1, -37.5, 2.8), (1.2, -28.8, 5.1), f=26), [tom2(pos=va(0.1, -37.4, 0.1, -35.6), lineaire=True, boite="Left Leg", expr=[[0, "sourire"], [0.35, "gene"], [0.75, "malicieux-g"]], grosses={"Left Leg": 1.12, "Right Leg": 1.0}, bosse=0.25), marche(malo, 1.4, -42.0, "sourire", d=1.4), marche(cp2, -1.3, -43.0, "joie", d=1.4)], props=[feuilles(0.0, -36.0, dims=(14.0, 10.0, 9.0), n=9)])

# ================= 38 « Je l'ai attendu à la grille. T'as rien à me dire ? »
scene(38, "T'as")
PL(38, 0, J, MATIN, C((1.3, -38.4, 5.4), (-0.55, -28.4, 3.6), (0.9, -36.8, 4.8), f=25), [lou1(pos=st(*PIL), cap=178, expr=[[0, "sourire"], [0.5, "malicieux-g"]], bras=CROISE, tete=K((0, [0, 0, 0]), (0.5, [0, 0, 24]))), tom2(pos=va(1.5, -33.4, 0.9, -31.6), lineaire=True, boite="Left Leg", expr="gene")], props=[GRILLE, feuilles(-0.4, -30.0, dims=(14.0, 8.0, 10.0), n=8)])
C126 = cam(*PIL, 196, d=3.1, az=6, h=4.6, vh=3.8, f=29, fs=0, d2=2.6)
PL(38, 1, J, MATIN, C126, [lou1(pos=st(*PIL), cap=196, parle=True, expr=[[0, "malicieux"], [0.6, "clin"]], bras=CROISE, tete=K((0, [0, 0, 8]), (0.6, [4, 6, 0])))], props=[GRILLE, dit(C126, "T'as rien à me dire ?", 0.03, sy=0.75, D=7.0, px=80, larg=0.8)])

# ---- bande-son : même recette que l'ép. 5 (un son par action visible, niveaux en LUFS, aucune ambiance en boucle) ; SO(plan, fraction du plan, son, niveau, ton)
AVANCE = {"bulle": 0.12, "bulle2": 0.05}   # sons dont le sommet arrive après le début : ils partent un peu plus tôt
def SO(i, frac, son, niveau=-27, ton=0):
    d = dict(plan=i, frac=frac, son=son, niveau=niveau)
    if ton: d["ton"] = ton
    if son in AVANCE: d["avance"] = AVANCE[son]
    return d
SONS = [SO(0, 0.08, "bloop", -28), SO(1, 0.3, "question2", -29), SO(2, 0.42, "bulle2", -27), SO(2, 0.62, "rebond", -28.5),              # le caillou bouge, les copains fâchés, il gonfle
        SO(3, 0.02, "etiquette", -28), SO(3, 0.35, "etiquette", -28, 2), SO(3, 0.68, "etiquette", -27, 4),                                # JOUR 1, 20, 90
        SO(4, 0.45, "froisse", -29.5), SO(5, 0.35, "oups2", -28),                                                                       # on tire ; « Jamais »
        SO(7, 0.55, "bulle", -29), SO(8, 0.55, "rebond", -28, -3), SO(9, 0.25, "souffle3", -29.5), SO(10, 0.32, "bulle", -29), SO(10, 0.6, "clin2", -28.5),   # « Bonjour ! », le maire
        SO(11, 0.5, "etiquette", -27), SO(12, 0.4, "question2", -29, -3), SO(13, 0.45, "bong", -28.5),                                   # « 1994 », les deux sœurs coincées
        SO(14, 0.3, "bulle", -29.5), SO(15, 0.3, "bulle", -29.5, 3), SO(16, 0.6, "tinte2", -28),                                           # « Pardon ! », « Pardon. », rien dans la chaussure
        SO(17, 0.35, "etiquette", -27), SO(18, 0.3, "coeur2", -28.5), SO(19, 0.2, "souffle3", -29.5),                                      # « LOU, 10 ANS »
        SO(21, 0.24, "note", -28), SO(21, 0.5, "note", -28, 4), SO(21, 0.75, "note", -27, 7), SO(22, 0.3, "oups2", -29), SO(23, 0.55, "bulle", -29.5), SO(23, 0.75, "clin2", -29),   # +1, +2, +3 !
        SO(24, 0.35, "bong", -26.5, -5), SO(25, 0.4, "bulle2", -30),                                                                    # « clonc »
        SO(27, 0.1, "etiquette", -27, -2), SO(28, 0.2, "rebond", -29, -4), SO(29, 0.3, "oups2", -29),                                     # DEPUIS SEPTEMBRE, un pas, une grimace
        SO(30, 0.2, "rires", -30), SO(31, 0.5, "question2", -29), SO(34, 0.04, "bulle", -29), SO(36, 0.05, "bulle", -29.5, 2),              # Tom se moque ; « T'as rien à me dire ? »
        SO(37, 0.05, "etiquette", -27.5, 2), SO(37, 0.5, "rires", -30), SO(38, 0.05, "etiquette", -28), SO(39, 0.1, "souffle4", -29.5), SO(39, 0.72, "bloop", -26.5, -5), SO(40, 0.1, "rires", -28.5),   # AVANT, la fontaine
        SO(42, 0.05, "etiquette", -27), SO(42, 0.35, "hourra", -30.5), SO(43, 0.5, "tinte2", -29), SO(45, 0.5, "rebond", -27, -6),            # LUNDI, le relais, la chute
        SO(46, 0.15, "hourra", -29), SO(47, 0.35, "rires", -30, 2), SO(49, 0.1, "bulle", -27, -5), SO(50, 0.35, "oups2", -28, -3),           # derniers ; « DEMANDE PARDON ! »
        SO(52, 0.4, "note", -30, -3), SO(53, 0.4, "note", -30, -5),                                                                     # ses chaussures, les miennes
        SO(55, 0.05, "etiquette", -27, -2), SO(56, 0.5, "question2", -29.5, -4),                                                        # MARDI, personne
        SO(57, 0.05, "etiquette", -27), SO(58, 0.55, "tinte2", -28.5), SO(59, 0.5, "question2", -29),                                      # MERCREDI, la toise
        SO(60, 0.3, "etiquette", -27, 2), SO(61, 0.12, "etiquette", -26.5, -3),                                                          # 1 m 34, comme en septembre
        SO(62, 0.42, "bulle", -28), SO(65, 0.25, "bulle", -29.5), SO(66, 0.5, "bloop", -28.5), SO(67, 0.4, "rebond", -30, -3), SO(68, 0.35, "froisse", -29.5), SO(69, 0.6, "oups2", -28.5),   # Impossible ! ; la droite, la gauche
        SO(71, 0.25, "lueur2", -26.5, -5),                                                                                             # c'était le caillou
        SO(72, 0.02, "etiquette", -28.5), SO(72, 0.37, "etiquette", -28.5, 2), SO(72, 0.72, "etiquette", -28, 4), SO(73, 0.02, "etiquette", -28, 5), SO(73, 0.5, "etiquette", -27.5, 7),
        SO(75, 0.22, "etiquette", -28, -3), SO(76, 0.3, "bloop", -28, -5), SO(78, 0.4, "bulle2", -29, -5),                                  # SEPTEMBRE, la fontaine, elle coule
        SO(79, 0.4, "froisse", -30), SO(81, 0.12, "etiquette", -28, -2), SO(81, 0.4, "etiquette", -27.5, -4),                              # 2 TAILLES EN DESSOUS
        SO(82, 0.5, "note", -30, -3), SO(84, 0.2, "souffle3", -30),                                                                     # rien ne tombe
        SO(86, 0.3, "bong", -27, -5), SO(87, 0.3, "bong", -26.5, -5), SO(88, 0.3, "bong", -26, -5), SO(89, 0.4, "question2", -30, -3),        # clonc, clonc, clonc
        SO(92, 0.05, "bulle", -29.5), SO(93, 0.35, "bulle2", -26.5), SO(95, 0.3, "etiquette", -27, -5),                                     # si ; il grossit ; « SI »
        SO(97, 0.55, "bloop", -28.5, -5), SO(98, 0.2, "rires", -30.5), SO(100, 0.05, "lueur_douce", -28),                                  # tout est dit ; « Pardon, Tom. »
        SO(102, 0.4, "froisse", -29.5), SO(103, 0.35, "bloop", -25, -3), SO(103, 0.45, "eclosion2", -27.5),                                 # il tire ; pop !
        SO(104, 0.2, "rebond", -28, -5), SO(104, 0.65, "rebond", -30, -5), SO(105, 0.3, "oh", -30), SO(106, 0.6, "bong", -29, -7),            # il roule, il cale la porte
        SO(107, 0.4, "bulle", -30), SO(108, 0.3, "scintille2", -28), SO(109, 0.35, "coeur2", -27.5), SO(110, 0.25, "souffle3", -29.5),        # les trois paires
        SO(112, 0.03, "bulle", -28.5), SO(112, 0.4, "rires", -29.5), SO(113, 0.5, "question2", -28.5),                                     # « Avance, patate ! » ; il boite
        SO(115, 0.03, "bulle", -29), SO(115, 0.6, "clin2", -26.5)]                                                                      # le clin d'œil
TRANSITIONS = [dict(scene=s, son="souffle3" if k % 2 == 0 else "souffle4", niveau=-29.5) for k, s in enumerate((4, 7, 9, 13, 15, 19, 20, 25, 27, 30, 33, 37))]
assert len(plans) == 116, "les sons sont posés par numéro de plan : les revoir si le découpage change"

if __name__ == '__main__':
    json.dump({"plans": plans, "sons": SONS, "ambiances": [], "transitions": TRANSITIONS, "motsCles": ["pardon", "caillou", "chaussure", "chaussures", "clonc", "jamais", "impossible", "1994", "fontaine", "boite", "trois", "personne", "patate"]}, open(out, 'w'), ensure_ascii=False)
    d = sorted(p['poids'] for p in plans); print(len(plans), 'plans, médiane', round(d[len(d) // 2], 2), 's, min', round(d[0], 2), 'max', round(d[-1], 2))
