# Image de la miniature de l'ép. 8 « En vu » : une chaussure géante s'abat au-dessus d'un Lou minuscule qui hurle.
#   python3 ep8-miniature.py PLAN.json
#   puis : UNE=0 FRAC=0.5 NO_RT=1 SEUL_LIEU=place python3 ../roblox/episode.py PLAN.json ep8-minutage.json DOSSIER 1080 1920 24
#   puis : python3 ../roblox/miniature.py DOSSIER/controle_plan00.png SORTIE.jpg 8 "LAISSÉ EN VU ?|TU RÉTRÉCIS" "RÉTRÉCIS"
import os, sys, json, runpy
sortie = sys.argv[1]; ici = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['ep8-roblox.py', '/tmp/ep8-plan-complet.json']
g = runpy.run_path(os.path.join(ici, 'ep8-roblox.py')); Y = -34.0
cam = g['CKC']((0, (0.2, Y - 2.7, 0.46), (-0.02, Y + 0.6, 1.35)), (1, (0.2, Y - 2.7, 0.46), (-0.02, Y + 0.6, 1.35)), f=20)
persos = [g['lp'](g['E8'] * 1.7, pos=[0.06, Y - 1.25], cap=182, expr='beant', bras=g['OUVERTS'], tete=[8, 0, 0], cligne=False),
          g['tom'](pos=[0.42, Y + 0.9], cap=180, z=1.0, jambes={"Left Leg": [40, 0, 0], "Right Leg": [-14, 0, 0]}, expr='sourire')]
plan = g['P'](0, 2.0, g['PLACE'], g['J'], cam, persos, props=[g['FONT']], mini=0.1)
json.dump({"motsCles": [], "plans": [plan], "sons": [], "ambiances": [], "transitions": []}, open(sortie, 'w'), ensure_ascii=False)
