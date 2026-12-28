# Image test de la chambre sous les toits (nuit) : Lou dans son lit.
#   python3 scene_grenier.py SORTIE.png [largeur] [hauteur] [EEVEE|CYCLES] [echantillons] [vues séparées par des virgules]
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import importer as R, paris as P, look as K, lieux as X
from paris import M

out = sys.argv[1]
l, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (540, 960)
moteur = sys.argv[4] if len(sys.argv) > 4 else 'EEVEE'
ech = int(sys.argv[5]) if len(sys.argv) > 5 else 16
vue = sys.argv[6] if len(sys.argv) > 6 else 'large'
lk = 'grenier'
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable('cycles')
K.rendu(moteur, l, h, ech, final=True); K.monde(lk)
t0 = time.time(); X.grenier(); print('décor', round(time.time() - t0, 1), 's')
lou = R.importer('red', 'lou', visage=os.path.join(R.ICI, 'visages', os.environ.get('EXPR', 'pensif') + '.png'), sans=('Red Bear Beanie',))
R.veste(lou, P.hexc('#a9c3e6'), capuche=False, poche=False, bandes=False, boutons=True, col=P.hexc('#f1ede4')); R.mains(lou)
bx, fy = -1.55 * M, 0.5 * M
R.poser(lou, bx, fy, 180); lou['root'].rotation_euler = (math.radians(90), 0, math.radians(180)); lou['root'].location = (bx, fy, float(os.environ.get('COUCHE', '2.9')))
R.articuler(lou, 'Head', z=float(os.environ.get('TETE', '0')))
R.articuler(lou, 'Left Arm', x=-24, z=-4); R.articuler(lou, 'Right Arm', x=-24, z=4)
tete = (bx, fy + 4.9, 3.6)
cams = {
    'large': ((0.9 * M, -1.7 * M, 1.45 * M), (-0.9 * M, 1.7 * M, 0.9 * M), 24, 0),
    'visage': ((bx + 0.35 * M, tete[1] - 0.75 * M, tete[2] + 0.95 * M), (bx, tete[1] - 0.1, tete[2]), 30, 2.4),
    'chevet': ((bx + 1.35 * M, tete[1] - 0.95 * M, tete[2] + 0.45 * M), (bx - 0.1 * M, tete[1] - 0.1 * M, tete[2] - 0.1), 32, 2.4),
    'fenetre': ((-0.6 * M, -1.6 * M, 0.5 * M), (0.6 * M, 2.4 * M, 1.7 * M), 26, 0),
}
cam, cible = K.camera(*cams['large'][:2], focale=22, fstop=0)
K.compositeur(lk)
for v in vue.split(','):
    pos, vise, foc, fs = cams[v]
    cam.location = pos; cible.location = vise; cam.data.lens = foc; cam.data.dof.use_dof = fs > 0; cam.data.dof.aperture_fstop = max(0.1, fs)
    bpy.context.scene.render.filepath = out.replace('.png', f'_{v}.png') if ',' in vue else out
    t = time.time(); bpy.ops.render.render(write_still=True); print('rendu', v, round(time.time() - t, 1), 's', flush=True)
