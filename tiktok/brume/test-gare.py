# Clip test « la gare » (ép. 1, phrases 08 à 11, voix Nicolas), grammaire Monsieur Minuit :
# plans de 0,8 à 2 s, ~40 % de gros plans visages, inserts, plans larges, nuit bleue, sous-titre 1 mot.
# python3 test-gare.py MINUTAGE_COMPLET.json SORTIE_DOSSIER  -> plan.json + minutage.json (décalé à 0)
import json, sys
A = lambda de, a: {"de": de, "a": a}
X = 0.4; ZL = -66.5; ZP = -66.8          # Lou s'arrête en ZL, papa à genoux en ZP pour le câlin
EPAIS = dict(pres=0.8, loin=7, nappes=1.6)  # brume épaisse
def ouvert(r, c=(X, -76)): return dict(pres=2, loin=32, nappes=1.0, trous=[{"c": list(c), "r": r, "lumiere": True}], couloir={"de": [X, -84], "a": [X, ZL], "r": r * 0.4})
OUVERT = ouvert(7)
def P(scene, poids, cam, persos, brume, **k): return dict({"scene": scene, "poids": poids, "lieu": "gare", "ambiance": "nuit", "cam": cam, "persos": persos, "brume": brume}, **k)
def orb(vise, d, az, el=4, fov=36, vdec=None):
    c = {"p": [0, 0, 0], "v": [0, 0, 0], "vise": vise, "orbite": d if isinstance(d, dict) else {"d": d, "az": az, "el": el}, "fov": fov}
    if vdec: c["vdec"] = vdec
    return c
lou = lambda **k: dict({"id": "lou"}, **k)
papa = lambda **k: dict({"id": "papa"}, **k)
marche_lou = lambda a, b, **k: lou(pos=A([X, a], [X, b]), **k)
def calin(lexpr="pleure", pexpr="yeux_fermes", ltete=(0, -0.4, -0.15), ptete=(0, 0.05, -0.1), serre=1):
    return [papa(pos=[X, ZP], cap=0, genoux=1, penche=0.1, roulis=-0.25, tete=list(ptete), expr=pexpr,
                 contacts=[{"main": "g", "avec": "lou", "ancre": "dos_d", "dec": [0, -0.02, 0.02], "poids": serre}, {"main": "d", "avec": "lou", "ancre": "dos_g", "dec": [0, 0.05, 0.02], "poids": serre}]),
            lou(pos=[X, ZL], cap=180, penche=0.1, roulis=-0.25, tete=list(ltete), expr=lexpr,
                contacts=[{"main": "g", "avec": "papa", "ancre": "dos_d", "dec": [0, 0.05, 0.02], "poids": serre}, {"main": "d", "avec": "papa", "ancre": "dos_g", "dec": [0, 0.05, 0.02], "poids": serre}])]

def plans_gare(S=0):
  return [
 # --- 08 « Un samedi, je suis allé à la gare tout seul. La brume était si épaisse que je ne voyais même plus mes chaussures. »
 P(S + 0, 1.3, {"p": A([X + 2.2, 3.0, -55.0], [X + 2.1, 2.9, -55.6]), "v": [X, 0.7, -60.2], "fov": 46}, [marche_lou(-58.5, -59.8, expr="neutre")], dict(EPAIS, pres=2, loin=13), flou=0.3),
 P(S + 0, 1.1, {"p": [1.5, 1.2, -1.9], "v": [0, 0.85, 0.2], "suit": "lou", "fov": 40}, [marche_lou(-59.8, -61.0, expr="inquiet")], EPAIS, focus=1.6),
 P(S + 0, 1.2, orb([["lou", "tete"]], 1.2, 25, 2), [marche_lou(-61.0, -62.3, expr="inquiet", regard=[0.3, -0.1])], EPAIS),
 P(S + 0, 1.2, {"p": [1.1, 0.3, 0.05], "v": [0, 0.22, -0.05], "suit": "lou", "fov": 40}, [marche_lou(-62.3, -63.6, expr="inquiet")], dict(EPAIS, nappes=2.5), focus=1.05),
 P(S + 0, 1.4, orb([["lou", "tete"]], 1.15, -15, 0), [lou(pos=A([X, -63.6], [X, -64.0]), marche=False, cap=180, expr=[[0, "inquiet"], [0.5, "triste"]], tete=A([0, 0.3, 0], [-0.1, -0.2, 0]))], EPAIS),
 # --- 09 « Et d'un coup… toute la rue s'est ouverte. Du bout de la gare jusqu'à moi. Je n'avais jamais vu un trou aussi grand dans la brume. »
 P(S + 1, 1.2, orb([["lou", "tete"]], 1.1, 0, 0), [lou(pos=[X, -64.0], cap=180, expr=[[0, "triste"], [0.35, "surpris"]], tete=[-0.05, 0, 0])], dict(EPAIS, trous=[{"c": [X, -76], "r": A(0.5, 3), "lumiere": True}])),
 P(S + 1, 1.8, {"p": A([X + 0.55, 1.3, -61.4], [X + 0.5, 1.35, -61.9]), "v": [X, 0.9, -72], "fov": 46}, [lou(pos=[X, -64.0], cap=180, expr="surpris")],
   dict(pres=A(0.8, 2), loin=A(7, 48), nappes=A(1.6, 1.0), trous=[{"c": [X, -76], "r": A(2, 7), "lumiere": True}], couloir={"de": [X, -84], "a": [X, -64], "r": A(0.3, 2.8)}), focus=2.5, flou=0.5),
 P(S + 1, 1.4, orb([["lou", "tete"]], 1.2, 35, 6), [lou(pos=[X, -64.0], cap=180, expr="surpris", regard=[0, 0.1])], OUVERT),
 P(S + 1, 1.3, {"p": [X + 0.9, 0.55, -65.5], "v": [X, 1.05, -64.0], "fov": 44}, [lou(pos=[X, -64.0], cap=180, expr=[[0, "surpris"], [0.5, "emu"]], tete=[-0.15, 0, 0])], OUVERT, focus=2.5),
 P(S + 1, 2.0, {"p": A([X - 1.4, 5.5, -57.5], [X - 1.4, 6.0, -57.0]), "v": [X, 0, -66], "fov": 50}, [lou(pos=[X, -64.0], cap=180, expr="emu")], ouvert(8), flou=0.2),
 # --- 10 « Au bout, il y avait papa. Et il courait. »
 P(S + 2, 1.3, {"p": [X + 0.35, 1.05, -63.3], "v": [X, 1.0, -80], "fov": 30}, [lou(pos=[X, -64.0], cap=180, expr="emu"), papa(pos=[X, -79.5], cap=0, expr="emu")],
   dict(OUVERT, trous=[{"perso": "papa", "r": 7, "lumiere": True}]), focus=1.2, flou=0.8),
 P(S + 2, 1.6, orb([["papa", "bassin"]], 3.2, 22, 3, fov=40, vdec=[0, 0.35, 0]), [papa(pos=A([X, -76.0], [X, -71.0]), court=True, expr="emu")], dict(OUVERT, trous=[{"perso": "papa", "r": 7, "lumiere": True}])),
 # --- 11 « Il m'a dit qu'il venait tous les samedis. Qu'il restait au coin de la rue, sans oser s'approcher. Il avait peur que je lui en veuille. »
 P(S + 3, 1.5, orb([["lou", "bassin"]], {"d": 3.3, "az": -118, "el": 6}, 0, fov=40, vdec=[0, 0.3, -0.45]),
   [papa(pos=A([X, -68.3], [X, ZP]), court=True, genoux={"de": 0, "a": 1, "at": [0.55, 1]}, penche={"de": 0.2, "a": 0.1, "at": [0.55, 1]}, cap=0, expr="emu", contacts=[{"main": "g", "avec": "lou", "ancre": "dos_d", "dec": [0, -0.02, 0.02], "poids": {"de": 0, "a": 1, "at": [0.7, 1]}}, {"main": "d", "avec": "lou", "ancre": "dos_g", "dec": [0, 0.05, 0.02], "poids": {"de": 0, "a": 1, "at": [0.7, 1]}}]), lou(pos=[X, ZL], cap=180, expr="pleure", penche=A(0, 0.1), contacts=[{"main": "g", "avec": "papa", "ancre": "dos_d", "dec": [0, 0.05, 0.02], "poids": {"de": 0, "a": 1, "at": [0.65, 1]}}, {"main": "d", "avec": "papa", "ancre": "dos_g", "dec": [0, 0.05, 0.02], "poids": {"de": 0, "a": 1, "at": [0.65, 1]}}])], dict(OUVERT, trous=[{"perso": "papa", "r": 7, "lumiere": True}]), focus=2.6),
 P(S + 3, 1.6, orb([["lou", "tete"]], 1.15, -30, 5), calin(), dict(OUVERT, trous=[{"perso": "papa", "r": 7, "lumiere": True}])),
 P(S + 3, 1.5, orb([["papa", "tete"]], 1.05, 35, 5), calin(lexpr="soulage"), dict(OUVERT, trous=[{"perso": "papa", "r": 7, "lumiere": True}])),
 P(S + 3, 1.2, orb([["lou", "tete"]], A({"d": 1.05, "az": -27, "el": 3}, {"d": 0.95, "az": -25, "el": 3}), 0, fov=38), calin(lexpr=[[0, "soulage"], [0.45, "yeux_fermes"]], ltete=(0.05, -0.4, -0.2)), dict(OUVERT, trous=[{"perso": "papa", "r": 7, "lumiere": True}])),
 P(S + 3, 1.7, {"p": A([X - 4.2, 2.4, -63.0], [X - 3.9, 2.6, -62.6]), "v": [X, 0.7, -66.6], "fov": 42}, calin(lexpr=[[0, "soulage"], [0.5, "yeux_fermes"]], pexpr="yeux_fermes"),
   dict(pres=2, loin=12, nappes=1.4, trous=[{"perso": "papa", "r": 5, "lumiere": True}]), flou=0.4),
]

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    m = json.load(open(src)); S0, S1 = 7, 11
    t0, t1 = m["scenes"][S0]["a"], m["scenes"][S1 - 1]["b"]
    sc = [dict(s, a=round(s["a"] - t0, 3), b=round(s["b"] - t0, 3)) for s in m["scenes"][S0:S1]]
    mots = [dict(w, s=w["s"] - S0, a=round(w["a"] - t0, 3), b=round(w["b"] - t0, 3)) for w in m["mots"] if S0 <= w["s"] < S1]
    json.dump({"duree": round(t1 - t0, 3), "scenes": sc, "mots": mots, "t0": t0, "t1": t1}, open(f"{out}/minutage.json", "w"), ensure_ascii=False)
    plans = plans_gare(0)
    json.dump({"minutage": f"{out}/minutage.json", "persos3d": True, "soustitres": "mot", "plans": plans}, open(f"{out}/plan.json", "w"), ensure_ascii=False)
    print(round(t1 - t0, 2), "s,", len(plans), "plans")
