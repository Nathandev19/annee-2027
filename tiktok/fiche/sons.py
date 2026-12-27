# Bruitages calés sur les mots et fond musical : python3 sons.py DOSSIER (minutage.json + voix.wav) -> son.wav
import json, sys, os, subprocess
ICI = os.path.dirname(os.path.abspath(__file__)); W = sys.argv[1]; S = os.path.join(ICI, "..", "sons")
M = json.load(open(f"{W}/minutage.json")); idx = {s["id"]: i for i, s in enumerate(M["scenes"])}
def T(sc, mot, n=0): return [m["a"] for m in M["mots"] if m["s"] == idx[sc] and m["mot"].lower().lstrip("«\u00a0 ").startswith(mot)][n]
ev = [(s["a"] - .1, "whoosh", .32) for s in M["scenes"][1:]]
P = lambda sc, mots, son="pop", v=.5: ev.extend((T(sc, m) - .08, son, v) for m in mots.split())
P("dates", "23 21"); P("promesse", "dernière", "chime", .4); P("promesse", "faux", "sparkle", .35); P("eau", "profonde", "swoosh_in", .5)
P("planetes", "mars pluton"); P("jour", "mardi", "chime", .4); P("couleurs", "bordeaux noir"); P("pierre", "grenat", "sparkle", .45); P("metal", "fer"); P("metal", "huit", "chime", .4)
P("regard", "fait", "swoosh_in", .5); P("mur", "vrai", "whoosh", .6); P("coeur", "tout", "pop", .8); ev += [(T("commentaire", "scorpion") + i * .07, "pop", .2) for i in range(8)]
P("memoire", "date l'heure portait"); P("compat", "cancer poissons vierge capricorne"); P("taureau", "s'attire", "sparkle", .35); P("taureau", "dispute", "pop", .8)
P("metiers", "psy enquêteur chirurgien journaliste creuse"); P("mai", "20"); P("mai", "pleine", "chime", .4); P("derniere", "besoin vérifies"); P("derniere", "rentrés", "chime", .45); P("fin", "offert lien"); P("fin", "enregistre", "sparkle", .4)
subprocess.run([sys.executable, os.path.join(ICI, "..", "portrait", "musique.py"), f"{W}/fond.wav", str(M["duree"])], check=True)
e, f = ["-i", f"{W}/voix.wav"], ""
for i, (t, son, v) in enumerate(ev): e += ["-i", f"{S}/{son}.wav"]; ms = max(0, int(t * 1000)); f += f"[{i+1}]adelay={ms}|{ms},volume={v}[e{i}];"
n = len(ev) + 1; e += ["-i", f"{W}/fond.wav"]
# La musique s'efface sous la voix et remonte dans les silences.
f += f"[0]asplit=2[v][cle];[{n}]volume=0.13[mu];[mu][cle]sidechaincompress=threshold=0.03:ratio=2.5:attack=30:release=350[fond];"
f += "[v][fond]" + "".join(f"[e{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)+2}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *e, "-filter_complex", f, "-ar", "44100", f"{W}/son.wav"], check=True)
