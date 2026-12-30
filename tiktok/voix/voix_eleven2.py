# Voix off ElevenLabs en UNE seule prise (intonation naturelle d'un bout à l'autre) avec minutage exact des mots.
# python3 voix_eleven2.py VOIX_ID SORTIE SCRIPT.json [MODELE]
# La clé est ajoutée par le proxy (secret réseau de l'environnement), elle n'est jamais lue ici.
import json, sys, os, base64, subprocess, urllib.request
voix, out, script = sys.argv[1:4]
modele = sys.argv[4] if len(sys.argv) > 4 else "eleven_v4"
os.makedirs(out, exist_ok=True)
S = json.load(open(script))
DEBUT = float(os.environ.get("DEBUT", 0.4))  # silence avant la première phrase
# Texte complet : phrases séparées par un espace, scènes par un saut de ligne (petite respiration).
texte, places = "", []  # places : (scène, phrase, position du début dans le texte)
for si, sc in enumerate(S["scenes"]):
    for pi, (aff, _) in enumerate(sc["phrases"]):
        if texte: texte += "\n" if pi == 0 else " "
        places.append((si, pi, len(texte), aff)); texte += aff
corps = {"text": texte, "model_id": modele, "language_code": "fr"}
if os.environ.get("VITESSE"): corps["voice_settings"] = {"speed": float(os.environ["VITESSE"])}  # sans effet mesuré avec eleven_v4 (26 déc) : pour resserrer le débit, passer par rythme.py
corps = json.dumps(corps).encode()
req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voix}/with-timestamps?output_format=mp3_44100_128",
                             data=corps, headers={"Content-Type": "application/json", "xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy")})
r = json.load(urllib.request.urlopen(req, timeout=300))
open(f"{out}/brut.mp3", "wb").write(base64.b64decode(r["audio_base64"]))
al = r["alignment"]; ch, deb, fin = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
assert "".join(ch) == texte, "alignement différent du texte"
minutage = []
for si, pi, p0, aff in places:
    pos = p0
    mots = []
    for m in aff.split():
        if mots and m in ":;?!": mots[-1] += "\u00a0" + m
        else: mots.append(m)
    for m in mots:
        brut = m.replace("\u00a0", " ")
        while texte[pos] in " \n": pos += 1
        a = deb[pos]; pos += len(brut); b = fin[pos - 1]
        minutage.append({"s": si, "p": pi, "mot": m, "a": round(DEBUT + a, 3), "b": round(DEBUT + b, 3)})
duree_audio = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{out}/brut.mp3"], capture_output=True, text=True).stdout)
D = round(DEBUT + duree_audio + 0.8, 2)
n = len(S["scenes"])
premiers = [min(m["a"] for m in minutage if m["s"] == si) for si in range(n)]
derniers = [max(m["b"] for m in minutage if m["s"] == si) for si in range(n)]
for si, sc in enumerate(S["scenes"]):
    sc["a"] = 0 if si == 0 else S["scenes"][si - 1]["b"]
    sc["b"] = D if si == n - 1 else round((derniers[si] + premiers[si + 1]) / 2, 3)
json.dump({"duree": D, "scenes": S["scenes"], "mots": minutage}, open(f"{out}/minutage.json", "w"), ensure_ascii=False)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{out}/brut.mp3", "-af", f"adelay={int(DEBUT*1000)}|{int(DEBUT*1000)},apad=whole_dur={D}", "-ar", "44100", f"{out}/voix.wav"], check=True)
print("durée", D)
