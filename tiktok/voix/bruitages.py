# Ajoute des bruitages calés sur les animations : python3 bruitages.py DOSSIER (contient minutage.json et voix.wav) -> voix_sfx.wav
# Les instants reprennent ceux de serie/anim.html et voix/anim.html (apparition des titres, badges, puces).
import json, sys, os, subprocess
W = sys.argv[1]; SONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sons")
M = json.load(open(f"{W}/minutage.json"))
ev = []  # (instant, son, volume)
def ajoute(t, son, v=1.0):
    if 0 <= t < M["duree"]: ev.append((t, son, v))
def phraseT(si, p):
    a = [m["a"] for m in M["mots"] if m["s"] == si and m["p"] == p]
    return min(a) if a else None
for si, sc in enumerate(M["scenes"]):
    a = sc["a"]
    if si > 0: ajoute(a - 0.12, "whoosh", 0.8)
    ty = sc["type"]
    if ty == "intro":
        ajoute(0.05, "swoosh_in"); ajoute(0.45, "pop")
        if "signe" in sc: ajoute(0.9, "sparkle", 0.7)                      # série : constellation qui se dessine
        else: [ajoute(1 + k * 0.25, "pop", 0.6) for k in range(5)]         # classement : les 5 cartes
    elif ty == "saison":
        ajoute(a + 0.05, "pop")
        for k in range(len(sc["mots"])): ajoute(a + 0.8 + k * 1.4, "pop", 0.6)
    elif ty == "signe":
        ajoute(a + 0.05, "pop"); ajoute(a + 0.35, "sparkle", 0.6)
        p1 = phraseT(si, 1)
        if p1 is not None:
            for k in range(len(sc["mots"])): ajoute(p1 + 0.4 + k * 1.6, "pop", 0.6)
    elif ty == "cle":
        ajoute(a + 0.05, "pop"); ajoute(a + 0.45, "chime")
    elif ty == "outro":
        t = a + (3.2 if "signe" in sc else 2.6)
        ajoute(t, "pop"); ajoute(t + 0.05, "sparkle", 0.7)
ajoute(2.5, "pop", 0.5)  # bandeau ton2027.app
ent = ["-i", f"{W}/voix.wav"]; f = ""
for i, (t, son, v) in enumerate(ev):
    ent += ["-i", f"{SONS}/{son}.wav"]; ms = int(t * 1000)
    f += f"[{i+1}]adelay={ms}|{ms},volume={v}[e{i}];"
f += "[0]" + "".join(f"[e{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)+1}:normalize=0:duration=first,alimiter=limit=0.95"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + ent + ["-filter_complex", f, "-ar", "44100", f"{W}/voix_sfx.wav"], check=True)
print(len(ev), "bruitages")
