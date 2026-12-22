# Épisode 3 « Le mur de brume », même recette que ep1/ep2 (validée le 20 déc) + leçons des stats du 22 déc :
# départ des spectateurs à 0:01 -> visage + phrase choc dès l'image 0, titre d'accroche à l'écran, 45 s.
# Règle : quand deux personnes se disputent, un mur de brume monte entre elles (plan.mur).
# python3 ep3-minuit.py MINUTAGE.json PLAN_SORTIE.json
import json, sys, importlib.util
sp = importlib.util.spec_from_file_location("gare", __file__.rsplit("/", 1)[0] + "/test-gare.py"); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
A, orb = G.A, G.orb
src, out = sys.argv[1], sys.argv[2]
def P(scene, poids, lieu, cam, persos, brume, **k): return dict({"scene": scene, "poids": poids, "lieu": lieu, "ambiance": "nuit", "cam": cam, "persos": persos, "brume": brume}, **k)
lou = lambda **k: dict({"id": "lou"}, **k)
maman = lambda **k: dict({"id": "maman"}, **k)
pe = lambda id, **k: dict({"id": id}, **k)
EP = dict(pres=0.8, loin=9, nappes=1.6)
CH = dict(pres=8, loin=40, nappes=0)
RX = 300
MZ = -0.3                                   # le mur traverse la chambre en z = -0.3
MUR = {"de": [RX - 2.6, MZ], "a": [RX + 2.6, MZ], "o": 1.6, "h": 2.6}
LZ, MAZ = 1.3, -1.6                         # Lou côté lit/porte, maman côté fenêtre (~3 m)
LX, MX = RX - 0.2, RX + 0.2
# dispute dans la rue : mur le long de x entre passant1 (z -25.6) et passant4 (z -27.4)
RUE_MUR = lambda o, h=2.4: {"de": [-1.6, -26.5], "a": [1.0, -26.5], "o": o, "h": h}
DOS = {"g": [-0.22, 1.02, 0.18], "d": [0.22, 1.02, 0.18]}   # bras croisés (boudeur)

def calin(lexpr="pleure", mexpr="yeux_fermes"):
    X, ZL, ZP = RX, 0.6, 0.3
    return [maman(pos=[X, ZP], cap=0, genoux=1, penche=0.1, roulis=-0.25, tete=[0, 0.05, -0.1], expr=mexpr,
                  contacts=[{"main": "g", "avec": "lou", "ancre": "dos_d", "dec": [0, -0.02, 0.02], "poids": 1}, {"main": "d", "avec": "lou", "ancre": "dos_g", "dec": [0, 0.05, 0.02], "poids": 1}]),
            lou(pos=[X, ZL], cap=180, penche=0.1, roulis=-0.25, tete=[0, -0.4, -0.15], expr=lexpr,
                contacts=[{"main": "g", "avec": "maman", "ancre": "dos_d", "dec": [0, 0.05, 0.02], "poids": 1}, {"main": "d", "avec": "maman", "ancre": "dos_g", "dec": [0, 0.05, 0.02], "poids": 1}])]

plans = [
 # 00 « Ça fait une semaine que je ne vois plus ma mère. Pourtant, elle est à trois mètres de moi. »
 P(0, 1.5, "chambre", orb([["lou", "tete"]], A({"d": 1.05, "az": 14, "el": 2}, {"d": 0.95, "az": 12, "el": 2}), 0), [lou(pos=[LX, MZ + 0.55], cap=0, expr="triste", tete=[-0.05, 0, 0])], CH, mur=MUR),
 P(0, 1.6, "chambre", {"p": A([LX - 0.5, 1.45, 2.45], [LX - 0.4, 1.4, 2.2]), "v": [MX, 1.2, -1.8], "fov": 46}, [lou(pos=[LX, LZ], cap=180, expr="triste"), maman(pos=[MX, MAZ], cap=0, expr="triste")], CH, mur=dict(MUR, o=1.7), focus=1.6),
 P(0, 1.8, "chambre", orb([["maman", "tete"]], A({"d": 1.15, "az": 20, "el": 2}, {"d": 1.05, "az": 18, "el": 2}), 0), [maman(pos=[MX, MAZ], cap=0, expr="triste", tete=[-0.1, 0, 0]), lou(pos=[LX, LZ], cap=180)], CH, mur=MUR),
 # 01 « Dans ma ville, quand deux personnes se disputent, la brume monte entre elles. »
 P(1, 2.0, "rue", {"p": [2.3, 1.5, -24.4], "v": [-0.3, 1.4, -26.5], "fov": 44}, [pe("passant1", pos=[-0.3, -25.6], cap=180, expr="determine", parle=True), pe("passant4", pos=[-0.3, -27.4], cap=0, expr="determine")], EP,
   mur=RUE_MUR(A(0, 1.5), A(0.8, 2.4)), focus=3.2),
 P(1, 1.6, "rue", orb([["passant4", "tete"]], 1.05, 25, 2), [pe("passant4", pos=[-0.3, -27.4], cap=0, expr=[[0, "determine"], [0.5, "triste"]], parle=True), pe("passant1", pos=[-0.3, -25.6], cap=180)], EP, mur=RUE_MUR(A(1, 1.7))),
 # 02 « Et plus la dispute dure, plus elle s'épaissit. »
 P(2, 1.6, "rue", {"p": A([2.6, 3.6, -22.6], [2.4, 4.0, -22.9]), "v": [-0.3, 1.0, -26.5], "fov": 46}, [pe("passant1", pos=[-0.3, -25.6], cap=180, expr="triste"), pe("passant4", pos=[-0.3, -27.4], cap=0, expr="triste")], EP,
   mur=RUE_MUR(1.8, A(2.4, 3.4)), flou=0.3),
 P(2, 1.4, "rue", orb([["passant1", "tete"]], 1.05, -20, 2), [pe("passant1", pos=[-0.3, -25.6], cap=180, expr="inquiet", tete=[0, 0.2, 0]), pe("passant4", pos=[-0.3, -27.4], cap=0)], EP, mur=RUE_MUR(1.8, 3.4)),
 # 03 « Avec maman, on s'est disputés pour un truc nul. Et aucun de nous deux n'a voulu céder. »
 P(3, 1.6, "chambre", orb([["maman", "tete"]], 1.1, 25, 2), [maman(pos=[MX, -0.9], cap=0, expr="determine", parle=True), lou(pos=[LX, 0.4], cap=180, expr="determine")], CH),
 P(3, 1.5, "chambre", orb([["lou", "tete"]], 1.1, -25, 4), [lou(pos=[LX, 0.4], cap=180, expr="determine", parle=True), maman(pos=[MX, -0.9], cap=0, expr="determine")], CH),
 P(3, 1.8, "chambre", {"p": [RX + 2.0, 1.4, 1.9], "v": [RX - 0.1, 1.1, -0.3], "fov": 46}, [lou(pos=[LX, 0.4], cap=A(180, 20), expr="determine"), maman(pos=[MX, -0.9], cap=A(0, 160), expr="triste")], CH, focus=2.6),
 # 04 « Maintenant, entre nous, c'est un mur. Je l'entends marcher, poser les assiettes. Mais je ne la vois plus. »
 P(4, 2.2, "chambre", {"p": A([RX + 2.2, 2.3, 2.3], [RX + 2.0, 2.2, 2.0]), "v": [RX - 0.2, 0.9, -0.5], "fov": 52}, [lou(pos=[LX, LZ], cap=180, expr="triste"), maman(pos=A([MX + 1.2, MAZ], [MX - 1.0, MAZ]), cap=-90, expr="neutre")], CH, mur=MUR, focus=2.8),
 P(4, 2.0, "chambre", orb([["lou", "tete"]], A({"d": 1.15, "az": -30, "el": 2}, {"d": 1.05, "az": -26, "el": 2}), 0), [lou(pos=[LX, LZ], cap=180, expr="pensif", tete=[0, -0.3, 0], regard=[0.4, 0])], CH, mur=MUR),
 P(4, 2.4, "chambre", {"p": [LX + 0.35, 1.5, LZ + 1.0], "v": [MX - 0.3, 1.3, -1.8], "fov": 44}, [lou(pos=[LX, LZ], cap=180, expr="triste"), maman(pos=A([MX - 0.8, MAZ], [MX + 0.9, MAZ - 0.2]), cap=90, expr="neutre")], CH, mur=MUR, focus=0.6),
 # 05 « Ce soir, je voulais dire pardon. Mais le mot restait coincé. »
 P(5, 2.0, "chambre", {"p": [LX + 1.6, 1.3, 0.9], "v": [LX, 1.1, 0.6], "fov": 44}, [lou(pos=A([LX, LZ], [LX, MZ + 0.7]), cap=180, expr="inquiet")], CH, mur=MUR, focus=1.1),
 P(5, 1.9, "chambre", orb([["lou", "tete"]], A({"d": 1.1, "az": 20, "el": 0}, {"d": 0.95, "az": 18, "el": 0}), 0), [lou(pos=[LX, MZ + 0.7], cap=180, expr=[[0, "inquiet"], [0.55, "triste"]], parle=True, tete=[-0.1, 0, 0])], CH, mur=MUR),
 # 06 « Et là, de l'autre côté du mur, j'ai entendu sa voix : « Pardon, mon cœur. » »
 P(6, 2.2, "chambre", orb([["maman", "tete"]], A({"d": 1.2, "az": 15, "el": 2}, {"d": 1.0, "az": 12, "el": 2}), 0), [maman(pos=[MX, MZ - 0.7], cap=0, expr="emu", parle=True, tete=[-0.1, 0, 0], mainsLoc={"g": [0.12, 1.1, 0.2], "d": [-0.12, 1.12, 0.22]})], CH, mur=MUR),
 P(6, 2.0, "chambre", orb([["lou", "tete"]], 1.0, 10, 0), [lou(pos=[LX, MZ + 0.7], cap=180, expr=[[0, "triste"], [0.3, "surpris"]], tete=[-0.05, 0, 0])], CH, mur=MUR),
 # 07 « La brume est tombée d'un coup. Elle était là. Elle pleurait aussi. »
 P(7, 1.8, "chambre", {"p": [RX + 2.2, 1.5, 1.6], "v": [RX - 0.1, 1.1, -0.2], "fov": 48}, [lou(pos=[LX, MZ + 0.7], cap=180, expr="surpris"), maman(pos=[MX, MZ - 0.7], cap=0, expr="pleure")], CH,
   mur=dict(MUR, chute={"de": 0, "a": 1, "at": [0.05, 0.6]}), focus=2.6),
 P(7, 1.9, "chambre", orb([["maman", "tete"]], A({"d": 1.1, "az": 18, "el": 2}, {"d": 0.98, "az": 16, "el": 2}), 0), [maman(pos=[MX, MZ - 0.7], cap=0, expr="pleure", tete=[-0.1, 0, 0])], CH),
 # 08 « Dire pardon en premier, ce n'est pas perdre. C'est retrouver ceux qu'on aime. »
 P(8, 2.2, "chambre", orb([["lou", "tete"]], A({"d": 1.15, "az": -30, "el": 4}, {"d": 1.0, "az": -28, "el": 4}), 0), calin("pleure", "yeux_fermes"), CH),
 P(8, 2.3, "chambre", orb([["maman", "tete"]], A({"d": 1.1, "az": 35, "el": 4}, {"d": 1.0, "az": 33, "el": 4}), 0), calin("yeux_fermes", "emu"), CH),
 # 09 « Envoie cette vidéo à la personne à qui tu dois un pardon. »
 P(9, 1.7, "chambre", orb([["lou", "tete"]], A({"d": 1.1, "az": -30, "el": 4}, {"d": 1.0, "az": -28, "el": 4}), 0), calin("soulage", "yeux_fermes"), CH),
 P(9, 1.8, "chambre", {"p": A([RX - 1.6, 2.4, 2.4], [RX - 1.4, 2.6, 2.3]), "v": [RX + 0.2, 0.9, 0.2], "fov": 50}, calin("yeux_fermes", "yeux_fermes"), CH, flou=0.3),
]
TITRE = "ÇA FAIT 7 JOURS QUE JE NE VOIS PLUS <span style=\"color:#ffc93c\">MA MÈRE</span>"
json.dump({"minutage": src, "persos3d": True, "soustitres": "mot", "titre": {"texte": TITRE, "fin": 2.6},
           "motsCles": ["brume", "maman", "mère", "pardon", "mur", "lou", "aime"], "plans": plans}, open(out, "w"), ensure_ascii=False)
print(len(plans), "plans")
