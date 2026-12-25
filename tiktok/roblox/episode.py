# Tourne un épisode de Brumeville avec le studio Roblox : décors construits une fois, caméra et persos animés plan par plan,
# rendu image par image (reprise possible), puis assemblage ffmpeg avec voix et sous-titres mot par mot.
#   python3 episode.py PLAN.json MINUTAGE.json DOSSIER [l h ech]      rend les images manquantes puis assemble DOSSIER/episode.mp4
#   UNE=3 python3 episode.py PLAN.json MINUTAGE.json DOSSIER          rend une seule image au milieu du plan 3 (contrôle)
#   PAS=2 : une image sur deux, interpolées par ffmpeg (minterpolate) ; FPS=30 ; NO_RT=1 pas de lancer de rayons (plus rapide).
# PLAN.json : {"plans": [ {scene, poids, lieu, look, cam{de:[pos, vise], a:[pos, vise], focale, fstop}, persos[...], titre?} ], "motsCles": [...]}
#   perso : {id, avatar, pos:[x,y] ou [[x0,y0],[x1,y1]] (marche), cap, expr: "nom" ou [[frac, nom], ...], parle: bool, tete:[x,y,z],
#            bras:{"Left Arm":[x,y,z], ...}, sans:[accessoires retirés], echarpe: bool, lanterne: val ou [[frac, val], ...]}
# Unités : studs (M = 3,4 studs par mètre), comme paris.py.
import sys, os, json, math, time, subprocess, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import importer as R, paris as P, look as K, lieux as X
from paris import M

plan_f, minut_f, dossier = sys.argv[1:4]
l, h, ech = (int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (720, 1280, 16)
FPS = int(os.environ.get('FPS', 30)); PAS = int(os.environ.get('PAS', 1)); UNE = os.environ.get('UNE')
os.makedirs(f'{dossier}/img', exist_ok=True)
PL = json.load(open(plan_f)); MI = json.load(open(minut_f))
plans = PL['plans']

# ---- minutage : durée de chaque plan = durée de la scène répartie selon les poids
for sc_i, sc in enumerate(MI['scenes']):
    mes = [p for p in plans if p['scene'] == sc_i]
    tot = sum(p.get('poids', 1) for p in mes) or 1
    t = sc['a']
    for p in mes:
        p['t0'] = t; p['t1'] = t + (sc['b'] - sc['a']) * p.get('poids', 1) / tot; t = p['t1']
plans = [p for p in plans if 't0' in p]
duree = MI['duree']

# ---- scène Blender
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable('cycles')
K.rendu('EEVEE', l, h, ech, final=True)
sc = bpy.context.scene; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.compression = 30


def dans_collection(nom, avant):
    """Range dans une collection tous les objets créés depuis l'instantané « avant » (pour les cacher/afficher par plan)."""
    col = bpy.data.collections.new(nom); sc.collection.children.link(col)
    for o in list(sc.collection.objects):
        if o.name not in avant:
            sc.collection.objects.unlink(o); col.objects.link(o)
    return col


LIEUX = {}
def construire_lieu(nom):
    if nom in LIEUX: return LIEUX[nom]
    avant = {o.name for o in sc.collection.objects}
    import random
    if nom in ('rue', 'rue_nuit'):
        rnd = random.Random(4); largeur = 8 * M
        P.sol(longueur=160 * M, y0=20 * M, largeur=largeur); P.rue(rnd, n=7, y0=3 * M, largeur=largeur)
        P.facade('fond', 2 * M, -52 * M, 22 * M, etages=5, couleur='#e2a165', cap=180, rnd=random.Random(21), boutique=True, store=('#2e6f8e', '#f3ece0'), tourelle=True)
        P.facade('fond2', -14 * M, -52 * M, 10 * M, etages=4, couleur='#9ec5de', cap=180, rnd=random.Random(22), boutique=False)
        for i in range(6): P.guirlande(f'guir{i}', 8 * M - i * 9 * M, -(largeur / 2 + 1.8 * M), largeur / 2 + 1.8 * M, (6.8 + (i % 2) * 0.8) * M, n=22, rnd=rnd)
        for i in range(5):
            y = -4 * M - i * 11 * M
            P.lampadaire(f'lampg{i}', -(largeur / 2 + 0.6 * M), y); P.lampadaire(f'lampd{i}', largeur / 2 + 0.6 * M, y - 5 * M)
        P.velo('velo2', largeur / 2 + 0.3 * M, -16 * M, cap=-95, couleur='#2f7fc1')
        P.table_cafe('tab1', largeur / 2 + 0.9 * M, -9 * M); P.table_cafe('tab2', largeur / 2 + 0.9 * M, -11 * M)
    elif nom == 'cour': X.cour()
    elif nom == 'chambre': X.chambre(nuit=True)
    elif nom == 'chambre_jour': X.chambre(nuit=False)
    else: raise SystemExit('lieu inconnu ' + nom)
    LIEUX[nom] = dans_collection('lieu_' + nom, avant); return LIEUX[nom]


PERSOS, LANTERNES = {}, {}
def perso(d):
    pid = d['id']
    if pid in PERSOS: return PERSOS[pid]
    avant = {o.name for o in sc.collection.objects}
    Pj = R.importer(d.get('avatar', pid), pid, visage=os.path.join(R.ICI, 'visages', 'neutre.png'), sans=tuple(d.get('sans', ())))
    if d.get('veste'): R.veste(Pj)
    if d.get('echarpe'): R.echarpe(Pj)
    if 'lanterne' in d: LANTERNES[pid] = X.lanterne_main(Pj, pid + '_lant', 0.0)
    for o in list(sc.collection.objects):  # objets hors collection de l'avatar (écharpe, lanterne) -> dedans
        if o.name not in avant: sc.collection.objects.unlink(o); Pj['col'].objects.link(o)
    PERSOS[pid] = Pj; return Pj


PROPS = {}
def construire_props(i, p):
    """Accessoires propres à un plan : props = [{"type": calendrier|panneau|bulle|texte|lanterne, ...}], montrés seulement pendant ce plan."""
    if not p.get('props'): return
    avant = {o.name for o in sc.collection.objects}
    for k, a in enumerate(p['props']):
        nom = f'prop{i}_{k}'; typ = a['type']
        if typ == 'calendrier': X.calendrier(nom, a['pos'], a.get('cap', 0), a.get('titre', 'SEPTEMBRE'), a.get('croix', 0), a.get('larg', 1.4 * M))
        elif typ == 'panneau': X.panneau(nom, [tuple(l) for l in a['lignes']], a['pos'], a.get('cap', 0), a.get('larg', 1.6 * M), a.get('fond', '#f4efe4'), a.get('cadre', '#3a2a1a'), a.get('pied', True))
        elif typ == 'bulle': X.bulle_pensee(nom, a['pos'], a['image'], a.get('taille', 1.2 * M), a.get('cap', 0))
        elif typ == 'texte': X.texte3d(nom, a['texte'], a['pos'], a.get('cap', 0), a.get('taille', 1.0 * M), a.get('couleur', '#ffd23c'))
        elif typ == 'lanterne': X.lanterne_posee(nom, a['pos'], a.get('allumee', 1.0))
        else: raise SystemExit('accessoire inconnu ' + typ)
    PROPS[i] = dans_collection(f'props_{i}', avant)


for i, p in enumerate(plans):
    p['_i'] = i
    construire_lieu(p['lieu'])
    for d in p['persos']: perso(d)
    construire_props(i, p)
cam, cible = K.camera((0, 0, 5), (0, -10, 5), focale=35, fstop=1.6)
LOOK_COURANT = [None]
def appliquer_look(lk):
    if LOOK_COURANT[0] == lk: return
    K.monde(lk); K.compositeur(lk); LOOK_COURANT[0] = lk
    # en intérieur, le soleil ne doit pas traverser les murs : on le coupe
    for o in sc.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.hide_render = lk.startswith('interieur')


# ---- interpolation
def lisse(f): return f * f * (3 - 2 * f)
def interp(v, f):
    """v = valeur fixe, ou [debut, fin] (vecteurs/nombres), ou [[frac, val], ...] (paliers)."""
    if isinstance(v, (int, float)) or v is None: return v
    if all(isinstance(x, list) and len(x) == 2 and isinstance(x[0], (int, float)) for x in v):  # paliers [[frac, val], ...]
        val = v[0][1]
        for fr, x in v:
            if f >= fr: val = x
        return val
    if isinstance(v[0], list) and len(v) == 2 and all(isinstance(x, list) for x in v):  # [debut, fin]
        a, b = v; g = lisse(f)
        return [a[i] + (b[i] - a[i]) * g for i in range(len(a))]
    return v


def expression(d, f, t):
    e = d.get('expr', 'neutre')
    if isinstance(e, list):
        cur = e[0][1]
        for fr, nom in e:
            if f >= fr: cur = nom
        e = cur
    if d.get('parle') and int(t / 0.14) % 2 == 0:
        e = {'triste': 'parle_triste', 'colere': 'parle_colere', 'furieux': 'parle_colere', 'pleure': 'parle_triste'}.get(e, 'parle')
    return os.path.join(R.ICI, 'visages', e + '.png')


def poser_plan(p, t):
    f = max(0.0, min(1.0, (t - p['t0']) / max(1e-6, p['t1'] - p['t0'])))
    appliquer_look(p.get('look', 'dore'))
    for nom, col in LIEUX.items(): col.hide_render = nom != p['lieu']
    for i, col in PROPS.items(): col.hide_render = i != p['_i']
    ids = {d['id'] for d in p['persos']}
    for pid, Pj in PERSOS.items(): Pj['col'].hide_render = pid not in ids
    for d in p['persos']:
        Pj = PERSOS[d['id']]
        pos = d['pos']; marche = isinstance(pos[0], list)
        if marche:
            a, b = pos; g = f if d.get('lineaire') else lisse(f)
            x, y = a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g
            cap = d.get('cap', math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1])))
        else: x, y = pos; cap = d.get('cap', 0)
        R.poser(Pj, x, y, cap, d.get('echelle', 1.0))
        if d.get('couche'): Pj['root'].rotation_euler = (math.radians(90), 0, math.radians(cap)); Pj['root'].location = (x, y, d['couche'])
        R.changer_visage(Pj, expression(d, f, t))
        R.repos(Pj)
        if marche and f not in (0.0, 1.0):
            s = math.sin(t * 2 * math.pi * 1.9) * 28
            R.articuler(Pj, 'Left Leg', x=s); R.articuler(Pj, 'Right Leg', x=-s)
            R.articuler(Pj, 'Left Arm', x=-s * 0.6, z=-1); R.articuler(Pj, 'Right Arm', x=s * 0.6, z=1)
        else:
            R.articuler(Pj, 'Left Leg'); R.articuler(Pj, 'Right Leg')
        bras = d.get('bras', {})
        if isinstance(bras, list):  # paliers de poses : [[frac, {"Left Arm": [...]}], ...]
            cur = bras[0][1]
            for fr, bb in bras:
                if f >= fr: cur = bb
            bras = cur
        for part, rot in bras.items(): R.articuler(Pj, part, *interp(rot, f))
        tete = interp(d.get('tete', [0, 0, 0]), f); R.articuler(Pj, 'Head', *tete)
        if d['id'] in LANTERNES: X.allumer(LANTERNES[d['id']], interp(d.get('lanterne', 0.0), f))
    c = p['cam']
    pos = interp([c['de'][0], c['a'][0]], f) if 'a' in c else c['de'][0]
    vise = interp([c['de'][1], c['a'][1]], f) if 'a' in c else c['de'][1]
    cam.location = pos; cible.location = vise
    cam.data.lens = c.get('focale', 35); cam.data.dof.use_dof = c.get('fstop', 1.6) > 0; cam.data.dof.aperture_fstop = max(0.1, c.get('fstop', 1.6))


def plan_a(t):
    for p in plans:
        if p['t0'] <= t < p['t1']: return p
    return plans[-1]


# ---- rendu
if UNE is not None:  # UNE=3 : une image de contrôle du plan 3 ; UNE=all : une image par plan (scène construite une seule fois)
    for n_p in (range(len(plans)) if UNE == 'all' else [int(u) for u in UNE.split(',')]):
        p = plans[n_p]; t = (p['t0'] + p['t1']) / 2
        poser_plan(p, t); sc.render.filepath = f'{dossier}/controle_plan{n_p:02d}.png'
        t0 = time.time(); bpy.ops.render.render(write_still=True); print('plan', n_p, 'rendu', round(time.time() - t0, 1), 's', flush=True)
    sys.exit()

N = int(duree * FPS)
images = list(range(0, N, PAS))
restantes = [i for i in images if not os.path.exists(f'{dossier}/img/f{i:05d}.png')]
print(len(images), 'images,', len(restantes), 'à rendre')
t0 = time.time()
for k, i in enumerate(restantes):
    t = i / FPS; poser_plan(plan_a(t), t)
    sc.render.filepath = f'{dossier}/img/f{i:05d}.png'; bpy.ops.render.render(write_still=True)
    if k % 10 == 0: print(f'{k}/{len(restantes)}  {round((time.time() - t0) / (k + 1), 1)} s/image', flush=True)

# ---- assemblage : images -> vidéo (interpolation si PAS > 1), sous-titres mot par mot, voix
voix = os.path.join(os.path.dirname(minut_f), 'voix.wav')
W, H = 1080, 1920
def tm(x):
    return f'{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}'
mots = MI['mots']; groupes, g = [], []
for k, m in enumerate(mots):
    g.append(k)
    fin_phrase = k + 1 == len(mots) or mots[k + 1]['s'] != m['s']
    if len(g) == 3 or m['mot'][-1] in '.,:;?!…' or fin_phrase: groupes.append(g); g = []
cles = set(w.lower() for w in PL.get('motsCles', []))
police = os.path.join(R.ICI, '..', 'studio3d', 'fonts')
ass = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}', '', '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: S,Montserrat Black,78,&H00EAF1F4,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,0,5,70,70,0,1', '', '[Events]',
       'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for gi, gg in enumerate(groupes):
    fin_g = mots[groupes[gi + 1][0]]['a'] if gi + 1 < len(groupes) else duree
    fin_g = min(fin_g, mots[gg[-1]]['b'] + 0.6)
    txt = ' '.join(('{\\c&H3CC9FF&}' + mots[q]['mot'] + '{\\c&HF4F1EA&}') if mots[q]['mot'].strip('.,:;?!…«»').lower() in cles else mots[q]['mot'] for q in gg)
    ass.append(f'Dialogue: 0,{tm(mots[gg[0]]["a"])},{tm(fin_g)},S,,0,0,0,,{{\\pos({W // 2},{int(H * 0.72)})}}{txt}')
open(f'{dossier}/st.ass', 'w').write('\n'.join(ass) + '\n')
entree = ['-framerate', str(FPS / PAS), '-pattern_type', 'glob', '-i', f'{dossier}/img/f*.png']
vf = f"scale={W}:{H}:flags=lanczos," + (f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if PAS > 1 else '') + f"ass={dossier}/st.ass:fontsdir={police},format=yuv420p"
cmd = ['ffmpeg', '-y', '-loglevel', 'error', *entree]
if os.path.exists(voix): cmd += ['-i', voix]
cmd += ['-vf', vf, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-r', str(FPS)]
if os.path.exists(voix): cmd += ['-c:a', 'aac', '-b:a', '160k', '-shortest']
cmd += [f'{dossier}/episode.mp4']
subprocess.run(cmd, check=True); print('ok', f'{dossier}/episode.mp4', duree, 's')
