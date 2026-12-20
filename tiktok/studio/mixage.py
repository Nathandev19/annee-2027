# python3 mixage.py MINUTAGE.json SONS_DIR SORTIE.wav '{"ouverture":[2,3,4,8],"cours":[9]}'
# Voix + nappe de vent en boucle (basse) + bruitages placés au début des scènes indiquées.
import json, sys, subprocess
mn, sons, out, ev = sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4])
M = json.load(open(mn)); voix = mn.rsplit("/", 1)[0] + "/voix.wav"
ent = ["-i", voix, "-stream_loop", "-1", "-i", f"{sons}/sfx_vent.mp3"]; f = "[1]volume=0.22[v];"; n = 2; lab = ["[0]", "[v]"]
for son, scenes in ev.items():
    for s in scenes:
        ms = int((M["scenes"][s]["a"] + 0.1) * 1000)
        ent += ["-i", f"{sons}/sfx_{son}.mp3"]; f += f"[{n}]adelay={ms}|{ms},volume=0.55[e{n}];"; lab.append(f"[e{n}]"); n += 1
f += "".join(lab) + f"amix=inputs={len(lab)}:normalize=0:duration=first,alimiter=limit=0.95"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + ent + ["-filter_complex", f, "-ar", "44100", out], check=True)
print("ok", out)
