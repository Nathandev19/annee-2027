# Image test « la porte qui s'ouvre pas » : Lou devant une boutique à store rouge, échelle, lanterne.
#   python3 scene_porte.py SORTIE.png [largeur] [hauteur] [EEVEE|CYCLES] [echantillons] [look]
import sys, os, math, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import importer as R, paris as P, look as K
from paris import M

out = sys.argv[1]
l, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (540, 960)
moteur = sys.argv[4] if len(sys.argv) > 4 else 'EEVEE'
ech = int(sys.argv[5]) if len(sys.argv) > 5 else 24
lk = sys.argv[6] if len(sys.argv) > 6 else 'doux'

bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable('cycles')
K.rendu(moteur, l, h, ech, final=True)
K.monde(lk)

rnd = random.Random(3)
P.sol(longueur=140 * M, y0=16 * M)
# façade principale centrée, les voisines à gauche et à droite, le tout face à la caméra (devant = -Y)
affiche = P.affiche_texte('a_louer', [('À', 150, '#c0392b'), ('LOUER', 110, '#1b1b1b'), ('ne s\'ouvre pas', 34, '#5b5b5b')])
ens = P.affiche_texte('ens_boul', [('BOULANGERIE', 90, '#8a2b24')], taille=(2800, 180), fond='#ece3d0')  # même rapport que le bandeau (sinon texte étiré)
y_f = 2.0 * M
F0 = P.facade('f0', 0, y_f, 11 * M, etages=4, couleur='#ecdcb6', boutique=True, store=('#c0392b', '#f3ece0'), enseigne=ens, porte_affiche=affiche, rnd=random.Random(11), mur='enduit', pots=False)
F1 = P.facade('f1', -11.1 * M - 4.5 * M, y_f, 9 * M, etages=5, couleur='#7fb7b0', boutique=True, store=('#2e6f8e', '#f3ece0'), rnd=random.Random(5))
F2 = P.facade('f2', 11.1 * M + 4.5 * M, y_f, 9 * M, etages=3, couleur='#c96d5b', boutique=False, rnd=random.Random(9), tourelle=True)
# accessoires devant la boutique
dx_porte = 0.0
P.echelle('ech', dx_porte + 1.15 * M, y_f - 0.85 * M, cap=0, incl=-12, h=4.6 * M)
P.lampadaire('lamp', dx_porte + 2.4 * M, y_f - 0.6 * M)
P.velo('velo', -5.5 * M, y_f - 1.3 * M, cap=96)
P.table_cafe('tab', -3.6 * M, y_f - 3.0 * M)
P.guirlande('guir', y_f - 6 * M, -12 * M, 12 * M, 9.5 * M)
for i, (x, y) in enumerate(((-9 * M, y_f - 0.8 * M), (7.5 * M, y_f - 0.7 * M))):
    P.jardiniere(f'jard{i}', None, x, y, 0.15 * M, 1.4 * M, rnd)
# Lou : avatar enfant, cheveux de « red » sans le bonnet, visage inquiet
vis = os.path.join(R.ICI, 'visages', 'inquiet.png')
lou = R.importer('red', 'lou', visage=vis, sans=('Red Bear Beanie',)); R.veste(lou); R.echarpe(lou)
R.poser(lou, dx_porte - 0.6 * M, y_f - 2.6 * M, 180)  # un peu à gauche : l'affiche reste lisible à droite de sa tête
R.articuler(lou, 'Head', y=-8)
# caméra : plan moyen à hauteur d'yeux, légère contre-plongée, flou d'arrière-plan
cx, cy = dx_porte - 0.2 * M, y_f - 2.6 * M
if os.environ.get('DEBUG') == '2':
    cam, cible = K.camera((cx, cy - 3.5 * M, 1.5 * M), (dx_porte, y_f, 1.6 * M), focale=35, fstop=0); lou['root'].hide_render = True
    for o in lou['col'].objects: o.hide_render = True
elif os.environ.get('DEBUG'):
    cam, cible = K.camera((2 * M, y_f - 26 * M, 6 * M), (0, y_f, 7 * M), focale=28, fstop=0)
else:
    cam, cible = K.camera((cx, cy - 6.6 * M, 3.3), (cx, cy, 5.3), focale=40, fstop=1.4)
K.appoint((cx - 2.5 * M, cy - 4.5 * M, 7), (cx, cy, 4), energie=350, taille=5.0)
K.compositeur(lk)
bpy.context.scene.render.filepath = out
t = time.time(); bpy.ops.render.render(write_still=True); print('rendu', round(time.time() - t, 1), 's')
