# Extrait test (début de l'ép. 3) dans le style « Dans cette ville » : persos en blocs, Blender Cycles.
# python3 test-clip.py -- PLAN DOSSIER   (PLAN = 0, 1, 2 : rend les images de ce plan dans DOSSIER)
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bloc as B
plan, dossier = int(sys.argv[-2]), sys.argv[-1]
FPS = 24
# plans : (début s, fin s)
PLANS = [(0.0, 2.45), (2.45, 4.89), (4.89, 8.9)]
a, b = PLANS[plan]; f0, f1 = round(a * FPS) + 1, round(b * FPS)
B.reset(); B.rendu_reglages(720, 1280, 16); sc = bpy.context.scene; sc.render.fps = FPS
sc.frame_start, sc.frame_end = f0, f1
B.rue()
B.lumiere('dore', azimut=8)

def parle(P, fa, fb, e_bouche='parle', e_repos='neutre'):
    for f in range(fa, fb, 4): B.expression(P, e_bouche if (f // 4) % 2 == 0 else e_repos, f)
    B.expression(P, e_repos, fb)

def respire(P, fa, fb):
    t = P['torse']
    for f in range(fa, fb + 1, 24):
        t.rotation_euler.x = 0.015 if (f // 24) % 2 else -0.01; t.keyframe_insert('rotation_euler', frame=f)

if plan == 0:   # gros plan Lou, triste, lent travelling avant
    lou = B.perso('lou', haut='#2f5d9e', bas='#2b2f3d', cheveux='#5a3420', echarpe='#f2b632', taille=0.78, expr='triste', exprs=('triste', 'pleure'))
    B.place(lou, 0, 0, -12); respire(lou, f0, f1)
    cam, cible = B.camera((-0.25, -1.6, 1.22), (0, 0, 1.08), focale=50, ouverture=1.4)
    cam.keyframe_insert('location', frame=f0); cam.location = (-0.2, -1.25, 1.2); cam.keyframe_insert('location', frame=f1)
    lou['tete'].rotation_euler.x = 0.06; lou['tete'].keyframe_insert('rotation_euler', frame=f0); lou['tete'].rotation_euler.x = -0.02; lou['tete'].keyframe_insert('rotation_euler', frame=f1)
    B.appoint((-1.2, -2.0, 1.8), (0, 0, 1.1), 70)
elif plan == 1:  # par-dessus l'épaule de Lou : maman à 3 m, de dos à lui
    lou = B.perso('lou', haut='#2f5d9e', bas='#2b2f3d', cheveux='#5a3420', echarpe='#f2b632', taille=0.78, expr='triste')
    maman = B.perso('maman', haut='#c98b6b', bas='#3b3a48', cheveux='#3a2416', coiffure='chignon', expr='triste')
    B.place(lou, 0.05, 0, 0); B.place(maman, -0.25, -3.1, 170); respire(maman, f0, f1)
    cam, cible = B.camera((0.75, 1.7, 1.45), (-0.3, -3.1, 1.15), focale=40, ouverture=2.0, mise_au_point=5.0)
    cam.keyframe_insert('location', frame=f0); cam.location = (0.7, 1.45, 1.42); cam.keyframe_insert('location', frame=f1)
    B.appoint((1.5, -1.0, 2.5), (-0.2, -3.1, 1.3), 60)
else:            # deux passants qui se disputent, plan large puis rapproché
    p1 = B.perso('p1', haut='#8e3b3b', bas='#30343f', cheveux='#1e1a18', coiffure='courte', expr='colere', exprs=('colere', 'parle'))
    p2 = B.perso('p2', haut='#3e7a5a', bas='#2b2b33', cheveux='#b5843f', coiffure='longue', expr='colere', exprs=('colere', 'parle', 'triste'))
    B.place(p1, -0.7, -1.0, 55); B.place(p2, 0.7, -1.0, -55); respire(p1, f0, f1); respire(p2, f0, f1)
    m = round((f0 + f1) / 2)
    parle(p1, f0, m, 'parle', 'colere'); parle(p2, m, f1 - 12, 'parle', 'colere'); B.expression(p2, 'triste', f1 - 12)
    for P, s in ((p1, 1), (p2, -1)):
        br = P['bras']['d' if s > 0 else 'g']; br.rotation_euler.x = -0.55; br.keyframe_insert('rotation_euler', frame=f0 + 6)
    cam, cible = B.camera((0.2, -6.2, 1.5), (0, -1.0, 1.25), focale=35, ouverture=2.2)
    cam.keyframe_insert('location', frame=f0); cam.location = (0.15, -3.8, 1.35); cam.keyframe_insert('location', frame=f1)
    B.appoint((-1.5, -4.5, 2.5), (0, -1, 1.3), 90)

os.makedirs(dossier, exist_ok=True)
sc.render.filepath = os.path.join(dossier, '#####'); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
if os.environ.get('UNE'):
    sc.frame_set(round((f0 + f1) / 2)); sc.render.filepath = os.path.join(dossier, f'essai{plan}.jpg'); bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(animation=True)
print('ok plan', plan, f0, f1)
