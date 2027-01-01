# Bruitages calés sur les mots et fond musical : python3 sons.py DOSSIER (minutage.json + voix.wav) -> son.wav
import json, sys, os, subprocess
ICI = os.path.dirname(os.path.abspath(__file__)); W = sys.argv[1]; S = os.path.join(ICI, "..", "sons")
M = json.load(open(f"{W}/minutage.json")); idx = {s["id"]: i for i, s in enumerate(M["scenes"])}
def T(sc, mot): return next(m["a"] for m in M["mots"] if m["s"] == idx[sc] and mot.lower() in m["mot"].lower())
ev = [(s["a"] - .1, "whoosh", .28) for s in M["scenes"][1:]]
P = lambda sc, mots, son="pop", v=.45: ev.extend((T(sc, m) - .08, son, v) for m in mots.split())
# Un son par objet qui apparaît, sur le même mot que l'image (scenes.js) ; rien pendant la scène « noir ».
ev = [x for x in ev if abs(x[0] + .1 - M["scenes"][idx["noir"]]["a"]) > .01]
P("parapluie", "capricorne", "sparkle", .4); P("cinq", "quand cinquième"); P("porte", "t'aime fais"); P("porte", "même", "chime", .4)
for sc, m in (("lampe", "un"), ("agenda", "deux"), ("gateau", "trois"), ("cartons", "quatre")): P(sc, m, "chime", .3)
P("lampe", "dit"); P("lampe2", "marche", "sparkle", .45); P("agenda", "mardi"); P("resto", "réunion"); P("gateau", "entretien prénom gâteau"); P("gateau", "pas", "sparkle", .4)
P("cartons", "aller"); P("cartons2", "commence"); P("calme", "moques"); P("futur", "cinquième", "chime", .45); P("balcon", "été balcon"); P("balcon", "cœur", "sparkle", .45)
P("offre", "naissance lien"); P("offre", "offert", "sparkle", .45); P("question", "combien commentaire")
subprocess.run([sys.executable, os.path.join(ICI, "musique.py"), f"{W}/minutage.json", f"{W}/fond.wav"], check=True)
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
