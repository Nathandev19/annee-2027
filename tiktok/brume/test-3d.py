# Clip test persos 3D façon Monsieur Minuit : main dans la main, câlin, gros plans.
import json
A = lambda de, a: {"de": de, "a": a}
M = "/tmp/rig/m-test3d.json"
json.dump({"duree": 11.0, "scenes": [{"a": 0}], "mots": []}, open(M, "w"))
N = dict(pres=3, loin=18)
Z = -22.45
plans = [
 # 1. main dans la main, caméra 3/4 avant qui suit
 {"scene": 0, "poids": 2.4, "lieu": "rue", "ambiance": "nuit", "cam": {"p": [2.0, 1.55, -3.0], "v": [0.3, 1.15, 0], "suit": "lou"}, "brume": N, "persos": [
   {"id": "maman", "pos": A([-4.1, -16.3], [-4.1, -18.5]), "expr": "sourire", "contacts": [{"main": "g", "avec": "lou", "ancre": "main_d", "poids": 0.5}]},
   {"id": "lou", "pos": A([-4.55, -16.3], [-4.55, -18.5]), "expr": "sourire", "tete": [0, -0.3, 0], "contacts": [{"main": "d", "avec": "maman", "ancre": "main_g", "poids": 0.5}]}]},
 # 2. gros plan Lou qui lève les yeux vers maman (en marchant)
 {"scene": 0, "poids": 1.4, "lieu": "rue", "ambiance": "nuit", "cam": {"p": [0.45, 1.42, -1.05], "v": [-0.05, 1.32, 0], "suit": "lou", "fov": 40}, "brume": N, "persos": [
   {"id": "maman", "pos": A([-4.1, -18.5], [-4.1, -19.6]), "expr": "sourire", "contacts": [{"main": "g", "avec": "lou", "ancre": "main_d", "poids": 0.5}]},
   {"id": "lou", "pos": A([-4.55, -18.5], [-4.55, -19.6]), "expr": [[0, "neutre"], [0.4, "sourire"]], "tete": [-0.35, -0.55, 0], "regard": [-0.6, -0.6],
    "contacts": [{"main": "d", "avec": "maman", "ancre": "main_g", "poids": 0.5}]}]},
 # 3. Lou court vers maman accroupie
 {"scene": 0, "poids": 1.8, "lieu": "rue", "ambiance": "nuit", "cam": {"p": [-2.2, 1.45, Z + 0.7], "v": [-4.5, 1.15, Z - 0.7]}, "brume": N, "persos": [
   {"id": "maman", "pos": [-4.55, Z], "vers": "lou", "accroupi": A(0, 0.4), "expr": [[0, "surpris"], [0.5, "emu"]],
    "mainsLoc": A([[-0.22, 0.75, 0.1], [0.22, 0.75, 0.1]], [[-0.3, 0.8, 0.35], [0.3, 0.8, 0.35]])},
   {"id": "lou", "pos": A([-4.55, Z - 2.6], [-4.55, Z - 0.42]), "court": True, "expr": "inquiet"}]},
 # 4. le câlin : les bras font le tour pour de vrai
 {"scene": 0, "poids": 2.8, "lieu": "rue", "ambiance": "nuit", "cam": {"p": A([-2.75, 1.55, Z - 0.1], [-2.85, 1.54, Z - 0.15]), "v": [-4.55, 1.4, Z - 0.18], "fov": 42}, "brume": N, "persos": [
   {"id": "maman", "pos": [-4.55, Z], "vers": "lou", "accroupi": 0.25, "penche": 0.18, "tete": [-0.05, 0.25, 0.28], "expr": [[0, "emu"], [0.5, "yeux_fermes"]],
    "contacts": [{"main": "g", "avec": "lou", "ancre": "dos_d", "dec": [0.02, -0.02, -0.04], "poids": A(0.4, 1)}, {"main": "d", "avec": "lou", "ancre": "dos_g", "dec": [-0.02, 0.06, -0.04], "poids": A(0.4, 1)}]},
   {"id": "lou", "pos": [-4.55, Z - 0.36], "vers": "maman", "penche": 0.12, "tete": [0.1, 0.5, -0.1], "expr": [[0, "pleure"], [0.6, "soulage"]],
    "contacts": [{"main": "g", "avec": "maman", "ancre": "dos_d", "dec": [0, -0.1, -0.03], "poids": A(0.2, 1)}, {"main": "d", "avec": "maman", "ancre": "dos_g", "dec": [0, -0.1, -0.03], "poids": A(0.2, 1)}]}]},
 # 5. gros plan sur maman par-dessus l'épaule de Lou
 {"scene": 0, "poids": 2.6, "lieu": "rue", "ambiance": "nuit", "cam": {"p": A([-3.95, 2.0, Z - 1.35], [-3.98, 1.98, Z - 1.27]), "v": [-4.56, 1.76, Z], "fov": 40}, "brume": N, "focus": 1.0, "persos": [
   {"id": "maman", "pos": [-4.55, Z], "vers": "lou", "accroupi": 0.25, "penche": 0.18, "tete": [-0.05, 0.25, 0.28], "expr": [[0, "yeux_fermes"], [0.45, "emu"]],
    "contacts": [{"main": "g", "avec": "lou", "ancre": "dos_d", "dec": [0.02, -0.02, -0.04]}, {"main": "d", "avec": "lou", "ancre": "dos_g", "dec": [-0.02, 0.06, -0.04]}]},
   {"id": "lou", "pos": [-4.55, Z - 0.36], "vers": "maman", "penche": 0.12, "tete": [0.1, 0.5, -0.1], "expr": "soulage",
    "contacts": [{"main": "g", "avec": "maman", "ancre": "dos_d", "dec": [0, -0.1, -0.03]}, {"main": "d", "avec": "maman", "ancre": "dos_g", "dec": [0, -0.1, -0.03]}]}]},
]
json.dump({"minutage": M, "persos3d": True, "soustitres": "mot", "plans": plans}, open("/tmp/rig/test-3d.json", "w"), ensure_ascii=False)
