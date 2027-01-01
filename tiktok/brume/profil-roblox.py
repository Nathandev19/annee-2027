# Photo de profil du compte Brumeville dans le style Roblox : Lou, son écharpe jaune et sa lanterne allumée, dans la Grand-Rue au crépuscule.
#   python3 profil-roblox.py DOSSIER        écrit DOSSIER/plan.json (une variante par plan) et DOSSIER/minutage.json
#   NO_RT=1 UNE=all FRAC=0.5 python3 ../roblox/episode.py DOSSIER/plan.json DOSSIER/minutage.json DOSSIER 1080 1080 32     image carrée par variante
# TikTok affiche la photo dans un rond : le visage et la lanterne tiennent dans le cercle inscrit (rayon = demi-côté), l'essentiel dans 80 % du diamètre.
# Optique en carré : demi-côté du cadre en studs = d(m) × 3,4 × 12 / focale (capteur vertical de 24 mm).
import json, sys, math, os
M = 3.4
dossier = sys.argv[1]; os.makedirs(dossier, exist_ok=True)


def st(x, y): return [x * M, y * M]
def K(*c): return {"cles": [list(x) for x in c]}
def cam(x, y, cap, d, az=0.0, h=2.3, vh=3.4, f=28, fs=2.4, dr=0.0):
    """Caméra à d mètres du perso, à az degrés de son axe de regard (négatif = du côté de sa main droite), hauteur h, vise la hauteur vh, visée décalée de dr m vers la droite de l'écran."""
    a = math.radians(cap + az)
    return {"de": [[(x - math.sin(a) * d) * M, (y + math.cos(a) * d) * M, h], [(x - math.cos(a) * dr) * M, (y - math.sin(a) * dr) * M, vh]], "focale": f, "fstop": fs}
def lou(**k): return dict(dict(id="lou", avatar="red", sans=["Red Bear Beanie"], echarpe=True, lanterne=1.0, tenue=dict(veste="#b3271f", pantalon="#2d3f63", chaussures="#f1ede4", semelle="#c9c2b4", prenom="LOU")), **k)
def P(look, cam_, persos, **k): return dict({"scene": 0, "poids": 1, "lieu": "place", "look": look, "cam": cam_, "persos": persos}, **k)
def lucioles(x, y, dims=(8.0, 8.0, 8.0), n=34, z=0.3): return {"type": "lucioles", "pos": [x * M, y * M, z], "dims": list(dims), "n": n}


X, Y = 0.0, -54.5     # Lou au milieu de la Grand-Rue, face au nord, juste après l'arbre de -50,5 m : derrière lui la rue, ses guirlandes et la tour de la Grande Lanterne
V = lambda a=135, av=0: {"Left Arm": [av, a, 0]}     # bras gauche levé en diagonale sur le côté : la lanterne pend sous la main, à droite du visage
def essai(expr="emerveille", bras=None, lant=1.2, lum=2, d=3.1, az=-8, h=3.6, vh=4.55, dr=0.22, tete=(4, 0, 8), cap=0, f=50, fs=1.8, cle=3000, echarpe=True, props=(), grande=2.5):
    """Une variante : Lou de face, caméra un peu basse (les guirlandes et le ciel du crépuscule derrière lui), lumière chaude venue du côté de la lanterne."""
    lumiere = {"type": "lumiere", "pos": [(X - 1.0) * M, (Y + 2.0) * M, 6.0], "energie": cle, "couleur": "#ffd6a0", "rayon": 1.6}
    return P("place_crepuscule", cam(X, Y, cap, d, az=az, h=h, vh=vh, f=f, fs=fs, dr=dr),
             [lou(pos=st(X, Y), cap=cap, expr=expr, bras=bras or V(), lanterne=lant, lanterne_lum=lum, tete=list(tete), cligne=False, echarpe=echarpe)], props=[lumiere] + list(props), grande=grande)


def eclats(*pts): return [{"type": "eclat", "pos": [(X + x) * M, (Y + y) * M, z], "taille": t, "apparait": 0.0, "duree": 1.0} for x, y, z, t in pts]   # petites étoiles près de la lanterne (à sa gauche = -X)
JAUNE = [0.72, 0.46, 0.01]     # écharpe plus jaune que dans les épisodes : au crépuscule, le jaune sourd d'origine tire sur le moutarde
ETOILES = eclats((-1.25, 0.25, 4.9, 0.3), (-0.5, 0.45, 2.9, 0.22), (-1.35, 0.1, 3.0, 0.18))
plans = [
    essai(d=2.9, az=0, dr=0.2, fs=1.4, echarpe=JAUNE, props=ETOILES),
    essai(d=2.9, az=-8, dr=0.2, echarpe=JAUNE),
    essai("sourire", d=2.9, az=0, dr=0.2, fs=1.4, echarpe=JAUNE, props=ETOILES),
    essai(d=2.9, az=0, dr=0.2, fs=1.4, echarpe=[0.85, 0.55, 0.03], cle=3500, props=ETOILES),
]
json.dump({"motsCles": [], "plans": plans, "sons": []}, open(os.path.join(dossier, "plan.json"), "w"), ensure_ascii=False, indent=0)
json.dump({"duree": 3.0, "scenes": [{"a": 0.0, "b": 3.0}], "mots": []}, open(os.path.join(dossier, "minutage.json"), "w"))
print(len(plans), "variantes")
