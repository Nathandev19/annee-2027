# Image test du décor héros « place de l'école » (style jouet) : Malo devant l'entrée de l'école.
#   python3 scene_ecole.py SORTIE.png [largeur] [hauteur] [EEVEE|CYCLES] [echantillons] [look] [vue]
import sys, os, math, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import importer as R, paris as P, look as K, jouet as J, lieux as X
from paris import M

out = sys.argv[1]
l, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (540, 960)
moteur = sys.argv[4] if len(sys.argv) > 4 else 'EEVEE'
ech = int(sys.argv[5]) if len(sys.argv) > 5 else 24
lk = sys.argv[6] if len(sys.argv) > 6 else 'dore'
vue = sys.argv[7] if len(sys.argv) > 7 else 'moyen'

bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable('cycles')
K.rendu(moteur, l, h, ech, final=True)
K.monde(lk)
t0 = time.time()
X.place_ecole(fond=not os.environ.get('SANS_FOND'))
print('décor', round(time.time() - t0, 1), 's')
vis = os.path.join(R.ICI, 'visages', os.environ.get('EXPR', 'triste') + '.png')
malo = R.importer('jax', 'malo', visage=vis)
R.veste(malo, P.hexc('#2f5391')); R.pantalon(malo, P.hexc('#3b3f4a')); R.mains(malo); R.chaussures(malo, P.hexc('#4a2a1c'))
lan = X.lanterne_main(malo, 'malo_lant', float(os.environ.get('LANT', '0')), 1.2)
mx, my = -0.9 * M, -2.6 * M
R.poser(malo, mx, my, 205)
pen = float(os.environ.get('PENCHE', '6'))
R.pencher(malo, pen); R.articuler(malo, 'Left Leg', x=pen); R.articuler(malo, 'Right Leg', x=pen)
R.articuler(malo, 'Head', x=float(os.environ.get('TETE', '10')), z=-8)
R.articuler(malo, 'Left Arm', x=-18, z=-6)
if os.environ.get('LOU'):
    lou = R.importer('red', 'lou', visage=os.path.join(R.ICI, 'visages', os.environ.get('EXPR2', 'pensif') + '.png'), sans=('Red Bear Beanie',))
    R.veste(lou, P.hexc('#b3271f')); R.pantalon(lou, P.hexc('#2d3f63')); R.echarpe(lou); R.mains(lou); R.chaussures(lou, P.hexc('#f1ede4'), P.hexc('#c9c2b4'))
    lanl = X.lanterne_main(lou, 'lou_lant', 1.0, 1.2)
    R.poser(lou, mx + 1.25 * M, my - 0.5 * M, 150); R.articuler(lou, 'Left Arm', x=-25, z=-8); R.articuler(lou, 'Head', z=18)
cams = {
    'moyen': ((mx - 0.5 * M, my - 3.0 * M, 2.3), (mx + 0.1 * M, my, 3.3), 26, 2.2),
    'gros': ((mx - 0.25 * M, my - 2.0 * M, 4.3), (mx + 0.03 * M, my, 4.95), 38, 1.6),
    'deux': ((mx + 0.2 * M, my - 3.6 * M, 2.2), (mx + 0.6 * M, my, 3.3), 26, 2.8),
    'large': ((3.5 * M, -13 * M, 1.6), (-0.5 * M, 0, 7.0), 24, 0),
    'bas': ((mx + 1.6 * M, my - 2.2 * M, 0.9), (mx, my, 3.4), 22, 2.8),
    'haut': ((0, -14 * M, 14 * M), (0, -2 * M, 2), 28, 0),
    'revers': ((0.6 * M, 0.2 * M, 3.2), (-1.5 * M, -12 * M, 4.0), 24, 0),
    'cote': ((-9 * M, -2.2 * M, 2.4), (6 * M, -1.0 * M, 5.0), 28, 0),
    'place': ((6.5 * M, -17 * M, 2.0), (-1.0 * M, 0, 8.0), 20, 0),
}
cam, cible = K.camera(*cams['moyen'][:2], focale=26, fstop=2.2)
K.compositeur(lk)
for v in vue.split(','):
    pos, vise, foc, fs = cams[v]
    cam.location = pos; cible.location = vise; cam.data.lens = foc; cam.data.dof.use_dof = fs > 0; cam.data.dof.aperture_fstop = max(0.1, fs)
    bpy.context.scene.render.filepath = out.replace('.png', f'_{v}.png') if ',' in vue else out
    t = time.time(); bpy.ops.render.render(write_still=True); print('rendu', v, round(time.time() - t, 1), 's', flush=True)
