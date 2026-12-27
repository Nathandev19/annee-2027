# Bruitages calés sur les mots : python3 sons.py DOSSIER (minutage.json + voix.wav) -> son.wav
import json, sys, os, subprocess
W = sys.argv[1]; S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sons")
M = json.load(open(f"{W}/minutage.json")); idx = {s["id"]: i for i, s in enumerate(M["scenes"])}
def T(sc, mot, n=0): return [m["a"] for m in M["mots"] if m["s"] == idx[sc] and m["mot"].lower().startswith(mot)][n]
ev = [(s["a"] - 0.12, "whoosh", 0.45) for s in M["scenes"][1:] if s["id"] not in ("autre", "retombe")]
P = lambda sc, mot, son="pop", v=0.6, n=0, d=0: ev.append((T(sc, mot, n) + d, son, v))
ev += [(k * .5, "pop", 0.45) for k in range(5)]; P("signe", "gémeaux", "chime", 0.45); P("ecoute", "gémeaux"); P("ecoute", "aimes"); P("ecoute", "écoute", "pop", 0.9)
P("trois", "trois", "pop", 0.8, d=-.08); P("trois", "trois", "sparkle", 0.35)
P("autre", "toi"); P("autre", "lui…"); P("autre", "l'autre", "pop", 0.8)
ev += [(M["scenes"][idx["messages"]]["a"] + 0.15 + i / 5.2, "pop", 0.28) for i in range(12)]
P("vu", "lu"); P("vu", "dans", "sparkle", 0.45)
P("visages", "deux"); P("cerveaux", "non", "pop", 0.8); P("cerveaux", "deux"); P("cerveaux", "ils"); P("cerveaux", "coupent", "pop", 0.8)
for m in ("commence", "ouvre", "trois", "autres"): P("histoire", m)
P("retombe", "et", "swoosh_in", 0.6); P("retombe", "pieds", "chime", 0.45)
P("avis", "resto", d=-.2); P("avis", "film", d=-.2); ev += [(T("avis", "couleur") + k * .28, "pop", 0.35) for k in range(5)]
P("coeur", "jamais", "pop", 1.0); P("ennui", "s'attacher"); P("ennui", "s'ennuyer", "whoosh", 0.4, d=-.3)
P("metro", "dernier", "whoosh", 0.7); P("metro", "pour", "sparkle", 0.4)
P("blagues", "là", "sparkle", 0.4); P("blagues", "d'accord", "chime", 0.4)
P("soiree", "une"); P("soiree", "passes", "swoosh_in", 0.7, n=1, d=-.3); P("soiree", "deux", "sparkle", 0.4)
P("fin", "deux"); P("fin", "deux", d=.18); P("fin", "envoie", "chime", 0.4)
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "musique.py"), f"{W}/fond.wav", str(M["duree"])], check=True)
e, f = ["-i", f"{W}/voix.wav"], ""
for i, (t, son, v) in enumerate(ev):
    e += ["-i", f"{S}/{son}.wav"]; ms = max(0, int(t * 1000)); f += f"[{i+1}]adelay={ms}|{ms},volume={v}[e{i}];"
n = len(ev) + 1; e += ["-i", f"{W}/fond.wav"]
# La musique s'efface sous la voix et remonte dans les silences.
f += f"[0]asplit=2[v][cle];[{n}]volume=0.15[mu];[mu][cle]sidechaincompress=threshold=0.03:ratio=2.5:attack=30:release=350[fond];"
f += "[v][fond]" + "".join(f"[e{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)+2}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *e, "-filter_complex", f, "-ar", "44100", f"{W}/son.wav"], check=True)
