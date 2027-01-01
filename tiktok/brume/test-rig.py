# Clip test des persos articulés (10 s) : marche main dans la main, arrivée, câlin, gros plan émotion.
import json
A = lambda de, a: {"de": de, "a": a}
M = "/tmp/rig/minutage-test.json"
json.dump({"duree": 11.0, "scenes": [{"a": 0}], "mots": []}, open(M, "w"))
B = dict(pres=1 * 3 + 2, loin=9 * 2.4 + 6)
plans = [
 # main dans la main, caméra 3/4 avant qui suit
 {"scene": 0, "poids": 3.6, "lieu": "rue", "cam": {"p": [2.0, 1.15, -3.3], "v": [0.25, 0.85, 0], "suit": "lou"}, "brume": B, "persos": [
   {"id": "maman", "pos": A([-4.2, 2.35], [-4.2, -1.05]), "vue": "d", "expr": [[0, "neutre"], [0.4, "sourire"]], "regard": [0.6, 0.5], "bras": [22, 4], "coudes": [8, 12]},
   {"id": "lou", "pos": A([-4.6, 2.2], [-4.6, -1.2]), "vue": "d", "expr": [[0, "neutre"], [0.55, "sourire"]], "regard": [-0.6, -0.3],
    "contacts": [{"main": "d", "avec": "maman", "ancre": "main_g"}]}]},
 # Lou arrive en courant
 {"scene": 0, "poids": 1.8, "lieu": "rue", "cam": {"p": [-1.6, 1.0, -21.7], "v": [-4.5, 0.85, -22.90]}, "brume": B, "focus": 3.1, "persos": [
   {"id": "maman", "pos": [-4.62, -22.45], "vue": "d", "accroupi": A(0, 0.32), "penche": A(0, 12), "expr": [[0, "surpris"], [0.5, "emu"]], "bras": A([4, 4], [20, 40]), "coudes": A([10, 10], [40, 30])},
   {"id": "lou", "pos": A([-4.45, -24.90], [-4.45, -22.78]), "court": True, "expr": "inquiet"}]},
 # câlin par derrière en plan rapproché 3/4 face (comme les comptes de référence : contact serré, deux visages visibles,
 # le bras de maman passe devant Lou, Lou lui tient l'avant-bras)
 {"scene": 0, "poids": 3.0, "lieu": "rue", "cam": {"p": A([-3.0, 1.5, -24.1], [-3.15, 1.47, -23.95]), "v": [-4.78, 1.3, -22.75], "fov": 40}, "brume": B, "focus": 2.1, "persos": [
   {"id": "maman", "pos": [-4.62, -22.45], "vue": "d", "accroupi": 0.45, "penche": A(6, 12), "tete": A(0, 6), "expr": [[0, "emu"], [0.55, "yeux_fermes"]], "brasDevant": 0.4,
    "contacts": [{"main": "d", "avec": "lou", "ancre": "epaule_d", "dec": [70, 90], "poids": A(0.15, 1)}]},
   {"id": "lou", "pos": [-4.797, -22.909], "vue": "d", "teteDevant": 0.6, "tete": A(0, -10), "expr": [[0, "pleure"], [0.6, "soulage"]], "regard": [0.3, 0.2],
    "contacts": [{"main": "d", "avec": "maman", "ancre": "main_d", "dec": [-70, 25], "poids": A(0, 1)}]}]},
 # gros plan sur les deux visages
 {"scene": 0, "poids": 2.1, "lieu": "rue", "cam": {"p": A([-3.75, 1.6, -23.55], [-3.8, 1.6, -23.48]), "v": [-4.76, 1.52, -22.78], "fov": 38}, "brume": B, "focus": 1.15, "persos": [
   {"id": "maman", "pos": [-4.62, -22.45], "vue": "d", "accroupi": 0.45, "penche": 12, "tete": 6, "expr": [[0, "yeux_fermes"], [0.5, "emu"]], "regard": [0.6, 0.6], "brasDevant": 0.4,
    "contacts": [{"main": "d", "avec": "lou", "ancre": "epaule_d", "dec": [70, 90]}]},
   {"id": "lou", "pos": [-4.797, -22.909], "vue": "d", "teteDevant": 0.6, "tete": -10, "expr": [[0, "soulage"], [0.45, "sourire"]], "regard": [0.4, -0.3],
    "contacts": [{"main": "d", "avec": "maman", "ancre": "main_d", "dec": [-70, 25]}]}]},
]
json.dump({"minutage": M, "plans": plans}, open("/tmp/rig/test-rig.json", "w"), ensure_ascii=False)
