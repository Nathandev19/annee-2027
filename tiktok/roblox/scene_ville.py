# Vue large de la rue (comme la référence « ville ») : deux rangées de façades, tourelle, guirlandes, vélo, passants.
#   python3 scene_ville.py SORTIE.png [l] [h] [EEVEE|CYCLES] [ech] [look]
import sys, os, math, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import importer as R, paris as P, look as K
from paris import M

out = sys.argv[1]
l, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (540, 960)
moteur = sys.argv[4] if len(sys.argv) > 4 else 'EEVEE'
ech = int(sys.argv[5]) if len(sys.argv) > 5 else 24
lk = sys.argv[6] if len(sys.argv) > 6 else 'dore'

bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable('cycles')
K.rendu(moteur, l, h, ech, final=True)
K.monde(lk)
rnd = random.Random(4)
largeur = 8 * M
P.sol(longueur=160 * M, y0=20 * M, largeur=largeur)
facs = P.rue(rnd, n=7, y0=3 * M, largeur=largeur)  # rien de la façade à côté de la caméra (sinon enseigne floue plein cadre)
# immeuble qui ferme le fond de la rue (avec tourelle), face à la caméra
# tour-horloge au centre du bout de la rue (monument), encadrée de deux immeubles
P.facade('fond', 6.2 * M, -52 * M, 12 * M, etages=6, couleur='#e2a165', cap=180, rnd=random.Random(21), boutique=True, store=('#2e6f8e', '#f3ece0'), tourelle=True, horloge=True)
P.facade('fond2', -7 * M, -52 * M, 12 * M, etages=4, couleur='#9ec5de', cap=180, rnd=random.Random(22), boutique=False)
P.facade('fond3', 18.5 * M, -52 * M, 10 * M, etages=3, couleur='#d98a70', cap=180, rnd=random.Random(23), boutique=False)
# guirlandes en travers de la rue, lampadaires, vélos, tables
for i in range(6):
    y = 8 * M - i * 9 * M
    P.guirlande(f'guir{i}', y, -(largeur / 2 + 1.8 * M), largeur / 2 + 1.8 * M, (6.8 + (i % 2) * 0.8) * M, n=22, rnd=rnd)
for i in range(5):
    y = -4 * M - i * 11 * M
    P.lampadaire(f'lampg{i}', -(largeur / 2 + 0.6 * M), y); P.lampadaire(f'lampd{i}', largeur / 2 + 0.6 * M, y - 5 * M)
P.velo('velo2', largeur / 2 + 0.3 * M, -16 * M, cap=-95, couleur='#2f7fc1')
P.table_cafe('tab1', largeur / 2 + 0.9 * M, -9 * M); P.table_cafe('tab2', largeur / 2 + 0.9 * M, -11 * M)
for i, (x, y) in enumerate(((-(largeur / 2 + 1.2 * M), -6 * M), (largeur / 2 + 1.2 * M, -22 * M), (-(largeur / 2 + 1.2 * M), -30 * M))):
    P.jardiniere(f'jard{i}', None, x, y, 0.15 * M, 1.4 * M, rnd)
P.velo('velo_av', 0.5 * M, 2.3 * M, cap=75, couleur='#c9a24a')  # premier plan flou, bas droite
# passants
figs = [('mia', 'sourire', (-1.5 * M, -10 * M, 160)), ('kai', 'neutre', (2.2 * M, -14 * M, 20)), ('nora', 'sourire', (3.0 * M, -14.6 * M, 10)),
        ('dad', 'neutre', (-2.8 * M, -24 * M, 175)), ('theo', 'joie', (0.8 * M, -32 * M, 0)), ('mom', 'parle', (1.6 * M, -6 * M, 200)),
        ('gary', 'neutre', (-3.4 * M, -4 * M, 120)), ('zoe', 'joie', (3.2 * M, -3 * M, 220)), ('teacher', 'pensif', (-1.0 * M, -40 * M, 170)), ('milo', 'sourire', (2.5 * M, -26 * M, 30))]
for n, e, (x, y, cap) in figs:
    Pp = R.importer(n, 'fig_' + n, visage=os.path.join(R.ICI, 'visages', e + '.png'))
    R.poser(Pp, x, y, cap)
# Lou de dos au premier plan, qui regarde la rue
lou = R.importer('red', 'lou', visage=os.path.join(R.ICI, 'visages', 'neutre.png'), sans=('Red Bear Beanie',)); R.veste(lou); R.echarpe(lou)
R.poser(lou, 0.6 * M, -1.6 * M, 180)
# caméra basse, vers le fond de la rue, comme la référence
if os.environ.get('DEBUG'):
    cam, cible = K.camera((0, 30 * M, 12 * M), (0, -20 * M, 6 * M), focale=28, fstop=0)
else:
    cam, cible = K.camera((-0.9 * M, 5.5 * M, 0.55 * M), (0.5 * M, -16 * M, 5.6 * M), focale=23, fstop=1.1)
K.compositeur(lk)
bpy.context.scene.render.filepath = out
t = time.time(); bpy.ops.render.render(write_still=True); print('rendu', round(time.time() - t, 1), 's')
