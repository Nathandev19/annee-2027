# Clip test des persos articulés (10 s) : marche main dans la main, arrivée, câlin, gros plan émotion.
import json
A = lambda de, a: {"de": de, "a": a}
M = "/tmp/rig/minutage-test.json"
json.dump({"duree": 10.5, "scenes": [{"a": 0}], "mots": []}, open(M, "w"))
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
 # câlin : les mains se posent dans le dos
 {"scene": 0, "poids": 2.7, "lieu": "rue", "cam": {"p": [-1.75, 1.0, -21.85], "v": [-4.5, 0.82, -22.70]}, "brume": B, "focus": 3.0, "persos": [
   {"id": "maman", "pos": [-4.62, -22.45], "vue": "d", "accroupi": A(0.32, 0.2), "penche": A(12, 14), "expr": [[0, "emu"], [0.6, "yeux_fermes"]], "brasDevant": 0.25, "devantQue": "main",
    "contacts": [{"main": "d", "avec": "lou", "ancre": "dos", "dec": [-25, 60], "poids": A(0.2, 1)}, {"main": "g", "avec": "lou", "ancre": "dos", "dec": [0, 120], "poids": A(0, 1)}]},
   {"id": "lou", "pos": [-4.45, -22.78], "vue": "g", "penche": A(4, 10), "expr": [[0, "inquiet"], [0.35, "pleure"]], "bras": [0, 0],
    "contacts": [{"main": "d", "avec": "maman", "ancre": "dos", "dec": [10, 30], "poids": A(0, 1)}]}]},
 # gros plan sur maman par-dessus l'épaule de Lou
 {"scene": 0, "poids": 2.4, "lieu": "rue", "cam": {"p": A([-3.0, 2.25, -24.6], [-3.1, 2.2, -24.45]), "v": [-4.62, 1.6, -22.45], "fov": 42}, "brume": B, "focus": 2.9, "persos": [
   {"id": "maman", "pos": [-4.62, -22.45], "vue": "face", "accroupi": 0.2, "penche": 8, "expr": [[0, "yeux_fermes"], [0.45, "emu"]], "regard": [0, 0.2], "brasDevant": 0.35, "devantQue": "main",
    "contacts": [{"main": "g", "avec": "lou", "ancre": "dos", "dec": [-40, 60]}, {"main": "d", "avec": "lou", "ancre": "dos", "dec": [50, 10]}]},
   {"id": "lou", "pos": [-4.5, -22.66], "vue": "dos", "bras": [8, 8]}]},
]
json.dump({"minutage": M, "plans": plans}, open("/tmp/rig/test-rig.json", "w"), ensure_ascii=False)
