# Image de la miniature de l'ép. 6 « Le caillou » : Lou devant toute la cour, sa chaussure énorme où le caillou déborde, tous les regards sur son pied.
# Même grammaire que les miniatures précédentes : vue plongeante, groupe en bas, école en haut (assombrie sous le titre).
#   python3 ep6-miniature.py PLAN.json
#   puis : UNE=0 FRAC=0.5 NO_RT=1 SEUL_LIEU=place python3 ../roblox/episode.py PLAN.json ep6-minutage.json DOSSIER 1080 1920 24
#   puis : python3 ../roblox/miniature.py DOSSIER/controle_plan00.png SORTIE.jpg 6 "UN CAILLOU|POUSSE DANS|SA CHAUSSURE" "CAILLOU"
import os, sys, json, runpy

sortie = sys.argv[1]
ici = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['ep6-roblox.py', '/tmp/ep6-plan-complet.json']
g = runpy.run_path(os.path.join(ici, 'ep6-roblox.py'))
st, vers, C, P, POINTE = (g[k] for k in ('st', 'vers', 'C', 'P', 'POINTE'))

LOU = (-0.25, -8.9)
cam = C((0.0, -13.4, 9.6), (0.0, -5.6, 2.0), f=28, fs=0)
rangs = [(-7.3, (-1.45, 1.35)), (-6.2, (-1.0, 0.25, 1.75)), (-5.1, (-1.75, -0.55, 0.75, 1.9))]
noms = ['tom', 'lea', 'malo', 'ben', 'dex', 'remy', 'lea', 'ben', 'dex']
exprs = ['inquiet', 'surpris', 'choc', 'surpris', 'emerveille', 'choc', 'malicieux', 'rire', 'surpris']
persos, props, k = [g['lou'](pos=st(*LOU), cap=180, sans_cartable=True, expr='choc', grosses={"Right Leg": 1.0, "Left Leg": 2.15}, bosse=1.0, bras={"Left Arm": [30, 0, 40], "Right Arm": [30, 0, -40]}, tete=[-2, 0, -8])], [], 0
for y, xs in rangs:
    for x in xs:
        if k < 6: persos.append(g[noms[k]](pos=st(x, y), cap=vers((x, y), LOU), expr=exprs[k], tete=[-14, 0, 0], **(dict(bras=POINTE) if k in (1, 3) else {})))
        else: props += g['clones']([(noms[k], x, y, vers((x, y), LOU))])
        k += 1
plan = P(0, 2.0, g['J'], g['S'], cam, persos, props=props)
json.dump({"motsCles": [], "plans": [plan], "sons": [], "ambiances": [], "transitions": []}, open(sortie, 'w'), ensure_ascii=False, indent=0)
print('miniature :', len(persos), 'persos')
