import sys, os, time, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bloc as B
B.reset(); B.rendu_reglages(720, 1280, int(os.environ.get('ECH', 12)))
sc = bpy.context.scene
try: sc.cycles.adaptive_threshold = 0.03
except Exception: pass
B.rue(); B.habiller_rue()
B.lumiere('dore', azimut=8)
lou = B.perso('lou', haut='#2f5d9e', bas='#2b2f3d', cheveux='#5a3420', echarpe='#f2b632', taille=0.78, expr=os.environ.get('EX', 'triste'), coiffure='meches')
maman = B.perso('maman', haut='#c98b6b', bas='#3b3a48', cheveux='#3a2416', coiffure='chignon', expr='sourire')
p = B.perso('p', haut='#8e3b3b', cheveux='#1e1a18', coiffure='boucles', expr='surpris')
B.place(lou, -0.45, 0, -25); B.place(maman, 0.75, 0.5, 20); B.place(p, 1.9, -2.5, -30)
B.figurants(8, zone=((-2.6, 2.6), (-30, -6)))
v = os.environ.get('VUE', 'a')
if v == 'a': B.camera((-0.9, -3.4, 1.15), (0.1, 0, 1.0), focale=40, ouverture=1.6); B.appoint((-1.8, -3.0, 2.2), (0.1, 0, 1.0), 90)
else: B.camera((2.5, -14, 6.5), (0, -4, 0.8), focale=28, ouverture=5.6); B.appoint((0, -8, 4), (0, -2, 1), 200, 5)
B.atmosphere()
sc.render.filepath = f'/tmp/bl/test2_{v}.png'
t = time.time(); bpy.ops.render.render(write_still=True); print('temps', round(time.time() - t, 1))
