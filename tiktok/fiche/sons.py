# Bruitages calés sur les mots et fond musical : python3 sons.py DOSSIER (minutage.json + voix.wav) -> son.wav
import json, sys, os, subprocess
ICI = os.path.dirname(os.path.abspath(__file__)); W = sys.argv[1]; S = os.path.join(ICI, "..", "sons")
M = json.load(open(f"{W}/minutage.json")); idx = {s["id"]: i for i, s in enumerate(M["scenes"])}
MOTS = {"Scorpion": dict(planetes="mars|pluton", jour="mardi", couleurs="bordeaux|noir", pierre="grenat", metal="fer"),
        "Capricorne": dict(planetes="saturne|temps", jour="samedi", couleurs="noir|marron", pierre="l'onyx", metal="plomb"),
        "Verseau": dict(planetes="uranus|saturne", jour="samedi", couleurs="turquoise|bleu", pierre="l'améthyste", metal="l'aluminium"),
        "Poissons": dict(planetes="neptune|jupiter", jour="jeudi", couleurs="vert|violet", pierre="l'aigue", metal="l'étain")}
def T(sc, mot, n=0): return [m["a"] for m in M["mots"] if m["s"] == idx[sc] and m["mot"].lower().lstrip("«\u00a0 ").startswith(mot)][n]
ev = [(s["a"] - .1, "whoosh", .32) for s in M["scenes"][1:]]
P = lambda sc, mots, son="pop", v=.5: ev.extend((T(sc, m) - .08, son, v) for m in mots.split())
# Communs à toutes les fiches : chaque information qui apparaît fait un petit son. Le reste est dans "sons" du JSON.
SI = M["signe"].lower(); mots = lambda sc: [m["mot"].lower().strip("«» .,:!?") for m in M["mots"] if m["s"] == idx[sc]]
P("dates", " ".join(x for x in mots("dates") if x.isdigit())); P("promesse", "dernière", "chime", .4)
ev += [(T("commentaire", SI) + i * .07, "pop", .2) for i in range(len(SI))]
for sc, m, son, v in M["sons"]: P(sc, m, son, v)
for sc, son, v in [("planetes", "pop", .5), ("jour", "chime", .4), ("couleurs", "pop", .5), ("pierre", "sparkle", .45)]:
    for m in MOTS[M["signe"]][sc].split("|"): P(sc, m, son, v)
P("metal", MOTS[M["signe"]]["metal"]); P("metal", mots("metal")[-1], "chime", .4)
C = [x for x in mots("compat") if x[:4] in ("béli", "taur", "géme", "canc", "lion", "vier", "bala", "scor", "sagi", "capr", "vers", "pois")]; P("compat", " ".join(C))
ev += [(m["a"] - .08, "pop", .5) for m in M["mots"] if m["s"] == idx["metiers"] and m["mot"][-1] in ",."]
P("ciel", next(x for x in mots("ciel") if x.isdigit() and len(x) < 3)); P("ciel", "pleine" if "pleine" in mots("ciel") else "éclipse", "chime", .4)
P("fin", "offert lien"); P("fin", "enregistre", "sparkle", .4)
subprocess.run([sys.executable, os.path.join(ICI, "..", "portrait", "musique.py"), f"{W}/fond.wav", str(M["duree"])], check=True)
e, f = ["-i", f"{W}/voix.wav"], ""
for i, (t, son, v) in enumerate(ev): e += ["-i", f"{S}/{son}.wav"]; ms = max(0, int(t * 1000)); f += f"[{i+1}]adelay={ms}|{ms},volume={v}[e{i}];"
n = len(ev) + 1; e += ["-i", f"{W}/fond.wav"]
# La musique s'efface sous la voix et remonte dans les silences.
f += f"[0]acompressor=threshold=0.1:ratio=3:attack=8:release=120:knee=6,asplit=2[v][cle];[{n}]volume=0.13[mu];[mu][cle]sidechaincompress=threshold=0.03:ratio=2.5:attack=30:release=350[fond];"
f += "[v][fond]" + "".join(f"[e{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)+2}:normalize=0:duration=first"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *e, "-filter_complex", f, "-ar", "44100", "-c:a", "pcm_f32le", f"{W}/mixage.wav"], check=True)
# Gain fixe puis limiteur suréchantillonné : loudnorm en une passe écrase les mots forts.
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{W}/mixage.wav", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
gain = -15 - float(json.loads(r[r.rindex("{"):r.rindex("}") + 1])["input_i"])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{W}/mixage.wav", "-af", f"volume={gain:.2f}dB,aresample=176400,alimiter=limit=0.87:level=false:attack=5:release=60:latency=1,aresample=44100", "-ar", "44100", "-c:a", "pcm_s16le", f"{W}/son.wav"], check=True)
print("gain", round(gain, 2), "dB")
