# Monte un épisode de Brumeville : images fixes (zoom lent) + voix ElevenLabs + sous-titres mot par mot.
# python3 montage.py EPISODE.json DOSSIER_VOIX DOSSIER_IMAGES SORTIE.mp4
# DOSSIER_VOIX vient de voix/voix_eleven2.py (minutage.json + voix.wav). Images : DOSSIER_IMAGES/<img>.jpg|png
import json, sys, os, glob, subprocess, tempfile

ep, voixd, imgd, sortie = sys.argv[1:5]
M = json.load(open(f"{voixd}/minutage.json"))
S = json.load(open(ep))
W, H, FPS = 1080, 1920, 30
tmp = tempfile.mkdtemp(prefix="brume-")

def image(nom):
    for ext in ("jpg", "jpeg", "png", "webp"):
        p = f"{imgd}/{nom}.{ext}"
        if os.path.exists(p): return p
    raise SystemExit(f"image manquante : {nom}")

# 1. Un segment vidéo par scène, avec un zoom lent (avant / arrière en alternance).
segs = []
for i, sc in enumerate(M["scenes"]):
    d = sc["b"] - sc["a"]; n = max(1, round(d * FPS))
    z = f"1.0+0.08*on/{n}" if i % 2 == 0 else f"1.08-0.08*on/{n}"
    vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
          f"vignette=PI/5,format=yuv420p")
    out = f"{tmp}/s{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", image(S["scenes"][i]["img"]),
                    "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", out], check=True)
    segs.append(out)
open(f"{tmp}/liste.txt", "w").write("".join(f"file '{s}'\n" for s in segs))

# 2. Sous-titres : groupes de 4 mots max (coupés à la ponctuation), le mot dit en jaune.
def t(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h}:{m:02d}:{s:05.2f}"
mots = M["mots"]; groupes, g = [], []
for k, m in enumerate(mots):
    g.append(k)
    fin_phrase = k + 1 == len(mots) or mots[k + 1]["p"] != m["p"] or mots[k + 1]["s"] != m["s"]
    if len(g) == 3 or m["mot"][-1] in ".,:;?!…" or fin_phrase:
        groupes.append(g); g = []
ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: S,Liberation Sans,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,8,0,5,70,70,0,1", "",
       "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for gi, g in enumerate(groupes):
    fin_g = mots[groupes[gi + 1][0]]["a"] if gi + 1 < len(groupes) else M["duree"]
    fin_g = min(fin_g, mots[g[-1]]["b"] + 0.6)
    for j, k in enumerate(g):
        a = mots[k]["a"]; b = mots[g[j + 1]]["a"] if j + 1 < len(g) else fin_g
        txt = " ".join(("{\\c&H00D4FF&}" + mots[q]["mot"].upper() + "{\\c&HFFFFFF&}") if q == k else mots[q]["mot"].upper() for q in g)
        ass.append(f"Dialogue: 0,{t(a)},{t(b)},S,,0,0,0,,{{\\pos({W//2},{int(H*0.70)})}}{txt}")
open(f"{tmp}/st.ass", "w").write("\n".join(ass) + "\n")

# 3. Assemblage : vidéo + sous-titres + voix.
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/liste.txt",
                "-i", f"{voixd}/voix.wav", "-vf", f"ass={tmp}/st.ass", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", sortie], check=True)
print("ok", sortie, M["duree"], "s")
