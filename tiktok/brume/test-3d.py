# Clip test persos 3D, grammaire Monsieur Minuit : plans de 1,0 à 1,6 s, majorité de gros plans, inserts, nuit bleue.
import json
A = lambda de, a: {"de": de, "a": a}
M = "/tmp/rig/m-test3d.json"
DUR = [1.6, 1.4, 1.3, 1.3, 1.5, 1.6, 1.4, 0.9]
json.dump({"duree": sum(DUR), "scenes": [{"a": 0}], "mots": []}, open(M, "w"))
N = dict(pres=2, loin=14)
T = [sum(DUR[:i]) for i in range(len(DUR) + 1)]
V = 0.85  # m/s
z0 = -14.2
zl = lambda t: z0 - V * t          # Lou et maman marchent vers -z
Z = -22.45                          # lieu du câlin
def marcheurs(i, **kw):
    a, b = T[i], T[i + 1]
    lou = {"id": "lou", "pos": A([-4.55, zl(a)], [-4.55, zl(b)]), "expr": "sourire", "contacts": [{"main": "d", "avec": "maman", "ancre": "main_g", "milieu": True, "part": 0.8, "leve": 0.0, "poids": kw.get("pl", 1)}]}
    mam = {"id": "maman", "pos": A([-4.05, zl(a) - 0.05], [-4.05, zl(b) - 0.05]), "expr": "sourire", "contacts": [{"main": "g", "avec": "lou", "ancre": "main_d", "milieu": True, "part": 0.2, "leve": 0.0, "poids": kw.get("pm", 1)}]}
    lou.update(kw.get("lou", {})); mam.update(kw.get("mam", {}))
    return [mam, lou]
P = lambda i, cam, persos, **k: dict({"scene": 0, "poids": DUR[i], "lieu": "rue", "ambiance": "nuit", "cam": cam, "brume": N, "persos": persos}, **k)
plans = [
 # 1. plan large : la rue la nuit, les deux qui avancent sous le lampadaire
 P(0, {"p": A([-1.2, 2.3, -20.5], [-1.3, 2.25, -20.2]), "v": [-4.2, 0.9, -15.2], "fov": 50}, marcheurs(0), focus=6, flou=0.5),
 # 2. insert : la main de Lou attrape celle de maman
 P(1, {"p": [0.6, 1.0, -1.1], "v": [0.25, 0.9, 0.0], "suit": "lou", "fov": 30}, marcheurs(1, pl=A(0, 1), pm=A(0, 1)), focus=0.6),
 # 3. gros plan Lou qui lève les yeux
 P(2, {"p": [0.25, 1.32, -0.75], "v": [0.02, 1.4, 0], "suit": "lou", "fov": 40}, marcheurs(2, lou={"tete": [-0.35, -0.45, 0], "regard": [-0.5, -0.7], "expr": [[0, "neutre"], [0.4, "sourire"]]}), focus=0.75),
 # 4. gros plan maman qui le regarde
 P(3, {"p": [0.05, 1.7, -0.8], "v": [0.5, 1.83, -0.05], "suit": "lou", "fov": 40}, marcheurs(3, mam={"tete": [0.3, 0.45, 0], "regard": [0.5, 0.6]}), focus=0.95),
 # 5. Lou court vers maman accroupie (plan moyen, de côté)
 P(4, {"p": [-2.3, 1.4, Z + 0.1], "v": [-4.55, 1.1, Z - 0.45], "fov": 46}, [
   {"id": "maman", "pos": [-4.55, Z], "vers": "lou", "accroupi": A(0.05, 0.3), "expr": [[0, "surpris"], [0.5, "emu"]],
    "mainsLoc": A({"g": [-0.24, 0.75, 0.12], "d": [0.24, 0.75, 0.12]}, {"g": [-0.32, 0.9, 0.42], "d": [0.32, 0.9, 0.42]})},
   {"id": "lou", "pos": A([-4.55, Z - 2.3], [-4.55, Z - 0.38]), "court": True, "expr": "pleure"}], focus=2.1),
 # 6. le câlin, rapproché de côté
 P(5, {"p": A([-3.1, 1.35, Z - 0.05], [-3.2, 1.33, Z - 0.1]), "v": [-4.55, 1.25, Z - 0.18], "fov": 40}, [
   {"id": "maman", "pos": [-4.55, Z], "vers": "lou", "genoux": 1, "penche": 0.05, "tete": [-0.05, -0.4, 0.22], "expr": [[0, "emu"], [0.6, "yeux_fermes"]],
    "contacts": [{"main": "g", "avec": "lou", "ancre": "dos_d", "dec": [0.02, -0.02, -0.04], "poids": A(0.5, 1)}, {"main": "d", "avec": "lou", "ancre": "dos_g", "dec": [-0.02, 0.06, -0.04], "poids": A(0.5, 1)}]},
   {"id": "lou", "pos": [-4.55, Z - 0.34], "vers": "maman", "penche": 0.05, "tete": [0.1, 0.5, -0.1], "expr": [[0, "pleure"], [0.6, "soulage"]],
    "contacts": [{"main": "g", "avec": "maman", "ancre": "dos_d", "dec": [0, -0.1, -0.03], "poids": A(0.4, 1)}, {"main": "d", "avec": "maman", "ancre": "dos_g", "dec": [0, -0.1, -0.03], "poids": A(0.4, 1)}]}], focus=1.5),
 # 7. gros plan maman par-dessus l'épaule de Lou : une larme
 P(6, {"p": A([-4.12, 1.62, Z - 1.15], [-4.14, 1.61, Z - 1.07]), "v": [-4.56, 1.42, Z], "fov": 36}, None, focus=1.25),
 # 8. gros plan Lou, la joue contre maman
 P(7, {"p": [-4.1, 1.55, Z + 1.0], "v": [-4.53, 1.38, Z - 0.34], "fov": 36}, None, focus=0.85),
]
calin = plans[5]["persos"]
fixe = json.loads(json.dumps(calin))
for o in fixe:
    for c in o.get("contacts", []): c["poids"] = 1
fixe[0]["expr"] = [[0, "yeux_fermes"], [0.4, "emu"]]
fixe[1]["expr"] = "soulage"
fixe[0]["tete"] = [0.05, -0.1, 0.12]
plans[6]["persos"] = fixe
f2 = json.loads(json.dumps(fixe)); f2[1]["tete"] = [0.05, 0.35, 0.15]; f2[0]["tete"] = [0.05, 0.3, -0.2]; f2[1]["expr"] = [[0, "soulage"], [0.5, "yeux_fermes"]]; f2[0]["expr"] = "emu"
plans[7]["persos"] = f2
json.dump({"minutage": M, "persos3d": True, "soustitres": "mot", "horloge": "21:47", "plans": plans}, open("/tmp/rig/test-3d.json", "w"), ensure_ascii=False)
print(T)
