# Génère ep1-plan3d.json (plans du studio 3D). python3 ep1-plan3d.py MINUTAGE.json
import json, sys
A = lambda de, a: {"de": de, "a": a}
def P(scene, lieu, cam, persos=(), brume=None, **k):
    d = {"scene": scene, "lieu": lieu, "cam": cam, "persos": list(persos), "brume": brume or {}}; d.update(k); return d
def cam(p, v, fov=None): return {"p": p, "v": v, **({"fov": fov} if fov else {})}
def pe(id, pos, **k): d = {"id": id, "pos": pos}; d.update(k); return d
def B(pres=1, loin=9, brut=False, **k):
    # valeurs « dramatiques » -> brume visible mais décors lisibles
    if not brut: pres, loin = pres * 3 + 2, loin * 2.4 + 6
    return dict(pres=pres, loin=loin, **k)
CX, RX = -300, 300
plans = [
 # 0 « Dans ma ville, il y a toujours de la brume… On voit à trois mètres »
 P(0, "rue", cam(A([0, 9, 14], [0, 8, 7]), A([0, 2, -20], [0, 1.5, -26])), [], B(6, 40, nappes=1.6), focus=20, flou=.4),
 P(0, "rue", cam([0.4, 1.15, 0], [-0.8, 1.05, -6]), [pe("lou", A([-1, -8.5], [-1, -4.2]), expr="neutre")], B(0.5, 9, nappes=1.4)),
 P(0, "rue", cam(A([-0.5, 1.22, -0.4], [-0.6, 1.22, -0.8]), [-1, 1.15, -3.5]), [pe("lou", [-1, -3.5], expr="neutre", regard=[0.3, 0])], B(0.5, 6.5, nappes=1.3)),
 # 1 « Je m'appelle Lou. Et ici, il y a une règle que tout le monde connaît. »
 P(1, "rue", cam(A([-2.7, 1.25, 4.3], [-2.5, 1.25, 4.0]), [-4.1, 1.15, 1.2]), [pe("lou", [-4.1, 1.4], expr="sourire", parle=True)], B(1, 14)),
 P(1, "rue", cam(A([0.6, 1.6, 3.2], [0.6, 1.6, 2.4]), [0.6, 1.3, -8]), [
    pe("lou", [-1.2, -0.2], vue="dos"), pe("passant1", A([2.2, -11], [1.7, -6.5])), pe("passant2", A([-2.2, -4.5], [-2.5, -9]), vue="dos"),
    pe("mamie", [4.3, -9], expr="neutre"), pe("passant3", A([3.4, -14], [3.0, -10.5])), pe("passant4", [-4.4, -13], expr="neutre")], B(1.5, 18), focus=7),
 # 2 « Quand quelqu'un qui t'aime vraiment marche vers toi… la brume s'écarte… Tu le vois arriver de loin. »
 P(2, "rue", cam(A([0.3, 1.35, 2.6], [0.2, 1.35, 2.1]), [-0.3, 1.2, -10]), [pe("lou", [-0.5, 0], vue="dos")], B(1, 9, nappes=1.5), focus=2.5),
 P(2, "rue", cam([0.6, 1.3, -6], [0, 1.25, -20]), [pe("maman", A([0, -25], [0, -18.5]), expr="sourire")], B(1, 9, trous=[{"perso": "maman", "r": A(1.5, 6), "lumiere": True}])),
 P(2, "rue", cam([-0.2, 1.25, -2.8], [-0.5, 1.15, 0]), [pe("lou", [-0.5, 0], expr=A("surpris", "sourire"), regard=[0, 0])], B(1, 9, trous=[{"c": [0, -15], "r": 6, "lumiere": True}]), focus=2.8),
 # 3 « Autour de maman, la brume s'ouvre grand. Comme un soleil au milieu de la rue. »
 P(3, "rue", cam([1.5, 0.55, -3], [0.2, 1.4, -9]), [pe("maman", A([0.3, -12], [0.2, -7.5]), expr="sourire")], B(1, 9, trous=[{"perso": "maman", "r": 8, "lumiere": True}])),
 P(3, "rue", cam(A([3, 12, 1], [3, 13, 2]), [0, 0, -6]), [pe("maman", A([0.2, -7.5], [0, -5]), expr="sourire"), pe("lou", [-0.5, -1], expr="sourire")], B(3, 14, nappes=1.6, trous=[{"perso": "maman", "r": 8.5, "lumiere": True}]), focus=14, flou=.3),
 P(3, "rue", cam([0.1, 1.4, 2.4], [0.1, 1.2, -1.2]), [pe("lou", [-0.35, -1], expr="sourire", regard=[0.6, -0.3]), pe("maman", [0.55, -1.4], expr="sourire", bras=[38, 6], regard=[-0.6, 0.4])], B(1, 9, trous=[{"perso": "maman", "r": 7, "lumiere": True}])),
 # 4 « Autour d'Inès, ma meilleure amie, un peu moins. Mais c'est déjà beaucoup. »
 P(4, "cour", cam([CX + 0.6, 1.05, 0.5], [CX, 1.05, -6]), [pe("ines", A([CX, -10], [CX - 0.2, -4]), court=True, expr="sourire")], B(1, 8, trous=[{"perso": "ines", "r": A(2, 3.5), "lumiere": True}])),
 P(4, "cour", cam([CX - 0.1, 1.2, -0.4], [CX - 0.15, 1.1, -3]), [pe("lou", [CX - 0.6, -3], expr="sourire", regard=[0.7, 0]), pe("ines", [CX + 0.3, -3.2], expr="sourire", regard=[-0.7, 0], bras=[6, 40])], B(1, 8, trous=[{"perso": "ines", "r": 3.2, "lumiere": True}])),
 # 5 « Autour de papa… jamais. Pas une seule fois. »
 P(5, "rue", cam(A([0.2, 1.5, -1.2], [0.2, 1.5, -2.2]), [0.5, 1.45, -6]), [pe("papa", [0.5, -6], expr="triste")], B(0.3, 6, nappes=2)),
 P(5, "rue", cam([-0.4, 1.22, -2.7], [-0.5, 1.15, 0]), [pe("lou", [-0.5, 0], expr="triste", regard=[0, 0.4])], B(0.5, 6, nappes=1.6), focus=2.7),
 # 6 « Papa est parti l'hiver dernier. Depuis, il m'appelle le dimanche… s'il m'aimait vraiment, la brume s'ouvrirait. »
 P(6, "rue", cam([-1, 1.6, 7], [-3, 1.3, -2]), [pe("papa", A([-5, 1.6], [-2.2, -5]), vue="dos")], B(2, 16), ambiance="souvenir"),
 P(6, "chambre", cam([RX + 0.2, 1.15, 0.7], [RX + 0.45, 1.1, -1.6]), [pe("lou", [RX + 0.45, -1.6], expr="triste", telephone=True, bras=[6, -30], parle=False)], focus=2.3),
 P(6, "chambre", cam(A([RX - 0.2, 1.3, 0.9], [RX - 0.1, 1.3, 0.5]), [RX + 0.6, 1.4, -2.6]), [pe("lou", [RX + 0.55, -1.85], vue="dos")], focus=2.7),
 P(6, "chambre", cam([RX + 0.3, 1.2, 0.7], [RX + 0.3, 1.12, -1.2]), [pe("lou", [RX + 0.3, -1.2], expr="pleure")], focus=1.9),
 # 7 « Un samedi, je suis allé à la gare tout seul. La brume… plus mes chaussures. »
 P(7, "gare", cam(A([0.5, 1.5, -50], [0.5, 1.5, -54]), [0, 2.5, -85]), [pe("lou", A([0, -55], [0, -59]), vue="dos")], B(2, 28), focus=5),
 P(7, "gare", cam([2.2, 2.2, -66], [0, 2.2, -82]), [pe("lou", [0, -76])], B(2, 17), focus=10),
 P(7, "gare", cam([0.05, 1.35, -75.1], [0, 0.05, -76.1]), [pe("lou", [0, -76])], B(0.2, 1.9, brut=True, nappes=2.6), focus=1.5),
 # 8 « Et d'un coup… toute la rue s'est ouverte. Du bout de la gare jusqu'à moi… »
 P(8, "gare", cam([0.2, 1.25, -69.2], [0, 1.15, -72]), [pe("lou", [0, -72], expr="surpris", regard=[0, -0.2])], B(1, 6, couloir={"de": [0, -72], "a": [0, -18], "r": A(0.5, 3)}), focus=2.8),
 P(8, "gare", cam([0.5, 1.8, -74.5], [0, 1.4, -40]), [pe("lou", [0, -71], vue="dos")], B(1, 8, couloir={"de": [0, -72], "a": [0, -18], "r": A(1.5, 5)}), focus=3.6),
 P(8, "gare", cam(A([0.5, 13, -84], [0.5, 14, -82]), [0, 0, -52]), [pe("lou", [0, -71])], B(3, 14, nappes=1.6, couloir={"de": [0, -72], "a": [0, -18], "r": 5}), focus=30, flou=.3),
 P(8, "gare", cam([-0.8, 1.3, -73], [0, 1.3, -30]), [pe("lou", [0, -71], vue="dos")], B(1, 8, couloir={"de": [0, -72], "a": [0, -18], "r": 5}), focus=2.2),
 # 9 « Au bout, il y avait papa. Et il courait. »
 P(9, "rue", cam([0.4, 1.4, -66], [3, 1.4, -24], 14), [pe("papa", [3.6, -23.6], expr="emu")], B(1, 8, couloir={"de": [0, -72], "a": [0, -18], "r": 5}, trous=[{"perso": "papa", "r": 4, "lumiere": True}]), focus=42),
 P(9, "rue", cam([0.6, 1.15, -54], [1.2, 1.2, -40]), [pe("papa", A([2, -33], [1.1, -46]), court=True, expr="emu")], B(1, 8, couloir={"de": [0, -72], "a": [0, -18], "r": 5}, trous=[{"perso": "papa", "r": 4, "lumiere": True}])),
 # 10 « Il m'a dit qu'il venait tous les samedis… Il avait peur que je lui en veuille. »
 P(10, "gare", cam(A([0.8, 1.7, -67.5], [0.65, 1.7, -67.9]), [0, 1.2, -70.3]), [
    pe("papa", [0, -70.45], cle="papa_corps", calque="sans_bras", bas=0.3, expr="emu"),
    pe("lou", [0, -70.15], vue="dos"),
    pe("papa", [0, -70.45], cle="papa_bras", calque="bras", bas=0.3, devant=0.42, bras=[-21, -21])],
   B(1, 9, couloir={"de": [0, -72], "a": [0, -18], "r": 5}, trous=[{"c": [0, -70.3], "r": 5, "lumiere": True}]), focus=2.8),
 P(10, "gare", cam([0.25, 1.05, -67.9], [0, 0.9, -70.45]), [pe("papa", [0, -70.45], bas=0.5, expr="emu", parle=True)], B(1, 9, trous=[{"c": [0, -70.3], "r": 5, "lumiere": True}]), focus=2.6),
 P(10, "rue", cam([1.2, 1.6, -15.5], [5, 1.4, -21]), [pe("papa", [5.1, -20.4], expr="triste", regard=[-1, 0])], B(2, 16), ambiance="souvenir", focus=6.8),
 P(10, "gare", cam([0.2, 1.22, -72.7], [0, 1.12, -70.15]), [pe("lou", [0, -70.15], expr="emu")], B(1, 9, trous=[{"c": [0, -70.3], "r": 5, "lumiere": True}]), focus=2.6),
 # 11 « Ce jour-là, j'ai compris… Elle s'ouvre pour ceux qui osent venir vers toi. »
 P(11, "gare", cam(A([0.2, 1.6, -67], [0.2, 1.6, -63]), [-0.3, 1.3, -30]), [
    pe("lou", A([-0.5, -61], [-0.5, -56]), vue="dos", bras=[6, 26]), pe("papa", A([0.35, -61], [0.35, -56]), vue="dos", bras=[26, 6])],
   B(1, 10, trous=[{"perso": "lou", "r": 6.5, "lumiere": True}]), focus=6),
 P(11, "rue", cam(A([4, 12, -40], [4, 12.5, -42]), [0, 0, -53]), [
    pe("lou", A([-0.5, -56], [-0.5, -53.5]), bras=[6, 26]), pe("papa", A([0.35, -56], [0.35, -53.5]), bras=[26, 6])],
   B(3, 14, nappes=1.6, trous=[{"perso": "lou", "r": 7, "lumiere": True}]), focus=13, flou=.3),
 P(11, "rue", cam([-0.3, 1.25, -49.2], [-0.5, 1.15, -52]), [pe("lou", [-0.5, -52], expr="sourire", parle=True)], B(1, 9, trous=[{"perso": "lou", "r": 6, "lumiere": True}]), focus=2.8),
 P(11, "rue", cam([1, 1.5, -2], [2.3, 1.3, -12]), [pe("passant4", A([4.2, -17], [2.9, -11.8]), expr="sourire"), pe("mamie", [1.7, -10.6], expr=A("triste", "sourire"))], B(1, 9, trous=[{"perso": "passant4", "r": A(0.8, 4.5), "lumiere": True}]), focus=9),
 # 12 « Envoie cette vidéo à quelqu'un vers qui tu n'oses pas aller. »
 P(12, "rue", cam([-0.4, 1.28, 0.6], [-0.5, 1.22, -2.5]), [pe("lou", A([-0.5, -3.2], [-0.5, -1.9]), expr="sourire", parle=True)], B(1, 8, trous=[{"perso": "lou", "r": A(1, 5.5), "lumiere": True}])),
 P(12, "rue", cam(A([-0.5, 1.6, 0.8], [0, 8, 7]), [-0.5, 1, -1.9]), [pe("lou", [-0.5, -1.9], expr="sourire")], B(1, 10, trous=[{"perso": "lou", "r": 6, "lumiere": True}])),
]
plan = {"minutage": sys.argv[1], "hud": "BRUMEVILLE · <i>ÉPISODE 1</i>", "titre": {"texte": "Dans ma ville, la brume ne part jamais", "fin": 3.2}, "plans": plans}
json.dump(plan, open(__file__.replace(".py", ".json"), "w"), ensure_ascii=False, indent=1)
print(len(plans), "plans")
