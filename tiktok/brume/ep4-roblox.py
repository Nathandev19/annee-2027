# Épisode 4 « La lanterne de Malo » pour le studio Roblox (tiktok/roblox/episode.py). Unités : studs, M = 3,4 studs/m.
#   python3 ep4-roblox.py PLAN_SORTIE.json
import json, sys
M = 3.4
out = sys.argv[1]
def P(scene, poids, lieu, look, cam, persos, **k): return dict({"scene": scene, "poids": poids, "lieu": lieu, "look": look, "cam": cam, "persos": persos}, **k)
def C(de, vise, a=None, vise2=None, focale=35, fstop=1.6):
    c = {"de": [de, vise], "focale": focale, "fstop": fstop}
    if a: c["a"] = [a, vise2 or vise]
    return c
def st(*v): return [x * M for x in v]
import math
def CU(x, y, cap, d=2.6, dec=0, focale=35, fstop=1.2, z=4.3, zoom=0.0, h_vise=None):
    """Gros plan visage : caméra à d mètres devant le perso (cap = direction du regard, 0 = +Y), décalée de dec degrés ; zoom = avance en m pendant le plan."""
    a = math.radians(cap + dec)
    de = [x - math.sin(a) * d * M, y + math.cos(a) * d * M, z]
    fin = [x - math.sin(a) * (d - zoom) * M, y + math.cos(a) * (d - zoom) * M, z]
    return C(de, [x, y, h_vise if h_vise is not None else z - 0.3], fin if zoom else None, focale=focale, fstop=fstop)
# persos : Lou (écharpe), Malo (le nouveau), Léa, Tom, figurants
lou = lambda **k: dict({"id": "lou", "avatar": "red", "sans": ["Red Bear Beanie"], "veste": True, "echarpe": True, "lanterne": 1.0}, **k)
malo = lambda **k: dict({"id": "malo", "avatar": "jax", "lanterne": 0.0}, **k)
lea = lambda **k: dict({"id": "lea", "avatar": "mia", "lanterne": 1.0}, **k)
tom = lambda **k: dict({"id": "tom", "avatar": "kai", "lanterne": 1.0}, **k)
fig = lambda id, av, **k: dict({"id": id, "avatar": av, "lanterne": 1.0}, **k)
TETE = 4.6  # hauteur des yeux d'un enfant (studs)
CLIGNOTE = [[0, 1.0], [0.15, 0.3], [0.3, 1.0], [0.45, 0.25], [0.6, 1.0], [0.8, 0.35], [0.9, 1.0]]
# positions dans la cour : préau en y -12..-14, marelle x 4M y 2..8M, bancs (-7,-6) (8,-4)
MX, MY = -3 * M, -11 * M            # Malo sous le préau
KIDS = [fig("nora", "nora", pos=st(2, -3), cap=200, expr="joie"), fig("zoe", "zoe", pos=st(5, 1), cap=160, expr="sourire"), fig("dex", "dex", pos=st(-6, -2), cap=120, expr="sourire")]
plans = [
 # 00 « La lanterne de Malo ne s'est jamais allumée. Pas une seule fois. »
 P(0, 1.4, "cour", "doux", CU(MX, MY, 0, dec=12, zoom=0.25),
   [malo(pos=[MX, MY], cap=0, expr="triste", tete=[-6, 0, 0])]),
 P(0, 1.6, "cour", "doux", C([MX + 1.2 * M, MY + 3.2 * M, 3.2], [MX, MY, 3.0], focale=40, fstop=1.4),
   [malo(pos=[MX, MY], cap=0, expr="triste")] + KIDS),
 # 01 « Dans ma ville, chaque enfant porte une lanterne. Elle brille quand quelqu'un pense à lui. »
 P(1, 1.6, "cour", "doux", C(st(3.5, 9, 1.1), st(-1, -6, 1.6), st(3.0, 8.2, 1.1), focale=24, fstop=1.6),
   [lou(pos=[st(-1.5, 2), st(-1.0, -1.5)], expr="sourire"), lea(pos=[st(3, 0), st(2, -4)], expr="joie"), tom(pos=st(-4, -5), cap=130, expr="sourire")] + KIDS),
 P(1, 1.4, "cour", "doux", CU(-1.0 * M, -1.5 * M, 0, d=2.2, dec=25, z=2.6, h_vise=2.4, focale=40),
   [lou(pos=st(-1.0, -1.5), cap=0, expr="sourire", lanterne=[[0, 0.3], [0.3, 1.0]])]),
 # 02 « Celle de Léa clignote toute la journée. Celle de Tom aussi. »
 P(2, 1.3, "cour", "doux", CU(2 * M, -4 * M, -40, dec=-15),
   [lea(pos=st(2, -4), cap=-40, expr="joie", lanterne=CLIGNOTE, tete=[0, 10, 0])]),
 P(2, 1.0, "cour", "doux", CU(-4 * M, -5 * M, 40, dec=15),
   [tom(pos=st(-4, -5), cap=40, expr="sourire", lanterne=CLIGNOTE)]),
 # 03 « Malo, lui, est arrivé en septembre. Il ne parle à personne. Et sa lanterne reste éteinte. »
 P(3, 1.6, "cour", "doux", C(st(-8, -4, 1.3), [MX, MY, 3.5], st(-7.5, -4.5, 1.3), focale=35, fstop=1.6),
   [malo(pos=[st(-6, -8), st(-3.4, -11)], expr="neutre")] + KIDS),
 P(3, 1.6, "cour", "doux", CU(MX, MY, 0, d=2.4, dec=20, z=3.0, h_vise=2.8, focale=40),
   [malo(pos=[MX, MY], cap=0, expr="triste", tete=[-8, 0, 0])]),
 P(3, 1.2, "cour", "doux", CU(MX, MY, 0, dec=-8, zoom=0.3),
   [malo(pos=[MX, MY], cap=0, expr="triste", tete=[-4, 0, 0])]),
 # 04 « Un soir, dans mon lit, j'ai décidé un truc. Avant de dormir, je penserais à lui. Chaque soir. »
 P(4, 1.5, "chambre", "interieur_nuit", C([0.2 * M, -0.4 * M, 2.1 * M], [-1.7 * M, -0.6 * M, 0.6 * M], [0.1 * M, -0.5 * M, 2.0 * M], focale=32, fstop=2.0),
   [lou(pos=[-1.7 * M, 0.55 * M], cap=0, couche=0.55 * M + 0.2, expr="pensif", lanterne=0.0)]),
 P(4, 1.7, "chambre", "interieur_nuit", C([-1.0 * M, -1.6 * M, 1.5 * M], [-1.7 * M, -1.1 * M, 0.75 * M], [-1.1 * M, -1.5 * M, 1.45 * M], focale=38, fstop=1.2),
   [lou(pos=[-1.7 * M, 0.55 * M], cap=0, couche=0.55 * M + 0.2, expr=[[0, "pensif"], [0.5, "determine"]], lanterne=0.0)]),
 P(4, 1.3, "chambre", "interieur_nuit", C([-1.0 * M, -1.6 * M, 1.5 * M], [-1.7 * M, -1.1 * M, 0.75 * M], focale=38, fstop=1.2),
   [lou(pos=[-1.7 * M, 0.55 * M], cap=0, couche=0.55 * M + 0.2, expr="endormi", lanterne=0.0)]),
 # 05 « Le premier matin, rien. Le deuxième, une toute petite lueur. »
 P(5, 1.2, "cour", "chaud", CU(MX, MY, 0, d=2.6, dec=18, z=3.0, h_vise=2.6, focale=40),
   [malo(pos=[MX, MY], cap=0, expr="neutre", lanterne=0.0)]),
 P(5, 1.6, "cour", "chaud", C([MX - 1.0 * M, MY + 1.5 * M, 2.2], [MX - 0.45 * M, MY, 1.5], [MX - 0.9 * M, MY + 1.3 * M, 2.1], focale=45, fstop=1.0),
   [malo(pos=[MX, MY], cap=0, expr=[[0, "neutre"], [0.5, "choc"]], lanterne=[[0, 0.0], [0.4, 0.12]], tete=[[0, [0, 0, 0]], [0.5, [-10, 0, 0]]])]),
 # 06 « Au bout d'une semaine, sa lanterne brillait si fort que toute l'école l'a vue. »
 P(6, 1.8, "cour", "dore", C(st(6, 6, 1.5), [MX, MY, 3.0], st(5, 5, 1.5), focale=30, fstop=1.6),
   [malo(pos=[MX, MY], cap=0, expr="choc", lanterne=1.8), lou(pos=st(1, -2), cap=200, expr="joie"), lea(pos=st(3, -5), cap=250, expr="choc"), tom(pos=st(-6, -3), cap=130, expr="choc")] + KIDS),
 P(6, 1.4, "cour", "dore", CU(MX, MY, 0, dec=10),
   [malo(pos=[MX, MY], cap=0, expr=[[0, "choc"], [0.6, "sourire"]], lanterne=1.8)]),
 # 07 « Les autres se sont mis à lui parler. Pour savoir qui pensait à lui. »
 P(7, 1.6, "cour", "dore", C([MX + 4.2 * M, MY + 1.4 * M, 4.6], [MX - 0.2 * M, MY + 0.6 * M, 3.4], focale=32, fstop=1.6),
   [malo(pos=[MX, MY], cap=0, expr="gene"), lea(pos=[MX - 0.9 * M, MY + 1.2 * M], cap=150, expr="joie", parle=True), tom(pos=[MX + 0.9 * M, MY + 1.3 * M], cap=210, expr="sourire", parle=True), fig("nora", "nora", pos=[MX - 1.8 * M, MY + 0.3 * M], cap=100, expr="joie")]),
 P(7, 1.4, "cour", "dore", CU(MX, MY, 0, dec=-30),
   [malo(pos=[MX, MY], cap=0, expr=[[0, "gene"], [0.5, "sourire"]], parle=True, tete=[[0, [0, 20, 0]], [0.5, [0, -15, 0]]]), lea(pos=[MX - 0.9 * M, MY + 1.2 * M], cap=150, expr="joie")]),
 # 08 « Il ne le saura jamais. Et c'est très bien comme ça. »
 P(8, 1.5, "cour", "dore", C(st(3, 2, 1.2), st(-3, -11, 1.0), focale=35, fstop=1.4),
   [lou(pos=st(2, 0), cap=200, expr="malicieux"), malo(pos=[MX, MY], cap=0, expr="sourire", lanterne=1.8), lea(pos=[MX - 0.9 * M, MY + 1.2 * M], cap=150, expr="joie"), tom(pos=[MX + 0.9 * M, MY + 1.3 * M], cap=210, expr="sourire")]),
 P(8, 1.5, "cour", "dore", CU(2 * M, 0, 200, dec=12, zoom=0.3),
   [lou(pos=st(2, 0), cap=200, expr=[[0, "malicieux"], [0.5, "sourire"]], tete=[0, 0, 0])]),
 # 09 « Envoie cette vidéo à quelqu'un, pour qu'il sache que tu penses à lui. »
 P(9, 1.5, "cour", "dore", C(st(1, 8, 1.2), st(1, 0, 1.3), st(1, 7.4, 1.2), focale=32, fstop=1.4),
   [lou(pos=[st(2, 0), st(1.2, 4.5)], expr="sourire")]),
 P(9, 1.5, "cour", "dore", C(st(-14, 14, 4), st(0, -8, 1.5), st(-13, 13.5, 4.2), focale=28, fstop=0),
   [lou(pos=st(1.2, 4.5), cap=0, expr="sourire"), malo(pos=[MX, MY], cap=0, expr="sourire", lanterne=1.8), lea(pos=[MX - 0.9 * M, MY + 1.2 * M], cap=150, expr="joie"), tom(pos=[MX + 0.9 * M, MY + 1.3 * M], cap=210, expr="sourire")] + KIDS),
]
json.dump({"motsCles": ["lanterne", "Malo", "brille", "pense", "lui", "école", "allumée"], "plans": plans}, open(out, "w"), ensure_ascii=False, indent=0)
print(len(plans), "plans")
