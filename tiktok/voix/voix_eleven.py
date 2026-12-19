# Voix off ElevenLabs avec minutage exact des mots : python3 voix_eleven.py VOIX_ID SORTIE SCRIPT.json
# La clé est ajoutée par le proxy (secret réseau de l'environnement), elle n'est jamais lue ici.
import json, sys, os, base64, subprocess, urllib.request
voix, out, script = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
S = json.load(open(script))
PAUSE, FIN_SCENE, t, pistes, minutage = 0.25, 0.4, 0.5, [], []
def tts(texte, f, avant="", apres=""):
    # avant/apres : phrases voisines, pour une intonation continue d'une phrase à l'autre.
    corps = json.dumps({"text": texte, "previous_text": avant, "next_text": apres, "model_id": "eleven_multilingual_v2", "language_code": "fr",
                        "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.3, "speed": 1.05}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voix}/with-timestamps?output_format=mp3_44100_128",
                                 data=corps, headers={"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    open(f, "wb").write(base64.b64decode(r["audio_base64"]))
    return r["alignment"]
def duree(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
toutes = [aff for sc in S["scenes"] for aff, _ in sc["phrases"]]
k = 0
for si, sc in enumerate(S["scenes"]):
    debut = t
    for pi, (aff, dit) in enumerate(sc["phrases"]):
        f = f"{out}/s{si}_{pi}.mp3"
        dit = None  # ElevenLabs lit bien les nombres : on lit le texte affiché, pour un calage exact.
        al = tts(aff, f, " ".join(toutes[max(0, k - 2):k]), toutes[k + 1] if k + 1 < len(toutes) else ""); k += 1
        d = duree(f)
        mots = []
        for m in aff.split():
            if mots and m in ":;?!": mots[-1] += "\u00a0" + m
            else: mots.append(m)
        if dit is None:
            # Le texte affiché est celui qui est lu : on cale chaque mot sur ses caractères.
            ch, deb, fin = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
            pos = 0
            for m in mots:
                brut = m.replace("\u00a0", " ")
                while pos < len(ch) and ch[pos] == " ": pos += 1
                a = deb[min(pos, len(ch) - 1)]; pos += len(brut); b = fin[min(pos - 1, len(ch) - 1)]
                minutage.append({"s": si, "p": pi, "mot": m, "a": round(t + a, 3), "b": round(t + b, 3)})
        else:
            # Texte lu différent (nombres écrits en lettres) : répartition proportionnelle.
            poids = [len(m) + 2 for m in mots]; tot = sum(poids); x = t
            for m, p in zip(mots, poids):
                minutage.append({"s": si, "p": pi, "mot": m, "a": round(x, 3), "b": round(x + d * p / tot, 3)}); x += d * p / tot
        pistes.append((f, t)); t += d + PAUSE
    sc["a"], sc["b"] = debut - (0.5 if si == 0 else 0), t + FIN_SCENE
    t += FIN_SCENE
D = round(t + 0.8, 2)
json.dump({"duree": D, "scenes": S["scenes"], "mots": minutage}, open(f"{out}/minutage.json", "w"), ensure_ascii=False)
filtres = "".join(f"[{i}]adelay={int(a*1000)}|{int(a*1000)}[d{i}];" for i, (_, a) in enumerate(pistes))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + sum([["-i", f] for f, _ in pistes], []) + ["-filter_complex", filtres + "".join(f"[d{i}]" for i in range(len(pistes))) + f"amix=inputs={len(pistes)}:normalize=0,apad=whole_dur={D}", "-ar", "44100", f"{out}/voix.wav"], check=True)
print("durée", D)
