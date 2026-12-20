# Génère ep1-plan3d.json (plans du studio 3D). python3 ep1-plan3d.py MINUTAGE.json
# Règles (calées sur les comptes qui marchent) : caméra à hauteur des yeux, plans moyens,
# persos de 3/4 quand ils se parlent, de profil quand ils marchent (caméra qui suit), ~1,8 s par plan.
import json, sys
A = lambda de, a: {"de": de, "a": a}
def P(scene, lieu, cam, persos=(), brume=None, **k):
    d = {"scene": scene, "lieu": lieu, "cam": cam, "persos": list(persos), "brume": brume or {}}; d.update(k); return d
def cam(p, v, fov=None, suit=None): return {"p": p, "v": v, **({"fov": fov} if fov else {}), **({"suit": suit} if suit else {})}
def pe(id, pos, **k): d = {"id": id, "pos": pos}; d.update(k); return d
def B(pres=1, loin=9, brut=False, **k):
    if not brut: pres, loin = pres * 3 + 2, loin * 2.4 + 6
    return dict(pres=pres, loin=loin, **k)
CX, RX = -300, 300
COUL = {"de": [0, -72], "a": [0, -18]}
def couloir(r): return dict(COUL, r=r)
plans = [
 # 0 « Dans ma ville, il y a toujours de la brume. Toujours. On voit à trois mètres, pas plus. »
 P(0, "rue", cam(A([0, 17, 5], [0, 15.5, 2]), [0, 0, -7]), [pe("lou", A([-2.6, -1], [-2.6, -3]))], B(6, 40, nappes=1.4), focus=16, flou=.3),
 P(0, "rue", cam([3.0, 1.05, 0.3], [0, 0.85, -0.6], suit="lou"), [pe("lou", A([-2.6, -2], [-2.6, -5.5]), expr="neutre")], B(0.8, 9, nappes=1.3), focus=3),
 P(0, "rue", cam(A([-2.1, 1.0, -3.2], [-2.2, 1.0, -3.6]), [-2.6, 0.92, -6]), [pe("lou", [-2.6, -6], expr="neutre", regard=[0.2, 0])], B(0.6, 6.5, nappes=1.3), focus=2.8),
 # 1 « Je m'appelle Lou. Et ici, il y a une règle que tout le monde connaît. »
 P(1, "rue", cam(A([-1.5, 1.05, 4.1], [-1.4, 1.05, 3.7]), [-3.9, 0.98, 1.6]), [pe("lou", [-3.9, 1.6], expr="sourire", parle=True)], B(1.2, 14), focus=3.3),
 P(1, "rue", cam(A([0.8, 1.35, 3.6], [0.8, 1.35, 3.0]), [0.3, 1.05, -8]), [
    pe("lou", [-1.2, -0.3], vue="dos"), pe("passant1", A([-3, -7.5], [2.5, -8.3])), pe("passant2", A([-2.4, -4.5], [-2.6, -9.5])),
    pe("mamie", [4.3, -9], expr="neutre", vue="g"), pe("passant3", A([3.0, -13], [2.6, -10.5])), pe("passant4", [-4.4, -12], expr="neutre", vue="d")], B(1.5, 18), focus=7),
 # 2 « Quand quelqu'un qui t'aime vraiment marche vers toi… la brume s'écarte autour de lui. Tu le vois arriver de loin. »
 P(2, "rue", cam(A([0.35, 1.25, 2.4], [0.25, 1.25, 2.0]), [-0.3, 1.05, -10]), [pe("lou", [-0.5, 0], vue="dos")], B(1, 9, nappes=1.5), focus=2.3),
 P(2, "rue", cam([0.6, 1.3, -6], [0, 1.2, -20]), [pe("maman", A([0, -25], [0, -18.5]), expr="sourire")], B(1, 9, trous=[{"perso": "maman", "r": A(1.5, 6), "lumiere": True}])),
 P(2, "rue", cam([-0.2, 1.05, -2.6], [-0.5, 0.98, 0]), [pe("lou", [-0.5, 0], expr=A("surpris", "sourire"))], B(1, 9, trous=[{"c": [0, -15], "r": 6, "lumiere": True}]), focus=2.6),
 # 3 « Autour de maman, la brume s'ouvre grand. Comme un soleil au milieu de la rue. »
 P(3, "rue", cam([2.6, 1.35, 0.5], [0, 1.15, 0.2], suit="maman"), [pe("maman", A([0.4, -12], [0.4, -7.5]), expr="sourire")], B(1, 9, trous=[{"perso": "maman", "r": 8, "lumiere": True}]), focus=2.6),
 P(3, "rue", cam(A([2.5, 6.5, 2.5], [2.3, 6.8, 2.2]), [0, 0.6, -5]), [pe("maman", A([0.3, -7.5], [0.4, -2.2]), expr="sourire"), pe("lou", [-0.4, -1], expr="sourire", vue="d")], B(3, 14, nappes=1.4, trous=[{"perso": "maman", "r": 8.5, "lumiere": True}]), focus=8, flou=.4),
 P(3, "rue", cam(A([0.15, 1.2, 2.3], [0.1, 1.2, 2.0]), [0.1, 1.0, -1.15]), [pe("lou", [-0.45, -1], expr="sourire", vue="d"), pe("maman", [0.6, -1.3], expr="sourire", vue="g", bras=[6, 48])], B(1, 9, trous=[{"perso": "maman", "r": 7, "lumiere": True}]), focus=3.2),
 # 4 « Autour d'Inès, ma meilleure amie, un peu moins. Mais c'est déjà beaucoup. »
 P(4, "cour", cam([CX + 0.6, 1.0, 0.5], [CX, 0.95, -6]), [pe("ines", A([CX, -10], [CX - 0.2, -4]), court=True, expr="sourire")], B(1, 8, trous=[{"perso": "ines", "r": A(2, 3.5), "lumiere": True}])),
 P(4, "cour", cam(A([CX - 0.05, 1.1, -0.6], [CX - 0.1, 1.1, -0.9]), [CX - 0.1, 0.95, -3]), [pe("lou", [CX - 0.55, -3], expr="sourire", vue="d"), pe("ines", [CX + 0.35, -3.1], expr="sourire", vue="g")], B(1, 8, trous=[{"perso": "ines", "r": 3.2, "lumiere": True}]), focus=2.2),
 # 5 « Autour de papa… jamais. Pas une seule fois. »
 P(5, "rue", cam(A([0.2, 1.5, -1.6], [0.2, 1.5, -2.4]), [0.5, 1.4, -6]), [pe("papa", [0.5, -6], expr="triste")], B(0.3, 6, nappes=2)),
 P(5, "rue", cam([-0.4, 1.05, -2.7], [-0.5, 0.98, 0]), [pe("lou", [-0.5, 0], expr="triste", regard=[0, 0.4])], B(0.5, 6, nappes=1.6), focus=2.7),
 # 6 « Papa est parti l'hiver dernier. Depuis, il m'appelle le dimanche… s'il m'aimait vraiment, la brume s'ouvrirait. »
 P(6, "rue", cam([-1, 1.5, 6.5], [-3, 1.2, -2]), [pe("papa", A([-4.4, 1.6], [-2.2, -5]), vue="dos")], B(2, 16), ambiance="souvenir"),
 P(6, "chambre", cam([RX + 0.2, 1.05, 0.7], [RX + 0.45, 1.0, -1.6]), [pe("lou", [RX + 0.45, -1.6], expr="triste", telephone=True, bras=[6, -30])], focus=2.3),
 P(6, "chambre", cam(A([RX - 0.2, 1.2, 0.9], [RX - 0.1, 1.2, 0.5]), [RX + 0.6, 1.3, -2.6]), [pe("lou", [RX + 0.55, -1.85], vue="dos")], focus=2.7),
 P(6, "chambre", cam([RX + 0.3, 1.05, 0.7], [RX + 0.3, 1.0, -1.2]), [pe("lou", [RX + 0.3, -1.2], expr="pleure")], focus=1.9),
 # 7 « Un samedi, je suis allé à la gare tout seul. La brume était si épaisse que je ne voyais même plus mes chaussures. »
 P(7, "gare", cam([2.8, 1.1, 0.2], [0, 0.9, -1.4], suit="lou"), [pe("lou", A([-1, -54], [-1, -59.5]))], B(1.5, 20), focus=3),
 P(7, "gare", cam([1.5, 1.4, -64], [0, 2.4, -84]), [pe("lou", [0, -76])], B(2, 17), focus=12),
 P(7, "gare", cam(A([0.3, 1.0, -73.6], [0.3, 1.0, -74.0]), [0, 0.7, -76]), [pe("lou", [0, -76], expr="triste", regard=[0, 1])], B(0.2, 3.4, brut=True, nappes=2.4), focus=2.3),
 # 8 « Et d'un coup… toute la rue s'est ouverte. Du bout de la gare jusqu'à moi. Je n'avais jamais vu un trou aussi grand dans la brume. »
 P(8, "gare", cam([0.2, 1.05, -69.3], [0, 0.98, -72]), [pe("lou", [0, -72], expr="surpris")], B(1, 6, couloir=couloir(A(0.5, 3))), focus=2.7),
 P(8, "gare", cam([0.5, 1.3, -74.5], [0, 1.2, -40]), [pe("lou", [0, -71], vue="dos")], B(1, 8, couloir=couloir(A(1.5, 5))), focus=3.6),
 P(8, "rue", cam(A([0.8, 1.4, -30], [0.8, 1.4, -32]), [0, 1.1, -72], 40), [pe("lou", [0, -71])], B(1, 8, couloir=couloir(5)), focus=40, flou=.5),
 P(8, "gare", cam([-0.8, 1.2, -73], [0, 1.2, -30]), [pe("lou", [0, -71], vue="dos")], B(1, 8, couloir=couloir(5)), focus=2.2),
 # 9 « Au bout, il y avait papa. Et il courait. »
 P(9, "rue", cam([0.4, 1.3, -66], [3, 1.4, -24], 14), [pe("papa", [3.6, -23.6], expr="emu")], B(1, 8, couloir=couloir(5), trous=[{"perso": "papa", "r": 4, "lumiere": True}]), focus=42),
 P(9, "rue", cam([0.6, 1.15, -54], [1.2, 1.2, -40]), [pe("papa", A([2, -33], [1.1, -46]), court=True, expr="emu")], B(1, 8, couloir=couloir(5), trous=[{"perso": "papa", "r": 4, "lumiere": True}])),
 # 10 « Il m'a dit qu'il venait tous les samedis. Qu'il restait au coin de la rue, sans oser s'approcher. Il avait peur que je lui en veuille. »
 P(10, "gare", cam(A([0.8, 1.6, -67.5], [0.65, 1.6, -67.9]), [0, 1.15, -70.3]), [
    pe("papa", [0, -70.45], cle="papa_corps", calque="sans_bras", bas=0.3, expr="emu"),
    pe("lou", [0, -70.15], vue="dos"),
    pe("papa", [0, -70.45], cle="papa_bras", calque="bras", bas=0.3, devant=0.42, bras=[-21, -21])],
   B(1, 9, couloir=couloir(5), trous=[{"c": [0, -70.3], "r": 5, "lumiere": True}]), focus=2.8),
 P(10, "gare", cam([0.35, 1.05, -67.8], [0, 0.95, -70.45]), [pe("papa", [0, -70.45], bas=0.5, expr="emu", parle=True, vue="g")], B(1, 9, trous=[{"c": [0, -70.3], "r": 5, "lumiere": True}]), focus=2.6),
 P(10, "rue", cam([1.2, 1.5, -15.5], [5, 1.3, -21]), [pe("papa", [5.1, -20.4], expr="triste", vue="g")], B(2, 16), ambiance="souvenir", focus=6.8),
 P(10, "gare", cam([0.2, 1.05, -72.7], [0, 0.98, -70.15]), [pe("lou", [0, -70.15], expr="emu")], B(1, 9, trous=[{"c": [0, -70.3], "r": 5, "lumiere": True}]), focus=2.6),
 # 11 « Ce jour-là, j'ai compris. La brume ne s'ouvre pas pour ceux qui t'aiment. Elle s'ouvre pour ceux qui osent venir vers toi. »
 P(11, "gare", cam(A([0.2, 1.3, -66.5], [0.2, 1.3, -62.5]), [-0.2, 1.15, -30]), [
    pe("lou", A([-0.5, -61], [-0.5, -56]), vue="dos", bras=[6, 26]), pe("papa", A([0.35, -61], [0.35, -56]), vue="dos", bras=[26, 6])],
   B(1, 10, trous=[{"perso": "lou", "r": 6.5, "lumiere": True}]), focus=5.5),
 P(11, "rue", cam([-3.4, 1.2, 0.6], [0, 1.0, 0.2], suit="lou"), [pe("lou", A([-0.6, -55], [-0.6, -51])), pe("papa", A([0.4, -55.2], [0.4, -51.2]), expr="sourire")], B(1, 10, trous=[{"perso": "lou", "r": 7, "lumiere": True}]), focus=3),
 P(11, "rue", cam([-0.3, 1.05, -49.3], [-0.5, 0.98, -52]), [pe("lou", [-0.5, -52], expr="sourire", parle=True)], B(1, 9, trous=[{"perso": "lou", "r": 6, "lumiere": True}]), focus=2.7),
 P(11, "rue", cam([1, 1.45, -2], [2.3, 1.25, -12]), [pe("passant4", A([4.2, -17], [2.9, -11.8]), expr="sourire"), pe("mamie", [1.7, -10.6], expr=A("triste", "sourire"), vue="d")], B(1, 9, trous=[{"perso": "passant4", "r": A(0.8, 4.5), "lumiere": True}]), focus=9),
 # 12 « Envoie cette vidéo à quelqu'un vers qui tu n'oses pas aller. »
 P(12, "rue", cam([-0.4, 1.05, 0.6], [-0.5, 1.0, -2.5]), [pe("lou", A([-0.5, -3.2], [-0.5, -1.9]), expr="sourire", parle=True)], B(1, 8, trous=[{"perso": "lou", "r": A(1, 5.5), "lumiere": True}])),
 P(12, "rue", cam(A([-0.5, 1.3, 0.8], [0, 6, 6]), [-0.5, 0.9, -1.9]), [pe("lou", [-0.5, -1.9], expr="sourire")], B(1, 10, trous=[{"perso": "lou", "r": 6, "lumiere": True}])),
]
plan = {"minutage": sys.argv[1], "hud": "BRUMEVILLE · <i>ÉPISODE 1</i>", "titre": {"texte": "Dans ma ville, la brume ne part jamais", "fin": 3.2}, "plans": plans}
json.dump(plan, open(__file__.replace(".py", ".json"), "w"), ensure_ascii=False, indent=1)
print(len(plans), "plans")
