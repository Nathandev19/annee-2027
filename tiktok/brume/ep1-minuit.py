# Épisode 1 complet, grammaire Monsieur Minuit (référence unique) : nuit bleue, brume visible, plans de 1 à 2 s,
# ~40 % de gros plans visages, inserts (téléphone), plans larges. Les scènes 07 à 10 (la gare) viennent de test-gare.py.
# python3 ep1-minuit.py MINUTAGE.json PLAN_SORTIE.json
import json, sys, importlib.util
sp = importlib.util.spec_from_file_location("gare", __file__.rsplit("/", 1)[0] + "/test-gare.py"); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
A, orb = G.A, G.orb
src, out = sys.argv[1], sys.argv[2]
def P(scene, poids, lieu, cam, persos, brume, **k): return dict({"scene": scene, "poids": poids, "lieu": lieu, "ambiance": "nuit", "cam": cam, "persos": persos, "brume": brume}, **k)
lou = lambda **k: dict({"id": "lou"}, **k)
pe = lambda id, **k: dict({"id": id}, **k)
EP = dict(pres=0.8, loin=8, nappes=1.6)
def trou(id, r, **k): return dict(dict(pres=1.5, loin=14, nappes=1.4), trous=[{"perso": id, "r": r, "lumiere": True}], **k)
LX = -0.6                       # Lou marche au milieu de la rue (x = -0.6) vers -z
CX, RX = -300, 300
plans = [
 # 00 « Dans ma ville, il y a toujours de la brume. Toujours. On voit à trois mètres, pas plus. »
 P(0, 2.0, "rue", {"p": A([0.35, 1.0, 1.9], [0.3, 1.05, 1.6]), "v": [0.0, 1.1, -8], "suit": "lou", "fov": 46}, [lou(pos=A([LX, -1.0], [LX, -2.6]), expr="neutre")], dict(pres=0.5, loin=7, nappes=2.2), focus=1.9, flou=0.5),
 P(0, 1.3, "rue", {"p": [2.2, 1.15, 0.9], "v": [0, 0.8, -0.3], "suit": "lou", "fov": 40}, [lou(pos=A([LX, -2.6], [LX, -3.7]), expr="neutre")], EP, focus=1.75),
 P(0, 1.2, "rue", orb([["lou", "tete"]], 1.2, 25, 2), [lou(pos=A([LX, -3.7], [LX, -4.7]), expr="inquiet", regard=[0.2, 0])], EP),
 P(0, 1.5, "rue", {"p": [0.15, 1.05, -0.3], "v": [0.1, 1.0, -8], "suit": "lou", "fov": 46}, [lou(pos=A([LX, -4.7], [LX, -5.9]), expr="neutre")], dict(pres=0.3, loin=3.2, nappes=2.4), focus=3),
 # 01 « Je m'appelle Lou. Et ici, il y a une règle que tout le monde connaît. »
 P(1, 1.5, "rue", orb([["lou", "tete"]], A({"d": 1.3, "az": 0, "el": 2}, {"d": 1.15, "az": 0, "el": 2}), 0), [lou(pos=[-3.3, -15.2], cap=0, expr=[[0, "neutre"], [0.5, "sourire"]])], EP),
 P(1, 1.4, "rue", {"p": A([-1.2, 0.7, -12.8], [-1.3, 0.75, -13.1]), "v": [-3.4, 2.0, -15.6], "fov": 44}, [lou(pos=[-3.3, -15.2], cap=150, tete=[-0.45, 0, 0], expr="pensif")], dict(EP, pres=1.5, loin=11), focus=3.2),
 P(1, 1.4, "rue", {"p": [-0.9, 1.3, -12.2], "v": [-2.5, 1.0, -16.0], "fov": 42}, [lou(pos=[-3.3, -15.2], cap=150, expr="pensif"), pe("mamie", pos=A([-1.0, -19.5], [-1.4, -16.5]), expr="neutre")], dict(EP, pres=1.5, loin=9), focus=2.4, flou=1.2),
 # 02 « Quand quelqu'un qui t'aime vraiment marche vers toi… la brume s'écarte autour de lui. Tu le vois arriver de loin. »
 P(2, 2.0, "rue", {"p": A([-0.1, 1.3, -20.4], [-0.2, 1.3, -20.9]), "v": [-0.2, 1.1, -40], "fov": 42}, [lou(pos=[-0.5, -22.0], cap=180, expr="neutre"), pe("maman", pos=A([0.2, -36], [0.2, -33]), expr="sourire")],
   dict(pres=0.8, loin=A(9, 20), nappes=1.6, trous=[{"perso": "maman", "r": A(1, 6), "lumiere": True}]), focus=1.6, flou=0.8),
 P(2, 1.2, "rue", orb([["lou", "tete"]], 1.15, -10, 0), [lou(pos=[-0.5, -22.0], cap=180, expr=[[0, "neutre"], [0.4, "surpris"]])], trou("maman", 6) | {"trous": [{"c": [0.2, -32], "r": 6, "lumiere": True}]}),
 P(2, 1.6, "rue", orb([["maman", "bassin"]], 3.4, 15, 3, fov=40, vdec=[0, 0.5, 0]), [pe("maman", pos=A([0.2, -32.5], [0.2, -29.5]), expr="sourire")], trou("maman", 6.5)),
 P(2, 1.4, "rue", {"p": A([3.5, 8, -16], [3.3, 8.6, -15.6]), "v": [0, 0, -27], "fov": 50}, [lou(pos=[-0.5, -22.0], cap=180, expr="sourire"), pe("maman", pos=A([0.2, -29.5], [0.2, -27.5]), expr="sourire")], trou("maman", 7, loin=16), flou=0.2),
 # 03 « Autour de maman, la brume s'ouvre grand. Comme un soleil au milieu de la rue. »
 P(3, 1.4, "rue", orb([["maman", "tete"]], 1.05, 20, 2), [pe("maman", pos=A([0.2, -27.0], [0.2, -26.0]), expr="sourire", regard=[0, -0.3])], trou("maman", 8)),
 P(3, 1.6, "rue", orb([["maman", "bassin"]], {"d": 3.6, "az": 22, "el": 5}, 0, fov=42, vdec=[0, 0.3, 0]), [pe("maman", pos=[0.2, -25.8], cap=0, accroupi=A(0.05, 0.35), expr=[[0, "sourire"], [0.5, "rire"]],
     mainsLoc=A({"g": [-0.24, 0.75, 0.12], "d": [0.24, 0.75, 0.12]}, {"g": [-0.34, 0.92, 0.42], "d": [0.34, 0.92, 0.42]})), lou(pos=A([-0.1, -22.6], [0.05, -25.2]), court=True, expr="rire")], trou("maman", 8), focus=3),
 P(3, 1.7, "rue", {"p": A([-3.5, 9.5, -19], [-3.2, 10.2, -18.6]), "v": [0, 0, -26], "fov": 50}, [pe("maman", pos=[0.2, -25.8], cap=0, accroupi=0.3, expr="rire"), lou(pos=[0.15, -25.45], cap=180, expr="rire")], trou("maman", 9, loin=18), flou=0.2),
 # 04 « Autour d'Inès, ma meilleure amie, un peu moins. Mais c'est déjà beaucoup. »
 P(4, 1.4, "cour", orb([["ines", "bassin"]], 3.2, 10, 3, fov=40, vdec=[0, 0.4, 0]), [pe("ines", pos=A([CX, -9], [CX, -5.5]), court=True, expr="rire")], dict(pres=0.8, loin=12, nappes=1.6, trous=[{"perso": "ines", "r": A(1.8, 3.2), "lumiere": True}])),
 P(4, 1.2, "cour", orb([["ines", "tete"]], 1.15, 8, 2), [pe("ines", pos=[CX, -4.9], cap=0, expr="rire")], dict(pres=0.8, loin=12, nappes=1.6, trous=[{"perso": "ines", "r": 3.2, "lumiere": True}])),
 P(4, 1.6, "cour", orb([["ines", "tete"]], A({"d": 1.6, "az": -22, "el": 3}, {"d": 1.4, "az": -20, "el": 3}), 0, fov=38), [pe("ines", pos=[CX, -4.9], vers="lou", expr="rire"), lou(pos=[CX, -3.9], vers="ines", expr="rire")],
   dict(pres=0.8, loin=12, nappes=1.6, trous=[{"perso": "ines", "r": 3.2, "lumiere": True}]), focus=2.2),
 # 05 « Autour de papa… jamais. Pas une seule fois. »
 P(5, 1.9, "rue", {"p": A([0.3, 1.25, -38.0], [0.3, 1.25, -38.6]), "v": [0.4, 1.1, -46], "fov": 40}, [pe("papa", pos=[0.6, -44.5], cap=0, expr="triste")], dict(pres=0.4, loin=7.5, nappes=2.2), focus=6, flou=0.6),
 P(5, 1.8, "rue", orb([["lou", "tete"]], A({"d": 1.3, "az": 15, "el": 2}, {"d": 1.1, "az": 12, "el": 2}), 0), [lou(pos=[0.4, -40.0], cap=180, expr=[[0, "neutre"], [0.4, "triste"]], tete=[0.12, 0, 0])], EP),
 # 06 « Papa est parti l'hiver dernier. Depuis, il m'appelle le dimanche. Et moi, je me disais : s'il m'aimait vraiment, la brume s'ouvrirait. »
 P(6, 1.7, "chambre", {"p": A([RX - 0.2, 1.6, 2.4], [RX - 0.1, 1.55, 2.1]), "v": [RX + 0.3, 1.0, -1.6], "fov": 52}, [lou(pos=[RX + 0.6, -1.7], cap=180, expr="triste")], dict(pres=8, loin=40, nappes=0), focus=4),
 P(6, 1.6, "chambre", orb([["lou", "main_d"]], 0.4, 165, 42, fov=40, vdec=[0, 0.05, 0.03]), [lou(pos=[RX + 0.2, 0.6], cap=0, tete=[0.5, 0, 0], expr="triste", mainsLoc={"g": [-0.2, 0.52, 0.12], "d": [0.05, 0.86, 0.26]},
     telephone={"main": "d", "nom": "Papa", "sous": "appel entrant…", "heure": "dim. 18:02"})], dict(pres=8, loin=40, nappes=0)),
 P(6, 1.5, "chambre", orb([["lou", "tete"]], 1.2, 25, 4), [lou(pos=[RX + 0.2, 0.6], cap=0, tete=[0.4, 0, 0], regard=[0, -0.6], expr="triste", mainsLoc={"g": [-0.2, 0.52, 0.12], "d": [0.05, 0.86, 0.26]},
     telephone={"main": "d", "nom": "Papa", "sous": "appel entrant…", "heure": "dim. 18:02"})], dict(pres=8, loin=40, nappes=0)),
 P(6, 1.9, "chambre", {"p": [RX + 0.9, 1.25, 0.2], "v": [RX + 0.5, 1.5, -2.6], "fov": 44}, [lou(pos=[RX + 0.6, -1.7], cap=180, expr="pensif")], dict(pres=8, loin=40, nappes=0), focus=2),
 P(6, 2.0, "chambre", orb([["lou", "tete"]], A({"d": 1.2, "az": 60, "el": 2}, {"d": 1.05, "az": 58, "el": 2}), 0), [lou(pos=[RX + 0.6, -1.7], cap=180, tete=[0, 0.45, 0], expr=[[0, "pensif"], [0.5, "triste"]], regard=[-0.5, 0.2])], dict(pres=8, loin=40, nappes=0)),
] + G.plans_gare(7) + [
 # 11 « Ce jour-là, j'ai compris. La brume ne s'ouvre pas pour ceux qui t'aiment. Elle s'ouvre pour ceux qui osent venir vers toi. »
 P(11, 1.5, "gare", orb([["papa", "tete"]], 1.0, 30, 4), G.calin(lexpr="yeux_fermes", pexpr=[[0, "yeux_fermes"], [0.5, "sourire"]], ptete=(0, 0.1, -0.1)), dict(G.OUVERT, trous=[{"perso": "papa", "r": 7, "lumiere": True}])),
 P(11, 2.2, "gare", {"p": [G.X - 0.2, 1.2, -61.2], "v": [G.X - 0.2, 0.9, -66], "fov": 42},
   [lou(pos=A([G.X, -65.6], [G.X, -63.0]), expr="sourire", contacts=[{"main": "d", "avec": "papa", "ancre": "main_g", "milieu": True, "part": 0.8, "leve": 0.0, "poids": 1}]),
    pe("papa", pos=A([G.X - 0.55, -65.65], [G.X - 0.55, -63.05]), expr="sourire", contacts=[{"main": "g", "avec": "lou", "ancre": "main_d", "milieu": True, "part": 0.2, "leve": 0.0, "poids": 1}])], G.ouvert(8), focus=3),
 P(11, 1.5, "gare", orb([["papa", "tete"]], 1.15, 20, 0), [pe("papa", pos=A([G.X - 0.55, -63.05], [G.X - 0.55, -62.0]), expr="sourire", tete=[0.3, -0.35, 0], regard=[-0.4, -0.6])], G.ouvert(8)),
 P(11, 2.2, "gare", {"p": A([G.X - 3, 6.0, -56.5], [G.X - 3.5, 10.0, -55.0]), "v": [G.X, 0, -63], "fov": 50},
   [lou(pos=A([G.X, -62.0], [G.X, -60.6]), expr="sourire", contacts=[{"main": "d", "avec": "papa", "ancre": "main_g", "milieu": True, "part": 0.8, "leve": 0.0, "poids": 1}]),
    pe("papa", pos=A([G.X - 0.55, -62.05], [G.X - 0.55, -60.65]), expr="sourire", contacts=[{"main": "g", "avec": "lou", "ancre": "main_d", "milieu": True, "part": 0.2, "leve": 0.0, "poids": 1}])],
   dict(pres=1, loin=14, nappes=1.6, trous=[{"perso": "lou", "r": 6, "lumiere": True}]), flou=0.2),
 # 12 « Envoie cette vidéo à quelqu'un vers qui tu n'oses pas aller. »
 P(12, 2.0, "rue", orb([["lou", "tete"]], A({"d": 1.35, "az": 0, "el": 2}, {"d": 1.1, "az": 0, "el": 2}), 0), [lou(pos=[-0.5, -12.0], cap=0, expr=[[0, "neutre"], [0.4, "sourire"]], regard=[0, 0])], EP),
 P(12, 1.5, "rue", {"p": A([0.0, 1.4, -9.0], [0.0, 1.6, -7.0]), "v": [-0.5, 1.0, -12.5], "fov": 44}, [lou(pos=[-0.5, -12.0], cap=0, expr="sourire")], dict(pres=A(1.5, 0.3), loin=A(10, 3), nappes=A(1.6, 2.6)), focus=3),
]
json.dump({"minutage": src, "persos3d": True, "soustitres": "mot", "motsCles": ["brume", "maman", "papa", "inès", "lou", "aime", "ose"], "plans": plans}, open(out, "w"), ensure_ascii=False)
print(len(plans), "plans")
