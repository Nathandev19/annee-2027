# Image de la miniature de l'ép. 5 « La lanterne rose » : Lou devant toute la cour, sa lanterne rose levée, les autres qui le montrent du doigt.
# Même grammaire que la miniature de l'ép. 4 : vue plongeante, groupe en bas, école en haut (assombrie sous le titre).
#   python3 ep5-miniature.py PLAN.json
#   puis : UNE=0 FRAC=0.5 NO_RT=1 SEUL_LIEU=place python3 ../roblox/episode.py PLAN.json ep5-minutage.json DOSSIER 1080 1920 24
#   puis : COULEUR_CLE=#ff6fae python3 ../roblox/miniature.py DOSSIER/controle_plan00.png SORTIE.jpg 5 "SA LANTERNE|EST DEVENUE|ROSE" "ROSE"
import os, sys, json, runpy

sortie = sys.argv[1]
ici = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['ep5-roblox.py', '/tmp/ep5-plan-complet.json']
g = runpy.run_path(os.path.join(ici, 'ep5-roblox.py'))
st, vers, C, PL, K, TIENT, POINTE, ROSE, coeurs, lucioles = (g[k] for k in ('st', 'vers', 'C', 'PL', 'K', 'TIENT', 'POINTE', 'ROSE', 'coeurs', 'lucioles'))

LOU = (0.0, -8.8)
cam = C((0.0, -12.6, 10.5), (0.0, -5.0, 2.0), f=28, fs=0)
# la cour derrière lui : trois rangs serrés (le cadre est étroit), tous tournés vers Lou
rangs = [(-7.4, (-0.95, 0.95)), (-6.3, (-1.35, -0.1, 1.3)), (-5.2, (-1.75, -0.65, 0.5, 1.6))]
noms = ['tom', 'lea', 'nora', 'theo', 'dex', 'remy', 'ben', 'malo', 'zoe5']
exprs = ['rire', 'malicieux', 'surpris', 'rire', 'emerveille', 'malicieux', 'rire', 'surpris', 'timide']
persos = [g['lou'](pos=st(*LOU), cap=180, sans_cartable=True, expr='gene', bras={"Left Arm": [150, 0, 6], "Right Arm": [18, 0, -6]}, tete=[-4, 0, -8],
                   lanterne=3.2, lanterne_couleur=ROSE, lanterne_lum=2.6)]
k = 0
for y, xs in rangs:
    for x in xs:
        n = noms[k]; extra = dict(sans_echarpe=True) if n == 'zoe5' else {}
        bras = POINTE if k % 2 == 0 else TIENT
        persos.append(g[n](pos=st(x, y), cap=vers((x, y), LOU), expr=exprs[k], lanterne=1.2, bras=dict(TIENT, **bras), **extra)); k += 1
plan = PL(0, (0.0, 2.0), g['J'], g['S'], cam, persos,
          props=[coeurs('lou', 0.0, n=7), lucioles(0.0, -7.0, dims=(22.0, 18.0, 10.0), n=40)], grande=2.4, grande_lum=120)
json.dump({"motsCles": [], "plans": [plan], "sons": [], "ambiances": [], "transitions": []}, open(sortie, 'w'), ensure_ascii=False, indent=0)
print('miniature :', len(persos), 'persos')
