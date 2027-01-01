# Musique et bruitages calés sur les mots : python3 sons.py DOSSIER (minutage.json + voix.wav) -> son.wav
import json, sys, os, subprocess
ICI = os.path.dirname(os.path.abspath(__file__)); W = sys.argv[1]; S = os.path.join(ICI, "..", "sons")
M = json.load(open(f"{W}/minutage.json")); Q = {s["id"]: s for s in M["scenes"]}; I = {s["id"]: i for i, s in enumerate(M["scenes"])}
T = lambda sc, mot: next(m["a"] for m in M["mots"] if m["s"] == I[sc] and mot in m["mot"].lower())
# Passages discrets : un plan sur trois, celui qui s'ouvre en rond, et jamais pendant la chaise vide.
ev = [(s["a"] - .06, "swoosh_in" if i % 2 else "whoosh", .13) for i, s in enumerate(M["scenes"]) if i and i % 3 == 0 and s["id"] not in ("decoit", "fois", "chaise")]
def P(son, v, *l): ev.extend((T(*x.split(":")) - .07, son, v) for x in l)
P("sparkle", .32, "ouv:tu", "quartz:quartz", "jupiter:chance", "arbre:2027", "pleine:pleine", "parole:tiens", "cherche:cherches", "stars:partages", "fin:envoie")
P("pop", .36, "dates:20", "dates:mai", "vert:vert", "canape:prendre", "annees:2000", "annees:2012", "annees:2024", "trio:rencontre", "trio:toit", "trio:travail", "frite:pioche", "plan:change", "arrive:arrive", "colle:vierge", "colle:capricorne", "colle:cancer", "colle:poissons", "lion:dernier", "gateau:pâtissier", "adele:adele", "cruz:penélope", "rock:rock", "boite:messages", "boite:tickets", "boite:photos", "pasmoi:pas")
P("chime", .26, "venus:vénus", "six:six", "repousse:repousse", "lune:14", "garde:gardes", "oppose:scorpion")
M.update(tempo=104, vide=[Q["decoit"]["a"], Q["chaise"]["b"] - .3], haut=Q["garde"]["a"] - .2); json.dump(M, open(f"{W}/musique.json", "w"))
subprocess.run([sys.executable, os.path.join(ICI, "../signe/musique.py"), f"{W}/musique.json", f"{W}/fond.wav"], check=True)
e, f = ["-i", f"{W}/voix.wav"], ""
for i, (t, son, v) in enumerate(ev): e += ["-i", f"{S}/{son}.wav"]; ms = max(0, int(t * 1000)); f += f"[{i+1}]adelay={ms}|{ms},volume={v}[e{i}];"
n = len(ev) + 1; e += ["-i", f"{W}/fond.wav"]
f += f"[0]acompressor=threshold=0.1:ratio=3:attack=8:release=120:knee=6,asplit=2[v][cle];[{n}]volume=0.13[mu];[mu][cle]sidechaincompress=threshold=0.03:ratio=2.5:attack=30:release=350[fond];"
f += "[v][fond]" + "".join(f"[e{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)+2}:normalize=0:duration=first"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *e, "-filter_complex", f, "-ar", "44100", "-c:a", "pcm_f32le", f"{W}/mixage.wav"], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{W}/mixage.wav", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
gain = -15 - float(json.loads(r[r.rindex("{"):r.rindex("}") + 1])["input_i"])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{W}/mixage.wav", "-af", f"volume={gain:.2f}dB,aresample=176400,alimiter=limit=0.87:level=false:attack=5:release=60:latency=1,aresample=44100", "-ar", "44100", "-c:a", "pcm_s16le", f"{W}/son.wav"], check=True)
print("bruitages", len(ev), "gain", round(gain, 2), "dB")
