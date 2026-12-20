# Épisode 2 « Les mots qui restent », même recette que ep1-minuit.py (validée le 20 déc).
# Règle : ce qu'on dit à voix haute reste écrit dans la brume une journée (plan.mots).
# python3 ep2-minuit.py MINUTAGE.json PLAN_SORTIE.json
import json, sys, importlib.util
sp = importlib.util.spec_from_file_location("gare", __file__.rsplit("/", 1)[0] + "/test-gare.py"); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
A, orb = G.A, G.orb
src, out = sys.argv[1], sys.argv[2]
def P(scene, poids, lieu, cam, persos, brume, **k): return dict({"scene": scene, "poids": poids, "lieu": lieu, "ambiance": "nuit", "cam": cam, "persos": persos, "brume": brume}, **k)
lou = lambda **k: dict({"id": "lou"}, **k)
pe = lambda id, **k: dict({"id": id}, **k)
EP = dict(pres=0.8, loin=9, nappes=1.6)
RX = 300
# la maison de Lou : façade à gauche (x = -5.4), porte en z = 1.8 ; trottoir de x = -5.4 à -3.65 (y + 0.16)
PZ = 1.8; PX = -4.9
BJ = "Bonne journée, mon grand."
def mot_porte(o=1, h=0.11): return {"t": BJ, "c": [-4.4, 2.55, PZ], "h": h, "o": o}
RUE_MOTS = [{"t": "À demain !", "c": [0.6, 2.6, -9]}, {"t": "Je t'aime", "c": [-2.2, 3.1, -14]}, {"t": "Tu m'énerves", "c": [2.0, 2.4, -19]}, {"t": "Merci", "c": [-0.8, 2.2, -5.5], "h": 0.28}]
plans = [
 # 00 « Dans ma ville, ce que tu dis à voix haute reste écrit dans la brume. Pendant une journée entière. »
 P(0, 2.2, "rue", {"p": A([0.0, 1.5, 0.5], [0.0, 1.7, -1.8]), "v": [0, 2.3, -10], "fov": 48}, [], dict(pres=1.5, loin=16, nappes=1.6), mots=RUE_MOTS, flou=0.4),
 P(0, 1.3, "rue", orb([["lou", "tete"]], 1.2, 25, 2), [lou(pos=A([-0.6, -3.0], [-0.6, -4.0]), expr="pensif", tete=[-0.3, 0, 0], regard=[0, -0.6])], EP, mots=RUE_MOTS),
 P(0, 1.5, "rue", {"p": [0.9, 0.4, -0.8], "v": [-0.1, 2.0, 0.3], "suit": "lou", "fov": 46}, [lou(pos=A([-0.6, -4.0], [-0.6, -5.2]), expr="neutre", tete=[-0.35, 0, 0])], EP, mots=RUE_MOTS, focus=2.5),
 # 01 « Je m'appelle Lou. Et chez nous, les mots ne s'envolent pas. »
 P(1, 1.6, "rue", orb([["lou", "tete"]], A({"d": 1.3, "az": 0, "el": 2}, {"d": 1.15, "az": 0, "el": 2}), 0), [lou(pos=[-0.6, -12.0], cap=0, expr=[[0, "neutre"], [0.5, "sourire"]])], EP),
 P(1, 1.6, "rue", {"p": [0.9, 1.55, -15.0], "v": [-0.6, 1.9, -17.2], "fov": 44}, [pe("passant2", pos=[-0.8, -17.6], cap=20, expr="sourire", parle=True)], EP,
   mots=[{"t": "Bonjour !", "c": A([-0.65, 1.75, -17.3], [-0.5, 2.4, -17.0]), "h": A(0.05, 0.22), "o": A(0.2, 1)}], focus=2.4),
 # 02 « Alors les gens font attention à ce qu'ils disent. Une dispute, tu la relis toute la journée. »
 P(2, 1.6, "rue", {"p": [1.6, 1.5, -24.0], "v": [-0.3, 1.6, -26.6], "fov": 44}, [pe("passant1", pos=[-0.9, -26.4], vers="passant4", expr="peur"), pe("passant4", pos=[0.4, -27.0], vers="passant1", expr="determine", parle=True)], EP,
   mots=[{"t": "T'es vraiment nul !", "c": A([0.2, 1.9, -26.8], [-0.2, 2.5, -26.6]), "h": A(0.05, 0.12), "o": A(0.3, 1)}], focus=3),
 P(2, 1.2, "rue", orb([["passant1", "tete"]], 1.05, 15, 2), [pe("passant1", pos=[-0.9, -26.4], vers="passant4", expr="triste"), pe("passant4", pos=[0.4, -27.0], vers="passant1", expr="determine")], EP),
 P(2, 1.8, "rue", {"p": A([2.5, 4.0, -21.0], [2.2, 4.2, -21.6]), "v": [-0.2, 1.8, -27.5], "fov": 46}, [pe("passant3", pos=A([1.2, -24], [0.6, -30]), expr="neutre"), pe("mamie", pos=A([-1.6, -31], [-1.4, -25.5]), expr="neutre")], EP,
   mots=[{"t": "T'es vraiment nul !", "c": [-0.2, 2.5, -26.6], "h": 0.12}], flou=0.4),
 # 03 « Chaque matin, papi sortait devant la porte. Et il disait : « Bonne journée, mon grand. » »
 P(3, 1.6, "rue", {"p": [-1.2, 1.4, PZ - 2.6], "v": [-4.6, 1.3, PZ], "fov": 44}, [pe("papi", pos=A([-5.3, PZ], [-4.5, PZ]), cap=90, expr="sourire")], EP, focus=4),
 P(3, 1.5, "rue", orb([["papi", "tete"]], 1.05, 20, 2), [pe("papi", pos=[-4.5, PZ], cap=90, expr="sourire", parle=True, tete=[-0.15, 0, 0])], EP),
 P(3, 1.8, "rue", {"p": [-1.6, 1.5, PZ + 0.4], "v": [-4.4, 2.2, PZ], "fov": 46}, [pe("papi", pos=[-4.5, PZ], cap=90, expr="sourire", tete=[-0.3, 0, 0])], EP, mots=[mot_porte(A(0.2, 1), A(0.04, 0.11))], focus=3),
 # 04 « Les mots restaient là, au-dessus du trottoir. Je passais dessous en allant à l'école. »
 P(4, 1.9, "rue", {"p": [-3.6, 0.5, PZ + 2.2], "v": [-4.4, 2.2, PZ - 0.2], "fov": 48}, [lou(pos=A([-4.4, PZ + 1.4], [-4.4, PZ - 1.0]), expr="sourire", tete=[-0.3, 0, 0])], EP, mots=[mot_porte()], focus=1.5),
 P(4, 1.4, "rue", orb([["lou", "tete"]], 1.15, 20, -6), [lou(pos=A([-4.4, PZ - 1.0], [-4.4, PZ - 2.0]), expr="sourire", tete=[-0.4, 0, 0], regard=[0, -0.7])], EP, mots=[mot_porte()]),
 P(4, 1.6, "rue", {"p": A([-3.0, 1.6, PZ + 3.2], [-3.0, 1.6, PZ + 2.8]), "v": [-4.3, 1.6, PZ - 4], "fov": 46}, [lou(pos=A([-4.4, PZ - 2.0], [-4.4, PZ - 4.0]), expr="sourire")], EP, mots=[mot_porte()], flou=0.6),
 # 05 « Cet hiver, papi est parti. Pour toujours. »
 P(5, 1.9, "rue", {"p": A([-1.4, 1.5, PZ + 0.4], [-2.0, 1.5, PZ + 0.35]), "v": [-4.4, 1.9, PZ], "fov": 46}, [], dict(pres=0.5, loin=6, nappes=2.2), focus=4),
 P(5, 1.8, "chambre", orb([["lou", "tete"]], A({"d": 1.3, "az": 20, "el": 2}, {"d": 1.1, "az": 18, "el": 2}), 0), [lou(pos=[RX + 0.2, 0.6], cap=0, tete=[0.2, 0, 0], expr=[[0, "triste"], [0.5, "pleure"]])], dict(pres=8, loin=40, nappes=0)),
 # 06 « Le lendemain matin, j'ai ouvert la porte. Et les mots étaient là. « Bonne journée, mon grand. » »
 P(6, 1.6, "rue", {"p": [-2.0, 1.2, PZ + 1.2], "v": [-4.8, 1.0, PZ], "fov": 44}, [lou(pos=A([-5.3, PZ], [-4.8, PZ]), cap=90, expr="triste")], EP, focus=3),
 P(6, 1.2, "rue", orb([["lou", "tete"]], 1.15, 15, -4), [lou(pos=[-4.8, PZ], cap=90, expr=[[0, "triste"], [0.35, "surpris"]], tete=[-0.35, 0, 0], regard=[0, -0.6])], EP, mots=[mot_porte()]),
 P(6, 1.9, "rue", {"p": A([-1.5, 1.1, PZ + 0.3], [-1.7, 1.15, PZ + 0.25]), "v": [-4.4, 2.4, PZ], "fov": 46}, [], EP, mots=[mot_porte(h=0.11)], focus=1.4),
 # 07 « Le jour d'après, encore. Et le jour d'après aussi. Tous les matins. »
 P(7, 1.4, "rue", {"p": [-1.0, 2.0, PZ - 2.5], "v": [-4.4, 2.4, PZ], "fov": 46}, [], dict(EP, nappes=1.2), mots=[mot_porte()], focus=4),
 P(7, 1.4, "rue", {"p": [-3.2, 0.6, PZ - 1.8], "v": [-4.4, 1.5, PZ + 0.6], "fov": 46}, [lou(pos=A([-4.4, PZ - 0.4], [-4.4, PZ - 1.5]), expr="pensif")], EP, mots=[mot_porte()], focus=1.6),
 P(7, 1.4, "rue", {"p": A([-0.5, 3.0, PZ + 3.5], [-0.5, 3.2, PZ + 3.0]), "v": [-4.4, 2.0, PZ], "fov": 46}, [], dict(EP, nappes=2.0), mots=[mot_porte()], focus=5),
 # 08 « Je me disais que papi n'était peut-être pas vraiment parti. »
 P(8, 1.8, "rue", orb([["lou", "tete"]], A({"d": 1.3, "az": -20, "el": -4}, {"d": 1.1, "az": -18, "el": -4}), 0), [lou(pos=[-4.4, PZ - 0.5], cap=180, expr="pensif", tete=[-0.35, 0, 0], regard=[0, -0.6])], EP, mots=[mot_porte()]),
 P(8, 1.6, "rue", {"p": [-3.0, 1.0, PZ - 2.2], "v": [-4.4, 2.0, PZ - 0.2], "fov": 46}, [lou(pos=[-4.4, PZ - 0.5], cap=180, expr="emu", tete=[-0.4, 0, 0], mainsLoc={"g": [-0.2, 0.52, 0.12], "d": [0.12, 1.25, 0.15]})], EP, mots=[mot_porte()], focus=2),
 # 09 « Alors un matin, je me suis levé très tôt. Avant tout le monde. Et j'ai regardé par la fenêtre. »
 P(9, 1.7, "chambre", {"p": A([RX - 0.2, 1.6, 2.4], [RX - 0.1, 1.55, 2.1]), "v": [RX + 0.3, 1.0, -1.6], "fov": 52}, [lou(pos=A([RX - 0.6, -0.4], [RX + 0.6, -1.7]), expr="neutre")], dict(pres=8, loin=40, nappes=0), focus=4),
 P(9, 1.6, "chambre", {"p": [RX + 0.9, 1.25, 0.2], "v": [RX + 0.5, 1.5, -2.6], "fov": 44}, [lou(pos=[RX + 0.6, -1.7], cap=180, expr="pensif")], dict(pres=8, loin=40, nappes=0), focus=2),
 P(9, 1.6, "chambre", orb([["lou", "tete"]], A({"d": 1.2, "az": 60, "el": 2}, {"d": 1.05, "az": 58, "el": 2}), 0), [lou(pos=[RX + 0.6, -1.7], cap=180, tete=[0.1, 0.45, 0], expr="pensif", regard=[-0.5, -0.3])], dict(pres=8, loin=40, nappes=0)),
 # 10 « Mamie était sur le trottoir, en robe de chambre. Toute seule dans le froid. Et elle disait, tout bas : « Bonne journée, mon grand. » »
 P(10, 1.6, "rue", {"p": A([-2.2, 4.3, PZ - 1.0], [-2.3, 4.2, PZ - 0.9]), "v": [-4.3, 0.3, PZ], "fov": 46}, [pe("mamie", pos=[-4.3, PZ], cap=90, expr="triste")], EP, focus=4.4),
 P(10, 1.5, "rue", {"p": [-2.3, 1.3, PZ - 1.4], "v": [-4.3, 1.2, PZ], "fov": 42}, [pe("mamie", pos=[-4.3, PZ], cap=90, expr="triste", penche=0.08, mainsLoc={"g": [0.12, 1.1, 0.2], "d": [-0.12, 1.12, 0.22]})], EP, focus=2.5),
 P(10, 1.7, "rue", orb([["mamie", "tete"]], A({"d": 1.15, "az": 25, "el": 2}, {"d": 1.0, "az": 22, "el": 2}), 0), [pe("mamie", pos=[-4.3, PZ], cap=90, expr="emu", parle=True, tete=[-0.1, 0, 0], mainsLoc={"g": [0.12, 1.1, 0.2], "d": [-0.12, 1.12, 0.22]})], EP),
 P(10, 2.2, "rue", {"p": [-1.8, 1.6, PZ + 0.9], "v": [-4.3, 2.0, PZ], "fov": 46}, [pe("mamie", pos=[-4.3, PZ], cap=90, expr="emu", tete=[-0.3, 0, 0], mainsLoc={"g": [0.12, 1.1, 0.2], "d": [-0.12, 1.12, 0.22]})], EP,
   mots=[{"t": BJ, "c": A([-4.25, 1.75, PZ], [-4.4, 2.55, PZ]), "h": A(0.04, 0.11), "o": A(0.2, 1)}], focus=2.6),
 # 11 « Elle le redisait chaque matin. Pour que je ne me réveille jamais sans. »
 P(11, 1.8, "chambre", orb([["lou", "tete"]], A({"d": 1.2, "az": 60, "el": 2}, {"d": 1.0, "az": 58, "el": 2}), 0), [lou(pos=[RX + 0.6, -1.7], cap=180, tete=[0.1, 0.45, 0], expr=[[0, "emu"], [0.4, "pleure"]], regard=[-0.5, -0.3])], dict(pres=8, loin=40, nappes=0)),
 P(11, 2.2, "rue", {"p": A([0.3, 4.6, PZ - 5.5], [0.1, 5.1, PZ - 5.0]), "v": [-4.3, 1.4, PZ], "fov": 48}, [pe("mamie", pos=[-4.3, PZ], cap=90, expr="emu", mainsLoc={"g": [0.12, 1.1, 0.2], "d": [-0.12, 1.12, 0.22]})], EP, mots=[mot_porte()], flou=0.3),
 # 12 « Envoie cette vidéo à quelqu'un à qui tu n'as pas dit je t'aime depuis longtemps. »
 P(12, 2.0, "rue", orb([["lou", "tete"]], A({"d": 1.35, "az": 0, "el": 2}, {"d": 1.1, "az": 0, "el": 2}), 0), [lou(pos=[-0.5, -12.0], cap=0, expr=[[0, "neutre"], [0.4, "sourire"]])], EP),
 P(12, 1.6, "rue", {"p": A([0.0, 1.5, -7.0], [0.0, 1.6, -5.5]), "v": [-0.3, 2.0, -12.5], "fov": 44}, [], dict(pres=A(1.5, 0.3), loin=A(12, 4), nappes=A(1.6, 2.6)), mots=[{"t": "Je t'aime", "c": [-0.3, 2.7, -12.0], "h": 0.25}], focus=5),
]
json.dump({"minutage": src, "persos3d": True, "soustitres": "mot", "motsCles": ["brume", "mots", "papi", "mamie", "lou", "aime", "grand"], "plans": plans}, open(out, "w"), ensure_ascii=False)
print(len(plans), "plans")
