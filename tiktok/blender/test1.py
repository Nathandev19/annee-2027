import sys, os, time, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bloc as B
B.reset(); B.rendu_reglages(720, 1280, 24)
B.rue()
lou = B.perso('lou', haut='#2f5d9e', bas='#2b2f3d', cheveux='#5a3420', echarpe='#f2b632', taille=0.78, expr='triste', coiffure='courte')
maman = B.perso('maman', haut='#c98b6b', bas='#3b3a48', cheveux='#3a2416', coiffure='chignon', expr='sourire')
B.place(lou, -0.45, 0, -25); B.place(maman, 0.75, 0.5, 20)
B.lumiere(sys.argv[-1] if sys.argv[-1] in ('jour','dore','couchant') else 'dore', azimut=int(os.environ.get('AZ', 35)))
B.camera((-0.9, -3.4, 1.15), (0.1, 0, 1.0), focale=40, ouverture=1.4)
B.appoint((-1.8, -3.0, 2.2), (0.1, 0, 1.0), 90)
bpy.context.scene.render.filepath = '/tmp/bl/test1_' + sys.argv[-1] + '.png'
t = time.time(); bpy.ops.render.render(write_still=True); print('temps', round(time.time() - t, 1))
