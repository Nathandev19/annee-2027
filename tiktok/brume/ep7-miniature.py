# Image de la miniature de l'ép. 7 « Cent douze jours » : Tom changé en statue, bouche grande ouverte, bras en croix, pigeons dessus, toute la cour autour.
# Même grammaire que les miniatures précédentes : vue plongeante, groupe en bas, école en haut (assombrie sous le titre).
#   python3 ep7-miniature.py PLAN.json
#   puis : UNE=0 FRAC=0.5 NO_RT=1 SEUL_LIEU=place python3 ../roblox/episode.py PLAN.json ep7-minutage.json DOSSIER 1080 1920 24
#   puis : python3 ../roblox/miniature.py DOSSIER/controle_plan00.png SORTIE.jpg 7 "EN RETARD ?|TU DEVIENS|UNE STATUE" "STATUE"
import os, sys, json, runpy

sortie = sys.argv[1]
ici = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['ep7-roblox.py', '/tmp/ep7-plan-complet.json']
g = runpy.run_path(os.path.join(ici, 'ep7-roblox.py'))
st, vers, C, P, POINTE, M, pig = (g[k] for k in ('st', 'vers', 'C', 'P', 'POINTE', 'M', 'pig'))

TOM = (0.0, -9.0)
cam = C((0.0, -14.0, 8.8), (0.0, -5.8, 4.4), f=27, fs=0)
rangs = [(-7.4, (-1.15, 1.15)), (-6.2, (-1.7, -0.5, 0.55, 1.75)), (-5.0, (-1.2, 0.0, 1.25))]
noms = ['lou_ch', 'zoe', 'lea', 'malo', 'ben', 'dex', 'remy', 'lea', 'ben']
exprs = ['malicieux', 'surpris', 'choc', 'rire', 'surpris', 'choc', 'emerveille', 'surpris', 'rire']
persos, props, k = [g['tom'](pos=st(*TOM), cap=180, fige=True, expr='beant', bras=g['OUVERTS'], cligne=False)], [], 0
for y, xs in rangs:
    for x in xs:
        if k < 7: persos.append(g[noms[k]](pos=st(x, y), cap=vers((x, y), TOM), expr=exprs[k], tete=[-8, 0, 0], **(dict(bras=POINTE) if k in (0, 3) else {})))
        else: props += g['clones']([(noms[k], x, y, vers((x, y), TOM))])
        k += 1
X, Y = TOM[0] * M, TOM[1] * M
props += [pig(X, Y, 6.1, 160, 1.1), pig(X - 2.1, Y - 0.2, 4.45, 210, 1.1), pig(X + 2.1, Y - 0.2, 4.45, 150, 1.1), pig(X - 2.6, Y - 3.0, 0.24, 40, 1.15)]
plan = P(0, 2.0, g['PLACE'], g['J'], cam, persos, props=props)
json.dump({"motsCles": [], "plans": [plan], "sons": [], "ambiances": [], "transitions": []}, open(sortie, 'w'), ensure_ascii=False, indent=0)
print('miniature :', len(persos), 'persos')
