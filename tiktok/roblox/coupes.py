# Détection des coupes (ffmpeg scene) + statistiques de durée des plans + planche une image par plan
import subprocess, sys, json, os, re
from PIL import Image, ImageDraw
vid, seuil = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.28
nom = os.path.splitext(os.path.basename(vid))[0]; dossier = os.path.dirname(vid) or '.'
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vid], capture_output=True, text=True).stdout)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', vid, '-vf', f"scale=180:-1,select='gt(scene,{seuil})',showinfo", '-f', 'null', '-'], capture_output=True, text=True).stderr
cuts = [float(m) for m in re.findall(r'pts_time:([0-9.]+)', r)]
# fusion des coupes trop proches (< 0.25 s : fondus)
c2 = []
for c in cuts:
    if not c2 or c - c2[-1] > 0.25: c2.append(c)
bornes = [0.0] + c2 + [dur]
plans = [(bornes[i], bornes[i + 1]) for i in range(len(bornes) - 1)]
durees = sorted(b - a for a, b in plans)
med = durees[len(durees) // 2]
stats = dict(video=nom, duree=round(dur, 1), plans=len(plans), plan_moyen=round(dur / len(plans), 2), plan_median=round(med, 2), plus_court=round(durees[0], 2), plus_long=round(durees[-1], 2), part_sous_2s=round(sum(d < 2 for d in durees) / len(durees), 2), part_sous_1s=round(sum(d < 1 for d in durees) / len(durees), 2))
json.dump(dict(stats=stats, plans=plans), open(f'{dossier}/{nom}_plans.json', 'w'))
print(json.dumps(stats, ensure_ascii=False))
# planche : image au milieu de chaque plan
w, h = 216, 384; cols = 6
imgs = []
os.makedirs(f'{dossier}/{nom}_frames', exist_ok=True)
for i, (a, b) in enumerate(plans):
    t = (a + b) / 2; f = f'{dossier}/{nom}_frames/p{i:03d}.jpg'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', vid, '-frames:v', '1', '-vf', f'scale={w}:{h}', f], check=True)
    imgs.append((i, a, b, f))
for page in range(0, len(imgs), 30):
    sel = imgs[page:page + 30]; rows = (len(sel) + cols - 1) // cols
    o = Image.new('RGB', (cols * w, rows * (h + 18)), (15, 15, 15)); d = ImageDraw.Draw(o)
    for k, (i, a, b, f) in enumerate(sel):
        x, y = (k % cols) * w, (k // cols) * (h + 18)
        o.paste(Image.open(f), (x, y + 18)); d.text((x + 3, y + 3), f'#{i} {a:.1f}s ({b - a:.1f}s)', fill=(255, 255, 255))
    o.save(f'{dossier}/{nom}_planche{page // 30 + 1}.jpg', quality=82)
print('planches', (len(imgs) + 29) // 30)
