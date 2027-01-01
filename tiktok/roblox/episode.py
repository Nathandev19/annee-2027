# Tourne un épisode de Brumeville avec le studio Roblox : décors construits une fois, caméra et persos animés plan par plan,
# rendu image par image (reprise possible), puis assemblage ffmpeg avec voix et sous-titres mot par mot.
#   python3 episode.py PLAN.json MINUTAGE.json DOSSIER [l h ech]      rend les images manquantes puis assemble DOSSIER/episode.mp4
#   UNE=3 python3 episode.py PLAN.json MINUTAGE.json DOSSIER          rend une seule image au milieu du plan 3 (contrôle)
#   PAS=2 : une image sur deux, interpolées par ffmpeg (minterpolate) ; FPS=30 ; NO_RT=1 pas de lancer de rayons (plus rapide).
#   TRANCHE=k,n SANS_ASSEMBLAGE=1 : rendu réparti sur n processus (k = 0..n-1) dans le même dossier, puis une dernière commande sans TRANCHE assemble.
#   ASSEMBLAGE_SEUL=1 : n'assemble que la vidéo (images déjà rendues), sans construire le décor.
#   VERROUS=1 SANS_ASSEMBLAGE=1 : autre façon de répartir, sans tranche : chaque processus réserve l'image qu'il rend (reprise après un arrêt :
#   relancer sans VERROUS, les images manquantes sont rendues même si un verrou traîne).
# PLAN.json : {"plans": [ {scene, poids, lieu, look, cam{de:[pos, vise], a:[pos, vise], focale, fstop}, persos[...], titre?} ], "motsCles": [...]}
#   perso : {id, avatar, pos:[x,y] ou [[x0,y0],[x1,y1]] (marche), cap, expr: "nom" ou [[frac, nom], ...], parle: bool, tete:[x,y,z],
#            bras:{"Left Arm":[x,y,z], ...}, sans:[accessoires retirés], echarpe: bool, lanterne: val ou [[frac, val], ...]}
#   v5 : pos peut être un trajet {"cles": [[frac, [x, y]], ...]} (le perso marche entre deux clés, s'arrête aux paliers) ; "court": true = il court ;
#        cap peut être {"cles": [[frac, cap], ...]} (il se retourne) ; expr « sourire-g », « triste-bas »… = regard tourné (visages.REGARDS) ;
#        cam peut porter "cles": [[frac, [pos, vise]], ...] (trajet de caméra en plusieurs étapes) et une focale en clés ;
#        plan["grande"] = force de la Grande Lanterne de la tour (valeur ou clés) ; accessoire "trajet": {"cles": [[frac, [x, y, z]], ...]}.
# Unités : studs (M = 3,4 studs par mètre), comme paris.py.
import sys, os, json, math, time, subprocess, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import importer as R, paris as P, look as K, lieux as X, accessoires as A, ville as V, visages as VS, souliers as SO, lieux2 as X2, lieux3 as X3, lieux4 as X4, lieux5 as X5, lieux6 as X6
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


# ---- assemblage : images -> vidéo (interpolation si PAS > 1), sous-titres mot par mot, voix
def assembler():
    voix = os.path.join(os.path.dirname(minut_f), 'voix.wav')
    W, H = 1080, 1920
    def tm(x):
        return f'{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}'
    mots = MI['mots']; groupes, g = [], []; ST = PL.get('soustitres')   # ép. 7 : "soustitres": {"y": 0.55, "taille": 128} = un seul mot à la fois, plus gros, sans guillemets ni points
    if ST:
        mots = [dict(m, mot=m['mot'].strip(' «».,:;\u00a0')) for m in mots]; mots = [m for m in mots if m['mot']]
        for k, m in enumerate(mots):   # un mot trop bref pour être lu (« à », « y ») s'affiche avec le suivant
            if g and (mots[g[-1]]['s'] != m['s'] or m['a'] - mots[g[0]]['a'] >= 0.12): groupes.append(g); g = []
            g.append(k)
        groupes.append(g); g = []
    for k, m in enumerate(mots if not ST else ()):
        g.append(k)
        fin_phrase = k + 1 == len(mots) or mots[k + 1]['s'] != m['s']
        if len(g) == 3 or m['mot'][-1] in '.,:;?!…' or fin_phrase: groupes.append(g); g = []
    cles = set(w.lower() for w in PL.get('motsCles', []))
    police = os.path.join(R.ICI, '..', 'studio3d', 'fonts')
    ass = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}', '', '[V4+ Styles]',
           'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
           'Style: S,Montserrat Black,' + str((ST or {}).get('taille', 96)) + ',&H00F4F8FA,&H00FFFFFF,&H00181210,&H96000000,0,0,0,0,100,100,0,0,1,6,3,5,60,60,0,1', '', '[Events]',
           'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    def ajuste(mot):   # mot trop long pour l'écran (« rez-de-chaussée ») : taille réduite pour tenir dans ~85 % de la largeur (1.15 : la largeur calculée surestime d'un tiers), rebond compris
        from PIL import ImageFont
        t = (ST or {}).get('taille', 96); f = ImageFont.truetype(next(os.path.join(police, x) for x in os.listdir(police) if 'Black' in x and 'Italic' not in x), 200); asc, desc = f.getmetrics()
        larg = f.getlength(mot) / (asc + desc) * t * 1.06 + 16; return '' if not ST or larg <= 1.15 * W else f'\\fs{int(t * 1.15 * W / larg)}'
    for gi, gg in enumerate(groupes):
        fin_g = mots[groupes[gi + 1][0]]['a'] if gi + 1 < len(groupes) else duree
        fin_g = min(fin_g, mots[gg[-1]]['b'] + 0.6, MI['scenes'][mots[gg[-1]]['s']]['b'])   # jamais de sous-titre qui déborde sur le plan de la scène suivante
        txt = ' '.join(('{\\c&H3CC9FF&}' + mots[q]['mot'] + '{\\c&HF4F1EA&}') if mots[q]['mot'].strip('.,:;?!…«»').lower() in cles else mots[q]['mot'] for q in gg)
        ass.append(f'Dialogue: 0,{tm(mots[gg[0]]["a"])},{tm(fin_g)},S,,0,0,0,,{{\\pos({W // 2},{int(H * (ST or {}).get('y', 0.62))}){ajuste(' '.join(mots[q]['mot'] for q in gg))}\\fscx84\\fscy84\\t(0,80,\\fscx106\\fscy106)\\t(80,150,\\fscx100\\fscy100)}}{txt}')   # chaque groupe de mots surgit avec un petit rebond
    open(f'{dossier}/st.ass', 'w').write('\n'.join(ass) + '\n')
    entree = ['-framerate', str(FPS / PAS), '-pattern_type', 'glob', '-i', f'{dossier}/img/f*.png']
    vf = f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.45," + (f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if PAS > 1 else '') + f"ass={dossier}/st.ass:fontsdir={police},format=yuv420p"
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', *entree]
    if os.path.exists(voix): cmd += ['-i', voix]
    cmd += ['-vf', vf, '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-r', str(FPS)]
    if os.path.exists(voix): cmd += ['-c:a', 'aac', '-b:a', '160k', '-shortest']
    cmd += [f'{dossier}/episode.mp4']
    subprocess.run(cmd, check=True); print('ok', f'{dossier}/episode.mp4', duree, 's')


if os.environ.get('ASSEMBLAGE_SEUL'):   # toutes les images existent déjà : assemble sans reconstruire le décor
    assembler(); sys.exit()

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
    elif nom == 'place': X.place_ecole(fond=not os.environ.get('SANS_FOND'))
    elif nom == 'grenier': X.grenier()
    elif nom == 'classe': X.classe()
    elif nom in X6.CONSTRUIRE: X6.CONSTRUIRE[nom]()     # épisode 10 : spectacle, facade_salle, couloir, foire
    elif nom in X5.CONSTRUIRE: X5.CONSTRUIRE[nom]()     # épisode 9 : boulangerie
    elif nom in X4.CONSTRUIRE: X4.CONSTRUIRE[nom]()     # épisode 8 : chambre_zoe, salon, maison_zoe
    elif nom in X3.CONSTRUIRE: X3.CONSTRUIRE[nom]()     # épisode 7 : maison_lou, dentiste, boucherie, piscine, pont
    elif nom in X2.CONSTRUIRE: X2.CONSTRUIRE[nom]()   # épisode 6 : maison_tom, mercerie, chausseur, escalier, infirmerie
    else: raise SystemExit('lieu inconnu ' + nom)
    LIEUX[nom] = dans_collection('lieu_' + nom, avant); return LIEUX[nom]


PERSOS, LANTERNES = {}, {}
def perso(d):
    pid = d['id']
    if pid in PERSOS: return complements(PERSOS[pid], d)
    avant = {o.name for o in sc.collection.objects}
    Pj = R.importer(d.get('avatar', pid), pid, visage=os.path.join(R.ICI, 'visages', 'neutre.png'), sans=tuple(d.get('sans', ())))
    tn = d.get('tenue')
    if tn:  # tenue en relief : {"veste": "#hex", "capuche", "poche", "bandes", "boutons", "col": "#hex", "pantalon": "#hex", "chaussures": "#hex", "semelle": "#hex", "mains": bool}
        if tn.get('veste'): R.veste(Pj, P.hexc(tn['veste']), capuche=tn.get('capuche', True), poche=tn.get('poche', True), bandes=tn.get('bandes', True), boutons=tn.get('boutons', False), col=P.hexc(tn['col']) if tn.get('col') else None, prenom=tn.get('prenom'))
        if tn.get('pantalon'): R.pantalon(Pj, P.hexc(tn['pantalon']))
        if tn.get('chaussures'): R.chaussures(Pj, P.hexc(tn['chaussures']), P.hexc(tn.get('semelle', '#ede8dc')))
        if tn.get('mains', True): R.mains(Pj)
    elif d.get('veste'): R.veste(Pj)
    if d.get('echarpe'):   # echarpe : True, ou sa couleur en linéaire [r, v, b] (cachée dans un plan par "sans_echarpe")
        av2 = {o.name for o in sc.collection.objects}
        R.echarpe(Pj) if d['echarpe'] is True else R.echarpe(Pj, tuple(d['echarpe']))
        Pj['echarpe_objs'] = [o for o in sc.collection.objects if o.name not in av2]
    if d.get('valise'): X.valise(Pj, pid + '_valise')
    if d.get('cartable'): Pj['cartable'] = A.cartable(Pj, d['cartable'])   # cartable sur le dos : "cartable": "#hex" (caché dans un plan par "sans_cartable")
    Pj['phase'] = (sum(ord(c) for c in pid) * 0.37) % 6.28
    for o in list(sc.collection.objects):  # objets hors collection de l'avatar (écharpe, lanterne) -> dedans
        if o.name not in avant: sc.collection.objects.unlink(o); Pj['col'].objects.link(o)
    PERSOS[pid] = Pj; return complements(Pj, d)


def complements(Pj, d):
    """Ce qu'un plan demande en plus à un perso déjà créé : lanterne, couvre-chef ("coiffe": toque | casquette), objet dans la main droite
    ("main_d": stylo | pinceau | baguette | fromage | ballon, montré seulement dans les plans qui le nomment), lumière par les oreilles ("oreilles")."""
    pid = d['id']; avant = {o.name for o in sc.collection.objects}
    if 'lanterne' in d and pid not in LANTERNES:
        LANTERNES[pid] = X.lanterne_main(Pj, pid + '_lant', 0.0, d.get('lanterne_taille', 1.2))
        LANTERNES[pid]['objs'] = [LANTERNES[pid]['root']] + list(LANTERNES[pid]['root'].children)
    if d.get('coiffe') and not Pj.get('coiffe'): Pj['coiffe'] = A.coiffe(Pj, d['coiffe'])
    if 'oreilles' in d and not Pj.get('oreilles'): Pj['oreilles'] = A.rayons_oreilles(Pj)
    if d.get('main_d') and d['main_d'] not in Pj.setdefault('main_d', {}): Pj['main_d'][d['main_d']] = (X6.OBJETS.get(d['main_d']) or X5.OBJETS.get(d['main_d']) or X3.OBJETS.get(d['main_d']) or A.objet_main)(Pj, d['main_d'])
    if d.get('front') is not None and d['front'] not in Pj.setdefault('fronts', {}): Pj['fronts'][d['front']] = X5.front(Pj, d['front'], d.get('avatar', pid))   # ép. 9 : papier collé sur le front ("" = vierge)
    if d.get('chapeau') and d['chapeau'] not in Pj.setdefault('chapeaux', {}): Pj['chapeaux'][d['chapeau']] = X5.chapeau(Pj, d['chapeau'])   # "leve": 0 à 1 (il le soulève)
    if d.get('souliers') and not Pj.get('souliers'): Pj['souliers'] = SO.porter(Pj, d['souliers'])   # ép. 6 : baskets portées d'une taille par pied ("grosses"), caillou ("bosse"), pied nu ("nus")
    if d.get('cordon') and not Pj.get('cordon'):   # ép. 8 : anneau et cordon du porte-clés, au-dessus de la tête (unités du perso)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.14, location=(0, 0, 7.0), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.name = pid + '_cordon_a'; o.data.materials.append(P.mat('laiton', P.hexc('#d8a640'), 0.25, metal=1.0)); o.parent = Pj['root']
        P.boite(pid + '_cordon_b', (0.42, 0.2, 2.6), (0, 0, 8.6), P.mat('cordon_rouge', P.hexc('#e0322b'), 0.6), parent=Pj['root'], biseau=0.05); Pj['cordon'] = [o, bpy.data.objects[pid + '_cordon_b']]
    if d.get('chocolat') and not Pj.get('choco'): Pj['choco'] = X6.chocolat(Pj)   # ép. 10 : du gâteau plein la bouche
    if d.get('montre') and not Pj.get('montre'): Pj['montre'] = X3.montre(Pj)
    if d.get('trottinette') and not Pj.get('trottinette'): Pj['trottinette'] = SO.trottinette(pid + '_trott', Pj['root'])
    if d.get('boites') and not Pj.get('boites'): Pj['boites'] = SO.boites_neuves(pid + '_boites', d['boites'], Pj['parts']['Torso'], (0, 1.75, -1.15))
    for o in list(sc.collection.objects):
        if o.name not in avant: sc.collection.objects.unlink(o); Pj['col'].objects.link(o)
    return Pj


PROPS, PROPS_ANIM, HUD = {}, {}, []
def _face_camera(o, p, pos):
    """Oriente un panneau (face = -Y local, haut = +Z) vers la caméra du plan."""
    from mathutils import Vector, Matrix
    y = (Vector(pos) - Vector(p['cam']['de'][0])).normalized(); z = Vector((0, 0, 1)); z = (z - y * z.dot(y))
    z = z.normalized() if z.length > 1e-3 else Vector((0, 1, 0)); x = y.cross(z).normalized(); z = x.cross(y)
    o.rotation_euler = Matrix((x, y, z)).transposed().to_euler()


def _options(i, p, a, o, face=True):
    """Options communes des accessoires v4 : face_cam (par défaut), apparait (surgit), suit [perso, dx, dz, dn] (reste accroché à la
    lanterne du perso : dx vers la droite de l'écran, dz vers le haut, dn vers la caméra, en studs), flotte (amplitude du va-et-vient)."""
    pos = a.get('pos', p['cam']['de'][1])
    if face and a.get('face_cam', True): _face_camera(o, p, pos)
    if 'apparait' in a and a['type'] != 'eclat': PROPS_ANIM.setdefault(i, []).append(('pop', o, a['apparait']))
    if 'suit' in a: PROPS_ANIM.setdefault(i, []).append(('suit', o, a['suit']))
    if 'flotte' in a: PROPS_ANIM.setdefault(i, []).append(('flotte', o, (pos[2], a['flotte'])))
    if 'trajet' in a: PROPS_ANIM.setdefault(i, []).append(('trajet', o, a['trajet']))
    if 'disparait' in a: PROPS_ANIM.setdefault(i, []).append(('fin', o, a['disparait']))   # s'efface à ce moment du plan (après « apparait »)


MAITRES = {}
def instance(cle, nom, faire):
    """Gros accessoire qui revient dans beaucoup de plans (grille, fontaine, piste) : construit une seule fois hors de la scène, puis montré par copie."""
    if cle not in MAITRES:
        avant = {o.name for o in sc.collection.objects}; faire(); col = dans_collection('maitre_' + str(len(MAITRES)), avant); sc.collection.children.unlink(col); MAITRES[cle] = col
    o = bpy.data.objects.new(nom, None); sc.collection.objects.link(o); o.instance_type = 'COLLECTION'; o.instance_collection = MAITRES[cle]; return o


def construire_props(i, p):
    """Accessoires propres à un plan : props = [{"type": calendrier|panneau|bulle|texte|lanterne, ...}], montrés seulement pendant ce plan."""
    if not p.get('props'): return
    avant = {o.name for o in sc.collection.objects}
    for k, a in enumerate(p['props']):
        nom = f'prop{i}_{k}'; typ = a['type']
        if typ == 'calendrier': X.calendrier(nom, a['pos'], a.get('cap', 0), a.get('titre', 'SEPTEMBRE'), a.get('croix', 0), a.get('larg', 1.4 * M))
        elif typ == 'panneau':
            o = X.panneau(nom, [tuple(l) for l in a['lignes']], a['pos'], a.get('cap', 0), a.get('larg', 1.6 * M), a.get('fond', '#f4efe4'), a.get('cadre', '#3a2a1a'), a.get('pied', True),
                          a.get('emission', 0.0), a.get('ratio', 460 / 700))
            if a.get('face_cam'): _face_camera(o, p, a['pos']); o.rotation_euler.rotate_axis('Z', math.pi)
            if a.get('hud'):   # étiquette plus proche que 5 studs : épaisseur réduite d'autant, sinon la tranche se voit
                for ob in o.children: ob.scale.y *= a['hud'][2] / 5.0; ob.location.y *= a['hud'][2] / 5.0
                HUD.append((o, a['hud'], interp0(p['cam'].get('focale', 35)), 1))   # collé à l'écran : [sx, sy, D] en fractions du demi-cadre, à D studs
            if 'apparait' in a: PROPS_ANIM.setdefault(i, []).append(('pop', o, a['apparait']))
            if 'disparait' in a: PROPS_ANIM.setdefault(i, []).append(('fin', o, a['disparait']))
        elif typ == 'lucioles': PROPS_ANIM.setdefault(i, []).append(('lucioles', X.lucioles(nom, a['pos'], a.get('dims', [8.0, 8.0, 7.0]), a.get('n', 30), a.get('taille', 0.09), graine=i * 7 + k), None))
        elif typ in ('bulle', 'texte'):  # "face_cam": true = tourné vers la caméra du plan ; "apparait": frac = surgit à ce moment du plan
            o = X.bulle_pensee(nom, a['pos'], a['image'], a.get('taille', 1.2 * M), a.get('cap', 0)) if typ == 'bulle' else \
                X.texte3d(nom, a['texte'], a['pos'], a.get('cap', 0), a.get('taille', 1.0 * M), a.get('couleur', '#ffd23c'), a.get('epaisseur', 0.12), a.get('emission', 0.6))
            if a.get('face_cam'):
                _face_camera(o, p, a['pos'])
                if typ == 'texte': o.rotation_euler.rotate_axis('X', math.radians(90))
            if 'apparait' in a: PROPS_ANIM.setdefault(i, []).append(('pop', o, a['apparait']))
        elif typ == 'lanterne':
            lan = X.lanterne_posee(nom, a['pos'], interp0(a.get('allumee', 1.0)), a.get('taille', 1.2))
            PROPS_ANIM.setdefault(i, []).append(('lanterne', lan, dict(allumee=a.get('allumee', 1.0), couleur=a.get('couleur'), clignote=a.get('clignote'), lum=a.get('lum', 1.0))))
            _options(i, p, a, lan['root'], face=False)   # "trajet" (position de l'anneau du haut), "apparait", "disparait"
        elif typ == 'lumiere':  # lueur hors champ (la lanterne de Malo qui éclaire les visages)
            li = bpy.data.lights.new(nom, 'POINT'); li.energy = interp0(a.get('energie', 3000)); li.color = P.hexc(a.get('couleur', '#ffb45a')); li.shadow_soft_size = a.get('rayon', 1.5)
            if a.get('sans_ombre'): li.use_shadow = False
            lo = bpy.data.objects.new(nom, li); sc.collection.objects.link(lo); lo.location = a['pos']
            if isinstance(a.get('energie'), (list, dict)): PROPS_ANIM.setdefault(i, []).append(('lumiere', li, a['energie']))
        elif typ == 'bulle_parole':
            o = A.bulle_parole(nom, a['texte'], a.get('pos', (0, 0, 0)), a.get('larg', 2.6), a.get('queue', 1), a.get('couleur', '#2a2a33'), emission=a.get('emission', 0.4)); _options(i, p, a, o)
            if a.get('hud'): HUD.append((o, a['hud'], interp0(p['cam'].get('focale', 35)), -1))   # bulle collée à l'écran : ne sort plus du cadre quand la caméra avance
        elif typ == 'croix':
            o = A.croix(nom, a.get('pos', (0, 0, 0)), a.get('taille', 1.0)); _options(i, p, a, o)
            if a.get('hud'): HUD.append((o, a['hud'], interp0(p['cam'].get('focale', 35)), -1))
        elif typ == 'enveloppe': _options(i, p, a, A.enveloppe(nom, a.get('pos', (0, 0, 0)), a.get('taille', 1.0)))
        elif typ == 'eclat':  # étoile qui s'ouvre puis se referme : "apparait": frac, "duree": part du plan
            o = A.eclat(nom, a.get('pos', (0, 0, 0)), a.get('taille', 1.0)); _options(i, p, a, o); PROPS_ANIM.setdefault(i, []).append(('eclat', o, (a.get('apparait', 0.0), a.get('duree', 0.3))))
        elif typ in ('coeurs', 'notes', 'confettis', 'feuilles'):  # cœurs qui montent d'une lanterne ; confettis ou feuilles qui tombent dans une boîte "dims"
            L = A.particules(nom, {'coeurs': 'coeur', 'notes': 'note', 'confettis': 'confetti', 'feuilles': 'feuille'}[typ], a.get('pos', (0, 0, 0)), a.get('dims', [1.6, 0.6, 3.5]), a.get('n', 8), a.get('taille', 0.5),
                             graine=i * 11 + k, depart=a.get('apparait', 0.0) * (p['t1'] - p['t0']))
            if typ in ('coeurs', 'notes'): _options(i, p, dict(a, type='eclat'), L['root'])
            PROPS_ANIM.setdefault(i, []).append(('particules', L, None))
        elif typ == 'onde': PROPS_ANIM.setdefault(i, []).append(('onde', A.onde(nom, a['pos']), a['cles']))   # "cles": [f0, f1, rayon max, force]
        elif typ == 'pigeon':   # "picore": true = il hoche la tête ; "apparait", "trajet" (il se pose)
            o = A.pigeon(nom, a['pos'], a.get('cap', 0), a.get('taille', 1.0)); _options(i, p, a, o, face=False)
            if a.get('picore'): PROPS_ANIM.setdefault(i, []).append(('picore', o, k * 1.7))
        elif typ == 'poteau':   # poteau indicateur : "fleches": [[texte, couleur, angle ou clés], ...], de haut en bas
            for o, ang in X3.poteau(nom, a['pos'], a['fleches'], a.get('taille', 1.0)): PROPS_ANIM.setdefault(i, []).append(('tourne_z', o, ang))
        elif typ == 'manteau': _options(i, p, a, X3.manteau(nom, a['pos'], a.get('cap', 0), a.get('taille', 1.0), a.get('couleur', '#c2185b')), face=False)
        elif typ == 'viande': _options(i, p, a, X3.jambon_entier(nom, a['pos'], a.get('taille', 1.0)), face=False)
        elif typ == 'albums': _options(i, p, a, X3.albums(nom, a['pos'], a.get('n', 6), a.get('cap', 0)), face=False)
        elif typ == 'album_ouvert': _options(i, p, a, X3.album_ouvert(nom, a['pos'], a.get('cap', 0), a.get('taille', 1.0), a.get('incl', 40)), face=False)
        elif typ == 'caisse_outils': _options(i, p, a, X3.caisse_outils(nom, a['pos'], a.get('cap', 0)), face=False)
        elif typ == 'ruban_inaug': _options(i, p, a, X3.ruban_inaug(nom, a['pos'], a.get('larg', 15.0)), face=False)
        elif typ == 'coeur': _options(i, p, a, A.coeur(nom, a.get('pos', (0, 0, 0)), a.get('taille', 0.6), a.get('couleur', '#ff4f7a'), a.get('emission', 2.4)))
        elif typ == 'lune': _options(i, p, a, A.lune(nom, a['pos'], a.get('rayon', 8.0), a.get('emission', 3.2)))
        elif typ == 'lucarne': A.lucarne(nom, a['pos'], a.get('cap', 0), a.get('taille', 1.0), a.get('allumee', 6.0), a.get('toit'))
        elif typ == 'calendrier_soirs': A.calendrier_soirs(nom, a['pos'], a.get('cap', 180), a.get('larg', 2.7), a.get('titre', 'SEPTEMBRE'), a.get('jours', 9), a.get('emission', 0.55))
        elif typ == 'ballon':  # ballon de jeu qui roule ou vole : "trajet"
            o = A.ballon_jeu(nom, a.get('pos', (0, 0, 0)), a.get('rayon', 0.55)); _options(i, p, a, o, face=False)
        elif typ == 'clone':   # figurant : copie d'un perso du plan (même pose, même visage) ailleurs dans la foule : "de": id, "pos": [x, y], "cap", "echelle"
            o = bpy.data.objects.new(nom, None); sc.collection.objects.link(o); o.instance_type = 'COLLECTION'; o.instance_collection = PERSOS[a['de']]['col']
            PROPS_ANIM.setdefault(i, []).append(('clone', o, a))
        elif typ == 'grille': instance(json.dumps(a), nom, lambda: A.grille_ecole(nom, a['pos'], a.get('cap', 0), a.get('ouverture', 17.0), a.get('demi_rue', 15.3), a.get('texte', 'ÉCOLE DE BRUMEVILLE')))
        elif typ == 'reverbere':
            import jouet as J; J.reverbere(nom, a['pos'][0], a['pos'][1], allume=a.get('allume', 1.5))
        elif typ in ('jambon', 'baluchon', 'sac'):   # cachettes de la lanterne rose : "lueur": valeur ou clés, "clignote": true
            L = A.jambon(nom, a['pos'], a.get('taille', 1.0)) if typ == 'jambon' else A.baluchon(nom, a.get('couleur', '#8e63c7')) if typ == 'baluchon' else \
                A.sac_pose(nom, a.get('couleur', '#2d5fa8'), a['pos'], a.get('cap', 0), a.get('taille', 1.0))
            if typ == 'baluchon' and 'pos' in a: L['root'].location = a['pos']
            _options(i, p, a, L['root'], face=False); PROPS_ANIM.setdefault(i, []).append(('lueur', L, dict(v=a.get('lueur', 1.0), clignote=a.get('clignote'))))
        elif typ == 'ruban': _options(i, p, a, A.ruban(nom, a.get('pos', (0, 0, 0)), a.get('couleur', '#8e63c7')), face=False)
        elif typ == 'pot_peinture': A.pot_peinture(nom, a['pos'])
        elif typ == 'chaussure':   # basket posée ou lancée : "caillou": 0 à 1 (valeur ou clés), "trajet", "tourne": [x, y, z] en degrés (clés)
            S = SO.chaussure(nom, a['pos'], a.get('cap', 0), a.get('taille', 1.0), a.get('couleur', '#f2a93b'), 'caillou' in a); _options(i, p, a, S['root'], face=False)
            if 'caillou' in a: PROPS_ANIM.setdefault(i, []).append(('caillou_ch', S, a['caillou']))
            if 'tourne' in a: PROPS_ANIM.setdefault(i, []).append(('tourne', S['root'], a['tourne']))
        elif typ == 'caillou':     # pierre : "taille" (valeur ou clés), "trajet", "roule": [x, y, z] en degrés (clés)
            S = SO.caillou(nom, a['pos'], interp0(a.get('taille', 1.0))); _options(i, p, a, S['root'], face=False)
            if isinstance(a.get('taille'), dict): PROPS_ANIM.setdefault(i, []).append(('taille', S['root'], a['taille']))
            if 'roule' in a: PROPS_ANIM.setdefault(i, []).append(('tourne', S['bille'], a['roule']))
        elif typ == 'gerbe': PROPS_ANIM.setdefault(i, []).append(('gerbe', SO.gerbe(nom, a['pos'], a.get('couleur', '#bfe6f7'), a.get('n', 18), a.get('force', 1.0), graine=k + 2), a.get('apparait', 0.0)))
        elif typ == 'fontaine': instance(json.dumps(a), nom, lambda: X2.fontaine(nom, a['pos'], a.get('taille', 1.0)))
        elif typ == 'arrivee': instance(json.dumps(a), nom, lambda: X2.arrivee(nom, a['pos'], a.get('cap', 0), a.get('larg', 9.0), a.get('texte', 'ARRIVÉE')))
        elif typ == 'couloirs': instance(json.dumps(a), nom, lambda: X2.couloirs(nom, a['y0'], a['y1'], a['xs']))
        elif typ == 'boite_lettres':
            o = A.boite_lettres(nom, a['pos'], a.get('cap', 180)); 
            if a.get('pied'): A.cylindre(nom + '_pied', 0.14, a['pos'][2] - 1.0, (0, 0.4, -(a['pos'][2] + 1.0) / 2), A.mat('reverbere_#1f4f47', P.hexc('#1f4f47'), 0.35, 0.3), 12, parent=o)
        elif typ == 'smartphone':   # téléphone (ép. 8) : "vues": [[frac, vue], ...], "allume": [[touche, début, fin, couleur], ...], "debout": angle
            TL = X4.smartphone(nom, a['pos'], a.get('cap', 0), a.get('taille', 1.0), a.get('vues', [[0, {}]]), a.get('couleur', '#8e63c7'), a.get('debout', 0.0)); _options(i, p, a, TL[0], face=False)
            for q, (o, f0) in enumerate(TL[1]): PROPS_ANIM.setdefault(i, []).append(('visible', o, (f0, TL[1][q + 1][1] if q + 1 < len(TL[1]) else 9)))
            for q, al in enumerate(a.get('allume', ())):
                for o in X4.allume(f'{nom}_al{q}', TL, al[0], al[3] if len(al) > 3 else '#ffd23c'): PROPS_ANIM.setdefault(i, []).append(('visible', o, (al[1], al[2])))
        elif typ in ('gomme', 'pois', 'bille', 'main_pouce', 'boite_ouverte'):
            _options(i, p, a, getattr(X4, typ)(nom, a['pos'], **{k_: a[k_] for k_ in ('cap', 'paume', 'peau', 'manche') if k_ in a}, t=a.get('taille', 1.0)), face=False)
            if 'tourne' in a: PROPS_ANIM.setdefault(i, []).append(('tourne', bpy.data.objects[nom], a['tourne']))
        elif typ in ('regle', 'ombre', 'poteau_boite'): _options(i, p, a, getattr(X4, typ)(nom, a['pos'], **({'haut': a['haut']} if 'haut' in a else {})), face=False)
        elif typ == 'nuee': PROPS_ANIM.setdefault(i, []).append(('nuee', X5.nuee(nom, a['pos'], a['dims'], a.get('n', 40), a.get('taille', 1.0), i * 7 + k, a.get('vitesse', 3.2), a.get('genre', 'papier')), None))   # papiers ou neige
        elif typ in ('bol_pose', 'croissant_pose', 'epinards', 'papier', 'miroir_pied'):
            o = X5.feuille_volante(nom, a.get('texte', ''), a['pos'], a.get('taille', 1.0)) if typ == 'papier' else X5.miroir_pied(nom, a['pos'], a.get('cap', 180)) if typ == 'miroir_pied' else getattr(X5, typ)(nom, a['pos'], a.get('taille', 1.0))
            if 'cap' in a: o.rotation_euler.z = math.radians(a['cap'])
            _options(i, p, a, o, face=False)
            if 'tourne' in a: PROPS_ANIM.setdefault(i, []).append(('tourne', o, a['tourne']))
        elif typ in ('gateau', 'table', 'roses_sol', 'bouquet', 'micro_pied', 'projecteur', 'avis', 'pigeon_valise', 'nacelle'):   # ép. 10 (lieux6) : options passées telles quelles
            o = getattr(X6, typ)(nom, a['pos'], **{k_: v_ for k_, v_ in a.items() if k_ in ('cap', 't', 'r', 'h', 'n', 'graine', 'dims', 'allume', 'couleur', 'coul', 'entame')}); _options(i, p, a, o, face=False)
            if 'tourne' in a: PROPS_ANIM.setdefault(i, []).append(('tourne', o, a['tourne']))
        elif typ == 'chat':   # "non": true = il secoue la tête ; "tete": [x, y, z] en degrés (valeur ou clés)
            o, T = X6.chat(nom, a['pos'], a.get('cap', 180), a.get('t', 1.0)); _options(i, p, a, o, face=False); PROPS_ANIM.setdefault(i, []).append(('chat', T, a))
        elif typ == 'boites': _options(i, p, a, SO.boites_neuves(nom, a.get('n', 3), pos=a['pos']), face=False)
        else: raise SystemExit('accessoire inconnu ' + typ)
    PROPS[i] = dans_collection(f'props_{i}', avant)
    for k, a in enumerate(p['props']):   # "echelle": accessoire réduit (gerbe de poussière, éclat, feuille) dans un plan au ras du sol
        o = bpy.data.objects.get(f'prop{i}_{k}')
        if o and a.get('echelle'): o.scale = [v * a['echelle'] for v in o.scale]; o['k'] = a['echelle']


def interp0(v): return v['cles'][0][1] if isinstance(v, dict) else v[0][1] if isinstance(v, list) and isinstance(v[0], list) else (v[0] if isinstance(v, list) else v)


SEUL_LIEU = [x for x in os.environ.get('SEUL_LIEU', '').split(',') if x]   # SEUL_LIEU=classe,grenier : ne construit et ne rend que les plans de ces lieux (moins de mémoire par processus)
for i, p in enumerate(plans):
    p['_i'] = i
    if SEUL_LIEU and p['lieu'] not in SEUL_LIEU: continue
    construire_lieu(p['lieu'])
    for d in p['persos']: perso(d)
    construire_props(i, p)
STATUES = {d['id'] for p in plans for d in p['persos'] if 'fige' in d or 'fige_a' in d}
for pid in STATUES & set(PERSOS): X3.rendre_petrifiable(PERSOS[pid])
cam, cible = K.camera((0, 0, 5), (0, -10, 5), focale=35, fstop=1.6)
MINI = {str(p['_i']): p['mini'] for p in plans if p.get('mini')}
cam.data.clip_start = 0.004
for o, (sx, sy, D), foc, fy in HUD:  # étiquettes fixes à l'écran : enfants de la caméra (face +Y du panneau, -Y de la bulle, vers l'objectif)
    from mathutils import Matrix
    kp = MINI.get(o.name.split('_')[0][4:], 1.0); D *= kp; o['k'] = kp; o.scale = (kp, kp, kp)   # plan « mini » : même étiquette, plus petite et plus près de la caméra
    hh = D * 12 / foc; hw = hh * 9 / 16; o.parent = cam
    o.matrix_parent_inverse = Matrix.Identity(4); o.location = (sx * hw, sy * hh, -D); o.rotation_euler = Matrix(((-fy, 0, 0), (0, 0, 1), (0, fy, 0))).to_euler()
LOOK_COURANT = [None]
def appliquer_look(lk):
    if LOOK_COURANT[0] == lk: return
    K.monde(lk); K.compositeur(lk); LOOK_COURANT[0] = lk
    # en intérieur, le soleil ne doit pas traverser les murs : on le coupe
    for o in sc.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.hide_render = lk.startswith(('interieur', 'grenier', 'classe'))


# ---- interpolation
def lisse(f): return f * f * (3 - 2 * f)
def chemin(cles, f):
    """Trajet continu par des clés [[frac, vecteur], ...] : tangentes de Catmull-Rom bornées, départ et arrivée en douceur, vrai arrêt sur un
    palier (deux clés de même valeur). Avec deux clés, c'est le même fondu que [debut, fin]."""
    n = len(cles); T = [c[0] for c in cles]; V = [c[1] for c in cles]; d = len(V[0])
    if f <= T[0]: return V[0]
    if f >= T[-1]: return V[-1]
    def tang(i):   # tangente bornée (pas de dépassement ni de retour en arrière) : nulle sur un palier ou un rebroussement
        if i == 0 or i == n - 1: return [0.0] * d
        out = []
        for k in range(d):
            s0 = (V[i][k] - V[i - 1][k]) / max(1e-6, T[i] - T[i - 1]); s1 = (V[i + 1][k] - V[i][k]) / max(1e-6, T[i + 1] - T[i])
            if s0 * s1 <= 0: out.append(0.0)
            else:
                lim = 3 * min(abs(s0), abs(s1)); out.append(max(-lim, min(lim, (V[i + 1][k] - V[i - 1][k]) / (T[i + 1] - T[i - 1]))))
        return out
    for i in range(n - 1):
        if f <= T[i + 1]:
            h = T[i + 1] - T[i]; u = (f - T[i]) / max(1e-6, h); m0, m1 = tang(i), tang(i + 1)
            h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
            return [h00 * V[i][k] + h10 * h * m0[k] + h01 * V[i + 1][k] + h11 * h * m1[k] for k in range(d)]
    return V[-1]


def interp(v, f):
    """v = valeur fixe, ou [debut, fin] (vecteurs/nombres), ou [[frac, val], ...] (paliers)."""
    if isinstance(v, (int, float)) or v is None: return v
    if isinstance(v, dict):  # {"cles": [[frac, val], ...]} : passage en douceur d'une clé à la suivante (nombres ou vecteurs)
        c = v['cles']
        if f <= c[0][0]: return c[0][1]
        for (f0, a), (f1, b) in zip(c, c[1:]):
            if f <= f1:
                g = lisse((f - f0) / max(1e-6, f1 - f0))
                return a + (b - a) * g if isinstance(a, (int, float)) else [a[i] + (b[i] - a[i]) * g for i in range(len(a))]
        return c[-1][1]
    if all(isinstance(x, list) and len(x) == 2 and isinstance(x[0], (int, float)) for x in v):  # paliers [[frac, val], ...]
        val = v[0][1]
        for fr, x in v:
            if f >= fr: val = x
        return val
    if isinstance(v[0], list) and len(v) == 2 and all(isinstance(x, list) for x in v):  # [debut, fin]
        a, b = v; g = lisse(f)
        return [a[i] + (b[i] - a[i]) * g for i in range(len(a))]
    return v


def _statue(d, f):
    """(figé ?, fraction du plan où il se fige). « fige »: true = statue de pierre pendant tout le plan (pose de l'instant « fige_t », en secondes) ;
    « fige_a »: frac = il se fige au milieu de son geste."""
    if d.get('fige'): return True, 0.0
    return ('fige_a' in d and f >= d['fige_a']), d.get('fige_a', 0.0)


def expression(d, f, t):
    e = d.get('expr', 'neutre')
    if isinstance(e, list):
        cur = e[0][1]
        for fr, nom in e:
            if f >= fr: cur = nom
        e = cur
    if d.get('parle') and not _statue(d, f)[0] and int(t / 0.14) % 2 == 0:
        e = {'triste': 'parle_triste', 'colere': 'parle_colere', 'furieux': 'parle_colere', 'pleure': 'parle_triste'}.get(e, 'parle')
    elif d.get('cligne', True) and not _statue(d, f)[0]:  # clignement : ~0,13 s toutes les 2,6 à 3,4 s, décalé d'un perso à l'autre
        ph = PERSOS[d['id']].get('phase', 0.0); per = 2.6 + (ph % 0.8)
        if (t + ph) % per < 0.13 and os.path.exists(os.path.join(R.ICI, 'visages', e.split('-')[0] + '_b.png')): e = e.split('-')[0] + '_b'
    return VS.chemin(e)


def teinte(c, f):
    """Couleur de lanterne : None, "#hex", ou paliers [[frac, "#hex"], ...] fondus sur 0,04 du plan (la lanterne vire d'un coup)."""
    if c is None: return None
    if isinstance(c, str): return P.hexc(c)
    cur = P.hexc(c[0][1])
    for fr, h in c:
        if f >= fr:
            k = min(1.0, (f - fr) / 0.04); n = P.hexc(h); cur = tuple(cur[i] + (n[i] - cur[i]) * k for i in range(3))
    return cur


def clignote(t):
    """Ampoule en fin de vie : la lueur saute, s'éteint presque, revient (même dessin pour toutes les images d'un instant donné)."""
    s = math.sin(t * 17.0) + 0.6 * math.sin(t * 41.0 + 1.3) + 0.4 * math.sin(t * 7.3 + 0.5)
    return 1.0 if s > 0.25 else (0.5 if s > -0.35 else 0.12)


SOLS, LUMIERES = {}, {}
def hauteur_sol(lieu, x, y, r):
    from mathutils import Vector
    if lieu not in SOLS: SOLS[lieu] = [o for o in LIEUX[lieu].all_objects if o.type == 'MESH' and any(m in o.name for m in ('paves', '_sol', '_marche', 'tapis', '_tap'))]
    z = 0.0
    for o in SOLS[lieu]:
        inv = o.matrix_world.inverted()
        for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)):
            ok, loc, _, _ = o.ray_cast(inv @ Vector((x + dx, y + dy, 1.5)), inv.to_3x3() @ Vector((0, 0, -1)))
            if ok: z = max(z, (o.matrix_world @ loc).z)
    return z


def poser_plan(p, t):
    f = max(0.0, min(1.0, (t - p['t0']) / max(1e-6, p['t1'] - p['t0'])))
    appliquer_look(p.get('look', 'dore'))
    for nom, col in LIEUX.items(): col.hide_render = nom != p['lieu']
    for i, col in PROPS.items(): col.hide_render = i != p['_i']
    if p['lieu'] not in LUMIERES: LUMIERES[p['lieu']] = [(o.data, o.data.energy) for o in LIEUX[p['lieu']].all_objects if o.type == 'LIGHT']
    for li, e0 in LUMIERES[p['lieu']]: li.energy = e0 * p.get('lum', 1.0)   # "lum": 0.1 = la même pièce, la nuit
    ids = {d['id'] for d in p['persos']}
    for pid, Pj in PERSOS.items(): Pj['col'].hide_render = pid not in ids
    f_plan, t_plan = f, t
    for d in p['persos']:
        Pj = PERSOS[d['id']]; f, t = f_plan, t_plan; fige, ff = _statue(d, f)
        if Pj.get('pierre') is not None:   # la pierre gagne tout le corps en un dixième de seconde
            v = 0.0 if not fige else 1.0 if d.get('fige') else min(1.0, 0.25 + (t - p['t0'] - ff * (p['t1'] - p['t0'])) / 0.1)
            if v != Pj['pierre']:
                for o in Pj['col'].all_objects: o['fige'] = float(v); o.update_tag()
                Pj['pierre'] = v
        visage_f, visage_t = f, t
        if d.get('fige'): f, t = d.get('fige_f', 0.5), d.get('fige_t', 0.0)
        elif fige: f, t = ff, p['t0'] + ff * (p['t1'] - p['t0'])
        pos = d['pos']; trajet = isinstance(pos, dict); marche = trajet or isinstance(pos[0], list); bouge = False
        if trajet:  # trajet à clés : on marche sur le dernier tronçon entamé, on s'arrête aux paliers
            x, y = interp(pos, f); seg = None
            for (f0, a), (f1, b) in zip(pos['cles'], pos['cles'][1:]):
                if (a[0] != b[0] or a[1] != b[1]) and (seg is None or f >= f0): seg = (a, b, f0, f1)
            a, b, f0, f1 = seg; cap = math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1])); bouge = f0 < f < f1
        elif marche:
            a, b = pos; g = f if d.get('lineaire') else lisse(f)
            x, y = a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g
            cap = math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1])); bouge = f not in (0.0, 1.0)
        else: x, y = pos; cap = 0
        if 'cap' in d: cap = interp(d['cap'], f) if isinstance(d['cap'], dict) else d['cap']
        ec = interp(d.get('echelle', 1.0), f)
        if 'rebond' in d:   # "rebond": [frac, avant, après] : change de taille d'un coup avec un petit dépassement élastique (0,35 s)
            f0, e0, e1 = d['rebond']; u = (f - f0) * (p['t1'] - p['t0']) / 0.35; ec = e0 if u <= 0 else e1 if u >= 1 else e0 + (e1 - e0) * (1 - math.exp(-5 * u) * math.cos(9 * u))
            if e1 < e0:   # on rétrécit : en rapport de tailles (sinon le dépassement passe sous zéro et il disparaît), en 5 images environ puis petit rebond
                u = (f - f0) * (p['t1'] - p['t0']) / 0.6; ec = e0 if u <= 0 else e1 if u >= 1.4 else e0 * (e1 / e0) ** (1 - math.exp(-4 * u) * math.cos(6 * u))
        R.poser(Pj, x, y, cap, max(1e-3, ec)); Pj['_xyc'] = (x, y, cap)
        if d.get('couche'): Pj['root'].rotation_euler = (math.radians(90), 0, math.radians(cap)); Pj['root'].location = (x, y, d['couche'])
        R.changer_visage(Pj, expression(d, visage_f, visage_t))   # le visage d'une statue peut encore changer par paliers (Tom qui rigole)
        R.repos(Pj)
        # buste : penché (valeur, [début, fin] ou paliers), respiration, petit rebond quand il marche ou saute
        pen = d.get('penche', 0.0)
        pen = interp([[pen[0]], [pen[1]]], f)[0] if isinstance(pen, list) and len(pen) == 2 and not isinstance(pen[0], list) else interp(pen, f)
        ph = Pj.get('phase', 0.0); dz = 0.025 * math.sin(t * 2 * math.pi * 0.3 + ph)
        en_marche = marche and bouge and not d.get('glisse'); court = d.get('court'); boite = d.get('boite')   # "glisse" : il avance sans marcher (trottinette)
        cad, amp, bob = (2.9, 46, 0.2) if court else (1.9, 30, 0.09)
        if boite: cad, amp, bob = d.get('boite_cad', 1.15), 26, 0.0   # "boite": "Left Leg" = la jambe qui fait mal : pas court et raide de ce côté, le corps plonge à chaque appui
        if en_marche: pen += 13 if court else 5; dz = bob * abs(math.sin(t * 2 * math.pi * cad + ph))
        saut = d.get('saut')
        if saut: Pj['root'].location.z += saut[0] * abs(math.sin((t - p['t0']) * math.pi * saut[1]))
        if d.get('z'): Pj['root'].location.z += interp(d['z'], f)
        if d.get('au_sol'): Pj['root'].location.z += hauteur_sol(p['lieu'], x, y, 0.35 * ec)   # posé sur le vrai dessus des pavés (à petite échelle, 0,2 stud d'écart se voit)
        cote_b = 0.0
        if en_marche and boite:
            sg = -1 if boite == 'Left Leg' else 1; u = math.sin(t * 2 * math.pi * cad + ph); appui = max(0.0, u) ** 0.7   # u > 0 : appui sur la mauvaise jambe
            cote_b = sg * 13 * appui; dz = -0.02 - 0.20 * appui; pen += 6 * appui
        if not d.get('couche'): R.pencher(Pj, pen, interp(d.get('cote', 0.0), f) + cote_b, interp(d.get('tourne', 0.0), f), dz)
        if en_marche and boite: Pj['root'].location.z += 0.10 * (1 - appui)
        if en_marche:
            s = math.sin(t * 2 * math.pi * cad + ph) * amp; kb = 1.0 if court else 0.7
            if boite:
                kl, kr = (0.45, 1.0) if boite == 'Left Leg' else (1.0, 0.45); s = s if boite == 'Right Leg' else -s
                R.articuler(Pj, 'Left Leg', x=s * kl + pen, y=-cote_b); R.articuler(Pj, 'Right Leg', x=-s * kr + pen, y=-cote_b)
            else: R.articuler(Pj, 'Left Leg', x=s + pen); R.articuler(Pj, 'Right Leg', x=-s + pen)
            R.articuler(Pj, 'Left Arm', x=-s * kb, z=-1); R.articuler(Pj, 'Right Arm', x=s * kb, z=1)
        elif d.get('assis'):  # assis façon Roblox : jambes à l'horizontale devant soi
            R.articuler(Pj, 'Left Leg', x=86 + pen, z=-3); R.articuler(Pj, 'Right Leg', x=86 + pen, z=3)
        else:
            R.articuler(Pj, 'Left Leg', x=pen); R.articuler(Pj, 'Right Leg', x=pen)
        for part, rot in d.get('jambes', {}).items(): R.articuler(Pj, part, *interp(rot, f))   # "jambes": pose d'une jambe (il lève le pied, tire sur sa chaussure)
        if Pj.get('souliers'): SO.regler_portees(Pj, {k: interp(v, f) for k, v in d.get('grosses', {}).items()}, interp(d.get('bosse', 0.0), f), interp(d.get('nus', []), f) if isinstance(d.get('nus'), dict) else d.get('nus', ()))
        for cle in ('trottinette', 'boites'):
            if Pj.get(cle):
                for o in [Pj[cle]] + list(Pj[cle].children_recursive): o.hide_render = not d.get(cle)
        bras = d.get('bras', {})
        if isinstance(bras, list):  # paliers de poses : [[frac, {"Left Arm": [...]}], ...]
            cur = bras[0][1]
            for fr, bb in bras:
                if f >= fr: cur = bb
            bras = cur
        for part, rot in bras.items(): R.articuler(Pj, part, *interp(rot, f))
        tete = interp(d.get('tete', [0, 0, 0]), f); R.articuler(Pj, 'Head', *tete)
        if Pj.get('cartable'):
            for o in [Pj['cartable']] + list(Pj['cartable'].children_recursive): o.hide_render = bool(d.get('sans_cartable'))
        for o in Pj.get('choco', ()): o.hide_render = not d.get('chocolat')
        for o in Pj.get('echarpe_objs', ()): o.hide_render = bool(d.get('sans_echarpe'))
        for o in Pj.get('cordon', ()): o.hide_render = not d.get('cordon')
        for nom_o, ro in Pj.get('main_d', {}).items():
            for o in [ro] + list(ro.children_recursive): o.hide_render = d.get('main_d') != nom_o
        for tx, ro in Pj.get('fronts', {}).items():
            vu = d.get('front') == tx and X5.animer_front(ro, d, t_plan, p['t0'], p['t1'], f)
            for o in ro.children_recursive: o.hide_render = not vu
        for g, ro in Pj.get('chapeaux', {}).items():
            lv = interp(d.get('leve', 0.0), f); ro.location = (0.25 * lv, 0.1 * lv, 1.35 * lv); ro.rotation_euler = (math.radians(-14 * lv), math.radians(16 * lv), 0)
            for o in ro.children_recursive: o.hide_render = d.get('chapeau') != g
        if Pj.get('oreilles'): A.regler_lueur(Pj['oreilles'], interp(d.get('oreilles', 0.0), f))
        if d['id'] in LANTERNES:
            if LANTERNES[d['id']].get('prise') is not None:   # "lanterne_droite": true = tenue de la main droite pendant ce plan (plan à deux : le bras côté caméra ne cache plus le visage)
                LANTERNES[d['id']]['prise'].parent = Pj['parts']['Right Arm' if d.get('lanterne_droite') else 'Left Arm']
            peinte = d.get('lanterne_peinte')   # "#hex" : la monture de la lanterne est peinte de cette couleur pendant ce plan
            if peinte != Pj.get('_peinte'):
                for o in LANTERNES[d['id']]['objs']:
                    if o.type != 'MESH' or o.name.endswith('_verre') or not o.data.materials: continue
                    if 'mat0' not in o: o['mat0'] = o.data.materials[0].name
                    if o['mat0'] in ('laiton_lanterne', 'laiton_fonce'):
                        o.data.materials[0] = P.mat('lanterne_peinte_' + peinte + o['mat0'], tuple(c * (1.0 if o['mat0'] == 'laiton_lanterne' else 0.6) for c in P.hexc(peinte)), 0.55) if peinte else bpy.data.materials[o['mat0']]
                Pj['_peinte'] = peinte
            v = interp(d.get('lanterne', 0.0), f) * (clignote(t) if d.get('lanterne_clignote') else 1.0)
            X.allumer(LANTERNES[d['id']], v, t, d.get('lanterne_lum', 1.0), teinte(d.get('lanterne_couleur'), f))   # lanterne_lum : éclaire plus fort (crépuscule) ; lanterne_couleur : "#hex" ou [[frac, "#hex"], ...]
            for o in LANTERNES[d['id']]['objs']: o.hide_render = bool(d.get('sans_lanterne'))   # lanterne posée ailleurs pendant ce plan
    f, t = f_plan, t_plan
    if V.GRANDE.get('lan'):  # la Grande Lanterne de la tour : allumée doucement par défaut, "grande": valeur ou clés pour la faire flamboyer
        X.allumer(V.GRANDE['lan'], interp(p.get('grande', 1.0), f), t, p.get('grande_lum', 40.0))
    if X.GRENIER.get('lan') and p['lieu'] == 'grenier':  # lanterne de chevet du grenier : "chevet" (0,55 par défaut), "chevet_couleur", "chevet_clignote"
        v = interp(p.get('chevet', 0.55), f) * (clignote(t) if p.get('chevet_clignote') else 1.0); c = teinte(p.get('chevet_couleur'), f)
        X.allumer(X.GRENIER['lan'], v, t, 1.0, c); X.GRENIER['lan']['lum'].energy = 700 * v / 0.55; X.GRENIER['chaud'].energy = 520 * v / 0.55
        X.GRENIER['chaud'].color = P.hexc('#ffc27a') if c is None else tuple(0.4 + 0.6 * x for x in c)
    if X.GRENIER.get('vitre_jour') and p['lieu'] == 'grenier':  # "jour": true = la chambre en plein jour (ciel clair à la fenêtre, soleil à la place de la lune, réveil du matin)
        jour = bool(p.get('jour')); G = X.GRENIER
        G['vitre_jour'].hide_render = not jour; G['vitre_nuit'].hide_render = jour
        for o in G['reveil_jour']: o.hide_render = not jour
        for o in G['reveil_nuit']: o.hide_render = jour
        G['spot'].color = P.hexc('#fff0d2' if jour else '#9dbcff'); G['fenetre'].color = P.hexc('#fff4e0' if jour else '#8aa6ea'); G['debouche'].color = P.hexc('#fff8ee' if jour else '#7f98dc')
    if p['lieu'] in X2.PORTES: X2.PORTES[p['lieu']].rotation_euler = (0, 0, math.radians(interp(p.get('porte', 0.0), f)))   # "porte": angle d'ouverture (valeur ou clés)
    if p['lieu'] == 'foire': X6.tourner(p.get('roue', t * 9.0))
    if p['lieu'] == 'infirmerie': X2.TOISE['curseur'].location.z = interp(p.get('toise', 6.6), f)
    for typ, o, v in PROPS_ANIM.get(p['_i'], ()):
        if typ == 'lanterne': X.allumer(o, interp(v['allumee'], f) * (clignote(t) if v.get('clignote') else 1.0), t, v.get('lum', 1.0), teinte(v.get('couleur'), f))
        elif typ == 'trajet': o.location = chemin(v['cles'], f)
        elif typ == 'fin':
            if f >= v: o.scale = (0, 0, 0)
        elif typ == 'lumiere': o.energy = interp(v, f)
        elif typ == 'tourne': o.rotation_euler = tuple(math.radians(x) for x in interp(v, f))
        elif typ == 'tourne_z': o.rotation_euler = (0, 0, math.radians(interp(v, f)))
        elif typ == 'picore': u = (t * 1.3 + v) % 2.2; o.rotation_euler.x = math.radians(-26 * max(0.0, math.sin(u * 9)) if u < 0.7 else 0.0); o.rotation_euler.z += 0.0
        elif typ == 'taille': k = interp(v, f); o.scale = (k, k, k)
        elif typ == 'caillou_ch': SO.regler(o, max(1e-3, interp(v, f)))
        elif typ == 'gerbe': SO.animer_gerbe(o, t - p['t0'] - v * (p['t1'] - p['t0']))
        elif typ == 'lueur': A.regler_lueur(o, interp(v['v'], f) * (clignote(t) if v.get('clignote') else 1.0))
        elif typ == 'clone':
            from mathutils import Matrix
            Pd = PERSOS[v['de']]; x0, y0, c0 = Pd.get('_xyc') or (*Pd['root'].location[:2], math.degrees(Pd['root'].rotation_euler.z)); e = v.get('echelle', 1.0)   # modèle absent du plan et jamais posé par ce processus (relance en plein plan)
            o.matrix_world = Matrix.Translation((v['pos'][0], v['pos'][1], 0)) @ Matrix.Rotation(math.radians(v.get('cap', 0)), 4, 'Z') @ Matrix.Scale(e, 4) @ Matrix.Rotation(-math.radians(c0), 4, 'Z') @ Matrix.Translation((-x0, -y0, 0))
        elif typ == 'chat': tt_ = interp(v.get('tete', [0, 0, 0]), f); o.rotation_euler = (math.radians(tt_[0]), math.radians(tt_[1]), math.radians(tt_[2] + (30 * math.sin((t - p['t0']) * 9.5) if v.get('non') else 0)))
        elif typ == 'nuee': X5.animer_nuee(o, t)
        elif typ == 'lucioles': X.animer_lucioles(o, t)
        elif typ == 'particules': A.animer_particules(o, t, p['t0'])
        elif typ == 'onde': A.animer_onde(o, f, v)
        elif typ == 'flotte': o.location.z = v[0] + v[1] * math.sin(t * 3.8)
        elif typ == 'eclat':
            g = (f - v[0]) / max(1e-6, v[1]); k = (math.sin(math.pi * g) ** 0.7 if 0 < g < 1 else 0.0) * o.get('k', 1.0); o.scale = (k, k, k)
        elif typ == 'pop':  # surgit avec un petit rebond
            g = (f - v) / 0.09; k = 0.0 if g < 0 else (1.0 if g > 1.6 else min(1.18, g * 1.18) if g < 1 else 1.18 - 0.18 * (g - 1) / 0.6)
            k *= o.get('k', 1.0); o.scale = (k, k, k)
        elif typ == 'visible': o.hide_render = not v[0] <= f < v[1]
    c = p['cam']
    if 'cles' in c:  # trajet de caméra en plusieurs étapes : [[frac, [pos, vise]], ...]
        pos = chemin([[k[0], k[1][0]] for k in c['cles']], f); vise = chemin([[k[0], k[1][1]] for k in c['cles']], f)
    else:
        pos = interp([c['de'][0], c['a'][0]], f) if 'a' in c else c['de'][0]
        vise = interp([c['de'][1], c['a'][1]], f) if 'a' in c else c['de'][1]
    if 'a' not in c and 'cles' not in c and c.get('avance', 0.035):  # plan fixe : très lente avancée (l'image respire)
        g = c.get('avance', 0.035) * f; pos = [pos[i] + (vise[i] - pos[i]) * g for i in range(3)]
    if 'secousse' in p:   # "secousse": [frac, amplitude en studs] : la caméra tremble quand la chaussure géante retombe
        u = (f - p['secousse'][0]) * (p['t1'] - p['t0'])
        if u >= 0: w = p['secousse'][1] * math.exp(-7 * u); pos = [pos[0] + 0.5 * w * math.sin(u * 61), pos[1], pos[2] + w * math.sin(u * 74 + 0.6)]
    cam.location = pos; cible.location = vise
    for d in p['persos']:   # "accroche": {"a": perso, "part": "Torso", "pos": [x, y, z], "rot": [x, y, z], "balance": degrés} : pendu à un autre (le porte-clés sur le sac)
        if 'accroche' not in d: continue
        from mathutils import Matrix, Vector
        q = d['accroche']; bpy.context.view_layer.update(); pw = PERSOS[q['a']]['parts'][q.get('part', 'Torso')].matrix_world; tt = t - p['t0']
        ba = q.get('balance', 0.0); loc = pw @ Vector(interp(q['pos'], f)); e_ = interp(d.get('echelle', 1.0), f); hz = q.get('haut', 6.3) * e_
        rot = Matrix.Rotation(math.atan2(pw[1][0], pw[0][0]) + math.radians(q.get('cap', 0)), 4, 'Z') @ Matrix.Rotation(math.radians(ba * math.sin(tt * 6.6)), 4, 'Y') @ Matrix.Rotation(math.radians(0.5 * ba * math.sin(tt * 5.1 + 1)), 4, 'X')
        PERSOS[d['id']]['root'].matrix_world = Matrix.Translation(loc) @ rot @ Matrix.Translation((0, 0, -hz)) @ Matrix.Scale(e_, 4)
    suivis = [x for x in PROPS_ANIM.get(p['_i'], ()) if x[0] == 'suit']
    if suivis:  # accessoires accrochés à une lanterne tenue en main : on lit sa vraie position (contraintes) à cette image
        from mathutils import Vector
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        av = (Vector(vise) - Vector(pos)).normalized(); dr = av.cross(Vector((0, 0, 1))).normalized(); ht = dr.cross(av)
        for _, o, (pid, dx, dz, dn) in suivis:
            lan = LANTERNES[pid]; ctr = lan['root'].evaluated_get(dg).matrix_world.translation + Vector((0, 0, -1.24 * lan['mat'].get('t', 1.0)))
            o.location = ctr + dr * dx + ht * dz - av * dn
    cam.data.lens = interp(c.get('focale', 35), f); cam.data.dof.use_dof = c.get('fstop', 1.6) > 0; cam.data.dof.aperture_fstop = max(0.1, c.get('fstop', 1.6))


def rendre(p, t, chemin):
    """Rend l'image. Ép. 10 : plan["fantome"] = opacité (valeur ou clés) des persos et accessoires marqués "fantome": true ; on mélange deux rendus, avec et sans
    eux (une vraie transparence Eevee coûte 4 à 6 fois plus et laisse voir l'intérieur du corps)."""
    a = 1.0
    if 'fantome' in p: a = interp(p['fantome'], max(0.0, min(1.0, (t - p['t0']) / max(1e-6, p['t1'] - p['t0']))))
    def sans():
        for d in p['persos']:
            if d.get('fantome'): PERSOS[d['id']]['col'].hide_render = True
        for k, q in enumerate(p.get('props') or ()):
            if q.get('fantome'):
                o = bpy.data.objects[f"prop{p['_i']}_{k}"]
                for x in [o] + list(o.children_recursive): x.hide_render = True
    def avec():
        for k, q in enumerate(p.get('props') or ()):
            if q.get('fantome'):
                o = bpy.data.objects[f"prop{p['_i']}_{k}"]
                for x in [o] + list(o.children_recursive): x.hide_render = False
    avec()
    if a >= 0.995: sc.render.filepath = chemin; bpy.ops.render.render(write_still=True); return
    if a <= 0.005: sans(); sc.render.filepath = chemin; bpy.ops.render.render(write_still=True); avec(); return
    from PIL import Image
    tA, tB = (f'/tmp/fant_{os.getpid()}_{x}.png' for x in 'AB')
    sc.render.filepath = tA; bpy.ops.render.render(write_still=True); sans(); sc.render.filepath = tB; bpy.ops.render.render(write_still=True); avec()
    import numpy as np
    from PIL import ImageFilter
    A_, B_ = (np.asarray(Image.open(x).convert('RGB'), dtype='float32') for x in (tA, tB)); m = np.clip((np.abs(A_ - B_).max(2) - 6) / 24, 0, 1)   # silhouette du fantôme
    m = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.6)), dtype='float32')[..., None] / 255
    O = B_ + a * (A_ - B_); k = m * min(1.0, (1 - a) * 1.6) * 0.30 * (1 - B_.mean(2, keepdims=True) / 255) ** 1.5; O = O + k * (np.array([170, 205, 255], 'float32') - O)   # lueur pâle sur fond sombre, sinon un perso foncé disparaît tout à fait
    Image.fromarray(np.clip(O + 0.5, 0, 255).astype('uint8')).save(chemin)


def plan_a(t):
    for p in plans:
        if p['t0'] <= t < p['t1']: return p
    return plans[-1]


# ---- rendu
if UNE is not None:  # UNE=3 : une image de contrôle du plan 3 ; UNE=all : une image par plan (scène construite une seule fois)
    fracs = [float(x) for x in os.environ.get('FRAC', '0.5').split(',')]   # FRAC=0.06,0.5,0.94 : plusieurs moments du plan (suffixes _a, _b, _c)
    for n_p in (range(len(plans)) if UNE == 'all' else [int(u) for u in UNE.split(',')]):
        if SEUL_LIEU and plans[n_p]['lieu'] not in SEUL_LIEU: continue
        for k, fr in enumerate(fracs):
            p = plans[n_p]; t = p['t0'] + (p['t1'] - p['t0']) * fr
            try: poser_plan(p, t)
            except Exception as err: print('PLAN EN ERREUR', n_p, fr, repr(err), flush=True); continue   # contrôle : les autres plans sortent quand même
            sc.render.filepath = f"{dossier}/controle_plan{n_p:02d}{os.environ.get('SUFFIXE', '')}{'_' + 'abcdefgh'[k] if len(fracs) > 1 else ''}.png"
            if os.environ.get('RAYON'):   # RAYON=0.2,0.13[;x,y] : nomme l'objet visible à cet endroit du cadre (fractions depuis le coin haut gauche)
                bpy.context.view_layer.update(); cm = sc.camera; tr, br, bl, tl = cm.data.view_frame(scene=sc); o = cm.matrix_world.translation
                for q in os.environ['RAYON'].split(';'):
                    rx, ry = [float(v) for v in q.split(',')]; d = (cm.matrix_world @ (tl + (tr - tl) * rx + (bl - tl) * ry) - o).normalized()
                    hit, loc, nrm, idx, ob, mw = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), o, d)
                    print('RAYON', q, ob.name if ob else None, [round(v, 2) for v in loc], 'caméra', [round(v, 2) for v in o], flush=True)
                continue
            t0 = time.time(); rendre(p, t, sc.render.filepath); print('plan', n_p, fr, 'rendu', round(time.time() - t0, 1), 's', flush=True)
    sys.exit()

N = int(duree * FPS)
images = list(range(int(os.environ.get('DEBUT', 0)), N, PAS))   # DEBUT=1 PAS=2 : les images impaires (un second processus en parallèle)
if os.environ.get('TRANCHE'):   # TRANCHE=k,n : ce processus ne rend que la k-ième part de n (plusieurs processus sur le même dossier)
    k_t, n_t = [int(v) for v in os.environ['TRANCHE'].split(',')]; images = [i for i in images if i % n_t == k_t]
if SEUL_LIEU: images = [i for i in images if plan_a(i / FPS)['lieu'] in SEUL_LIEU]
restantes = [i for i in images if not os.path.exists(f'{dossier}/img/f{i:05d}.png')]
print(len(images), 'images,', len(restantes), 'à rendre')
t0 = time.time()
for k, i in enumerate(restantes):
    f_img = f'{dossier}/img/f{i:05d}.png'
    if os.path.exists(f_img): continue   # rendue entre-temps par un autre processus
    if os.environ.get('VERROUS'):   # VERROUS=1 : file d'attente partagée, chaque processus réserve son image (fichier .verrou) avant de la rendre
        try: os.close(os.open(f_img + '.verrou', os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        except FileExistsError: continue
    t = i / FPS; poser_plan(plan_a(t), t); rendre(plan_a(t), t, f_img)
    if k % 10 == 0: print(f'{k}/{len(restantes)}  {round((time.time() - t0) / (k + 1), 1)} s/image', flush=True)

if os.environ.get('SANS_ASSEMBLAGE'): sys.exit()   # rendu réparti sur plusieurs processus : l'assemblage se fait à part
assembler()
