# Image de la miniature de l'ép. 9 « Sur ton front » : tout le monde montre du doigt le papier de Lou, qui louche dessus sans pouvoir le lire.
#   python3 ep9-miniature.py PLAN.json
#   puis : UNE=0 FRAC=0.5 NO_RT=1 SEUL_LIEU=place python3 ../roblox/episode.py PLAN.json ep9-minutage.json DOSSIER 1080 1920 24
#   puis : python3 ../roblox/miniature.py DOSSIER/controle_plan00.png SORTIE.jpg 9 "TOUT LE MONDE|PEUT LE LIRE.|SAUF TOI." "SAUF,TOI"
import os, sys, json, runpy
sortie = sys.argv[1]; ici = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['ep9-roblox.py', '/tmp/ep9-plan-complet.json']
g = runpy.run_path(os.path.join(ici, 'ep9-roblox.py')); st = g['st']; C = g['C']
cam = C((0.12, -50.9, 4.7), (0.0, -46.0, 5.9), (0.12, -50.9, 4.7), (0.0, -46.0, 5.9), f=26)
persos = [g['lou'](pos=st(0.0, -46.8), cap=180, expr='surpris-h', tete=[10, 0, 0], cligne=False, bras={"Left Arm": [40, 0, 44], "Right Arm": [40, 0, -44]}),
          g['dex'](pos=st(-1.0, -45.7), cap=-150, expr='rire', cligne=False, bras={"Left Arm": [92, 0, -20]}),
          g['ben'](pos=st(1.0, -45.7), cap=150, front=g['BONJ'], expr='rire', cligne=False, bras={"Right Arm": [92, 0, 20]})]
plan = g['P'](0, 2.0, g['PLACE'], g['J'], cam, persos)
json.dump({"motsCles": [], "plans": [plan], "sons": [], "ambiances": [], "transitions": []}, open(sortie, 'w'), ensure_ascii=False)
