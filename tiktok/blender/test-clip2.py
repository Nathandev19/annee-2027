# Extrait test v2 (début de l'ép. 3), grammaire des comptes « Dans cette ville » :
# très gros plan, plongée large avec figurants, amorce épaule, contre-plongée, gros plan + mur de brume.
# python3 test-clip2.py -- PLAN DOSSIER      (UNE=1 : une seule image au milieu du plan)
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bloc as B
plan, dossier = int(sys.argv[-2]), sys.argv[-1]
FPS = 24
PLANS = [(0.0, 1.6), (1.6, 3.2), (3.2, 4.89), (4.89, 6.9), (6.9, 8.9)]
a, b = PLANS[plan]; f0, f1 = round(a * FPS) + 1, round(b * FPS)
B.reset(); B.rendu_reglages(720, 1280, 12); sc = bpy.context.scene; sc.render.fps = FPS
try: sc.cycles.adaptive_threshold = 0.03
except Exception: pass
sc.frame_start, sc.frame_end = f0, f1
B.rue(longueur=100, debut=50); B.habiller_rue(debut=50, longueur=100); B.lumiere('dore', force=5.0, azimut=8); sc['saturation'] = 1.3; sc.view_settings.exposure = -0.2; B.atmosphere(brume=0.15, couleur=(1.0, 0.7, 0.55), fin=90)

LOU = dict(haut='#2f5d9e', bas='#2b2f3d', cheveux='#5a3420', echarpe='#f2b632', taille=0.78, coiffure='sculpte')
MAMAN = dict(haut='#8e3b8c', bas='#3b3a48', cheveux='#3a2416', coiffure='chignon')

def parle(P, fa, fb, bouche='parle', repos='neutre'):
    for f in range(fa, fb, 4): B.expression(P, bouche if (f // 4) % 2 == 0 else repos, f)
    B.expression(P, repos, fb)

def cligne(P, fa, fb, e, tous=60):
    f = fa + 10
    while f < fb - 4: B.expression(P, 'yeux_fermes', f); B.expression(P, e, f + 3); f += tous

def respire(P, fa, fb):
    t = P['torse']
    for f in range(fa, fb + 1, 24): t.rotation_euler.x = 0.012 if (f // 24) % 2 else -0.008; t.keyframe_insert('rotation_euler', frame=f)

def bouge_cam(cam, p0, p1):
    cam.location = p0; cam.keyframe_insert('location', frame=f0); cam.location = p1; cam.keyframe_insert('location', frame=f1)

def figs(n, zone, graine, marchent=True):
    L = B.figurants(n, zone=zone, graine=graine)
    if marchent:
        for P in L: B.faire_marcher(P, f0 - 30, f1 + 30)
    return L

if plan == 0:   # très gros plan Lou
    lou = B.perso('lou', expr='triste', exprs=('triste', 'yeux_fermes'), **LOU); B.place(lou, 0, 0, -8); respire(lou, f0, f1); cligne(lou, f0, f1, 'triste', 30)
    cam, _ = B.camera((-0.14, -1.45, 1.1), (0, 0, 1.06), focale=55, ouverture=1.4); bouge_cam(cam, (-0.14, -1.45, 1.1), (-0.1, -1.25, 1.09))
    B.appoint((-1.0, -1.6, 1.7), (0, 0, 1.1), 55)
elif plan == 1:  # plongée large : Lou seul au milieu, la rue vit autour
    lou = B.perso('lou', expr='triste', **LOU); B.place(lou, 0, -6, 0)
    maman = B.perso('maman', expr='triste', **MAMAN); B.place(maman, 0.4, -9.2, 175)
    figs(4, ((-2.9, -1.4), (-22, 0)), 12); figs(4, ((1.4, 2.9), (-22, 0)), 13)
    cam, _ = B.camera((2.2, -1.0, 5.2), (0, -6.6, 0.5), focale=32, ouverture=4); bouge_cam(cam, (2.2, -1.0, 5.2), (1.8, -1.6, 4.8))
    B.appoint((0, -2, 5), (0, -7, 1), 200, 6)
elif plan == 2:  # amorce épaule de Lou, maman à 3 m
    lou = B.perso('lou', expr='triste', **LOU); maman = B.perso('maman', expr='triste', exprs=('triste', 'yeux_fermes'), **MAMAN)
    B.place(lou, 0.05, 0, 0); B.place(maman, -0.25, -3.1, 170); respire(maman, f0, f1); cligne(maman, f0, f1, 'triste', 40)
    figs(4, ((-2.6, 2.6), (-16, -6)), 21)
    cam, _ = B.camera((0.75, 1.7, 1.45), (-0.3, -3.1, 1.15), focale=40, ouverture=2.0, mise_au_point=5.0); bouge_cam(cam, (0.75, 1.7, 1.45), (0.7, 1.45, 1.42))
    B.appoint((1.5, -1.0, 2.5), (-0.2, -3.1, 1.3), 60)
elif plan == 3:  # contre-plongée : deux passants se disputent, la rue passe derrière
    p1 = B.perso('p1', haut='#8e3b3b', bas='#30343f', cheveux='#1e1a18', coiffure='boucles', expr='colere', exprs=('colere', 'parle_colere'))
    p2 = B.perso('p2', haut='#3e7a5a', bas='#2b2b33', cheveux='#b5843f', coiffure='longue', expr='colere', exprs=('colere', 'parle_colere'))
    B.place(p1, -0.6, -1.0, 60); B.place(p2, 0.6, -1.0, -60)
    m = round((f0 + f1) / 2); parle(p1, f0, m, 'parle_colere', 'colere'); parle(p2, m, f1, 'parle_colere', 'colere')
    br = p1['bras']['d']; br.rotation_euler.x = 0; br.keyframe_insert('rotation_euler', frame=f0); br.rotation_euler.x = -1.1; br.keyframe_insert('rotation_euler', frame=f0 + 8)
    figs(5, ((-2.6, 2.6), (-18, -5)), 31)
    cam, _ = B.camera((0.3, -3.9, 0.75), (0, -1.0, 1.55), focale=30, ouverture=2.8); bouge_cam(cam, (0.3, -3.9, 0.75), (0.1, -3.6, 0.73))
    B.appoint((-1.2, -3.5, 1.5), (0, -1, 1.4), 90)
else:            # gros plan colère + le mur de brume qui monte entre eux
    p1 = B.perso('p1', haut='#8e3b3b', bas='#30343f', cheveux='#1e1a18', coiffure='boucles', expr='colere', exprs=('colere', 'parle_colere', 'triste'))
    p2 = B.perso('p2', haut='#3e7a5a', bas='#2b2b33', cheveux='#b5843f', coiffure='longue', expr='colere')
    B.place(p1, -0.6, -1.0, 60); B.place(p2, 0.6, -1.0, -60)
    parle(p1, f0, f0 + 20, 'parle_colere', 'colere'); B.expression(p1, 'triste', f1 - 16)
    # mur de brume : boîte en volume dont la densité et la hauteur montent
    vol = bpy.data.materials.new('brume'); vol.use_nodes = True; nn = vol.node_tree.nodes; nn.remove(nn['Principled BSDF'])
    pv = nn.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = (1, 0.93, 0.85, 1)
    vol.node_tree.links.new(pv.outputs[0], nn['Material Output'].inputs['Volume'])
    dens = pv.inputs['Density']; dens.default_value = 0.0; dens.keyframe_insert('default_value', frame=f0); dens.default_value = 1.3; dens.keyframe_insert('default_value', frame=f1)
    mur = B.boite('mur', (0.25, 3.0, 2.6), (0.15, -1.0, 1.3), vol, None, 0); mur.scale.z = 0.15; mur.keyframe_insert('scale', frame=f0); mur.scale.z = 1; mur.keyframe_insert('scale', frame=f1)
    mur.location.z = 0.2; mur.keyframe_insert('location', frame=f0); mur.location.z = 1.3; mur.keyframe_insert('location', frame=f1)
    cam, _ = B.camera((-0.3, -3.0, 1.35), (-0.3, -1.0, 1.3), focale=32, ouverture=2.2); bouge_cam(cam, (-0.3, -3.0, 1.35), (-0.3, -2.75, 1.34))
    B.appoint((-0.6, -3.0, 2.0), (-0.6, -1, 1.3), 80)

os.makedirs(dossier, exist_ok=True)
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
if os.environ.get('UNE'):
    sc.frame_set(round((f0 + f1) / 2)); sc.render.filepath = os.path.join(dossier, f'essai{plan}.jpg'); bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(dossier, '#####'); bpy.ops.render.render(animation=True)
print('ok plan', plan, f0, f1)
